# src/edzio/cli.py: the research toolkit command line (BRO-200), installed as the `research` script. From the repo root:
# uv run edzio test|validate|run|smoke|crawl|brief|bridge|export-public|sample-pdf [args]
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

from edzio.paths import ROOT, TOOLKIT, study_out
from edzio.run import load as load_study
from edzio.run import subject as find_subject


def cmd_test(args):
    """pytest over tests/. --ci adds the slow golden reruns, the derandomised hypothesis profile and the coverage
    gate (pyproject [tool.coverage]); extra arguments go to pytest."""
    cmd = [sys.executable, "-m", "pytest", "-c", str(TOOLKIT / "pyproject.toml"), "--rootdir", str(TOOLKIT)]
    if args.ci:
        cmd += ["-m", "not network and not chrome and not acheron", "--cov", "--cov-report=term",
                "--hypothesis-profile=ci"]
    code = subprocess.call(cmd + args.pytest_args, cwd=TOOLKIT)
    if args.ci and code == 0:   # stricter gate where a bug would change a reported number
        code = subprocess.call([sys.executable, "-m", "coverage", "report", "--fail-under=95",
                                "--include=*/edzio/evidence/*,*/edzio/rubrics/*,*/edzio/util.py"], cwd=TOOLKIT)
    sys.exit(code)


def cmd_validate(_):
    from edzio.evidence.validate import validate_all
    errors = validate_all()
    if errors:
        print(f"✖ research data: {len(errors)} error(s)\n  " + "\n  ".join(errors))
        sys.exit(1)
    print("✔ research data valid")


def cmd_smoke(args):
    """Home, one category and one product page of the subject, both viewports, axe; JSON-LD of the product;
    a robots-disallowed URL to prove it is skipped. Writes tmp/out/research/<study>/smoke/."""
    from edzio.capture.browser import capture
    from edzio.capture.extract import breadcrumbs, links, products, structured
    from edzio.evidence.manifest import Manifest

    study = load_study(args.study)
    subject = find_subject(study)
    if subject is None:
        sys.exit(f"✖ {args.study} is a survey: it has no subject site to smoke-test")
    out = study_out(args.study) / "smoke"
    man = Manifest(args.study, "smoke", {"subject": subject["url"]})
    home = subject["url"]
    first = capture([home], out, viewports=("desktop",), axe=False, full_page=False)[0]
    html = (out / first.files["html"]).read_text() if first.files.get("html") else ""
    cat_slug = args.category
    category = next((l["href"] for l in links(html, home, "a")
                     if re.search(rf"/{re.escape(cat_slug)}\.bhtml$", l["href"])), None)
    product = None
    if category:
        c = capture([category], out, viewports=("desktop",), axe=False, full_page=False)[0]
        chtml = (out / c.files["html"]).read_text() if c.files.get("html") else ""
        product = next((l["href"] for l in links(chtml, category, "a")
                        if re.search(rf"/{re.escape(cat_slug)}/[a-z0-9-]+\.bhtml$", l["href"])), None)
    urls = [u for u in (home, category, product) if u]
    blocked = home.rstrip("/") + "/search.bhtml?keyword=pralka"
    caps = capture(urls + [blocked], out, viewports=tuple(study["viewports"]), axe=True, full_page=True)
    summary = []
    for c in caps:
        row = {"url": c.url, "viewport": c.viewport, "status": c.status, "skipped": c.skipped, "error": c.error,
               "consent": c.consent_banner, "axe": c.axe}
        if c.files.get("html") and c.url == product and c.viewport == "desktop":
            data = structured((out / c.files["html"]).read_text(), c.final_url)
            row["products"] = products(data)
            row["breadcrumbs"] = breadcrumbs(data, (out / c.files["html"]).read_text())
        for kind, name in c.files.items():
            man.add_output(out / name, kind=kind, url=c.url, viewport=c.viewport)
        man.add_input(c.url, None, viewport=c.viewport, status=c.status, skipped=c.skipped)
        summary.append(row)
    (out / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False))
    print(json.dumps(summary, indent=1, ensure_ascii=False))
    print("manifest:", man.write().relative_to(ROOT))


