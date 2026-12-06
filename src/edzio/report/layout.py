# src/edzio/report/layout.py: a typographic check of printed PDFs (research documents). From
# the characters' positions (pdfplumber), per page: text lines that collide, text outside the page or inside the
# outer 4 mm, text past the right margin (mirrored from the main left margin), lines whose left edge misses a shared margin by a hair (0.6 to 2.5 pt: a misalignment, not an indent),
# text that reads as a link but has no link on it, and pages that mix too many sizes. Nothing is fixed here; the issues name page, kind and the text.
from __future__ import annotations

import logging
import re
import sys
from collections import Counter
from pathlib import Path

import pdfplumber

logging.getLogger("pdfminer").setLevel(logging.ERROR)   # font-descriptor notes from Chrome's subset fonts

MM = 72 / 25.4
EDGE = 4 * MM                 # text this close to the paper's edge is clipped by most printers
NEAR = (0.6, 2.5)             # pt: a left edge this far from a shared margin is a misalignment
SHARED = 4                    # lines that make a left margin
LINKY = re.compile(r"^(https?://|www\.)|(pequ\.dev|github\.com/|linkedin\.com/)|^[\w.+-]+@[\w-]+\.[\w.]+$")


def _lines(page):
    lines = []
    for ln in page.extract_text_lines(layout=False, strip=True, return_chars=True):
        chars = [c for c in ln["chars"] if c["text"].strip()]
        if not chars:
            continue
        lines.append({"text": ln["text"], "x0": min(c["x0"] for c in chars), "x1": max(c["x1"] for c in chars),
                      "top": min(c["top"] for c in chars), "bottom": max(c["bottom"] for c in chars),
                      "size": round(max(c["size"] for c in chars), 1)})
    return lines


def _collide(a, b) -> bool:
    """Two words whose boxes share more than a quarter of the smaller one: ink on ink."""
    h = min(a["bottom"], b["bottom"]) - max(a["top"], b["top"])
    w = min(a["x1"], b["x1"]) - max(a["x0"], b["x0"])
    if h <= 0 or w <= 0:
        return False
    small = min((a["x1"] - a["x0"]) * (a["bottom"] - a["top"]), (b["x1"] - b["x0"]) * (b["bottom"] - b["top"]))
    return small > 0 and h * w > 0.25 * small


def _words(page):
    """Words with a letter or digit; decorative glyphs (▩, bullets) carry tall fallback boxes and are skipped."""
    return [w for w in page.extract_words(keep_blank_chars=False, use_text_flow=False)
            if any(ch.isalnum() for ch in w["text"])]


def check(pdf: Path, max_sizes: int = 9) -> list[dict]:
    issues = []
    with pdfplumber.open(pdf) as doc:
        for n, page in enumerate(doc.pages, 1):
            W, H = float(page.width), float(page.height)
            lines = _lines(page)
            for a in lines:
                if a["x0"] < EDGE or a["x1"] > W - EDGE or a["top"] < EDGE or a["bottom"] > H - EDGE:
                    issues.append({"page": n, "kind": "edge", "text": a["text"][:60]})
            words = sorted(_words(page), key=lambda w: w["top"])
            for i, a in enumerate(words):
                for b in words[i + 1:]:
                    if b["top"] > a["bottom"]:
                        break
                    if _collide(a, b):
                        issues.append({"page": n, "kind": "overlap", "text": f"{a['text']} ⟂ {b['text']}"})
            lefts = Counter(round(ln["x0"]) for ln in lines)
            common = [x for x, c in lefts.most_common(3) if c >= SHARED and x < W / 3]
            if common:   # margins are symmetric: text past the mirror of the main left margin overruns the measure
                right = W - min(common)
                for ln in lines:
                    if ln["x1"] > right + 3:
                        issues.append({"page": n, "kind": "past-margin",
                                       "text": f"{ln['text'][:50]} (+{ln['x1'] - right:.0f} pt)"})
            margins = [x for x, c in lefts.items() if c >= SHARED]
            for ln in lines:
                gaps = [abs(ln["x0"] - m) for m in margins]
                if gaps and min(gaps) and NEAR[0] <= min(gaps) <= NEAR[1] and round(ln["x0"]) not in margins:
                    issues.append({"page": n, "kind": "misaligned", "text": f"{ln['text'][:50]} (off by {min(gaps):.1f} pt)"})
            links = page.hyperlinks   # text that reads as a link must be one: a dead link in print is a broken promise
            for w in words:
                cx, cy = (w["x0"] + w["x1"]) / 2, (w["top"] + w["bottom"]) / 2
                if LINKY.search(w["text"]) and not any(h["x0"] - 1 <= cx <= h["x1"] + 1 and h["top"] - 2 <= cy <= h["bottom"] + 2
                                                       for h in links):
                    issues.append({"page": n, "kind": "dead-link", "text": w["text"][:60]})
            sizes = {ln["size"] for ln in lines}
            if len(sizes) > max_sizes:
                issues.append({"page": n, "kind": "sizes", "text": f"{len(sizes)} type sizes: {sorted(sizes)}"})
    return issues


def render_pages(pdf: Path, out: Path, scale: float = 1.4, pages: list[int] | None = None) -> list[Path]:
    """PNG of each page (pypdfium2, which pdfplumber brings), for a visual pass."""
    import pypdfium2 as pdfium
    out.mkdir(parents=True, exist_ok=True)
    doc, files = pdfium.PdfDocument(str(pdf)), []
    for i in range(len(doc)):
        if pages and i + 1 not in pages:
            continue
        f = out / f"{pdf.stem}-{i + 1:02d}.png"
        doc[i].render(scale=scale).to_pil().save(f)
        files.append(f)
    return files


def main(argv=None) -> int:
    paths = [Path(p) for p in (argv if argv is not None else sys.argv[1:])]
    bad = 0
    for p in paths:
        issues = check(p)
        kinds = Counter(i["kind"] for i in issues)
        print(f"{'✔' if not issues else '✖'} {p.name}: " + (", ".join(f"{k} {v}" for k, v in kinds.items()) or "clean"))
        for i in issues[:12]:
            print(f"    p{i['page']} {i['kind']}: {i['text']}")
        bad += bool(issues)
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
