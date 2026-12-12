# tests/analysis/test_taxonomy.py: the codebook classifier with a recorded model. A label needs a known class and a
# quote found in the issue's own text; a bad label is asked once more, then becomes UNKNOWN with its reason; counts
# keep not-a-failure and UNKNOWN out of the shares and give no median without closed issues.
import json

from edzio.analysis import taxonomy as tx

CODEBOOK = {"classes": [{"id": "C1", "name": "Remote unavailable", "includes": "404"},
                        {"id": "C3", "name": "Shared singleton skew", "includes": "two Reacts"}],
            "other": [{"id": "not-a-failure", "includes": "questions"}, {"id": "UNKNOWN", "includes": "unclear"}]}


def rec(i, body, state="closed", created="2023-01-01T00:00:00Z", closed="2023-01-11T00:00:00Z"):
    return {"id": i, "title": f"issue {i}", "body": body, "comments": [], "state": state, "created_at": created,
            "closed_at": closed if state == "closed" else None}


class Model:
    def __init__(self, answers):
        self.answers, self.prompts = list(answers), []

    def __call__(self, system, prompt, schema):
        self.prompts.append(prompt)
        return json.dumps({"labels": self.answers.pop(0)})


def test_kept_label_needs_known_class_and_found_quote():
    recs = [rec("a#1", "remoteEntry.js returns 404 after deploy."), rec("a#2", "Invalid hook call. Two copies.")]
    model = Model([[{"id": "a#1", "primary": "C1", "quote": "remoteEntry.js returns 404  after deploy."},
                    {"id": "a#2", "primary": "C3", "secondary": None, "quote": "Invalid hook call."}]])
    out = tx.classify(recs, CODEBOOK, model, log=lambda *_: None)
    assert [o["primary"] for o in out] == ["C1", "C3"] and all(o["status"] == "kept" for o in out)


def test_bad_label_is_retried_then_unknown():
    recs = [rec("a#1", "Blank screen when the remote throws.")]
    model = Model([[{"id": "a#1", "primary": "C6", "quote": "Blank screen when the remote throws."}],
                   [{"id": "a#1", "primary": "C1", "quote": "a sentence that is not there"}]])
    out = tx.classify(recs, CODEBOOK, model, log=lambda *_: None)
    assert out[0]["primary"] == "UNKNOWN" and out[0]["status"] == "unknown"
    assert out[0]["reason"] == "quote not found in the issue text"
    assert len(model.prompts) == 2


def test_unusable_answer_becomes_unknown():
    def broken(system, prompt, schema):
        return "not json"
    out = tx.classify([rec("a#1", "x")], CODEBOOK, broken, log=lambda *_: None)
    assert out[0]["status"] == "unknown" and out[0]["reason"].startswith("model answer unusable")


def test_excerpt_budget_and_flag():
    text, cut = tx.excerpt({"title": "t", "body": "x" * 10, "comments": ["y" * 10]}, limit=15)
    assert cut and len(text) <= 17
    assert tx.excerpt({"title": "t", "body": "b", "comments": []})[1] is False


def test_counts_shares_and_medians():
    items = [rec("1", "", closed="2023-01-03T00:00:00Z"), rec("2", "", closed="2023-01-05T00:00:00Z"),
             rec("3", "", state="open"), rec("4", "")]
    labels = [{"id": "1", "primary": "C1"}, {"id": "2", "primary": "C1"}, {"id": "3", "primary": "C3"},
              {"id": "4", "primary": "not-a-failure"}]
    c = {x["class"]: x for x in tx.counts(items, labels)}
    assert c["C1"]["share"] == round(2 / 3, 4) and c["C1"]["median_days_to_close"] == 3.0
    assert c["C3"]["median_days_to_close"] is None and c["C3"]["open"] == 1
    assert c["not-a-failure"]["share"] is None
    assert [x["class"] for x in tx.counts(items, labels)] == ["C1", "C3", "not-a-failure"]


def test_rules_reach_the_prompt():
    cb = {**CODEBOOK, "rules": [{"id": "R1", "text": "A runtime symptom wins."}]}
    assert "R1: A runtime symptom wins." in tx.system_prompt(cb)
    assert "Boundary rules" not in tx.system_prompt(CODEBOOK)
