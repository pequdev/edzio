# tests/lenses/test_panel.py: the MAGI/ACHIRAL coding panel with a recorded model. Majority and unanimity, a
# three-way split handed to a person, objections held only with a known class and a found quote, duplicates marked.
import json

from edzio.lenses import panel

CODEBOOK = {"classes": [{"id": "C1", "name": "Remote unavailable", "includes": "404"},
                        {"id": "C3", "name": "Singleton skew", "includes": "two Reacts"},
                        {"id": "C6", "name": "Runtime error", "includes": "throws"}],
            "other": [{"id": "not-a-failure", "includes": "questions"}, {"id": "UNKNOWN", "includes": "unclear"}]}


def rec(i, body):
    return {"id": i, "title": i, "body": body, "comments": []}


class Scripted:
    """Answers by the reading in the system prompt: coders get labels, adversaries get objections."""

    def __init__(self, coder_labels, objections=None):
        self.coder_labels, self.objections = coder_labels, objections or {}

    def __call__(self, system, prompt, schema):
        if "You are not labelling" in system:
            who = "samael" if "Measurement adversary" in system else "asmodeus"
            return json.dumps({"objections": self.objections.get(who, [])})
        coder = next(c for c, reading in panel.CODERS.items() if reading in system)
        return json.dumps({"labels": self.coder_labels[coder]})


def lab(i, c, q):
    return {"id": i, "primary": c, "quote": q}


R1 = rec("a#1", "remoteEntry.js 404 on deploy.")
R2 = rec("a#2", "Invalid hook call. Two copies of React.")
R3 = rec("a#3", "It breaks somehow.")


def test_referee():
    assert panel.referee({"a": "C1", "b": "C1", "c": "C1"}) == ("C1", "unanimous")
    assert panel.referee({"a": "C1", "b": "C1", "c": "C3"}) == ("C1", "majority")
    assert panel.referee({"a": "C1", "b": "C3", "c": "C6"}) == ("UNKNOWN", "needs-person")


def test_panel_majority_split_and_objection():
    labels = {
        "casper": [lab("a#1", "C1", "remoteEntry.js 404 on deploy."), lab("a#2", "C3", "Invalid hook call."),
                   lab("a#3", "C1", "It breaks somehow.")],
        "melchior": [lab("a#1", "C1", "remoteEntry.js 404 on deploy."), lab("a#2", "C3", "Two copies of React."),
                     lab("a#3", "C3", "It breaks somehow.")],
        "balthasar": [lab("a#1", "C6", "remoteEntry.js 404 on deploy."), lab("a#2", "C3", "Invalid hook call."),
                      lab("a#3", "C6", "It breaks somehow.")],
    }
    objections = {"asmodeus": [
        {"id": "a#2", "sustained": True, "alternative": "not-a-failure", "quote": "Two copies of React."},
        {"id": "a#1", "sustained": True, "alternative": "C9", "quote": "remoteEntry.js 404 on deploy."},       # unknown class
        {"id": "a#1", "sustained": True, "alternative": "C6", "quote": "words that are not in the text"},       # no quote
    ]}
    out = {o["id"]: o for o in panel.code([R1, R2, R3], CODEBOOK, Scripted(labels, objections), log=lambda *_: None)}
    assert out["a#1"]["label"] == "C1" and out["a#1"]["status"] == "majority" and out["a#1"]["objections"] == []
    assert out["a#2"]["label"] == "C3" and out["a#2"]["status"] == "contested"
    assert out["a#2"]["objections"][0] == {"by": "asmodeus", "alternative": "not-a-failure", "quote": "Two copies of React."}
    assert out["a#3"]["label"] == "UNKNOWN" and out["a#3"]["status"] == "needs-person"
    assert set(out["a#3"]["votes"]) == set(panel.CODERS)


def test_unusable_adversary_answer_raises_no_objection():
    def broken(system, prompt, schema):
        return "nope"
    assert panel.challenge([R1], {"a#1": "C1"}, CODEBOOK, broken, "samael") == {}


def test_lean_panel_asks_the_third_coder_only_on_a_split():
    labels = {
        "casper": [lab("a#1", "C1", "remoteEntry.js 404 on deploy."), lab("a#2", "C3", "Invalid hook call.")],
        "melchior": [lab("a#1", "C1", "remoteEntry.js 404 on deploy."), lab("a#2", "C1", "Two copies of React.")],
        "balthasar": [lab("a#2", "C3", "Invalid hook call.")],
    }
    runner = Scripted(labels, {})
    out = {o["id"]: o for o in panel.code([R1, R2], CODEBOOK, runner, log=lambda *_: None, lean=True, audit=0.0)}
    assert out["a#1"]["label"] == "C1" and out["a#1"]["status"] == "pair" and set(out["a#1"]["votes"]) == {"casper", "melchior"}
    assert out["a#1"]["challenged"] is False
    assert out["a#2"]["label"] == "C3" and out["a#2"]["status"] == "majority" and out["a#2"]["challenged"] is True


def test_audit_draw_is_stable_and_near_its_share():
    ids = [f"x#{n}" for n in range(2000)]
    first = [panel.audited(i, 0.2, 7) for i in ids]
    assert first == [panel.audited(i, 0.2, 7) for i in ids]
    assert 0.17 < sum(first) / len(ids) < 0.23
