# stanford-cs144-computer-networking-concepts-research — Collection: analysis

> Auto-compiled by Signal-Desk Backfill Engine (`2026-12-21`) | Files: 2

## Source: `analysis/survey/sota-taxonomy-problems-and-solutions.md`

# Stanford CS144 (Computer Networking) — SOTA Taxonomy: Topics, Subtopics, Research Problems & Solution Approaches (2025–2026)

- **Repository:** `stanford-cs144-computer-networking-concepts-research`
- **Review Status:** `draft_awaiting_meaning_review`
- **Claims Allowed:** `false` (pending human Meaning Review)
- **Machine-Readable Map:** [`analysis/survey/sota-map.json`](sota-map.json) (8 Topics × 4 Subtopics = 32 Subtopics)
- **Pinned Local Provenance Registries:**
  - Course primary sources: [`raw-material/auto-ingested/index.json`](../../raw-material/auto-ingested/index.json) (27 SHA-256 pinned CS144 PDFs)
  - Frontier RFCs & papers: [`raw-material/frontier-sources/index.json`](../../raw-material/frontier-sources/index.json) (8 SHA-256 pinned external sources)
  - Zero-GPU verification labs: [`data/exports/lab-verification-results.json`](../../data/exports/lab-verification-results.json) (8 deterministic Python simulations)

---

## Executive Taxonomy Matrix (8 Topics × 4 Subtopics = 32 Subtopics)

| # | Topic | Fundamental Limit | 4 Subtopics Covered | Verified Lab Anchor |
| :--- | :--- | :--- | :--- | :--- |
| 1 | **Reliable Byte Streams & Framing** | `information` | End-to-End Principle · Bounded out-of-order reassembly · TCP head-of-line blocking · QUIC independent stream multiplexing (RFC 9000) | `lab01`: 512 B reassembled through 64 B cap across 253 shuffled inserts (`64/64 B` peak) |
| 2 | **Sequence Space, Wraparound & Flow Control** | `boundary_constraint` | 32-bit wraparound & PAWS/epoch ambiguity · Sliding receiver windows · Zero-window probing & silly-window syndrome · Socket buffer autotuning | `lab02`: 39/39 `Wrap32` checks pass `< 2^31`; exceeding by 100 B causes exact `2^32` epoch error; `window_size` caps at `65535` |
| 3 | **Retransmission, Loss Detection & RTT Feedback** | `feedback_or_delay` | EWMA SRTT/RTO & Karn's algorithm · Exponential backoff vs false timeouts · Fast retransmit & SACK · Time-based RACK-TLP (RFC 8985) | `lab03`: RTO backoff `[100, 200, 400, 800]` ms; zero-window probe holds RTO at `100` ms; Karn's SRTT `98.75` vs naive `66.46` ms |
| 4 | **Packet Switching, Buffers & Queueing** | `waiting_or_movement` | Statistical multiplexing & Little's Law · Deep-buffer bufferbloat · Active Queue Management (CoDel/FQ-CoDel) · Low-latency L4S/ECN (RFC 9330) & datacenter incast | `lab04`: 10-BDP FIFO inflates delay `15.84×` vs AQM (`32.15` vs `2.03` ticks), matching Little's Law (`33.87` ticks) |
| 5 | **Congestion Control & Fairness** | `incentive_or_proxy_gap` | AIMD convergence vs MIMD · CUBIC & loss-based limits on high-BDP paths · Model-based BBRv3 probing · AI-cluster RoCEv2 & Ultra Ethernet v1.1 fabrics | `lab05`: AIMD converges 80/20 → Jain `1.0`; MIMD stalls at `0.7353`; cheater starves polite AIMD to `2.82%` vs `97.18%` |
| 6 | **Link Layer, ARP & Host Networking Stack** | `information` | ARP caching, TTL expiry & request throttling · Ethernet framing & switching · Kernel-bypass DPDK/XDP/eBPF · SmartNIC & DPU offloads | `lab06`: 6-datagram burst emits `1` ARP (`5` throttled by 5 s guard), flushes all `6` frames on reply, expires after 30 s TTL |
| 7 | **IP Forwarding, Routing & Inter-Domain BGP** | `boundary_constraint` | Longest-Prefix Match tries/TCAM · Distance-vector count-to-infinity vs Link-state Dijkstra · BGP policy routing & valley-free economics · Anycast & software-defined cloud WANs | `lab07`: LPM picks `/19` over `/18` and `/0`, drops `TTL=1`; naive DV counts to infinity in `14` rounds vs `1` with poison reverse |
| 8 | **Internet Security & Trust Boundaries** | `incentive_or_proxy_gap` | Transport confidentiality/integrity via TLS 1.3 (RFC 8446) · PKI & Certificate Transparency · BGP prefix hijacking & RPKI/ROA validation · DNSSEC/DoH & zero-trust mTLS | `lab08`: Plaintext forgery rate `1.0` vs AEAD `0.0` (rogue CA still impersonates); BGP `/24` hijack `1.0` without RPKI vs `0.0` with ROA |

---

## Topic 1: Reliable Byte Streams & Framing

- **Fundamental Limit:** `information`
- **Core Why Question:** How do endpoints reconstruct an exact, ordered byte stream on top of a packet network that drops, duplicates, and reorders datagrams—without stalling unrelated conversations or overflowing receiver memory?

