# Evidence Findings Catalog (`stanford-cs144-computer-networking-concepts-research`)

- **Review Gate:** `draft_awaiting_meaning_review` (`claims_allowed: false`)
- **Pinned Ledger:** [`papers/findings-ledger.json`](findings-ledger.json) — 16 SHA-256-verified entries (8 CS144 primary course anchors + 8 frontier IETF/SIGCOMM/UEC/arXiv sources)
- **Purpose:** Summarize all 16 pinned networking findings across **4 Lenses** (`course`, `academia`, `industrial_lab`, `industry`) and the **6 Fundamental Limits**, highlighting concrete protocol trade-offs and verified failure boundaries.

---

## 1. Distribution Across Lenses & Fundamental Limits

### By Lens (`16` entries)
| Lens | Count | Pinned Entries |
| :--- | :---: | :--- |
| **`course`** (CS144 Labs, Handouts & Exams) | 8 | `cs144-check1-byte-stream-reassembly`, `cs144-check2-tcp-receiver-wraparound`, `cs144-check3-tcp-sender-retransmission`, `cs144-week3-packet-switching-buffers`, `cs144-week4-congestion-control-aimd`, `cs144-check5-arp-network-interface`, `cs144-check6-ip-router-lpm-ttl`, `cs144-21fa-final-tls-trust-boundaries` |
| **`academia`** (Standards Theory & Measurement) | 3 | `ietf-rfc9330-l4s-architecture`, `ietf-rfc8446-tls13`, `arxiv-2605-26986-rpki-spec-vulnerabilities` |
| **`industrial_lab`** (Protocol & Systems R&D) | 3 | `ietf-rfc9000-quic`, `ietf-draft-ccwg-bbr-v3`, `ietf-rfc8985-rack-tlp` |
| **`industry`** (Hyperscale Production Fabrics) | 2 | `meta-sigcomm24-roce-ai-training`, `uec-ultra-ethernet-spec-1-1` |

