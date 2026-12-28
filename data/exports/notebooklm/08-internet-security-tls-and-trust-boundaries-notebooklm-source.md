# stanford-cs144-computer-networking-concepts-research — Why can a locked web connection still be fooled when we trust the wrong middleman?

# Internet Security Fails Where Delegated Trust Proxies Diverge From User Incentives

> **Domain:** `Stanford CS144 · Computer Networking` · **Theme 8** · **Fundamental Limit:** `incentive_or_proxy_gap`
> `review_status: draft_awaiting_meaning_review` · `claims_allowed: false`

## Provenance & Verified Local Sources
- `raw-material/auto-ingested/winstein-bad-attitude-guide-8april2016.txt` (Keith Winstein: *The Bad-Attitude Guide to Computer Security*)
- `raw-material/auto-ingested/21fa-final-ans.txt` (CS144 Fall 2021 Final Exam Answers — Q5 *TLS*)
- `raw-material/auto-ingested/sp23-final-ans.txt` (CS144 Spring 2023 Final Exam Answers — Q1 *Applications*, Q2 *Checksums vs. MAC/AEAD*)
- `raw-material/auto-ingested/routing-intro.txt` (CS144 Lecture Handout: *Internet Routing & BGP*, pp. 56–61 — *Lack of authentication in BGP* & Amazon/MyEtherWallet hijack)

---

## Why Do Unkeyed Checksums, Browser Trust Roots, and Unauthenticated Routes Break Under Active Attack?
Standard Internet headers (IP, UDP, TCP) include checksums, but checksums provide **zero protection against an active attacker** (`sp23-final-ans.txt`, Q2, p. 3). An adversary on the network path can alter the payload and recompute a matching checksum (or craft modifications that leave the checksum unchanged).

To preserve integrity against intentional tampering, protocols use a **Message Authentication Code (MAC)** or an **Authenticated Encryption with Associated Data (AEAD)** cipher—such as AES-OCB in Mosh (`winstein-bad-attitude-guide-8april2016.txt`, p. 6)—which relies on a **shared secret session key** known only to the sender and receiver (`sp23-final-ans.txt`, Q2, p. 3). Without that secret key, an on-path attacker cannot forge a valid authentication tag for a modified payload.

---

## 2. TLS Trust Model and Exact Compromise Boundaries
TLS runs on top of TCP to establish an encrypted, integrity-protected byte stream (`sp23-final-ans.txt`, Q1, p. 2; `check5.txt`, Figure 1, p. 2). During the handshake, a server presents a **certificate** binding its domain name to its **public key**, signed by a **Certification Authority (CA)** trusted by the client's browser (`sp23-final-ans.txt`, Q1, pp. 2–3).

`21fa-final-ans.txt` (Q5, pp. 13–16) maps the exact blast radius of four compromise scenarios against an on-path attacker:
1. **Attacker obtains server's public certificate**: Can do **nothing**—the certificate is public.
2. **Attacker steals server's current private key**: Can impersonate the server, decrypt current and (without forward secrecy) past sessions, and replay/forge traffic.
3. **Server deletes session key but keeps the same public/private key pair**: Does **not** stop the attacker, who still holds the private key.
4. **Server rotates to a brand-new key pair and certificate**: Stops future impersonation and future decryption, though past traffic recorded under the old non-PFS key pair remains decryptable.
5. **Attacker steals ANY trusted CA's private key**: Cannot decrypt past sessions (lacks the server's private key), **but can forge a valid certificate to impersonate any website** to any user whose browser trusts that CA.

---

## 3. Winstein's Critique: Complexity, CAs, Incentives, and Blind Spots
Keith Winstein's *Bad-Attitude Guide to Computer Security* (`winstein-bad-attitude-guide-8april2016.txt`) exposes how real-world security fails not merely from missing math, but from **protocol bloat, weak trust proxies, and misaligned vendor incentives**:

