# stanford-cs144-computer-networking-concepts-research — Collection: research-deep-surveys

> Auto-compiled by Signal-Desk Backfill Engine (`2026-12-13`) | Files: 8

## Source: `research/deep-surveys/01-byte-stream-reassembly.md`

# Deep Survey: Byte-Stream Abstraction and Bounded Out-of-Order Reassembly

> **Domain:** `stanford-cs144-computer-networking-concepts-research` · **Theme 1 (Wave 1)** · **Fundamental Limit:** `information`
> **Primary Local Sources:**
> - `raw-material/auto-ingested/check0.txt` (SHA-256 `cd8aaa61773771e8…`, Pages 3–6, 10–11)
> - `raw-material/auto-ingested/check1.txt` (SHA-256 `25bd175ac8f5506d…`, Pages 1, 4–7)
> - `raw-material/auto-ingested/week-1-reliability.txt` (SHA-256 `96068174b2269b86…`, Pages 2–6)
> - `raw-material/auto-ingested/week-2-tcp.txt` (SHA-256 `b27c045555968b1e…`, Pages 2–4, 7–8)
> - `raw-material/auto-ingested/21fa-midterm-ans.txt` (SHA-256 `726683283316e318…`, Pages 2, 4–5)

---

## 1. The Abstraction Gap: Best-Effort Datagrams vs. Reliable Byte Streams

The Internet does not natively provide reliable, ordered byte streams. As stated in `check0.txt` (Page 6) and `week-1-reliability.txt` (Page 2), the network layer only offers **"best-effort" delivery of Internet datagrams** (short packets up to roughly 1,500 bytes). Under best-effort delivery, any datagram may be:

1. **Lost completely**,
2. **Delivered out of order** (arriving after a datagram sent later),
3. **Duplicated** and delivered more than once,
4. **Altered** (corrupted) or **truncated** (mitigated at IP/UDP/TCP layers by header and data checksums, `week-2-tcp.txt`, Page 2).

By contrast, applications such as HTTP (`webget`), SMTP email, SSH, and file transfer want a **reliable bidirectional byte stream** (`check0.txt`, Pages 3–6; `week-1-reliability.txt`, Page 3): bytes written on one endpoint must emerge in the exact same sequence on the other endpoint, with an explicit finite ending (EOF), or else the module must signal failure (`week-1-reliability.txt`, Page 4).

Crucially, reliability does **not** require a reliable lower layer. As `21fa-midterm-ans.txt` (Page 4, Q3) highlights—pointing to QUIC running TCP-like reliability over UDP—reliability is built by end-host state machines that attach **sequence positions** to data excerpts and stitch them back together.

---

## 2. The In-Memory Flow-Controlled `ByteStream` (`check0.txt`, Pages 10–11)

Before touching the network, CS144 isolates the core local abstraction: a single-threaded, flow-controlled, finite `ByteStream` with a fixed memory `capacity` (in bytes).

### 2.1 Writer and Reader Contracts
From `check0.txt` (Page 11):
- **Writer interface:**
  - `push(data)`: appends bytes up to `available_capacity()`. Excess bytes beyond capacity are not accepted.
  - `close()`: signals end-of-input; no further bytes can be written.
  - `is_closed()`, `available_capacity()`, `bytes_pushed()` (cumulative `uint64_t` count).
- **Reader interface:**
  - `peek()`: returns a `std::string_view` of the next readable bytes without removing them.
  - `pop(len)`: removes `len` bytes from the front of the buffer, freeing capacity for the writer.
  - `is_finished()` (closed **and** all pushed bytes have been popped), `has_error()`, `bytes_buffered()`, `bytes_popped()`.

### 2.2 Stream Length vs. Memory Capacity Invariant
A foundational distinction in `check0.txt` (Page 11) is that **capacity bounds instantaneous memory occupancy, not total stream length**:
- At every instant: `bytes_buffered() + available_capacity() == capacity`, and `bytes_buffered() == bytes_pushed() - bytes_popped()`.
- Even a 1-byte capacity `ByteStream` can carry a stream up to $2^{64}$ bytes long (`check0.txt`, Page 11 footnote 4), provided the reader drains bytes as the writer pushes them.
- Performance target in CS144: `> 0.1 Gbit/s` acceptable, with well-designed buffers exceeding `10 Gbit/s` (`check0.txt`, Page 11).

---

## 3. Out-of-Order Stitching: The `Reassembler` (`check1.txt`, Pages 4–6)

