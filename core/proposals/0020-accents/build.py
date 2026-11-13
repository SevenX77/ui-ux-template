# Derives the accent values of proposal 0020 (docs/decisions/0020-prism-aurora-accent-colours.md)
# from variants.json and the production surfaces in core/tokens/themes.json.
# Proposal only: core/build.py and the template builds do not read this folder.
#   python3 -I core/proposals/0020-accents/build.py          write accents.css, values.json, values.md
#   python3 -I core/proposals/0020-accents/build.py --check  fail if those files are stale
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).parent
CORE = HERE.parents[1]
SPEC = json.loads((HERE / "variants.json").read_text(encoding="utf-8"))
THEMES = {t["id"]: t for t in json.loads((CORE / "tokens" / "themes.json").read_text(encoding="utf-8"))["themes"]}


# ---------- colour arithmetic: sRGB, WCAG 2 contrast, OKLCH (Ottosson 2020) ----------
def _lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _gam(c):
    return 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055


def rgb(hx):
    hx = hx.lstrip("#")
    if len(hx) == 3:
        hx = "".join(x * 2 for x in hx)
    return [int(hx[i:i + 2], 16) / 255 for i in (0, 2, 4)]


def hexa(c):
    return "#" + "".join("%02x" % max(0, min(255, round(x * 255))) for x in c)


def luminance(hx):
    r, g, b = (_lin(x) for x in rgb(hx))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def _oklch_lin(L, C, h):
    a, b = C * math.cos(math.radians(h)), C * math.sin(math.radians(h))
    l, m, s = ((L + 0.3963377774 * a + 0.2158037573 * b) ** 3,
               (L - 0.1055613458 * a - 0.0638541728 * b) ** 3,
               (L - 0.0894841775 * a - 1.2914855480 * b) ** 3)
    return (4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
            -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
            -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s)


def oklch(hx):
    r, g, b = (_lin(x) for x in rgb(hx))
    l, m, s = (math.copysign(abs(v) ** (1 / 3), v) for v in (
        0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b,
        0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b,
        0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b))
    L = 0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s
    a = 1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s
    b2 = 0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s
    return L, math.hypot(a, b2), math.degrees(math.atan2(b2, a)) % 360


def _inside(c, eps=1e-4):
    return all(-eps <= x <= 1 + eps for x in c)


def from_oklch(L, C, h):
    """The colour at lightness L and hue h with chroma C, or the most chroma sRGB allows below C."""
    if not _inside(_oklch_lin(L, C, h)):
        lo, hi = 0.0, C
        for _ in range(40):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if _inside(_oklch_lin(L, mid, h)) else (lo, mid)
        C = lo
    return hexa(_gam(min(1, max(0, x))) for x in _oklch_lin(L, C, h))


def peak(h):
    """The most saturated sRGB colour of hue h (its cusp)."""
    best = (0, "")
    for i in range(300, 1000):
        hx = from_oklch(i / 1000, 0.4, h)
        c = oklch(hx)[1]
        if c > best[0]:
            best = (c, hx)
    return best[1]


def at_luminance(h, Y, cmax):
    """The colour of hue h, chroma up to cmax, whose WCAG relative luminance is Y."""
    lo, hi = 0.2, 0.99
    for _ in range(50):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if luminance(from_oklch(mid, cmax, h)) < Y else (lo, mid)
    return from_oklch((lo + hi) / 2, cmax, h)


def mix(a, b, t):
    """color-mix(in srgb, a t, b)."""
    return hexa(x * t + y * (1 - t) for x, y in zip(rgb(a), rgb(b)))


# ---------- derivation ----------
def signal_for(variant, accent, p):
    h = accent["hue"]
    if variant["method"] == "equal-lightness":
        return from_oklch(p["L"], p["cmax"], h)
    if variant["method"] == "equal-luminance":
        return at_luminance(h, p["Y"], p["cmax"])
    if variant["method"] == "peak-chroma":
        return peak(h)
    raise SystemExit("variants.json: unknown method %r" % variant["method"])


def on_for(signal, p):
    options = p["on"] if isinstance(p["on"], list) else [p["on"]]
    return max(options, key=lambda fg: contrast(signal, fg))


def ink_for(signal, theme):
    """The accent as text or a thin line: the signal itself when it reads on every text surface,
    otherwise the same hue moved toward the theme's ink until it does."""
    need, text = SPEC["thresholds"]["ink"], [theme["tokens"][s] for s in SPEC["surfaces"]["text"]]
    ok = lambda hx: min(contrast(hx, s) for s in text) >= need
    if ok(signal):
        return signal
    L, C, h = oklch(signal)
    step = -0.005 if theme["mode"] == "light" else 0.005
    while 0 < L < 1:
        L += step
        hx = from_oklch(L, max(C, 0.3), h)
        if ok(hx):
            return hx
    raise SystemExit("no readable ink for %s in %s" % (signal, theme["id"]))


def is_cobalt(theme_id, hx):
    rule = SPEC["cobalt"]
    L, _, h = oklch(hx)
    return theme_id in rule["themes"] and rule["hue"][0] <= h <= rule["hue"][1] and L < rule["maxL"]


def near_bad(theme, hx):
    rule = SPEC["collide"]
    _, cb, hb = oklch(theme["tokens"][rule["token"]])
    _, c, h = oklch(hx)
    d = abs((h - hb + 180) % 360 - 180)
    return cb >= rule["minChroma"] and c >= rule["minChroma"] and d <= rule["maxHueDistance"]


