# Reliable Internet Transport and Routing Emerge From Four Fundamental Limits Across Unreliable Links

`review_status: draft_awaiting_meaning_review` · `claims_allowed: false`

**Grounded Sources:** `research/deep-surveys/01-byte-stream-reassembly.md` through `08-internet-security-tls-and-trust-boundaries.md`, `labs/lab01_*.py` through `labs/lab08_*.py`, and `data/exports/lab-verification-results.json`.

---

## Why Does Every Layer of the Internet Stack Confront Missing Information, Hard Header Boundaries, Delayed Feedback, or Misaligned Incentives?

Across Stanford CS144, building a working Internet stack from raw frames up to encrypted transport reveals that reliability, fairness, and security are not separate features—they are responses to four fundamental limits: `information`, `boundary_constraint`, `feedback_or_delay`, `waiting_or_movement`, and `incentive_or_proxy_gap`. Every protocol rule exists because crossing one of those boundaries without a guard causes silent corruption, bufferbloat, starvation, or impersonation.

---

## 1. Missing Information at End Hosts and Local Links (`information`)

**Why must a host track byte positions and broadcast locally before sending reliable data?**

- **Bounded out-of-order reassembly (`01-byte-stream-reassembly.md`, `lab01`):** IP datagrams arrive out of order, duplicated, or dropped. A `Reassembler` restores exact order by attaching 64-bit byte indices while sharing a strict memory capacity with `ByteStream` (`bytes_buffered + count_bytes_pending <= capacity`). In `lab01_byte_stream_reassembly.py`, reassembling a `512`-byte stream through a `64`-byte bounded buffer (`8.0x` capacity) across `253` shuffled and overlapping inserts ignored `342` duplicate bytes, clipped `3579` out-of-window bytes, held peak memory at `64/64` bytes, and produced an exact byte-for-byte match.
- **ARP soft-state resolution (`06-arp-link-layer-and-network-interface.md`, `lab06`):** Global 32-bit IPv4 addresses carry zero bits of information about which 48-bit local hardware card holds the next-hop address on an Ethernet segment. In `lab06_arp_network_interface.py`, a `6`-datagram burst to an unknown next hop emitted `1` ARP broadcast (`5` throttled by the 5-second rate limit), flushed all `6` queued datagrams upon reply, served subsequent hits from cache, expired entries after the `30`-second TTL, and dropped `2` unresolvable datagrams after `5` seconds.

---

## 2. Hard Header and Topological Boundaries (`boundary_constraint`)

**Why do fixed-width protocol fields and hierarchical prefixes impose strict distance and routing rules?**

- **32-bit wraparound and 16-bit windows (`02-tcp-receiver-wraparound-and-flow-control.md`, `lab02`):** TCP squeezes 64-bit stream positions into 32-bit sequence headers. Unwrapping is unambiguous only when in-flight offsets stay strictly below $2^{31}$ bytes (`2,147,483,647` bytes) from the receiver checkpoint. In `lab02_tcp_receiver_wraparound.py`, all `39/39` wrap/unwrap checks across 3 epochs passed below $2^{31}$, while exceeding $2^{31}$ by 100 bytes produced an exact $2^{32}$ (`4,294,967,296`-byte) epoch error (`6,443,451,044` true vs. `2,148,483,748` unwrapped), and a `128 KiB` buffer capped advertised window at `65,535` bytes (`UINT16_MAX`).
- **Longest-Prefix Match and routing loops (`07-ip-routing-lpm-and-bgp-internet.md`, `lab07`):** Routers compress $2^{32}$ hosts into CIDR prefixes and select the longest matching prefix while decrementing TTL to stop loops. In `lab07_ip_routing_lpm_bgp.py`, LPM selects `/19` (`hs4_19`) for `143.195.200.5` and `/18` for `143.195.130.5`, resolves direct subnets to `192.168.0.2`, and drops `TTL=1` packets (`DROP_TTL`). On a link cut, naive distance-vector takes `14` rounds to count to infinity versus `1` round with poison-reverse.

---

## 3. Delayed Feedback and Queueing Delay (`feedback_or_delay` & `waiting_or_movement`)

