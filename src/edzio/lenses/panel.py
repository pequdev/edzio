# src/edzio/lenses/panel.py: a MAGI/ACHIRAL coding panel for nominal labels (ACHERON § 3.3.4–3.3.5, § 12). Three
# M.A.G.I. coders label the same units independently, each with its own reading; the ACHIRAL adversaries then attack
# the majority label; a referee rule decides. The panel is a model coder: its labels are proposals (origin
# "inferred"), its agreement with another model is not independent corroboration when both share a model family
# (App. D.10), and a three-way split is handed to a person, never forced.
#
#   Casper     (Empiricist)    labels from hard evidence: errors, stack traces, versions, reproduction steps
#   Melchior   (Hermeneut)     labels from what the reporter says happened and expected
#   Balthasar  (Dialecticist)  labels by the boundary between the two nearest classes
#   Samael     (measurement)   the label is an artefact of a cut or misleading excerpt
#   Asmodeus   (narrative)     the strongest case that this is not a failure: misuse, question, feature request
#   Lilith     (redundancy)    near-duplicate units, found without a model (achiral.duplicates)
#
# Referee: 3 of 3 or 2 of 3 agree -> the majority label; 3 different labels -> `needs-person`. An objection is
# sustained only with a quote found in the unit's own text and a class from the codebook; a sustained objection
# marks the label `contested` and records the alternative, it does not replace the majority.
#
# Lean mode (`lean=True`, to save model calls on large samples): Casper and Melchior label first; Balthasar is asked
# only where they split, since a third vote cannot change a majority the first two already form (status `pair`, not
# `unanimous`). The adversaries attack every split label plus a seeded audit share of the `pair` labels, so the rate
# of objections on agreed labels is still measured (`challenged` says which units were attacked).
from __future__ import annotations

import hashlib
import json
from collections import Counter

from edzio.analysis import taxonomy as tx
from edzio.lenses.achiral import duplicates

CODERS = {
    "casper": "Empiricist. Decide from hard evidence in the text: error messages, stack traces, versions, "
              "configuration and reproduction steps. Ignore the reporter's own diagnosis where the evidence disagrees.",
    "melchior": "Hermeneut. Decide from what the reporter says happened, what they expected and what they were "
                "trying to do. Read the title and the first message most closely.",
    "balthasar": "Dialecticist. Name the two classes that could fit, then decide by the boundary between them in the "
                 "codebook. Prefer UNKNOWN when the text does not settle the boundary.",
}
ADVERSARY_BRIEFS = {
    "samael": "Measurement adversary. Argue that the label is an artefact of the excerpt: the text is cut, the "
              "decisive part is missing, or the error shown is a symptom of another class.",
    "asmodeus": "Narrative adversary. Argue the strongest case that this is not a failure of the tool: misuse, "
                "a question, a feature request or an environment problem outside federation.",
}
OBJECTION = {"type": "object", "required": ["objections"], "additionalProperties": False, "properties": {"objections": {
    "type": "array", "items": {"type": "object", "required": ["id", "sustained", "alternative", "quote"],
                               "additionalProperties": False,
                               "properties": {"id": {"type": "string"}, "sustained": {"type": "boolean"},
                                              "alternative": {"type": ["string", "null"]},
                                              "quote": {"type": "string"}}}}}}


def referee(votes: dict[str, str]) -> tuple[str, str]:
    """(label, status) from the coders' votes: majority or needs-person."""
    top, n = Counter(votes.values()).most_common(1)[0]
    if n >= 2:
        return top, "unanimous" if n == len(votes) else "majority"
    return "UNKNOWN", "needs-person"


def challenge(records: list[dict], labels: dict[str, str], codebook: dict, runner, adversary: str,
              batch: int = 10) -> dict[str, dict]:
    """One adversary against the panel's labels. Returns {id: objection} for objections that hold: sustained, a
    known alternative class and a quote found in the unit's text. Unusable answers raise no objection."""
    classes = {c["id"] for c in codebook["classes"]} | set(tx.OTHER)
    system = tx.system_prompt(codebook) + (
        f"\n\nYou are not labelling. {ADVERSARY_BRIEFS[adversary]} For each issue you get the panel's label. "
        "Set sustained to true only if the text itself supports another class better; then give that class and one "
        "sentence copied exactly from the issue. Otherwise sustained is false, alternative null, quote empty.")
    texts = {r["id"]: tx.excerpt(r)[0] for r in records}
    held = {}
    for start in range(0, len(records), batch):
        part = records[start:start + batch]
        prompt = "\n\n".join(f"=== id: {r['id']} | panel label: {labels[r['id']]} ===\n{texts[r['id']]}" for r in part)
        try:
            answer = json.loads(runner(system, prompt, OBJECTION))
        except (ValueError, RuntimeError):
            continue
        for o in answer.get("objections", []):
            i = o.get("id")
            if i not in texts or not o.get("sustained"):
                continue
            alt = o.get("alternative")
            if alt in classes and alt != labels[i] and o.get("quote") and tx.fold(o["quote"]) in tx.fold(texts[i]):
                held[i] = {"by": adversary, "alternative": alt, "quote": o["quote"].strip()}
    return held


def audited(unit_id: str, share: float, seed: int) -> bool:
    """A stable, seeded draw: the same id, share and seed always give the same answer."""
    h = int(hashlib.sha256(f"{seed}:{unit_id}".encode()).hexdigest()[:8], 16)
    return h / 0xFFFFFFFF < share


def code(records: list[dict], codebook: dict, runner, log=print, lean: bool = False, audit: float = 0.2,
         seed: int = 0) -> list[dict]:
    """The panel's label per record with every vote, objection and duplicate group kept for the trace."""
    votes: dict[str, dict] = {r["id"]: {} for r in records}
    quotes: dict[str, dict] = {r["id"]: {} for r in records}
    names = list(CODERS)
    for n, coder in enumerate(names):
        todo = records
        if lean and n == 2:
            todo = [r for r in records if len(set(votes[r["id"]].values())) > 1]
        for lab in tx.classify(todo, codebook, runner, role=CODERS[coder], log=lambda *_: None) if todo else []:
            votes[lab["id"]][coder] = lab["primary"]
            quotes[lab["id"]][coder] = lab["quote"]
        log(f"· {coder}: {len(todo)} labelled")
    decided = {}
    for i, v in votes.items():
        decided[i] = referee(v) if len(v) == 3 or not lean else (next(iter(v.values())), "pair")
    labels = {i: d[0] for i, d in decided.items()}
    targets = [r for r in records if not lean or decided[r["id"]][1] != "pair" or audited(r["id"], audit, seed)]
    objections: dict[str, list] = {i: [] for i in labels}
    for adv in ADVERSARY_BRIEFS:
        for i, o in (challenge(targets, labels, codebook, runner, adv) if targets else {}).items():
            objections[i].append(o)
        log(f"· {adv}: {sum(1 for v in objections.values() if any(o['by'] == adv for o in v))} objections held")
    hit = {r["id"] for r in targets}
    dupes = duplicates([tx.excerpt(r)[0] for r in records], [r["id"] for r in records])
    group = {i: g for g in dupes for i in g}
    out = []
    for r in records:
        i = r["id"]
        label, status = decided[i]
        if objections[i] and status != "needs-person":
            status = "contested"
        out.append({"id": i, "label": label, "status": status, "votes": votes[i], "quotes": quotes[i],
                    "challenged": i in hit, "objections": objections[i],
                    "duplicates": [x for x in group.get(i, []) if x != i]})
    return out
