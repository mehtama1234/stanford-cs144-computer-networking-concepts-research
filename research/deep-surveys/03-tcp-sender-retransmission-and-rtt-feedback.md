# Delayed Acknowledgments Force Retransmission Timers to Balance Stall Time Against Congestion Collapse

> **Domain:** `Stanford CS144 · Computer Networking` · **Theme 3 (Wave 1)** · **Fundamental Limit:** `feedback_or_delay`
> `review_status: draft_awaiting_meaning_review` · `claims_allowed: false`
> **Primary Local Sources:**
> - `raw-material/auto-ingested/check3.txt` (SHA-256 `0378f526663139b3…`, Pages 1–9)
> - `raw-material/auto-ingested/check4.txt` (SHA-256 `d9586f708aba5707…`, Pages 1–3)
> - `raw-material/auto-ingested/week-2-tcp.txt` (SHA-256 `b27c045555968b1e…`, Pages 3–4, 7–8)
> - `raw-material/auto-ingested/sp23-midterm-ans.txt` (SHA-256 `111af7bc3c729a52…`, Pages 2–3)

---

## Why Can a Sender Never Immediately Tell a Dropped Packet From a Delayed One?

A `TCPSender` reads bytes from an outbound `ByteStream`, slices them into segments up to `TCPConfig::MAX_PAYLOAD_SIZE` (~1,460 bytes), and transmits them into an unreliable datagram network (`check3.txt`, Pages 2, 5). Because the network gives **no explicit notification** when a packet is dropped, the sender must rely entirely on delayed cumulative acknowledgments (`ackno`) and receiver window advertisements (`window_size`) returning from the peer (`week-2-tcp.txt`, Pages 3–4; `check3.txt`, Page 2).

This creates an inherent **feedback-and-delay dilemma** (`check3.txt`, Page 3):
- **Wait too short (resend timer too small):** The sender falsely declares a delayed packet lost and retransmits it prematurely, wasting link capacity and worsening congestion.
- **Wait too long (resend timer too large):** A genuinely lost segment stalls the receiver's in-order `Reassembler` for the entire timeout duration, delaying byte delivery to the application.

Real Internet paths make this dilemma sharp: as `check4.txt` (Pages 2–3) demonstrates via hour-long ICMP ping traces (`ping -D -n -i 0.2`), real paths exhibit both **bursty packet loss** (positive loss autocorrelation at lags $k \in [-10, 10]$) and **time-correlated round-trip delay variation** (wide gap between `MinRTT` and `MaxRTT`, visible in round-trip delay CDFs and lag-1 scatter plots).

---

## 2. Automatic Repeat Request (ARQ) and Flight Window Rules (`check3.txt`, Pages 2, 5–6)

The `TCPSender` maintains an **outstanding queue** of segments that have been transmitted (occupying nonzero sequence space: `SYN + payload.size() + FIN > 0`) and not yet fully acknowledged (`check3.txt`, Pages 2, 6).

### 2.1 Filling the Window (`push(transmit)`)
- Before receiving any `TCPReceiverMessage`, the sender assumes `window_size = 1` (`check3.txt`, Page 6 FAQ; `sp23-midterm-ans.txt`, Page 2).
- The sender transmits as many segments as fit inside `ackno + effective_window_size`, respecting `TCPConfig::MAX_PAYLOAD_SIZE` and counting `SYN` and `FIN` as 1 sequence number each (`check3.txt`, Page 5).
- **Zero-window probing (deadlock prevention):** If the receiver advertises `window_size == 0`, `push()` temporarily treats the window as `1` (without overwriting the stored `window_size == 0`) so it can send a 1-byte probe segment. Even if rejected, that probe provokes a fresh `TCPReceiverMessage` revealing when buffer space has opened up (`check3.txt`, Page 5).
- **Empty segments:** `make_empty_message()` produces a 0-length segment (for pure ACKs) that is **never** tracked as outstanding and **never** retransmitted (`check3.txt`, Page 6).

---

## 3. Deterministic Retransmission Timer and Exponential Backoff (`check3.txt`, Pages 3–4)

