"""Colour arithmetic and theme derivation for decision 0020."""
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


def derive_tokens(theme, policy, flags):
    """Derive a theme's extra tokens and validate its declared and derived accent."""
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
        tags = policy["tags"]
        text_name = tags["text"][tid]
        text = tok[text_name]
        stops = swatch_stops(theme)
        if len(stops) < 3:
            raise DerivationError(f"{tid} swatch {theme['swatch']}: expected at least three hex stops for gradient tags")
        for i in range(tags["count"]):
            name = f"g{i + 1}"
            sample = along(stops, i / (tags["count"] - 1))
            value = nearest(sample, lambda x: contrast(x, text) >= th["tag"], tags["step"], tags["maxShift"])
            if value is None:
                ratio = contrast(sample, text)
                raise DerivationError(
                    f"{tid} {name} {sample} against {text_name} {text} (ratio {ratio:.4f}:1): "
                    f"contrast below {th['tag']:g}:1; no passing lightness adjustment"
                )
            check(name, value, "on-g", text, th["tag"])
            check("on-g", text, name, value, th["tag"])
            derived[name] = value
        derived["on-g"] = text
    return derived