- **Committee Complexity & Logic Bugs Over Memory Safety** (pp. 6–20): During Mosh's lifetime, TLS and SSH suffered major vulnerabilities (`goto fail`, `GnuTLS verify`, `Heartbleed`, `Lucky Thirteen`, `BEAST`, `CRIME`, `POODLE`, `FREAK`, `Logjam`, RC4 attacks, plus SSH auth/trust bugs). Only a small minority (`Heartbleed`, 2 SSH bugs) would have been prevented by memory safety; most were protocol and verification logic flaws caused by feature bloat. Mosh's minimal UDP + AES-OCB design omitted TLS, cipher negotiation, public-key crypto, replay caches, and root privileges.
- **HTTPS's Weak Promise & Browser Incentive Gaps** (pp. 23–29): HTTPS promises only that *one of ~173 root CAs* once attested to domain control, and provides no post-download proof of file authorship. Worse, when sites attempt **certificate pinning** (HSTS or hardcoded browser pins), browsers still allow locally installed "private" root CAs (used by corporate virus-scanning middleboxes) to MITM sessions without a persistent warning—because a browser that breaks corporate firewalls risks losing market share.
- **Unconfirmed Forward Secrecy** (pp. 36–38): Forward secrecy requires a ratchet at time `t` and a key-deletion event at time `u`, after which key compromise cannot decode pre-`t` ciphertext. Yet clients have no authenticated way to verify that `u` actually occurred on the server.
- **Password Hashing & Delegation** (pp. 32–33): Collecting user passwords creates unnecessary server-side breach liability; delegating authentication (public-key auth or OpenID Connect) avoids ever handling user passwords.
- **Sender-to-Receiver Encryption vs. Unpatched Endpoints** (pp. 41–44): When cheap \$10 IoT devices communicate sender-to-receiver with manufacturers without patches, opaque encryption prevents the device's owner from auditing or firewalling their own network, turning every cheap endpoint into a single point of failure.
- **Unconsented Auto-Updates** (pp. 62–64): Retaining silent auto-update power makes the software vendor itself part of the user's attack surface ("we might become bad").

---

## 4. Routing-Layer Trust Failure: Unauthenticated BGP Hijacks
Security failures are not confined to TLS. As `routing-intro.txt` (pp. 56–61) emphasizes, **BGP has no built-in authentication or origin validation**: any Autonomous System can announce any IP prefix, and routers will believe it.

The resulting harms are loss of availability, IP address abuse, and fake endpoints (`routing-intro.txt`, p. 59). A concrete real-world example documented in `routing-intro.txt` (pp. 60–61) is the April 2018 **Amazon / MyEtherWallet BGP hijack**:
- Amazon operated `205.251.192.0/23` hosting DNS servers for `myetherwallet.com`.
- An external network (`eNET`) announced the more-specific prefix `205.251.192.0/24`.
- Because IP routers follow **Longest-Prefix Match**, traffic destined for Amazon's DNS servers was diverted to a fake DNS server, redirecting users to a fake `myetherwallet.com` endpoint and stealing **\$17M in Ethereum**.

Defending against prefix hijacks requires out-of-band cryptographic origin validation (such as RPKI Route Origin Authorizations, ROAs) so routers reject announcements from unauthorized origin ASes, paired with authenticated application-layer channels (TLS) so diverted traffic cannot silently impersonate the true endpoint.

---

## 5. Fundamental Limit: Misaligned Incentives & Trust Proxies (`incentive_or_proxy_gap`)
Internet security bottoms out in the **`incentive_or_proxy_gap`** limit:
- Users cannot directly verify every remote server, every software update, or every BGP route announcement across the global Internet.
- Instead, the Internet delegates trust to **proxies**—173 root CAs, browser padlock indicators, unauthenticated BGP neighbor announcements, corporate middleboxes, and vendor auto-updaters.
- Whenever a proxy's economic or operational incentives diverge from the end user's security boundary (browser vendors prioritizing market share over pin enforcement, ISPs skipping route filtering, manufacturers shipping unpatched \$10 devices, or committees piling features into TLS), attackers exploit the gap between the proxy's signal and real cryptographic authenticity.

---

## 6. Deterministic Verification Hook
Implemented in `labs/lab08_internet_security_trust.py`: deterministically simulates on-path interception and forgery across four regimes—plaintext (checksum-only) vs. authenticated TLS-style AEAD handshake, and unauthenticated BGP prefix hijack (more-specific `/24` overriding `/23`) without RPKI vs. with RPKI ROA validation—quantifying attack interception rates and showing why both routing-layer and transport-layer authentication are needed.

---

# Why can a locked web connection still be fooled when we trust the wrong middleman?

