#!/usr/bin/env python3
"""Lab 07: Deterministic simulation of CS144 Checkpoint 6 IP Router LPM/TTL and Distance-Vector convergence."""
from __future__ import annotations

import ipaddress
import json
from dataclasses import dataclass

INFINITY = 16


@dataclass
class RouteEntry:
    prefix_int: int
    prefix_len: int
    next_hop: str | None
    interface_name: str


class RouterSim:
    def __init__(self) -> None:
        self.routes: list[RouteEntry] = []

    def add_route(self, cidr: str, next_hop: str | None, interface_name: str) -> None:
        ip_str, plen_str = cidr.split("/")
        prefix_int = int(ipaddress.IPv4Address(ip_str))
        self.routes.append(RouteEntry(prefix_int, int(plen_str), next_hop, interface_name))

    @staticmethod
    def _matches(dst_int: int, prefix_int: int, prefix_len: int) -> bool:
        if prefix_len == 0:
            return True
        mask = (0xFFFFFFFF << (32 - prefix_len)) & 0xFFFFFFFF
        return (dst_int & mask) == (prefix_int & mask)

    def forward(self, dst_ip: str, ttl: int) -> dict:
        if ttl <= 1:
            return {"action": "DROP_TTL", "interface": None, "next_hop": None, "new_ttl": 0}
        dst_int = int(ipaddress.IPv4Address(dst_ip))
        best: RouteEntry | None = None
        for r in self.routes:
            if self._matches(dst_int, r.prefix_int, r.prefix_len):
                if best is None or r.prefix_len > best.prefix_len:
                    best = r
        if best is None:
            return {"action": "DROP_NO_ROUTE", "interface": None, "next_hop": None, "new_ttl": ttl}
        return {
            "action": "FORWARD",
            "interface": best.interface_name,
            "next_hop": best.next_hop if best.next_hop is not None else dst_ip,
            "matched_prefix_len": best.prefix_len,
            "new_ttl": ttl - 1,
        }


def simulate_distance_vector_link_cut(poison_reverse: bool) -> int:
    """
    3-node chain A --1-- B --1-- C.
    Initially: dist_to_C: A=2 (via B), B=1 (via C), C=0.
    Link B-C fails at round 0. Count rounds until both A and B learn dist_to_C == INFINITY.
    """
    dist = {"A": 2, "B": 1}
    next_hop = {"A": "B", "B": "C"}

    # Link B-C fails: B's direct link to C is now INFINITY
    dist["B"] = INFINITY
    next_hop["B"] = None

    rounds = 0
    while (dist["A"] < INFINITY or dist["B"] < INFINITY) and rounds < 50:
        rounds += 1
        # Advertisements sent in lock-step
        adv_A_to_B = INFINITY if (poison_reverse and next_hop["A"] == "B") else dist["A"]
        adv_B_to_A = dist["B"]

        # Update B (only neighbor left is A)
        if adv_A_to_B + 1 < INFINITY:
            new_b = adv_A_to_B + 1
            new_nh_b = "A"
        else:
            new_b = INFINITY
            new_nh_b = None

        # Update A (only neighbor is B)
        if adv_B_to_A + 1 < INFINITY:
            new_a = adv_B_to_A + 1
            new_nh_a = "B"
        else:
            new_a = INFINITY
            new_nh_a = None

        dist["A"], next_hop["A"] = new_a, new_nh_a
        dist["B"], next_hop["B"] = new_b, new_nh_b

    return rounds


def simulate() -> dict:
    router = RouterSim()
    # Routes modeled directly from CS144 Checkpoint 6 Figure 2
    router.add_route("0.0.0.0/0", "171.67.76.1", "default")
    router.add_route("10.0.0.0/8", None, "eth0")
    router.add_route("192.168.0.0/24", None, "eth2")
    router.add_route("143.195.0.0/17", "143.195.0.1", "hs4_17")
    router.add_route("143.195.128.0/18", "143.195.0.1", "hs4_18")
    router.add_route("143.195.192.0/19", "143.195.0.1", "hs4_19")

    # Test LPM tie-breaking and TTL behavior
    res_lpm_19 = router.forward("143.195.200.5", ttl=64)
    res_lpm_18 = router.forward("143.195.130.5", ttl=64)
    res_direct = router.forward("192.168.0.2", ttl=10)
    res_default = router.forward("8.8.8.8", ttl=64)
    res_ttl_drop = router.forward("10.0.0.2", ttl=1)

    naive_dv_rounds = simulate_distance_vector_link_cut(poison_reverse=False)
    poison_rev_rounds = simulate_distance_vector_link_cut(poison_reverse=True)

    return {
        "lab_id": "lab07_ip_routing_lpm_bgp",
        "topic": "IP Routing, Longest-Prefix Match, and the BGP Internet",
        "fundamental_limit": "boundary_constraint",
        "metrics": {
            "lpm_143_195_200_5_matched_prefix": res_lpm_19["matched_prefix_len"],
            "lpm_143_195_200_5_interface": res_lpm_19["interface"],
            "lpm_143_195_130_5_matched_prefix": res_lpm_18["matched_prefix_len"],
            "direct_subnet_next_hop": res_direct["next_hop"],
            "default_route_interface": res_default["interface"],
            "ttl_1_packet_action": res_ttl_drop["action"],
            "naive_dv_count_to_infinity_rounds": naive_dv_rounds,
            "poison_reverse_convergence_rounds": poison_rev_rounds,
        },
        "takeaway": (
            f"LPM selects /19 ({res_lpm_19['interface']}) and /18 over broader prefixes, resolves direct "
            f"subnets to the destination IP ({res_direct['next_hop']}), and drops TTL=1 packets "
            f"({res_ttl_drop['action']}). On a link cut, naive distance-vector counts to infinity in "
            f"{naive_dv_rounds} rounds vs. {poison_rev_rounds} rounds with poison-reverse."
        ),
    }


if __name__ == "__main__":
    print(json.dumps(simulate(), indent=2))
