# RFC 8446: The Transport Layer Security (TLS) Protocol Version 1.3

- **Source URL:** https://www.rfc-editor.org/info/rfc8446/
- **Status Note:** Proposed Standard (August 2018), subsequently obsoleted by RFC 9846 (July 2026) on the IETF Standards Track.
- **Author:** E. Rescorla (Mozilla)
- **Publication Date:** August 2018 (obsoletes RFCs 5077, 5246, 6961; updates RFCs 5705, 6066)
- **Inspection Scope:** `selected_sections_read` (Abstract, Table of Contents, Sections 1–2)
- **Lens:** Academia / Standards & Industry Production (Internet Transport Security)

## Verified Core Claims & Excerpts

1. **Security Properties & Threat Model (Section 1):**
   - Provides a secure channel over any reliable, in-order byte stream with three core properties against an active attacker with complete network control (`RFC 3552`):
     - **Authentication:** Server is always authenticated; client optionally authenticated via asymmetric signatures (RSA, ECDSA, EdDSA `RFC 8032`) or symmetric Pre-Shared Key (PSK).
     - **Confidentiality:** Post-establishment data is visible only to endpoints (note: TLS does not inherently hide message lengths, though record padding is supported against traffic analysis).
     - **Integrity:** Tampering with post-establishment data is detected.
   - Explicitly separates **handshake protocol** (authentication, parameter negotiation, shared key establishment, downgrade resistance) from **record protocol** (independent AEAD protection of traffic records).
   - TLS does *not* specify how applications interpret authentication certificates—trust boundary interpretation remains with higher-level protocols/PKI.

2. **Major Architectural Shifts from TLS 1.2 (Section 1.2):**
   - **AEAD-only symmetric ciphers:** Pruned all legacy non-AEAD ciphers, compression, DSA, custom DHE groups, and static RSA/DH key exchange.
   - **Mandatory forward secrecy** for all public-key key exchanges (`(EC)DHE`).
   - **Encrypted handshake after `ServerHello`:** Server certificates and `EncryptedExtensions` are encrypted in transit (reducing passive metadata exposure compared to TLS 1.2).
   - **1-RTT full handshake & optional 0-RTT early data:** Reduces connection setup latency by one full RTT; optional 0-RTT PSK early data saves another RTT at the cost of **replay vulnerability** (requiring single-use tickets, ClientHello recording, or freshness checks in Section 8 and Appendix E.5).
   - **HKDF-based key schedule:** Redesigned using HMAC-based Extract-and-Expand Key Derivation Function for formal cryptographic analysis and key separation.
   - **Version downgrade protection (Section 1.3 & 4.1.3)** and `supported_versions` extension to resist active downgrade attacks and broken middleboxes (with Middlebox Compatibility Mode in Appendix D.4).
