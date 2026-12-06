# src/edzio/paths.py: where EDZIO reads and writes. The engine is a package; the host repository it runs in (found
# from the working directory) says where its studies, data and outputs live, in an `edzio.toml` at its root:
#
#   [paths]
#   studies = "tools/edzio/studies"   # one folder per study: study.yaml, steps, drafts
#   data    = "data/research"         # curated JSON, validated against the schemas
#   out     = "tmp/out/research"      # raw output, never committed
#   tokens  = "src/helper/tokens.json" # colours and font stacks for the PDFs
#   press   = "scripts/typeset/press.js"
#   axe     = "node_modules/axe-core/axe.min.js"
#   mermaid = "node_modules/mermaid/dist/mermaid.min.js"
#
# Without a config, every folder sits under the working directory and the PDFs use the bundled tokens and press
# script. EDZIO_ROOT, EDZIO_STUDIES, EDZIO_DATA, EDZIO_REPO_DATA, EDZIO_OUT, EDZIO_TOKENS, EDZIO_PRESS, EDZIO_AXE and
# EDZIO_MERMAID override both: the tests use them so nothing writes to real folders.
import os
import tomllib
from pathlib import Path

PACKAGE = Path(__file__).resolve().parent
TOOLKIT = PACKAGE.parents[1]                      # the engine's project folder (pyproject.toml, tests/)
SCHEMAS = PACKAGE / "evidence" / "schemas"
TEMPLATES = PACKAGE / "report" / "templates"
PROMPTS = PACKAGE / "lenses" / "prompts"
INPAGE = PACKAGE / "capture" / "js"


def _root() -> Path:
    if os.environ.get("EDZIO_ROOT"):
        return Path(os.environ["EDZIO_ROOT"]).resolve()
    here = Path.cwd().resolve()
    return next((p for p in (here, *here.parents) if (p / "edzio.toml").exists()), here)


ROOT = _root()                                    # the host repository
CONFIG = ROOT / "edzio.toml"
_CFG = tomllib.loads(CONFIG.read_text()).get("paths", {}) if CONFIG.exists() else {}


def _path(key: str, default: Path, env: str | None = None) -> Path:
    value = os.environ.get(env) if env else None
    value = value or _CFG.get(key)
    if not value:
        return default
    p = Path(value).expanduser()
    return p if p.is_absolute() else ROOT / p


STUDIES = _path("studies", ROOT / "studies", "EDZIO_STUDIES")
REPO_DATA = _path("data", ROOT / "data", "EDZIO_REPO_DATA")     # the committed study data, read by golden tests
DATA = _path("data", REPO_DATA, "EDZIO_DATA")                    # where steps write; tests point it at a temp folder
OUT = _path("out", ROOT / "out", "EDZIO_OUT")
TOKENS = _path("tokens", PACKAGE / "report" / "tokens.json", "EDZIO_TOKENS")
PRESS = _path("press", PACKAGE / "report" / "press.js", "EDZIO_PRESS")
AXE = _path("axe", ROOT / "node_modules" / "axe-core" / "axe.min.js", "EDZIO_AXE")
MERMAID = _path("mermaid", ROOT / "node_modules" / "mermaid" / "dist" / "mermaid.min.js", "EDZIO_MERMAID")


def study_out(study: str) -> Path:
    path = OUT / study
    path.mkdir(parents=True, exist_ok=True)
    return path


def study_dir(study: str) -> Path:
    return STUDIES / study


def studies() -> list[str]:
    """The studies the host defines (folders with a study.yaml); none when the host has no studies folder."""
    return sorted(p.name for p in STUDIES.iterdir() if (p / "study.yaml").exists()) if STUDIES.is_dir() else []
