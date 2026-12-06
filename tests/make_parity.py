# tests/make_parity.py: regenerates tests/fixtures/acheron-parity.json from the ACHERON source modules
# (BRO-207), so the ported functions are tested against the originals without importing the private repo at test
# time. Run once when acheron changes, from the repo root:
#   ACHERON=~/dev/acheron-model uv run python tests/make_parity.py
import json
import os
import sys
from pathlib import Path

root = Path(os.environ.get("ACHERON", "~/dev/acheron-model")).expanduser()
sys.path.insert(0, str(root / "tools"))
from acheron import clocks, text_integrity as ti  # noqa: E402

TEXTS = ["Patients saw 30% higher adherence.", "l1l1 ||| ---- 0000 ....", "Ünïcödé  text\twith   spaces",
         "", "ISO 13485 and IEC 62304 certified; HIPAA, GDPR.", "aaaa bbbb Read More Read More Read More"]
LEX = {"patients", "saw", "higher", "adherence", "and", "certified", "text", "with", "spaces"}
INSTANTS = ["2026-12-02T10:00:00Z", "2026-12-02T12:00:00+02:00", "1999-01-01T00:00:00.5Z", "2030-06-30T23:59:59-11:00"]
IV = [("2026-01-01T00:00:00Z", "2026-02-01T00:00:00Z"), ("2026-01-15T00:00:00Z", {"state": "unbounded"}),
      ({"state": "unbounded"}, "2026-01-01T00:00:00Z"), ("2026-02-01T00:00:00Z", "2026-02-01T00:00:00Z")]


def port(v):
    return "unbounded" if v == {"state": "unbounded"} else v


doc = {"text": [{"text": t, "char_entropy": ti.char_entropy(t), "token_entropy": ti.token_entropy(t),
                 "suspect_token_rate": ti.suspect_token_rate(t), "dictionary_hit_rate": ti.dictionary_hit_rate(t, LEX)}
                for t in TEXTS],
       "lexicon": sorted(LEX),
       "instants": {i: clocks.instant_us(i) for i in INSTANTS},
       "intervals": [{"a": [port(x) for x in a], "b": [port(x) for x in b],
                      "overlaps": clocks.overlaps(clocks.interval(*a), clocks.interval(*b))} for a in IV for b in IV]}
out = Path(__file__).resolve().parent / "fixtures" / "acheron-parity.json"
out.write_text(json.dumps(doc, indent=1, ensure_ascii=False) + "\n")
print(out)
