#!/usr/bin/env python3
"""Lab 06: Deterministic simulation of CS144 Checkpoint 5 NetworkInterface & ARP soft-state cache."""
from __future__ import annotations

import json
from dataclasses import dataclass

BROADCAST_MAC = "ff:ff:ff:ff:ff:ff"
ARP_CACHE_TTL_MS = 30_000
ARP_RETRY_LIMIT_MS = 5_000


@dataclass
class Frame:
    eth_type: str  # "IPv4" or "ARP"
    src_mac: str
    dst_mac: str
    payload: dict


class NetworkInterfaceSim:
    def __init__(self, mac: str, ip: str) -> None:
        self.mac = mac
        self.ip = ip
        self.now_ms = 0
        # ip -> (mac, expires_at_ms)
        self.arp_cache: dict[str, tuple[str, int]] = {}
        # ip -> last_request_ms
        self.arp_pending_req: dict[str, int] = {}
        # ip -> list[(dgram_id, queued_at_ms)]
        self.pending_dgrams: dict[str, list[tuple[int, int]]] = {}
        self.transmitted: list[Frame] = []
        self.received_dgrams: list[int] = []
        self.arp_requests_sent = 0
        self.arp_requests_throttled = 0
        self.dgrams_dropped_unresolvable = 0

    def send_datagram(self, dgram_id: int, next_hop_ip: str) -> None:
        cached = self.arp_cache.get(next_hop_ip)
        if cached is not None and cached[1] > self.now_ms:
            self.transmitted.append(
                Frame("IPv4", self.mac, cached[0], {"dgram_id": dgram_id, "next_hop": next_hop_ip})
            )
            return

        self.pending_dgrams.setdefault(next_hop_ip, []).append((dgram_id, self.now_ms))
        last_req = self.arp_pending_req.get(next_hop_ip)
        if last_req is not None and (self.now_ms - last_req) < ARP_RETRY_LIMIT_MS:
            self.arp_requests_throttled += 1
            return

        self.arp_pending_req[next_hop_ip] = self.now_ms
        self.arp_requests_sent += 1
        self.transmitted.append(
            Frame(
                "ARP",
                self.mac,
                BROADCAST_MAC,
                {"opcode": "REQUEST", "sender_ip": self.ip, "sender_mac": self.mac, "target_ip": next_hop_ip},
            )
        )

    def recv_frame(self, frame: Frame) -> None:
        if frame.dst_mac not in (self.mac, BROADCAST_MAC):
            return
        if frame.eth_type == "IPv4":
            self.received_dgrams.append(frame.payload["dgram_id"])
            return
        if frame.eth_type == "ARP":
            sender_ip = frame.payload["sender_ip"]
            sender_mac = frame.payload["sender_mac"]
            # Learn mapping from both ARP requests and ARP replies for 30s
            self.arp_cache[sender_ip] = (sender_mac, self.now_ms + ARP_CACHE_TTL_MS)
            self.arp_pending_req.pop(sender_ip, None)

            # Flush any queued datagrams waiting for sender_ip
            queued = self.pending_dgrams.pop(sender_ip, [])
            for dgram_id, _ in queued:
                self.transmitted.append(
                    Frame("IPv4", self.mac, sender_mac, {"dgram_id": dgram_id, "next_hop": sender_ip})
                )

            if frame.payload["opcode"] == "REQUEST" and frame.payload["target_ip"] == self.ip:
                self.transmitted.append(
                    Frame(
                        "ARP",
                        self.mac,
                        sender_mac,
                        {"opcode": "REPLY", "sender_ip": self.ip, "sender_mac": self.mac, "target_ip": sender_ip},
                    )
                )

    def tick(self, ms_since_last_tick: int) -> None:
        self.now_ms += ms_since_last_tick
        expired_cache = [ip for ip, (_, exp) in self.arp_cache.items() if exp <= self.now_ms]
        for ip in expired_cache:
            del self.arp_cache[ip]

        for ip in list(self.pending_dgrams.keys()):
            kept = []
            for dgram_id, q_time in self.pending_dgrams[ip]:
                if (self.now_ms - q_time) >= ARP_RETRY_LIMIT_MS:
                    self.dgrams_dropped_unresolvable += 1
                else:
                    kept.append((dgram_id, q_time))
            if kept:
                self.pending_dgrams[ip] = kept
            else:
                del self.pending_dgrams[ip]


def simulate() -> dict:
    iface = NetworkInterfaceSim(mac="aa:bb:cc:00:00:01", ip="10.0.0.2")
    router_ip = "10.0.0.1"
    router_mac = "aa:bb:cc:00:00:ff"

    # Phase 1: Burst of 6 datagrams to unknown router within 1 second -> 1 ARP request, 5 throttled
    for dgram_id in range(1, 7):
        iface.send_datagram(dgram_id, router_ip)
        iface.tick(100)

    burst_arp_requests = iface.arp_requests_sent
    burst_throttled = iface.arp_requests_throttled
    queued_before_reply = len(iface.pending_dgrams.get(router_ip, []))

    # Phase 2: Router sends ARP reply at t=1500 ms -> cache populated, all 6 datagrams flushed
    iface.tick(900)
    iface.recv_frame(
        Frame(
            "ARP",
            router_mac,
            iface.mac,
            {"opcode": "REPLY", "sender_ip": router_ip, "sender_mac": router_mac, "target_ip": iface.ip},
        )
    )
    ipv4_sent_after_reply = sum(1 for f in iface.transmitted if f.eth_type == "IPv4")

    # Phase 3: Send datagram at t=10,000 ms (cache hit -> immediate transmit, no new ARP)
    iface.tick(8_500)
    iface.send_datagram(7, router_ip)
    arp_after_cache_hit = iface.arp_requests_sent

    # Phase 4: Advance past 30s TTL (expires at t=31,500 ms) -> cache miss triggers fresh ARP
    iface.tick(22_000)  # now_ms = 32,000
    cache_expired_cleanly = router_ip not in iface.arp_cache
    iface.send_datagram(8, router_ip)
    arp_after_expiry = iface.arp_requests_sent

    # Phase 5: Unresolvable neighbor times out queued datagram after 5s
    iface.send_datagram(9, "10.0.0.99")
    iface.tick(5_500)

    return {
        "lab_id": "lab06_arp_network_interface",
        "topic": "ARP, the Link Layer, and the Network Interface",
        "fundamental_limit": "information",
        "metrics": {
            "burst_datagrams_sent": 6,
            "burst_arp_requests_emitted": burst_arp_requests,
            "burst_arp_requests_throttled": burst_throttled,
            "queued_before_arp_reply": queued_before_reply,
            "flushed_ipv4_frames_after_reply": ipv4_sent_after_reply,
            "arp_requests_after_cache_hit": arp_after_cache_hit,
            "cache_expired_after_30s_ttl": cache_expired_cleanly,
            "arp_requests_after_30s_expiry": arp_after_expiry,
            "unresolvable_dgrams_dropped_after_5s": iface.dgrams_dropped_unresolvable,
        },
        "takeaway": (
            f"A 6-datagram burst to an unknown next hop emitted only {burst_arp_requests} ARP broadcast "
            f"({burst_throttled} throttled by the 5s rate limit), flushed all {ipv4_sent_after_reply} queued "
            f"datagrams upon ARP reply, served subsequent packets from cache, and cleanly expired soft state "
            f"after the 30s TTL."
        ),
    }


if __name__ == "__main__":
    print(json.dumps(simulate(), indent=2))
