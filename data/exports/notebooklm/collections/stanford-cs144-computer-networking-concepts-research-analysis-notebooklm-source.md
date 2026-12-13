# stanford-cs144-computer-networking-concepts-research — Collection: analysis

> Auto-compiled by Signal-Desk Backfill Engine (`2026-12-13`) | Files: 1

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