def cmd_brief(args):
    from edzio.lenses.magi import brief
    text = brief(args.lens, args.scope, args.snapshot, args.evidence or ["(list the files)"])
    if args.out:
        Path(args.out).write_text(text)
        print(args.out)
    else:
        print(text)


def cmd_sample_pdf(args):
    from edzio.report.render import pdf
    from edzio.lenses import referee
    votes = {"F1": {"casper": 3, "melchior": 3, "balthasar": 3}, "F2": {"casper": 1, "melchior": 3, "balthasar": 4},
             "F3": {"casper": 2, "melchior": None, "balthasar": 2}}
    rows = []
    for fid, v in votes.items():
        e = referee.eii(v)
        sev = max(x for x in v.values() if x is not None)
        rows.append([fid, ", ".join(f"{k} {x if x is not None else '–'}" for k, x in v.items()),
                     e["value"], referee.lane(e["value"], sev), ", ".join(e["flags"]) or "–"])
    out = study_out(args.study) / "sample" / "sample-report.pdf"
    pdf("report.html", out, title="Próbka raportu", kicker="Toolkit badawczy · BRO-200",
        subtitle="Dwie strony w wyglądzie pequ.dev: okładka i tabela triage z indeksem EII.",
        author="Maciej Piernikowski", date="grudzień 2026", manifest=None, lang="pl",
        sections=[{"title": "Triage ustaleń (dane przykładowe)",
                   "paragraphs": ["Trzy soczewki oceniają to samo ustalenie niezależnie. Indeks nieokreśloności "
                                  "(EII) rośnie, gdy się nie zgadzają; wysoki EII oznacza: najpierw zweryfikować z "
                                  "użytkownikami, potem naprawiać."],
                   "table": {"head": ["Ustalenie", "Głosy (ważność 0–4)", "EII", "Tor", "Flagi"], "rows": rows},
                   "note": "Dane przykładowe, wygenerowane przez toolkit; nie są wynikami badania."}])
    print(out.relative_to(ROOT))


def cmd_crawl(args):
    """One line per site; everything else on disk (tmp/out/research/<study>/crawl/)."""
    from edzio.capture.crawl import crawl_site
    study = load_study(args.study)
    sites = [s for s in study["sites"] if not args.sites or s["id"] in args.sites]
    include = [c for c in study.get("reference_categories", [])]
    for s in sites:
        print(crawl_site(args.study, s["id"], s["url"], sample=args.sample, include=include,
                         sitemaps=s.get("sitemaps")), flush=True)


def cmd_run(args):
    from edzio.run import run
    sys.exit(run(args.study, args.steps))


def cmd_bridge(args):
    from edzio.capture.bridge import serve
    serve(args.port, args.study)