Because a TCP sender slices its byte stream into segments (at most ~1,460 payload bytes per datagram) that can arrive out of order, partially overlapping, or duplicated, the receiver needs a `Reassembler` sitting directly in front of the `ByteStream` writer (`check1.txt`, Page 4).

### 3.1 Interface and Indexing
- Every byte in the stream has a unique 64-bit `stream index` starting at `0`.
- `insert(uint64_t first_index, std::string data, bool is_last_substring)` feeds an excerpt into the `Reassembler`.
- `count_bytes_pending()` reports how many unassembled bytes are currently stored inside the `Reassembler`.
- The `Reassembler` uses **only** the `Writer` side of the `ByteStream`; the application uses the `Reader` side (`check1.txt`, 

## Source: `research/deep-surveys/02-tcp-receiver-wraparound-and-flow-control.md`

# Deep Survey: TCP Receiver, 32-Bit Sequence Wraparound, and Flow Control

> **Domain:** `stanford-cs144-computer-networking-concepts-research` · **Theme 2 (Wave 1)** · **Fundamental Limit:** `boundary_constraint`
> **Primary Local Sources:**
> - `raw-material/auto-ingested/check2.txt` (SHA-256 `2de9a21b29b903d7…`, Pages 1–7)
> - `raw-material/auto-ingested/week-2-tcp.txt` (SHA-256 `b27c045555968b1e…`, Pages 7–8)
> - `raw-material/auto-ingested/sp23-midterm-ans.txt` (SHA-256 `111af7bc3c729a52…`, Pages 2–3)

---

## 1. The Header Boundary Problem: Fitting Unbounded Streams into 32 Bits

In `check1.txt`, the `Reassembler` indexes every byte with a 64-bit unsigned integer (`uint64_t`) starting at `0`. At 100 Gbit/s, a 64-bit counter takes nearly 50 years to overflow (`check2.txt`, Page 3 footnote 1). However, TCP headers have a strict fixed-width **32-bit sequence number (`seqno`)** field (`check2.txt`, Page 3). At 100 Gbit/s, $2^{32}$ bytes (4 GiB) wraps around in **about one-third of a second** (`check2.txt`, Page 3 footnote 1).

This fixed 32-bit header boundary introduces three protocol complexities documented in `check2.txt` (Page 3):
1. **Modular wraparound:** After sequence number $2^{32} - 1$, the next sequence number is $0$ (arithmetic modulo $2^{32}$).
2. **Random Initial Sequence Number (ISN):** Streams do not start at `0` on the wire; each direction picks a random 32-bit ISN to avoid confusion with delayed segments from prior connections between the same endpoints.
3. **SYN and FIN consume sequence space:** To make stream start and stream end reliable (not just payload bytes), the `SYN` flag occupies 1 sequence number (at the ISN) and the `FIN` flag occupies 1 sequence number immediately after the last payload byte (`check2.txt`, Page 3; `week-2-tcp.txt`, Page 7).

---

## 2. Three Coordinate Systems and `Wrap32` Conversion (`check2.txt`, Pages 3–4)

CS144 cleanly separates three indexing spaces (`check2.txt`, Page 4):

| Representation | Starts At | Includes SYN / FIN? | Bit Width & Behavior |
|---|---|---|---|
| **Sequence Number (`seqno`, `Wrap32`)** | Random `ISN` | Yes | 32-bit, wraps mod $2^{32}$ |
| **Absolute Sequence Number (`uint64_t`)** | `0` | Yes | 64-bit, non-wrapping |
| **Stream Index (`uint64_t`)** | `0` | No (data bytes only) | 64-bit, non-wrapping |

For the 3-byte stream `"cat"` with $\text{ISN} = 2^{32} - 2$ (`check2.txt`, Page 4):
- `SYN`: seqno $2^{32}-2$, abs seqno `0`, no stream index.
- `'c'`, `'a'`, `'t'`: seqnos $2^{32}-1, 0, 1$; abs seqnos `1, 2, 3`; stream indices `0, 1, 2`.
- `FIN`: seqno `2`, abs seqno `4`, no stream index.

### 2.1 Exact `wrap` and `unwrap` Mechanics
- **`Wrap32::wrap(uint64_t n, Wrap32 zero_point)`:**
  $$\text{seqno} = (\text{zero\_point} + n) \bmod 2^{32}$$
- **`Wrap32::unwrap(Wrap32 zero_point, uint64_t checkpoint)`:**
  Because a single 32-bit `seqno` maps to infinitely many 64-bit absolute sequence numbers separated by $2^{32}$ (e.g., $17, 2^{32}+17, 2\cdot 2^{32}+17, \dots$), `unwrap` requires a 64-bit `checkpoint` known to be near the true absolute index (in `TCPReceiver`, the first unassembled byte index).
  - Compute the signed 32-bit modular offset from `wrap(checkpoint, zero_point)` to `seqno`.
  - Add that signed offset to `checkpoint`, clamping against underflow below `0` (if `checkpoint + signed_offset < 0`, add $2^{32}$).
  - This guarantees the returned 64-bit absolute sequence number is the **unique closest** representative to `checkpoint`—**provided** the true distance $|n - \text{checkpoint}| < 2^{31}$.

### 2.2 The $2^{31}$ Ambiguity Limit (Nyquist-Style Modular Boundary)
If an arriving segment's true absolute sequence number differs from `checkpoint` by **more than $2^{31}$ bytes** (half the 32-bit modulus), `unwrap` maps it to the **wrong wrap epoch** (off by $\pm 2^{32}$). Therefore, the 32-bit sequence space imposes a hard **boundary constraint**: at any instant, the distance between the oldest unacknowledged/unassembled byte and any valid in-flight byte must stay strictly below $2^{31}$ bytes.

---

## 3. `TCPReceiver` Flow Control: `ackno` and `window_size` (`check2.txt`, Pages 1, 5–7)

The `TCPReceiver` connects the wire format (`TCPSenderMessage` / `TCPReceiverMessage`) to the `Reassembler` without duplicating state (`check2.txt`, Page 7):

### 3.1 Receiving Segments (`receive(TCPSenderMessage)`)
- **Before `SYN` arrives:** The receiver has no `ISN` (`zero_point`), so `ackno` is `std::nullopt` and incoming data without `SYN` canno

## Source: `research/deep-surveys/03-tcp-sender-retransmission-and-rtt-feedback.md`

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
   - **If `window_size == 0`:** Do **not** double `RTO` and do **not** increment `consecutive_retransmissions` (the receiver is simply full, not experiencing network 

## Source: `research/deep-surveys/04-packet-switching-buffers-and-queueing.md`

# Deep Survey: Packet Switching, Router Buffers, Queueing Delay, and Scheduling

> **Domain:** `stanford-cs144-computer-networking-concepts-research` · **Theme 4 (Wave 1)** · **Fundamental Limit:** `waiting_or_movement`
> **Primary Local Sources:**
> - `raw-material/auto-ingested/week-3-packet-switching-a.txt` (SHA-256 `b97fb8893c955338…`, Pages 1–58)
> - `raw-material/auto-ingested/21fa-midterm-ans.txt` (SHA-256 `726683283316e318…`, Pages 9–15)
> - `raw-material/auto-ingested/sp23-midterm-ans.txt` (SHA-256 `111af7bc3c729a52…`, Pages 4–5)

---

## 1. End-to-End Delay Decomposition (`week-3-packet-switching-a.txt`, Pages 3–8)

In a store-and-forward packet-switched network, a packet of length $p$ bits crossing links $i = 1, \dots, H$ (each with length $l_i$, propagation speed $c_i$, link rate $r_i$, and queueing delay $Q_i(t)$ at switch $i$) experiences total one-way end-to-end delay (`week-3-packet-switching-a.txt`, Page 8; `21fa-midterm-ans.txt`, Pages 12–13):

$$t = \sum_{i} \left(\frac{p}{r_i} + \frac{l_i}{c_i} + Q_i(t)\right)$$

Each term reflects a distinct physical constraint:
1. **Propagation delay ($t_l = l_i / c_i$):** Time for a single bit to traverse the physical medium at speed $c$ (e.g., $5\,\text{ms}$ over $1{,}000\,\text{km}$ of optical fiber at $c = 2 \times 10^8\,\text{m/s}$, `week-3-packet-switching-a.txt`, Page 3).
2. **Transmission / serialization delay ($t_p = p / r_i$):** Time to push all $p$ bits onto a link of rate $r_i$. In store-and-forward switches, the entire packet must arrive before forwarding begins (`sp23-midterm-ans.txt`, Page 4 Q2(a)–(b)).
3. **Queueing delay ($Q_i(t)$):** Time a packet waits in a router's output buffer behind earlier packets. Unlike propagation and serialization, $Q_i(t)$ is **dynamic and variable**, causing packet delay variation (e.g., ~50 ms variation on Stanford–Princeton vs. ~200 ms on Stanford–Tsinghua, `week-3-packet-switching-a.txt`, Page 9).

When two back-to-back packets of size $p = 10\,\text{kbit}$ cross $r_1 = 10\,\text{Mbit/s}$ into a slower link $r_2 = 1\,\text{Mbit/s}$ (`sp23-midterm-ans.txt`, Page 4 Q2(b)–(c)), packet 2 finishes arriving at the router $1\,\text{ms}$ after packet 1, but packet 1 takes $10\,\text{ms}$ to leave on $r_2$, forcing packet 2 to wait $p/r_2 - p/r_1 = 9\,\text{ms}$ in the queue.

---

## 2. Deterministic Queue Model and Buffer Occupancy (`week-3-packet-switching-a.txt`, Pages 11–15)

CS144 models a router output queue using two cumulative, non-decreasing curves:
- $A(t)$: cumulative bytes (or packets) arrived by time $t$.
- $D(t)$: cumulative bytes (or packets) departed by time $t$, with $A(t) \ge D(t)$ and maximum departure slope equal to link rate $R$.

From `week-3-packet-switching-a.txt` (Page 13):
- **Instantaneous queue occupancy** is the vertical distance: $Q(t) = A(t) - D(t)$.
- **FCFS (FIFO) queueing delay** $d(t)$ for a byte arriving at time $t$ is the horizontal distance between $A(t)$ and $D(t)$.
- In steady state, average occupancy $\bar{Q}$, average arrival rate $\lambda$, and average queueing delay $\bar{d}$ obey **Little's Law** ($\bar{Q} = \lambda \bar{d}$): deeper standing queues translate directly into proportionally higher waiting time.
- **Store-and-forward vs. cut-through** (`week-3-packet-switching-a.txt`, Pages 14–15): For a 500-bit packet arriving every $1\,\text{s}$ at $10\,\text{kb/s}$ onto a $1\,\text{kb/s}$ link, store-and-forward yields average occupancy $137.5\,\text{bits}$ while cut-through yields $112.5\,\text{bits}$.

---

## 3. Buffer Sizing, Bandwidth-Delay Product (BDP), and Bufferbloat

A router buffer absorbs transient bursts so the bottleneck link stays busy, but **oversizing a FIFO drop-tail buffer creates standing queueing delay ("bufferbloat")** without increasing throughput.

### 3.1 The 1-BDP Rule for a Single AIMD Flow (`21fa-midterm-ans.txt`, Pages 14–15; `sp23-midterm-ans.txt`, Page 5)
Consider a single TCP AIMD sender (halving its window on loss: $W_{\min} = W_{\max}/2$) over a bottleneck link of rate $r_2$ and minimum round-trip time $\text{MinRTT}$:
- The **Bandwidth-Delay Product** is $\text{BDP} = r_2 \times \text{MinRTT}$ (e.g., $1\,\text{Mbit/s} \times 300\,\text{ms} = 300\,\text{kbit}$ in `sp23-midterm-ans.txt`, Page 5 Q3(a)).
- To keep the bottleneck link 100% utilized immediately after a multiplicative halving, we need $W_{\min} = \text{BDP}$ and therefore $W_{\max} = 2\,\text{BDP}$ (`sp23-midterm-ans.txt`, Page 5 Q3(b)–(c); `21fa-midterm-ans.txt`, Page 15 Q7(g)–(i)).

## Source: `research/deep-surveys/05-congestion-control-aimd-bbr-and-fairness.md`

# Deep Survey 05: Congestion Control, AIMD, Rate/Delay Probing, and Fairness

## Provenance & Verified Local Sources
- `raw-material/auto-ingested/week-4-why-congestion-control.txt` (CS144 Week 4: *Why congestion control?*)
- `raw-material/auto-ingested/week-4-what-congestion-control.txt` (CS144 Week 4: *What congestion control?*)
- `raw-material/auto-ingested/week-4-how-congestion-control.txt` (CS144 Week 4: *How congestion control?*)
- `raw-material/auto-ingested/21fa-final-ans.txt` (CS144 Fall 2021 Final Exam Answers — Q3 *Throughput of TCP Flows*, Q4 *Adaptive Bitrate Algorithm*)
- `raw-material/auto-ingested/sp23-final-ans.txt` (CS144 Spring 2023 Final Exam Answers — Q3c *UDP congestion control*, Q5a *Tunneling UDP inside TCP*, Q8 *Fairness*)

---

## 1. The Core Problem: Flow Control Is Not Congestion Control
TCP provides a flow-controlled, reliable, bidirectional byte stream (`week-4-why-congestion-control.txt`, p. 2). Flow control only protects the **receiver's buffer** via the receiver-advertised window, which caps the number of outstanding (sent, not yet acknowledged or judged lost) bytes (`week-4-why-congestion-control.txt`, p. 8).

If the receiver advertises a very large window, a sender can inject segments faster than an intermediate bottleneck router can drain them. From the sender's perspective, packets in flight sit in one of three places (`week-4-why-congestion-control.txt`, p. 4; `week-4-what-congestion-control.txt`, p. 3):
1. In the bottleneck router's queue.
2. In transit on the physical link.
3. At the receiver, with the acknowledgment in transit back to the sender.

When senders exceed the bottleneck capacity, router queues overflow and drop packets. Senders must retransmit the same bytes repeatedly. Two pathologies emerge (`week-4-why-congestion-control.txt`, p. 10):
- **Congestion collapse**: High demand and heavy retransmission load produce little or no useful work (goodput collapses).
- **Starvation and unfairness**: Aggressive flows seize bottleneck capacity and starve other flows sharing the same links.

---

## 2. The Ideal Window and the Lack of Omniscience
To protect the network, TCP adds a second window maintained by the sender: the **congestion window (`cwnd`)**. The sender respects the tighter of the receiver's window and `cwnd` (`week-4-what-congestion-control.txt`, p. 5).

Using a window rather than an open-loop sending rate gives TCP **self-clocking**: a new byte can be sent only when a previous byte is acknowledged (or judged lost). Even a 1% error in an open-loop sending rate causes unbounded queue growth or underutilization, whereas a window naturally paces transmissions to the bottleneck's ACK return rate (`week-4-what-congestion-control.txt`, p. 5).

The ideal number of outstanding bytes is the **Bandwidth-Delay Product (BDP)** (`week-4-what-congestion-control.txt`, pp. 6–7):
- Example from CS144: `(5 Mbit/s) × (100 ms) = 62.5 kilobytes`.
- At `cwnd = BDP`, a single flow keeps the bottleneck link 100% busy with **zero bytes queued** in the router.
- With `N` flows sharing a bottleneck, each flow's ideal window is `BDP / N`.
- The "no loss" window is anything strictly less than `BDP + max_queue_size`.

However, an end-host TCP sender is **not omniscient** at runtime (`week-4-what-congestion-control.txt`, p. 8; `week-4-how-congestion-control.txt`, p. 4). It does not know:
1. The bottleneck link rate.
2. The minimum RTT without queueing.
3. The number of other flows currently contending for the same bottleneck.

---

## 3. Fairness Objectives: Dividing a Limited Pie
In CS144, congestion control is framed as **decentralized resource allocation** (`week-4-why-congestion-control.txt`, p. 22). Even with omniscience, there is no single "obvious" allocation when multi-hop flows compete with single-hop flows.

CS144 compares concrete allocations on a two-link topology where Flow `A` crosses link `x–y`, Flow `B` crosses link `y–z`, and Flow `C` crosses both links (`week-4-why-congestion-control.txt`, p. 18; `sp23-final-ans.txt`, Q8, p. 10):

| Objective | `week-4` Example (links 20 & 10) `(A, B, C) -> Total` | `sp23-final` Q8 (links 6 & 6) `(A, B, C)` | Principle |
| :--- | :--- | :--- | :--- |
| **Max Utilization** | `(20, 10, 0) -> 30` | `(6, 6, 0)` | Maximize total throughput; starves multi-hop flow `C`. |
| **Max-Min Fair** | `(15, 5, 5) -> 25` | `(3, 3, 3)` | Make the worst-off flow as good as possible. |
| **Proportionally Fair** | `(16, 6, 4) -> 26` | `(4, 4, 2)` | Maximize sum o

## Source: `research/deep-surveys/06-arp-link-layer-and-network-interface.md`

# Deep Survey 06: ARP, the Link Layer, and the Network Interface

## Provenance & Verified Local Sources
- `raw-material/auto-ingested/check5.txt` (CS144 Lab Checkpoint 5: *Down the stack — the network interface*)
- `raw-material/auto-ingested/21fa-final-ans.txt` (CS144 Fall 2021 Final Exam Answers — Q1 *Accessing a Website*, Q2 *Home networking*)
- `raw-material/auto-ingested/sp23-final-ans.txt` (CS144 Spring 2023 Final Exam Answers — Q1 *Applications* protocol sequence, Q10 *Elasticity Buffers*)

---

## 1. Bridging Two Addressing Worlds
An Internet host or router operates across two distinct addressing layers (`check5.txt`, pp. 1–3):
- **Internet layer (IP)**: Global 32-bit IPv4 datagrams that travel end-to-end across multiple hops around the world.
- **Link layer (Ethernet)**: Local Ethernet frames that travel exactly **one hop** over a physical or virtual link (such as `eth0`, `eth1`, `wlan0`, or a Linux TAP device).

CS144 contrasts three encapsulation boundaries (`check5.txt`, pp. 1–3):
1. **TCP-in-UDP-in-IP** (`UDPSocket`): The OS kernel writes UDP, IP, and Ethernet headers and enforces port/address isolation between applications.
2. **TCP-in-IP** (Linux `TUN` device): The application constructs full IP datagrams; the kernel resolves next-hop Ethernet addresses and sends Ethernet frames.
3. **TCP-in-IP-in-Ethernet** (Linux `TAP` device): The application itself implements the **NetworkInterface**, translating outbound IP datagrams into raw Ethernet frames and parsing inbound Ethernet frames back into IP datagrams.

Crucially, the exact same `NetworkInterface` abstraction sits at the bottom of a host's TCP/IP stack (underneath `TCPConnection`) AND inside every port of an IP router (`check5.txt`, Figure 1, p. 2).

---

## 2. Ultimate Destination vs. Next-Hop Address
A frequent conceptual error highlighted in `check5.txt` (footnote 1, p. 4) is confusing the **ultimate destination IP** inside the IP datagram header with the **next-hop IP** passed to `NetworkInterface::send_datagram(dgram, next_hop)`.
- The IP header carries the final destination (e.g., a remote web server).
- The `NetworkInterface` cares *only* about the `next_hop` IP address (e.g., the local first-hop default router) because Ethernet frames only cross a single link.

This ordering is tested directly in `21fa-final-ans.txt` (Q1, pp. 2–5) and `sp23-final-ans.txt` (Q1, pp. 2–3): when all caches are cold and a user visits a website, the machine's **very first packets** on the wire (after DHCP configures its IP, default router IP, and DNS server IP) are an **ARP broadcast request** (`G`) asking for the Ethernet address of the first-hop router and the router's **ARP reply** (`H`)—*before* DNS (`F`, `I`), TCP SYN/SYN-ACK/ACK (`B`, `A`, `C`), or HTTP (`D`, `E`) can even leave the local link.

---

## 3. Address Resolution Protocol (ARP) as Expiring Soft State
In Checkpoint 5, `NetworkInterface` maintains an IP-to-Ethernet mapping cache as **soft state**: it speeds up forwarding, but if the interface restarts or the mapping expires, the mapping is regenerated automatically without breaking correctness (`check5.txt`, pp. 3–4).

The three methods of `NetworkInterface` specify the exact state machine (`check5.txt`, pp. 4–5):

1. **`send_datagram(InternetDatagram dgram, const Address &next_hop)`**:
   - **Cache hit**: If the Ethernet address for `next_hop` is already cached and unexpired, immediately wrap the serialized IPv4 datagram in an Ethernet frame (`type = EthernetHeader::TYPE_IPv4`) and call `transmit()`.
   - **Cache miss**: Queue the datagram waiting for `next_hop`. If no ARP request for that same IP was sent within the last **5 seconds**, broadcast an ARP request (`EthernetHeader::TYPE_ARP`) to the Ethernet broadcast address asking who owns `next_hop`.
   - **Rate-limit throttling**: If an ARP request for `next_hop` was already sent within the last 5 seconds, do **not** send a duplicate request—simply queue the datagram and wait for the reply.
   - **Pending queue expiration**: Per `check5.txt` Q&A (p. 5), the interface should not hold queued datagrams beyond the 5-second ARP retry window if no reply ever arrives.

2. **`recv_frame(const EthernetFrame &frame)`**:
   - **Destination filtering**: Ignore any frame whose destination Ethernet address is neither our own `ethernet_address_` nor the Ethernet broadcast address.
   - **IPv4 payload (`TYPE_IPv4`)**: Parse as `InternetDatagram`; if valid, push onto `datagrams_received_`.
   - **ARP payload (`T

## Source: `research/deep-surveys/07-ip-routing-lpm-and-bgp-internet.md`

# Deep Survey 07: IP Routing, Longest-Prefix Match, and the BGP Internet

## Provenance & Verified Local Sources
- `raw-material/auto-ingested/check6.txt` (CS144 Lab Checkpoint 6: *Building an IP router*)
- `raw-material/auto-ingested/check7.txt` (CS144 Lab Checkpoint 7: *Making an Internet + something creative*)
- `raw-material/auto-ingested/routing-intro.txt` (CS144 Lecture Handout: *Internet Routing & BGP*)
- `raw-material/auto-ingested/sp23-final-ans.txt` (CS144 Spring 2023 Final Exam Answers — Q9 *Routing & Bellman-Ford convergence*)

---

## 1. Data Plane vs. Control Plane and the Router Abstraction
An IP router connects multiple `NetworkInterface` ports and forwards arriving IP datagrams from an inbound interface to an outbound interface and next hop (`check6.txt`, pp. 1–2). CS144 cleanly separates:
- **Forwarding (Data Plane, Checkpoint 6)**: Following an existing routing table for every arriving datagram.
- **Routing (Control Plane, Lectures & Exams)**: Running distributed protocols—such as Bellman-Ford/RIP, OSPF (IGPs), or BGP—to populate the routing table (`check6.txt`, p. 1).

A defining architectural strength of the Internet is the **layer boundary** inside the router (`check6.txt`, p. 4): the `Router` class knows only IP datagrams and `NetworkInterface` objects. It knows nothing about TCP, ARP, Ethernet framing, or payload meaning.

---

## 2. Longest-Prefix Match (LPM) and TTL Loop Prevention
Destinations on the Internet are aggregated into **routing prefixes** (CIDR blocks), such as `18.0.0.0/8` (first 8 bits fixed, `2^24` addresses) or `18.31.0.0/17` (first 17 bits fixed, `2^15` addresses), which may be recursively subdivided (`routing-intro.txt`, pp. 12–13).

In Checkpoint 6 (`check6.txt`, pp. 3–4, 6), each routing table entry is a **match-action rule** added via `add_route(route_prefix, prefix_length, next_hop, interface_num)`:
1. **Match**: Compare the most-significant `prefix_length` bits (`0 <= prefix_length <= 32`) of the datagram's destination IP with `route_prefix`. (A subtle implementation hazard noted in `check6.txt`, p. 6: shifting a 32-bit integer by 32 bits is undefined behavior in C/C++, so `prefix_length == 0`—the default route `0.0.0.0/0`—must be handled explicitly.)
2. **Longest-Prefix Match**: Among all matching routes, select the entry with the **largest `prefix_length`** (most specific rule). If no route matches, drop the datagram.
3. **TTL Check & Decrement**: If the datagram's Time-to-Live (`TTL`) is already `0`, or becomes `0` after decrementing by 1, drop the datagram. This enforces a hard hop-count ceiling against transient forwarding loops.
4. **Action**: If `next_hop` is empty (directly attached subnet), forward to the datagram's destination IP on `interface(interface_num)`; otherwise forward to `next_hop` on `interface(interface_num)`.

In Checkpoint 7 (`check7.txt`, pp. 2–5), students assemble these routers (`fun_router`) and full-stack hosts (`tcp_eth_udp`) into a virtual multi-router Internet encapsulated as `IP-in-Ethernet-in-UDP-in-IP`, recreating the 1969 ARPANET UCLA (`80.6.5.4`) to Stanford (`50.9.8.7`) connection ("LO") before interconnecting dozens of student-run networks.

---

## 3. Intra-Domain Distance-Vector Routing and Convergence Limits
Within a single network, routers can compute lowest-cost paths using distributed **Bellman-Ford (distance-vector)** updates (`sp23-final-ans.txt`, Q9, pp. 11–12), where routers exchange distance vectors with neighbors in lock-step rounds. On the 8-router graph in `sp23-final-ans.txt` Q9, starting from infinity, the network converges in 4 rounds to the final shortest-path tables (with diameter cost 14 between routers `D` and `E`, and minimum cut of 2 links).

However, naive distance-vector routing suffers from the **count-to-infinity** pathology when a link fails: neighbors only advertise scalar distances without revealing *which nodes* are on the path, so two neighbors can mutually route through each other while incrementing costs step-by-step toward infinity. Techniques such as **split-horizon** and **poison-reverse** mitigate 2-node loops, while inter-domain routing solves loop detection structurally by advertising the entire path.

---

## 4. Inter-Domain Routing: Autonomous Systems, Economics, and BGP
At global scale, the Internet is not a single hierarchy; it is a loosely coordinated federation of thousands of independently managed **Autonomous Systems (ASes)**, each identified by a unique ASN (originally 16-bit, now 3

## Source: `research/deep-surveys/08-internet-security-tls-and-trust-boundaries.md`

# Deep Survey 08: Internet Security, TLS, and Trust Boundaries

## Provenance & Verified Local Sources
- `raw-material/auto-ingested/winstein-bad-attitude-guide-8april2016.txt` (Keith Winstein: *The Bad-Attitude Guide to Computer Security*)
- `raw-material/auto-ingested/21fa-final-ans.txt` (CS144 Fall 2021 Final Exam Answers — Q5 *TLS*)
- `raw-material/auto-ingested/sp23-final-ans.txt` (CS144 Spring 2023 Final Exam Answers — Q1 *Applications*, Q2 *Checksums vs. MAC/AEAD*)
- `raw-material/auto-ingested/routing-intro.txt` (CS144 Lecture Handout: *Internet Routing & BGP*, pp. 56–61 — *Lack of authentication in BGP* & Amazon/MyEtherWallet hijack)

---

## 1. Accidental Errors vs. Malicious Adversaries: Checksums vs. MAC/AEAD
Standard Internet headers (IP, UDP, TCP) include checksums, but checksums provide **zero protection against an active attacker** (`sp23-final-ans.txt`, Q2, p. 3). An adversary on the network path can alter the payload and recompute a matching checksum (or craft modifications that leave the checksum unchanged).

To preserve integrity against intentional tampering, protocols use a **Message Authentication Code (MAC)** or an **Authenticated Encryption with Associated Data (AEAD)** cipher—such as AES-OCB in Mosh (`winstein-bad-attitude-guide-8april2016.txt`, p. 6)—which relies on a **shared secret session key** known only to the sender and receiver (`sp23-final-ans.txt`, Q2, p. 3). Without that secret key, an on-path attacker cannot forge a valid authentication tag for a modified payload.

---

## 2. TLS Trust Model and Exact Compromise Boundaries
TLS runs on top of TCP to establish an encrypted, integrity-protected byte stream (`sp23-final-ans.txt`, Q1, p. 2; `check5.txt`, Figure 1, p. 2). During the handshake, a server presents a **certificate** binding its domain name to its **public key**, signed by a **Certification Authority (CA)** trusted by the client's browser (`sp23-final-ans.txt`, Q1, pp. 2–3).

`21fa-final-ans.txt` (Q5, pp. 13–16) maps the exact blast radius of four compromise scenarios against an on-path attacker:
1. **Attacker obtains server's public certificate**: Can do **nothing**—the certificate is public.
2. **Attacker steals server's current private key**: Can impersonate the server, decrypt current and (without forward secrecy) past sessions, and replay/forge traffic.
3. **Server deletes session key but keeps the same public/private key pair**: Does **not** stop the attacker, who still holds the private key.
4. **Server rotates to a brand-new key pair and certificate**: Stops future impersonation and future decryption, though past traffic recorded under the old non-PFS key pair remains decryptable.
5. **Attacker steals ANY trusted CA's private key**: Cannot decrypt past sessions (lacks the server's private key), **but can forge a valid certificate to impersonate any website** to any user whose browser trusts that CA.

---

## 3. Winstein's Critique: Complexity, CAs, Incentives, and Blind Spots
Keith Winstein's *Bad-Attitude Guide to Computer Security* (`winstein-bad-attitude-guide-8april2016.txt`) exposes how real-world security fails not merely from missing math, but from **protocol bloat, weak trust proxies, and misaligned vendor incentives**:

- **Committee Complexity & Logic Bugs Over Memory Safety** (pp. 6–20): During Mosh's lifetime, TLS and SSH suffered major vulnerabilities (`goto fail`, `GnuTLS verify`, `Heartbleed`, `Lucky Thirteen`, `BEAST`, `CRIME`, `POODLE`, `FREAK`, `Logjam`, RC4 attacks, plus SSH auth/trust bugs). Only a small minority (`Heartbleed`, 2 SSH bugs) would have been prevented by memory safety; most were protocol and verification logic flaws caused by feature bloat. Mosh's minimal UDP + AES-OCB design omitted TLS, cipher negotiation, public-key crypto, replay caches, and root privileges.
- **HTTPS's Weak Promise & Browser Incentive Gaps** (pp. 23–29): HTTPS promises only that *one of ~173 root CAs* once attested to domain control, and provides no post-download proof of file authorship. Worse, when sites attempt **certificate pinning** (HSTS or hardcoded browser pins), browsers still allow locally installed "private" root CAs (used by corporate virus-scanning middleboxes) to MITM sessions without a persistent warning—because a browser that breaks corporate firewalls risks losing market share.
- **Unconfirmed Forward Secrecy** (pp. 36–38): Forward secrecy requires a ratchet at time `t` and a key-deletion event at time `u`, after which key compromise cannot dec
