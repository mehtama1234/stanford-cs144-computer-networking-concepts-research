# Internet Security Fails Where Delegated Trust Proxies Diverge From User Incentives

> **Domain:** `stanford-cs144-computer-networking-concepts-research` · **Theme 8** · **Fundamental Limit:** `incentive_or_proxy_gap`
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
- **End-to-End Encryption vs. Unpatched Endpoints** (pp. 41–44): When cheap \$10 IoT devices communicate end-to-end with manufacturers without patches, opaque encryption prevents the device's owner from auditing or firewalling their own network, turning every cheap endpoint into a single point of failure.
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
