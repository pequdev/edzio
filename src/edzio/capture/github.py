# src/edzio/capture/github.py: public issue and discussion capture from GitHub through `gh api graphql`, read only.
# Person-level data never enters the record (whitepaper § 10.8): the queries never ask for authors, assignees,
# reactions or associations, and the text is masked before storage (emails, @handles, links to people's profiles and
# forks, self-introductions). Code-aware: npm scopes (@scope/pkg), versions and stack traces stay, because they are
# the evidence. Each record carries a sha256 of its stored text and the capture keeps the query that found it.
#
# Two scopes: `whole` walks a repository's issues and discussions in creation order; `filtered` runs GitHub search
# per keyword and creation year (search answers at most 1,000 results per query) and keeps the union. Pull requests are never taken.
# The runner is injected: tests pass recorded answers, the study passes `gh_runner`. Rate limits: every answer carries
# `rateLimit`; below the floor the capture waits until the reset, and a failed call is retried with back-off.
from __future__ import annotations

import hashlib
import json
import re
import subprocess
import time
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone

PAGE = 50
COMMENTS = 30
FLOOR = 100            # remaining GraphQL points below which the capture waits for the reset
RETRIES = 4

_RATE = "rateLimit { remaining resetAt cost }"
_ITEM = f"""number title body createdAt closedAt state {{STATE_REASON}}
  labels(first: 20) {{ nodes {{ name }} }}
  comments(first: {COMMENTS}) {{ totalCount nodes {{ body }} }}"""

ISSUES = """query($owner: String!, $name: String!, $after: String) {
  repository(owner: $owner, name: $name) {
    issues(first: %d, after: $after, orderBy: {field: CREATED_AT, direction: ASC}) {
      pageInfo { hasNextPage endCursor }
      nodes { %s }
    }
  }
  %s
}""" % (PAGE, _ITEM.replace("{STATE_REASON}", "stateReason"), _RATE)

DISCUSSIONS = """query($owner: String!, $name: String!, $after: String) {
  repository(owner: $owner, name: $name) {
    discussions(first: %d, after: $after, orderBy: {field: CREATED_AT, direction: ASC}) {
      pageInfo { hasNextPage endCursor }
      nodes { number title body createdAt closedAt closed isAnswered
        category { name }
        labels(first: 20) { nodes { name } }
        comments(first: %d) { totalCount nodes { body } } }
    }
  }
  %s
}""" % (PAGE, COMMENTS, _RATE)

SEARCH = """query($q: String!, $after: String) {
  search(query: $q, type: %s, first: %d, after: $after) {
    issueCount discussionCount
    pageInfo { hasNextPage endCursor }
    nodes { ... on Issue { %s } %s }
  }
  %s
}"""
_SEARCH_DISCUSSION = """... on Discussion { number title body createdAt closedAt closed isAnswered
  category { name } labels(first: 20) { nodes { name } } comments(first: %d) { totalCount nodes { body } } }""" % COMMENTS


def search_query(kind: str) -> str:
    """The search query for issues (type ISSUE, pull requests excluded by `is:issue` in the terms) or discussions."""
    if kind == "issues":
        return SEARCH % ("ISSUE", PAGE, _ITEM.replace("{STATE_REASON}", "stateReason"), "", _RATE)
    return SEARCH % ("DISCUSSION", PAGE, "number", _SEARCH_DISCUSSION, _RATE)


def search_terms(repo: str, keyword: str, kind: str, year: int | None = None) -> str:
    """GitHub search terms; with `year`, limited to items created that year (search answers at most 1,000 results per
    query, so filtered scopes run one query per year)."""
    phrase = f'"{keyword}"' if " " in keyword else keyword
    when = f" created:{year}-01-01..{year}-12-31" if year else ""
    return f"repo:{repo} {'is:issue ' if kind == 'issues' else ''}{phrase}{when}"


def years(window: dict, today: str | None = None) -> list[int]:
    start = int((window.get("from") or "2015")[:4])
    end = int((window.get("to") or today or datetime.now(timezone.utc).date().isoformat())[:4])
    return list(range(start, end + 1))


