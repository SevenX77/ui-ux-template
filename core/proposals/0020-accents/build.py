# Derives the accent values of proposal 0020 (docs/decisions/0020-prism-aurora-accent-colours.md), round 5,
# from variants.json, reference.json (shadcn/ui and Tailwind values) and core/tokens/themes.json.
# Proposal only: core/build.py and the template builds do not read this folder.
#   python3 -I core/proposals/0020-accents/build.py          write accents.css, values.json, values.md
#   python3 -I core/proposals/0020-accents/build.py --check  fail if those files are stale or an offered value fails a check
import json
import math
import re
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


def _oklab(c):
    r, g, b = (_lin(x) for x in c)
    l, m, s = (math.copysign(abs(v) ** (1 / 3), v) for v in (
        0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b,
        0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b,
        0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b))
    return (0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s,
            1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
            0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s)


def _oklch_lin(L, C, h):
    a, b = C * math.cos(math.radians(h)), C * math.sin(math.radians(h))
    l, m, s = ((L + 0.3963377774 * a + 0.2158037573 * b) ** 3,
               (L - 0.1055613458 * a - 0.0638541728 * b) ** 3,
               (L - 0.0894841775 * a - 1.2914855480 * b) ** 3)
    return (4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
            -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
            -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s)


def oklch(hx):
    L, a, b = _oklab(rgb(hx))
    return L, math.hypot(a, b), math.degrees(math.atan2(b, a)) % 360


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
    """color-mix(in srgb, a t, b): a at proportion t, b at 1 - t."""
    return hexa(x * t + y * (1 - t) for x, y in zip(rgb(a), rgb(b)))


def hue_gap(a, b):
    return abs((oklch(a)[2] - oklch(b)[2] + 180) % 360 - 180)


def lch(hx):
    L, C, h = oklch(hx)
    return [round(L, 3), round(C, 3), round(h)]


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


# ---------- the theme's own colours ----------
def swatch_stops(theme):
    return re.findall(r"#[0-9a-fA-F]{6}", theme["swatch"])


def along(stops, t):
    """The colour at position t (0-1) of a CSS gradient of hex stops, which browsers interpolate in gamma-encoded sRGB."""
    x = t * (len(stops) - 1)
    k = min(int(x), len(stops) - 2)
    return mix(stops[k + 1], stops[k], x - k)


VOL_LAYER = re.compile(r"radial-gradient\(([\d.]+)% ([\d.]+)% at ([\d.]+)%? ([\d.]+)%?,(#[0-9a-fA-F]{6}) 0,transparent ([\d.]+)%\)")


def volume_layers(theme):
    """The vol token as (layers top first, base): each layer is (rx, ry, cx, cy, colour, end) in fractions."""
    vol = theme["tokens"]["vol"]
    layers = [(float(a) / 100, float(b) / 100, float(c) / 100, float(d) / 100, col, float(e) / 100)
              for a, b, c, d, col, e in VOL_LAYER.findall(vol)]
    base = re.findall(r"#[0-9a-fA-F]{6}", vol)[-1]
    if len(layers) != vol.count("radial-gradient("):
        raise SystemExit("unexpected vol token for %s: %s" % (theme["id"], vol))
    return layers, base


def volume_card(theme):
    """Render the Volume card as browsers composite it and measure it: each stop's share of the chroma the card
    shows, and the card's mean colour in OKLab."""
    layers, base = volume_layers(theme)
    w, h = SPEC["volume"]["size"]
    stops = [l[4] for l in layers] + [base]
    chroma = [oklch(s)[1] for s in stops]
    cols = [rgb(s) for s in stops]
    share = [0.0] * len(stops)
    lab = [0.0, 0.0, 0.0]
    for y in range(h):
        for x in range(w):
            weights = [0.0] * len(layers) + [1.0]
            for i in range(len(layers) - 1, -1, -1):
                rx, ry, cx, cy, _, end = layers[i]
                d = math.hypot((x + 0.5 - cx * w) / (rx * w), (y + 0.5 - cy * h) / (ry * h))
                a = max(0.0, 1 - d / end)
                weights = [v * (1 - a) for v in weights]
                weights[i] = a
            for k, v in enumerate(weights):
                share[k] += v * chroma[k]
            px = [sum(v * c[j] for v, c in zip(weights, cols)) for j in range(3)]
            for j, v in enumerate(_oklab(px)):
                lab[j] += v
    total, n = sum(share), w * h
    L, a, b = (v / n for v in lab)
    return {"stops": stops, "base": base, "share": [round(s / total, 3) for s in share],
            "mean": [round(L, 3), round(math.hypot(a, b), 3), round(math.degrees(math.atan2(b, a)) % 360)]}




