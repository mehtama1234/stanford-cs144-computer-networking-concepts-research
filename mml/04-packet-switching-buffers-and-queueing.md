# Why does adding a bigger waiting room make everyone wait longer without speeding up the checkout?

> **Status:** `draft_awaiting_meaning_review` · `claims_allowed: false` · **Everyday words:** line, gate, burst, wait, cap

## Layer 1 — Everyday Puzzle & Plain Answer
**Puzzle:** Why does giving a router a much larger packet buffer often double or triple waiting time without increasing how fast data crosses the bottleneck link?

A link can only push packets through its exit gate at a fixed speed. When a burst arrives faster than the gate drains, extra packets sit in line and add wait time. Raising the buffer cap lets loss-driven senders pack the line deeper without speeding up the gate. This changes when arrivals come in brief isolated bursts smaller than the cap, where the extra space absorbs the spike without drops.

## 5-Rung Why-Ladder (Fundamental Limit: `waiting_or_movement`)
1. **What changed:** Modeled router queues with cumulative arrival/departure curves Q(t) = A(t) - D(t), sized single-AIMD buffers to 1 BDP (r2 * MinRTT), and introduced Weighted Fair Queueing plus (sigma, rho) leaky-bucket regulation to bound per-flow queueing delay.
2. **Why it helps:** Capping queue occupancy near 1 BDP (or signaling early drops via AQM) keeps the bottleneck link busy after an AIMD halving without letting standing queues grow to multi-hundred-millisecond delays, while WFQ + leaky buckets isolate flows from each other's bursts.
3. **Why that matters:** Directly bounds the physical waiting time packets spend behind slower serialization gates instead of converting congestion into unbounded latency.
4. **Simple picture:** A single-lane tollbooth that serves 10 cars per minute: paving a 500-car holding lot before the booth never lets 11 cars per minute pass, it only forces every new driver to sit in a 50-minute line once drivers keep entering until the lot overflows.
5. **What would disprove it:** Drive a persistent loss-based flow into a bottleneck link with a 1-BDP/AQM buffer versus a 10-BDP drop-tail FIFO buffer; if the 10-BDP buffer fails to increase link utilization while multiplying mean queueing delay proportionally to queue occupancy (Little's Law), the explanation holds—and if it increases throughput above link rate R, the explanation is disproved.

## Layer 2 — Familiar Example, Break Point & Transfer Check
- **Familiar situation:** A coffee shop with one espresso machine serving 1 drink per minute: allowing 60 online orders to stack on the counter instead of capping the queue at 6 does not pull shots any faster—it just makes every customer wait an hour for lukewarm coffee.
- **Where the analogy breaks:** Coffee customers see the long line and walk away immediately, whereas loss-based TCP senders only learn the buffer is full when a packet is actually dropped (or explicitly marked), one round-trip time later.
- **Boundary / counterexample:** The 1-BDP sizing rule applies to a single synchronized AIMD flow; deterministic WFQ + leaky-bucket delay guarantees require end-to-end router coordination rarely deployed on the public Internet.
- **Transfer puzzle:** A hospital radiology lab can scan exactly 4 patients per hour. To avoid turning walk-ins away, management expands the waiting room from 4 chairs to 40 chairs, while doctors keep referring patients until the waiting room reports full. *How will expanding the waiting room change patients scanned per hour and average wait time, and what rule would keep the scanner busy without 10-hour waits?*
  - *Strong answer:* Predicts throughput stays capped at 4 patients/hour while average wait explodes up to ~10 hours (Little's Law), and recommends capping the queue (or signaling doctors early before the room fills) plus pacing arrivals to match the 4/hour service rate.
  - *Common misconception:* Believes 40 chairs will reduce patient wait time by giving everyone a place to sit and preventing turn-aways.

## Layer 3 — Technical Names & Provenance
- **Technical names:** **Bandwidth-Delay Product (BDP)** (link rate times minimum round-trip time (r2 * MinRTT), the exact bytes needed to keep the pipe full with zero standing line), **Bufferbloat** (excessive waiting time caused by oversized drop-tail FIFO caps that let persistent senders fill huge queues), **Little's Law** (steady-state identity linking average line length to arrival rate times average wait (Q_bar = lambda * d_bar)), **Weighted Fair Queueing (WFQ)** (packet scheduler approximating bit-by-bit weighted sharing so each flow gets at least rate phi_i * R), **(sigma, rho) leaky-bucket regulator** (traffic shaper capping any flow to at most sigma + rho*t bits over any interval t to bound bursts)
- **Source:** `research/deep-surveys/04-packet-switching-buffers-and-queueing.md` (SHA-256: `4c948db2eeefc030…`)
- **What proof does not establish:** Does not derive the O(BDP/sqrt(N)) multi-flow core-router buffer rule or analyze modern pacing/BBR congestion control beyond loss-based AIMD and AQM.
