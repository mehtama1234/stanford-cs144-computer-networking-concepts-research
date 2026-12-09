# stanford-cs144-computer-networking-concepts-research — When a letter has no reply yet, how long should you wait before mailing another copy?

# Deep Survey: TCP Sender, Retransmission Timers, Exponential Backoff, and RTT Feedback

> **Domain:** `stanford-cs144-computer-networking-concepts-research` · **Theme 3 (Wave 1)** · **Fundamental Limit:** `feedback_or_delay`
> **Primary Local Sources:**
> - `raw-material/auto-ingested/check3.txt` (SHA-256 `0378f526663139b3…`, Pages 1–9)
> - `raw-material/auto-ingested/check4.txt` (SHA-256 `d9586f708aba5707…`, Pages 1–3)
> - `raw-material/auto-ingested/week-2-tcp.txt` (SHA-256 `b27c045555968b1e…`, Pages 3–4, 7–8)
> - `raw-material/auto-ingested/sp23-midterm-ans.txt` (SHA-256 `111af7bc3c729a52…`, Pages 2–3)

---

## 1. The Sender's Core Problem: Detecting Loss Across Delayed Feedback

A `TCPSender` reads bytes from an outbound `ByteStream`, slices them into segments up to `TCPConfig::MAX_PAYLOAD_SIZE` (~1,460 bytes), and transmits them into an unreliable datagram network (`check3.txt`, Pages 2, 5). Because the network gives **no explicit notification** when a packet is dropped, the sender must rely entirely on delayed cumulative acknowledgments (`ackno`) and receiver window advertisements (`window_size`) returning from the peer (`week-2-tcp.txt`, Pages 3–4; `check3.txt`, Page 2).

This creates an inherent **feedback-and-delay dilemma** (`check3.txt`, Page 3):
- **Wait too short (RTO too small):** The sender falsely declares a delayed packet lost and retransmits it prematurely, wasting link capacity and worsening congestion.
- **Wait too long (RTO too large):** A genuinely lost segment stalls the receiver's in-order `Reassembler` for the entire timeout duration, delaying byte delivery to the application.

Real Internet paths make this dilemma sharp: as `check4.txt` (Pages 2–3) demonstrates via hour-long ICMP ping traces (`ping -D -n -i 0.2`), real paths exhibit both **bursty packet loss** (positive loss autocorrelation at lags $k \in [-10, 10]$) and **time-correlated RTT variation** (wide gap between `MinRTT` and `MaxRTT`, visible in RTT CDFs and lag-1 scatter plots).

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

1. **Timer start:** Whenever a segment with nonzero sequence length is sent and the retransmission timer is not running, start it to expire after the current `RTO` milliseconds.
2. **Timer stop:** When all outstanding segments are acknowledged (`sequence_numbers_in_flight() == 0`), stop the timer.
3. **Timer expiration (`elapsed >= RTO`):**
   - Retransmit the **earliest** (lowest sequence number) outstanding segment.
   - **If `window_size > 0`:**
     - Increment `consecutive_retransmissions`.
     - **Double `RTO`** (`RTO *= 2`, so after $k$ consecutive timeouts $\text{RTO}_k = 2^k \cdot \text{initial\_RTO}$). This **exponential backoff** prevents the sender from flooding a congested or broken path (`check3.txt`, Page 4).
   - **If `window_size == 0`:** Do **not** double `RTO` and do **not** increment `consecutive_retransmissions` (the receiver is simply full, not experiencing network congestion).
   - Restart the timer for the (possibly doubled) `RTO`.
4. **New data acknowledged (`receive(msg)` with strictly larger `ackno`):**
   - Remove all outstanding segments whose entire sequence range is `< ackno`.
   - Reset `RTO = initial_RTO_ms`.
   - Reset `consecutive_retransmissions = 0`.
   - If any outstanding segments remain, restart the timer for `RTO`; otherwise stop it.

---

## 4. RTT Estimation Ambiguity (Karn's Algorithm) and Connection Teardown

