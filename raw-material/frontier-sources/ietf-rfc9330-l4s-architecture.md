# RFC 9330: Low Latency, Low Loss, and Scalable Throughput (L4S) Internet Service: Architecture

- **Source URL:** https://www.rfc-editor.org/info/rfc9330/
- **Document Type:** IETF Informational RFC
- **Authors / Editors:** B. Briscoe (Ed.), K. De Schepper, M. Bagnulo, G. White
- **Publication Date:** January 2023
- **Inspection Scope:** `selected_sections_read` (Abstract, Sections 1–5.2)
- **Lens:** Academia / Standards & Industry Production (Access Networks / Wi-Fi / DOCSIS)

## Verified Core Claims & Excerpts

1. **Root Cause of Queueing Delay (Abstract & Section 1):**
   - "L4S is based on the insight that the root cause of queuing delay is in the capacity-seeking congestion controllers of senders, not in the queue itself."
   - Classic Reno-friendly congestion controls (`RFC 5681` Reno, `RFC 8312` CUBIC) induce large sawtooth excursions in queue occupancy. Configuring a Classic AQM with a shallow queue causes Classic senders to underutilize the link at the bottom of every sawtooth.
   - **Target latency:** Very low queueing latency defined as `< 1 ms` on average and `< ~2 ms` at the 99th percentile. With DCTCP (`RFC 8257`) + DualQ Coupled AQM (`RFC 9332`), heavy-load 99th-percentile queueing delay is ~1–2 ms without losing link utilization, compared to 5–20 ms average and 20–30 ms 99th percentile for Classic traffic under FQ-CoDel (`RFC 8290`) or PIE (`RFC 8033`).

2. **Scaling Breakdown of Classic Reno and CUBIC (Section 5.1):**
   - At 30 ms max RTT, scaling Reno 8x from 15 Mb/s to 120 Mb/s (1500 B packets) increases recovery time 8x from `422 ms` to `3.38 s`.
   - At 30 ms max RTT, CUBIC takes `4.3 s` to recover at 120 Mb/s, `12.2 s` at 960 Mb/s, and `24.3 s` at 7.68 Gb/s (doubling per 8x rate increase because `8^(1/3) = 2`).
   - By contrast, a **Scalable congestion control** (e.g., DCTCP, TCP Prague, L4S-enabled BBRv2, SCReAM-L4S) keeps average recovery time between congestion signals invariant as flow rate scales (e.g., averaging ~2 ECN congestion signals per RTT regardless of flow rate).

3. **Three-Part L4S Architecture (Sections 2 & 4):**
   - **Protocol (RFC 9331, updating RFC 3168 via RFC 8311):** Reassigns the IP-ECN `ECT(1)` codepoint to classify L4S packets separately from Classic (`Not-ECT` / `ECT(0)`), and relaxes the Classic ECN rule that a `CE` mark must be treated as equivalent to a packet drop. L4S marks immediately at a shallow queue threshold (~1 ms), shifting RTT smoothing from the network (which had to assume 100–200 ms worst-case RTT) to the end host (which knows its own RTT).
   - **Network (DualQ Coupled AQM, RFC 9332):** Two queues isolate L4S latency from Classic sawteeth without requiring Layer-4 deep packet inspection (preserving compatibility with encrypted IPsec/VPN tunnels). The Classic AQM couples its congestion probability into the L4S queue marking so both traffic classes share bandwidth roughly fairly while L4S gets conditional sub-RTT scheduling priority ("semi-permeable membrane that partitions latency but not bandwidth").
   - **Host:** Requires Scalable congestion control at sender and accurate ECN feedback at receiver (natively supported in QUIC `RFC 9000` and DCCP; requires `AccECN` upgrade for TCP).

4. **Comparison to Diffserv, FQ-CoDel, and BBR (Section 5.2):**
   - Diffserv (`EF`) fails when all traffic on a bottleneck wants low latency and requires policing/contracts; L4S works when 100% of traffic is L4S.
   - FQ-CoDel isolates flows from *each other* but not from *self-inflicted* queueing inside a single flow's queue, and cannot inspect flow 5-tuples inside encrypted tunnels.
   - BBR works end-to-end without network AQM support, but still exhibits periodic bandwidth-probing spikes and startup queueing; L4S ECN complements BBR by providing an explicit shallow-queue boundary.
