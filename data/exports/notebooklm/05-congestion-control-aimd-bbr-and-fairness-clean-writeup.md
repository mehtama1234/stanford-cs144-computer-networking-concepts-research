# Why do polite senders share a crowded road without a traffic cop, and what breaks when one cheats? — Clean Companion Writeup

> **Domain:** `stanford-cs144-computer-networking-concepts-research` · **Fundamental Limit:** `incentive_or_proxy_gap` · **Status:** `draft_awaiting_meaning_review`

## 1. Plain-Language Takeaway
**Puzzle:** How can independent senders share a narrow data pipe without a central traffic cop, and what breaks when one sender refuses to slow down?

Each sender tests the shared pipe by raising its pace slowly and cutting it in half at the first drop. Because every polite sender adds one small step and cuts by half, their shares move toward an even split. This balance breaks if one sender decides to cheat and ignores drops, or if the pipe drops messages from noise instead of crowding.

## 2. 5-Rung Why-Ladder
1. **What changed:** Senders enforce a second self-clocked congestion window (cwnd) alongside the receiver window, growing linearly by one segment per round trip (additive increase) and halving on inferred packet loss (multiplicative decrease) after an initial slow-start phase.
2. **Why it helps:** Adding a fixed step moves both flows up equally while halving shrinks the larger flow's window by more bytes than the smaller flow's, narrowing their absolute gap on every congestion cycle without requiring senders to know the link rate or flow count.
3. **Why that matters:** It addresses the incentive_or_proxy_gap limit because end hosts cannot directly observe router queues or other flows; they must rely on packet loss as a noisy proxy and on voluntary mutual compliance unless routers enforce per-flow queueing.
4. **Simple picture:** Two people pouring water into one shared funnel add one cup each turn until the funnel overflows, then both cut their pour in half; if one person refuses to cut back, the polite pourer gets pushed down to a trickle.
5. **What would disprove it:** Run two flows through a shared FIFO bottleneck: if replacing AIMD with multiplicative increase and multiplicative decrease (MIMD) still drove an unequal 80/20 split to Jain fairness near 1.0, or if an uncooperative non-backing-off flow failed to starve an AIMD peer, this explanation would be falsified.

## 3. Analogy & Where It Breaks
- **Familiar example:** Drivers merging onto a single-lane bridge speed up slowly when traffic flows and tap the brakes hard whenever brake lights flash ahead, letting separate lanes settle into a steady rhythm.
- **Where it breaks:** Drivers can see brake lights before a crash, whereas loss-based TCP senders only learn about crowding after a router buffer actually overflows and drops a packet, and uncooperative senders face no physical collision penalty.

## 4. Active-Recall Transfer Check
- **Scenario:** A neighborhood water main serves two houses with no meter per house. Both homeowners agree to open their taps one notch per minute and close them halfway whenever water pressure drops. A third resident installs a pump that stays wide open regardless of pressure.
- **Question:** *Predict what happens to the two polite homeowners' water share, and name what central guard is missing.*
- **Strong answer:** Predicts that the polite homeowners repeatedly halve their tap openings until they are starved by the unthrottled pump, and identifies per-house flow isolation (analogous to fair queueing) as the missing enforcement guard.
- **Common misconception:** Claims that pressure drops will automatically force the pump to share equally without any per-house valve or policing.
