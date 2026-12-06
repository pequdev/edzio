# src/edzio/lenses/achiral.py: the three ACHIRAL adversaries after ACHERON § 3.3.5,
# § 10.3 and § 10.6 (BRO-200): capability sets, objectives, artefact checks, duplicate detection and
# Monte Carlo perturbation for sensitivity. Adversary output is synthetic; failed attacks are kept.
from __future__ import annotations

import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

from edzio.text.nlp import tfidf

ADVERSARIES = {
    "samael": {"role": "Measurement adversary", "Pi": [0.85, 0.30, 0.90, 0.95, 0.80, 0.85],
               "can": ["capture state", "viewport", "consent banner", "lab against field data", "A/B variant",
                       "bot defence", "cache", "geolocation"],
               "objective": "Explain a finding as an artefact of how it was captured.",
               "does": "Asks whether a finding is real or an artefact of the capture."},
    "asmodeus": {"role": "Narrative adversary", "Pi": [0.95, 0.20, 0.95, 0.90, 0.95, -0.90],
                 "can": ["business rationale", "constraints", "alternative readings of the same evidence"],
                 "objective": "Build the strongest business case for the current design.",
                 "does": "Argues for the current design as the shop's own team would."},
    "lilith": {"role": "Redundancy adversary", "Pi": [0.70, 0.10, 0.80, 1.00, 0.90, 1.00],
               "can": ["duplicates", "decoy features", "repeated sources", "inflated counts"],
               "objective": "Find findings, features or sources counted more than once.",
               "does": "Finds what is counted twice: one issue on many pages, one source in many articles."},
}


def capture_artefacts(meta: dict) -> list[str]:
    """Samael's checklist on one capture's metadata (capture.Capture as a dict)."""
    flags = []
    if meta.get("consent_banner") in ("visible-untouched", "unknown"):
        flags.append("consent banner present: layout and scripts may differ after consent")
    if meta.get("error"):
        flags.append(f"capture error: {meta['error']}")
    if meta.get("status") and meta["status"] >= 400:
        flags.append(f"HTTP {meta['status']}: possibly bot defence")
    if meta.get("final_url") and meta.get("url") and meta["final_url"].rstrip("/") != meta["url"].rstrip("/"):
        flags.append("redirected: check geolocation or A/B routing")
    flags.append("lab capture: compare with field data (CrUX) before claiming performance")
    return flags


def duplicates(texts: list[str], ids: list[str], threshold: float = 0.6) -> list[list[str]]:
    """Lilith: groups of near-duplicate findings by TF-IDF cosine similarity."""
    if len(texts) < 2:
        return []
    _, X = tfidf(texts)
    sim = cosine_similarity(X)
    groups, seen = [], set()
    for i in range(len(texts)):
        if i in seen:
            continue
        grp = [j for j in range(len(texts)) if j not in seen and sim[i, j] >= threshold]
        if len(grp) > 1:
            groups.append([ids[j] for j in grp])
            seen.update(grp)
    return groups


def perturb(values: np.ndarray, rng: np.random.Generator, sigma: float, low: float, high: float) -> np.ndarray:
    return np.clip(values + rng.normal(0, sigma, size=values.shape), low, high)
