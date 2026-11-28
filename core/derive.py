"""Colour arithmetic and theme derivation for decisions 0020 and 0021."""
import math
import re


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


def contrast(a, b):
    la, lb = sorted((sum(k * _lin(x) for k, x in zip((0.2126, 0.7152, 0.0722), rgb(c))) for c in (a, b)), reverse=True)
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


def delta_e(a, b):
    return math.dist(_oklab(rgb(a)), _oklab(rgb(b)))


def nearest(hx, ok, step, max_shift):
    """Search lightness changes in order of absolute size; check the emitted hex colour."""
    L, C, h = oklch(hx)
    for i in range(math.floor(max_shift / step) + 1):
        for d in ((0.0,) if i == 0 else (-i * step, i * step)):
            if 0 <= L + d <= 1:
                x = from_oklch(L + d, C, h) if d else hx
                if ok(x):
                    return x
    return None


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


# ---------- the theme's own colours and the muddy check ----------
def swatch_stops(theme):
    return re.findall(r"#[0-9a-fA-F]{6}", theme["swatch"])


def along(stops, t):
    """The colour at position t (0-1) of a CSS gradient of hex stops, which browsers interpolate in gamma-encoded sRGB."""
    x = t * (len(stops) - 1)
    k = min(int(x), len(stops) - 2)
    return mix(stops[k + 1], stops[k], x - k)


def theme_colours(theme, names):
    """The theme's own colours under the names given: a token, 'swatch' (its stops) or 'vol' (the Volume card's colours)."""
    out = []
    for n in names:
        if n == "swatch":
            out += swatch_stops(theme)
        elif n == "vol":
            out += re.findall(r"#[0-9a-fA-F]{6}", theme["tokens"]["vol"])
        else:
            out.append(theme["tokens"][n])
    return out


def olive_allowed(theme, a):
    return [c for c in theme_colours(theme, a["from"])
            if oklch(c)[0] >= a["minL"] and oklch(c)[1] >= a["minRel"] * cmax(oklch(c)[0], oklch(c)[2])]


def muddy_kind(theme, hx, rule):
    """'olive', 'dark' or 'dull' when the colour is muddy by the rule in derive.json, else None."""
    ol = rule["olive"]
    L, C, h = oklch(hx)
    if ol["hue"][0] <= h <= ol["hue"][1] and C >= ol["minChroma"]:
        if not any(delta_e(hx, a) <= ol["allow"]["maxDeltaE"] for a in olive_allowed(theme, ol["allow"])):
            return "olive"
    if C < rule["minChroma"]:
        return None
    k = next((b["cusp"] for b in rule["dark"] if b["hue"][0] <= h <= b["hue"][1]), None)
    if k is not None and L < rule["darkBelowL"] and L < k * cusp_l(h):
        return "dark"
    if rule["dullHue"][0] <= h <= rule["dullHue"][1] and L < rule["relBelowL"] and C < rule["relChroma"] * cmax(L, h):
        return "dull"
    return None


class DerivationError(ValueError):
    """A theme derivation or validation failed."""


def require_keys(data, schema, path="derive"):
    """Check required keys recursively against the bundled policy schema."""
    if schema.get("type") == "object":
        if not isinstance(data, dict):
            raise DerivationError(f"{path}: expected an object")
        for key in schema["required"]:
            if key not in data:
                raise DerivationError(f"missing required key {path}.{key}")
        for key, child in schema["properties"].items():
            if key in data:
                require_keys(data[key], child, f"{path}.{key}")
    elif schema.get("type") == "array":
        if not isinstance(data, list):
            raise DerivationError(f"{path}: expected an array")
        for i, item in enumerate(data):
            require_keys(item, schema["items"], f"{path}[{i}]")


