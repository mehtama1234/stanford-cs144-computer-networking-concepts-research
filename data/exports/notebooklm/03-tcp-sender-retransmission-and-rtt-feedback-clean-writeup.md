# When a letter has no reply yet, how long should you wait before mailing another copy? — Clean Companion Writeup

> **Domain:** `stanford-cs144-computer-networking-concepts-research` · **Fundamental Limit:** `feedback_or_delay` · **Status:** `draft_awaiting_meaning_review`

## 1. Plain-Language Takeaway
**Puzzle:** When a sender gets no reply for a mailed packet, how should it decide when to resend without flooding a slow path or stalling on a lost packet?

Set a timer for the oldest unconfirmed packet and mail another copy only when the timer runs out. Double your wait after each missed reply so you do not flood a clogged road, and send a tiny probe if the receiver reports zero room. This breaks if you measure round-trip time from a resent copy, because you cannot tell which copy triggered the reply.

## 2. 5-Rung Why-Ladder
1. **What changed:** Tracked all unacknowledged nonzero-length segments in an outstanding queue guarded by a single deterministic retransmission timer that doubles RTO on each consecutive timeout (when window_size > 0), resets on new ackno progress, and probes zero-size windows with a 1-byte push.
2. **Why it helps:** Resending only the earliest unacknowledged segment on timeout guarantees eventual delivery despite silent packet drops, doubling RTO backs off load during sustained loss bursts, and zero-window probing elicits fresh receiver feedback to prevent permanent deadlock.
3. **Why that matters:** Prevents both indefinite stalling from lost packets and self-inflicted congestion storms when network feedback is delayed or missing.
4. **Simple picture:** Calling a friend across a noisy mountain valley: if you hear no echo after 2 seconds you shout once more, then wait 4 seconds, then 8 seconds so echoes do not pile up—and if they say 'hold on, hands full,' you gently tap every few seconds until they say they are ready.
5. **What would disprove it:** Inject a sudden RTT spike exceeding initial_RTO followed by a burst of drops; if a sender fails to double RTO on consecutive timeouts or samples RTT from ambiguous retransmissions, spurious retransmissions surge and throughput collapses.

## 3. Analogy & Where It Breaks
- **Familiar example:** Confirming an RSVP by mail when postcards can get lost or delayed in transit: you set a reminder on your calendar for the earliest unanswered invite, double the reminder gap if two reminders go unanswered, and never guess mail transit speed from an invite you mailed twice.
- **Where it breaks:** Mailed postcards carry discrete invitations, whereas TCP acknowledgments are cumulative over a continuous byte stream and also carry the receiver's current open buffer window in every reply.

## 4. Active-Recall Transfer Check
- **Scenario:** A warehouse dispatches delivery vans to a store over a foggy mountain road where receipts can be delayed or lost. When a van's receipt is late, the dispatcher sends a second van with the same cargo, and 10 minutes later a receipt finally arrives.
- **Question:** *Should the dispatcher use that receipt to estimate current road travel time, and what happens if the store calls to say its loading dock is full (zero space)?*
- **Strong answer:** Refuses to update the travel-time estimate because the receipt could belong to either the first or second van (Karn's ambiguity), and sends periodic small probes without exponential congestion backoff when the dock is full so it learns when space opens.
- **Common misconception:** Assumes the receipt must belong to the second van (making the road look falsely fast) and shrinks the timeout, triggering a cascade of duplicate vans.
