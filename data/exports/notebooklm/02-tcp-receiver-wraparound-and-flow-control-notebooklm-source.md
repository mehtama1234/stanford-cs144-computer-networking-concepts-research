# stanford-cs144-computer-networking-concepts-research — How do you track a never-ending line of packages when your ticket counter resets after a fixed limit?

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
- **Before `SYN` arrives:** The receiver has no `ISN` (`zero_point`), so `ackno` is `std::nullopt` and incoming data without `SYN` cannot be mapped to stream indices.
- **On `SYN`:** Record `ISN = message.seqno`. Note that a single segment may carry `SYN`, payload, **and** `FIN` simultaneously (`check2.txt`, Page 7; `sp23-midterm-ans.txt`, Page 3 Q1(d), where Alice sends `SYN + "Good morning" + FIN` in one segment when window is 1000).
- **Stream index translation:** Unwrap `message.seqno` using `checkpoint = writer().bytes_pushed() + 1` (accounting for `SYN`). If `SYN` is not set and the unwrapped absolute seqno is `0`, it collides with `SYN` and is invalid. Otherwise, `stream_index = abs_seqno - 1 + (message.SYN ? 1 : 0)`.
- **RST handling:** If `message.RST` is set, mark the `ByteStream` with an error (`set_error()`).