**Why do retransmission timers double on loss while oversized router buffers inflate latency?**

- **round-trip delay ambiguity and exponential backoff (`03-tcp-sender-retransmission-and-round-trip delay-feedback.md`, `lab03`):** Without explicit drop signals, senders rely on delayed cumulative acknowledgments. In `lab03_tcp_sender_retransmission.py`, 3 consecutive losses doubled resend timer deterministically (`[100, 200, 400, 800]` ms), while zero-window probing sent `1`-byte probes without backoff. During an 80-to-160 ms round-trip delay spike, naive round-trip delay sampling corrupted SRTT to `66.46` ms (`5` spurious retransmits) versus Karn's rule (`3` spurious retransmits, SRTT `98.75` ms).
- **Bufferbloat vs. 1-pipe-full size sizing (`04-packet-switching-buffers-and-queueing.md`, `lab04`):** Deep drop-tail FIFO buffers do not raise link speed; they turn drops into standing waiting time. In `lab04_packet_switching_buffers.py`, a deep `10`-pipe-full size FIFO achieved `100.0%` utilization at `32.15` ticks mean delay (matching Little's Law `33.87`), which is `15.84x` higher than active queue management (`2.03` ticks at `96.2%` utilization), while `1`-pipe-full size sizing hit `100.0%` utilization at `5.51` ticks.

---

## 4. Proxy Gaps and Trust Incentives (`incentive_or_proxy_gap`)

**Why do voluntary congestion control and delegated security proxies fail when participants defect?**

- **AIMD fairness vs. uncooperative flows (`05-congestion-control-aimd-bbr-and-fairness.md`, `lab05`):** Without router isolation, TCP relies on packet loss as a proxy and voluntary backoff. In `lab05_congestion_control_aimd_bbr.py`, starting from an `80/20` split (Jain `0.7353`), cooperating AIMD flows converge to Jain `1.0` (`[25.0, 25.0]`), whereas MIMD stays stuck at `0.735294`. When one flow ignores loss backoff, the polite AIMD flow is starved to `2.82%` versus `97.18%` (Jain `0.529`).
- **Unkeyed checksums, rogue CAs, and BGP hijacks (`08-internet-security-tls-and-trust-boundaries.md`, `lab08`):** Unkeyed checksums offer zero defense against active tampering, and BGP lacks built-in origin authentication. In `lab08_internet_security_trust.py`, plaintext checksums had a `1.0` forgery rate versus `0.0` for TLS AEAD, yet a rogue CA still succeeded in impersonation, and a rogue `/24` hijacked `1.0` of target traffic without RPKI versus `0.0` with RPKI ROA validation.

---

## What Each Simulation Proves Across the Network Stack

| Pillar | Fundamental Limit | Key Verified Metric (`data/exports/lab-verification-results.json`) |
| --- | --- | --- |
| `01` Reassembly | `information` | `512`B stream through `64`B buffer (`8.0x`), `342` dups ignored, `64/64` peak |
| `02` Wraparound | `boundary_constraint` | `39/39` safe unwrap checks; `2^32` (`4,294,967,296`B) error past `2^31`; cap `65535` |
| `03` Retransmission | `feedback_or_delay` | resend timer `[100, 200, 400, 800]` ms; Karn SRTT `98.75` ms vs. naive `66.46` ms |
| `04` Buffers | `waiting_or_movement` | `10`-pipe-full size delay `32.15` ticks (`15.84x` AQM `2.03` ticks); `1`-pipe-full size `5.51` ticks |
| `05` Congestion | `incentive_or_proxy_gap` | AIMD Jain `1.0` vs. MIMD `0.7353`; cheater takes `97.18%` vs. `2.82%` polite |
| `06` ARP & Link | `information` | `1` ARP for `6` bursts (`5` throttled); `30s` TTL expiry; `2` dropped at `5s` |
| `07` IP & BGP | `boundary_constraint` | LPM `/19` & `/18`; `DROP_TTL` at `TTL=1`; poison-reverse `1` round vs. `14` |
| `08` Security | `incentive_or_proxy_gap` | AEAD forgery `0.0` vs. checksum `1.0`; RPKI hijack `0.0` vs. `1.0` without |