### 1.1 End-to-End Principle
- **Research Problem:** Putting full reliability checks inside every intermediate switch adds per-flow state and delay at every hop, yet still cannot detect corruption inside host memory, NICs, or application bugs.
- **Solution Appr

## Source: `analysis/survey/themes-and-3-lens-survey.md`

# Stanford CS144 (Computer Networking) — Unified 8-Theme & 3-Lens Frontier Survey

- **Repository:** `stanford-cs144-computer-networking-concepts-research`
- **Review Status:** `draft_awaiting_meaning_review`
- **Claims Allowed:** `false` (pending human Meaning Review)
- **Provenance Registries:**
  - Course primary sources: `raw-material/auto-ingested/index.json` (27 SHA-256 pinned CS144 checkpoints, lecture handouts, exams, and MIT 6.033 reference text)
  - External frontier sources: `raw-material/frontier-sources/index.json` (8 SHA-256 pinned primary IETF RFCs/drafts, ACM SIGCOMM / Meta Engineering, Ultra Ethernet Consortium v1.1, and IEEE/arXiv RPKI empirical security research)

---

## Executive Summary: 8 Thematic Pillars Across 2 Waves

| Wave | Slug | Core Networking Question | Fundamental Limit |
| :--- | :--- | :--- | :--- |
| **Wave 1** | `01-byte-stream-reassembly` | How do endpoints turn unordered, duplicated, lossy datagrams into an exact ordered byte stream? | `information` |
| **Wave 1** | `02-tcp-receiver-wraparound-and-flow-control` | How does a receiver bound memory and map compact 32-bit wire sequence numbers onto unbounded 64-bit streams? | `boundary_constraint` |
| **Wave 1** | `03-tcp-sender-retransmission-and-rtt-feedback` | How does a sender decide when a silent packet is lost versus merely delayed or reordered? | `feedback_or_delay` |
| **Wave 1** | `04-packet-switching-buffers-and-queueing` | Why do shared switch buffers create delay spikes, and how do queue sizing and AQM trade delay against utilization? | `waiting_or_movement` |
| **Wave 2** | `05-congestion-control-aimd-bbr-and-fairness` | How do decentralized senders share a hidden bottleneck without collapsing the network or starving peers? | `incentive_or_proxy_gap` |
| **Wave 2** | `06-arp-link-layer-and-network-interface` | How does a host bridge global IP addresses to one-hop Ethernet frames without knowing link-layer identities ahead of time? | `information` |
| **Wave 2** | `07-ip-routing-lpm-and-bgp-internet` | How do independent Autonomous Systems forward packets globally using longest-prefix match and policy-driven routing? | `boundary_constraint` |
| **Wave 2** | `08-internet-security-tls-and-trust-boundaries` | How do endpoints establish confidentiality, integrity, and identity over an adversary-controlled network—and where do trust boundaries fail? | `incentive_or_proxy_gap` |

---

## Wave 1 — End-to-End Reliability, State Boundaries, Feedback Loops & Queueing

### 1. `01-byte-stream-reassembly`
- **Fundamental Limit:** `information`
- **Course / First-Principles Anchor:**
  - `raw-material/auto-ingested/week-1-reliability.txt` (`sha256:96068174b226`, pp. 2–6) defines the Internet's best-effort datagram model (packets may be lost, duplicated, reordered, corrupted, or truncated) and asks how to build a reliable ordered byte stream on top of it.
  - `raw-material/auto-ingested/check0.txt` (`sha256:cd8aaa617737`, pp. 1–12) implements `ByteStream` (in-memory flow-controlled byte stream with bounded capacity) and `webget`.
  - `raw-material/auto-ingested/check1.txt` (`sha256:25bd175ac8f5`, pp. 1–8) implements `Reassembler` (`insert(first_index, data, is_last_substring)` and `count_bytes_pending()`), handling overlapping, out-of-order, and duplicate substrings while respecting buffer capacity and pushing contiguous bytes into `ByteStream`.
- **Academia Signal:**
  - Classic end-to-end reliability theory (as framed in `week-1-reliability.txt` and `mitres6-033-s09-textbook.txt`, `sha256:abbd3b7b7c56`) establishes that because an unreliable network discards ordering and delivery guarantees, the receiver cannot advance application delivery past the first missing byte offset without risking silent data corruption or gaps; buffering out-of-order bytes is the information-theoretic cost of reconstructing order across a non-FIFO channel.
- **Industrial Lab Signal:**
  - **IETF RFC 9000 (QUIC)** (`raw-material/frontier-sources/ietf-rfc9000-quic.md`, `sha256:f5e8df8426c2`, Sections 2 & 2.2) splits a single connection into independent 62-bit multiplexed streams (`STREAM` frames with `Stream ID` and `Offset`). Each stream is an ordered byte stream, but QUIC explicitly enforces *no cross-stream ordering*, eliminating transport-layer head-of-line (HoL) blocking when one stream loses a packet.
  - **Ultra Ethernet Consortium v1.1** (`raw-material/frontier-sources/uec-ultra-ethernet-spec-1-1.md`, `sha256:e03ce330e643`) introduces UET Verbs synch
