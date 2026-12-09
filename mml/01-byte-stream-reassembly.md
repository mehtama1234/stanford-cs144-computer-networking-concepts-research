# How do you rebuild a book in exact order from shuffled, repeated pages on a tiny desk?

> **Status:** `draft_awaiting_meaning_review` · `claims_allowed: false` · **Everyday words:** slot, gap, desk, copy, order

## Layer 1 — Everyday Puzzle & Plain Answer
**Puzzle:** How can a reader rebuild a long message in exact order when pieces arrive shuffled, repeated, or missing, while using only a small desk?

Give every piece a numbered slot so you can place it in exact order. Keep only one copy of each early piece on your small desk while waiting for a missing gap. Hand off pieces the moment the gap closes, and drop pieces that do not fit on the desk. This fails if two arriving pieces claim different words for the same slot, because numbering alone cannot tell which version is true.

## 5-Rung Why-Ladder (Fundamental Limit: `information`)
1. **What changed:** Separated incoming data into a fixed-capacity ByteStream plus a Reassembler that indexes every byte by its 64-bit stream position, deduplicates overlapping substrings, pushes contiguous prefixes immediately, and discards bytes past the shared capacity window.
2. **Why it helps:** Tagging every byte with a unique position lets out-of-order arrivals wait in exact slots without blocking later arrivals, while coalescing overlaps prevents duplicate bytes from consuming finite buffer memory.
3. **Why that matters:** Eliminates ordering loss and unbounded memory growth under packet reordering and duplication by ensuring every stored byte represents unique, unpushed information inside the receiver's memory cap.
4. **Simple picture:** A postal clerk with a 10-slot sorting tray receives numbered pages out of order: pages for the next missing slot go straight into the binder, future pages within 10 slots wait in their exact slot with duplicates tossed, and pages beyond slot 10 are rejected until the binder advances.
5. **What would disprove it:** Feed overlapping, duplicated, and out-of-order substrings totaling 10x the configured capacity into the Reassembler; if bytes_buffered + count_bytes_pending ever exceeds capacity or the drained ByteStream differs by a single byte from the ground-truth stream, the mechanism fails.

## Layer 2 — Familiar Example, Break Point & Transfer Check
- **Familiar situation:** Collecting numbered chapters of a serialized magazine in a small drawer: you bind Chapter 1 and Chapter 2 as soon as both arrive, hold Chapter 4 in its slot while waiting for Chapter 3, throw away a duplicate copy of Chapter 4, and refuse Chapter 50 if the drawer only holds ten slots.
- **Where the analogy breaks:** Physical magazine chapters are fixed-size chunks, whereas network substrings can start at any byte offset, overlap partially across arbitrary boundaries, and carry an end-of-stream marker before earlier gaps are filled.
- **Boundary / counterexample:** Assumes every arriving excerpt is an accurate slice of one unique underlying stream (no conflicting bytes at the same index) and that a single thread drives writes and reads.
- **Transfer puzzle:** A warehouse robot receives numbered parts for a 500-step assembly line, but its staging shelf holds only 20 parts. Parts arrive out of order, some boxes contain duplicate parts already on the shelf, and the final part marked 'LAST' arrives while part #498 is still missing. *What must the robot do with duplicate parts, parts numbered past the shelf limit, and the 'LAST' marker so assembly finishes cleanly without overflowing the shelf?*
  - *Strong answer:* Discards duplicates so each slot occupies at most one shelf spot, drops parts beyond current_step + remaining_shelf_space, and records the final step index without stopping the line until step #498 arrives and is installed.
  - *Common misconception:* Stops the assembly line as soon as the 'LAST' part arrives, or counts total shelf memory by the number of boxes received instead of unique part slots.

## Layer 3 — Technical Names & Provenance
- **Technical names:** **ByteStream** (flow-controlled in-memory pipe bounded by capacity that delivers bytes in exact FIFO order), **Reassembler** (out-of-order sorting stage that stitches indexed substrings into the ByteStream writer), **stream index** (64-bit zero-based slot number identifying each byte in the message), **first_unacceptable_index** (the far edge of the desk (bytes_pushed + available_capacity) beyond which bytes are dropped), **idempotent insertion** (receiving the same indexed byte once or many times leaves the exact same stream and at most one stored copy)
- **Source:** `research/deep-surveys/01-byte-stream-reassembly.md` (SHA-256: `58fd04e34173d788…`)
- **What proof does not establish:** Does not prove protection against Byzantine or corrupted conflicting substrings at the same index, nor multi-threaded concurrency safety, nor how sequence numbers wrap in 32-bit wire headers.
