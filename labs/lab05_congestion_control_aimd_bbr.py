#!/usr/bin/env python3
"""Lab 05: Deterministic simulation of AIMD convergence, MIMD unfairness, and the incentive/proxy gap."""
from __future__ import annotations

import json


def jains_fairness_index(values: list[float]) -> float:
    total = sum(values)
    sq_total = sum(v * v for v in values)
    if sq_total == 0.0:
        return 0.0
    return (total * total) / (len(values) * sq_total)


def run_aimd(w1: float, w2: float, capacity: float, epochs: int = 20) -> tuple[float, float, float]:
    """2-flow synchronized AIMD: AI = +1.0/RTT until w1+w2 >= capacity, then MD = /2."""
    for _ in range(epochs):
        while w1 + w2 < capacity:
            w1 += 1.0
            w2 += 1.0
        w1 *= 0.5
        w2 *= 0.5
    return w1, w2, jains_fairness_index([w1, w2])


def run_mimd(w1: float, w2: float, capacity: float, epochs: int = 20) -> tuple[float, float, float]:
    """2-flow synchronized MIMD: MI = *1.1/RTT until w1+w2 >= capacity, then MD = /2."""
    for _ in range(epochs):
        while w1 + w2 < capacity:
            w1 *= 1.1
            w2 *= 1.1
        w1 *= 0.5
        w2 *= 0.5
    return w1, w2, jains_fairness_index([w1, w2])


def run_aimd_vs_cheater(
    w_polite: float, w_cheater: float, capacity: float, epochs: int = 20
) -> tuple[float, float, float]:
    """Flow 1 obeys AIMD (+1, /2); Flow 2 cheats (+2, ignores loss with *0.95 backoff)."""
    for _ in range(epochs):
        while w_polite + w_cheater < capacity:
            w_polite += 1.0
            w_cheater += 2.0
        w_polite *= 0.5
        w_cheater *= 0.95
    return w_polite, w_cheater, jains_fairness_index([w_polite, w_cheater])


def simulate() -> dict:
    capacity = 100.0
    init_w1, init_w2 = 80.0, 20.0
    initial_jain = round(jains_fairness_index([init_w1, init_w2]), 4)

    aimd_w1, aimd_w2, aimd_jain = run_aimd(init_w1, init_w2, capacity, epochs=15)
    mimd_w1, mimd_w2, mimd_jain = run_mimd(init_w1, init_w2, capacity, epochs=15)
    polite_w, cheater_w, cheater_jain = run_aimd_vs_cheater(50.0, 50.0, capacity, epochs=15)

    # CS144 Week 4 BDP check: 5 Mbit/s * 100 ms = 62.5 KB
    bdp_kb = (5_000_000 * 0.100) / (8 * 1000)

    polite_share_pct = round(100.0 * polite_w / (polite_w + cheater_w), 2)
    cheater_share_pct = round(100.0 * cheater_w / (polite_w + cheater_w), 2)

    return {
        "lab_id": "lab05_congestion_control_aimd_bbr",
        "topic": "Congestion Control, AIMD, Rate/Delay Probing, and Fairness",
        "fundamental_limit": "incentive_or_proxy_gap",
        "metrics": {
            "cs144_bdp_example_kb": bdp_kb,
            "initial_jain_fairness_80_20": initial_jain,
            "aimd_final_jain_fairness": round(aimd_jain, 6),
            "aimd_final_windows": [round(aimd_w1, 2), round(aimd_w2, 2)],
            "mimd_final_jain_fairness": round(mimd_jain, 6),
            "mimd_final_windows": [round(mimd_w1, 2), round(mimd_w2, 2)],
            "cheater_scenario_jain_fairness": round(cheater_jain, 4),
            "polite_flow_share_pct": polite_share_pct,
            "cheater_flow_share_pct": cheater_share_pct,
        },
        "takeaway": (
            f"Starting from an 80/20 split (Jain={initial_jain}), cooperating AIMD flows converge to "
            f"Jain={round(aimd_jain, 6)}, while MIMD stays stuck at Jain={round(mimd_jain, 4)}. "
            f"When one flow cheats on loss backoff, the polite AIMD flow is starved to {polite_share_pct}% "
            f"vs. {cheater_share_pct}%, exposing the voluntary-compliance incentive gap."
        ),
    }


if __name__ == "__main__":
    print(json.dumps(simulate(), indent=2))