### 3.2 Feedback to Sender (`send() -> TCPReceiverMessage`)
Every `TCPReceiverMessage` advertises two boundary signals (`check2.txt`, Pages 1, 6):
1. **`ackno` (left edge of receiver window):** If `SYN` has been received, `ackno = Wrap32::wrap(1 + bytes_pushed + (writer().is_closed() ? 1 : 0), isn)`. Note the `+1` for `SYN` and the additional `+1` once `FIN` has been fully assembled and the writer is closed.
2. **`window_size` (width of receiver window):** Equal to `min(writer().available_capacity(), UINT16_MAX)` (capped at `65,535` because the TCP header's window field is a 16-bit `uint16_t`, `check2.txt`, Page 6).
3. **Right edge:** `ackno + window_size` is the first index the receiver is unwilling to accept.

In `sp23-midterm-ans.txt` (Pages 2–3, Q1), this exact window arithmetic governs segment counts: with Alice advertising `window_size = 4` and Bob advertising `window_size = 3`, Bob's `SYN` consumes 1 of Alice's 4 window slots, leaving room for `"Hel"` (3 bytes) in Bob's first reply (`ackno = 11`), requiring 6 segments each instead of 2 and 1 when windows are 1000.

---

## 4. Why This Bottoms Out in the `boundary_constraint` Limit

Two hard fixed-width header boundaries shape the entire TCP receiver:
1. **32-bit sequence field ($2^{32}$ modulus):** Forces modular wraparound and makes unwrapping unambiguous **only** when in-flight offsets stay within $< 2^{31}$ bytes of the receiver's checkpoint.
2. **16-bit window field (`UINT16_MAX = 65,535`):** Bounds the advertised flow-control window (without TCP Window Scale options) and explicitly caps how many bytes the sender may have in flight before risking receiver buffer overflow.

---

## 5. Evidence Boundaries & Scope Limits
- CS144's `TCPReceiver` implements the base 16-bit `window_size` (`65,535` bytes) without RFC 7323 TCP Window Scaling or PAWS (Protection Against Wrapped Sequence numbers via TCP timestamps).
- `check2.txt` notes that `Wrap32::unwrap` resolves modular ambiguity via a local checkpoint; it does not prevent an old delayed packet from a previous wrap cycle (over $2^{32}$ bytes ago) from being mistakenly accepted if it lands inside the current active window.

---

# How do you track a never-ending line of packages when your ticket counter resets after a fixed limit?

> **Status:** `draft_awaiting_meaning_review` · `claims_allowed: false` · **Everyday words:** ticket, loop, anchor, room, edge

## Layer 1 — Everyday Puzzle & Plain Answer
**Puzzle:** How can a receiver track an endless stream of packages and stop a fast sender from overflowing its shelf when ticket numbers wrap back to zero?

Match each short ticket number to the full count closest to your current anchor position. Tell the sender both your next needed ticket and how much open room remains on your shelf, setting the far edge they may send. This breaks if packages in transit ever spread across half a full ticket loop, because two different laps look equally close to your anchor.

## 5-Rung Why-Ladder (Fundamental Limit: `boundary_constraint`)
1. **What changed:** Mapped 64-bit absolute byte positions to 32-bit wrapping sequence numbers anchored at a random Initial Sequence Number (with SYN and FIN each occupying one sequence number) and paired each receiver acknowledgment with a 16-bit window_size advertisement.
2. **Why it helps:** Using the receiver's first unassembled byte as a local checkpoint resolves 32-bit wraparound in constant space, while advertising ackno and window_size restricts the sender to the exact byte range the receiver's buffer can currently hold.
3. **Why that matters:** Satisfies fixed 32-bit sequence and 16-bit window header width limits while still carrying arbitrarily long streams without overflowing receiver memory.
4. **Simple picture:** Reading a 12-hour wall clock to schedule deliveries: if you know it is currently 10:00 AM, a ticket marked '1:00' means 1:00 PM rather than 1:00 AM—as long as no package arrives more than six hours early or late.
5. **What would disprove it:** Unwrap a 32-bit sequence number whose true absolute offset from the checkpoint is 2^31 + 100 bytes; the unwrapper returns the wrong wrap epoch (off by 2^32), proving the half-cycle boundary limit.

## Layer 2 — Familiar Example, Break Point & Transfer Check
- **Familiar situation:** A deli counter with a 100-number paper ticket roll (00 to 99) and a waiting area that holds 10 people: when the clerk is serving ticket 98, a customer holding ticket 02 clearly came after 98, and the clerk stops handing out new tickets past 08 until seated customers leave.
- **Where the analogy breaks:** Deli tickets start at 00 and only represent customers, whereas TCP starts at a random 32-bit ISN and spends two extra ticket numbers on invisible start (SYN) and finish (FIN) control signals that are not payload bytes.
- **Boundary / counterexample:** Base TCPReceiver caps window_size at 65,535 bytes (16-bit header field without Window Scale) and cannot distinguish a delayed packet from a previous 2^32 wrap cycle if it lands inside the active window.
- **Transfer puzzle:** A factory conveyor stamps each box with a 3-digit counter (000 to 999) that wraps back to 000 after 999. The inspection station's current anchor is box #1,995, and a side chute can hold at most 50 boxes. *If a box stamped '010' arrives, which full box number is it, and how far ahead can boxes be in flight before the 3-digit stamp becomes ambiguous?*
  - *Strong answer:* Identifies '010' as box #2,010 (closest to 1,995 across the 1,000-box wrap) and explains that ambiguity starts once in-flight spread reaches half the modulus (500 boxes).
  - *Common misconception:* Treats '010' as an old duplicate from box #10 because 10 is numerically smaller than 995.

## Layer 3 — Technical Names & Provenance
- **Technical names:** **Wrap32** (32-bit modular sequence-number wrapper type that converts to and from 64-bit absolute sequence numbers), **Initial Sequence Number (ISN)** (random 32-bit starting ticket number assigned to the SYN flag of a stream), **ackno** (left edge of the receiver window marking the next sequence number needed for reassembly), **window_size** (16-bit count of open buffer room beyond ackno (capped at UINT16_MAX = 65,535)), **SYN / FIN sequence consumption** (allocating one ticket number each to stream start and stream end so both are reliably acknowledged)
- **Source:** `research/deep-surveys/02-tcp-receiver-wraparound-and-flow-control.md` (SHA-256: `b7bc3adf1b0f92fe…`)
- **What proof does not establish:** Does not cover RFC 7323 TCP Window Scaling or PAWS timestamps for rejecting stale segments from prior wrap cycles on multi-gigabit links.
