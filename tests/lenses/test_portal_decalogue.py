# tests/lenses/test_portal_decalogue.py: the enterprise portal Decalogue (BRO-284). UNKNOWN is never PASS; a
# release-notes-only portal fails EP1 but counts for roles (EP6); people-only tasks fail EP3; help pages can pass a
# check the business pages miss.
from edzio.lenses.portal_decalogue import FAIL, PASS, UNKNOWN, evaluate
from edzio.rubrics import load

CELLS = {"Portal or dashboard": "pass (release notes)", "Usage and spend alerts": "fail (not yet in the new portal)",
         "Invoices, one invoice": "pass (release notes)", "User roles": "pass (release notes)",
         "Single sign-on": "fail", "API for customers": "pass", "MDM: Jamf and Intune": "pass",
         "Public prices": "fail (on request)"}


def test_rubric_loads_with_ten_items():
    r = load("enterprise-portal-decalogue")
    assert [i["id"] for i in r["items"]] == [f"EP{n}" for n in range(1, 11)]


def test_nothing_known_is_unknown_never_pass():
    out = evaluate(None, None, None)
    assert set(out) == {f"EP{n}" for n in range(1, 11)} and {v for v, _ in out.values()} == {UNKNOWN}


def test_reading_a_provider():
    tasks = {"alert": ["both"], "change": ["people"], "provision": ["self-service"], "monitor": ["self-service"]}
    out = evaluate(CELLS, tasks, {"pages": 12, "serious": 12})
    assert out["EP1"][0] == FAIL and out["EP6"][0] == PASS and out["EP7"][0] == PASS
    assert out["EP4"] == (PASS, "alerts: documented in help")
    assert out["EP2"][0] == FAIL and out["EP3"] == (FAIL, "only through people: change")
    assert out["EP5"][0] == FAIL and out["EP9"][0] == FAIL and out["EP10"][0] == FAIL


def test_public_tour_and_clean_audit_pass():
    out = evaluate({**CELLS, "Portal or dashboard": "pass (public tour)", "Public prices": "pass"},
                   {t: ["self-service"] for t in ("provision", "assign", "monitor", "bill", "report")},
                   {"pages": 3, "serious": 0})
    assert out["EP1"][0] == PASS and out["EP2"][0] == PASS and out["EP3"][0] == PASS
    assert out["EP5"][0] == PASS and out["EP9"][0] == PASS and out["EP10"][0] == PASS


def test_not_said_does_not_clear_a_people_only_task():
    out = evaluate(None, {"alert": ["people", "not said"], "bill": ["self-service"]}, None)
    assert out["EP3"] == (FAIL, "only through people: alert")
    out = evaluate(None, {"alert": ["people", "both"]}, None)
    assert out["EP3"][0] == PASS


def test_an_audit_of_no_pages_stays_unknown():
    assert evaluate(None, None, {"pages": 0, "serious": 0})["EP10"] == (UNKNOWN, "pages not audited")
