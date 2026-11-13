# Derives the accent values of proposal 0020 (docs/decisions/0020-prism-aurora-accent-colours.md), round 4,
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


def source(theme, ref):
    """A colour the theme carries: a token (c4), vol:N (Nth colour of the vol token, base last) or swatch:T."""
    if ref.startswith("vol:"):
        layers, base = volume_layers(theme)
        return ([l[4] for l in layers] + [base])[int(ref[4:])]
    if ref.startswith("swatch:"):
        return along(swatch_stops(theme), float(ref[7:]))
    return theme["tokens"][ref]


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


# ---------- checks ----------
def fill_ratio(hx, theme):
    return min(contrast(hx, theme["tokens"][s]) for s in SPEC["surfaces"]["fill"])


def ink_ratio(hx, theme):
    return min(contrast(hx, theme["tokens"][s]) for s in SPEC["surfaces"]["text"])


def is_cobalt(tid, hx):
    rule = SPEC["cobalt"]
    L, _, h = oklch(hx)
    return tid in rule["themes"] and rule["hue"][0] <= h <= rule["hue"][1] and L < rule["maxL"]


def is_brown(hx):
    rule = SPEC["brown"]
    L, C, h = oklch(hx)
    return rule["hue"][0] <= h <= rule["hue"][1] and C >= rule["minChroma"] and L < rule["maxL"]


def near(theme, token, hx):
    rule = SPEC["collide"]
    other = theme["tokens"][token]
    return oklch(other)[1] >= rule["minChroma"] and oklch(hx)[1] >= rule["minChroma"] and hue_gap(hx, other) <= rule["maxHueDistance"]


def text_ok(tid, tc, threshold, with_fill):
    theme = THEMES[tid]
    return lambda x: (contrast(x, tc) >= threshold and not is_cobalt(tid, x)
                      and (not with_fill or fill_ratio(x, theme) >= SPEC["thresholds"]["fill"]))


def finish(tid, fill, text_name, text):
    """The tokens and measurements of an accent once its fill and text are fixed."""
    theme, th = THEMES[tid], SPEC["thresholds"]
    ink, ink_shift = nearest(fill, lambda x: ink_ratio(x, theme) >= th["ink"] and not is_cobalt(tid, x))
    mark = mix(fill, theme["tokens"]["app"], SPEC["adjust"]["markMix"])
    ratios = {"on": contrast(fill, text), "fill": fill_ratio(fill, theme), "ink": ink_ratio(ink, theme),
              "mark": contrast(mark, theme["tokens"]["ink"])}
    return {"tokens": {"signal": fill, "on-signal": text, "signal-ink": ink, "mark": mark},
            "text": text_name, "lch": lch(fill), "ink": {"value": ink, "shift": ink_shift, "lch": lch(ink)},
            "contrast": {k: round(r, 2) for k, r in ratios.items()},
            "pass": {k: r >= th[k] for k, r in ratios.items()},
            "brown": [x for x in (fill, ink) if is_brown(x)], "cobalt": is_cobalt(tid, fill),
            "nearBad": near(theme, SPEC["collide"]["reject"], fill), "nearGood": near(theme, SPEC["collide"]["flag"], fill)}


# ---------- R1: the default accent, a colour the Volume card paints ----------
def default_accent(tid):
    theme, spec = THEMES[tid], SPEC["volume"]
    card = volume_card(theme)
    stops, base = card["stops"], card["base"]
    text = theme["tokens"][spec["text"]]
    top = max(range(len(stops)), key=lambda k: card["share"][k])
    dominant = stops[top]
    if dominant == base:
        partner = max(stops[:-1], key=lambda s: contrast(s, text))
    else:
        partner = base
    ok = text_ok(tid, text, SPEC["thresholds"]["on"], True)
    steps = int(round(1 / spec["pathStep"]))
    for i in range(steps + 1):
        t = i / steps
        x = mix(partner, dominant, t)
        if ok(x) and not is_brown(x):
            break
    else:
        raise SystemExit("no point of the Volume fade passes on %s" % tid)
    r = finish(tid, x, spec["text"], text)
    r.update({"card": card, "dominant": dominant, "partner": partner, "t": round(t, 3),
              "dominantCheck": {"on": round(contrast(dominant, text), 2), "fill": round(fill_ratio(dominant, theme), 2)}})
    return r


