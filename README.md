<p align="center"><img src="docs/assets/edzio-header.jpg" alt="A pixel-art researcher in front of a lime card of manifolds, vectors and formulas, one symbol hidden under a magenta bar" width="100%"></p>

<p><img src="docs/assets/edzio-logo.svg" alt="E.D.Z.I.O. logo: black pixel letters on lime, with a magenta bar" width="200"></p>

# EDZIO

**E.D.Z.I.O.: Experience Diagnostics & Zero-trust Inference Orchestrator.** An evidence-first engine for UX,
product and market research from public sources. It captures public pages politely, audits them, maps
competitors and turns what it finds into findings, rankings and PDFs, where every number has a source, a date
and a stated uncertainty.

The name is a joke that stuck: Edzio is the friendly Polish short form of Edward. The acronym is meant seriously:
- **Experience:** what people meet on a product's surface;
- **Diagnostics:** audits, rubrics and checks;
- **Zero-trust:** nothing counts until it is sourced, dated and checked;
- **Inference:** the lenses, the ledger and the referee;
- **Orchestrator:** studies, steps and the agents that read them.

Studies run with EDZIO are published at [pequ.dev/publications](https://pequ.dev/publications/). The study
definitions and their data are kept in a private repository; this repository holds the engine.

## Lineage: ACHERON

EDZIO grows out of **ACHERON**, a forensic contradiction engine: a research architecture for finding records
that can't all be true and scoring competing versions of events. Its whitepaper (v. 17) is included for
scientific reference in [`docs/acheron/`](docs/acheron/). EDZIO takes the method into research practice:

- **Seven layers as the study pipeline:** policy, capture, sanitising, routing, extraction, an immutable ledger,
  contradiction and arbitration (§ 2.0–2.7).
- **The hexad:** three lenses and three adversaries on one frozen snapshot (M.A.G.I. and ACHIRAL, § 10).
- **The referee:** EII triage, controller states, ranking stability (§ 11–12).
- **Decalogues:** typed invariants as checks (§ 11.3): a shop, a regulated vendor, a design system, a trading
  surface.
- **Evidence handling:** the bitemporal ledger and four support states (§ 4.1.2, § 9.3.1); minimal inconsistent
  sets (§ 4.4.2); source families, likelihood ratios and expected information gain (§ 3.2–3.3, § 4.1.4, § 6.2).
- **Honesty rules:** simulated values are judgments; synthetic records are never evidence; agreement on one model
  is not independence; UNKNOWN is never PASS; no evaluation of real people (§ 10.8).

Ideas are **ported, not imported**. Each ported function names its source and section, and parity tests compare
it with the original (`tests/fixtures/acheron-parity.json`). EDZIO runs without ACHERON.

## Run

```bash
uv sync                          # Python 3.13, pinned versions
uv run edzio test                # offline suite (pytest); extra args go to pytest
uv run edzio test --ci           # as CI: ci hypothesis profile, coverage gate
uv run edzio test -m chrome      # Playwright capture and PDF render in the installed Chrome
npm install                      # optional: ajv for the Python–ajv contract test
```

In a host repository, put an `edzio.toml` at its root to say where studies, data and outputs live (see
`src/edzio/paths.py`), then run from there: `uv run edzio run <study> list|all|<step>`,
`uv run edzio validate`, `uv run edzio brief <role> "<target>"`.

Markers: `slow`, `chrome` (the installed Chrome), `network` (the public internet, by hand only), `acheron` (live
parity when `ACHERON` points at its repository). The default run skips all four. Tests point `EDZIO_DATA` and
`EDZIO_OUT` at a temporary folder, so nothing writes to real data. Tests that need a host's committed study
data skip without it.

## Layout

```
pyproject.toml, uv.lock        uv project, Python 3.13, pinned versions
src/edzio/
  cli.py, __main__.py          the command line (`edzio …`, `python -m edzio …`)
  paths.py, util.py, run.py    paths and edzio.toml, shared helpers, the study runner
  capture/                     fetching and capture (public pages only)
  text/                        lemmas, stylometry, readability, claims, patterns
  evidence/                    envelope, manifest, ledger, consistency, validation, schemas/
  analysis/                    IA graphs, scoring, tokens, components, costs, disclosure
  lenses/                      the ACHERON lenses and the role briefs in prompts/
  rubrics/                     rubrics as data and their scoring
  report/                      Jinja2 → HTML → PDF, templates/, the claims guard
tests/                         unit, property, contract and parity tests; fixtures/
docs/acheron/                  the ACHERON whitepaper, peer review and verification script
```

| Module | What |
| --- | --- |
| `capture/fetch.py` | Polite HTTP: robots.txt, one request per host every 2 s, a generic user agent, a disk cache |
| `capture/browser.py` | Installed Chrome: screenshots at 1440 and 375, HTML, ARIA snapshot, axe-core; robots.txt read through the browser |
| `capture/robots.py` | The one robots.txt decision both capture paths use |
| `capture/crawl.py`, `capture/extract.py` | Sitemap sampling; JSON-LD and microdata, products and offers, breadcrumbs, links |
| `capture/bridge.py`, `capture/js/` | The localhost bridge (token and origin allowlist) and the in-page extractors for captures in the researcher's own Chrome |
| `text/nlp.py` | Polish lemmas, fuzzy matching, TF-IDF, k-means |
| `text/locales/` | Language packs (`pl`, `en`): stylometry features, function words, jargon |
| `text/stylometry.py` | Feature profiles per language and Burrows' Delta between texts |
| `text/readability.py` | Readability (textstat), the text-integrity gate (ported from acheron `text_integrity.py`), plain-language proxies for PEMAT and CDC CCI |
| `text/claims.py` | Rule-based claim extraction and typing (regulatory, scale, outcome, award, social proof, date), evidence density |
| `text/patterns.py` | Design-pattern detection, also compiled to one in-page line |
| `evidence/envelope.py`, `evidence/manifest.py` | Record envelope (origin stage, typed missingness, provenance); run manifest (inputs, digests, versions, git commit) |
| `evidence/ledger.py` | The bitemporal claim ledger: valid and transaction time, day intervals, append-only versions, `as_of` views, four support states (acheron `clocks.py`, § 4.1.2, § 9.3.1) |
| `evidence/consistency.py` | Difference constraints, negative cycles, minimal inconsistent subsets with W stated, precision gaps (§ 4.4.2, § 7.3.2) |
| `evidence/validate.py`, `evidence/schemas/` | JSON Schemas (draft-07), `contract.json` (file → schema), `study.schema.json` |
| `analysis/ia.py`, `analysis/score.py`, `analysis/findings.py` | Category trees as graphs; Nielsen severity, ICE, RICE; one builder for finding records |
| `rubrics/` | Rubrics as data (Nielsen, Zhang, MARS, NASSS, PSD, BCT, NICE tier, the Design and vendor Decalogues); scoring, EII per item, Krippendorff's α |
| `report/render.py`, `report/templates/` | Jinja2 → HTML → A4 PDF in Chrome, styled from a tokens file (the host's, or the bundled one) |
| `run.py` | The study runner: `edzio run <study> list\|all\|<step>`; `study.yaml` checked against its schema |
| `util.py` | `slug`, `origin`, and `write_doc`, which validates a curated file against its schema before writing it |

## The ACHERON lenses

| Module | Whitepaper | Does |
| --- | --- | --- |
| `maths.py` | verification script | Entropy, update, mutual information, majority accuracy, Jensen–Shannon |
| `personas.py` | personas v1 | Shopper personas as (H, D, U, M) with judgment ranges |
| `simulate.py` | pitch v2 § T.1–T.3 | Reaction tensor over a journey with stop rules and Monte Carlo; translation tensor; frozen predictions and Brier scores |
| `magi.py` | § 3.3.4, § 10.1, § 10.5 | Casper (measurements), Melchior (language), Balthasar (counterexamples and next questions) |
| `achiral.py` | § 3.3.5, § 10.3, § 10.6 | Samael (capture artefacts), Asmodeus (the case for the status quo), Lilith (duplicates) |
| `referee.py` | § 5.2, § 11.2, § 11.4, § 12 | Vote distributions, divergence, the Epistemic Indeterminacy Index, rank stability, finding states, K_AB |
| `invariants.py` | § 11.3 | The shop's Decalogue: prices, Omnibus, installments, delivery promises, facts across pages, required information |
| `evidence.py` | § 3.2.2, § 6.2.3, App. D.10 | Hypothesis ledger with likelihood ratios; a source family counts once |
| `eig.py` | § 4.1.4, § 6.1.3 | Expected information gain and G(a) = cost + risk − EIG to rank research activities |
| `packets.py` | acheron `packets.py` | Budgeted, deterministic context packets for the six briefs over one frozen snapshot |
| `prompts/` | § 10 | Briefs for the six roles, run as Claude subagents on one frozen snapshot |

Rules carried over:
- Simulated values are judgments, not measurements.
- Synthetic records never count as evidence.
- Agreement between agents that share a model is not independent corroboration.
- No agent infers traits of a real person.
- A check without its input is `UNKNOWN`, never `PASS`.

## Ground rules for capture

- Public pages only. No accounts, no logins, no forms, no carts, no orders.
- robots.txt is respected, read through the browser when a plain client is refused.
- One page every few seconds per host.
- The toolkit does not work around bot defence (no disguised user agent, no stealth). A refused page is kept as a screenshot of the refusal, marked `skipped: http-403`, and never audited.

## Ground rules for capture

- Public pages only. No accounts, no logins, no forms, no carts, no orders.
- robots.txt is respected, read through the browser when a plain client is refused.
- One page every few seconds per host, a generic user agent.
- No working around bot defence: no disguised user agent, no stealth, no CAPTCHA solving. A refused page is kept
  as a record of the refusal, marked, and never audited.
- Where a site refuses automated browsers, a page may be read in the researcher's own browser, one page view at a
  time at human pace, only where robots.txt allows. The localhost bridge that receives it accepts a per-run token
  and the study's own origins only. A challenge page ends the capture.
- Personal data is masked before storage; profiles describe copy, never people.

## Licence

Code: [MIT](LICENSE). The ACHERON whitepaper in `docs/acheron/` is not covered by the MIT licence; see
[`docs/acheron/README.md`](docs/acheron/README.md).

The EDZIO name, logo and header graphic (`docs/assets/`) are © 2026 pequ.dev, all rights reserved, and are not
covered by the MIT licence.