# ---------------- masking ---------------------------------------------------------------------------------------------
EMAIL = re.compile(r"(?<![/\w.+-])[\w.+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}\b")   # not pkg@1.2.3
HANDLE = re.compile(r"(?<![\w\]/.`@-])@(?!types\b)[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})\b(?![/\w@.-])")
GH_LINK = re.compile(r"https?://(?:www\.)?github\.com/([A-Za-z0-9-]+)(/[^\s)\]>'\"]*)?", re.I)
# The whole introduced name, one line only: "My name is Anna Smith", "I'm Jan van der Berg"
NAME_WORD = r"[A-Z][a-z'-]+"
INTRO = re.compile(rf"\b(?:[Mm]y name is|I am|I'm)[ \t]+{NAME_WORD}"
                   rf"(?:[ \t]+(?:(?:van|von|der|den|de|da|di|du|la|le|del|dos|bin|al)[ \t]+)*{NAME_WORD})*(?=[\s,.!]|$)")


def mask(text: str, keep_owners: set[str] = frozenset()) -> str:
    """Emails, @handles (not npm scopes such as @module-federation/enhanced, nor @types) and links to GitHub accounts
    outside `keep_owners` become [EMAIL], [HANDLE], [LINK]; self-introductions become [NAME]. Idempotent."""
    if not text:
        return text or ""
    keep = {o.lower() for o in keep_owners}

    def gh(m: re.Match) -> str:
        return m.group(0) if m.group(1).lower() in keep else "[LINK]"

    out = GH_LINK.sub(gh, text)
    out = EMAIL.sub("[EMAIL]", out)
    out = HANDLE.sub("[HANDLE]", out)
    out = INTRO.sub("[NAME]", out)
    return out


REF = re.compile(r"(?:(?<![\w/])#(\d{1,6})\b|github\.com/([\w.-]+/[\w.-]+)/(?:issues|discussions|pull)/(\d+))")


def links(text: str, repo: str) -> list[str]:
    """Issues the text points at, as owner/name#number (a bare #n is in the same repo)."""
    found = set()
    for m in REF.finditer(text or ""):
        if m.group(1):
            found.add(f"{repo}#{int(m.group(1))}")
        else:
            found.add(f"{m.group(2)}#{int(m.group(3))}")
    return sorted(found)


# ---------------- records ---------------------------------------------------------------------------------------------
@dataclass
class Record:
    repo: str
    number: int
    kind: str                      # issue | discussion
    created_at: str
    closed_at: str | None
    state: str                     # open | closed
    state_reason: str | None       # completed | not_planned | duplicate | reopened | answered | None
    labels: list[str]
    title: str
    body: str
    comments: list[str]
    comment_count: int
    linked: list[str] = field(default_factory=list)
    keyword_hits: list[str] = field(default_factory=list)
    found_by: list[str] = field(default_factory=list)
    sha256: str = ""

    @property
    def key(self) -> str:
        return f"{self.repo}#{self.number}"

    def text(self) -> str:
        return "\n\n".join([self.title, self.body, *self.comments])


def record(node: dict, repo: str, kind: str, keywords: list[str], keep_owners: set[str]) -> Record:
    """One issue or discussion node as a masked record. Never reads a field about a person, even if one is present."""
    body = mask(node.get("body") or "", keep_owners)
    comments = [mask(c.get("body") or "", keep_owners) for c in (node.get("comments") or {}).get("nodes", [])]
    title = mask(node.get("title") or "", keep_owners)
    if kind == "issue":
        state = (node.get("state") or "").lower()
        reason = (node.get("stateReason") or None)
        reason = reason.lower() if reason else None
    else:
        state = "closed" if node.get("closed") else "open"
        reason = "answered" if node.get("isAnswered") else None
    labels = sorted({lab["name"] for lab in (node.get("labels") or {}).get("nodes", [])}
                    | ({f"category:{node['category']['name']}"} if node.get("category") else set()))
    rec = Record(repo=repo, number=int(node["number"]), kind=kind, created_at=node["createdAt"],
                 closed_at=node.get("closedAt"), state=state, state_reason=reason, labels=labels, title=title,
                 body=body, comments=comments, comment_count=int((node.get("comments") or {}).get("totalCount", 0)))
    text = rec.text()
    low = text.lower()
    rec.keyword_hits = sorted({k for k in keywords if k.lower() in low})
    rec.linked = [x for x in links(text, repo) if x != rec.key]
    rec.sha256 = hashlib.sha256(text.encode()).hexdigest()
    return rec


def in_window(rec: Record, start: str | None, end: str | None) -> bool:
    day = rec.created_at[:10]
    return (not start or day >= start) and (not end or day <= end)


