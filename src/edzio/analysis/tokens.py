# src/edzio/analysis/tokens.py: observed design tokens across brands (BRO-218). From the styles a page
# computes (capture/js/styles.js): the token architecture a surface exposes, its palette, type families and radii,
# and how two surfaces relate. Relations follow ACHERON § 7.3.1: a value both use is a constructive edge (shared);
# a value close to one the other uses is only "similar" (ΔE*76 < 5), never called the same token; low similarity
# is "distinct", never drift or a fork, because an outside view cannot see intent (§ 7.3.2).
from __future__ import annotations

import math
import re
from collections import Counter

NUM = r"[-+]?\d*\.?\d+"
RGB = re.compile(rf"rgba?\(\s*({NUM})[ ,]+({NUM})[ ,]+({NUM})(?:[ ,/]+({NUM}))?\s*\)")
LAB = re.compile(rf"lab\(\s*({NUM})%?\s+({NUM})\s+({NUM})(?:\s*/\s*({NUM}))?\s*\)")
HEX = re.compile(r"^#([0-9a-f]{3}|[0-9a-f]{6}|[0-9a-f]{8})$", re.I)
SIMILAR = 5.0


def _lab_to_rgb(L, a, b):
    fy = (L + 16) / 116
    fx, fz = fy + a / 500, fy - b / 200
    e, k = 216 / 24389, 24389 / 27
    xr = fx ** 3 if fx ** 3 > e else (116 * fx - 16) / k
    yr = fy ** 3 if L > k * e else L / k
    zr = fz ** 3 if fz ** 3 > e else (116 * fz - 16) / k
    x, y, z = xr * 0.96422, yr, zr * 0.82521                       # D50 (CSS lab)
    # Bradford D50 → D65, then XYZ → linear sRGB
    X = 0.9555766 * x - 0.0230393 * y + 0.0631636 * z
    Y = -0.0282895 * x + 1.0099416 * y + 0.0210077 * z
    Z = 0.0122982 * x - 0.0204830 * y + 1.3299098 * z
    lin = (3.2404542 * X - 1.5371385 * Y - 0.4985314 * Z, -0.9692660 * X + 1.8760108 * Y + 0.0415560 * Z,
           0.0556434 * X - 0.2040259 * Y + 1.0572252 * Z)
    gamma = [12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055 for c in lin]
    return tuple(max(0, min(255, round(c * 255))) for c in gamma)


def to_hex(value: str) -> str | None:
    """A CSS colour as #rrggbb; None for fully transparent or unparseable values."""
    v = value.strip().lower()
    if m := HEX.match(v):
        h = m.group(1)
        if len(h) == 3:
            h = "".join(c * 2 for c in h)
        if len(h) == 8:
            if h[6:] == "00":
                return None
            h = h[:6]
        return f"#{h}"
    if m := RGB.match(v):
        r, g, b, a = m.groups()
        if a is not None and float(a) == 0:
            return None
        return "#" + "".join(f"{round(float(c)):02x}" for c in (r, g, b))
    if m := LAB.match(v):
        L, a, b, alpha = m.groups()
        if alpha is not None and float(alpha) == 0:
            return None
        return "#" + "".join(f"{c:02x}" for c in _lab_to_rgb(float(L), float(a), float(b)))
    return None


def _lab(hex_: str):
    r, g, b = (int(hex_[i:i + 2], 16) / 255 for i in (1, 3, 5))
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in (r, g, b)]
    x = (0.4124 * lin[0] + 0.3576 * lin[1] + 0.1805 * lin[2]) / 0.95047
    y = 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]
    z = (0.0193 * lin[0] + 0.1192 * lin[1] + 0.9505 * lin[2]) / 1.08883
    f = [t ** (1 / 3) if t > 216 / 24389 else (24389 / 27 * t + 16) / 116 for t in (x, y, z)]
    return 116 * f[1] - 16, 500 * (f[0] - f[1]), 200 * (f[1] - f[2])


def delta_e(a: str, b: str) -> float:
    return math.dist(_lab(a), _lab(b))


def family(value: str) -> str:
    """The first font family, lower case, without quotes, hashes or 'regular/variable' suffixes, so that
    'Zalando Sans Regular' and '__ZalandoSansVariable_c1d8f2' both read 'zalandosans'."""
    first = value.split(",")[0].strip().strip("\"'").lower()
    first = re.sub(r"^_+|_[0-9a-f]{6}$", "", first)
    first = re.sub(r"\b(regular|variable|wide|fallback)\b|variable$", "", first)
    return re.sub(r"[\s_-]+", "", first) or "unknown"


def architecture(styles: dict) -> dict:
    """What a surface exposes as tokens: the custom properties at the root and their naming scheme."""
    custom = styles.get("custom", {})
    prefixes = Counter(k[2:].split("-")[0] for k in custom)
    semantic = any(k.startswith("--color-text-") for k in custom) and any(k.startswith("--color-background-") for k in custom)
    if prefixes.get("tw", 0) >= 10:
        scheme = "utility"
    elif semantic:
        scheme = "semantic"
    elif len(custom) < 10:
        scheme = "none-exposed"
    else:
        scheme = "custom"
    return {"custom": len(custom), "scheme": scheme, "prefixes": dict(prefixes.most_common(8)),
            "deprecated": sum("deprecated" in k for k in custom),
            "component": sum(k.startswith("--component-") for k in custom)}


def palette(styles: dict, top: int = 12) -> list[str]:
    """The most used colours (text, background, border) plus every colour token, as #rrggbb."""
    used = Counter()
    for key in ("color", "background-color", "border-top-color"):
        for v, n in styles.get("counts", {}).get(key, {}).items():
            if h := to_hex(v):
                used[h] += n
    out = [h for h, _ in used.most_common(top)]
    for k, v in styles.get("custom", {}).items():
        if "color" in k and (h := to_hex(v)) and h not in out:
            out.append(h)
    return out


def fonts(styles: dict) -> list[str]:
    fam = Counter()
    for v, n in styles.get("counts", {}).get("font-family", {}).items():
        fam[family(v)] += n
    return [f for f, _ in fam.most_common(3)]


def radii(styles: dict) -> list[str]:
    return [v for v, _ in Counter(styles.get("counts", {}).get("border-top-left-radius", {})).most_common(5)]


def relate(a: list[str], b: list[str]) -> dict:
    """Colour relations between two palettes: shared (exact), similar (ΔE < 5, not exact) and distinct (in a only)."""
    sb = set(b)
    shared = [c for c in a if c in sb]
    similar = [[c, min(b, key=lambda d: delta_e(c, d))] for c in a if c not in sb and b
               and min(delta_e(c, d) for d in b) < SIMILAR]
    distinct = [c for c in a if c not in sb and all(delta_e(c, d) >= SIMILAR for d in b)]
    return {"shared": shared, "similar": similar, "distinct": distinct,
            "jaccard": round(len(set(a) & sb) / len(set(a) | sb), 3) if a or b else 0.0}