def card_pixels(layers, base, region):
    """The composited colours of a Volume card inside region (x0, x1, y0, y1, as fractions), at the card size."""
    w, h = SPEC["volume"]["size"]
    cols = [rgb(l[4]) for l in layers] + [rgb(base)]
    out = []
    for y in range(h):
        for x in range(w):
            if not (region[0] <= (x + 0.5) / w <= region[1] and region[2] <= (y + 0.5) / h <= region[3]):
                continue
            weights = [0.0] * len(layers) + [1.0]
            for i in range(len(layers) - 1, -1, -1):
                rx, ry, cx, cy, _, end = layers[i]
                d = math.hypot((x + 0.5 - cx * w) / (rx * w), (y + 0.5 - cy * h) / (ry * h))
                a = max(0.0, 1 - d / end)
                weights = [v * (1 - a) for v in weights]
                weights[i] = a
            out.append(hexa([sum(v * c[j] for v, c in zip(weights, cols)) for j in range(3)]))
    return out


def ink_on_card(layers, base, ink):
    """The contrast of the card's text colour over the card where the text sits, at the stated percentile."""
    spec = SPEC["volInk"]
    ratios = sorted(contrast(p, ink) for p in card_pixels(layers, base, spec["region"]))
    return round(ratios[int(len(ratios) * spec["percentile"])], 2)


# ---------- sRGB gamut, and the checks ----------
def cmax(L, h):
    """The most chroma sRGB holds at lightness L and hue h."""
    lo, hi = 0.0, 0.5
    for _ in range(32):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if _inside(_oklch_lin(L, mid, h)) else (lo, mid)
    return lo


_CUSP = {}


def cusp_l(h):
    """The lightness at which hue h holds the most chroma in sRGB (to 0.005, per whole degree)."""
    k = round(h) % 360
    if k not in _CUSP:
        _CUSP[k] = max((i / 200 for i in range(40, 200)), key=lambda L: cmax(L, k))
    return _CUSP[k]


def fill_ratio(hx, theme):
    return min(contrast(hx, theme["tokens"][s]) for s in SPEC["surfaces"]["fill"])


def ink_ratio(hx, theme):
    return min(contrast(hx, theme["tokens"][s]) for s in SPEC["surfaces"]["text"])


def is_cobalt(tid, hx):
    rule = SPEC["cobalt"]
    L, C, h = oklch(hx)
    return tid in rule["themes"] and rule["hue"][0] <= h <= rule["hue"][1] and L < rule["maxL"] and C >= rule["minChroma"]


def brown_kind(hx):
    """'dark' or 'dull' when the colour is brown by the rule in variants.json, else None."""
    rule = SPEC["brown"]
    L, C, h = oklch(hx)
    if C < rule["minChroma"]:
        return None
    if rule["darkHue"][0] <= h <= rule["darkHue"][1] and L < rule["darkBelowL"] and L < rule["cusp"] * cusp_l(h):
        return "dark"
    if rule["dullHue"][0] <= h <= rule["dullHue"][1] and L < rule["relBelowL"] and C < rule["relChroma"] * cmax(L, h):
        return "dull"
    return None


def is_brown(hx):
    return brown_kind(hx) is not None


def near(theme, token, hx):
    rule = SPEC["collide"]
    other = theme["tokens"][token]
    return oklch(other)[1] >= rule["minChroma"] and oklch(hx)[1] >= rule["minChroma"] and hue_gap(hx, other) <= rule["maxHueDistance"]


