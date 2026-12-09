# stanford-cs144-computer-networking-concepts-research — Why do polite senders share a crowded road without a traffic cop, and what breaks when one cheats?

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
| **Proportionally Fair** | `(16, 6, 4) -> 26` | `(4, 4, 2)` | Maximize sum of `log(throughput)`; improving one flow by `x` cannot harm another by `> 1/x`. |

Other group objectives noted in CS144 include **alpha-fairness**, minimizing **flow completion time** (average download), minimizing **page load time**, and maximizing **power** (`throughput / delay`) (`week-4-why-congestion-control.txt`, pp. 20–21).

---

## 4. AIMD and Slow-Start: Probing Without Omniscience
Because senders cannot directly read router state, classical TCP uses **packet loss as an indirect proxy for congestion** (`week-4-how-congestion-control.txt`, pp. 5–7):

1. **Slow-Start (startup phase)**:
   - Start small (`cwnd = 3` segments) because starting at the full receiver window risks immediate collapse, while linear growth from 3 segments is too slow.
   - On each byte acknowledged: `cwnd++` (exponential growth: doubles every RTT).
   - On the first inferred loss, cut `cwnd` in half and transition to AIMD.
2. **Additive Increase, Multiplicative Decrease (AIMD)**:
   - **Additive Increase (`AI = +1` segment/RTT)**: On each byte acknowledged, `cwnd += segment_size / cwnd`.
   - **Multiplicative Decrease (`MD = /2`)**: On inferred loss (either timeout or several later-sent segments acknowledged), halve `cwnd`.

Why does AIMD converge to fairness between two competing flows sharing a bottleneck? Adding the same fixed amount (`+1`) moves both flows along a 45-degree line toward higher utilization, while halving (`× 0.5`) pulls them straight toward the origin, shrinking the absolute gap between the larger flow and the smaller flow on every congestion epoch. By contrast, Multiplicative Increase / Multiplicative Decrease (MIMD) preserves the ratio between flows and never converges to equal shares.

---

## 5. Fundamental Limit: The Incentive & Proxy Gap
Congestion control bottoms out in the **`incentive_or_proxy_gap`** limit for two tightly coupled reasons grounded in CS144:

1. **Proxy Gap (Loss vs. Actual Congestion)**:
   - Loss-based AIMD only learns that the link is full *after* it has already filled the router's buffer to overflow (`BDP + max_queue_size`), inflating queueing delay.
   - If a link drops packets due to wireless noise rather than congestion, loss-based TCP falsely halves `cwnd`.
   - Modern rate/delay-based designs (such as BBR, which estimates bottleneck bandwidth and minimum propagation RTT rather than waiting for buffer overflow) attempt to operate closer to the BDP point where `power = throughput / delay` is maximized, yet still face partial observability when sharing queues with loss-based flows.
2. **Incentive Gap (Voluntary End-Host Compliance)**:
   - Because standard FIFO routers do not isolate flows, AIMD fairness depends on **voluntary cooperation** by senders.
   - As `sp23-final-ans.txt` (Q3c, Q5a) explains, UDP does not enforce congestion control at the transport layer; applications choose their own scheme (QUIC uses TCP-like schemes, BitTorrent uses gentler schemes, real-time video uses custom schemes), and tunneling UDP inside TCP forces UDP to become TCP-friendly by subjecting it to `cwnd`.
   - Without per-flow router enforcement—such as the Weighted Fair Queueing / Fair Queueing analyzed in `21fa-final-ans.txt` (Q3, where per-flow queues and receiver-window self-clocking force steady-state shares of `A=15, B=5, C=5 Mbit/s` even with zero congestion control)—an uncooperative flow that ignores loss or backs off less aggressively captures disproportionate capacity at the expense of polite AIMD flows.

---

