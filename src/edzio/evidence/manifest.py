# src/edzio/evidence/manifest.py: the run manifest (BRO-200, after ACHERON Appendix A): inputs and
# their digests, package versions, git commit and config, written next to each step's output.
from __future__ import annotations

import hashlib
import importlib.metadata as md
import json
import platform
import subprocess
from pathlib import Path

from edzio.evidence.envelope import now
from edzio.paths import ROOT, study_out

PACKAGES = ("httpx", "playwright", "extruct", "selectolax", "scikit-learn", "numpy", "scipy",
            "pandas", "networkx", "rapidfuzz", "simplemma", "jinja2", "jsonschema")


def digest(data: bytes | str) -> str:
    if isinstance(data, str):
        data = data.encode("utf8")
    return "sha256:" + hashlib.sha256(data).hexdigest()


def file_digest(path: Path) -> str:
    return digest(Path(path).read_bytes())


def _git() -> str | None:
    try:
        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True,
                              check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return None


class Manifest:
    def __init__(self, study: str, step: str, config: dict | None = None):
        self.data = {
            "study": study, "step": step, "started_at": now(), "finished_at": None,
            "git": _git(), "python": platform.python_version(),
            "packages": {p: _version(p) for p in PACKAGES},
            "config": config or {}, "inputs": [], "outputs": [],
        }

    def add_input(self, ref: str, content: bytes | str | None = None, **meta):
        self.data["inputs"].append({"ref": ref, "digest": digest(content) if content is not None else None, **meta})

    def add_output(self, path: Path, **meta):
        path = Path(path)
        self.data["outputs"].append({"path": str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path),
                                     "digest": file_digest(path), **meta})

    def write(self) -> Path:
        self.data["finished_at"] = now()
        folder = study_out(self.data["study"]) / "manifests"
        folder.mkdir(parents=True, exist_ok=True)
        stamp = self.data["started_at"].replace(":", "").replace("+0000", "Z")
        path = folder / f"{self.data['step']}-{stamp}.json"
        path.write_text(json.dumps(self.data, indent=2, ensure_ascii=False) + "\n")
        return path


def _version(package: str) -> str | None:
    try:
        return md.version(package)
    except md.PackageNotFoundError:
        return None


VOLATILE = frozenset({"generated_at", "captured_at", "saved_at", "started_at", "finished_at", "fetched_at"})


def canonical(node):
    """The content of a JSON document without its run timestamps (the keys golden reruns ignore)."""
    if isinstance(node, dict):
        return {k: canonical(v) for k, v in node.items() if k not in VOLATILE}
    if isinstance(node, list):
        return [canonical(v) for v in node]
    return node


def snapshot(folder: Path, names: list[str]) -> dict:
    """Digest of a frozen set of study files (BRO-212, Appendix A): each file's canonical JSON (sorted keys, no
    timestamps), so reformatting or a rerun that only moves timestamps keeps the digest; any change of content
    moves it. Returns {"digest", "files": {name: digest}}."""
    files = {}
    for name in sorted(names):
        doc = canonical(json.loads((Path(folder) / name).read_text()))
        files[name] = digest(json.dumps(doc, sort_keys=True, ensure_ascii=False, separators=(",", ":")))
    return {"digest": digest("\n".join(f"{n} {d}" for n, d in files.items())), "files": files}
