# Why can a locked web connection still be fooled when we trust the wrong middleman?

> **Status:** `draft_awaiting_meaning_review` · `claims_allowed: false` · **Everyday words:** lock, voucher, key, fake, detour

## Layer 1 — Everyday Puzzle & Plain Answer
**Puzzle:** Why can an encrypted web session or global route still be hijacked even when the math of encryption is unbroken?

A lock protects your message only when you share a secret key with the real receiver, not an imposter. Because you cannot meet every website in person, you trust outside voucher issuers and open route signs. If any trusted issuer signs a fake voucher or a rogue network announces a shorter detour, an attacker can intercept traffic without breaking the lock.

## 5-Rung Why-Ladder (Fundamental Limit: `incentive_or_proxy_gap`)
1. **What changed:** Internet security layers authenticated encryption (MAC/AEAD with shared session keys) and CA-signed certificates (TLS) over unauthenticated IP/BGP routing, while operational defenses add RPKI route origin validation and minimal-surface protocols like Mosh.
2. **Why it helps:** A shared secret key prevents an on-path attacker from forging valid MAC tags (unlike plain checksums that anyone can recompute), and cryptographic origin validation rejects unauthorized more-specific BGP prefix announcements before routers divert traffic.
3. **Why that matters:** It exposes the incentive_or_proxy_gap limit because users delegate identity and routing trust to proxies—173 root CAs, browser warning UIs, unauthenticated BGP neighbors, and vendor auto-updaters—whose commercial incentives often diverge from strict user security.
4. **Simple picture:** You put cash in a tamper-proof lockbox, but you ask any one of 173 strangers to vouch for who holds the matching key, and you let anyone post a new road sign redirecting the delivery truck to a fake storefront.
5. **What would disprove it:** Simulate an on-path attacker against plaintext checksums vs. AEAD-authenticated TLS and against unauthenticated BGP vs. RPKI ROA filtering: if checksums blocked tampering, or if a compromised CA failed to impersonate a site, or if unvalidated BGP blocked a more-specific /24 hijack, this explanation would be falsified.

## Layer 2 — Familiar Example, Break Point & Transfer Check
- **Familiar situation:** A hotel guest checks a repair worker's badge signed by any one of 173 outside agencies, while the front desk silently accepts a local manager's master pass so corporate inspectors can enter rooms without triggering an alarm.
- **Where the analogy breaks:** A physical hotel intruder must enter one room at a time, whereas a stolen CA private key or a hijacked more-specific BGP prefix can impersonate or divert millions of remote users simultaneously across the globe.
- **Boundary / counterexample:** Strong transport encryption cannot protect endpoints when a trusted CA or local root middlebox is compromised, when BGP hijacks unencrypted DNS/control traffic, or when protocol complexity introduces verification bugs like goto fail.
- **Transfer puzzle:** A company lets any of 50 regional offices issue visitor badges that open every lab door. To avoid annoying employees during badge scans, the door vendor disables badge-revocation warnings when a local contractor badge overrides a restricted lab pin. *Predict how an attacker bypasses the lab lock without picking it, and name the incentive gap creating the hole.*
  - *Strong answer:* Predicts that an attacker compromises the weakest of the 50 offices (or installs a local contractor badge) to mint a valid fake badge without breaking the door lock, and names the vendor's incentive to avoid user friction over strict pin enforcement.
  - *Common misconception:* Claims upgrading the door lock's steel cylinder (stronger cipher math) will stop forged badges from trusted issuers.

## Layer 3 — Technical Names & Provenance
- **Technical names:** **MAC / AEAD Cipher** (a keyed lock that binds integrity to a shared secret so attackers cannot forge tags), **Certification Authority (CA)** (one of roughly 173 outside voucher issuers that browsers trust to vouch for site keys), **Forward Secrecy (PFS)** (deleting old session keys after time u so stealing a later key cannot unlock past messages), **BGP Prefix Hijack & RPKI ROA** (diverting traffic with a fake more-specific detour versus checking cryptographic route ownership), **Trust Boundary / Attack Surface** (every middleman, feature, or silent updater whose failure can bypass the user's lock)
- **Source:** `research/deep-surveys/08-internet-security-tls-and-trust-boundaries.md` (SHA-256: `ee7d5e1eef3cb883…`)
- **What proof does not establish:** CS144 exams and Winstein's 2016 guide analyze TLS/CA compromise models, Mosh's minimal design, and the 2018 MyEtherWallet BGP hijack, but do not measure post-2023 global RPKI deployment rates or TLS 1.3 Certificate Transparency adoption.