def delta_e(a, b):
    return math.dist(_oklab(rgb(a)), _oklab(rgb(b)))


def text_ok(tid, tc, threshold, with_fill):
    theme = THEMES[tid]
    return lambda x: (contrast(x, tc) >= threshold and not is_cobalt(tid, x) and not is_brown(x)
                      and (not with_fill or fill_ratio(x, theme) >= SPEC["thresholds"]["fill"]))


def mark_of(tid, fill):
    """The accent mixed into the app surface; a brown mix is thinned until it carries too little chroma to read as a hue."""
    app, t = THEMES[tid]["tokens"]["app"], SPEC["adjust"]["markMix"]
    x = mix(fill, app, t)
    while is_brown(x) and t > 0:
        t = round(t - 0.01, 2)
        x = mix(fill, app, t)
    return x, t


def finish(tid, fill, text_name, text):
    """The tokens and measurements of an accent once its fill and text are fixed."""
    theme, th = THEMES[tid], SPEC["thresholds"]
    ink, ink_shift = nearest(fill, lambda x: ink_ratio(x, theme) >= th["ink"] and not is_cobalt(tid, x) and not is_brown(x))
    mark, mark_mix = mark_of(tid, fill)
    ratios = {"on": contrast(fill, text), "fill": fill_ratio(fill, theme), "ink": ink_ratio(ink, theme),
              "mark": contrast(mark, theme["tokens"]["ink"])}
    return {"tokens": {"signal": fill, "on-signal": text, "signal-ink": ink, "mark": mark},
            "text": text_name, "lch": lch(fill), "ink": {"value": ink, "shift": ink_shift}, "markMix": mark_mix,
            "contrast": {k: round(r, 2) for k, r in ratios.items()},
            "pass": {k: r >= th[k] for k, r in ratios.items()},
            "nearBad": near(theme, SPEC["collide"]["reject"], fill), "nearGood": near(theme, SPEC["collide"]["flag"], fill)}


# ---------- the default accent: a colour the Volume card paints (round 4) ----------
def default_accent(tid):
    theme, spec = THEMES[tid], SPEC["volume"]
    card = volume_card(theme)
    stops, base = card["stops"], card["base"]
    text = theme["tokens"][spec["text"]]
    dominant = stops[max(range(len(stops)), key=lambda k: card["share"][k])]
    partner = max(stops[:-1], key=lambda s: contrast(s, text)) if dominant == base else base
    ok = text_ok(tid, text, SPEC["thresholds"]["on"], True)
    steps = int(round(1 / spec["pathStep"]))
    for i in range(steps + 1):
        t = i / steps
        x = mix(partner, dominant, t)
        if ok(x):
            break
    else:
        raise SystemExit("no point of the Volume fade passes on %s" % tid)
    r = finish(tid, x, spec["text"], text)
    r.update({"from": {"kind": "volume", "dominant": dominant, "partner": partner, "t": round(t, 3), "share": card["share"],
                       "stops": stops, "mean": card["mean"]}})
    return r


# ---------- R1: the shadcn options, moved into the theme's style ----------
def tailwind(step):
    family, num = step.rsplit("-", 1)
    L, C, h = re.match(r"oklch\(([\d.]+)% ([\d.]+) ([\d.]+)\)", REF["tailwind"][family][num]).groups()
    return float(L) / 100, float(C), float(h)


def shadcn(tid, family):
    mode = SPEC["style"]["mode"][tid]
    step = REF["shadcn"]["themes"][family][mode]["primary"]
    return step, tailwind(step)


def band(tid):
    theme, names = THEMES[tid], SPEC["style"]["band"]
    colours = [c for n in names for c in (swatch_stops(theme) if n == "swatch" else [theme["tokens"][n]])]
    cs = [oklch(c)[1] for c in colours]
    return min(cs), max(cs)


def styled(tid, family):
    """shadcn's primary for this colour theme, with its chroma placed in the theme's chroma band."""
    step, (L, C, h) = shadcn(tid, family)
    cs = [shadcn(tid, o["shadcn"])[1][1] for o in SPEC["options"]]
    lo, hi = band(tid)
    target = lo + (C - min(cs)) / (max(cs) - min(cs)) * (hi - lo)
    return step, (L, C, h), round(target, 4), from_oklch(L, target, h)