Based on simplified RFC 6298 recommendations 5.1–5.6 (`check3.txt`, Page 3 footnote 2), CS144's `TCPSender` advances time purely through `tick(ms_since_last_tick, transmit)` (never OS wall-clock calls) to remain deterministic and testable:

1. **Timer start:** Whenever a segment with nonzero sequence length is sent and the retransmission timer is not running, start it to expire after the current `resend timer` milliseconds.
2. **Timer stop:** When all outstanding segments are acknowledged (`sequence_numbers_in_flight() == 0`), stop the timer.
3. **Timer expiration (`elapsed >= resend timer`):**
   - Retransmit the **earliest** (lowest sequence number) outstanding segment.
   - **If `window_size > 0`:**
     - Increment `consecutive_retransmissions`.
     - **Double `resend timer`** (`resend timer *= 2`, so after $k$ consecutive timeouts $\text{resend timer}_k = 2^k \cdot \text{initial\_RTO}$). This **exponential backoff** prevents the sender from flooding a congested or broken path (`check3.txt`, Page 4).
   - **If `window_size == 0`:** Do **not** double `resend timer` and do **not** increment `consecutive_retransmissions` (the receiver is simply full, not experiencing network congestion).
   - Restart the timer for the (possibly doubled) `resend timer`.
4. **New data acknowledged (`receive(msg)` with strictly larger `ackno`):**
   - Remove all outstanding segments whose entire sequence range is `< ackno`.
   - Reset `resend timer = initial_RTO_ms`.
   - Reset `consecutive_retransmissions = 0`.
   - If any outstanding segments remain, restart the timer for `resend timer`; otherwise stop it.

---

## 4. round-trip delay Estimation Ambiguity (Karn's Algorithm) and Connection Teardown

In full RFC 6298 TCP (referenced in `check3.txt`, Page 3 footnote 2), senders dynamically update `resend timer` from measured round-trip delay samples. However, when a segment is **retransmitted** and an ACK later arrives for it, the sender faces **retransmission ambiguity (Karn's problem)**: it cannot tell whether the ACK was triggered by the *original* transmission (meaning true round-trip delay is long) or the *retransmission* (meaning true round-trip delay is short).
- Sampling round-trip delay from retransmitted segments corrupts the round-trip delay estimate—either underestimating round-trip delay (causing spurious retransmission storms) or overestimating it.
- **Karn's rule** resolves this by refusing to take round-trip delay samples from retransmitted segments and keeping the backed-off `resend timer` until an unambiguous ACK for a non-retransmitted segment arrives.

Additionally, `check3.txt` (Pages 8–9) highlights the **Two Generals' Problem** at connection teardown: when both directions send `FIN`, the last ACK can be lost, so the peer that closes first must **linger** (`TIME_WAIT` / `wait_until_closed()`) before releasing port reservations.

---

## 5. Why This Bottoms Out in the `feedback_or_delay` Limit

Every `TCPSender` mechanism is a direct consequence of **delayed, lossy feedback**:
- Because feedback takes at least one `round-trip delay` and can itself be dropped or delayed, the sender cannot instantly distinguish a **dropped packet** from a **temporarily delayed packet**.
- Exponential backoff ($2^k \cdot \text{resend timer}_0$) trades slower recovery during severe loss bursts for protection against congestion collapse when feedback disappears.
- Zero-window probing actively solicits feedback when passive waiting would deadlock forever.

---

## 6. Evidence Boundaries & Scope Limits
- CS144's Checkpoint 3 uses a simplified fixed `initial_RTO_ms` with exponential backoff rather than full RFC 6298 SRTT/RTTVAR estimation (`check3.txt`, Page 3 footnote 2).
- `TCPSender` in Checkpoint 3 implements flow control (respecting receiver `window_size`) and ARQ retransmission, but does **not** yet implement congestion control (`cwnd` / AIMD) or Fast Retransmit on 3 duplicate ACKs.
- `check4.txt` empirically measures round-trip delay and loss on real paths using ICMP `ping`, which may experience different router queueing or rate-limiting than TCP data packets.
