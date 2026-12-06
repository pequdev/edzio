# src/edzio/text/patterns.py: design-pattern detection (BRO-203) from patterns.json, on saved HTML
# (Python) or in the owner's Chrome (the same rules compiled into one in-page JavaScript line by inpage_js()).
from __future__ import annotations

import json
import re
from pathlib import Path

from selectolax.parser import HTMLParser

RULES = json.loads((Path(__file__).resolve().parent / "patterns.json").read_text())["patterns"]


def detect_html(html: str) -> dict:
    tree = HTMLParser(html)
    for bad in tree.css("script, style, noscript"):
        bad.decompose()
    text = tree.body.text(separator=" ", strip=True) if tree.body else ""
    out = {}
    for r in RULES:
        hit = bool(r.get("text") and re.search(r["text"], text, re.I))
        if not hit and r.get("sel"):
            try:
                hit = tree.css_first(r["sel"]) is not None
            except ValueError:
                hit = False
        out[r["id"]] = int(hit)
    return out


def inpage_js(extra: str = "") -> str:
    """One line for javascript_tool: returns 'ids-present|ids-absent' plus extra digest (e.g. axe)."""
    rules = json.dumps([[r["id"], r.get("text", ""), r.get("sel", "")] for r in RULES], ensure_ascii=False)
    return ("await (async()=>{const R=" + rules + ";const t=document.body.innerText;const on=[],off=[];for(const [i,x,s] of R)"
            "{let h=x&&new RegExp(x,'i').test(t);if(!h&&s){try{h=!!document.querySelector(s)}catch(e){}}(h?on:off).push(i)}"
            "let a='';" + extra + "return JSON.stringify({u:location.pathname.slice(0,50),on:on.join(','),off:off.join(','),a})})()")


AXE_JS = ("try{if(!window.axe){await new Promise((ok,no)=>{const s=document.createElement('script');"
          "s.src='https://cdnjs.cloudflare.com/ajax/libs/axe-core/4.10.2/axe.min.js';s.onload=ok;s.onerror=no;"
          "document.head.appendChild(s)})}const r=await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa',"
          "'wcag21a','wcag21aa','wcag22aa','best-practice']}});a=r.violations.map(v=>v.id+':'+v.impact[0]+v.nodes.length)"
          ".join(' ')}catch(e){a='axe-error '+String(e).slice(0,60)}")