In full RFC 6298 TCP (referenced in `check3.txt`, Page 3 footnote 2), senders dynamically update `RTO` from measured RTT samples. However, when a segment is **retransmitted** and an ACK later arrives for it, the sender faces **retransmission ambiguity (Karn's problem)**: it cannot tell whether the ACK was triggered by the *original* transmission (meaning true RTT is long) or the *retransmission* (meaning true RTT is short).
- Sampling RTT from retransmitted segments corrupts the RTT estimate—either underestimating RTT (causing spurious retransmission storms) or overestimating it.
- **Karn's rule** resolves this by refusing to take RTT samples from retransmitted segments and keeping the backed-off `RTO` until an unambiguous ACK for a non-retransmitted segment arrives.

Additionally, `check3.txt` (Pages 8–9) highlights the **Two Generals' Problem** at connection teardown: when both directions send `FIN`, the last ACK can be lost, so the peer that closes first must **linger** (`TIME_WAIT` / `wait_until_closed()`) before releasing port reservations.

---

## 5. Why This Bottoms Out in the `feedback_or_delay` Limit

Every `TCPSender` mechanism is a direct consequence of **delayed, lossy feedback**:
- Because feedback takes at least one `RTT` and can itself be dropped or delayed, the sender cannot instantly distinguish a **dropped packet** from a **temporarily delayed packet**.
- Exponential backoff ($2^k \cdot \text{RTO}_0$) trades slower recovery during severe loss bursts for protection against congestion collapse when feedback disappears.
- Zero-window probing actively solicits feedback when passive waiting would deadlock forever.

---

## 6. Evidence Boundaries & Scope Limits
- CS144's Checkpoint 3 uses a simplified fixed `initial_RTO_ms` with exponential backoff rather than full RFC 6298 SRTT/RTTVAR estimation (`check3.txt`, Page 3 footnote 2).
- `TCPSender` in Checkpoint 3 implements flow control (respecting receiver `window_size`) and ARQ retransmission, but does **not** yet implement congestion control (`cwnd` / AIMD) or Fast Retransmit on 3 duplicate ACKs.
- `check4.txt` empirically measures RTT and loss on real paths using ICMP `ping`, which may experience different router queueing or rate-limiting than TCP data packets.

---

# When a letter has no reply yet, how long should you wait before mailing another copy?

> **Status:** `draft_awaiting_meaning_review` · `claims_allowed: false` · **Everyday words:** reply, timer, wait, copy, probe

## Layer 1 — Everyday Puzzle & Plain Answer
**Puzzle:** When a sender gets no reply for a mailed packet, how should it decide when to resend without flooding a slow path or stalling on a lost packet?

Set a timer for the oldest unconfirmed packet and mail another copy only when the timer runs out. Double your wait after each missed reply so you do not flood a clogged road, and send a tiny probe if the receiver reports zero room. This breaks if you measure round-trip time from a resent copy, because you cannot tell which copy triggered the reply.

## 5-Rung Why-Ladder (Fundamental Limit: `feedback_or_delay`)
1. **What changed:** Tracked all unacknowledged nonzero-length segments in an outstanding queue guarded by a single deterministic retransmission timer that doubles RTO on each consecutive timeout (when window_size > 0), resets on new ackno progress, and probes zero-size windows with a 1-byte push.
2. **Why it helps:** Resending only the earliest unacknowledged segment on timeout guarantees eventual delivery despite silent packet drops, doubling RTO backs off load during sustained loss bursts, and zero-window probing elicits fresh receiver feedback to prevent permanent deadlock.
3. **Why that matters:** Prevents both indefinite stalling from lost packets and self-inflicted congestion storms when network feedback is delayed or missing.
4. **Simple picture:** Calling a friend across a noisy mountain valley: if you hear no echo after 2 seconds you shout once more, then wait 4 seconds, then 8 seconds so echoes do not pile up—and if they say 'hold on, hands full,' you gently tap every few seconds until they say they are ready.
5. **What would disprove it:** Inject a sudden RTT spike exceeding initial_RTO followed by a burst of drops; if a sender fails to double RTO on consecutive timeouts or samples RTT from ambiguous retransmissions, spurious retransmissions surge and throughput collapses.

## Layer 2 — Familiar Example, Break Point & Transfer Check
- **Familiar situation:** Confirming an RSVP by mail when postcards can get lost or delayed in transit: you set a reminder on your calendar for the earliest unanswered invite, double the reminder gap if two reminders go unanswered, and never guess mail transit speed from an invite you mailed twice.
- **Where the analogy breaks:** Mailed postcards carry discrete invitations, whereas TCP acknowledgments are cumulative over a continuous byte stream and also carry the receiver's current open buffer window in every reply.
- **Boundary / counterexample:** CS144 Checkpoint 3 uses a fixed initial_RTO_ms with exponential backoff rather than full RFC 6298 SRTT/RTTVAR tracking, and omits Fast Retransmit and congestion-window (cwnd) control.
- **Transfer puzzle:** A warehouse dispatches delivery vans to a store over a foggy mountain road where receipts can be delayed or lost. When a van's receipt is late, the dispatcher sends a second van with the same cargo, and 10 minutes later a receipt finally arrives. *Should the dispatcher use that receipt to estimate current road travel time, and what happens if the store calls to say its loading dock is full (zero space)?*
  - *Strong answer:* Refuses to update the travel-time estimate because the receipt could belong to either the first or second van (Karn's ambiguity), and sends periodic small probes without exponential congestion backoff when the dock is full so it learns when space opens.
  - *Common misconception:* Assumes the receipt must belong to the second van (making the road look falsely fast) and shrinks the timeout, triggering a cascade of duplicate vans.

## Layer 3 — Technical Names & Provenance
- **Technical names:** **Automatic Repeat Request (ARQ)** (keep resending unacknowledged segments until cumulative replies confirm every byte), **Retransmission Timeout (RTO)** (the countdown wait before resending the oldest unconfirmed segment), **Exponential backoff** (doubling RTO (2^k * initial_RTO) after each consecutive timeout under a nonzero window), **Zero-window probe** (1-byte segment sent when window_size is 0 so the receiver replies with updated room), **Karn's algorithm** (rule forbidding RTT updates from replies to retransmitted copies to avoid timing ambiguity)
- **Source:** `research/deep-surveys/03-tcp-sender-retransmission-and-rtt-feedback.md` (SHA-256: `c7b747734c8209d2…`)
- **What proof does not establish:** Does not prove optimal throughput under high-BDP paths without Fast Retransmit or SACK, nor does ICMP ping measurement in check4 prove identical queueing behavior for TCP flows.
