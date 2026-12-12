# src/edzio/analysis/taxonomy.py: classify issue reports against a codebook with a language model, then count.
# Zero-trust: every label carries a sentence quoted from the issue's own text, and a label whose quote is not found
# word for word (after whitespace folding) is not kept: the batch is asked once more, then the issue is UNKNOWN with
# the reason. The model is injected (`runner(system, prompt, schema) -> str`); `claude_runner` calls the Claude Code
# CLI headless, with no tools, no MCP servers and no project settings, from an empty folder.
# Counts are of reports in public trackers, never of failures in production (survivorship with scope).
from __future__ import annotations

import json
import re
import statistics
import subprocess
import tempfile
from collections import Counter, defaultdict
from datetime import datetime

MAX_CHARS = 6000          # per issue sent to the model: title, body, then comments until the budget is spent
OTHER = ("not-a-failure", "UNKNOWN")

SCHEMA = {"type": "object", "required": ["labels"], "additionalProperties": False, "properties": {"labels": {
    "type": "array", "items": {"type": "object", "required": ["id", "primary", "quote"], "additionalProperties": False,
                               "properties": {"id": {"type": "string"}, "primary": {"type": "string"},
                                              "secondary": {"type": ["string", "null"]}, "quote": {"type": "string"}}}}}}


def fold(s: str) -> str:
    return re.sub(r"\s+", " ", (s or "").replace(" ", " ")).strip().lower()


def excerpt(rec: dict, limit: int = MAX_CHARS) -> tuple[str, bool]:
    """The text sent for one record, and whether it was cut."""
    parts = [rec.get("title", ""), rec.get("body", ""), *rec.get("comments", [])]
    out, used = [], 0
    for p in parts:
        if used + len(p) > limit:
            out.append(p[: max(0, limit - used)])
            return "\n\n".join(out), True
        out.append(p)
        used += len(p) + 2
    return "\n\n".join(out), False


def system_prompt(codebook: dict) -> str:
    lines = [f"- {c['id']} {c['name']}: {c['includes']}" for c in codebook["classes"]]
    lines += [f"- {o['id']}: {o['includes']}" for o in codebook.get("other", [])]
    if codebook.get("rules"):
        lines += ["", "Boundary rules:"] + [f"- {r['id']}: {r['text']}" for r in codebook["rules"]]
    return ("You classify public issue reports about federated frontends (Module Federation, single-spa, native "
            "federation) by the failure they report. Classes:\n" + "\n".join(lines) + "\n\n"
            "Rules: one primary class per issue, an optional secondary class or null. The quote must be one sentence "
            "or line copied exactly from that issue's text that shows the class; for not-a-failure or UNKNOWN quote "
            "the line that shows why. Use UNKNOWN when the text does not say enough; never guess. Never mention or "
            "infer anything about people. Answer only with JSON matching the schema.")


def batch_prompt(items: list[tuple[str, str]]) -> str:
    return "\n\n".join(f"=== id: {i} ===\n{text}" for i, text in items)


def check(label: dict, text: str, classes: set[str]) -> str | None:
    """Why a label cannot be kept, or None."""
    if label.get("primary") not in classes:
        return f"unknown class {label.get('primary')!r}"
    sec = label.get("secondary")
    if sec not in (None, "") and sec not in classes:
        return f"unknown secondary class {sec!r}"
    if not label.get("quote") or fold(label["quote"]) not in fold(text):
        return "quote not found in the issue text"
    return None


