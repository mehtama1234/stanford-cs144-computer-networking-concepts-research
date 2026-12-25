# Hierarchical Prefix Matching and Commercial Path-Vector Policies Govern Global Packet Forwarding

> **Domain:** `stanford-cs144-computer-networking-concepts-research` · **Theme 7** · **Fundamental Limit:** `boundary_constraint`
> `review_status: draft_awaiting_meaning_review` · `claims_allowed: false`

## Provenance & Verified Local Sources
- `raw-material/auto-ingested/check6.txt` (CS144 Lab Checkpoint 6: *Building an IP router*)
- `raw-material/auto-ingested/check7.txt` (CS144 Lab Checkpoint 7: *Making an Internet + something creative*)
- `raw-material/auto-ingested/routing-intro.txt` (CS144 Lecture Handout: *Internet Routing & BGP*)
- `raw-material/auto-ingested/sp23-final-ans.txt` (CS144 Spring 2023 Final Exam Answers — Q9 *Routing & Bellman-Ford convergence*)

---

## Why Must Global Routing Separate Fast Local Forwarding From Commercial Policy Exchange?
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
At global scale, the Internet is not a single hierarchy; it is a loosely coordinated federation of thousands of independently managed **Autonomous Systems (ASes)**, each identified by a unique ASN (originally 16-bit, now 32-bit) and operating under **competitive cooperation** (`routing-intro.txt`, pp. 4–10, 15). Between 1995 and 2005, the US transitioned from a single government backbone to federated commercial backbones connected via the **Border Gateway Protocol (BGP)**, and by 2022 hyperscaler consolidation meant 65% of Internet traffic came from six companies (Facebook, Amazon, Google, Apple, Netflix, Microsoft) (`routing-intro.txt`, pp. 7–11).

As `routing-intro.txt` (p. 18) puts it: *"Internet routing is only incidentally about forwarding packets. It's mostly about money."*

### Business Relationships & Export Filtering (`routing-intro.txt`, pp. 19–36)
- **Transit (Customer ↔ Provider)**: Money flows from customer to provider. In return, the provider announces **all** routes (from customers, peers, providers, and self) to the customer. To maximize paid traffic, the provider announces **customer routes to everyone**, but announces **provider routes only to customers** (never paying one provider to carry another provider's traffic).
- **Settlement-Free Peering (Peer ↔ Peer)**: Two ASes with large, roughly symmetric traffic exchange routes for free at private interconnects or public Internet Exchange (IX) switching fabrics (`routing-intro.txt`, pp. 26–29, 37–39). Each peer announces **only its own and customer routes** to the other peer, and announces **peer routes only to customers**.

### BGP Path-Vector Mechanics & Route Selection (`routing-intro.txt`, pp. 43–54)
- **Path-Vector**: BGP extends distance-vector by advertising the **entire AS Path** for each prefix, enabling both loop detection and rich local import/export policies.
- **eBGP vs. iBGP vs. IGP**: External BGP exchanges routes between ASes; Internal BGP distributes external routes inside an AS (via full mesh or route reflectors); IGP routes to internal destinations.
- **Route Selection Order** (`routing-intro.txt`, p. 49):
  1. Highest **Local Preference (`LOCALPREF`)** (non-transitive policy knob for outbound traffic).
  2. Shortest **AS Path length** (note: shortest AS path ≠ shortest physical or latency path).
  3. Lowest **Multi-Exit Discriminator (`MED`)**.
  4. **eBGP** over **iBGP**.
  5. Shortest **IGP path cost** to next hop (**"hot-potato" routing**: push traffic out of your AS as quickly as possible, though small IGP weight changes can trigger large traffic shifts).
  6. **Router ID** tiebreak.

---

## 5. Fundamental Limit: Administrative & Topological Boundaries (`boundary_constraint`)
IP routing and BGP bottom out in the **`boundary_constraint`** limit:
- **Forwarding-table scalability boundary**: Routers cannot store a flat entry for every one of `2^32` IPv4 hosts; hierarchical CIDR prefix aggregation and Longest-Prefix Match compress global reachability into prefix rules while allowing specific subnetwork exceptions, and TTL bounds packet lifetime across loops.
- **Administrative & economic boundary**: Because the Internet is partitioned across thousands of self-interested ASes with no central authority, routing cannot simply optimize global shortest paths. BGP's path-vector advertisements and import/export filters exist specifically to enforce commercial valley-free boundaries (transit vs. peering) across independent administrative domains.

---

## 6. Deterministic Verification Hook
Implemented in `labs/lab07_ip_routing_lpm_bgp.py`: deterministically simulates the Checkpoint 6 IP `Router` (LPM prefix tie-breaking including `/0` default routes, direct vs. next-hop forwarding, and TTL decrement/drop at 0) alongside a distance-vector link-failure simulation comparing naive count-to-infinity against split-horizon / poison-reverse convergence.
