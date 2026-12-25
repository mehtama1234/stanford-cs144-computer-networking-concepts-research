# Reliable Transport, Fair Queues, and Trust Boundaries Across the CS144 Internet Stack

`review_status: draft_awaiting_meaning_review` · `claims_allowed: false`

**Grounded Sources:** `research/deep-surveys/01`–`08` and deterministic Python simulations across byte-stream reassembly, TCP wraparound, round-trip delay feedback, bufferbloat, AIMD/BBR, ARP, IP/BGP, and TLS.

---

## Slide 1 — Why Do All Eight CS144 Mechanisms Bottom Out in Five Fundamental Limits?

- Building a TCP/IP stack and multi-router Internet from scratch exposes five hard walls: `information`, `boundary_constraint`, `feedback_or_delay`, `waiting_or_movement`, and `incentive_or_proxy_gap`.
- Every protocol rule—from `Reassembler` deduplication to RPKI route validation—guards one of these boundaries.

---

## Slide 2 — Why Does Bounded Reassembly Require Non-Overlapping Index Storage? (`01` / `lab01`)

- **Mechanism:** `ByteStream` and `Reassembler` share one fixed byte capacity while turning out-of-order datagrams into an ordered stream.
- **Verified Signal (`information`):** Reassembled a `512`-byte stream in a `64`-byte buffer (`8.0x` ratio) across `253` inserts, ignoring `342` duplicate bytes and clipping `3579` out-of-window bytes at `64/64` peak memory.

---

## Slide 3 — Why Must 32-Bit Sequence Numbers Stay Within Half a Wrap Cycle? (`02` / `lab02`)

- **Mechanism:** `Wrap32` maps 64-bit stream positions into 32-bit headers; unwrapping selects the closest epoch to a local checkpoint.
- **Verified Signal (`boundary_constraint`):** `39/39` checks passed below $2^{31}$ bytes (`2,147,483,647`), while exceeding $2^{31}$ by 100 bytes caused an exact $2^{32}$ (`4,294,967,296`-byte) epoch error; `128 KiB` buffer capped window at `65,535`.

---

## Slide 4 — Why Do Retransmission Timers Double on Loss and Skip Ambiguous RTTs? (`03` / `lab03`)

- **Mechanism:** Without explicit drop signals, senders rely on delayed ACKs, exponential backoff, zero-window probes, and Karn's rule.
- **Verified Signal (`feedback_or_delay`):** resend timer doubled `[100, 200, 400, 800]` ms on 3 losses; 1-byte zero-window probes did not back off; Karn's rule held SRTT at `98.75` ms vs. naive `66.46` ms.

---

## Slide 5 — Why Do Deep Router Buffers Inflate Latency Without Raising Throughput? (`04` / `lab04`)

- **Mechanism:** Oversized drop-tail FIFOs fill completely under loss-based TCP, turning excess buffer depth into standing queueing delay.
- **Verified Signal (`waiting_or_movement`):** `10`-pipe-full size FIFO hit `100.0%` utilization at `32.15` ticks delay (`15.84x` AQM's `2.03` ticks at `96.2%` utilization), matching Little's Law (`33.87` ticks).

---

## Slide 6 — Why Does Voluntary AIMD Converge to Fairness Yet Starve Against a Cheater? (`05` / `lab05`)

- **Mechanism:** Additive increase + multiplicative decrease shrinks flow gaps every congestion epoch, but FIFO routers do not enforce compliance.
- **Verified Signal (`incentive_or_proxy_gap`):** From an `80/20` split (Jain `0.7353`), AIMD reaches Jain `1.0` (`[25.0, 25.0]`) while MIMD stays at `0.7353`; an uncooperative flow captures `97.18%` vs. `2.82%` for the polite flow.

---

## Slide 7 — Why Must Hosts Rate-Limit and Expire Local Address Resolution? (`06` / `lab06`)

- **Mechanism:** IP addresses carry zero local hardware bits, so `NetworkInterface` learns IP-to-MAC mappings as expiring soft state.
- **Verified Signal (`information`):** `6` burst datagrams emitted `1` ARP request (`5` throttled), flushed all `6` frames on reply, expired entries after `30`s TTL, and dropped `2` unresolvable datagrams after `5`s.

---

## Slide 8 — Why Do Routers Combine Longest-Prefix Match, TTL, and Path-Vector Policies? (`07` / `lab07`)

- **Mechanism:** CIDR prefix matching compresses global tables, TTL bounds loops, and BGP path vectors enforce commercial transit/peering boundaries.
- **Verified Signal (`boundary_constraint`):** LPM selected `/19` (`hs4_19`) and `/18` over broader routes and dropped `TTL=1` (`DROP_TTL`); poison-reverse converged in `1` round vs. `14` for naive distance-vector.

---

## Slide 9 — Why Do Unkeyed Checksums, Rogue CAs, and Unauthenticated BGP Break Under Attack? (`08` / `lab08`)

- **Mechanism:** Internet security delegates trust to proxies (CAs, unauthenticated BGP neighbors) whose incentives can diverge from end users.
- **Verified Signal (`incentive_or_proxy_gap`):** TLS AEAD cut forgery from `1.0` (checksum) to `0.0`, yet a rogue CA still impersonated targets; RPKI ROA cut `/24` BGP hijack rate from `1.0` to `0.0`.
