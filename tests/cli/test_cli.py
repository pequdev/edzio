# tests/cli/test_cli.py: the command line as a subprocess and the study runner (BRO-213).
import subprocess
import sys

import pytest
import yaml

from edzio import run
from edzio.paths import TOOLKIT


def edzio(*args):
    return subprocess.run([sys.executable, "-m", "edzio", *args], capture_output=True, text=True, cwd=TOOLKIT)


def test_help_lists_commands():
    r = edzio("--help")
    assert r.returncode == 0 and all(c in r.stdout for c in ("test", "validate", "run", "brief"))


def test_validate_passes_on_committed_data(repo_data):
    r = edzio("validate")
    assert r.returncode == 0 and "valid" in r.stdout


def test_brief_prints():
    assert "## Output" in edzio("brief", "casper", "s3 home").stdout


@pytest.fixture
def toy_study(tmp_path, monkeypatch):
    d = tmp_path / "toy"
    d.mkdir()
    (d / "ok.py").write_text("print('fine')\n")
    (d / "fail.py").write_text("raise SystemExit(3)\n")
    (d / "study.yaml").write_text(yaml.safe_dump({
        "study": "toy", "title": {"en": "Toy"}, "sites": [{"id": "a", "name": "A", "url": "https://a.test/", "role": "subject"}],
        "steps": [{"id": "ok", "script": "ok.py"}, {"id": "fail", "script": "fail.py"}]}))
    monkeypatch.setattr(run, "study_dir", lambda s: tmp_path / s)
    return "toy"


def test_runner_executes_and_stops_on_failure(toy_study, capsys):
    assert run.run(toy_study, ["ok"]) == 0
    assert run.run(toy_study, ["all"]) == 3
    out = capsys.readouterr().out
    assert "✔ toy/ok" in out and "✖ toy/fail" in out
    assert run.run(toy_study, ["list"]) == 0


def test_runner_rejects_missing_script(tmp_path, monkeypatch):
    d = tmp_path / "gap"
    d.mkdir()
    (d / "study.yaml").write_text(yaml.safe_dump({"study": "gap", "title": {"en": "x"},
        "sites": [{"id": "a", "name": "A", "url": "https://a.test/", "role": "subject"}], "steps": [{"id": "x", "script": "x.py"}]}))
    monkeypatch.setattr(run, "study_dir", lambda s: tmp_path / s)
    with pytest.raises(SystemExit):
        run.load("gap")


def test_smoke_refuses_a_survey(tmp_path, monkeypatch):
    from edzio import cli
    (tmp_path / "survey").mkdir()
    (tmp_path / "survey" / "study.yaml").write_text(yaml.safe_dump({"study": "survey", "title": {"en": "x"},
        "sites": [{"id": "a", "name": "A", "url": "https://a.test/", "role": "reference"}]}))
    monkeypatch.setattr(run, "study_dir", lambda s: tmp_path / s)
    with pytest.raises(SystemExit, match="survey"):
        cli.main(["smoke", "survey"])


def test_main_in_process(capsys, repo_data):
    """The same commands in-process, so the CLI counts toward coverage."""
    from edzio import cli
    for argv, ok in ((["run", "s3", "list"], True), (["validate"], True), (["run", "euro", "nope"], False)):
        try:
            cli.main(argv)
            rc = 0
        except SystemExit as e:
            rc = e.code or 0
        assert (rc == 0) == ok, argv
    cli.main(["brief", "lilith", "s3 home", "--evidence", "x.json"])
    assert "x.json" in capsys.readouterr().out
