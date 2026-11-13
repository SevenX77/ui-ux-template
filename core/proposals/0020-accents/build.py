# Derives the accent values of proposal 0020 (docs/decisions/0020-prism-aurora-accent-colours.md)
# from variants.json, the shadcn/ui and Tailwind CSS reference values in reference.json,
# and the production surfaces in core/tokens/themes.json.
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
REF = json.loads((HERE / "reference.json").read_text(encoding="utf-8"))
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


# ---------- Tailwind palettes as lightness ramps ----------
def _parse(ok):
    L, C, h = ok[len("oklch("):-1].split()
    return float(L.rstrip("%")) / 100, float(C), float(h)


def ramp(palette):
    """The palette's steps as (L, C, h) sorted by lightness, hue unwrapped so it can be interpolated."""
    pts = sorted((_parse(v) for v in REF["tailwind"][palette].values()), key=lambda p: p[0])
    out, prev = [], None
    for L, C, h in pts:
        if prev is not None:
            while h - prev > 180:
                h -= 360
            while prev - h > 180:
                h += 360
        out.append((L, C, h))
        prev = h
    return out


def at(palette, L, scale=1.0):
    """The ramp point at lightness L, chroma scaled, as sRGB hex."""
    pts = ramp(palette)
    L = min(max(L, pts[0][0]), pts[-1][0])
    for (l0, c0, h0), (l1, c1, h1) in zip(pts, pts[1:]):
        if l0 <= L <= l1:
            t = 0 if l1 == l0 else (L - l0) / (l1 - l0)
            return from_oklch(L, (c0 + t * (c1 - c0)) * scale, (h0 + t * (h1 - h0)) % 360)
    raise AssertionError(L)


def step(palette, n, scale=1.0):
    L, C, h = _parse(REF["tailwind"][palette][n])
    return from_oklch(L, C * scale, h)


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


# ---------- placement (variants.json "placement") ----------
def place(palette, scale, theme):
    th, m = SPEC["thresholds"], SPEC["margin"]
    lo, hi, inc = SPEC["placement"]["scan"]
    fgs = SPEC["placement"]["fg"]
    light_fg, dark_fg = step(palette, fgs["light"], scale), step(palette, fgs["dark"], scale)
    grid = [round(hi - i * inc, 4) for i in range(int(round((hi - lo) / inc)) + 1)]
    dark = theme["mode"] == "dark"
    for L in grid:  # lightest first
        x = at(palette, L, scale)
        if (contrast(x, light_fg) >= th["on"] + m and fill_ratio(x, theme) >= th["fill"]
                and not is_cobalt(theme["id"], x) and (dark or ink_ratio(x, theme) >= th["ink"])):
            return x, light_fg, L
    if dark:
        for L in reversed(grid):  # darkest first
            x = at(palette, L, scale)
            if contrast(x, dark_fg) >= th["on"] + m and fill_ratio(x, theme) >= th["fill"] and not is_cobalt(theme["id"], x):
                return x, dark_fg, L
    raise SystemExit("no placement for %s on %s" % (palette, theme["id"]))


def ink_for(palette, scale, theme, signal, L):
    """signal itself when it reads as text on the text surfaces, else the darkest lighter ramp point that does."""
    if ink_ratio(signal, theme) >= SPEC["thresholds"]["ink"]:
        return signal
    lo, hi, inc = SPEC["placement"]["scan"]
    x = L
    while x <= hi:
        c = at(palette, x, scale)
        if ink_ratio(c, theme) >= SPEC["thresholds"]["ink"]:
            return c
        x = round(x + inc, 4)
    raise SystemExit("no readable ink for %s on %s" % (palette, theme["id"]))


def report(tid, tokens):
    theme, th = THEMES[tid], SPEC["thresholds"]
    sig = tokens["signal"]
    L, C, h = oklch(sig)
    ratios = {"on": contrast(sig, tokens["on-signal"]), "fill": fill_ratio(sig, theme),
              "ink": ink_ratio(tokens["signal-ink"], theme), "mark": contrast(tokens["mark"], theme["tokens"]["ink"])}
    return {"tokens": tokens, "oklch": [round(L, 3), round(C, 3), round(h, 1)],
            "contrast": {k: round(r, 2) for k, r in ratios.items()},
            "pass": {k: r >= th[k] for k, r in ratios.items()},
            "cobalt": is_cobalt(tid, sig), "nearBad": near_bad(theme, sig)}


def derive_variant(v):
    if v["method"] != "tailwind-ramp":
        raise SystemExit("variants.json: unknown method %r" % v["method"])
    s, accents = v["chromaScale"], []
    for a in v["accents"]:
        row = {"id": a["id"], "name": a["name"], "palette": a["palette"]}
        for tid in SPEC["themes"]:
            theme, mk = THEMES[tid], v["params"][tid]["mark"]
            sig, fg, L = place(a["palette"], s, theme)
            tokens = {"signal": sig, "on-signal": fg, "signal-ink": ink_for(a["palette"], s, theme, sig, L),
                      "mark": at(a["palette"], mk["L"], s * mk["chroma"])}
            row[tid] = report(tid, tokens)
        accents.append(row)
    return {"id": v["id"], "name": v["name"], "character": v["character"], "method": v["method"],
            "chromaScale": s, "default": v["default"], "accents": accents}