def cmd_export_public(args):
    """The public claim set of a study (pequdev/edzio#1). --propose prints the candidates from the public edition and
    writes a draft allow-list to the output folder for review; without it, the reviewed allow-list in the study's data
    is exported to --out (default: the output folder)."""
    from edzio.evidence import public
    from edzio.paths import DATA
    from edzio.evidence.validate import schema_for, validate_doc

    folder = DATA / args.study
    claims = json.loads((folder / "report-claims.json").read_text())["items"]
    allow_path = folder / "public-claims-allow.json"
    allow = json.loads(allow_path.read_text()) if allow_path.exists() else None
    pdf = args.pdf or (allow and allow["publication"]["pdf"])
    if not pdf:
        sys.exit(f"export-public: no public edition named; pass --pdf <file in {folder / 'documents' / 'public'}>")
    try:
        text = public.pdf_text(public.edition(folder, pdf))
    except ValueError as e:
        sys.exit(f"export-public: {e}")
    if args.propose:
        lang = args.lang or (allow and allow["publication"].get("lang")) or "en"
        cands = public.propose(claims, text, lang)
        draft = {"study": args.study, "publication": {"url": args.url or (allow and allow["publication"]["url"]) or "https://",
                                                      "pdf": pdf, **({"lang": lang} if lang != "en" else {})},
                 "reviewed": {"by": "draft", "at": "0000-00-00"},
                 "items": [{"id": c["id"], "quote": c["quote"]} for c in cands]}
        out = study_out(args.study) / "public-claims-allow.draft.json"
        out.write_text(json.dumps(draft, indent=1, ensure_ascii=False) + "\n")
        listed = {a["id"] for a in allow["items"]} if allow else set()
        for c in cands:
            flag = "?" if c["ambiguous"] else "~" if not c["prose"] else " "
            mark = "listed" if c["id"] in listed else "new"
            print(f"{flag} {c['id']:<28} {str(c['value'])[:16]:<16} {c['verdict']:<7} {mark:<6} {c['quote'][:90]}")
        left = [c["id"] for c in claims if c["id"] not in {x["id"] for x in cands}]
        print(f"{len(cands)} of {len(claims)} claims stated in {pdf}; {sum(c['ambiguous'] for c in cands)} on single "
              f"digits (?), {sum(not c['prose'] and not c['ambiguous'] for c in cands)} only in a table or heading (~); not stated: {', '.join(left) or 'none'}")
        print(f"draft → {out}")
        return
    if allow is None:
        sys.exit(f"export-public: {allow_path} missing; run with --propose and review the draft first")
    names = {m.group(1) for c in claims for ref in c.get("support", {}).get("for", [])
             if (m := public.SUPPORT.match(ref))}
    records = {n: (folder / n).read_bytes() for n in names if (folder / n).is_file()}
    try:
        doc = public.export(args.study, claims, allow, text, records)
    except ValueError as e:
        sys.exit(f"export-public: {e}")
    errors = validate_doc(doc, schema_for("public-claims.json"))
    if errors:
        sys.exit("export-public: " + "; ".join(errors[:10]))
    out = Path(args.out) if args.out else study_out(args.study) / "public-claims.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(doc, indent=1, ensure_ascii=False) + "\n")
    print(f"export-public: {len(doc['items'])} claims → {out}")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="edzio")
    sub = ap.add_subparsers(dest="cmd", required=True)
    t = sub.add_parser("test")
    t.add_argument("--ci", action="store_true")
    t.set_defaults(pytest_args=[])
    t.set_defaults(fn=cmd_test)
    sub.add_parser("validate").set_defaults(fn=cmd_validate)
    s = sub.add_parser("smoke")
    s.add_argument("study", nargs="?", default="euro")
    s.add_argument("--category", default="pralki")
    s.set_defaults(fn=cmd_smoke)
    b = sub.add_parser("brief")
    b.add_argument("lens", choices=["casper", "melchior", "balthasar", "samael", "asmodeus", "lilith"])
    b.add_argument("scope")
    b.add_argument("--snapshot", default="(manifest path)")
    b.add_argument("--evidence", nargs="*")
    b.add_argument("--out")
    b.set_defaults(fn=cmd_brief)
    c = sub.add_parser("crawl")
    c.add_argument("study", nargs="?", default="euro")
    c.add_argument("--sites", nargs="*")
    c.add_argument("--sample", type=int, default=60)
    c.set_defaults(fn=cmd_crawl)
    br = sub.add_parser("bridge")
    br.add_argument("--port", type=int, default=8765)
    br.add_argument("--study", default="euro")
    br.set_defaults(fn=cmd_bridge)
    r = sub.add_parser("run")
    r.add_argument("study")
    r.add_argument("steps", nargs="*")
    r.set_defaults(fn=cmd_run)
    e = sub.add_parser("export-public")
    e.add_argument("study")
    e.add_argument("--propose", action="store_true")
    e.add_argument("--pdf")
    e.add_argument("--url")
    e.add_argument("--lang", choices=["en", "pl"], help="the edition's language (default: the allow-list's, else en)")
    e.add_argument("--out")
    e.set_defaults(fn=cmd_export_public)
    p = sub.add_parser("sample-pdf")
    p.add_argument("study", nargs="?", default="euro")
    p.set_defaults(fn=cmd_sample_pdf)
    args, extra = ap.parse_known_args(argv)
    if extra and args.cmd != "test":
        ap.error(f"unrecognized arguments: {' '.join(extra)}")
    if args.cmd == "test":
        args.pytest_args = extra          # everything else goes to pytest (-m slow, -k name, paths)
    args.fn(args)


if __name__ == "__main__":
    main()
