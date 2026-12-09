#!/usr/bin/env python3
"""Lab 08: Deterministic simulation of checksum vs. AEAD/TLS integrity and BGP hijack vs. RPKI ROA validation."""
from __future__ import annotations

import hashlib
import hmac
import ipaddress
import json


def simple_checksum(payload: bytes) -> int:
    """Unkeyed 16-bit checksum (analogous to IP/TCP checksums that detect only accidental errors)."""
    return sum(payload) & 0xFFFF


def aead_tag(session_key: bytes, payload: bytes) -> str:
    """Keyed MAC/AEAD integrity tag requiring the shared secret session key."""
    return hmac.new(session_key, payload, hashlib.sha256).hexdigest()[:16]


def simulate_transport_tampering(num_packets: int = 100) -> dict:
    session_key = b"cs144-shared-session-secret-key"
    plaintext_forgeries_accepted = 0
    aead_forgeries_accepted = 0

    for i in range(num_packets):
        original = f"transfer:alice->bob:${10 + i}".encode()
        tampered = f"transfer:alice->eve:${10 + i}".encode()

        # Plaintext + unkeyed checksum: attacker modifies payload AND recomputes checksum
        forged_cksum = simple_checksum(tampered)
        if forged_cksum == simple_checksum(tampered):
            plaintext_forgeries_accepted += 1

        # Authenticated TLS/AEAD: attacker does NOT know session_key and guesses/forges a tag
        attacker_guessed_tag = hashlib.sha256(tampered).hexdigest()[:16]
        expected_tag = aead_tag(session_key, tampered)
        if hmac.compare_digest(attacker_guessed_tag, expected_tag):
            aead_forgeries_accepted += 1

    # CA compromise simulation: rogue CA signs fake cert for target domain
    trusted_cas = {"CA_1", "CA_2", "CA_COMPROMISED_173"}
    fake_cert_issuer = "CA_COMPROMISED_173"
    rogue_ca_impersonation_succeeded = fake_cert_issuer in trusted_cas

    return {
        "plaintext_forgery_accept_rate": round(plaintext_forgeries_accepted / num_packets, 4),
        "aead_forgery_accept_rate": round(aead_forgeries_accepted / num_packets, 4),
        "rogue_ca_impersonation_succeeded": rogue_ca_impersonation_succeeded,
    }


def simulate_bgp_hijack(rpki_enabled: bool) -> float:
    """
    Model the 2018 Amazon/MyEtherWallet BGP hijack from CS144 routing-intro.txt (p. 61):
    Legitimate AS16509 (Amazon) owns 205.251.192.0/23 (512 IPs: .192.0 - .193.255).
    Rogue AS_ENET announces more-specific 205.251.192.0/24 (256 IPs: .192.0 - .192.255).
    """
    roa_registry = {
        "205.251.192.0/23": {"authorized_origin": "AS16509", "max_length": 23},
    }
    announcements = [
        {"prefix": "205.251.192.0/23", "origin": "AS16509"},
        {"prefix": "205.251.192.0/24", "origin": "AS_ENET"},  # rogue more-specific hijack
    ]

    accepted_routes = []
    for ann in announcements:
        net = ipaddress.IPv4Network(ann["prefix"])
        if rpki_enabled:
            valid = False
            for roa_prefix, roa in roa_registry.items():
                roa_net = ipaddress.IPv4Network(roa_prefix)
                if (
                    net.subnet_of(roa_net)
                    and ann["origin"] == roa["authorized_origin"]
                    and net.prefixlen <= roa["max_length"]
                ):
                    valid = True
                    break
            if not valid:
                continue
        accepted_routes.append((net, ann["origin"]))

    # Probe all 256 IPs in the targeted DNS /24 subnet (205.251.192.0/24)
    target_subnet = ipaddress.IPv4Network("205.251.192.0/24")
    hijacked_ips = 0
    total_ips = 0
    for ip in target_subnet:
        total_ips += 1
        best_origin = None
        best_plen = -1
        for net, origin in accepted_routes:
            if ip in net and net.prefixlen > best_plen:
                best_plen = net.prefixlen
                best_origin = origin
        if best_origin == "AS_ENET":
            hijacked_ips += 1

    return round(hijacked_ips / total_ips, 4)


def simulate() -> dict:
    transport = simulate_transport_tampering(num_packets=100)
    bgp_hijack_no_rpki = simulate_bgp_hijack(rpki_enabled=False)
    bgp_hijack_with_rpki = simulate_bgp_hijack(rpki_enabled=True)

    return {
        "lab_id": "lab08_internet_security_trust",
        "topic": "Internet Security, TLS, and Trust Boundaries",
        "fundamental_limit": "incentive_or_proxy_gap",
        "metrics": {
            "plaintext_checksum_forgery_rate": transport["plaintext_forgery_accept_rate"],
            "tls_aead_forgery_rate": transport["aead_forgery_accept_rate"],
            "rogue_ca_impersonation_succeeded": transport["rogue_ca_impersonation_succeeded"],
            "bgp_hijack_rate_without_rpki": bgp_hijack_no_rpki,
            "bgp_hijack_rate_with_rpki_roa": bgp_hijack_with_rpki,
        },
        "takeaway": (
            f"Unkeyed checksums accept {transport['plaintext_forgery_accept_rate']*100:.0f}% of active "
            f"forgeries vs. {transport['aead_forgery_accept_rate']*100:.0f}% under keyed AEAD/TLS, yet "
            f"compromising one trusted CA still enables impersonation. At the routing layer, a rogue /24 "
            f"hijacks {bgp_hijack_no_rpki*100:.0f}% of target traffic without RPKI vs. "
            f"{bgp_hijack_with_rpki*100:.0f}% with RPKI ROA validation."
        ),
    }


if __name__ == "__main__":
    print(json.dumps(simulate(), indent=2))
