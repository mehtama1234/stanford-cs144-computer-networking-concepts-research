#!/usr/bin/env python3
"""Lab 03: TCP Sender Retransmission, Exponential Backoff, and Karn's Ambiguity.

Verifies CS144 Checkpoint 3 & RFC 6298 sender dynamics:
  1. Deterministic tick-driven RTO exponential backoff (2^k * initial_RTO) under loss.
  2. Zero-window probing does NOT double RTO or increment consecutive retransmissions.
  3. Karn's ambiguity: sampling RTT from a retransmitted segment during an RTT spike
     corrupts SRTT and causes spurious retransmissions, whereas Karn's rule preserves
     accurate RTT tracking.
"""
from __future__ import annotations

import json


class Segment:
    def __init__(self, seqno: int, length: int, send_time_ms: int, retransmitted: bool = False) -> None:
        self.seqno = seqno
        self.length = length
        self.send_time_ms = send_time_ms
        self.retransmitted = retransmitted


class DeterministicTCPSender:
    """Simplified CS144 Checkpoint 3 TCPSender with deterministic tick()."""

    def __init__(self, initial_rto_ms: int = 100) -> None:
        self.initial_rto_ms = initial_rto_ms
        self.rto_ms = initial_rto_ms
        self.timer_running = False
        self.timer_elapsed_ms = 0
        self.consecutive_retransmissions = 0
        self.window_size = 1  # Initial assumed window size per check3.txt
        self.next_seqno = 0
        self.ackno = 0
        self.outstanding: list[Segment] = []
        self.now_ms = 0
        self.retransmit_log: list[tuple[int, int, int]] = []  # (time, seqno, rto_after)

    def in_flight(self) -> int:
        return sum(s.length for s in self.outstanding)

    def push(self, payload_len: int) -> list[Segment]:
        sent: list[Segment] = []
        effective_win = 1 if self.window_size == 0 else self.window_size
        avail = max(0, (self.ackno + effective_win) - self.next_seqno)
        to_send = min(payload_len, avail)
        if to_send > 0:
            seg = Segment(seqno=self.next_seqno, length=to_send, send_time_ms=self.now_ms)
            self.next_seqno += to_send
            self.outstanding.append(seg)
            sent.append(seg)
            if not self.timer_running:
                self.timer_running = True
                self.timer_elapsed_ms = 0
        return sent

    def receive_ack(self, ackno: int, window_size: int) -> None:
        self.window_size = window_size
        if ackno > self.ackno:
            self.ackno = ackno
            self.outstanding = [s for s in self.outstanding if (s.seqno + s.length) > self.ackno]
            self.rto_ms = self.initial_rto_ms
            self.consecutive_retransmissions = 0
            if self.outstanding:
                self.timer_running = True
                self.timer_elapsed_ms = 0
            else:
                self.timer_running = False
                self.timer_elapsed_ms = 0

    def tick(self, ms_elapsed: int) -> Segment | None:
        self.now_ms += ms_elapsed
        if not self.timer_running or not self.outstanding:
            return None
        self.timer_elapsed_ms += ms_elapsed
        if self.timer_elapsed_ms >= self.rto_ms:
            oldest = self.outstanding[0]
            oldest.retransmitted = True
            oldest.send_time_ms = self.now_ms
            if self.window_size > 0:
                self.consecutive_retransmissions += 1
                self.rto_ms *= 2
            self.timer_elapsed_ms = 0
            self.retransmit_log.append((self.now_ms, oldest.seqno, self.rto_ms))
            return oldest
        return None


