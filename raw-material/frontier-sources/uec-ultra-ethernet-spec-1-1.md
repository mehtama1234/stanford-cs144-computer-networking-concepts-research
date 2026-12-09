# Ultra Ethernet Consortium (UEC) Specification v1.1: AI and HPC Networking

- **Source URL:** https://ultraethernet.org/ultra-ethernet-consortium-releases-specification-1-1-advancing-ai-and-hpc-networking/
- **Organization:** Ultra Ethernet Consortium (Linux Foundation Joint Development Foundation Project)
- **Author:** Tom Emmons (Chair, UEC Technical Advisory Committee)
- **Publication Date:** October 12, 2026 (building on UE Specification v1.0 released June 11, 2025)
- **Inspection Scope:** `complete_source_read` (Full UEC v1.1 release technical announcement)
- **Lens:** Industrial Lab / Consortium Standards & Industry Production (AI/HPC Ethernet Fabrics)

## Verified Core Claims & Excerpts

1. **Scale-Up Networking & Header Overhead Reduction:**
   - **Reduced Inter-Packet Gap (IPG):** Decreases idle bytes inserted between packets, saving up to **11 bytes** per packet to improve small-packet efficiency.
   - **Unified Forwarding Header (UFH):** A new network header overlaying a traditional Ethernet header that saves **20 bytes** compared to a traditional IP packet while preserving full IP routing functionality and wire interoperability with standard Ethernet.
   - **Unified Local Profile:** Simplified transport profile for scale-up endpoints supporting write, read, and atomic operations with minimized headers while remaining wire-compatible with Ultra Ethernet Transport (UET).

2. **Ultra Ethernet Transport (UET) Enhancements:**
   - Adds **UET Verbs** mapping (for AI Base profile) to preserve application compatibility and lower migration cost from legacy RDMA Verbs stacks.
   - Introduces more flexible memory-region mapping across logical services and **synchronization groups** to replicate in-order responder completion delivery semantics even over packet-sprayed / multipathed fabrics.

3. **In-Network Collectives (INC):**
   - Traditional all-reduce sends initial data into the network to reduce and then broadcasts results, forcing each endpoint to send **2 GB** to produce a **1 GB** reduced result.
   - With INC, network switches reduce data in transit and broadcast results back, cutting per-endpoint traffic to **1 GB** (up to **2x communication speedup**) and reducing small-collective latency relative to `log n`-hop tree broadcasts.

4. **Congestion Signaling (CSIG) — Compact In-Band Telemetry:**
   - Defines a compact **4- or 8-byte Layer-2 tag** attached to packets; switches update the tag along the path with bottleneck congestion magnitude and exact hop location.
   - Consumed by both UEC congestion control algorithms:
     - **NSCC** uses CSIG-reported bottleneck queueing latency to improve bandwidth-sharing fairness.
     - **RCCC** uses CSIG network delay or queue depth measurements when granting receiver credits to senders.
   - UEC is partnering with **IEEE** to further standardize CSIG and collaborating with **OCP (ESUN / SUE-T)**.

5. **Programmable Congestion Management (PCM):**
   - Exposes a unified language and portable NIC API so operators and NIC vendors can compile custom, workload-tailored congestion control and load-balancing algorithms to run directly on any PCM-capable endpoint NIC.
