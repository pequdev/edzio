# src/edzio/report/style.py: one look for documents, charts and diagrams. Fonts, weights, tracking, case, colours and
# rules come from the tokens file (edzio.paths.TOKENS: the host's, or the bundled pequ.dev look). What only paper
# needs, the pt size and the leading of each part per format, is in formats.json, each part mapped to a variant of the
# host's type scale. A host file without the newer groups is filled from the bundled one.
from __future__ import annotations

import json
import re
from pathlib import Path

from edzio.paths import TOKENS

HERE = Path(__file__).parent
BUNDLED = HERE / "tokens.json"
FORMATS = json.loads((HERE / "formats.json").read_text())


def _merge(base: dict, over: dict) -> dict:
    return {**base, **{k: _merge(base[k], v) if isinstance(v, dict) and isinstance(base.get(k), dict) else v
                       for k, v in over.items()}}


def raw() -> dict:
    return _merge(json.loads(BUNDLED.read_text()), json.loads(TOKENS.read_text()))


def _rgb(color: str) -> tuple[int, int, int]:
    if color.startswith("#"):
        h = color[1:] if len(color) == 7 else "".join(c * 2 for c in color[1:])
        return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    return tuple(int(float(x)) for x in re.findall(r"[\d.]+", color)[:3])


def hexed(color: str) -> str:
    return "#%02x%02x%02x" % _rgb(color)


def mix(a: str, b: str, share: float) -> str:
    """`share` of a, the rest of b."""
    return "#%02x%02x%02x" % tuple(round(x * share + y * (1 - share)) for x, y in zip(_rgb(a), _rgb(b)))


def _tracking(v: dict) -> str:
    s = v["letterSpacing"]   # rem → em, so it scales with the print size
    return f"{float(s[:-3]) / float(v['size'][:-3]):.4f}em" if s.endswith("rem") else s


def css(role: dict, tokens: dict) -> str:
    """CSS declarations of one part: its variant's font, weight, tracking and case at the part's own size."""
    v = tokens["typography"][role["variant"]]
    lead = role.get("lineHeight") or v.get("lineHeight")
    out = [f"font-family: {', '.join(tokens['fontStack'][v['family']])}", f"font-size: {role['size']}",
           f"font-weight: {v['weight']}", f"letter-spacing: {_tracking(v)}", f"text-transform: {v.get('transform', 'none')}"]
    if lead and not role.get("inline"):
        out.append(f"line-height: {lead}")
    return "; ".join(out) + ";"


def template(name: str, passed: dict | None = None) -> dict:
    """The `tokens` a template reads. `passed` (a caller's colours and font stacks) wins over the file."""
    t = raw()
    t["color"] = {**t["color"], **(passed or {}).get("color", {})}
    for key, group in (("sans", "sansSerif"), ("serif", "serif")):
        if (passed or {}).get(key):
            t["fontStack"][group] = [passed[key]]
    c = {**t["color"], **t["chart"]}
    return {"color": t["color"], "sans": ", ".join(t["fontStack"]["sansSerif"]), "serif": ", ".join(t["fontStack"]["serif"]),
            "hyphen": t["hyphen"], "rule": t["rule"], "grey": c["muted"], "line": c["grid"],
            "light": t["typography"]["h4"]["weight"],
            "type": {k: css(r, t) for k, r in FORMATS.get(name.rsplit(".", 1)[0], {}).items()}}


# --- charts -----------------------------------------------------------------------------------------------------------
_T = raw()
INK, FOCUS, HIGHLIGHT, WHITE = (hexed(_T["color"][k]) for k in ("black", "primary", "secondary", "white"))
MUTED, CONTEXT, GRID, SOFT = (hexed(_T["chart"][k]) for k in ("muted", "context", "grid", "soft"))
# the lanes of a roadmap; `on` gives the label colour that reads on each
LANES = {"research_ops": MUTED, "fix_now": FOCUS, "validate_first": HIGHLIGHT, "experiment": INK, "park": GRID}


def on(color: str) -> str:
    """Ink or white, whichever has the higher WCAG contrast on `color`."""
    def lum(c):
        x = [v / 255 for v in _rgb(c)]
        r, g, b = (v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in x)
        return 0.2126 * r + 0.7152 * g + 0.0722 * b
    bg = lum(color)
    ratio = lambda c: (max(bg, lum(c)) + 0.05) / (min(bg, lum(c)) + 0.05)  # noqa: E731
    return max((INK, WHITE), key=ratio)


def charts(**extra) -> None:
    """Set matplotlib to the site's look; `extra` are rcParams of one study (a base size, a dpi)."""
    import matplotlib.pyplot as plt
    from cycler import cycler   # DejaVu Sans comes with matplotlib and draws the glyphs the site's fonts lack (▪)
    fonts = [f.strip("'\"") for f in _T["fontStack"]["sansSerif"]]
    plt.rcParams.update({"font.family": [*fonts, "DejaVu Sans"], "text.color": INK, "axes.labelcolor": MUTED,
                         "axes.titlecolor": INK, "axes.titleweight": _T["typography"]["h6"]["weight"], "axes.titlelocation": "left",
                         "figure.titleweight": _T["typography"]["h6"]["weight"], "axes.edgecolor": GRID, "xtick.color": MUTED,
                         "ytick.color": INK, "grid.color": GRID, "hatch.color": CONTEXT, "hatch.linewidth": 0.6,
                         "axes.prop_cycle": cycler(color=[FOCUS, INK, CONTEXT, HIGHLIGHT, MUTED]), **extra})


def sequential():
    """White-pink to dark pink: more is darker."""
    from matplotlib.colors import LinearSegmentedColormap
    return LinearSegmentedColormap.from_list("edzio-seq", [mix(FOCUS, WHITE, .1), mix(FOCUS, WHITE, .45), FOCUS, mix(FOCUS, INK, .5)])


def diverging():
    """Ink below, white at the middle, pink above."""
    from matplotlib.colors import LinearSegmentedColormap
    return LinearSegmentedColormap.from_list("edzio-div", [INK, mix(INK, WHITE, .45), WHITE, mix(FOCUS, WHITE, .5), FOCUS])


# --- diagrams ---------------------------------------------------------------------------------------------------------
# A site may outline a label's text so a line can't run through it. A PDF then draws the text twice, once as the outline and
# once as the fill, and a reader of its text gets "ttooddaayy". In print the label's own box covers the line instead.
PRINT_LABELS = " .edgeLabel text { stroke: none; } .edgeLabel rect, .edgeLabel .label rect { opacity: 1 !important; fill: {white} !important; }"


def mermaid() -> dict:
    """Mermaid's settings: the site's own diagram theme (tokens `diagram`)."""
    d, font = _T["diagram"], ", ".join(_T["fontStack"]["sansSerif"])
    color = {k: hexed(v) for k, v in _T["color"].items()}
    css_ = d["css"]
    for k, v in color.items():
        css_ = css_.replace("{" + k + "}", v)
    return {"startOnLoad": False, "securityLevel": "strict", "theme": "base", "fontFamily": font, "flowchart": d["flowchart"],
            "themeVariables": {"fontFamily": font, "fontSize": d["fontSize"], **{k: color[v] for k, v in d["colors"].items()}},
            "themeCSS": css_ + PRINT_LABELS.replace("{white}", color["white"])}
