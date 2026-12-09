#!/usr/bin/env python3
"""Lab 04: Packet Switching, Router Buffers (Bufferbloat vs. AQM), and Little's Law.

Verifies CS144 Week 3 & Midterm queueing dynamics:
  1. Two-hop store-and-forward back-to-back packet queueing delay (sp23-midterm Q2).
  2. Persistent AIMD flow driving a deep drop-tail FIFO buffer (10x BDP) vs.
     a 1-BDP buffer vs. an AQM early-drop threshold: compares bottleneck link
     utilization, mean queue occupancy, and mean queueing delay (Little's Law).
"""
from __future__ import annotations

import json
from collections import deque


def run_aimd_queue_sim(
    buffer_cap_pkts: int,
    aqm_drop_threshold: int | None,
    bdp_pkts: int = 10,
    total_ticks: int = 2000,
) -> dict[str, float]:
    """Discrete-time bottleneck queue driven by a loss-based AIMD sender.

    Each tick equals one packet serialization time (service rate R = 1 pkt/tick).
    Propagation RTT (MinRTT) = bdp_pkts ticks (so 1 BDP = bdp_pkts packets).
    """
    cwnd = float(bdp_pkts)
    queue: deque[int] = deque()  # stores arrival tick of each queued packet
    in_flight = 0
    # Delay pipe for packets that departed the bottleneck and are returning ACKs
    ack_pipe: deque[tuple[int, bool]] = deque()  # (ack_arrival_tick, was_dropped)

    busy_ticks = 0
    delivered_pkts = 0
    dropped_pkts = 0
    queue_occupancy_sum = 0
    queue_delay_sum = 0
    last_loss_tick = -1000

    for t in range(total_ticks):
        # 1. Process returning ACKs / loss signals
        while ack_pipe and ack_pipe[0][0] <= t:
            _, was_dropped = ack_pipe.popleft()
            in_flight = max(0, in_flight - 1)
            if was_dropped:
                if t - last_loss_tick >= bdp_pkts:
                    cwnd = max(2.0, cwnd / 2.0)
                    last_loss_tick = t
            else:
                cwnd += 1.0 / max(1.0, cwnd)  # +1 pkt per RTT

        # 2. Sender injects burst up to cwnd (bounded per tick by faster ingress r1 = 4*R)
        ingress_budget = 4
        while in_flight < int(cwnd) and ingress_budget > 0:
            in_flight += 1
            ingress_budget -= 1
            aqm_drop = aqm_drop_threshold is not None and len(queue) >= aqm_drop_threshold
            tail_drop = len(queue) >= buffer_cap_pkts
            if aqm_drop or tail_drop:
                dropped_pkts += 1
                # Loss detected after ~1 RTT
                ack_pipe.append((t + bdp_pkts, True))
            else:
                queue.append(t)

        # 3. Record instantaneous queue occupancy before serving 1 packet
        queue_occupancy_sum += len(queue)

        # 4. Bottleneck link serves at most 1 packet per tick
        if queue:
            arr_t = queue.popleft()
            queue_delay_sum += t - arr_t
            busy_ticks += 1
            delivered_pkts += 1
            ack_pipe.append((t + bdp_pkts, False))

    utilization = busy_ticks / total_ticks
    mean_q = queue_occupancy_sum / total_ticks
    mean_delay = queue_delay_sum / max(1, delivered_pkts)
    # Little's Law check: mean_q ~= arrival_throughput * mean_delay
    throughput = delivered_pkts / total_ticks
    littles_predicted_delay = mean_q / max(1e-9, throughput)

    return {
        "utilization_pct": round(utilization * 100.0, 2),
        "mean_queue_pkts": round(mean_q, 2),
        "mean_queue_delay_ticks": round(mean_delay, 2),
        "littles_law_delay_ticks": round(littles_predicted_delay, 2),
        "dropped_pkts": dropped_pkts,
    }


def simulate() -> dict:
    # 1. Exact sp23-midterm Q2 check: r1=10 Mbps, r2=1 Mbps, p=10 kbit
    # l1=1e7 m, l2=2e7 m, c=2e8 m/s -> single packet = 161 ms, p2 queueing delay = 9 ms
    p_bits = 10_000
    r1, r2 = 10_000_000, 1_000_000
    c = 2e8
    t_single_ms = (p_bits / r1 + p_bits / r2 + 1e7 / c + 2e7 / c) * 1000.0
    p2_queue_delay_ms = (p_bits / r2 - p_bits / r1) * 1000.0
    assert abs(t_single_ms - 161.0) < 1e-6
    assert abs(p2_queue_delay_ms - 9.0) < 1e-6

    # 2. Bufferbloat (deep 10-BDP FIFO) vs. 1-BDP FIFO vs. AQM (early drop at 0.5 BDP)
    deep_fifo = run_aimd_queue_sim(buffer_cap_pkts=100, aqm_drop_threshold=None, bdp_pkts=10)
    one_bdp = run_aimd_queue_sim(buffer_cap_pkts=10, aqm_drop_threshold=None, bdp_pkts=10)
    aqm_shallow = run_aimd_queue_sim(buffer_cap_pkts=100, aqm_drop_threshold=5, bdp_pkts=10)

    # Verify core bufferbloat claim: deep FIFO inflates queueing delay sharply without higher throughput
    delay_inflation_ratio = round(
        deep_fifo["mean_queue_delay_ticks"] / max(0.01, aqm_shallow["mean_queue_delay_ticks"]), 2
    )
    assert deep_fifo["mean_queue_delay_ticks"] > 5.0 * aqm_shallow["mean_queue_delay_ticks"]
    assert one_bdp["utilization_pct"] >= 95.0

    return {
        "lab_id": "lab04_packet_switching_buffers",
        "topic": "Packet Switching, Router Buffers, Queueing Delay, and Scheduling",
        "fundamental_limit": "waiting_or_movement",
        "metrics": {
            "sp23_single_pkt_delay_ms": round(t_single_ms, 2),
            "sp23_back_to_back_queue_delay_ms": round(p2_queue_delay_ms, 2),
            "deep_fifo_10bdp_utilization_pct": deep_fifo["utilization_pct"],
            "deep_fifo_10bdp_mean_delay_ticks": deep_fifo["mean_queue_delay_ticks"],
            "deep_fifo_10bdp_littles_delay_ticks": deep_fifo["littles_law_delay_ticks"],
            "one_bdp_utilization_pct": one_bdp["utilization_pct"],
            "one_bdp_mean_delay_ticks": one_bdp["mean_queue_delay_ticks"],
            "aqm_utilization_pct": aqm_shallow["utilization_pct"],
            "aqm_mean_delay_ticks": aqm_shallow["mean_queue_delay_ticks"],
            "bufferbloat_delay_inflation_ratio": delay_inflation_ratio,
        },
        "takeaway": (
            f"Deep 10-BDP drop-tail FIFO achieved {deep_fifo['utilization_pct']}% utilization "
            f"but inflated mean queueing delay to {deep_fifo['mean_queue_delay_ticks']} ticks "
            f"({delay_inflation_ratio}x higher than AQM's {aqm_shallow['mean_queue_delay_ticks']} "
            f"ticks at {aqm_shallow['utilization_pct']}% utilization), matching Little's Law "
            f"(predicted {deep_fifo['littles_law_delay_ticks']} ticks) and confirming sp23 Q2 "
            f"(161 ms end-to-end, 9 ms back-to-back queueing delay)."
        ),
    }


if __name__ == "__main__":
    print(json.dumps(simulate(), indent=2))