## 6. Deterministic Verification Hook
Implemented in `labs/lab05_congestion_control_aimd_bbr.py`: simulates 2-flow AIMD convergence (measuring Jain's fairness index approaching `1.0`) against MIMD (stagnant unfairness) and an AIMD-vs-uncooperative aggressive flow scenario (quantifying the incentive/proxy gap when voluntary backoff is violated).

---

# Why do polite senders share a crowded road without a traffic cop, and what breaks when one cheats?

> **Status:** `draft_awaiting_meaning_review` · `claims_allowed: false` · **Everyday words:** pipe, drop, share, pace, cheat

## Layer 1 — Everyday Puzzle & Plain Answer
**Puzzle:** How can independent senders share a narrow data pipe without a central traffic cop, and what breaks when one sender refuses to slow down?

Each sender tests the shared pipe by raising its pace slowly and cutting it in half at the first drop. Because every polite sender adds one small step and cuts by half, their shares move toward an even split. This balance breaks if one sender decides to cheat and ignores drops, or if the pipe drops messages from noise instead of crowding.

## 5-Rung Why-Ladder (Fundamental Limit: `incentive_or_proxy_gap`)
1. **What changed:** Senders enforce a second self-clocked congestion window (cwnd) alongside the receiver window, growing linearly by one segment per round trip (additive increase) and halving on inferred packet loss (multiplicative decrease) after an initial slow-start phase.
2. **Why it helps:** Adding a fixed step moves both flows up equally while halving shrinks the larger flow's window by more bytes than the smaller flow's, narrowing their absolute gap on every congestion cycle without requiring senders to know the link rate or flow count.
3. **Why that matters:** It addresses the incentive_or_proxy_gap limit because end hosts cannot directly observe router queues or other flows; they must rely on packet loss as a noisy proxy and on voluntary mutual compliance unless routers enforce per-flow queueing.
4. **Simple picture:** Two people pouring water into one shared funnel add one cup each turn until the funnel overflows, then both cut their pour in half; if one person refuses to cut back, the polite pourer gets pushed down to a trickle.
5. **What would disprove it:** Run two flows through a shared FIFO bottleneck: if replacing AIMD with multiplicative increase and multiplicative decrease (MIMD) still drove an unequal 80/20 split to Jain fairness near 1.0, or if an uncooperative non-backing-off flow failed to starve an AIMD peer, this explanation would be falsified.

## Layer 2 — Familiar Example, Break Point & Transfer Check
- **Familiar situation:** Drivers merging onto a single-lane bridge speed up slowly when traffic flows and tap the brakes hard whenever brake lights flash ahead, letting separate lanes settle into a steady rhythm.
- **Where the analogy breaks:** Drivers can see brake lights before a crash, whereas loss-based TCP senders only learn about crowding after a router buffer actually overflows and drops a packet, and uncooperative senders face no physical collision penalty.
- **Boundary / counterexample:** AIMD convergence assumes synchronized loss signals on a shared bottleneck, voluntary end-host compliance, and congestion-caused drops rather than random wireless bit errors.
- **Transfer puzzle:** A neighborhood water main serves two houses with no meter per house. Both homeowners agree to open their taps one notch per minute and close them halfway whenever water pressure drops. A third resident installs a pump that stays wide open regardless of pressure. *Predict what happens to the two polite homeowners' water share, and name what central guard is missing.*
  - *Strong answer:* Predicts that the polite homeowners repeatedly halve their tap openings until they are starved by the unthrottled pump, and identifies per-house flow isolation (analogous to fair queueing) as the missing enforcement guard.
  - *Common misconception:* Claims that pressure drops will automatically force the pump to share equally without any per-house valve or policing.

## Layer 3 — Technical Names & Provenance
- **Technical names:** **Congestion Window (cwnd)** (the sender's self-imposed cap on how many unacknowledged bytes stay in flight), **Bandwidth-Delay Product (BDP)** (the exact amount of data needed to keep the pipe full with an empty waiting queue), **AIMD (Additive Increase, Multiplicative Decrease)** (raising the pace by one fixed step per round trip and cutting it in half on a drop), **Jain's Fairness Index** (a score from 0 to 1 showing how evenly competing flows divide the shared pipe), **Max-Min vs. Proportional Fairness** (different rules for dividing a multi-link pie between single-hop and multi-hop flows)
- **Source:** `research/deep-surveys/05-congestion-control-aimd-bbr-and-fairness.md` (SHA-256: `ef77852fcfaaaa5a…`)
- **What proof does not establish:** CS144 week-4 handouts and exams establish single-bottleneck BDP, AIMD/slow-start mechanics, and multi-hop fairness allocations, but do not formally prove BBR stability under heterogeneous RTTs or real-world Internet traffic mixes.