def derive_tokens(theme, policy, flags, report=None):
    """Derive a theme's extra tokens and validate its declared and derived accent.

    report, when given, is a list that receives one record per derived gradient tag (decision 0021)."""
    tid, tok = theme["id"], theme["tokens"]
    th, surfaces = policy["thresholds"], policy["surfaces"]
    derived = {}

    def check(name, value, against, other, threshold):
        ratio = contrast(value, other)
        context = f"{tid} {name} {value} against {against} {other} (ratio {ratio:.4f}:1)"
        kind = muddy_kind(theme, value, policy["muddy"])
        if kind:
            raise DerivationError(f"{context}: muddy ({kind})")
        if ratio < threshold:
            raise DerivationError(f"{context}: contrast below {threshold:g}:1")

    # Report a muddy signal against its foreground before testing the contrast of the pair.
    check("signal", tok["signal"], "on-signal", tok["on-signal"], th["on"])
    check("on-signal", tok["on-signal"], "signal", tok["signal"], th["on"])
    for surface in surfaces["fill"]:
        check("signal", tok["signal"], surface, tok[surface], th["fill"])
    for surface in surfaces["text"]:
        check("signal-ink", tok["signal-ink"], surface, tok[surface], th["link"])

    if flags["mark"]:
        derived["mark"] = mix(tok["signal"], tok["app"], policy["mark"]["mix"])
        check("mark", derived["mark"], "ink", tok["ink"], th["mark"])
    if flags["tags"]:
        derived.update(derive_tags(theme, policy, check, report))
    return derived


# ---------- gradient tags (decision 0021) ----------
def _lightness_fit(L, C, h, ok, step):
    """The colour at chroma C and hue h whose lightness is nearest L (in steps of step), inside sRGB and passing ok.

    Returns (hex or None, inside): inside is False when chroma C fits sRGB at no lightness, i.e. it is above
    the sRGB maximum of hue h."""
    inside = False
    for i in range(math.ceil(1 / step) + 1):
        for d in ((0.0,) if i == 0 else (-i * step, i * step)):
            x = L + d
            if 0 <= x <= 1 and _inside(_oklch_lin(x, C, h)):
                inside = True
                hx = hexa(_gam(min(1, max(0, v))) for v in _oklch_lin(x, C, h))
                if ok(hx):
                    return hx, True
    return None, inside


def raise_chroma(hx, h, ok, accept, step, chroma_step):
    """Raise chroma from the colour's own at hue h in chroma_step steps, refitting lightness to keep ok,
    until accept holds. Returns (hex, chroma raise), or None once the chroma is above the sRGB maximum."""
    L, c0, _ = oklch(hx)
    k = 0
    while True:
        x, inside = _lightness_fit(L, c0 + k * chroma_step, h, ok, step)
        if not inside:
            return None
        if x is not None and accept(x):
            return x, k * chroma_step
        k += 1


def unmuddy(theme, hx, ok, policy):
    """Correct a muddy colour: raise chroma; only if still muddy at the sRGB maximum, turn hue toward red
    one degree at a time, chroma again raised from the colour's own.
    Returns (hex or None, chroma raise, turn in degrees, muddy kind before correction or None)."""
    rule, tags = policy["muddy"], policy["tags"]
    kind = muddy_kind(theme, hx, rule)
    if kind is None:
        return hx, 0.0, 0, None
    h = oklch(hx)[2]
    for turn in range(tags["maxTurn"] + 1):
        got = raise_chroma(hx, (h - turn) % 360, ok, lambda x: muddy_kind(theme, x, rule) is None,
                           tags["step"], tags["chromaStep"])
        if got:
            return got[0], got[1], turn, kind
    return None, 0.0, tags["maxTurn"], kind