# ---------- R3: the other accents the theme's own colours give ----------
def fit(tid, original):
    """The smallest lightness change of the original that carries one of the theme's text colours (and its fill check)."""
    theme, best = THEMES[tid], None
    for name in SPEC["adjust"]["textColours"][tid]:
        tc = theme["tokens"][name]
        x, d = nearest(original, text_ok(tid, tc, SPEC["thresholds"]["on"], True))
        if x is not None and (best is None or abs(d) < abs(best[1])):
            best = (x, d, name, tc)
    return best


def candidates(default):
    """Judge every candidate in both themes; offer those that pass everywhere, in list order."""
    offered = [{tid: default[tid]["tokens"]["signal"] for tid in SPEC["themes"]}]
    out, rule = [], SPEC["distinct"]
    for c in SPEC["candidates"]["list"]:
        res, reasons = {}, []
        for tid in SPEC["themes"]:
            original = source(THEMES[tid], c["source"][tid])
            best = fit(tid, original)
            if best is None:
                reasons.append({"theme": tid, "rule": "fit", "detail": "no lightness change within %.2f passes" % SPEC["adjust"]["maxShift"]})
                continue
            x, d, name, tc = best
            r = finish(tid, x, name, tc)
            r.update({"source": c["source"][tid], "original": original, "originalLch": lch(original), "shift": d})
            res[tid] = r
            if r["brown"]:
                reasons.append({"theme": tid, "rule": "brown", "detail": ", ".join("%s (L %.3f, h %d)" % (b, oklch(b)[0], round(oklch(b)[2])) for b in r["brown"]),
                                "values": {"colours": [[b] + lch(b) for b in r["brown"]]}})
            if r["nearBad"]:
                bad = THEMES[tid]["tokens"]["bad"]
                reasons.append({"theme": tid, "rule": "error", "detail": "%d degrees from bad %s" % (round(hue_gap(x, bad)), bad),
                                "values": {"colour": x, "gap": round(hue_gap(x, bad)), "other": bad}})
            if oklch(x)[1] < rule["minChroma"]:
                reasons.append({"theme": tid, "rule": "grey", "detail": "%s chroma %.3f below %.2f" % (x, oklch(x)[1], rule["minChroma"]),
                                "values": {"colour": x, "chroma": round(oklch(x)[1], 3), "min": rule["minChroma"]}})
            for o in offered:
                if hue_gap(x, o[tid]) < rule["minHue"]:
                    reasons.append({"theme": tid, "rule": "hue", "detail": "%s is %d degrees from offered %s" % (x, round(hue_gap(x, o[tid])), o[tid]),
                                    "values": {"colour": x, "gap": round(hue_gap(x, o[tid])), "other": o[tid], "min": rule["minHue"]}})
            if not all(r["pass"].values()):
                reasons.append({"theme": tid, "rule": "threshold", "detail": str([k for k, v in r["pass"].items() if not v])})
        if len(res) == len(SPEC["themes"]):
            gap = hue_gap(*(res[tid]["tokens"]["signal"] for tid in SPEC["themes"]))
            if gap > rule["maxPair"]:
                reasons.append({"theme": "pair", "rule": "pair", "detail": "the two values lie %d degrees apart" % round(gap),
                                "values": {"gap": round(gap), "max": rule["maxPair"]}})
        if not reasons:
            offered.append({tid: res[tid]["tokens"]["signal"] for tid in SPEC["themes"]})
        out.append(dict({"id": c["id"], "name": c["name"], "offered": not reasons, "reasons": reasons}, **res))
    return out


# ---------- R2: the badge row, sampled from the swatch gradient ----------
def badges(tid):
    theme, spec, th = THEMES[tid], SPEC["badges"], SPEC["thresholds"]
    stops, n = swatch_stops(theme), spec["count"]
    points = [(round(i / (n - 1), 3), along(stops, i / (n - 1))) for i in range(n)]
    kept = [(t, s) for t, s in points if not is_brown(s)]
    best = None
    for name in SPEC["adjust"]["textColours"][tid]:
        tc = theme["tokens"][name]
        moved = [nearest(s, lambda x: contrast(x, tc) >= th["badge"] and not is_cobalt(tid, x) and not is_brown(x)) for _, s in kept]
        if any(x is None for x, _ in moved):
            continue
        cost = max(abs(d) for _, d in moved)
        if best is None or cost < best[0]:
            best = (cost, name, tc, moved)
    _, name, tc, moved = best
    row = []
    for i, ((t, s), (x, d)) in enumerate(zip(kept, moved)):
        tint = mix(s, theme["tokens"]["card"], spec["tintMix"])
        soft, soft_d = nearest(s, lambda y: contrast(y, tint) >= th["badge"])
        row.append({"t": t, "sample": s, "sampleLch": lch(s), "fill": x, "shift": d, "text": name, "on": tc,
                    "contrast": round(contrast(x, tc), 2), "label": {k: v[i] for k, v in spec["labels"].items()},
                    "nearBad": near(theme, SPEC["collide"]["reject"], x), "nearGood": near(theme, SPEC["collide"]["flag"], x),
                    "soft": {"tint": tint, "text": soft, "shift": soft_d, "contrast": round(contrast(soft, tint), 2), "brown": is_brown(soft)}})
    return {"style": spec["style"], "dropped": [{"t": t, "sample": s} for t, s in points if is_brown(s)], "row": row}


