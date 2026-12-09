# How do you track a never-ending line of packages when your ticket counter resets after a fixed limit? — Clean Companion Writeup

> **Domain:** `stanford-cs144-computer-networking-concepts-research` · **Fundamental Limit:** `boundary_constraint` · **Status:** `draft_awaiting_meaning_review`

## 1. Plain-Language Takeaway
**Puzzle:** How can a receiver track an endless stream of packages and stop a fast sender from overflowing its shelf when ticket numbers wrap back to zero?

Match each short ticket number to the full count closest to your current anchor position. Tell the sender both your next needed ticket and how much open room remains on your shelf, setting the far edge they may send. This breaks if packages in transit ever spread across half a full ticket loop, because two different laps look equally close to your anchor.

## 2. 5-Rung Why-Ladder
1. **What changed:** Mapped 64-bit absolute byte positions to 32-bit wrapping sequence numbers anchored at a random Initial Sequence Number (with SYN and FIN each occupying one sequence number) and paired each receiver acknowledgment with a 16-bit window_size advertisement.
2. **Why it helps:** Using the receiver's first unassembled byte as a local checkpoint resolves 32-bit wraparound in constant space, while advertising ackno and window_size restricts the sender to the exact byte range the receiver's buffer can currently hold.
3. **Why that matters:** Satisfies fixed 32-bit sequence and 16-bit window header width limits while still carrying arbitrarily long streams without overflowing receiver memory.
4. **Simple picture:** Reading a 12-hour wall clock to schedule deliveries: if you know it is currently 10:00 AM, a ticket marked '1:00' means 1:00 PM rather than 1:00 AM—as long as no package arrives more than six hours early or late.
5. **What would disprove it:** Unwrap a 32-bit sequence number whose true absolute offset from the checkpoint is 2^31 + 100 bytes; the unwrapper returns the wrong wrap epoch (off by 2^32), proving the half-cycle boundary limit.

## 3. Analogy & Where It Breaks
- **Familiar example:** A deli counter with a 100-number paper ticket roll (00 to 99) and a waiting area that holds 10 people: when the clerk is serving ticket 98, a customer holding ticket 02 clearly came after 98, and the clerk stops handing out new tickets past 08 until seated customers leave.
- **Where it breaks:** Deli tickets start at 00 and only represent customers, whereas TCP starts at a random 32-bit ISN and spends two extra ticket numbers on invisible start (SYN) and finish (FIN) control signals that are not payload bytes.

## 4. Active-Recall Transfer Check
- **Scenario:** A factory conveyor stamps each box with a 3-digit counter (000 to 999) that wraps back to 000 after 999. The inspection station's current anchor is box #1,995, and a side chute can hold at most 50 boxes.
- **Question:** *If a box stamped '010' arrives, which full box number is it, and how far ahead can boxes be in flight before the 3-digit stamp becomes ambiguous?*
- **Strong answer:** Identifies '010' as box #2,010 (closest to 1,995 across the 1,000-box wrap) and explains that ambiguity starts once in-flight spread reaches half the modulus (500 boxes).
- **Common misconception:** Treats '010' as an old duplicate from box #10 because 10 is numerically smaller than 995.