def derive_tags(theme, policy, check, report=None):
    """The dark and light gradient tag rows of a theme with tags (decision 0021), checked.

    report, when given, receives one record per tag: the sample, both rows' values and contrasts, and the
    corrections that fired (muddy kind, chroma raise, hue turn, chroma raise for distinctness on the dark fill or the light text)."""
    tid, th, tags, rule = theme["id"], policy["thresholds"], policy["tags"], policy["muddy"]
    stops = swatch_stops(theme)
    if len(stops) < 3:
        raise DerivationError(f"{tid} swatch {theme['swatch']}: expected at least three hex stops for gradient tags")
    white, soft, tag, n = tags["dark"]["text"], tags["soft"], th["tag"], tags["count"]
    dark, fills, inks, records = [], [], [], []

    def fail(name, value, against, other, why):
        ratio = contrast(value, other)
        raise DerivationError(f"{tid} {name} {value} against {against} {other} (ratio {ratio:.4f}:1): {why}")

    def correct(name, value, ok, against, other, fired):
        fixed, chroma, turn, kind = unmuddy(theme, value, ok, policy)
        if fixed is None:
            fail(name, value, against, other, f"muddy ({kind}); no correction within {tags['maxTurn']} degrees")
        if kind:
            fired.update({"muddy": kind, "from": value, "chroma": chroma, "turn": turn})
        return fixed

    def separate(name, value, prev, ok, against, other, fired):
        if delta_e(value, prev) >= tags["minDeltaE"]:
            return value
        got = raise_chroma(value, oklch(value)[2], ok,
                           lambda x: delta_e(x, prev) >= tags["minDeltaE"] and muddy_kind(theme, x, rule) is None,
                           tags["step"], tags["chromaStep"])
        if got is None:
            fail(name, value, against, other,
                 f"closer than {tags['minDeltaE']:g} (OKLab) to its neighbour {prev}; no separation within the sRGB maximum")
        fired.update({"separated_from": value, "separation_chroma": got[1]})
        return got[0]

    for i in range(n):
        name = f"g{i + 1}"
        sample = along(stops, i / (n - 1))
        C, h = oklch(sample)[1:]
        fired = {"dark": {}, "ink": {}, "soft": {}}

        # Dark row: the sample moved in lightness until white text passes.
        ok_dark = lambda x: contrast(white, x) >= tag
        g = nearest(sample, ok_dark, tags["step"], tags["maxShift"])
        if g is None:
            fail(name, sample, "on-g", white, f"contrast below {tag:g}:1; no passing lightness adjustment")
        g = correct(name, g, ok_dark, "on-g", white, fired["dark"])
        if dark:
            g = separate(name, g, dark[-1], ok_dark, "on-g", white, fired["dark"])
        dark.append(g)

        # Light row: a pale tint of the sample, with a dark text of the sample's hue.
        f = from_oklch(soft["fillL"], min(C * soft["fillChroma"], cmax(soft["fillL"], h)), h)
        t0 = from_oklch(soft["textL"], min(C, cmax(soft["textL"], h)), h)
        ok_ink = lambda x: contrast(x, f) >= tag
        t = nearest(t0, ok_ink, tags["step"], tags["maxShift"])
        if t is None:
            fail(f"{name}-ink", t0, f"{name}-soft", f, f"contrast below {tag:g}:1; no passing lightness adjustment")
        t = correct(f"{name}-ink", t, ok_ink, f"{name}-soft", f, fired["ink"])
        # The light row's distinctness is measured on its texts: its pale fills sit too close together for it.
        if inks:
            t = separate(f"{name}-ink", t, inks[-1], ok_ink, f"{name}-soft", f, fired["ink"])
        ok_fill = lambda x: contrast(t, x) >= tag
        f = correct(f"{name}-soft", f, ok_fill, f"{name}-ink", t, fired["soft"])
        fills.append(f)
        inks.append(t)
        records.append({"theme": tid, "k": i + 1, "sample": sample, "g": g, "on-g": white,
                        "dark_ratio": contrast(white, g), "soft": f, "ink": t, "soft_ratio": contrast(t, f),
                        "fired": fired})

    # Every pair passes contrast and is not muddy; neighbours are distinct (dark row: fills; light row: texts).
    for i in range(n):
        name = f"g{i + 1}"
        check(name, dark[i], "on-g", white, tag)
        check(f"{name}-ink", inks[i], f"{name}-soft", fills[i], tag)
        check(f"{name}-soft", fills[i], f"{name}-ink", inks[i], tag)
        for row, suffix in ((dark, ""), (inks, "-ink")):
            if i and delta_e(row[i], row[i - 1]) < tags["minDeltaE"]:
                ratio = delta_e(row[i], row[i - 1])
                raise DerivationError(f"{tid} g{i + 1}{suffix} {row[i]} against g{i}{suffix} {row[i - 1]} "
                                      f"(delta E {ratio:.4f}): closer than {tags['minDeltaE']:g} (OKLab)")
    if report is not None:
        report.extend(records)
    out = {f"g{i + 1}": dark[i] for i in range(n)}
    out["on-g"] = white
    out.update({f"g{i + 1}-soft": fills[i] for i in range(n)})
    out.update({f"g{i + 1}-ink": inks[i] for i in range(n)})
    return out