def fit(tid, start):
    """The smallest lightness change of start that carries one of the theme's text colours and passes every check."""
    theme, best = THEMES[tid], None
    for name in SPEC["adjust"]["textColours"][tid]:
        tc = theme["tokens"][name]
        x, d = nearest(start, text_ok(tid, tc, SPEC["thresholds"]["on"], True))
        if x is not None and (best is None or abs(d) < abs(best[1])):
            best = (x, d, name, tc)
    return best


def option(tid, o):
    step, ref, target, start = styled(tid, o["shadcn"])
    best = fit(tid, start)
    info = {"step": step, "shadcn": [round(ref[0], 3), round(ref[1], 3), round(ref[2], 1)], "styledC": target, "start": start}
    if best is None:
        return None, info
    x, d, name, tc = best
    r = finish(tid, x, name, tc)
    info["shift"] = d
    r["from"] = dict(info, kind="shadcn")
    return r, info


# ---------- R2 and R3: the gradients generated from the accent ----------
def repair(tid, L, C, h):
    """The colour at (L, C, h), gamut-mapped, then lifted out of the brown region (chroma first, then lightness)
    and out of cobalt-on-black (lightness). Returns the colour and the repairs made."""
    rule, done = SPEC["brown"], []
    x = from_oklch(L, C, h)
    if brown_kind(x) == "dull":
        C = rule["relChroma"] * cmax(L, h) + 0.002
        x = from_oklch(L, C, h)
        done.append("chroma")
    if brown_kind(x) == "dark":
        L = rule["cusp"] * cusp_l(h) + 0.006
        C = max(C, rule["relChroma"] * cmax(L, h) + 0.002)
        x = from_oklch(L, C, h)
        done.append("lightness")
    if is_brown(x):
        raise SystemExit("repair left %s brown on %s" % (x, tid))
    if is_cobalt(tid, x):
        x = from_oklch(SPEC["cobalt"]["maxL"] + 0.001, C, h)
        done.append("cobalt")
    return x, done


def pos(v):
    return "0" if v == 0 else "%g%%" % v


def gradients(tid, accent):
    """Apply the theme's recipe at the accent's hue: vol, swatch, sel, and every repair a guard made."""
    rec, h0 = SPEC["recipe"][tid], oklch(accent)[2]
    repairs = []

    def colour(rule, where):
        x, done = repair(tid, rule["L"], rule["C"], (h0 + rule["dh"]) % 360)
        if done:
            repairs.append({"where": where, "colour": x, "repairs": done})
        return x

    layers = [(l["size"][0] / 100, l["size"][1] / 100, l["at"][0] / 100, l["at"][1] / 100, colour(l["colour"], "vol layer %d" % (i + 1)), l["end"] / 100)
              for i, l in enumerate(rec["volume"]["layers"])]
    base = colour(rec["volume"]["base"], "vol base")
    vol = ",".join("radial-gradient(%s %s at %s %s,%s 0,transparent %s)" % (pos(rx * 100), pos(ry * 100), pos(cx * 100), pos(cy * 100), c, pos(e * 100))
                   for rx, ry, cx, cy, c, e in layers) + "," + base
    stops = [colour(s, "swatch stop %d" % (i + 1)) for i, s in enumerate(rec["swatch"]["stops"])]
    swatch = "linear-gradient(%s,%s)" % (rec["swatch"]["angle"], ",".join(stops))
    sel = colour(rec["sel"], "sel")
    return {"vol": vol, "swatch": swatch, "stops": stops, "sel": sel, "layers": layers, "base": base, "repairs": repairs,
            "volInk": ink_on_card(layers, base, THEMES[tid]["tokens"][SPEC["volume"]["text"]])}


