# tests/capture/test_github.py: the GitHub issue capture (capture/github.py) on synthetic recorded answers.
# Pagination follows endCursor; the search scope keeps the union of keywords; masking removes people and keeps code
# (npm scopes, versions); a person field in an answer never reaches a record; rate limits wait for the reset and
# failed calls are retried; the curated summary holds no text.
from datetime import datetime, timezone

import pytest

from edzio.capture import github as gh
from edzio.evidence.validate import validate_doc


def issue(n, created="2023-05-01T10:00:00Z", body="", title="t", state="CLOSED", reason="COMPLETED", comments=()):
    return {"number": n, "title": title, "body": body, "createdAt": created, "closedAt": None, "state": state,
            "stateReason": reason, "labels": {"nodes": [{"name": "bug"}]},
            "comments": {"totalCount": len(comments), "nodes": [{"body": c} for c in comments]},
            "author": {"login": "someone"}}


def answer(path, nodes, more=False, cursor="c1", remaining=4000, reset="2026-12-11T13:00:00Z"):
    conn = {"pageInfo": {"hasNextPage": more, "endCursor": cursor}, "nodes": nodes}
    data = {"rateLimit": {"remaining": remaining, "resetAt": reset, "cost": 1}}
    if path == "search":
        data["search"] = {**conn, "issueCount": len(nodes), "discussionCount": 0}
    else:
        data["repository"] = {path: conn}
    return {"data": data}


class Recorded:
    """A runner that answers from a list and records the variables it was called with."""

    def __init__(self, answers):
        self.answers, self.calls = list(answers), []

    def __call__(self, query, variables):
        self.calls.append(variables)
        item = self.answers.pop(0)
        if isinstance(item, Exception):
            raise item
        return item


# ---------------- masking ---------------------------------------------------------------------------------------------
@pytest.mark.parametrize("text,kept", [
    ("install @module-federation/enhanced@0.8.4", "@module-federation/enhanced@0.8.4"),
    ("react 18.2.0 and react-dom ^19.0.0-rc-1234567", "18.2.0 and react-dom ^19.0.0-rc-1234567"),
    ("npm i -D @types/react", "@types/react"),
    ("see https://github.com/module-federation/core/issues/12", "https://github.com/module-federation/core/issues/12"),
    ("at loadRemote (remoteEntry.js:12:345)", "remoteEntry.js:12:345"),
])
def test_mask_keeps_code(text, kept):
    assert kept in gh.mask(text, {"module-federation"})


@pytest.mark.parametrize("text,gone", [
    ("thanks @someone-else for the fix", "@someone-else"),
    ("mail me at a.person@example.com", "a.person@example.com"),
    ("repro at https://github.com/a-person/my-repro", "a-person"),
    ("Hi, my name is Anna, and", "Anna"),
])
def test_mask_removes_people(text, gone):
    out = gh.mask(text, {"module-federation"})
    assert gone not in out


def test_intro_does_not_cross_lines():
    t = "Yes I am\n\nIf you could provide more details"
    assert gh.mask(t) == t


def test_mask_is_idempotent():
    t = "ping @dev, mail x@y.io, https://github.com/someone/repo, @scope/pkg"
    once = gh.mask(t)
    assert gh.mask(once) == once


def test_links_resolve_bare_and_full_refs():
    t = "dup of #42, see https://github.com/single-spa/single-spa/issues/7 and #42"
    assert gh.links(t, "module-federation/core") == ["module-federation/core#42", "single-spa/single-spa#7"]


# ---------------- records ---------------------------------------------------------------------------------------------
def test_record_drops_people_and_hashes_text():
    node = issue(5, body="Invalid hook call with two copies of React, cc @maintainer", comments=["dup of #3"])
    rec = gh.record(node, "module-federation/core", "issue", ["Invalid hook call", "shared"], {"module-federation"})
    d = gh.to_dict(rec)
    assert "author" not in d and "someone" not in str(d)
    assert "[HANDLE]" in rec.body
    assert rec.keyword_hits == ["Invalid hook call"]
    assert rec.linked == ["module-federation/core#3"]
    assert rec.state == "closed" and rec.state_reason == "completed" and len(rec.sha256) == 64


def test_discussion_state_and_category():
    node = {"number": 9, "title": "How to share React?", "body": "", "createdAt": "2024-01-01T00:00:00Z",
            "closedAt": None, "closed": False, "isAnswered": True, "category": {"name": "Q&A"},
            "labels": {"nodes": []}, "comments": {"totalCount": 0, "nodes": []}}
    rec = gh.record(node, "single-spa/single-spa", "discussion", [], set())
    assert rec.state == "open" and rec.state_reason == "answered" and rec.labels == ["category:Q&A"]