def derive():
    th, out = SPEC["thresholds"], []
    for v in SPEC["variants"]:
        accents = []
        for a in v["accents"]:
            row = {"id": a["id"], "name": a["name"], "hue": a["hue"]}
            for tid in SPEC["themes"]:
                theme, p = THEMES[tid], v["params"][tid]
                sig = signal_for(v, a, p)
                on = on_for(sig, p)
                ink = ink_for(sig, theme)
                mark = mix(sig, theme["tokens"]["app"], p["mark"])
                L, C, h = oklch(sig)
                ratios = {
                    "on": contrast(sig, on),
                    "fill": min(contrast(sig, theme["tokens"][s]) for s in SPEC["surfaces"]["fill"]),
                    "ink": min(contrast(ink, theme["tokens"][s]) for s in SPEC["surfaces"]["text"]),
                    "mark": contrast(mark, theme["tokens"]["ink"]),
                }
                row[tid] = {
                    "tokens": {"signal": sig, "on-signal": on, "signal-ink": ink, "mark": mark},
                    "oklch": [round(L, 3), round(C, 3), round(h, 1)],
                    "contrast": {k: round(r, 2) for k, r in ratios.items()},
                    "pass": {k: r >= th[k] for k, r in ratios.items()},
                    "cobalt": is_cobalt(tid, sig),
                    "nearBad": near_bad(theme, sig),
                }
            accents.append(row)
        out.append({"id": v["id"], "name": v["name"], "character": v["character"], "method": v["method"],
                    "default": v["default"], "wash": {t: v["params"][t]["wash"] for t in SPEC["themes"]},
                    "accents": accents})
    return out


def css(values):
    lines = ["/* Generated by core/proposals/0020-accents/build.py from variants.json. Proposal only; do not edit. */"]
    for v in values:
        for tid in SPEC["themes"]:
            lines.append("[data-variant=%s][data-scheme=%s]{--wash:%s}" % (v["id"], tid, v["wash"][tid]))
            for a in v["accents"]:
                tokens = ";".join("--%s:%s" % kv for kv in a[tid]["tokens"].items())
                lines.append("[data-variant=%s][data-scheme=%s][data-accent=%s]{%s}" % (v["id"], tid, a["id"], tokens))
    return "\n".join(lines) + "\n"


def markdown(values):
    th = SPEC["thresholds"]
    md = ["<!-- Generated by core/proposals/0020-accents/build.py from variants.json. Do not edit. -->",
          "Columns per theme: `signal` (fill), `on-signal` (text on the fill) with its contrast, the lowest contrast of the fill",
          "against the theme's ground, app, card, sunk and raise surfaces, `signal-ink` (accent as text or line) with its lowest",
          "contrast against app and card, and `mark` with the theme's ink on it. Thresholds: on %.1f, fill %.1f, ink %.1f, mark %.1f;"
          % (th["on"], th["fill"], th["ink"], th["mark"]),
          "a value below its threshold is marked ✗. `near bad` marks an accent within %d° of OKLCH hue of the theme's `bad` colour."
          % SPEC["collide"]["maxHueDistance"]]
    for v in values:
        md += ["", "### %s %s (`%s`), default `%s`" % (v["name"]["zh"], v["name"]["en"], v["id"], v["default"]), "",
               "| Accent | Theme | signal | OKLCH L C h | on-signal | on | fill | signal-ink | ink | mark | ink on mark | near bad |",
               "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
        for a in v["accents"]:
            for tid in SPEC["themes"]:
                r = a[tid]
                t, c, ok = r["tokens"], r["contrast"], r["pass"]
                f = lambda k: "%.2f%s" % (c[k], "" if ok[k] else " ✗")
                md.append("| %s %s `%s` | %s | `%s` | %.2f %.3f %.0f | `%s` | %s | %s | `%s` | %s | `%s` | %s | %s |" % (
                    a["name"]["zh"], a["name"]["en"], a["id"], tid, t["signal"], *r["oklch"], t["on-signal"], f("on"),
                    f("fill"), t["signal-ink"], f("ink"), t["mark"], f("mark"), "yes" if r["nearBad"] else ""))
    return "\n".join(md) + "\n"


def outputs():
    values = derive()
    return {"accents.css": css(values),
            "values.json": json.dumps(values, ensure_ascii=False, indent=1) + "\n",
            "values.md": markdown(values)}


if __name__ == "__main__":
    out = outputs()
    if "--check" in sys.argv:
        stale = [n for n, v in out.items() if not (HERE / n).exists() or (HERE / n).read_text(encoding="utf-8") != v]
        if stale:
            sys.exit("proposal 0020 outputs are stale: %s. Run python3 -I core/proposals/0020-accents/build.py." % ", ".join(stale))
        print("proposal 0020 outputs are current")
    else:
        for n, v in out.items():
            (HERE / n).write_text(v, encoding="utf-8")
        cobalt = [(v["id"], a["id"], t) for v in json.loads(out["values.json"]) for a in v["accents"] for t in SPEC["themes"] if a[t]["cobalt"]]
        near = [(v["id"], a["id"], t) for v in json.loads(out["values.json"]) for a in v["accents"] for t in SPEC["themes"] if a[t]["nearBad"]]
        print("wrote", ", ".join(out), "| cobalt flags:", cobalt or "none", "| near bad:", near or "none")