def badges(tid, stops):
    theme, spec, th = THEMES[tid], SPEC["badges"], SPEC["thresholds"]
    n = spec["count"]
    points = [(round(i / (n - 1), 3), along(stops, i / (n - 1))) for i in range(n)]
    best = None
    for name in SPEC["adjust"]["textColours"][tid]:
        tc = theme["tokens"][name]
        moved = [nearest(s, lambda x: contrast(x, tc) >= th["badge"] and not is_cobalt(tid, x) and not is_brown(x)) if not is_brown(s) else (None, None)
                 for _, s in points]
        kept = [m for (_, s), m in zip(points, moved) if not is_brown(s)]
        if any(x is None for x, _ in kept):
            continue
        cost = max(abs(d) for _, d in kept)
        if best is None or cost < best[0]:
            best = (cost, name, tc, moved)
    _, name, tc, moved = best
    row = []
    for i, ((t, s), (x, d)) in enumerate(zip(points, moved)):
        item = {"t": t, "sample": s, "label": {k: v[i] for k, v in spec["labels"].items()}, "dropped": x is None}
        if x is not None:
            item.update({"fill": x, "shift": d, "text": name, "on": tc, "contrast": round(contrast(x, tc), 2),
                         "nearBad": near(theme, SPEC["collide"]["reject"], x), "nearGood": near(theme, SPEC["collide"]["flag"], x)})
        row.append(item)
    return row


def derive():
    themes = SPEC["themes"]
    default = {tid: default_accent(tid) for tid in themes}
    offered = [dict({"id": SPEC["default"]["id"], "name": SPEC["default"]["name"], "default": True}, **default)]
    rejected = []
    for o in SPEC["options"]:
        res, reasons = {}, []
        for tid in themes:
            r, info = option(tid, o)
            if r is None:
                reasons.append({"theme": tid, "rule": "fit", "values": info,
                                "detail": "no lightness change of %s within %.2f passes the contrast, cobalt and brown checks" % (info["start"], SPEC["adjust"]["maxShift"])})
                continue
            res[tid] = r
            if r["nearBad"]:
                bad = THEMES[tid]["tokens"]["bad"]
                reasons.append({"theme": tid, "rule": "error", "values": {"colour": r["tokens"]["signal"], "other": bad, "gap": round(hue_gap(r["tokens"]["signal"], bad))},
                                "detail": "%s is %d degrees from bad %s" % (r["tokens"]["signal"], round(hue_gap(r["tokens"]["signal"], bad)), bad)})
            for prev in offered:
                de = delta_e(r["tokens"]["signal"], prev[tid]["tokens"]["signal"])
                if de < SPEC["distinct"]["minDeltaE"]:
                    reasons.append({"theme": tid, "rule": "same", "values": {"colour": r["tokens"]["signal"], "other": prev[tid]["tokens"]["signal"], "otherId": prev["id"], "deltaE": round(de, 3)},
                                    "detail": "%s is %.3f from %s (%s)" % (r["tokens"]["signal"], de, prev[tid]["tokens"]["signal"], prev["id"])})
        entry = dict({"id": o["id"], "name": {tid: o["name"] for tid in themes}, "default": False}, **res)
        if reasons:
            rejected.append(dict(entry, reasons=reasons))
        else:
            offered.append(entry)
    for o in offered:
        for tid in themes:
            g = gradients(tid, o[tid]["tokens"]["signal"])
            o[tid]["gradients"] = {k: g[k] for k in ("vol", "swatch", "stops", "sel", "repairs", "volInk")}
            o[tid]["tokens"]["sel"] = g["sel"]
            o[tid]["badges"] = badges(tid, g["stops"])
    reproduction = {}
    for tid in themes:
        g, t = offered[0][tid]["gradients"], THEMES[tid]
        reproduction[tid] = {"vol": g["vol"] == t["tokens"]["vol"], "swatch": g["swatch"] == t["swatch"], "sel": g["sel"] == t["tokens"]["sel"],
                             "accentMatchesRecipe": offered[0][tid]["tokens"]["signal"] == SPEC["recipe"][tid]["accent"]}
    floor = {tid: offered[0][tid]["gradients"]["volInk"] for tid in themes}
    for o in offered:
        for tid in themes:
            o[tid]["gradients"]["volInkOk"] = o[tid]["gradients"]["volInk"] >= floor[tid] - SPEC["volInk"]["tolerance"]
    distinct = {tid: min(delta_e(a[tid]["tokens"]["signal"], b[tid]["tokens"]["signal"]) for i, a in enumerate(offered) for b in offered[i + 1:]) for tid in themes}
    return {"round": SPEC["round"], "default": SPEC["default"]["id"], "band": {tid: [round(x, 3) for x in band(tid)] for tid in themes},
            "reproduction": reproduction, "volInkFloor": floor, "minDeltaE": {k: round(v, 3) for k, v in distinct.items()},
            "options": offered, "rejected": rejected}


