# Derives the accent values of proposal 0020 (docs/decisions/0020-prism-aurora-accent-colours.md), round 3,
# from variants.json and the colours and surfaces the Prism and Aurora themes carry in core/tokens/themes.json.
# Proposal only: core/build.py and the template builds do not read this folder.
#   python3 -I core/proposals/0020-accents/build.py          write accents.css, values.json, values.md
#   python3 -I core/proposals/0020-accents/build.py --check  fail if those files are stale
import json
import math
import re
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


def mix(a, b, t):
    """color-mix(in srgb, a t, b)."""
    return hexa(x * t + y * (1 - t) for x, y in zip(rgb(a), rgb(b)))


# ---------- the theme's own colours ----------
def swatch_stops(theme):
    return re.findall(r"#[0-9a-fA-F]{6}", theme["swatch"])


def source(theme, ref):
    """A colour the theme carries: a token name such as c1, or the stops of its swatch."""
    return swatch_stops(theme) if ref == "swatch" else theme["tokens"][ref]


def shift(hx, dL):
    """The same colour with OKLCH lightness moved by dL; chroma and hue stay unless sRGB forbids."""
    L, C, h = oklch(hx)
    return from_oklch(L + dL, C, h)


def nearest(hx, ok):
    """The smallest lightness change of hx that satisfies ok, as (colour, change)."""
    a = SPEC["adjust"]
    for i in range(int(round(a["maxShift"] / a["step"])) + 1):
        for d in ((0.0,) if i == 0 else (-i * a["step"], i * a["step"])):
            x = shift(hx, d) if d else hx
            if ok(x):
                return x, round(d, 3)
    return None, None


def samples(stops):
    """Colours along a CSS gradient of legacy sRGB colours, which browsers interpolate in gamma-encoded sRGB."""
    n, out = SPEC["adjust"]["gradientSamples"], []
    for i in range(n):
        t = i / (n - 1) * (len(stops) - 1)
        k = min(int(t), len(stops) - 2)
        out.append(mix(stops[k + 1], stops[k], t - k))
    return out


# ---------- checks ----------
def fill_ratio(hx, theme):
    return min(contrast(hx, theme["tokens"][s]) for s in SPEC["surfaces"]["fill"])


def ink_ratio(hx, theme):
    return min(contrast(hx, theme["tokens"][s]) for s in SPEC["surfaces"]["text"])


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


# ---------- derivation ----------
def fit(originals, theme):
    """Fit fill colours and the text on them: every colour moves only in lightness, by the least that passes,
    and the theme text colour needing the smaller largest move wins (ties go to the first listed).
    A gradient also has to pass between its stops, where sRGB mixing can darken it; if it does not,
    the stops are fitted again against a text contrast raised in steps of 0.05 until the whole span passes."""
    th, best = SPEC["thresholds"], None
    for name in SPEC["adjust"]["textColours"][theme["id"]]:
        tc = theme["tokens"][name]
        moved = None
        for extra in [i * 0.05 for i in range(21)]:
            ok = lambda x: (contrast(x, tc) >= th["on"] + extra and fill_ratio(x, theme) >= th["fill"]
                            and not is_cobalt(theme["id"], x))
            moved = [nearest(o, ok) for o in originals]
            if any(x is None for x, _ in moved):
                moved = None
                break
            span = samples([x for x, _ in moved]) if len(moved) > 1 else [moved[0][0]]
            if all(contrast(x, tc) >= th["on"] and fill_ratio(x, theme) >= th["fill"] for x in span):
                break
        else:
            moved = None
        if moved is None:
            continue
        cost = max(abs(d) for _, d in moved)
        if best is None or cost < best[0]:
            best = (cost, name, tc, moved)
    if best is None:
        raise SystemExit("no fit for %s on %s" % (originals, theme["id"]))
    return best[1], best[2], [x for x, _ in best[3]], [d for _, d in best[3]]


def derive_option(v, a, tid):
    theme, th = THEMES[tid], SPEC["thresholds"]
    if v["kind"] == "solid":
        originals, refs = [source(theme, a["source"])], [a["source"]]
    else:
        refs = ["swatch"] * 3 if a["stops"] == "swatch" else a["stops"]
        originals = source(theme, "swatch") if a["stops"] == "swatch" else [source(theme, r) for r in a["stops"]]
    text_name, text, fitted, shifts = fit(originals, theme)
    line = originals[0]
    ink, ink_shift = nearest(line, lambda x: ink_ratio(x, theme) >= th["ink"])
    mark = mix(line, theme["tokens"]["app"], SPEC["adjust"]["markMix"])
    fill = fitted[0] if len(fitted) == 1 else "linear-gradient(%s,%s)" % (v["angle"], ",".join(fitted))
    span = samples(fitted) if len(fitted) > 1 else fitted
    ratios = {"on": min(contrast(x, text) for x in span), "fill": min(fill_ratio(x, theme) for x in span),
              "ink": ink_ratio(ink, theme), "mark": contrast(mark, theme["tokens"]["ink"])}
    return {
        "tokens": {"signal": fitted[0], "signal-fill": fill, "on-signal": text, "signal-ink": ink, "mark": mark},
        "sources": refs if a.get("stops") != "swatch" else ["swatch"],
        "original": originals, "fitted": fitted, "shift": shifts, "text": text_name,
        "chroma": [[round(oklch(o)[1], 3), round(oklch(f)[1], 3)] for o, f in zip(originals, fitted)],
        "ink": {"original": line, "value": ink, "shift": ink_shift},
        "contrast": {k: round(r, 2) for k, r in ratios.items()},
        "pass": {k: r >= th[k] for k, r in ratios.items()},
        "cobalt": any(is_cobalt(tid, x) for x in fitted),
        "nearBad": any(near_bad(theme, x) for x in fitted),
    }