# ---------------- running ---------------------------------------------------------------------------------------------
def gh_runner(query: str, variables: dict) -> dict:
    """One GraphQL call through the GitHub CLI (the user's own read-only session). Raises on a non-zero exit."""
    args = ["gh", "api", "graphql", "-f", f"query={query}"]
    for k, v in variables.items():
        if v is not None:
            args += ["-f", f"{k}={v}"]
    done = subprocess.run(args, capture_output=True, text=True, timeout=120)
    if done.returncode:
        raise RuntimeError(done.stderr.strip()[:300] or f"gh exit {done.returncode}")
    return json.loads(done.stdout)


def call(runner, query: str, variables: dict, sleep=time.sleep, now=lambda: datetime.now(timezone.utc)) -> dict:
    """A call with retries (2, 4, 8 … s) and a wait for the rate-limit reset when the remaining points run low."""
    for attempt in range(RETRIES + 1):
        try:
            answer = runner(query, variables)
            if answer.get("errors") and not answer.get("data"):
                raise RuntimeError(str(answer["errors"])[:300])
            break
        except RuntimeError:
            if attempt == RETRIES:
                raise
            sleep(2 ** (attempt + 1))
    rate = (answer.get("data") or {}).get("rateLimit") or {}
    if rate and rate.get("remaining", FLOOR) < FLOOR and rate.get("resetAt"):
        reset = datetime.fromisoformat(rate["resetAt"].replace("Z", "+00:00"))
        sleep(max(0.0, (reset - now()).total_seconds()) + 1)
    return answer


def pages(runner, query: str, variables: dict, path: tuple[str, ...], sleep=time.sleep):
    """Yield the nodes of a paginated connection at `path` inside `data`, following endCursor."""
    after = None
    while True:
        answer = call(runner, query, {**variables, "after": after}, sleep=sleep)
        conn = answer["data"]
        for p in path:
            conn = conn[p] if conn else None
        if not conn:
            return
        yield from (n for n in conn["nodes"] if n)
        if not conn["pageInfo"]["hasNextPage"]:
            return
        after = conn["pageInfo"]["endCursor"]


def capture_repo(runner, spec: dict, keywords: list[str], window: dict, keep_owners: set[str],
                 kinds=("issues", "discussions"), sleep=time.sleep) -> tuple[list[Record], list[dict]]:
    """All records of one corpus entry and the queries that found them. `spec`: repo, scope (whole | filtered),
    keywords for filtered scope. Discussions are skipped where the repository has none enabled (an empty answer)."""
    owner, name = spec["repo"].split("/")
    found: dict[str, Record] = {}
    queries = []
    for kind in kinds:
        k1 = "issue" if kind == "issues" else "discussion"
        if spec["scope"] == "whole":
            q = ISSUES if kind == "issues" else DISCUSSIONS
            n = 0
            for node in pages(runner, q, {"owner": owner, "name": name}, ("repository", kind), sleep=sleep):
                rec = record(node, spec["repo"], k1, keywords, keep_owners)
                if in_window(rec, window.get("from"), window.get("to")):
                    rec.found_by = [f"{kind}:all"]
                    found[f"{k1}:{rec.key}"] = rec
                    n += 1
            queries.append({"repo": spec["repo"], "kind": kind, "query": f"{kind}:all", "results": n})
        else:
            for kw, year in ((k, y) for k in spec.get("keywords", []) for y in years(window)):
                terms = search_terms(spec["repo"], kw, kind, year)
                n = 0
                for node in pages(runner, search_query(kind), {"q": terms}, ("search",), sleep=sleep):
                    if "number" not in node or "createdAt" not in node:
                        continue
                    rec = record(node, spec["repo"], k1, keywords, keep_owners)
                    if not in_window(rec, window.get("from"), window.get("to")):
                        continue
                    n += 1
                    have = found.get(f"{k1}:{rec.key}")
                    if have:
                        have.found_by = sorted({*have.found_by, terms})
                    else:
                        rec.found_by = [terms]
                        found[f"{k1}:{rec.key}"] = rec
                queries.append({"repo": spec["repo"], "kind": kind, "query": terms, "results": n})
    return sorted(found.values(), key=lambda r: (r.kind, r.number)), queries


def to_dict(rec: Record) -> dict:
    return asdict(rec)


def summary(rec: Record) -> dict:
    """What the curated corpus keeps of a record: everything but the text (title, body, comments), which stays in the
    raw capture under its sha256. Titles hold code such as @scope/pkg that a strict handle check cannot tell apart."""
    d = asdict(rec)
    for k in ("title", "body", "comments"):
        d.pop(k)
    d["text_chars"] = len(rec.text())
    d["comments_captured"] = len(rec.comments)
    return d