# ---------- outputs ----------
def css(data):
    lines = ["/* Generated by core/proposals/0020-accents/build.py from variants.json, reference.json and core/tokens/themes.json. Proposal only; do not edit. */"]
    for o in data["options"]:
        for tid in SPEC["themes"]:
            r = o[tid]
            tokens = dict(r["tokens"], vol=r["gradients"]["vol"], **{"p-swatch": r["gradients"]["swatch"],
                          "p-strip": "linear-gradient(90deg,%s)" % ",".join(r["gradients"]["stops"])})
            scope = "[data-variant=accent][data-scheme=%s][data-accent=%s]" % (tid, o["id"])
            lines.append("%s{%s}" % (scope, ";".join("--%s:%s" % kv for kv in tokens.items())))
            for i, b in enumerate(r["badges"]):
                body = "display:none" if b["dropped"] else "--b:%s;--bt:%s;--bs:%s" % (b["fill"], b["on"], b["sample"])
                lines.append("%s [data-badge=\"%d\"]{%s}" % (scope, i, body))
    return "\n".join(lines) + "\n"


def markdown(data):
    th = SPEC["thresholds"]
    md = ["<!-- Generated by core/proposals/0020-accents/build.py from variants.json, reference.json and core/tokens/themes.json. Do not edit. -->",
          "Thresholds: text on the accent %.1f, accent fill against ground, app, card, sunk and raise %.1f, signal-ink against app and card %.1f,"
          " ink on mark %.1f, badge text %.1f. OKLCH values are L C h. Chroma band of the theme's own colours: Prism %s, Aurora %s." % (
              th["on"], th["fill"], th["ink"], th["mark"], th["badge"], data["band"]["prism"], data["band"]["aurora"]),
          "", "### Recipe reproduction of today's gradients (default accent)", "",
          "| Theme | accent | vol equal | swatch equal | sel equal | vol-ink p10 on today's card |", "| --- | --- | --- | --- | --- | --- |"]
    for tid in SPEC["themes"]:
        r = data["reproduction"][tid]
        md.append("| %s | `%s` | %s | %s | %s | %.2f |" % (tid, data["options"][0][tid]["tokens"]["signal"], r["vol"], r["swatch"], r["sel"], data["volInkFloor"][tid]))
    md += ["", "### Offered accents", "",
           "| Option | Theme | shadcn | styled start | accent (ΔL) | OKLCH | text | on | fill | signal-ink | ink | mark | swatch | vol-ink p10 | flags |",
           "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for o in data["options"]:
        for tid in SPEC["themes"]:
            r, n, f = o[tid], o["name"][tid], o[tid]["from"]
            src = ("Volume fade t %.3f" % f["t"], "") if o["default"] else ("`%s` %.3f %.3f %.1f" % (f["step"], *f["shadcn"]), "`%s` (C %.3f)" % (f["start"], f["styledC"]))
            flags = ", ".join(x for x, on in (("near success colour", r["nearGood"]), ("repaired: %s" % "; ".join("%s %s" % (p["where"], "+".join(p["repairs"])) for p in r["gradients"]["repairs"]), r["gradients"]["repairs"]),
                                              ("vol-ink below today", not r["gradients"]["volInkOk"])) if on)
            md.append("| %s %s `%s` | %s | %s | %s | `%s` (%s) | %.3f %.3f %d | `%s` %s | %.2f | %.2f | `%s` | %.2f | `%s` | %s | %.2f | %s |" % (
                n["zh"], n["en"], o["id"], tid, src[0], src[1], r["tokens"]["signal"], "fade" if o["default"] else "%+.3f" % f["shift"], *r["lch"],
                r["text"], r["tokens"]["on-signal"], r["contrast"]["on"], r["contrast"]["fill"], r["ink"]["value"], r["contrast"]["ink"], r["tokens"]["mark"],
                " → ".join("`%s`" % s for s in r["gradients"]["stops"]), r["gradients"]["volInk"], flags))
    md += ["", "### Options not offered", "", "| Option | Theme | rule | detail |", "| --- | --- | --- | --- |"]
    for o in data["rejected"]:
        for x in o["reasons"]:
            md.append("| %s %s `%s` | %s | %s | %s |" % (o["name"]["prism"]["zh"], o["name"]["prism"]["en"], o["id"], x["theme"], x["rule"], x["detail"]))
    md += ["", "### Badges", "", "| Option | Theme | fills (t = 0, 0.2 … 1) | text | lowest contrast | dropped |", "| --- | --- | --- | --- | --- | --- |"]
    for o in data["options"]:
        for tid in SPEC["themes"]:
            row = o[tid]["badges"]
            kept = [b for b in row if not b["dropped"]]
            md.append("| `%s` | %s | %s | `%s` %s | %.2f | %s |" % (o["id"], tid, " · ".join("`%s`" % b["fill"] if not b["dropped"] else "~~`%s`~~" % b["sample"] for b in row),
                                                           kept[0]["text"], kept[0]["on"], min(b["contrast"] for b in kept), ", ".join(b["sample"] for b in row if b["dropped"]) or "none"))
    return "\n".join(md) + "\n"


def outputs():
    data = derive()
    return {"accents.css": css(data),
            "values.json": json.dumps(data, ensure_ascii=False, indent=1) + "\n",
            "values.md": markdown(data)}


def failures(data):
    bad = []
    for o in data["options"]:
        for tid in SPEC["themes"]:
            r = o[tid]
            colours = [r["tokens"][k] for k in ("signal", "signal-ink", "mark")] + r["gradients"]["stops"] + [b["fill"] for b in r["badges"] if not b["dropped"]]
            if not all(r["pass"].values()):
                bad.append((o["id"], tid, "threshold"))
            if any(is_brown(c) for c in colours) or any(is_brown(c) for c in re.findall(r"#[0-9a-f]{6}", r["gradients"]["vol"])):
                bad.append((o["id"], tid, "brown"))
            if is_cobalt(tid, r["tokens"]["signal"]) or r["nearBad"]:
                bad.append((o["id"], tid, "cobalt or error"))
            if any(b["contrast"] < SPEC["thresholds"]["badge"] for b in r["badges"] if not b["dropped"]):
                bad.append((o["id"], tid, "badge"))
            if not r["gradients"]["volInkOk"]:
                bad.append((o["id"], tid, "vol-ink"))
    if not all(all(v.values()) for v in data["reproduction"].values()):
        bad.append(("original", "both", "reproduction"))
    return bad


if __name__ == "__main__":
    out = outputs()
    data = json.loads(out["values.json"])
    if "--check" in sys.argv:
        stale = [n for n, v in out.items() if not (HERE / n).exists() or (HERE / n).read_text(encoding="utf-8") != v]
        if stale:
            sys.exit("proposal 0020 outputs are stale: %s. Run python3 -I core/proposals/0020-accents/build.py." % ", ".join(stale))
        if failures(data):
            sys.exit("proposal 0020 offers a value that fails a check: %s" % failures(data))
        print("proposal 0020 outputs are current; the default reproduces today's gradients; every offered value passes")
    else:
        for n, v in out.items():
            (HERE / n).write_text(v, encoding="utf-8")
        print("wrote", ", ".join(out), "| offered:", [o["id"] for o in data["options"]],
              "| not offered:", {o["id"]: sorted({x["rule"] + ":" + x["theme"] for x in o["reasons"]}) for o in data["rejected"]},
              "| reproduction:", data["reproduction"], "| min ΔE:", data["minDeltaE"], "| failures:", failures(data) or "none")
