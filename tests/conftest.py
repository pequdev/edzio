# tests/conftest.py: shared setup for the EDZIO suite (BRO-213).
# - EDZIO_DATA and EDZIO_OUT point at a temporary folder before edzio is imported, so no test writes to the real
#   data/research/ or tmp/out/research/ (edzio.paths reads them once, at import).
# - Hypothesis profiles: `dev` (default) and `ci` (derandomised, more examples), chosen with --hypothesis-profile.
# - Fixtures: `site`, a local synthetic website served from tests/fixtures/site/ in a thread (robots.txt, sitemaps,
#   JSON-LD), and `repo_data`, the committed study data for golden tests (skips when the data submodule is absent).
import os
import tempfile
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

_TMP = Path(tempfile.mkdtemp(prefix="edzio-tests-"))
os.environ.setdefault("EDZIO_DATA", str(_TMP / "data"))
os.environ.setdefault("EDZIO_OUT", str(_TMP / "out"))

import pytest  # noqa: E402
from hypothesis import HealthCheck, settings  # noqa: E402

settings.register_profile("dev", max_examples=60, deadline=None)
settings.register_profile("ci", max_examples=250, deadline=None, derandomize=True,
                          suppress_health_check=[HealthCheck.too_slow])
settings.load_profile("dev")

FIXTURES = Path(__file__).resolve().parent / "fixtures"


class _Quiet(SimpleHTTPRequestHandler):
    """Serves tests/fixtures/site/; {{BASE}} in text files becomes the server's base URL (sitemaps need absolute
    URLs and the port is chosen at random)."""

    def log_message(self, *args):
        pass

    def send_head(self):
        path = Path(self.translate_path(self.path))
        if path.is_file() and path.suffix in (".xml", ".txt", ".html"):
            body = path.read_text().replace("{{BASE}}", f"http://{self.headers['Host']}").encode()
            self.send_response(200)
            self.send_header("Content-Type", {".xml": "application/xml", ".txt": "text/plain"}.get(path.suffix, "text/html")
                             + "; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            from io import BytesIO
            return BytesIO(body)
        return super().send_head()


@pytest.fixture(scope="session")
def site():
    """Base URL of the synthetic test site (tests/fixtures/site/), e.g. http://127.0.0.1:PORT/."""
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(_Quiet, directory=str(FIXTURES / "site")))
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{server.server_address[1]}/"
    server.shutdown()


@pytest.fixture(scope="session")
def repo_data():
    from edzio.paths import REPO_DATA
    if not (REPO_DATA / "euro" / "findings.json").exists():
        pytest.skip("data submodule not checked out")
    return REPO_DATA


@pytest.fixture
def out_dir(tmp_path, monkeypatch):
    """A fresh output folder for one test, patched into the modules that read edzio.paths.OUT at import."""
    import edzio.paths as paths
    monkeypatch.setattr(paths, "OUT", tmp_path)
    return tmp_path
