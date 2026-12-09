# draft-ietf-ccwg-bbr-07: BBR Congestion Control (BBRv3)

- **Source URL:** https://datatracker.ietf.org/doc/draft-ietf-ccwg-bbr/
- **Document Type:** IETF Active Internet-Draft (CCWG Working Group), Intended Status: Experimental
- **Authors / Editors:** Neal Cardwell (Google), Ian Swett (Google), Joseph Beshay (Meta)
- **Date:** 2 November 2026 (Datatracker updated 2026-11-18; expires 6 May 2027)
- **Inspection Scope:** `selected_sections_read` (Abstract, Table of Contents, Sections 1–4.1)
- **Lens:** Industrial Lab / Standards (Google + Meta) & Industry Production

## Verified Core Claims & Excerpts

1. **Why Loss-Based Congestion Control (Reno / CUBIC) Breaks (Section 1):**
   - **Shallow buffers:** Commodity high-speed switches with shallow buffers experience packet loss from transient bursts even at low utilization; Reno cuts cwnd by 50% (`RFC 5681`) and CUBIC by 30% (`RFC 9438`), collapsing throughput.
   - **Deep buffers ("bufferbloat"):** At edge links with deep buffers, loss-based algorithms repeatedly fill buffers to overflow, inflating queueing delay.
   - **Quantified CUBIC scaling limit (Section 1, citing RFC 9438):** Sustaining 10 Gbps over a 100 ms RTT with CUBIC requires a packet loss rate below `0.000003%` (more than 40 seconds between packet losses); at a 1% loss rate over 100 ms RTT, CUBIC can sustain at most `3 Mbps`.

2. **Model-Based 2D Control Architecture (Abstract, Sections 2–3):**
   - BBR ("Bottleneck Bandwidth and Round-trip propagation time") builds an explicit path model from recent delivery rate samples (`RS.delivery_rate`), minimum RTT (`BBR.min_rtt`, 10-second windowed min filter), and packet loss rate.
   - Controls **three distinct output parameters** (Section 3.5): `C.pacing_rate` (data rate), `C.cwnd` (data volume in flight), and `C.send_quantum` (aggregation unit to amortize host offload overheads).
   - **Why both rate and volume matter (Section 3.1):**
     - *Volume mismatch:* Matching rate while `C.inflight > BDP` maintains a standing queue.
     - *Rate mismatch:* Matching `C.inflight == BDP` without pacing sends a full-BDP burst at NIC line rate into the bottleneck queue.

3. **BBRv3 Queue Pressure, Loss Response & State Machine (Sections 2.5–3.4):**
   - **Core parameters:** `BBR.LossThresh = 2%` max tolerated per-round-trip loss rate during bandwidth probing; `BBR.Beta = 0.7` multiplicative decrease on loss; `BBR.Headroom = 0.15` (15% free headroom below `BBR.inflight_longterm` for cross-traffic); `BBR.StartupPacingGain = 4 * ln(2) ≈ 2.77`; `BBR.DrainPacingGain = 0.5`; `BBR.DefaultCwndGain = 2`; `BBR.ProbeRTTCwndGain = 0.5` for `BBR.ProbeRTTDuration = 200 ms` (sacrificing <= ~1% bandwidth).
   - **Two-timescale path model (Section 3.4.2):** Combines a conservative short-term model (`bw_shortterm`, `inflight_shortterm`) reacting immediately to loss signals with a long-term model (`max_bw`, `inflight_longterm`) for periodic capacity probing (`Startup` -> `Drain` -> `ProbeBW` -> periodic `ProbeRTT`).
   - **Queue pressure objective (Section 3.2):** Maintain estimated queued data (`data_in_flight - estimated_BDP`) at or below `1.5 * estimated_BDP` and per-round loss at or below `2%`.
   - **Open-source production status (Section 3.6):** Sender-side-only changes; open-source implementations exist for TCP (`RFC 9293`), QUIC (`RFC 9000`), and DCCP, deployed for large volumes of Internet traffic.

4. **Known Experimental Limitations (Section 3.7–3.8):**
   - Does not yet specify a standardized response to Classic ECN (`RFC 3168`), ABE (`RFC 8511`), or L4S (`RFC 9330`), though any CE mark must be treated as congestion if ECN is claimed.
   - Delivery rate sampling can overestimate delivery rate under aggregation/bursts (mitigated by capping by sending rate).
   - Persistently application-limited traffic (e.g., low-latency audio/video) prevents filling the pipe for a full RTT, leaving old non-app-limited `max_bw` samples stale.