def derive():
    default = {tid: default_accent(tid) for tid in SPEC["themes"]}
    cands = candidates(default)
    options = [dict({"id": SPEC["default"]["id"], "name": SPEC["default"]["name"], "default": True}, **default)]
    options += [dict({k: v for k, v in c.items() if k not in ("offered", "reasons")}, default=False) for c in cands if c["offered"]]
    themes = {tid: {"name": THEMES[tid]["name"], "swatch": THEMES[tid]["swatch"], "vol": THEMES[tid]["tokens"]["vol"],
                    "colours": {k: THEMES[tid]["tokens"][k] for k in ("c1", "c2", "c3", "c4", "c5", "good", "bad", "vol-ink")}}
              for tid in SPEC["themes"]}
    return {"round": SPEC["round"], "default": SPEC["default"]["id"], "themes": themes, "options": options,
            "candidates": [{"id": c["id"], "name": c["name"], "offered": c["offered"], "reasons": c["reasons"],
                            **{tid: {k: c[tid][k] for k in ("source", "original", "tokens", "shift", "text", "contrast")} for tid in SPEC["themes"] if tid in c}}
                           for c in cands],
            "badges": {tid: badges(tid) for tid in SPEC["themes"]}}


# ---------- outputs ----------
def css(data):
    lines = ["/* Generated by core/proposals/0020-accents/build.py from variants.json and core/tokens/themes.json. Proposal only; do not edit. */"]
    for o in data["options"]:
        for tid in SPEC["themes"]:
            tokens = ";".join("--%s:%s" % kv for kv in o[tid]["tokens"].items())
            lines.append("[data-variant=accent][data-scheme=%s][data-accent=%s]{%s}" % (tid, o["id"], tokens))
    for tid in SPEC["themes"]:
        d = data["options"][0][tid]
        lines.append("[data-scheme=%s]{--p-path:linear-gradient(90deg,%s,%s);--p-strip:linear-gradient(90deg,%s)}" % (
            tid, d["dominant"], d["partner"], ",".join(swatch_stops(THEMES[tid]))))
        for i, b in enumerate(data["badges"][tid]["row"]):
            lines.append("[data-scheme=%s] [data-badge=\"%d\"]{--b:%s;--bt:%s;--bs:%s}" % (tid, i, b["fill"], b["on"], b["sample"]))
    return "\n".join(lines) + "\n"


