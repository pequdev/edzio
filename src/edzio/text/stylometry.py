# src/edzio/text/stylometry.py: narrative stylometry of a shop's visible copy (BRO-201 extension): rates per
# 1,000 words of address, imperatives, promotion, reassurance, technical and emotional vocabulary, plus sentence and
# word length, exclamations and capitals. The same rules run offline on saved HTML or in the owner's Chrome
# (inpage_js returns numbers only). Profiles describe copy, never people. Language packs in locales/ (BRO-207);
# Burrows' Delta compares function-word habits between texts.
from __future__ import annotations

import json
import re
import statistics

from selectolax.parser import HTMLParser

from edzio.text.locales import domain, pack



def visible_text(html: str) -> str:
    tree = HTMLParser(html)
    for bad in tree.css("script, style, noscript, svg, template"):
        bad.decompose()
    return tree.body.text(separator="\n", strip=True) if tree.body else ""


def profile(text: str, lang: str = "pl", domains: tuple[str, ...] = ()) -> dict:
    """Rates per 1,000 words of the language pack's features, plus each domain pack's (locales/packs/), and sentence
    and word length, exclamations and capitals. A domain feature that shares a name with a language feature
    replaces it."""
    lp = pack(lang)
    words = lp.WORD.findall(text)
    n = max(len(words), 1)
    sents = [s for s in lp.SENT.split(text) if len(lp.WORD.findall(s)) >= 3]
    lens = [len(lp.WORD.findall(s)) for s in sents] or [0]
    low = text.lower()
    feats = {**lp.FEATURES, **{k: rx for d in domains for k, rx in domain(d).items()}}
    out = {k: round(len(re.findall(rx, low, flags=re.M)) * 1000 / n, 2) for k, rx in feats.items()}
    out.update({
        "words": len(words), "sentence_len": round(statistics.mean(lens), 2),
        "word_len": round(statistics.mean(len(w) for w in words), 2) if words else 0,
        "exclaim": round(text.count("!") * 1000 / n, 2),
        "caps": round(sum(1 for w in words if len(w) > 2 and w.isupper()) * 1000 / n, 2),
    })
    return out


def word_frequencies(text: str, vocabulary, lang: str = "pl") -> list[float]:
    """Relative frequency of each vocabulary word in the text (per word)."""
    words = [w.lower() for w in pack(lang).WORD.findall(text)]
    n = max(len(words), 1)
    counts = {}
    for w in words:
        counts[w] = counts.get(w, 0) + 1
    return [counts.get(v, 0) / n for v in vocabulary]


def delta(texts: dict[str, str], lang: str = "pl", vocabulary=None, top: int = 60) -> dict:
    """Burrows' Delta (Burrows 2002; ACHERON TKF_06): z-score each vocabulary word's relative frequency across the
    corpus, then the mean absolute z difference between every pair of texts. Low Delta = similar function-word habits.
    The vocabulary defaults to the language pack's function words, trimmed to the `top` most frequent in the corpus.
    Returns the vocabulary, a symmetric distance matrix and an average-linkage leaf order (scipy)."""
    import numpy as np
    from scipy.cluster.hierarchy import leaves_list, linkage
    from scipy.spatial.distance import squareform

    names = list(texts)
    if len(names) < 2:
        raise ValueError("Delta needs at least two texts")
    vocab = list(vocabulary or pack(lang).FUNCTION_WORDS)
    joined = " ".join(texts.values())
    corpus = dict(zip(vocab, word_frequencies(joined, vocab, lang)))
    vocab = [w for w in sorted(vocab, key=lambda w: -corpus[w]) if corpus[w] > 0][:top]
    m = np.array([word_frequencies(texts[k], vocab, lang) for k in names])
    sd = m.std(axis=0, ddof=0)
    keep = sd > 0
    z = (m[:, keep] - m[:, keep].mean(axis=0)) / sd[keep]
    k = len(names)
    d = np.zeros((k, k))
    for i in range(k):
        for j in range(i + 1, k):
            d[i, j] = d[j, i] = float(np.abs(z[i] - z[j]).mean()) if z.shape[1] else 0.0
    order = [names[i] for i in leaves_list(linkage(squareform(d, checks=False), "average"))] if k > 2 else names
    return {"vocabulary": [w for w, kept in zip(vocab, keep) if kept], "names": names,
            "matrix": [[round(float(x), 4) for x in row] for row in d], "order": order}


def nearest(result: dict) -> dict:
    """Each text's nearest neighbour by Delta."""
    names, m = result["names"], result["matrix"]
    return {a: min(((b, m[i][j]) for j, b in enumerate(names) if j != i), key=lambda x: x[1]) for i, a in enumerate(names)}


def inpage_js(lang: str = "pl") -> str:
    """One awaitable line for javascript_tool: returns the profile of the page's visible text as JSON."""
    ub = r"(?:(?<![\p{L}\d])(?=[\p{L}\d])|(?<=[\p{L}\d])(?![\p{L}\d]))"   # Unicode \b (JS \b is ASCII-only)
    feats = json.dumps({k: v.replace(r"\b", ub).replace(r"\w", r"[\p{L}\d]") for k, v in pack(lang).FEATURES.items()},
                       ensure_ascii=False)
    return ("(()=>{const F=" + feats + ";const t=document.body.innerText;const low=t.toLowerCase();"
            "const W=t.match(/[A-Za-zÀ-žąćęłńóśźżĄĆĘŁŃÓŚŹŻ]+/g)||[];const n=Math.max(W.length,1);"
            "const S=t.split(/[.!?…]+\\s+|\\n+/).map(s=>(s.match(/[A-Za-zÀ-žąćęłńóśźżĄĆĘŁŃÓŚŹŻ]+/g)||[]).length).filter(x=>x>=3);"
            "const o={};for(const[k,r] of Object.entries(F)){o[k]=+((low.match(new RegExp(r,'gu'))||[]).length*1000/n).toFixed(2)}"
            "o.words=W.length;o.sentence_len=+(S.reduce((a,b)=>a+b,0)/Math.max(S.length,1)).toFixed(2);"
            "o.word_len=+(W.reduce((a,w)=>a+w.length,0)/n).toFixed(2);o.exclaim=+((t.match(/!/g)||[]).length*1000/n).toFixed(2);"
            "o.caps=+(W.filter(w=>w.length>2&&w===w.toUpperCase()&&w!==w.toLowerCase()).length*1000/n).toFixed(2);"
            "return JSON.stringify({u:location.pathname.slice(0,40),...o})})()")


def zscores(profiles: dict[str, dict], keys: list[str]) -> dict[str, dict[str, float]]:
    """Each text's z-score per feature against the group mean (population standard deviation), at 3 decimals, so
    one rounding to 1 decimal gives the published figure. A feature with no spread scores 0 for every text."""
    out = {name: {} for name in profiles}
    for k in keys:
        vals = [profiles[n][k] for n in profiles]
        mean, sd = statistics.fmean(vals), statistics.pstdev(vals)
        for n in profiles:
            out[n][k] = round((profiles[n][k] - mean) / sd, 3) if sd else 0.0
    return out
