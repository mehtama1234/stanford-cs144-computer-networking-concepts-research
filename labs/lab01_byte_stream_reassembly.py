#!/usr/bin/env python3
"""Lab 01: Bounded Out-of-Order ByteStream + Reassembler Verification.

Verifies CS144 Checkpoints 0 & 1 invariants:
  1. Exact byte-stream equivalence under out-of-order, overlapping, duplicated,
     and capacity-clipped substring arrivals (including early EOF markers).
  2. Strict memory bound: bytes_buffered + count_bytes_pending <= capacity at
     every single step (no duplicate overlap storage).
  3. Stream length can far exceed capacity when the reader drains continuously.
"""
from __future__ import annotations

import json
import random
from collections import deque


class ByteStream:
    """In-memory flow-controlled finite byte stream (CS144 Checkpoint 0)."""

    def __init__(self, capacity: int) -> None:
        self.capacity = capacity
        self._buf: deque[int] = deque()
        self._closed = False
        self._bytes_pushed = 0
        self._bytes_popped = 0

    def available_capacity(self) -> int:
        return self.capacity - len(self._buf)

    def bytes_buffered(self) -> int:
        return len(self._buf)

    def bytes_pushed(self) -> int:
        return self._bytes_pushed

    def bytes_popped(self) -> int:
        return self._bytes_popped

    def is_closed(self) -> bool:
        return self._closed

    def is_finished(self) -> bool:
        return self._closed and len(self._buf) == 0

    def push(self, data: bytes) -> int:
        if self._closed or not data:
            return 0
        allowed = min(len(data), self.available_capacity())
        if allowed > 0:
            self._buf.extend(data[:allowed])
            self._bytes_pushed += allowed
        return allowed

    def close(self) -> None:
        self._closed = True

    def pop(self, length: int) -> bytes:
        n = min(length, len(self._buf))
        out = bytes(self._buf.popleft() for _ in range(n))
        self._bytes_popped += n
        return out


class Reassembler:
    """Bounded out-of-order byte-stream reassembler (CS144 Checkpoint 1)."""

    def __init__(self, capacity: int) -> None:
        self.stream = ByteStream(capacity)
        self._pending: dict[int, int] = {}  # unique stream_index -> byte value
        self._eof_index: int | None = None
        self.bytes_clipped = 0
        self.duplicate_bytes_ignored = 0

    def count_bytes_pending(self) -> int:
        return len(self._pending)

    def insert(self, first_index: int, data: bytes, is_last_substring: bool) -> None:
        first_unassembled = self.stream.bytes_pushed()
        first_unacceptable = first_unassembled + self.stream.available_capacity()

        end_index = first_index + len(data)
        if is_last_substring and end_index <= first_unacceptable:
            self._eof_index = end_index

        start = max(first_index, first_unassembled)
        stop = min(end_index, first_unacceptable)

        if end_index > first_unacceptable:
            self.bytes_clipped += end_index - max(first_index, first_unacceptable)

        for idx in range(start, stop):
            b = data[idx - first_index]
            if idx in self._pending:
                self.duplicate_bytes_ignored += 1
            else:
                self._pending[idx] = b

        # Flush contiguous prefix starting at first_unassembled
        contiguous = bytearray()
        cursor = first_unassembled
        while cursor in self._pending and len(contiguous) < self.stream.available_capacity():
            contiguous.append(self._pending.pop(cursor))
            cursor += 1
        if contiguous:
            self.stream.push(bytes(contiguous))

        if self._eof_index is not None and self.stream.bytes_pushed() == self._eof_index:
            self.stream.close()


def simulate() -> dict:
    rng = random.Random(14401)
    capacity = 64
    total_len = 512  # 8x larger than capacity
    ground_truth = bytes(rng.randrange(32, 127) for _ in range(total_len))

    reassembler = Reassembler(capacity=capacity)
    recovered = bytearray()
    peak_total_memory = 0
    peak_pending = 0
    total_inserts = 0

    # Generate overlapping, duplicated, out-of-order, and beyond-window substrings
    # plus an early EOF segment that must be clipped/deferred until the tail fits.
    reassembler.insert(total_len - 16, ground_truth[total_len - 16 :], is_last_substring=True)
    total_inserts += 1

    window_cursor = 0
    while not reassembler.stream.is_finished():
        # Create a chaotic batch of overlapping & out-of-order slices around current cursor
        batch: list[tuple[int, bytes, bool]] = []
        for offset in (32, 12, 0, 16, 8, 48, 80, 0, 20):
            idx = min(window_cursor + offset, total_len)
            seg_len = min(24, total_len - idx)
            is_last = (idx + seg_len) == total_len
            batch.append((idx, ground_truth[idx : idx + seg_len], is_last))
        rng.shuffle(batch)

        for first_idx, seg, is_last in batch:
            reassembler.insert(first_idx, seg, is_last)
            total_inserts += 1
            mem = reassembler.stream.bytes_buffered() + reassembler.count_bytes_pending()
            peak_total_memory = max(peak_total_memory, mem)
            peak_pending = max(peak_pending, reassembler.count_bytes_pending())
            assert mem <= capacity, f"Memory bound violated: {mem} > {capacity}"

        # Application drains a variable chunk from ByteStream reader
        drain_len = rng.randint(12, 28)
        chunk = reassembler.stream.pop(drain_len)
        recovered.extend(chunk)
        window_cursor = reassembler.stream.bytes_pushed()

    exact_match = bytes(recovered) == ground_truth
    assert exact_match, "Reassembled stream does not match ground truth!"
    assert reassembler.count_bytes_pending() == 0

    return {
        "lab_id": "lab01_byte_stream_reassembly",
        "topic": "Byte-Stream Abstraction and Bounded Out-of-Order Reassembly",
        "fundamental_limit": "information",
        "metrics": {
            "stream_length_bytes": total_len,
            "capacity_bytes": capacity,
            "stream_to_capacity_ratio": round(total_len / capacity, 2),
            "total_substring_inserts": total_inserts,
            "duplicate_bytes_ignored": reassembler.duplicate_bytes_ignored,
            "capacity_clipped_bytes": reassembler.bytes_clipped,
            "peak_total_memory_bytes": peak_total_memory,
            "peak_pending_bytes": peak_pending,
            "memory_bound_preserved": peak_total_memory <= capacity,
            "exact_byte_stream_match": exact_match,
        },
        "takeaway": (
            f"Reassembled a {total_len}-byte stream through a {capacity}-byte bounded "
            f"Reassembler+ByteStream ({total_len // capacity}x capacity) across {total_inserts} "
            f"shuffled/overlapping inserts with exact byte equivalence and peak memory "
            f"{peak_total_memory}/{capacity} bytes."
        ),
    }


if __name__ == "__main__":
    print(json.dumps(simulate(), indent=2))
