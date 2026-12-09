# RFC 9000: QUIC: A UDP-Based Multiplexed and Secure Transport

- **Source URL:** https://datatracker.ietf.org/doc/rfc9000/
- **Canonical RFC URL:** https://www.rfc-editor.org/info/rfc9000
- **Document Type:** IETF Proposed Standard (Standards Track), ISSN 2070-1721
- **Authors / Editors:** J. Iyengar (Fastly), M. Thomson (Mozilla)
- **Publication Date:** May 2021 (Datatracker metadata updated 2026-05-20)
- **Inspection Scope:** `selected_sections_read` (Abstract, Table of Contents, Sections 1–4)
- **Lens:** Industrial Lab / Standards & Industry Production

## Verified Core Claims & Excerpts

1. **Core Transport Abstraction (Abstract & Section 1):**
   - QUIC is a UDP-based, connection-oriented, general-purpose transport protocol providing applications with flow-controlled streams for structured communication, low-latency connection establishment, and network path migration.
   - QUIC integrates the TLS 1.3 handshake (`RFC 8446` / `RFC 9001` `[QUIC-TLS]`) with customized framing to authenticate the entirety of each packet and encrypt as much of each packet as is practical.
   - Handshake structure permits application data exchange as soon as possible, including 0-RTT early data when prior communication or configuration exists.
   - Encapsulated inside UDP datagrams to facilitate deployment through existing middleboxes and operating systems.

2. **Independent Multiplexed Byte Streams (Section 2):**
   - Streams provide lightweight, ordered byte-stream abstractions (unidirectional or bidirectional), identified by 62-bit variable-length integers (`0` to `2^62 - 1`).
   - Least significant bit (`0x01`) identifies initiator (client = even, server = odd); second least significant bit (`0x02`) distinguishes bidirectional (`0`) vs. unidirectional (`1`).
   - **No cross-stream ordering:** "QUIC does not provide any means of ensuring ordering between bytes on different streams." This eliminates transport-layer head-of-line (HoL) blocking across independent streams on the same connection.
   - Stream frames (`STREAM`, Section 19.8) carry `Stream ID` and `Offset`; endpoints buffer out-of-order stream data up to the advertised flow control limit and deliver an ordered byte stream. Data at a given offset must not change on retransmission (violation may trigger `PROTOCOL_VIOLATION`).

3. **Two-Level Limit-Based Flow Control (Section 4):**
   - Prevents a fast or malicious sender from overwhelming receiver buffers via two explicit credit limits:
     - **Stream flow control (`MAX_STREAM_DATA`):** Limits maximum absolute byte offset per stream so one stream cannot consume the entire connection buffer.
     - **Connection flow control (`MAX_DATA`):** Limits cumulative sum of absolute byte offsets across all streams.
   - Endpoints also bound concurrency via `MAX_STREAMS`.
   - Violating advertised limits is a connection error (`FLOW_CONTROL_ERROR`).
   - Receivers must not wait for `STREAM_DATA_BLOCKED` / `DATA_BLOCKED` before sending credit updates, or throughput stalls for at least one RTT. Flow control credit below BDP caps receive throughput.

4. **Connection IDs & Path Migration (Sections 1, 5, 8, 9):**
   - Connections are identified by opaque Connection IDs rather than strictly bound to the 4-tuple `(src IP, src port, dst IP, dst port)`, allowing client-initiated migration across network paths and survival across NAT rebinding.
   - Address validation (`PATH_CHALLENGE` / `PATH_RESPONSE`, Retry tokens) mitigates amplification and address spoofing attacks.

5. **Loss Detection & ECN (Sections 1, 13, 19):**
   - Accompanying specification `RFC 9002` (`[QUIC-RECOVERY]`) defines loss detection and exemplary congestion control; QUIC natively carries ACK ranges and explicit ECN counts in `ACK` frames (Section 13.4, 19.3.2), removing TCP's 32-bit sequence-number retransmission ambiguity by using monotonically increasing packet numbers.