def derive():
    variants = []
    for v in SPEC["variants"]:
        accents = [dict({"id": a["id"], "name": a["name"]}, **{tid: derive_option(v, a, tid) for tid in SPEC["themes"]})
                   for a in v["accents"]]
        variants.append({"id": v["id"], "name": v["name"], "character": v["character"], "kind": v["kind"],
                         "default": v["default"], "accents": accents})
    themes = {tid: {"swatch": THEMES[tid]["swatch"], "name": THEMES[tid]["name"],
                    "colours": {k: THEMES[tid]["tokens"][k] for k in ("c1", "c2", "c3", "c4", "c5", "bad")}}
              for tid in SPEC["themes"]}
    return {"round": SPEC["round"], "recommended": SPEC["recommended"], "excluded": SPEC["excluded"],
            "themes": themes, "variants": variants}


def css(data):
    lines = ["/* Generated by core/proposals/0020-accents/build.py from variants.json and core/tokens/themes.json. Proposal only; do not edit. */"]
    for v in data["variants"]:
        for tid in SPEC["themes"]:
            for a in v["accents"]:
                tokens = ";".join("--%s:%s" % kv for kv in a[tid]["tokens"].items())
                lines.append("[data-variant=%s][data-scheme=%s][data-accent=%s]{%s}" % (v["id"], tid, a["id"], tokens))
    return "\n".join(lines) + "\n"


def markdown(data):
    th = SPEC["thresholds"]
    md = ["<!-- Generated by core/proposals/0020-accents/build.py from variants.json and core/tokens/themes.json. Do not edit. -->",
          "Columns per theme: the theme's own colour(s); the fitted fill colour(s) and the OKLCH lightness change (0 = unchanged);",
          "the text colour on the fill (the theme token it comes from) and its lowest contrast along the fill; the fill's lowest",
          "contrast against ground, app, card, sunk and raise; `signal-ink` (link text and focus line) with its lightness change",
          "and lowest contrast against app and card; `mark` and the theme's ink on it. Thresholds: on %.1f, fill %.1f, ink %.1f,"
          " mark %.1f; a miss is marked ✗." % (th["on"], th["fill"], th["ink"], th["mark"])]
    for v in data["variants"]:
        md += ["", "### %s %s (`%s`), default `%s`" % (v["name"]["zh"], v["name"]["en"], v["id"], v["default"]), "",
               "| Option | Theme | theme colour | fitted fill | ΔL | text | on | fill | signal-ink (ΔL) | ink | mark | ink on mark | near bad |",
               "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
        for a in v["accents"]:
            for tid in SPEC["themes"]:
                r, n = a[tid], a["name"][tid]
                c, ok = r["contrast"], r["pass"]
                f = lambda k: "%.2f%s" % (c[k], "" if ok[k] else " ✗")
                col = lambda xs: " → ".join("`%s`" % x for x in xs)
                md.append("| %s %s `%s` | %s | %s | %s | %s | `%s` %s | %s | %s | `%s` (%+.3f) | %s | `%s` | %s | %s |" % (
                    n["zh"], n["en"], a["id"], tid, col(r["original"]), col(r["fitted"]),
                    " / ".join("%+.3f" % d for d in r["shift"]), r["text"], r["tokens"]["on-signal"], f("on"), f("fill"),
                    r["ink"]["value"], r["ink"]["shift"], f("ink"), r["tokens"]["mark"], f("mark"), "yes" if r["nearBad"] else ""))
    return "\n".join(md) + "\n"


def outputs():
    data = derive()
    return {"accents.css": css(data),
            "values.json": json.dumps(data, ensure_ascii=False, indent=1) + "\n",
            "values.md": markdown(data)}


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
        data = json.loads(out["values.json"])
        rows = [(v["id"], a["id"], t, a[t]) for v in data["variants"] for a in v["accents"] for t in SPEC["themes"]]
        fails = [(v, a, t, k) for v, a, t, r in rows for k, ok in r["pass"].items() if not ok]
        print("wrote", ", ".join(out), "| below threshold:", fails or "none",
              "| near bad:", [(v, a, t) for v, a, t, r in rows if r["nearBad"]] or "none",
              "| cobalt:", [(v, a, t) for v, a, t, r in rows if r["cobalt"]] or "none")
