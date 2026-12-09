# The Fault in Our Drafts: Vulnerabilities in RPKI Specification and Software (arXiv:2605.26986v1)

- **Source URL:** https://arxiv.org/html/2605.26986v1
- **Publication / Venue:** IEEE (arXiv:2605.26986v1 [cs.CR]), May 26, 2026
- **Authors:** Oliver Jacobsen, Tobias Kirsch, Haya Schulmann, Niklas Vogel, Michael Waidner (ATHENE, Goethe-Universität Frankfurt, Fraunhofer SIT, TU Darmstadt)
- **Inspection Scope:** `selected_sections_read` (Abstract, Sections I–V.C)
- **Lens:** Academia (Security Research & Empirical Internet Measurement) & Industry Production (Inter-Domain BGP Routing Security)

## Verified Core Claims & Excerpts

1. **RPKI Deployment Scale & Ecosystem (Sections I–II):**
   - BGP routing announcements lack built-in cryptographic authenticity, leaving inter-domain routing vulnerable to prefix origin hijacks.
   - RPKI (Resource Public Key Infrastructure, specified across **50 RFCs** starting with `RFC 6480` in 2012) binds IP prefixes and ASNs to public keys under the 5 RIR trust anchors, issuing signed Route Origin Authorizations (ROAs), manifests, and CRLs across **>400K objects** in **~100 publication point repositories**.
   - **Real-world adoption cited:** More than **55%** of Internet prefixes are certified with RPKI ROAs, and about **30%** of networks validate BGP announcements with Route Origin Validation (ROV).
   - **Validator software concentration (citing NLNetlabs ROV measurement):** Routinator (`72%`), rpki-client (`21%`), FORT-validator (`5%`), and `<3%` unmaintained others.

2. **Systemic RFC Specification Flaws Propagating Into Production (Abstract, Sections I, IV–V):**
   - Using structure-aware differential fuzzing (~20 million test objects across Routinator, rpki-client, and FORT) plus a live Internet RPKI crawler across all 5 RIRs and delegated repositories, the authors traced practical vulnerabilities directly back to flaws in the 50 RPKI RFCs:
     - **24 of 52** previously known RPKI vulnerabilities and **7 of 32** registered RPKI CVEs stem directly from flawed RFC requirements (not isolated coding bugs).
     - **61 unique validation inconsistencies** found across the three dominant Relying Party (RP) validators (`38` in certificate processing, `11` in parsing, `12` in ROA/CRL/manifest validation); **23** trace directly to **12 specification flaws** in the RFCs (8 novel), plus **2 novel crash CVEs** (one in FORT, one in Routinator).
   - **Taxonomy of RFC specification flaws (Section IV-C):** Conflicting requirements, unspecified corner cases, vagueness, cross-RFC complexity, and operationally infeasible requirements.

3. **Concrete Production Failure Modes (Sections I & V.A–V.C):**
   - **Determinism break:** Because RPKI is a global trust infrastructure, divergent validator outputs on identical repository state break uniform BGP filtering across ASes.
   - **RFC 8360 vs. RFC 7318 / RFC 6487 conflict (Section V-A):** `rpki-client` rejects new RFC 8360 OIDs while `FORT` fails mixed-OID validation—meaning adopting the newer resilience-oriented RFC 8360 profile on a parent RIR certificate (e.g., RIPE NCC) would recursively invalidate its entire child RPKI tree on `rpki-client` and `FORT`.
   - **X.509 extension conflicts (Section V-B):** `RFC 6487` §1 requires unlisted extensions to be absent, while §4.8 says unrecognized non-critical extensions "MAY" be ignored; `rpki-client` inherits OpenSSL's handling and accepts critical extensions unknown to RPKI (like SAN). A real-world extension issue previously caused **6K Amazon prefixes** to fail validation.
   - **RRDP HTTPS contradiction (Section V-C):** `RFC 8182` mandates ignoring HTTPS certificate failures when fetching RRDP repositories (because RPKI objects are self-signed), contradicting `RFC 8446`/HTTPS norms; in practice, **no current RP implementation follows RFC 8182** and all abort fetching on faulty HTTPS certificates.