def test_summary_holds_no_text():
    rec = gh.record(issue(1, body="secret body", comments=["c"]), "o/r", "issue", [], set())
    s = gh.summary(rec)
    assert "title" not in s and "body" not in s and "comments" not in s and s["text_chars"] == len(rec.text()) and s["comments_captured"] == 1


# ---------------- paging, scope and limits ----------------------------------------------------------------------------
def test_whole_scope_pages_and_window():
    runner = Recorded([
        answer("issues", [issue(1, "2019-06-01T00:00:00Z"), issue(2)], more=True, cursor="A"),
        answer("issues", [issue(3)]),
    ])
    recs, queries = gh.capture_repo(runner, {"repo": "o/r", "scope": "whole"}, [], {"from": "2020-01-01"}, set(),
                                    kinds=("issues",), sleep=lambda s: None)
    assert [r.number for r in recs] == [2, 3]            # #1 is before the window
    assert runner.calls[1]["after"] == "A"
    assert queries == [{"repo": "o/r", "kind": "issues", "query": "issues:all", "results": 2}]


def test_filtered_scope_keeps_union_of_keywords():
    runner = Recorded([answer("search", [issue(1), issue(2)]), answer("search", [issue(2), issue(3)])])
    window = {"from": "2023-01-01", "to": "2023-12-31"}
    recs, queries = gh.capture_repo(runner, {"repo": "o/r", "scope": "filtered", "keywords": ["remoteEntry", "module federation"]},
                                    [], window, set(), kinds=("issues",), sleep=lambda s: None)
    assert [r.number for r in recs] == [1, 2, 3]
    assert len(recs[1].found_by) == 2
    assert runner.calls[1]["q"] == 'repo:o/r is:issue "module federation" created:2023-01-01..2023-12-31'
    assert [q["results"] for q in queries] == [2, 2]


def test_search_runs_one_query_per_year():
    assert gh.years({"from": "2020-01-01", "to": "2022-06-01"}) == [2020, 2021, 2022]
    runner = Recorded([answer("search", [])] * 3)
    _, queries = gh.capture_repo(runner, {"repo": "o/r", "scope": "filtered", "keywords": ["shared"]}, [],
                                 {"from": "2020-01-01", "to": "2022-06-01"}, set(), kinds=("issues",), sleep=lambda s: None)
    assert [q["query"][-10:] for q in queries] == ["2020-12-31", "2021-12-31", "2022-12-31"]


def test_low_rate_limit_waits_for_reset():
    waits = []
    now = datetime(2026, 12, 11, 12, 59, 0, tzinfo=timezone.utc)
    runner = Recorded([answer("issues", [issue(1)], remaining=10, reset="2026-12-11T13:00:00Z")])
    gh.call(runner, gh.ISSUES, {}, sleep=waits.append, now=lambda: now)
    assert waits == [61.0]


def test_failed_calls_are_retried_then_raised():
    waits = []
    ok = Recorded([RuntimeError("502"), answer("issues", [])])
    gh.call(ok, gh.ISSUES, {}, sleep=waits.append)
    assert waits == [2]
    bad = Recorded([RuntimeError("502")] * (gh.RETRIES + 1))
    with pytest.raises(RuntimeError):
        gh.call(bad, gh.ISSUES, {}, sleep=lambda s: None)


def test_summary_validates_and_schema_refuses_authors():
    rec = gh.record(issue(1), "o/r", "issue", [], set())
    rec.found_by = ["issues:all"]
    doc = {"study": "t", "generated_at": "2026-12-11T00:00:00Z",
           "capture": {"date": "2026-12-11", "tool": "gh api graphql", "raw": "out/t/corpus", "raw_sha256": {"r": "0" * 64}},
           "window": {"from": None, "to": None}, "repos": [{"site": "s", "repo": "o/r", "scope": "whole"}],
           "queries": [], "counts": {"items": 1, "by_repo": {}, "by_kind": {}, "by_year": {}, "by_state": {}},
           "items": [gh.summary(rec)]}
    assert validate_doc(doc, "corpus.schema.json") == []
    doc["items"][0]["author"] = "someone"
    assert validate_doc(doc, "corpus.schema.json")


def test_mask_takes_the_whole_introduced_name():
    assert gh.mask("My name is Anna Smith, and the remote fails") == "[NAME], and the remote fails"
    assert gh.mask("Hi, I'm Jan van der Berg.") == "Hi, [NAME]."
    assert gh.mask("I am Anna and I love it") == "[NAME] and I love it"
    assert "Smith" not in gh.mask("my name is Anna Smith")
    assert gh.mask("I'm Anna\nSmith wrote the fix") == "[NAME]\nSmith wrote the fix"   # one line only
