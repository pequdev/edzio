# src/edzio/report/render.py: report PDFs (BRO-200): Jinja2 templates to HTML, printed to A4 PDF in the installed
# Chrome; colours and fonts from the tokens file (edzio.paths.TOKENS: the host's, or the bundled pequ.dev look).
from __future__ import annotations

import json
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape
from playwright.sync_api import sync_playwright

from edzio.paths import MERMAID, PRESS, TEMPLATES, TOKENS


def tokens() -> dict:
    t = json.loads(TOKENS.read_text())
    return {"color": t["color"], "sans": ", ".join(t["fontStack"]["sansSerif"]),
            "serif": ", ".join(t["fontStack"]["serif"]), "hyphen": t.get("hyphen", " ▩ ")}


def env() -> Environment:
    return Environment(loader=FileSystemLoader(TEMPLATES), autoescape=select_autoescape(["html"]))


def html(template: str, **context) -> str:
    """Render a template. `tokens` (colours and font stacks) may be passed by the caller, e.g. a host's theme;
    the default reads edzio.paths.TOKENS."""
    context.setdefault("tokens", tokens())
    return env().get_template(template).render(**context)


def data_uri(path: Path) -> str:
    import base64
    mime = {"png": "image/png", "svg": "image/svg+xml"}.get(str(path).rsplit(".", 1)[-1], "image/jpeg")
    return f"data:{mime};base64," + base64.b64encode(Path(path).read_bytes()).decode()


_PRESS_SRC = PRESS.read_text()
PRESS = "(" + "\n".join(ln for ln in _PRESS_SRC.splitlines()
                         if not ln.startswith(("//", "/*"))).strip().rstrip(";") + ")()"   # called, not just defined


def mermaid_svg(code: str, out: Path, theme: str = "neutral") -> Path:
    """Render a Mermaid flowchart to SVG in the installed Chrome with the site's own Mermaid build (BRO-217)."""
    lib = MERMAID.read_text()
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=True)
        page = browser.new_page()
        page.set_content("<html><body></body></html>")
        page.add_script_tag(content=lib)
        svg = page.evaluate("""async ([code, theme]) => {
            mermaid.initialize({startOnLoad: false, theme, securityLevel: "strict",
                                flowchart: {htmlLabels: false}, fontFamily: "Helvetica, Arial, sans-serif"});
            return (await mermaid.render("m" + Date.now(), code)).svg; }""", [code, theme])
        browser.close()
    out.write_text(svg.replace("<br>", "<br/>"))   # Mermaid emits HTML <br>; an SVG image must be valid XML
    return out


# A section longer than one A4 page would run on with no top margin and its footer after the overflow. Before printing,
# this splits such a section into further `.page` sections (`cont`), each with the footer cloned: trailing blocks
# move whole, tables and lists row by row (a split table repeats its head), and a heading never ends a page. Then the
# page numbers in the footers are renumbered. Footers stay in the flow, so their links remain clickable.
PAGINATE = r"""
(() => {
  const mm = 96 / 25.4, LIMIT = (297 - 22) * mm;
  const flow = p => [...p.children].filter(c => !c.matches('.foot, .mark'));
  const fits = p => { const k = flow(p); if (!k.length) return true;
    const last = k[k.length - 1], gap = parseFloat(getComputedStyle(last).marginBottom) || 0;   // margins count
    return last.getBoundingClientRect().bottom + gap - p.getBoundingClientRect().top <= LIMIT - 1; };
  const queue = [...document.querySelectorAll('section.page:not(.cover)')];
  let guard = 0;
  while (queue.length && guard++ < 500) {
    const p = queue.shift();
    if (fits(p)) continue;
    const q = document.createElement('section');
    q.className = p.className.replace(/\s*\bcont\b/g, '').trim() + ' cont';
    const foot = p.querySelector('.foot');
    if (foot) q.appendChild(foot.cloneNode(true));
    p.after(q);
    const front = () => q.firstElementChild;
    let split = null;
    while (!fits(p)) {
      const k = flow(p);
      const last = k[k.length - 1];
      const rows = last.tagName === 'TABLE' ? last.tBodies[0] : (last.tagName === 'UL' ? last : null);
      const splittable = rows && rows.children.length > 1;
      const blocks = k.filter(e => !/^H[2-4]$/.test(e.tagName)).length;
      if (!splittable && blocks <= 1) break;      // one block taller than a page, and nothing left to split: leave it
      if (splittable) {
        if (!split || split.src !== last) {
          const copy = last.cloneNode(false);
          if (last.tagName === 'TABLE') { if (last.tHead) copy.appendChild(last.tHead.cloneNode(true));
                                         copy.appendChild(document.createElement('tbody')); }
          q.insertBefore(copy, front());
          split = {src: last, body: last.tagName === 'TABLE' ? copy.tBodies[0] : copy};
        }
        split.body.insertBefore(rows.lastElementChild, split.body.firstElementChild);
      } else {
        q.insertBefore(last, front());
        split = null;
      }
    }
    const k = flow(p);
    while (k.length > 1 && /^H[2-4]$/.test(k[k.length - 1].tagName)) q.insertBefore(k.pop(), front());
    queue.unshift(q);
  }
  document.querySelectorAll('section.page').forEach((p, i) => {
    const n = p.querySelector('.foot .num'); if (n) n.textContent = i + 1; });
})();
"""


def pdf(template: str, out: Path, landscape: bool = False, size: dict | None = None, paginate: bool = False,
        **context) -> Path:
    """Render `template` to a PDF in the installed Chrome. `paginate` splits sections longer than one A4 page
    (the report template) so every page keeps its margins and footer."""
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    page_html = html(template, **context)
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=True)
        page = browser.new_page()
        page.set_content(page_html, wait_until="load")
        page.emulate_media(media="print")
        page.evaluate(PRESS)   # press typesetting (scripts/typeset/press.js), before the paginator measures
        if paginate:
            page.evaluate(PAGINATE)
        page_html = page.content()
        out.with_suffix(".html").write_text(page_html)
        opts = size or {"format": "A4", "landscape": landscape}
        page.pdf(path=str(out), print_background=True, prefer_css_page_size=True,
                 margin={"top": "0", "bottom": "0", "left": "0", "right": "0"}, **opts)
        browser.close()
    from edzio.report.layout import check   # every printed document gets the layout check (overlap, margins)
    for i in [i for i in check(out) if i["kind"] in ("overlap", "edge", "past-margin", "dead-link")][:8]:
        print(f"  layout ✖ {out.name} p{i['page']} {i['kind']}: {i['text']}")
    return out
