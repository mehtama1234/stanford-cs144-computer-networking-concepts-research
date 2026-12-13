# Stanford CS144 — Introduction to Computer Networking (Signal-Desk OS Research Desk)

> **Epistemic Status:** `review_status: "draft_awaiting_meaning_review"` · `claims_allowed: false`  
> Every research survey, 5-Rung Why-Ladder + 3-Layer MML brief, and Zero-GPU verification lab is grounded in SHA-256 pinned primary sources from [Stanford CS144 (Fall 2026, Keith Winstein)](https://cs144.github.io/) and verified external frontier networking standards.

---

## Repository Highlights

- **Primary Course Sources (`raw-material/auto-ingested/`):** **27 SHA-256 pinned PDFs** extracted from `https://cs144.github.io/` — all 8 lab checkpoints (`check0`–`check7`), lecture slides & notes, 4 practice exams with solutions (`21fa` & `sp23` midterms/finals), Keith Winstein's 65-page *Internet Security History*, and Saltzer & Kaashoek's *Principles of Computer System Design* (MIT 6.033).
- **Frontier Scan (`raw-material/frontier-sources/`):** **8 SHA-256 pinned primary frontier sources** spanning IETF RFC 9000 (QUIC), `draft-ietf-ccwg-bbr-07` (BBRv3), RFC 9330 (L4S), RFC 8985 (RACK-TLP), Meta SIGCOMM '24 (RoCEv2 AI Training), Ultra Ethernet v1.1, RFC 8446 (TLS 1.3), and RPKI specification vulnerabilities (`arXiv:2605.26986`).
- **3-Lens Survey:** [`analysis/survey/themes-and-3-lens-survey.md`](analysis/survey/themes-and-3-lens-survey.md) (Academia, Industrial Lab, Industry Production Reality, and Gap Diagnosis across all 8 pillars).
- **8 Deep Surveys (`research/deep-surveys/`):** Evidence-pinned technical deep dives citing only verified local files.
- **8 Validated 5-Rung Why-Ladder + 3-Layer MML Briefs (`mml/`):** All 8 pass `why_ladder.py validate` (`exit 0`, everyday words first, explicit analogy breakpoints, transfer puzzles + rubrics, `claims_allowed: false`).
- **8 Deterministic Zero-GPU Verification Labs (`labs/`):** Pure Python stdlib simulations reproducing every core mechanism (`python3 labs/run_all_labs.py` → `data/exports/lab-verification-results.json`).
- **24 NotebookLM Podcast Kit Files (`data/exports/notebooklm/`):** 3 files per topic (`*-notebooklm-source.md`, `*-clean-writeup.md`, `*-podcast-prompt.txt`) + `INDEX.md`.
- **Active Learning Workbench:** [`site/learn.html`](site/learn.html).

---

## 8 Thematic Pillars & Verified Lab Results

| # | Theme Slug | Fundamental Limit | Deep Survey & MML Brief | Zero-GPU Lab Highlight |
|---|---|---|---|---|
| 1 | `01-byte-stream-reassembly` | `information` | [Survey](research/deep-surveys/01-byte-stream-reassembly.md) · [MML](mml/01-byte-stream-reassembly.md) | 512 B stream reassembled through 64 B cap (8×) across 253 shuffled/overlapping inserts; exact byte match, peak memory `64/64 B` |
| 2 | `02-tcp-receiver-wraparound-and-flow-control` | `boundary_constraint` | [Survey](research/deep-surveys/02-tcp-receiver-wraparound-and-flow-control.md) · [MML](mml/02-tcp-receiver-wraparound-and-flow-control.md) | 39/39 `Wrap32` unwrap checks pass `< 2^31`; exceeding `2^31` causes exact `2^32` (4,294,967,296 B) wrap-epoch error; `window_size` caps at `65535` |
| 3 | `03-tcp-sender-retransmission-and-rtt-feedback` | `feedback_or_delay` | [Survey](research/deep-surveys/03-tcp-sender-retransmission-and-rtt-feedback.md) · [MML](mml/03-tcp-sender-retransmission-and-rtt-feedback.md) | RTO exponential backoff `[100, 200, 400, 800]` ms; zero-window probe holds RTO at `100` ms; Karn's rule prevents SRTT corruption (`98.75` vs `66.46` ms) |
| 4 | `04-packet-switching-buffers-and-queueing` | `waiting_or_movement` | [Survey](research/deep-surveys/04-packet-switching-buffers-and-queueing.md) · [MML](mml/04-packet-switching-buffers-and-queueing.md) | Deep 10-BDP FIFO suffers `15.84×` higher mean delay (`32.15` vs `2.03` ticks under AQM) matching Little's Law (`33.87` ticks) |
| 5 | `05-congestion-control-aimd-bbr-and-fairness` | `incentive_or_proxy_gap` | [Survey](research/deep-surveys/05-congestion-control-aimd-bbr-and-fairness.md) · [MML](mml/05-congestion-control-aimd-bbr-and-fairness.md) | AIMD converges 80/20 → Jain `1.0`; MIMD stalls at `0.735`; uncooperative flow starves polite AIMD to `2.82%` vs `97.18%` |
| 6 | `06-arp-link-layer-and-network-interface` | `information` | [Survey](research/deep-surveys/06-arp-link-layer-and-network-interface.md) · [MML](mml/06-arp-link-layer-and-network-interface.md) | 6-datagram burst emits `1` ARP (`5` throttled by 5s guard), flushes all `6` frames on reply, expires cleanly after 30s TTL |
| 7 | `07-ip-routing-lpm-and-bgp-internet` | `boundary_constraint` | [Survey](research/deep-surveys/07-ip-routing-lpm-and-bgp-internet.md) · [MML](mml/07-ip-routing-lpm-and-bgp-internet.md) | LPM selects `/19` over `/18` and `/0`, drops `TTL=1`; naive DV counts to infinity in `14` rounds vs `1` round with poison-reverse |
| 8 | `08-internet-security-tls-and-trust-boundaries` | `incentive_or_proxy_gap` | [Survey](research/deep-surveys/08-internet-security-tls-and-trust-boundaries.md) · [MML](mml/08-internet-security-tls-and-trust-boundaries.md) | Plaintext forgery rate `1.0` vs TLS/AEAD `0.0` (rogue CA still impersonates); BGP `/24` hijack rate `1.0` without RPKI vs `0.0` with RPKI ROA |

---

## Reproducible Verification Commands

```bash
# 1. Validate all 8 MML + Why-Ladder packets (must exit 0)
for f in mml/*.json; do
  python3 ../frontier-signal-atlas/engine/why_ladder.py validate "$f"
done

# 2. Run all 8 deterministic Zero-GPU verification labs
python3 labs/run_all_labs.py

# 3. Rebuild NotebookLM kits and Active Learning Workbench
python3 ../frontier-signal-atlas/engine/build_repo_pack.py --target .
```

## Website

`site/index.html` is the course's start page, built from the signal-desk-ui kit: one page for each unit, a sources page with every number, its source and where in it, and the kit's own CSS, one script and fonts in `site/sd-kit/`. It makes
no network request. The older pages stay in `site/`; the start page lists `earlier-index.html` and the pages its menu links to under "Earlier notes".

To rebuild it, with a signal-desk-ui checkout beside this one (run `npm ci` there once):

```bash
scripts/build_site_from_kit.sh ../signal-desk-ui
```

Open `site/index.html` in a browser; the folder also works from any static host. `site/site.json` records the kit
commit and the export date.
