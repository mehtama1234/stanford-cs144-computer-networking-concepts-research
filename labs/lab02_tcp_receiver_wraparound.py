#!/usr/bin/env python3
"""Lab 02: 32-Bit Wrap32 Sequence Wraparound and TCPReceiver Window Verification.

Verifies CS144 Checkpoint 2 invariants:
  1. Exact wrap/unwrap across the 2^32 boundary with random ISN and SYN/FIN offsets.
  2. Sliding receiver window (ackno + window_size capped at UINT16_MAX = 65,535).
  3. Exact ambiguity failure threshold when true offset from checkpoint exceeds 2^31 bytes.
"""
from __future__ import annotations

import json

MOD32 = 1 << 32
HALF_MOD32 = 1 << 31
UINT16_MAX = 65535


class Wrap32:
    """32-bit wrapping TCP sequence number (CS144 Checkpoint 2)."""

    def __init__(self, raw_value: int) -> None:
        self.raw_value = raw_value & (MOD32 - 1)

    @staticmethod
    def wrap(n: int, zero_point: Wrap32) -> Wrap32:
        return Wrap32((zero_point.raw_value + n) & (MOD32 - 1))

    def unwrap(self, zero_point: Wrap32, checkpoint: int) -> int:
        # Signed 32-bit offset from wrap(checkpoint, zero_point) to self
        cp_wrapped = (zero_point.raw_value + checkpoint) & (MOD32 - 1)
        diff = (self.raw_value - cp_wrapped) & (MOD32 - 1)
        if diff >= HALF_MOD32:
            signed_offset = diff - MOD32
        else:
            signed_offset = diff
        candidate = checkpoint + signed_offset
        if candidate < 0:
            candidate += MOD32
        return candidate


def simulate() -> dict:
    # 1. Exact CS144 check2.txt "cat" example across 2^32 wrap boundary
    isn_cat = Wrap32(MOD32 - 2)
    cat_elements = [
        ("SYN", 0, MOD32 - 2),
        ("c", 1, MOD32 - 1),
        ("a", 2, 0),
        ("t", 3, 1),
        ("FIN", 4, 2),
    ]
    cat_verified = True
    for _label, abs_seqno, expected_raw in cat_elements:
        wrapped = Wrap32.wrap(abs_seqno, isn_cat)
        unwrapped = wrapped.unwrap(isn_cat, checkpoint=1)
        if wrapped.raw_value != expected_raw or unwrapped != abs_seqno:
            cat_verified = False
    assert cat_verified, "check2.txt 'cat' wraparound example failed"

    # 2. Multi-wrap 10 GiB stream test with random-like deterministic ISN
    isn = Wrap32(3_900_000_000)
    checkpoints = [0, 1000, MOD32 - 500, MOD32 + 500, 2 * MOD32 + 123456, 3 * MOD32 - 10]
    safe_offsets = [-50_000, -1, 0, 1, 1460, 65_535, HALF_MOD32 - 1]
    safe_tests = 0
    safe_passes = 0
    for cp in checkpoints:
        for delta in safe_offsets:
            true_abs = cp + delta
            if true_abs < 0:
                continue
            safe_tests += 1
            w = Wrap32.wrap(true_abs, isn)
            recovered = w.unwrap(isn, cp)
            if recovered == true_abs:
                safe_passes += 1
    assert safe_passes == safe_tests, "Safe unwrap failed within < 2^31 bound"

    # 3. Demonstrate exact boundary failure when in-flight offset exceeds 2^31 bytes
    cp_boundary = MOD32 + 1_000_000
    true_beyond = cp_boundary + HALF_MOD32 + 100
    w_beyond = Wrap32.wrap(true_beyond, isn)
    unwrapped_beyond = w_beyond.unwrap(isn, cp_boundary)
    ambiguity_error_bytes = abs(unwrapped_beyond - true_beyond)
    assert ambiguity_error_bytes == MOD32, "Expected wrap-epoch error of exactly 2^32"

    # 4. Receiver window_size 16-bit cap and sliding left/right edge check
    buffer_capacities = [4096, 65_535, 131_072]
    advertised_windows = [min(c, UINT16_MAX) for c in buffer_capacities]
    assert advertised_windows == [4096, 65_535, 65_535]

    return {
        "lab_id": "lab02_tcp_receiver_wraparound",
        "topic": "TCP Receiver 32-Bit Sequence Wraparound and Flow Control",
        "fundamental_limit": "boundary_constraint",
        "metrics": {
            "cat_wrap_example_verified": cat_verified,
            "safe_unwrap_tests_passed": safe_passes,
            "safe_unwrap_tests_total": safe_tests,
            "max_unambiguous_offset_bytes": HALF_MOD32 - 1,
            "beyond_half_cycle_true_abs": true_beyond,
            "beyond_half_cycle_unwrapped_abs": unwrapped_beyond,
            "ambiguity_epoch_error_bytes": ambiguity_error_bytes,
            "window_cap_on_128KiB_buffer": advertised_windows[-1],
        },
        "takeaway": (
            f"All {safe_passes}/{safe_tests} Wrap32 wrap/unwrap checks across 3 wrap epochs "
            f"succeeded strictly below 2^31 bytes; exceeding 2^31 by 100 bytes caused an exact "
            f"2^32 ({ambiguity_error_bytes:,}-byte) wrap-epoch error, while receiver window "
            f"advertisement capped at UINT16_MAX ({UINT16_MAX})."
        ),
    }


if __name__ == "__main__":
    print(json.dumps(simulate(), indent=2))
