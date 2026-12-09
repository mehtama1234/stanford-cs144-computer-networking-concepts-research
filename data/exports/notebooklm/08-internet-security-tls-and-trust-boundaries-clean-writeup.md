# Why can a locked web connection still be fooled when we trust the wrong middleman? — Clean Companion Writeup

> **Domain:** `stanford-cs144-computer-networking-concepts-research` · **Fundamental Limit:** `incentive_or_proxy_gap` · **Status:** `draft_awaiting_meaning_review`

## 1. Plain-Language Takeaway
**Puzzle:** Why can an encrypted web session or global route still be hijacked even when the math of encryption is unbroken?

A lock protects your message only when you share a secret key with the real receiver, not an imposter. Because you cannot meet every website in person, you trust outside voucher issuers and open route signs. If any trusted issuer signs a fake voucher or a rogue network announces a shorter detour, an attacker can intercept traffic without breaking the lock.

## 2. 5-Rung Why-Ladder
1. **What changed:** Internet security layers authenticated encryption (MAC/AEAD with shared session keys) and CA-signed certificates (TLS) over unauthenticated IP/BGP routing, while operational defenses add RPKI route origin validation and minimal-surface protocols like Mosh.
2. **Why it helps:** A shared secret key prevents an on-path attacker from forging valid MAC tags (unlike plain checksums that anyone can recompute), and cryptographic origin validation rejects unauthorized more-specific BGP prefix announcements before routers divert traffic.
3. **Why that matters:** It exposes the incentive_or_proxy_gap limit because users delegate identity and routing trust to proxies—173 root CAs, browser warning UIs, unauthenticated BGP neighbors, and vendor auto-updaters—whose commercial incentives often diverge from strict user security.
4. **Simple picture:** You put cash in a tamper-proof lockbox, but you ask any one of 173 strangers to vouch for who holds the matching key, and you let anyone post a new road sign redirecting the delivery truck to a fake storefront.
5. **What would disprove it:** Simulate an on-path attacker against plaintext checksums vs. AEAD-authenticated TLS and against unauthenticated BGP vs. RPKI ROA filtering: if checksums blocked tampering, or if a compromised CA failed to impersonate a site, or if unvalidated BGP blocked a more-specific /24 hijack, this explanation would be falsified.

## 3. Analogy & Where It Breaks
- **Familiar example:** A hotel guest checks a repair worker's badge signed by any one of 173 outside agencies, while the front desk silently accepts a local manager's master pass so corporate inspectors can enter rooms without triggering an alarm.
- **Where it breaks:** A physical hotel intruder must enter one room at a time, whereas a stolen CA private key or a hijacked more-specific BGP prefix can impersonate or divert millions of remote users simultaneously across the globe.

## 4. Active-Recall Transfer Check
- **Scenario:** A company lets any of 50 regional offices issue visitor badges that open every lab door. To avoid annoying employees during badge scans, the door vendor disables badge-revocation warnings when a local contractor badge overrides a restricted lab pin.
- **Question:** *Predict how an attacker bypasses the lab lock without picking it, and name the incentive gap creating the hole.*
- **Strong answer:** Predicts that an attacker compromises the weakest of the 50 offices (or installs a local contractor badge) to mint a valid fake badge without breaking the door lock, and names the vendor's incentive to avoid user friction over strict pin enforcement.
- **Common misconception:** Claims upgrading the door lock's steel cylinder (stronger cipher math) will stop forged badges from trusted issuers.
