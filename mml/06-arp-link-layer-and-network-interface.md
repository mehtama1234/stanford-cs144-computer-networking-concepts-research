# How does a computer find the local door for a global address without shouting every time?

> **Status:** `draft_awaiting_meaning_review` · `claims_allowed: false` · **Everyday words:** shout, note, wait, door, expire

## Layer 1 — Everyday Puzzle & Plain Answer
**Puzzle:** How does a machine send a message one hop across a local wire when it only knows the next neighbor's global address, without shouting on every message?

When a machine does not know which local door matches a neighbor's address, it sends one shout to the room and makes outbound messages wait. Once the neighbor answers, the machine writes a short note linking that address to the door and sends the waiting messages. That note must expire after a brief time, or messages will go to the wrong door if the neighbor moves.

## 5-Rung Why-Ladder (Fundamental Limit: `information`)
1. **What changed:** The NetworkInterface separates global IP datagrams from single-hop Ethernet frames using an on-demand ARP lookup table with a 30-second soft-state TTL, a 5-second per-IP request rate limit, passive learning from both requests and replies, and a pending datagram queue.
2. **Why it helps:** Caching learned IP-to-Ethernet mappings eliminates repeated broadcast lookups on subsequent packets, while the 5-second throttle prevents bursty traffic from flooding the local wire with duplicate ARP requests before the first reply returns.
3. **Why that matters:** It resolves the information limit because a 32-bit IP address carries zero bits telling which physical 48-bit Ethernet card currently owns that address on the local link, yet permanent static tables would break whenever hardware or leases change.
4. **Simple picture:** A mail carrier enters an office hallway holding a letter for 'Alex' without knowing the room number, calls out once, writes 'Alex = Room 4' on a sticky note that fades after 30 seconds, and drops off the whole stack of Alex's letters once Alex answers.
5. **What would disprove it:** Send a burst of 10 datagrams to an unknown next-hop IP within 1 second: if the interface emits 10 ARP broadcasts instead of 1, or fails to flush all 10 queued datagrams upon receiving the ARP reply, or still delivers frames using a stale MAC after 30 seconds without re-querying, this model is falsified.

## Layer 2 — Familiar Example, Break Point & Transfer Check
- **Familiar situation:** A receptionist paging a visiting guest over an intercom once, holding five packages at the desk until the guest walks up, and remembering their desk for the rest of the half hour.
- **Where the analogy breaks:** In an office, only the receptionist hears the answer; on an Ethernet broadcast link, the neighbor also learns the caller's Ethernet address directly from the incoming ARP request, avoiding a second lookup in reverse.
- **Boundary / counterexample:** ARP only resolves addresses within a single local broadcast domain and relies on unauthenticated replies, so a malicious local host can poison the cache with a false Ethernet address.
- **Transfer puzzle:** A warehouse robot delivers bins to packing stations labeled by worker names, but each worker moves to a different bay every hour. The robot broadcasts a bay query when it does not know a worker's bay and caches the answer permanently. *Predict what happens when a worker switches bays, and name the missing soft-state guard.*
  - *Strong answer:* Predicts that the robot keeps delivering bins to the worker's old bay (blackholing deliveries) until restarted, and names an expiring TTL (soft-state cache timeout) as the missing guard.
  - *Common misconception:* Claims the robot should broadcast a query before every single bin delivery, ignoring the broadcast storm and latency cost.

## Layer 3 — Technical Names & Provenance
- **Technical names:** **NetworkInterface** (the bridge that wraps global Internet datagrams into single-hop local frames), **Address Resolution Protocol (ARP)** (the local shout-and-reply protocol that maps a next-hop IP address to a hardware door), **Soft State (30-second TTL)** (temporary notes that expire automatically and rebuild themselves after a restart), **ARP Request Rate Limit (5 seconds)** (the pause rule that stops a burst of packets from repeating the same shout), **Next-Hop IP vs. Ultimate Destination IP** (the local neighbor receiving the next hop versus the far-away final recipient)
- **Source:** `research/deep-surveys/06-arp-link-layer-and-network-interface.md` (SHA-256: `2c721cbf93337eb6…`)
- **What proof does not establish:** CS144 Checkpoint 5 specifies IPv4-over-Ethernet ARP with fixed 30-second cache and 5-second retry timers, but does not cover IPv6 Neighbor Discovery, gratuitous ARP, or ICMP host-unreachable error generation.
