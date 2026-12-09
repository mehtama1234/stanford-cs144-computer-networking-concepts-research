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