def classify(records: list[dict], codebook: dict, runner, batch: int = 15, retries: int = 1, log=print,
             role: str = "") -> list[dict]:
    """One label per record: {id, primary, secondary, quote, truncated, status, reason?}. status is `kept` or
    `unknown` (the model's own UNKNOWN is `kept`; a label that failed its checks twice is `unknown`). `role` adds a
    reading to the system prompt (the panel's coders in lenses/panel.py)."""
    classes = {c["id"] for c in codebook["classes"]} | set(OTHER)
    system = system_prompt(codebook) + (f"\n\nYour reading: {role}" if role else "")
    texts = {r["id"]: excerpt(r) for r in records}
    out: dict[str, dict] = {}
    pending = [r["id"] for r in records]
    for start in range(0, len(pending), batch):
        todo = pending[start:start + batch]
        reasons: dict[str, str] = {}
        for attempt in range(retries + 1):
            if not todo:
                break
            try:
                raw = runner(system, batch_prompt([(i, texts[i][0]) for i in todo]), SCHEMA)
                labels = {lab["id"]: lab for lab in json.loads(raw).get("labels", []) if isinstance(lab, dict)}
            except (ValueError, KeyError, RuntimeError, subprocess.SubprocessError) as e:
                reasons = {i: f"model answer unusable: {str(e)[:120]}" for i in todo}
                continue
            again = []
            for i in todo:
                lab = labels.get(i)
                why = "no label returned" if lab is None else check(lab, texts[i][0], classes)
                if why:
                    reasons[i] = why
                    again.append(i)
                    continue
                out[i] = {"id": i, "primary": lab["primary"], "secondary": lab.get("secondary") or None,
                          "quote": lab["quote"].strip(), "truncated": texts[i][1], "status": "kept"}
            todo = again
        for i in todo:
            out[i] = {"id": i, "primary": "UNKNOWN", "secondary": None, "quote": "", "truncated": texts[i][1],
                      "status": "unknown", "reason": reasons.get(i, "not classified")}
        log(f"· classified {min(start + batch, len(pending))}/{len(pending)}")
    return [out[r["id"]] for r in records]


def claude_runner(model: str, timeout: int = 600):
    """A runner on the Claude Code CLI (the owner's own sign-in): print mode, structured output, no tools."""
    def run(system: str, prompt: str, schema: dict) -> str:
        with tempfile.TemporaryDirectory() as cwd:
            done = subprocess.run(
                ["claude", "-p", "--model", model, "--output-format", "json", "--tools", "", "--strict-mcp-config",
                 "--setting-sources", "", "--no-session-persistence", "--system-prompt", system,
                 "--json-schema", json.dumps(schema)],
                input=prompt, capture_output=True, text=True, timeout=timeout, cwd=cwd)
        if done.returncode:
            raise RuntimeError(done.stderr.strip()[:300] or f"claude exit {done.returncode}")
        envelope = json.loads(done.stdout)
        result = envelope.get("structured_output") or envelope.get("result")
        return result if isinstance(result, str) else json.dumps(result)
    return run


def _days(a: str, b: str) -> float:
    f = "%Y-%m-%dT%H:%M:%SZ"
    return (datetime.strptime(b, f) - datetime.strptime(a, f)).total_seconds() / 86400


def counts(items: list[dict], labels: list[dict]) -> list[dict]:
    """Per primary class: reports, share of classified failure reports, open and closed, median days to close (closed
    issues only), reports per year. Shares leave out not-a-failure and UNKNOWN, which are counted apart."""
    by_id = {i["id"]: i for i in items}
    groups: dict[str, list[dict]] = defaultdict(list)
    for lab in labels:
        groups[lab["primary"]].append(by_id[lab["id"]])
    failures = sum(len(v) for k, v in groups.items() if k not in OTHER)
    out = []
    for cls in sorted(groups, key=lambda c: (c in OTHER, int(c[1:]) if c[1:].isdigit() else 0, c)):
        recs = groups[cls]
        closed = [r for r in recs if r["state"] == "closed" and r.get("closed_at")]
        days = [_days(r["created_at"], r["closed_at"]) for r in closed]
        out.append({"class": cls, "reports": len(recs),
                    "share": None if cls in OTHER or not failures else round(len(recs) / failures, 4),
                    "open": sum(r["state"] == "open" for r in recs), "closed": len(closed),
                    "median_days_to_close": round(statistics.median(days), 1) if days else None,
                    "by_year": dict(sorted(Counter(r["created_at"][:4] for r in recs).items()))})
    return out