def simulate_karns_ambiguity(use_karns_rule: bool) -> dict[str, float | int]:
    """Compare naive RTT sampling vs. Karn's rule under an RTT delay spike."""
    # Sequence of true one-way->round-trip delays (ms): stable 80ms, then spike to 160ms
    true_rtts = [80, 80, 80, 160, 160, 160, 160, 160]
    srtt = 80.0
    rto = 120.0
    spurious_retransmits = 0

    for true_rtt in true_rtts:
        if true_rtt > rto:
            # Timeout fires at t = rto; sender retransmits copy at t = rto.
            # Original packet's ACK actually arrives at t = true_rtt!
            spurious_retransmits += 1
            if not use_karns_rule:
                # Naive sender misattributes the original ACK to the retransmission:
                # measures bogus RTT = true_rtt - rto (e.g., 160 - 120 = 40 ms!)
                bogus_sample = true_rtt - rto
                srtt = 0.875 * srtt + 0.125 * bogus_sample
                rto = max(50.0, 1.5 * srtt)
            else:
                # Karn's rule: ignore ambiguous RTT sample and double RTO (backoff)
                rto *= 2.0
        else:
            # Unambiguous ACK: safe to update SRTT
            srtt = 0.875 * srtt + 0.125 * true_rtt
            rto = max(50.0, 1.5 * srtt)

    return {
        "final_srtt_ms": round(srtt, 2),
        "final_rto_ms": round(rto, 2),
        "spurious_retransmits": spurious_retransmits,
    }


def simulate() -> dict:
    # Part 1: Verify exact exponential backoff 2^k * initial_RTO under 3 consecutive losses
    sender = DeterministicTCPSender(initial_rto_ms=100)
    sender.receive_ack(ackno=0, window_size=1000)
    sender.push(500)

    rto_sequence = [sender.rto_ms]
    for wait in (100, 200, 400):
        retx = sender.tick(wait)
        assert retx is not None and retx.seqno == 0
        rto_sequence.append(sender.rto_ms)

    assert rto_sequence == [100, 200, 400, 800], f"Unexpected backoff: {rto_sequence}"
    assert sender.consecutive_retransmissions == 3

    # ACK advances -> resets RTO and consecutive retransmissions
    sender.receive_ack(ackno=500, window_size=0)
    assert sender.rto_ms == 100
    assert sender.consecutive_retransmissions == 0
    assert sender.in_flight() == 0

    # Part 2: Zero-window probe must NOT double RTO or increment consecutive_retransmissions
    probe_sent = sender.push(500)
    assert len(probe_sent) == 1 and probe_sent[0].length == 1
    sender.tick(100)
    assert sender.rto_ms == 100, "Zero-window probe should not double RTO"
    assert sender.consecutive_retransmissions == 0

    # Part 3: Karn's ambiguity comparison under RTT spike (80 ms -> 160 ms)
    naive_res = simulate_karns_ambiguity(use_karns_rule=False)
    karns_res = simulate_karns_ambiguity(use_karns_rule=True)
    assert karns_res["spurious_retransmits"] < naive_res["spurious_retransmits"]

    return {
        "lab_id": "lab03_tcp_sender_retransmission",
        "topic": "TCP Sender Retransmission, Exponential Backoff, and RTT Feedback",
        "fundamental_limit": "feedback_or_delay",
        "metrics": {
            "initial_rto_ms": 100,
            "backoff_rto_sequence_ms": rto_sequence,
            "zero_window_probe_bytes": probe_sent[0].length,
            "zero_window_rto_unchanged": sender.rto_ms == 100,
            "naive_spurious_retransmits": naive_res["spurious_retransmits"],
            "naive_corrupted_srtt_ms": naive_res["final_srtt_ms"],
            "karns_spurious_retransmits": karns_res["spurious_retransmits"],
            "karns_final_srtt_ms": karns_res["final_srtt_ms"],
        },
        "takeaway": (
            f"Under 3 consecutive losses, RTO doubled deterministically ({rto_sequence} ms) "
            f"while zero-window probing sent 1-byte probes without backoff; during an 80->160 ms "
            f"RTT spike, naive RTT sampling corrupted SRTT to {naive_res['final_srtt_ms']} ms "
            f"({naive_res['spurious_retransmits']} spurious retransmits) vs. Karn's rule "
            f"({karns_res['spurious_retransmits']} spurious retransmit, SRTT={karns_res['final_srtt_ms']} ms)."
        ),
    }


if __name__ == "__main__":
    print(json.dumps(simulate(), indent=2))
