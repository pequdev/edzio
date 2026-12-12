# tests/capture/test_faults.py: fault profiles on a fixture host (BRO-265). The pure parts run offline; each profile
# producing its failure runs in the installed Chrome (marker `chrome`: `edzio test -m chrome`).
import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from edzio.capture import faults as F

LIB = "/*" + "x" * 3000 + "*/"
PAGES = {
    "/": ("text/html", "<!doctype html><title>t</title><div id=o>start</div><script src=/app.js></script>"),
    "/app.js": ("text/javascript", "fetch('/data.json').then(r=>r.json()).then(d=>{o.textContent='ok '+d.version+' '+d.n.a;"
                "window.done=true}).catch(e=>{o.textContent='failed';window.done=true});"
                "var s=document.createElement('script');s.src='/lib.js';document.head.appendChild(s);"
                "var t=document.createElement('script');t.src='/lib-copy.js';document.head.appendChild(t);"),
    "/data.json": ("application/json", json.dumps({"version": 1, "n": {"a": 1}})),
    "/lib.js": ("text/javascript", LIB),
    "/lib-copy.js": ("text/javascript", LIB),
    "/old/data.json": ("application/json", json.dumps({"version": 0, "n": {"a": 0}})),
}


@pytest.fixture(scope="module")
def host():
    class H(BaseHTTPRequestHandler):
        def do_GET(self):
            t, body = PAGES.get(self.path.split("?")[0], ("text/html", F.HTML_404))
            self.send_response(200 if self.path.split("?")[0] in PAGES else 404)
            self.send_header("content-type", t)
            self.end_headers()
            self.wfile.write(body.encode())

        def log_message(self, *a):
            pass
    srv = ThreadingHTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{srv.server_port}/"
    srv.shutdown()


def test_profile_hash_is_stable_and_validated():
    a = [{"kind": "block", "match": "data"}]
    assert F.profile_hash(a) == F.profile_hash([{"match": "data", "kind": "block"}])
    assert F.profile_hash(a) != F.profile_hash([{"kind": "block", "match": "lib"}])
    with pytest.raises(ValueError):
        F.profile_hash([{"kind": "explode", "match": "x"}])
    with pytest.raises(ValueError):
        F.profile_hash([{"kind": "delay", "match": "x"}])


def test_duplicate_bytes_counts_identical_scripts_under_two_urls():
    led = [{"url": "a/x.js", "bytes": 5000, "status": 200, "sha256": "h"}, {"url": "b/x.js", "bytes": 5000, "status": 200,
           "sha256": "h"}, {"url": "c.js", "bytes": 100, "status": 200, "sha256": "z"}]
    assert F.duplicate_bytes(led) == 5000 and F.duplicate_bytes(led[:1]) == 0


@pytest.fixture(scope="module")
def chrome():
    with F.browser() as b:
        yield b


def go(chrome, host, faults, **kw):
    return F.run_page(chrome, host, faults, settle_js="window.done === true", settle_ms=4000,
                      probe_js="document.getElementById('o').textContent", **kw)


@pytest.mark.chrome
def test_clean_run_and_duplicates(chrome, host):
    r = go(chrome, host, [])
    assert r["probe"] == "ok 1 1" and r["settled"] and r["page_errors"] == []
    assert r["duplicate_dependency_bytes"] == len(LIB)


@pytest.mark.chrome
def test_block_status_delay_patch_replace_redirect(chrome, host):
    assert go(chrome, host, [{"kind": "block", "match": "data.json"}])["probe"] == "failed"
    s = go(chrome, host, [{"kind": "status", "match": "data.json", "status": 404}])
    assert s["probe"] == "failed" and s["fired"] == {"0": 1}
    t = time.monotonic()
    d = go(chrome, host, [{"kind": "delay", "match": "data.json", "ms": 1200}])
    assert d["probe"] == "ok 1 1" and time.monotonic() - t >= 1.2
    p = go(chrome, host, [{"kind": "json_patch", "match": "data.json", "set": {"version": 2, "n.a": 9}}])
    assert p["probe"] == "ok 2 9"
    b = go(chrome, host, [{"kind": "body_replace", "match": "data.json", "replace": [["\"a\": 1", "\"a\": 7"]]}])
    assert b["probe"] == "ok 1 7" and b["fired"] == {"0": 1}
    r = go(chrome, host, [{"kind": "redirect", "match": "/data.json", "to": "/old/data.json"}])
    assert r["probe"] == "ok 0 0"


@pytest.mark.chrome
def test_unfired_fault_is_visible_and_runs_hash_alike(chrome, host):
    f = [{"kind": "body_replace", "match": "data.json", "replace": [["nothing-here", "x"]]}]
    a, b = go(chrome, host, f), go(chrome, host, f)
    assert a["fired"] == {"0": 0}                       # the caller must read this as UNKNOWN, not as a pass
    assert a["run_hash"] == b["run_hash"] and a["profile"] == b["profile"]


@pytest.mark.chrome
def test_lift_during_a_run_restores_the_page(chrome, host):
    def drive(page, inj):
        inj.lift()
        page.reload()
    r = go(chrome, host, [{"kind": "block", "match": "data.json"}], drive=drive)
    assert r["probe"] == "ok 1 1"


def test_a_replacement_that_changes_nothing_does_not_fire():
    assert F.apply_replace("const v = 2;", [("v = 2", "v = 2")]) == ("const v = 2;", 0)
    assert F.apply_replace("a a b", [("a", "c"), ("b", "b")]) == ("c c b", 2)
    assert F.apply_replace("x", [("y", "z")]) == ("x", 0)
