# src/edzio/lenses/magi.py: the three M.A.G.I. lenses after ACHERON § 3.3.4, § 10.1 and
# § 10.5 (BRO-200): role, configuration vector Pi, evidence they read, and their brief for a subagent.
"""Pi = [DPI, PCS, TTH, PRI, SRV, RAL] is a software setting for the brief, never
an estimate about a person (§ 10.4). Lens outputs are proposals (origin
"inferred") until the owner reviews them; agreement between lenses that share a
model is not independent corroboration (App. D.10)."""
from __future__ import annotations

import json

from edzio.paths import PROMPTS, SCHEMAS

LENSES = {
    "casper": {"role": "Empiricist", "Pi": [0.05, 0.98, 0.02, 0.10, 0.05, 0.00],
               "reads": ["metrics", "axe", "cwv", "dom", "structured_data", "step_counts"],
               "does": "Reads measurements and behaviour: what the page does, how fast, how many steps."},
    "melchior": {"role": "Hermeneut", "Pi": [0.15, 0.85, 0.20, 0.40, 0.25, -0.30],
                 "reads": ["copy", "labels", "claims", "reviews", "screenshots"],
                 "does": "Reads language: labels, microcopy, claims and how a shopper would understand them."},
    "balthasar": {"role": "Dialecticist", "Pi": [0.10, 0.90, 0.10, 0.00, 0.10, 0.00],
                  "reads": ["all"],
                  "does": "Looks for missing distinctions and counterexamples, and the next question worth asking."},
}
AXES = ("DPI", "PCS", "TTH", "PRI", "SRV", "RAL")


def brief(lens: str, scope: str, snapshot: str, evidence: list[str], extra: str = "") -> str:
    """The full brief for one lens run: common rules, the lens brief, inputs and the output contract."""
    cfg = LENSES[lens] if lens in LENSES else None
    if cfg is None:
        from edzio.lenses.achiral import ADVERSARIES
        cfg = ADVERSARIES[lens]
    common = (PROMPTS / "common.md").read_text()
    own = (PROMPTS / f"{lens}.md").read_text()
    schema = json.loads((SCHEMAS / "lens-runs.schema.json").read_text())["definitions"]["item"]
    settings = ", ".join(f"{a}={v}" for a, v in zip(AXES, cfg["Pi"]))
    return "\n\n".join([
        common, own,
        f"## This run\n\n- Lens: {lens} ({cfg['role']}); settings {settings}\n- Scope: {scope}\n"
        f"- Snapshot: {snapshot}\n- Evidence you may read:\n" + "\n".join(f"  - {e}" for e in evidence),
        extra,
        "## Output\n\nReturn one JSON object that validates against this schema, and nothing else:\n\n```json\n"
        + json.dumps(schema, indent=1)[:6000] + "\n```",
    ]).strip() + "\n"
