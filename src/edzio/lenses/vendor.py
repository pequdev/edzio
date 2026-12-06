# src/edzio/lenses/vendor.py: the regulated-vendor Decalogue V1–V9 as checks (BRO-209; rubric
# rubrics/vendor-decalogue.json, after ACHERON § 11.3 and § 13.1). Each check takes what was observed and returns
# (verdict, detail). A check without its input returns UNKNOWN, never PASS. They report observations about public
# pages, not legal conclusions.
from __future__ import annotations

import re

PASS, FAIL, UNKNOWN = "PASS", "FAIL", "UNKNOWN"
MONTH = r"(jan(uary)?|feb(ruary)?|mar(ch)?|apr(il)?|may|june?|july?|aug(ust)?|sep(t(ember)?)?|oct(ober)?|nov(ember)?|dec(ember)?)"
DATED = re.compile(rf"\b\d{{1,2}}\s+{MONTH}\s+20\d\d\b|\b{MONTH}\s+\d{{1,2}},?\s+20\d\d\b|(published|posted|updated)\s+(on\s+)?{MONTH}", re.I)
BODY = re.compile(r"\b(BSI|TÜV|TUV|NSAI|SGS|DEKRA|Intertek|LRQA|BV|Bureau Veritas)\b|certificate (no\.?|number)", re.I)
DEVICE = re.compile(r"\b(as|is) a (regulated )?medical device\b", re.I)
CLASS = re.compile(r"\bclass\s+(i{1,3}|iia|iib)\b|intended (use|purpose)", re.I)
ROLES = ("pharma", "medtech", "partner", "press", "candidate")


def v1_consistent(conflicts: list | None):
    if conflicts is None:
        return UNKNOWN, "no consistency report"
    return (FAIL, f"{len(conflicts)} minimal inconsistent set(s)") if conflicts else (PASS, "no conflict within the search bound")


def v2_certified(page_text: str | None, register_hits: list | None = None):
    if register_hits:
        return PASS, f"found in register(s): {', '.join(register_hits)}"
    if page_text is None:
        return UNKNOWN, "no compliance page captured"
    if BODY.search(page_text):
        return PASS, "the page names a body or a certificate number"
    return UNKNOWN, "the page names no body or number; registers not searched (not found is not false)"


def v3_outcomes(measured: float | None, unmeasured: float | None):
    if measured is None or unmeasured is None:
        return UNKNOWN, "no copy profile"
    if measured > 0:
        return PASS, f"{measured} measured outcome phrases per 1,000 words"
    return (FAIL, f"no measured outcome against {unmeasured} unmeasured per 1,000 words") if unmeasured > 0 else (
        UNKNOWN, "no outcome claims either way")


def v4_documents(pdf_checks: list | None):
    """pdf_checks: [{"url", "tagged": bool, "title": bool}] for PDFs actually read."""
    if not pdf_checks:
        return UNKNOWN, "no PDF read"
    bad = [p["url"] for p in pdf_checks if not (p.get("tagged") and p.get("title"))]
    return (FAIL, f"untagged or untitled: {len(bad)} of {len(pdf_checks)}") if bad else (PASS, f"{len(pdf_checks)} PDFs tagged and titled")


def v5_consent(analytics_cookies: list | None, pages: int = 0):
    if analytics_cookies is None:
        return UNKNOWN, "no tracking probe"
    return (FAIL, f"set before consent: {', '.join(analytics_cookies)}") if analytics_cookies else (
        PASS, f"no analytics cookie before consent on {pages} page(s)")


def v6_statement(linked: bool | None, pages: int = 0):
    if linked is None:
        return UNKNOWN, "no pages read"
    return (PASS, "an accessibility statement is linked") if linked else (
        FAIL, f"no link to an accessibility statement on any of {pages} pages")


def v7_contact(roles: dict | None):
    if not roles:
        return UNKNOWN, "no contact page read"
    missing = [r for r in ROLES if roles.get(r) is None]
    detail = "paths: " + ", ".join(f"{r} {'yes' if roles.get(r) else ('no' if roles.get(r) is False else '?')}" for r in ROLES)
    if any(roles.get(r) is False for r in ROLES):
        return FAIL, detail
    return (UNKNOWN, detail) if missing else (PASS, detail)


def v8_dated(texts: list[str] | None):
    if not texts:
        return UNKNOWN, "no case study read"
    return (PASS, "a publication date is shown") if any(DATED.search(t) for t in texts) else (
        FAIL, f"no publication date on the {len(texts)} page(s) read")


def v9_intended_use(platform_text: str | None):
    if platform_text is None:
        return UNKNOWN, "no product page read"
    if CLASS.search(platform_text):
        return PASS, "class or intended purpose stated"
    if DEVICE.search(platform_text):
        return FAIL, "called a medical device with no class or intended purpose"
    return UNKNOWN, "device status not stated either way"


CHECKS = {"V1": v1_consistent, "V2": v2_certified, "V3": v3_outcomes, "V4": v4_documents, "V5": v5_consent,
          "V6": v6_statement, "V7": v7_contact, "V8": v8_dated, "V9": v9_intended_use}