def markdown(data):
    th = SPEC["thresholds"]
    md = ["<!-- Generated by core/proposals/0020-accents/build.py from variants.json and core/tokens/themes.json. Do not edit. -->",
          "Thresholds: text on the accent %.1f, accent fill against ground, app, card, sunk and raise %.1f, signal-ink against app"
          " and card %.1f, ink on mark %.1f, badge text %.1f. OKLCH values are L C h." % (th["on"], th["fill"], th["ink"], th["mark"], th["badge"]),
          "", "### Default accent from the Volume card (R1)", "",
          "| Theme | chroma share per Volume colour | card mean | dominant (text, fill) | fade toward | point t | accent | text | on | fill | signal-ink (ΔL) | ink | mark | ink on mark |",
          "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for tid in SPEC["themes"]:
        d = data["options"][0][tid]
        share = ", ".join("`%s` %.0f%%" % (s, v * 100) for s, v in zip(d["card"]["stops"], d["card"]["share"]))
        md.append("| %s | %s | %.3f %.3f %d | `%s` (%.2f, %.2f) | `%s` | %.3f | `%s` %.3f %.3f %d | `%s` %s | %.2f | %.2f | `%s` (%+.3f) | %.2f | `%s` | %.2f |" % (
            tid, share, *d["card"]["mean"], d["dominant"], d["dominantCheck"]["on"], d["dominantCheck"]["fill"], d["partner"], d["t"],
            d["tokens"]["signal"], *d["lch"], d["text"], d["tokens"]["on-signal"], d["contrast"]["on"], d["contrast"]["fill"],
            d["ink"]["value"], d["ink"]["shift"], d["contrast"]["ink"], d["tokens"]["mark"], d["contrast"]["mark"]))
    md += ["", "### Selectable accents (R3)", "",
           "| Option | Theme | source | theme colour | accent | ΔL | OKLCH | text | on | fill | signal-ink (ΔL) | ink | mark | flags |",
           "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for o in data["options"]:
        for tid in SPEC["themes"]:
            r, n = o[tid], o["name"][tid]
            flags = ", ".join(f for f, on in (("near success colour", r["nearGood"]), ("near error colour", r["nearBad"])) if on)
            md.append("| %s %s `%s` | %s | %s | `%s` | `%s` | %s | %.3f %.3f %d | `%s` %s | %.2f | %.2f | `%s` (%+.3f) | %.2f | `%s` | %s |" % (
                n["zh"], n["en"], o["id"], tid, "Volume fade, t %.3f toward `%s`" % (r["t"], r["partner"]) if o["default"] else "`%s`" % r["source"],
                r["dominant"] if o["default"] else r["original"], r["tokens"]["signal"], "fade" if o["default"] else "%+.3f" % r["shift"], *r["lch"],
                r["text"], r["tokens"]["on-signal"], r["contrast"]["on"], r["contrast"]["fill"], r["ink"]["value"], r["ink"]["shift"],
                r["contrast"]["ink"], r["tokens"]["mark"], flags))
    md += ["", "### Candidates not offered", "", "| Candidate | Theme | rule | detail |", "| --- | --- | --- | --- |"]
    for c in data["candidates"]:
        for x in c["reasons"]:
            md.append("| %s / %s `%s` | %s | %s | %s |" % (c["name"]["prism"]["zh"], c["name"]["aurora"]["zh"], c["id"], x["theme"], x["rule"], x["detail"]))
    md += ["", "### Badges sampled from the swatch gradient (R2)", "",
           "| Theme | t | sample | OKLCH | fill (ΔL) | text | contrast | flags | soft style: tint, text (ΔL), contrast |",
           "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for tid in SPEC["themes"]:
        for b in data["badges"][tid]["row"]:
            flags = ", ".join(f for f, on in (("near error colour", b["nearBad"]), ("near success colour", b["nearGood"])) if on)
            s = b["soft"]
            md.append("| %s | %.1f | `%s` | %.3f %.3f %d | `%s` (%+.3f) | `%s` %s | %.2f | %s | `%s`, `%s` (%+.3f)%s, %.2f |" % (
                tid, b["t"], b["sample"], *b["sampleLch"], b["fill"], b["shift"], b["text"], b["on"], b["contrast"], flags,
                s["tint"], s["text"], s["shift"], " brown" if s["brown"] else "", s["contrast"]))
        for x in data["badges"][tid]["dropped"]:
            md.append("| %s | %.1f | `%s` | dropped: brown | | | | | |" % (tid, x["t"], x["sample"]))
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
        data = json.loads(out["values.json"])
        bad = [(o["id"], t) for o in data["options"] for t in SPEC["themes"]
               if not all(o[t]["pass"].values()) or o[t]["brown"] or o[t]["cobalt"] or o[t]["nearBad"]]
        bad += [(t, b["t"]) for t in SPEC["themes"] for b in data["badges"][t]["row"] if b["contrast"] < SPEC["thresholds"]["badge"] or is_brown(b["fill"])]
        if bad:
            sys.exit("proposal 0020 offers a value that fails a check: %s" % bad)
        print("proposal 0020 outputs are current; every offered accent and badge passes")
    else:
        for n, v in out.items():
            (HERE / n).write_text(v, encoding="utf-8")
        data = json.loads(out["values.json"])
        print("wrote", ", ".join(out), "| offered:", [o["id"] for o in data["options"]],
              "| not offered:", {c["id"]: sorted({x["rule"] for x in c["reasons"]}) for c in data["candidates"] if not c["offered"]},
              "| badges dropped:", {t: data["badges"][t]["dropped"] for t in SPEC["themes"]})