def derive_reference():
    """shadcn's own values on Prism and Aurora surfaces: the comparison, not a candidate."""
    r, sh = SPEC["reference"], REF["shadcn"]
    hexof = lambda ref: sh["servedHex"][ref]
    accents = []
    for name in r["accents"]:
        row = {"id": name, "name": {"zh": name, "en": name}}
        for tid, mode in zip(SPEC["themes"], ("light", "dark")):
            t = sh["themes"][name][mode]
            tokens = {"signal": hexof(t["primary"]), "on-signal": hexof(t["primary-foreground"]),
                      "signal-ink": hexof(t["primary"]), "mark": sh["base"][mode][r["mark"][mode]]}
            row[tid] = dict(report(tid, tokens), steps={k: t[k] for k in ("primary", "primary-foreground") if k in t})
        accents.append(row)
    return {"id": r["id"], "name": r["name"], "character": r["character"], "method": "reference",
            "default": "violet", "accents": accents}


def derive():
    return [derive_variant(v) for v in SPEC["variants"]] + [derive_reference()]


def page_data(values):
    """What the comparison page reads: the variants, the reference and the recommended variant."""
    return {"recommended": SPEC["recommended"], "variants": [v for v in values if v["method"] != "reference"],
            "reference": next(v for v in values if v["method"] == "reference")}


def css(values):
    lines = ["/* Generated by core/proposals/0020-accents/build.py from variants.json and reference.json. Proposal only; do not edit. */"]
    for v in values:
        for tid in SPEC["themes"]:
            for a in v["accents"]:
                tokens = ";".join("--%s:%s" % kv for kv in a[tid]["tokens"].items())
                lines.append("[data-variant=%s][data-scheme=%s][data-accent=%s]{%s}" % (v["id"], tid, a["id"], tokens))
    return "\n".join(lines) + "\n"


def markdown(values):
    th = SPEC["thresholds"]
    md = ["<!-- Generated by core/proposals/0020-accents/build.py from variants.json and reference.json. Do not edit. -->",
          "Columns per theme: `signal` (fill) with its OKLCH lightness, chroma and hue; `on-signal` (text on the fill) and its contrast;",
          "the lowest contrast of the fill against the theme's ground, app, card, sunk and raise; `signal-ink` (the accent as link",
          "text or focus line) and its lowest contrast against app and card; `mark` (the being-read background) and the contrast",
          "of the theme's ink on it. Thresholds: on %.1f, fill %.1f, ink %.1f, mark %.1f; a value below its threshold is marked ✗."
          % (th["on"], th["fill"], th["ink"], th["mark"]),
          "`near bad` marks an accent within %d° of OKLCH hue of the theme's `bad` (error) colour." % SPEC["collide"]["maxHueDistance"]]
    for v in values:
        md += ["", "### %s %s (`%s`)%s" % (v["name"]["zh"], v["name"]["en"], v["id"],
                                         ", default `%s`" % v["default"] if v["method"] != "reference" else ", reference only"), "",
               "| Accent | Theme | signal | OKLCH L C h | on-signal | on | fill | signal-ink | ink | mark | ink on mark | near bad |",
               "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
        for a in v["accents"]:
            label = "%s %s `%s`" % (a["name"]["zh"], a["name"]["en"], a["id"]) if a["name"]["zh"] != a["id"] else "`%s`" % a["id"]
            if "palette" in a:
                label += " (%s)" % a["palette"]
            for tid in SPEC["themes"]:
                r = a[tid]
                t, c, ok = r["tokens"], r["contrast"], r["pass"]
                f = lambda k: "%.2f%s" % (c[k], "" if ok[k] else " ✗")
                steps = " (%s)" % r["steps"]["primary"] if "steps" in r else ""
                md.append("| %s | %s | `%s`%s | %.2f %.3f %.0f | `%s` | %s | %s | `%s` | %s | `%s` | %s | %s |" % (
                    label, tid, t["signal"], steps, *r["oklch"], t["on-signal"], f("on"), f("fill"),
                    t["signal-ink"], f("ink"), t["mark"], f("mark"), "yes" if r["nearBad"] else ""))
    return "\n".join(md) + "\n"


def outputs():
    values = derive()
    return {"accents.css": css(values),
            "values.json": json.dumps(page_data(values), ensure_ascii=False, indent=1) + "\n",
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
        data = json.loads(out["values.json"])
        vals = data["variants"] + [data["reference"]]
        flag = lambda k: [(v["id"], a["id"], t) for v in vals for a in v["accents"] for t in SPEC["themes"] if a[t][k]]
        fails = [(v["id"], a["id"], t, k) for v in vals for a in v["accents"] for t in SPEC["themes"] for k, ok in a[t]["pass"].items() if not ok]
        print("wrote", ", ".join(out), "| cobalt:", flag("cobalt") or "none", "| near bad:", flag("nearBad") or "none", "| below threshold:", fails or "none")
