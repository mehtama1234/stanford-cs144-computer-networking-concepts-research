# RoCE Networks for Distributed AI Training at Scale (Meta / ACM SIGCOMM '24)

- **Source URL:** https://engineering.fb.com/2024/08/05/data-center-engineering/roce-network-distributed-ai-training-at-scale/
- **Companion Paper:** "RDMA over Ethernet for Distributed AI Training at Meta Scale", ACM SIGCOMM '24, August 4–8, 2024, Sydney, Australia (Adi Gangidi, Rui Miao, Shengbao Zheng, Sai Jayesh Bondu, Guilherme Goes, Hany Morsy, Rohit Puri, Mohammad Riftadi, Ashmitha Jeevaraj Shetty, Jingyi Yang, Shuqiang Zhang, Mikel Jimenez Fernandez, Shashi Gandham, Hongyi Zeng)
- **Publication Date:** August 5, 2024
- **Inspection Scope:** `complete_source_read` (Full Engineering at Meta technical post)
- **Lens:** Industry Production Reality & Industrial Lab (Hyperscale AI Cluster Networking)

## Verified Core Claims & Excerpts

1. **Dedicated Backend RoCEv2 Fabric & Topology:**
   - Distributed AI training (e.g., Llama 3.1 405B across tens of thousands of GPUs) separates the **frontend (FE)** network (data ingestion, checkpointing, logging) from a dedicated **backend (BE)** RoCEv2 fabric (RDMA encapsulated in UDP over Ethernet) providing non-blocking, high-bandwidth, low-latency, lossless transport.
   - Evolved from non-routable RoCEv1 star topology to a two-stage Clos **AI Zone**: leaf **RTSW** (Rack Training Switch, copper DAC within rack) connected via single-mode fiber and 400G pluggable transceivers to deep-buffer modular spine **CTSW** (Cluster Training Switch, buffers statically divided across ports).
   - Cross-AI Zone scaling uses an oversubscribed **ATSW** (Aggregator Training Switch) tier with topology-aware job scheduling ("minimum cut" rank assignment) to reduce cross-zone traffic.

2. **Why Standard ECMP Fails on AI Workloads & Routing Evolution:**
   - AI training traffic exhibits **low flow entropy** (few, repetitive, predictable flows), **millisecond-scale burstiness** (on/off), and **elephant flows** reaching full NIC line rate.
   - Standard 5-tuple ECMP performed poorly due to hash collisions on low-entropy flows.
   - Static path pinning degraded performance by **up to >30%** under fragmented rack allocation and uneven ECMP reassignment during link/switch failures; mitigating via 1:2 under-subscribed uplinks required an expensive 2x network capacity overbuild.
   - **Enhanced ECMP (E-ECMP) + Queue Pair (QP) Scaling:** Hashing on the RoCE destination QP field (via switch ASIC UDF) while posting NCCL collective messages round-robin across multiple QPs improved AllReduce collective performance by **up to 40%** vs. baseline ECMP without QP scaling—though probabilistic hashing and per-workload QP tuning still add operational complexity.

3. **Congestion Control Surprise: Turning Off DCQCN at 400G:**
   - On 400G deployments, default DCQCN settings with doubled ECN thresholds degraded performance due to NIC firmware bugs and inaccurate CNP (Congestion Notification Packet) counting.
   - Meta operated 400G production clusters for **over a year with DCQCN turned off**, relying on **PFC (Priority Flow Control)** plus deep-buffer CTSW switches and **co-designed receiver-driven traffic admission** in NCCL.
   - In NCCL's two-stage copy architecture, the sender CPU proxy only posts an RDMA write after receiving a receiver **Clear-To-Send (CTS)** packet carrying buffer size and memory info. Meta tuned channel counts and buffer sizes and placed CTS packets in a high-priority switch queue to prevent bandwidth starvation.
   - Over four years of production AI training, Meta observed RTSWs sending PFC to deep-buffer CTSWs, but never persistent PFC from CTSWs back to RTSWs—though Meta explicitly cautions this depends on GPU-vs-network throughput ratios and tight collective-network co-design.
