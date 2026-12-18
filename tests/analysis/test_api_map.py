# tests/analysis/test_api_map.py: public API docs mapped to capabilities (BRO-282). A need is backed by the first
# sentence that matches it; all needs backed is covered, some is partial, none is missing; endpoints and events are
# listed once each.
from edzio.analysis import api_map

PAGES = [{"url": "https://docs.example/notifications",
          "text": "Register a webhook per SIM. USAGE_THRESHOLD is sent at 80% of a plan.\nPOST /v1/webhooks"},
         {"url": "https://docs.example/orders", "text": "GET /v1/orders lists orders. Cancel with ORDER_CANCELLED."}]
CAPS = {"Usage alerts": {"needs": {"event": r"USAGE_THRESHOLD", "per account": r"per account"}},
        "Orders": {"needs": {"list": r"GET /v1/orders"}},
        "SIM assignment": {"needs": {"assign": r"assign\w* .* user"}}}


def test_states_and_quotes():
    rows = {r["capability"]: r for r in api_map.map_capabilities(PAGES, CAPS)}
    assert rows["Usage alerts"]["state"] == "partial"
    assert rows["Usage alerts"]["needs"]["event"]["quote"] == "USAGE_THRESHOLD is sent at 80% of a plan."
    assert rows["Usage alerts"]["needs"]["per account"] is None
    assert rows["Orders"]["state"] == "covered" and rows["SIM assignment"]["state"] == "missing"


def test_inventory_lists_endpoints_and_events_once():
    inv = api_map.inventory(PAGES[0]["text"] + " USAGE_THRESHOLD again. POST /v1/webhooks")
    assert inv == {"endpoints": ["POST /v1/webhooks"], "events": ["USAGE_THRESHOLD"]}
