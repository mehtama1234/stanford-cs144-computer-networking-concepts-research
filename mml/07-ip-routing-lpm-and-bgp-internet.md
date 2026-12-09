# How do independent networks pick paths across the world without a central map or boss?

> **Status:** `draft_awaiting_meaning_review` · `claims_allowed: false` · **Everyday words:** rule, specific, border, pay, loop

## Layer 1 — Everyday Puzzle & Plain Answer
**Puzzle:** How can thousands of separate networks steer packets across the globe without storing every address or obeying one central boss?

Each router groups addresses into short prefix rules and always picks the most specific rule that matches, dropping any packet that stays in a loop too long. Between independent networks, border routers share full paths and filter them by who will pay whom. That works until competing business rules hide a shorter path or a broken link sends bad distance rumors.

## 5-Rung Why-Ladder (Fundamental Limit: `boundary_constraint`)
1. **What changed:** Routers combine hierarchical Longest-Prefix Match (LPM) forwarding and TTL hop limits in the data plane with policy-filtered path-vector advertisements (BGP) across Autonomous Systems in the control plane.
2. **Why it helps:** Aggregating addresses into prefixes lets routers summarize millions of hosts in one rule while still overriding exceptions with longer prefixes, and advertising full AS paths lets each network detect loops and enforce customer-provider-peer export filters locally.
3. **Why that matters:** It addresses the boundary_constraint limit because no router can hold flat routes for all four billion IPv4 addresses and no single authority controls all Autonomous Systems, so every packet and route must respect finite table boundaries, TTL limits, and commercial AS borders.
4. **Simple picture:** A postal sorting room has one broad bin for 'California', a more specific bin for 'Stanford 94305', and a stamp that cancels any letter passed more than 64 times, while separate courier companies only hand off bags to partners who pay them.
5. **What would disprove it:** Feed a router overlapping /0, /16, and /24 prefixes plus a packet with TTL=1: if the router picks the shorter /16 rule over /24, forwards the TTL=1 packet instead of dropping it, or if naive distance-vector avoids count-to-infinity on a link cut without split-horizon or full path vectors, this explanation is falsified.

## Layer 2 — Familiar Example, Break Point & Transfer Check
- **Familiar situation:** Regional rail companies run their own train lines and only sell through-tickets to paying partners or equal-size peers, while each station sign points passengers to the most specific matching city or default regional hub.
- **Where the analogy breaks:** Train passengers see their entire itinerary at purchase time, whereas an IP packet only carries its final destination address and relies on each independent router along the way to make a local longest-prefix decision.
- **Boundary / counterexample:** Policy-driven BGP routing prioritizes commercial agreements and local preference over physical shortest paths, and standard BGP lacks cryptographic route validation.
- **Transfer puzzle:** Three competing trucking firms share transfer depots. Firm B pays Firm A and Firm C for long-haul access. Firm A has a direct route to City X, and Firm C asks Firm B to haul City X freight from A to C because it is 50 miles shorter than C's own route. *Predict whether Firm B will advertise Firm A's City X route to Firm C, and name the boundary constraint driving its decision.*
  - *Strong answer:* Predicts that Firm B will refuse to advertise Firm A's route to Firm C because B pays both A and C (transit boundary), so carrying traffic between two providers would cost B money with zero revenue.
  - *Common misconception:* Claims Firm B must advertise the 50-mile shorter route so global shipping distance is minimized.

## Layer 3 — Technical Names & Provenance
- **Technical names:** **Longest-Prefix Match (LPM)** (picking the most specific matching address rule out of overlapping prefix entries), **Time-to-Live (TTL)** (the hop counter decremented at each router that kills packets trapped in a loop), **Autonomous System (AS)** (an independently managed network behind its own administrative border), **Border Gateway Protocol (BGP) Path-Vector** (sharing the full list of traversed networks across borders to enforce pay policies and stop loops), **Transit vs. Settlement-Free Peering** (paying a provider for full reachability versus swapping customer routes for free between peers)
- **Source:** `research/deep-surveys/07-ip-routing-lpm-and-bgp-internet.md` (SHA-256: `e3473f9bddc6f38e…`)
- **What proof does not establish:** CS144 Checkpoints 6–7 and routing-intro cover IPv4 LPM forwarding, Bellman-Ford convergence, and standard BGP valley-free policies, but do not model persistent BGP policy oscillations (Gao-Rexford violations) or IPv6 table scaling.