> Why can an encrypted web session or global route still be hijacked even when the math of encryption is unbroken?

## The Core Answer

A lock protects your message only when you share a secret key with the real receiver, not an imposter. Because you cannot meet every website in person, you trust outside voucher issuers and open route signs. If any trusted issuer signs a fake voucher or a rogue network announces a shorter detour, an attacker can intercept traffic without breaking the lock.

## Five Steps Down to the Root Limit (Incentive Or Proxy Gap)
1. **What changed:** Internet security layers authenticated encryption (MAC/AEAD with shared session keys) and CA-signed certificates (TLS) over unauthenticated IP/BGP routing, while operational defenses add RPKI route origin validation and minimal-surface protocols like Mosh.
2. **Why it helps:** A shared secret key prevents an on-path attacker from forging valid MAC tags (unlike plain checksums that anyone can recompute), and cryptographic origin validation rejects unauthorized more-specific BGP prefix announcements before routers divert traffic.
3. **Why that matters:** It exposes the incentive_or_proxy_gap limit because users delegate identity and routing trust to proxies—173 root CAs, browser warning UIs, unauthenticated BGP neighbors, and vendor auto-updaters—whose commercial incentives often diverge from strict user security.
4. **Concrete picture:** You put cash in a tamper-proof lockbox, but you ask any one of 173 strangers to vouch for who holds the matching key, and you let anyone post a new road sign redirecting the delivery truck to a fake storefront.
5. **What would disprove it:** Simulate an on-path attacker against plaintext checksums vs. AEAD-authenticated TLS and against unauthenticated BGP vs. RPKI ROA filtering: if checksums blocked tampering, or if a compromised CA failed to impersonate a site, or if unvalidated BGP blocked a more-specific /24 hijack, this explanation would be falsified.

## Where This Applies — and Where It Stops
- **Familiar situation:** A hotel guest checks a repair worker's badge signed by any one of 173 outside agencies, while the front desk silently accepts a local manager's master pass so corporate inspectors can enter rooms without triggering an alarm.
- **Where this stops matching:** A physical hotel intruder must enter one room at a time, whereas a stolen CA private key or a hijacked more-specific BGP prefix can impersonate or divert millions of remote users simultaneously across the globe.
- **Boundary / counterexample:** Strong transport encryption cannot protect endpoints when a trusted CA or local root middlebox is compromised, when BGP hijacks unencrypted DNS/control traffic, or when protocol complexity introduces verification bugs like goto fail.
- **Transfer check:** A company lets any of 50 regional offices issue visitor badges that open every lab door. To avoid annoying employees during badge scans, the door vendor disables badge-revocation warnings when a local contractor badge overrides a restricted lab pin. *Predict how an attacker bypasses the lab lock without picking it, and name the incentive gap creating the hole.*
  - *Strong answer:* Predicts that an attacker compromises the weakest of the 50 offices (or installs a local contractor badge) to mint a valid fake badge without breaking the door lock, and names the vendor's incentive to avoid user friction over strict pin enforcement.
  - *Common misconception:* Claims upgrading the door lock's steel cylinder (stronger cipher math) will stop forged badges from trusted issuers.

## Technical Terms & Sources
- **Technical terms:** **MAC / AEAD Cipher** (a keyed lock that binds integrity to a shared secret so attackers cannot forge tags), **Certification Authority (CA)** (one of roughly 173 outside voucher issuers that browsers trust to vouch for site keys), **Forward Secrecy (PFS)** (deleting old session keys after time u so stealing a later key cannot unlock past messages), **BGP Prefix Hijack & RPKI ROA** (diverting traffic with a fake more-specific detour versus checking cryptographic route ownership), **Trust Boundary / Attack Surface** (every middleman, feature, or silent updater whose failure can bypass the user's lock)
- **Source:** `research/deep-surveys/08-internet-security-tls-and-trust-boundaries.md` (SHA-256: `ee7d5e1eef3cb883…`)
- **Scope limits:** CS144 exams and Winstein's 2016 guide analyze TLS/CA compromise models, Mosh's minimal design, and the 2018 MyEtherWallet BGP hijack, but do not measure post-2023 global RPKI deployment rates or TLS 1.3 Certificate Transparency adoption.

*Draft under human review.*
