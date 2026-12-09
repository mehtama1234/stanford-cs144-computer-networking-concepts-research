# RFC 8985: The RACK-TLP Loss Detection Algorithm for TCP

- **Source URL:** https://www.rfc-editor.org/info/rfc8985/
- **Document Type:** IETF Proposed Standard (Standards Track)
- **Authors:** Y. Cheng, N. Cardwell, N. Dukkipati, P. Jha
- **Publication Date:** February 2021
- **Inspection Scope:** `selected_sections_read` (Abstract, Sections 1–7.4)
- **Lens:** Industrial Lab / Standards & Industry Production (Linux TCP / WAN)

## Verified Core Claims & Excerpts

1. **Why Traditional DupAck Counting and RTO Fail (Sections 1.1–1.2):**
   - Classical TCP (`RFC 5681`, `RFC 6675`) triggers fast recovery after `DupThresh = 3` duplicate ACKs, halving cwnd and recovering in ~1 RTT. When fast recovery fails to trigger, TCP falls back to Retransmission Timeout (`RTO = SRTT + 4 * RTTVAR`, minimum 1 second per `RFC 6298`), resetting `cwnd` to 1 segment and slow-starting.
   - Three common production scenarios force unnecessary RTOs under DupAck counting:
     1. **Tail losses / short or application-limited flights:** Losing the last 1–3 segments of a 100-segment flight produces zero DupAcks, triggering a full 1s+ RTO and `cwnd = 1` reset.
     2. **Lost retransmissions:** Heavy congestion or traffic policers drop retransmitted packets; DupAck counting cannot detect lost retransmissions.
     3. **Packet reordering:** Wi-Fi 802.11 block ACKs, link bonding, or ECMP load balancing reorder segments beyond `DupThresh = 3`, causing spurious fast recoveries and unnecessary cwnd cuts.

2. **RACK: Time-Based Loss Inference (Sections 3.1, 3.3, 6):**
   - Requires SACK (`RFC 2018`) and per-segment transmission timestamps (`Segment.xmit_ts`, granularity finer than `min_RTT / 4`).
   - Replaces packet-count thresholds with a time threshold: a segment `S` is declared lost if a chronologically later-sent segment (`RACK.segment`) has been delivered and `Now() >= Segment.xmit_ts + RACK.rtt + RACK.reo_wnd`.
   - Applies uniformly to both original transmissions and retransmissions, detecting lost retransmissions within ~1 RTT.
   - **Adaptive Reordering Window (`RACK.reo_wnd`):** Starts at `min_RTT / 4` when reordering is observed, grows linearly by `min_RTT / 4` per round trip in which a DSACK (`RFC 2883`) reveals a spurious retransmission (capped at `SRTT`), and resets after 16 DSACK-free recoveries (bounding spurious recoveries to < 7%).
   - **RTO improvement (Section 3.5 & 6.3):** On RTO expiration, RACK only marks `SND.UNA` and segments older than `RACK.rtt + RACK.reo_wnd` as lost, preventing spurious retransmission of recently sent segments.

3. **TLP: Tail Loss Probe (Sections 3.2 & 7):**
   - Schedules a Probe Timeout (`PTO = 2 * SRTT`, or `1 s` if no SRTT; inflated by `max_ack_delay` when `FlightSize == 1`; capped by RTO expiration).
   - On PTO expiration, sends 1 new unsent segment if available (within receiver window), or retransmits the highest-sequence segment (`SND.NXT`) to solicit SACK feedback.
   - Because TLP retransmits the tail segment, its ACK/SACK lets RACK detect earlier tail losses in ~2–4 RTTs with only a fast-recovery window reduction instead of an RTO reset.
   - Includes TLP recovery detection (Section 7.4.2) using DSACK/DupAck checks so a single tail loss repaired by the TLP probe still triggers a proper congestion control response.