### By Fundamental Limit (`16` entries)
| Fundamental Limit | Count | Core Networking Constraint | Pinned Entries |
| :--- | :---: | :--- | :--- |
| **`waiting_or_movement`** | 4 | Propagation delay, queue occupancy (Little's Law), head-of-line blocking, header/collective wire overhead | `cs144-week3-packet-switching-buffers`, `ietf-rfc9000-quic`, `ietf-rfc9330-l4s-architecture`, `uec-ultra-ethernet-spec-1-1` |
| **`incentive_or_proxy_gap`** | 3 | Voluntary congestion backoff vs. cheaters, flat CA trust blast radius, RFC ambiguity breaking global RPKI determinism | `cs144-week4-congestion-control-aimd`, `cs144-21fa-final-tls-trust-boundaries`, `arxiv-2605-26986-rpki-spec-vulnerabilities` |
| **`information`** | 3 | Reassembling unordered substrings, resolving unknown local MAC addresses via ARP, hiding handshake metadata with TLS 1.3 | `cs144-check1-byte-stream-reassembly`, `cs144-check5-arp-network-interface`, `ietf-rfc8446-tls13` |
| **`feedback_or_delay`** | 3 | Delayed RTT/loss feedback, RTO backoff vs. spurious timeouts, RACK-TLP tail-loss recovery, BBRv3 rate/volume pacing | `cs144-check3-tcp-sender-retransmission`, `ietf-draft-ccwg-bbr-v3`, `ietf-rfc8985-rack-tlp` |
| **`boundary_constraint`** | 3 | 32-bit sequence half-cycle (`2^31`) & 16-bit window cap, LPM/TTL hop limits, low-entropy RoCEv2 Clos hash collisions | `cs144-check2-tcp-receiver-wraparound`, `cs144-check6-ip-router-lpm-ttl`, `meta-sigcomm24-roce-ai-training` |
| **`sample_support`** | 0 | *(Not the primary limit in these 16 protocol/transport entries; appears secondarily in sparse RTT/bandwidth probing.)* | — |

---

## 2. Core Networking Engineering Trade-Off Matrices

### Matrix A: Transport Reliability, Loss Detection & Multiplexing
| Mechanism | Classical CS144 Baseline | Frontier Evolution | Measured / Verified Delta | Where It Breaks | Pinned Sources |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Ordered Byte Stream vs. Independent Streams** | Single TCP byte stream (`Reassembler` + `Wrap32` 32-bit sequence numbers, 16-bit window cap `65,535`) | **QUIC (`RFC 9000`)**: UDP-based 62-bit independent streams, two-level flow control (`MAX_STREAM_DATA`/`MAX_DATA`), Connection IDs | Eliminates cross-stream head-of-line blocking, removes 32-bit retransmission ambiguity via monotonic packet numbers, survives NAT rebinding | UDP middlebox blocking forces TCP fallback; delayed flow-control credit updates stall throughput for `>= 1 RTT` | `raw-material/auto-ingested/check1.txt`; `raw-material/auto-ingested/check2.txt`; `raw-material/frontier-sources/ietf-rfc9000-quic.md` |
| **Loss Detection & Retransmission** | Deterministic `tick()` timer, `initial_RTO_ms`, exponential backoff (`RTO *= 2`), `DupThresh = 3` | **RACK-TLP (`RFC 8985`)**: Per-segment timestamps + adaptive `RACK.reo_wnd` + `2 * SRTT` Tail Loss Probe | Converts tail-loss and lost-retransmit `1 s+` RTO resets into `~1–4 RTT` fast recoveries; bounds spurious reordering recoveries `< 7%` | Requires SACK (`RFC 2018`) and `< min_RTT/4` timestamps; extreme reordering `> SRTT` still falls back to RTO | `raw-material/auto-ingested/check3.txt`; `raw-material/frontier-sources/ietf-rfc8985-rack-tlp.md` |

### Matrix B: Queueing, Congestion Control & AI Datacenter Fabrics
| Regime | Classical Baseline | Frontier Evolution | Measured / Verified Delta | Where It Breaks | Pinned Sources |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **WAN Congestion Control** | Slow-start (`cwnd = 3 seg`) + AIMD (`+1/RTT`, `/2` on loss) / CUBIC | **BBRv3 (`draft-ietf-ccwg-bbr-07`)**: Two-timescale `delivery_rate` + `min_rtt` model controlling `pacing_rate`, `cwnd`, `send_quantum` | Avoids CUBIC's `<0.000003%` loss wall at 10 Gbps / 100 ms RTT (`<= 3 Mbps` at 1% loss); caps queued data `<= 1.5x BDP` with `2%` loss threshold | No standardized Classic ECN/L4S response yet; persistently app-limited traffic leaves `max_bw` stale | `raw-material/auto-ingested/week-4-how-congestion-control.txt`; `raw-material/frontier-sources/ietf-draft-ccwg-bbr-v3.md` |
| **Router Queueing & Low Latency** | Deep drop-tail FIFO buffers (`Q(t) = A(t) - D(t)`) or Classic FQ-CoDel/PIE (`20–30 ms` p99) | **L4S (`RFC 9330`)**: `ECT(1)` shallow `~1 ms` ECN marking + DualQ Coupled AQM + Scalable CC | Cuts heavy-load p99 queueing delay to `~1–2 ms` (`< 1 ms` avg) with invariant recovery time vs. CUBIC's `24.3 s` at `7.68 Gb/s` | Requires coordinated host (`AccECN`/QUIC + Scalable CC) and network DualQ AQM upgrades | `raw-material/auto-ingested/week-3-packet-switching-a.txt`; `raw-material/frontier-sources/ietf-rfc9330-l4s-architecture.md` |
| **AI Training Fabrics (400G+)** | Standard 5-tuple ECMP + default DCQCN over RoCEv2 | **Meta E-ECMP + QP Scaling / NCCL CTS** & **UEC v1.1** (`INC`, `UFH`, `CSIG`, `PCM`) | Meta E-ECMP + QP scaling lifts AllReduce by **up to 40%**; UEC `INC` cuts all-reduce endpoint traffic **2 GB -> 1 GB (up to 2x speedup)** and saves **31 B/pkt** (`IPG` + `UFH`) | Running without DCQCN requires tight GPU/network co-design and deep buffers; UEC requires compliant switches and NICs | `raw-material/frontier-sources/meta-sigcomm24-roce-ai-training.md`; `raw-material/frontier-sources/uec-ultra-ethernet-spec-1-1.md` |

### Matrix C: Link/Routing Planes & Internet Trust Boundaries
| Layer | Baseline Mechanism | Frontier Finding / Hardening | Measured / Verified Delta | Where It Breaks | Pinned Sources |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Link & IP Forwarding** | On-demand ARP (`30 s` TTL, `5 s` rate limit) + LPM forwarding + TTL drop | Hierarchical CIDR aggregation + hop-count loop termination | Eliminates ARP storms on bursts and terminates forwarding loops deterministically | Unauthenticated ARP allows LAN spoofing; more-specific `/24` BGP announcements hijack `/16` prefixes under LPM | `raw-material/auto-ingested/check5.txt`; `raw-material/auto-ingested/check6.txt` |
| **Transport & Routing Trust** | HTTPS/TLS with CA-signed certificates; unauthenticated BGP | **TLS 1.3 (`RFC 8446`)** (1-RTT, AEAD-only, mandatory `(EC)DHE`) & **RPKI Audit (`arXiv:2605.26986`)** | TLS 1.3 cuts 1 RTT and encrypts server certs; RPKI audit across `~20M` objects found **61** validator inconsistencies (`23` from **12** RFC flaws) + **2** crash CVEs | TLS 1.3 `0-RTT` allows replay without anti-replay; one compromised CA breaks Web PKI; conflicting RPKI RFCs break global ROV determinism (`6K` Amazon prefixes affected historically) | `raw-material/auto-ingested/21fa-final-ans.txt`; `raw-material/frontier-sources/ietf-rfc8446-tls13.md`; `raw-material/frontier-sources/arxiv-2605-26986-rpki-spec-vulnerabilities.md` |

---

## 3. Complete 16-Entry Pinned Ledger Index

| # | `paper_id` | Lens | Fundamental Limit | Pinned Local Source | SHA-256 (prefix) |
| :---: | :--- | :--- | :--- | :--- | :--- |
| 1 | `cs144-check1-byte-stream-reassembly` | `course` | `information` | `raw-material/auto-ingested/check1.txt` | `25bd175ac8f5` |
| 2 | `cs144-check2-tcp-receiver-wraparound` | `course` | `boundary_constraint` | `raw-material/auto-ingested/check2.txt` | `2de9a21b29b9` |
| 3 | `cs144-check3-tcp-sender-retransmission` | `course` | `feedback_or_delay` | `raw-material/auto-ingested/check3.txt` | `0378f5266631` |
| 4 | `cs144-week3-packet-switching-buffers` | `course` | `waiting_or_movement` | `raw-material/auto-ingested/week-3-packet-switching-a.txt` | `b97fb8893c95` |
| 5 | `cs144-week4-congestion-control-aimd` | `course` | `incentive_or_proxy_gap` | `raw-material/auto-ingested/week-4-how-congestion-control.txt` | `8a0159dfd0d8` |
| 6 | `cs144-check5-arp-network-interface` | `course` | `information` | `raw-material/auto-ingested/check5.txt` | `b036234e556d` |
| 7 | `cs144-check6-ip-router-lpm-ttl` | `course` | `boundary_constraint` | `raw-material/auto-ingested/check6.txt` | `0861879ab240` |
| 8 | `cs144-21fa-final-tls-trust-boundaries` | `course` | `incentive_or_proxy_gap` | `raw-material/auto-ingested/21fa-final-ans.txt` | `9bc75cdac9ac` |
| 9 | `ietf-rfc9000-quic` | `industrial_lab` | `waiting_or_movement` | `raw-material/frontier-sources/ietf-rfc9000-quic.md` | `f5e8df8426c2` |
| 10 | `ietf-draft-ccwg-bbr-v3` | `industrial_lab` | `feedback_or_delay` | `raw-material/frontier-sources/ietf-draft-ccwg-bbr-v3.md` | `2e601d4d7450` |
| 11 | `ietf-rfc9330-l4s-architecture` | `academia` | `waiting_or_movement` | `raw-material/frontier-sources/ietf-rfc9330-l4s-architecture.md` | `5b8caf0df2fb` |
| 12 | `ietf-rfc8985-rack-tlp` | `industrial_lab` | `feedback_or_delay` | `raw-material/frontier-sources/ietf-rfc8985-rack-tlp.md` | `665e7d6f320d` |
| 13 | `meta-sigcomm24-roce-ai-training` | `industry` | `boundary_constraint` | `raw-material/frontier-sources/meta-sigcomm24-roce-ai-training.md` | `50fb52668ed7` |
| 14 | `uec-ultra-ethernet-spec-1-1` | `industry` | `waiting_or_movement` | `raw-material/frontier-sources/uec-ultra-ethernet-spec-1-1.md` | `e03ce330e643` |
| 15 | `ietf-rfc8446-tls13` | `academia` | `information` | `raw-material/frontier-sources/ietf-rfc8446-tls13.md` | `73006f06eb59` |
| 16 | `arxiv-2605-26986-rpki-spec-vulnerabilities` | `academia` | `incentive_or_proxy_gap` | `raw-material/frontier-sources/arxiv-2605-26986-rpki-spec-vulnerabilities.md` | `f0ecd691f74a` |
