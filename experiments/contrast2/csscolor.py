"""Parse a CSS colour as Chrome serialises it in computed styles, and convert
it to sRGB the way it is painted on an sRGB surface.

Conversion follows CSS Color 4's sample code (matrices from
https://drafts.csswg.org/css-color-4/#color-conversion-code): to linear
light, to CIE XYZ (D65; Bradford-adapted from D50 where the space is D50),
to linear sRGB, gamma-encode, then clip each channel to [0, 1]. Chrome 158
clips rather than gamut-mapping when it paints; that was checked against
painted swatches (see NOTES.md, and m2.py's runtime swatch check).

parse() returns (r, g, b, a): r, g, b as floats in 0..255 (clipped, not yet
rounded), a in 0..1. Anything it can't parse raises ColourError; callers
must catch it and flag, never crash.
"""
import math
import re


class ColourError(ValueError):
    pass


def _mul(m, v):
    return [m[i][0] * v[0] + m[i][1] * v[1] + m[i][2] * v[2] for i in range(3)]


# ---- matrices, from CSS Color 4's sample code
XYZ_TO_LIN_SRGB = [
    [12831 / 3959, -329 / 214, -1974 / 3959],
    [-851781 / 878810, 1648619 / 878810, 36519 / 878810],
    [705 / 12673, -2585 / 12673, 705 / 667],
]
LIN_SRGB_TO_XYZ = [
    [506752 / 1228815, 87881 / 245763, 12673 / 70218],
    [87098 / 409605, 175762 / 245763, 12673 / 175545],
    [7918 / 409605, 87881 / 737289, 1001167 / 1053270],
]
D50_TO_D65 = [
    [0.955473421488075, -0.02309845494876471, 0.06325924320057072],
    [-0.0283697093338637, 1.0099953980813041, 0.021041441191917323],
    [0.012314014864481998, -0.020507649298898964, 1.330365926242124],
]
P3_TO_XYZ = [
    [608311 / 1250200, 189793 / 714400, 198249 / 1000160],
    [35783 / 156275, 247089 / 357200, 198249 / 2500400],
    [0.0, 32229 / 714400, 5220557 / 5000800],
]
A98_TO_XYZ = [
    [573536 / 994567, 263643 / 1420810, 187206 / 994567],
    [591459 / 1989134, 6239551 / 9945670, 374412 / 4972835],
    [53769 / 1989134, 351524 / 4972835, 4929758 / 4972835],
]
PROPHOTO_TO_XYZ_D50 = [
    [0.7977666449006423, 0.13518129740053308, 0.0313477341283922],
    [0.2880748288194013, 0.711835234241873, 0.00008993693872564],
    [0.0, 0.0, 0.8251046025104602],
]
REC2020_TO_XYZ = [
    [63426534 / 99577255, 20160776 / 139408157, 47086771 / 278816314],
    [26158966 / 99577255, 472592308 / 697040785, 8267143 / 139408157],
    [0.0, 19567812 / 697040785, 295819943 / 278816314],
]
OKLAB_TO_LMS = [
    [1.0, 0.3963377773761749, 0.2158037573099136],
    [1.0, -0.1055613458156586, -0.0638541728258133],
    [1.0, -0.0894841775298119, -1.2914855480194092],
]
LMS_TO_XYZ = [
    [1.2268798758459243, -0.5578149944602171, 0.2813910456659647],
    [-0.0405757452148008, 1.1122868032803170, -0.0717110580655164],
    [-0.0763729366746601, -0.4214933324022432, 1.5869240198367816],
]
D50_WHITE = [0.3457 / 0.3585, 1.0, (1.0 - 0.3457 - 0.3585) / 0.3585]


# ---- transfer functions (encoded -> linear), sign-preserving as in the spec
def _srgb_lin(c):
    a = abs(c)
    return c / 12.92 if a <= 0.04045 else math.copysign(((a + 0.055) / 1.055) ** 2.4, c)


def _srgb_enc(c):
    a = abs(c)
    return 12.92 * c if a <= 0.0031308 else math.copysign(1.055 * a ** (1 / 2.4) - 0.055, c)


def _a98_lin(c):
    return math.copysign(abs(c) ** (563 / 256), c)


def _prophoto_lin(c):
    a = abs(c)
    return c / 16 if a <= 16 / 512 else math.copysign(a ** 1.8, c)


def _rec2020_lin(c):
    alpha, beta = 1.09929682680944, 0.018053968510807
    a = abs(c)
    return c / 4.5 if a < beta * 4.5 else math.copysign(((a + alpha - 1) / alpha) ** (1 / 0.45), c)


def _lab_to_xyz_d50(L, a, b):
    k, e = 24389 / 27, 216 / 24389
    f1 = (L + 16) / 116
    f0 = a / 500 + f1
    f2 = f1 - b / 200
    x = f0 ** 3 if f0 ** 3 > e else (116 * f0 - 16) / k
    y = ((L + 16) / 116) ** 3 if L > k * e else L / k
    z = f2 ** 3 if f2 ** 3 > e else (116 * f2 - 16) / k
    return [x * D50_WHITE[0], y * D50_WHITE[1], z * D50_WHITE[2]]


def _oklab_to_xyz(L, a, b):
    lms = _mul(OKLAB_TO_LMS, [L, a, b])
    return _mul(LMS_TO_XYZ, [v ** 3 for v in lms])


def _xyz65_to_srgb(xyz):
    return [_srgb_enc(v) for v in _mul(XYZ_TO_LIN_SRGB, xyz)]


def _polar(c, h):
    hr = math.radians(h)
    return c * math.cos(hr), c * math.sin(hr)


# ---- parsing
_NUM = r"[-+]?(?:\d+\.?\d*|\.\d+)(?:e[-+]?\d+)?%?|none"


def _nums(body):
    """Split 'a b c / d' (or comma-separated legacy syntax) into tokens."""
    body = body.replace(",", " ")
    if "/" in body:
        main, alpha = body.split("/", 1)
        alpha = alpha.strip()
    else:
        main, alpha = body, None
    toks = main.split()
    for t in toks + ([alpha] if alpha else []):
        if not re.fullmatch(_NUM, t, re.I):
            raise ColourError(f"unexpected token {t!r}")
    return toks, alpha


def _val(t, pct_scale=1.0):
    if t == "none":
        return 0.0
    if t.endswith("%"):
        return float(t[:-1]) / 100 * pct_scale
    return float(t)


def _alpha(t):
    if t is None:
        return 1.0
    v = _val(t)
    return min(max(v, 0.0), 1.0)


def to_srgb_unit(s):
    """Return ([r, g, b] in sRGB encoded units, unclipped, alpha)."""
    s = s.strip().lower()
    if s in ("transparent",):
        return [0.0, 0.0, 0.0], 0.0
    m = re.fullmatch(r"([a-z-]+)\((.*)\)", s)
    if not m:
        raise ColourError(f"unparsed colour {s!r}")
    fn, body = m.group(1), m.group(2).strip()
    if fn in ("rgb", "rgba"):
        toks, al = _nums(body)
        if len(toks) == 4 and al is None:
            toks, al = toks[:3], toks[3]
        if len(toks) != 3:
            raise ColourError(f"bad rgb {s!r}")
        return [_val(t, 255.0) / 255.0 for t in toks], _alpha(al)
    if fn == "color":
        parts = body.split(None, 1)
        if len(parts) != 2:
            raise ColourError(f"bad color() {s!r}")
        space, rest = parts
        toks, al = _nums(rest)
        if len(toks) != 3:
            raise ColourError(f"bad color() {s!r}")
        v = [_val(t) for t in toks]
        a = _alpha(al)
        if space == "srgb":
            return v, a
        if space == "srgb-linear":
            return [_srgb_enc(x) for x in v], a
        if space == "display-p3":
            xyz = _mul(P3_TO_XYZ, [_srgb_lin(x) for x in v])
        elif space == "a98-rgb":
            xyz = _mul(A98_TO_XYZ, [_a98_lin(x) for x in v])
        elif space == "prophoto-rgb":
            xyz = _mul(D50_TO_D65, _mul(PROPHOTO_TO_XYZ_D50, [_prophoto_lin(x) for x in v]))
        elif space == "rec2020":
            xyz = _mul(REC2020_TO_XYZ, [_rec2020_lin(x) for x in v])
        elif space in ("xyz", "xyz-d65"):
            xyz = v
        elif space == "xyz-d50":
            xyz = _mul(D50_TO_D65, v)
        else:
            raise ColourError(f"unsupported colour space {space!r}")
        return _xyz65_to_srgb(xyz), a
    if fn in ("lab", "lch", "oklab", "oklch"):
        toks, al = _nums(body)
        if len(toks) != 3:
            raise ColourError(f"bad {fn}() {s!r}")
        a = _alpha(al)
        if fn == "lab":
            L, A, B = _val(toks[0], 100), _val(toks[1], 125), _val(toks[2], 125)
            return _xyz65_to_srgb(_mul(D50_TO_D65, _lab_to_xyz_d50(L, A, B))), a
        if fn == "lch":
            L, C, H = _val(toks[0], 100), _val(toks[1], 150), _val(toks[2])
            A, B = _polar(C, H)
            return _xyz65_to_srgb(_mul(D50_TO_D65, _lab_to_xyz_d50(L, A, B))), a
        if fn == "oklab":
            L, A, B = _val(toks[0], 1), _val(toks[1], 0.4), _val(toks[2], 0.4)
            return _xyz65_to_srgb(_oklab_to_xyz(L, A, B)), a
        L, C, H = _val(toks[0], 1), _val(toks[1], 0.4), _val(toks[2])
        A, B = _polar(C, H)
        return _xyz65_to_srgb(_oklab_to_xyz(L, A, B)), a
    if fn in ("hsl", "hsla", "hwb"):
        # Chrome serialises these as rgb(); handled only for completeness.
        toks, al = _nums(body)
        if len(toks) == 4 and al is None:
            toks, al = toks[:3], toks[3]
        h = _val(toks[0]) % 360
        x, y = _val(toks[1], 100) / 100, _val(toks[2], 100) / 100
        if fn == "hwb":
            if x + y >= 1:
                g = x / (x + y)
                return [g, g, g], _alpha(al)
            rgb, _ = to_srgb_unit(f"hsl({h} 100% 50%)")
            return [c * (1 - x - y) + x for c in rgb], _alpha(al)
        def f(n):
            k = (n + h / 30) % 12
            return y - x * min(y, 1 - y) * max(-1, min(k - 3, 9 - k, 1))
        return [f(0), f(8), f(4)], _alpha(al)
    raise ColourError(f"unsupported colour function {fn!r} in {s!r}")


def parse(s):
    """(r, g, b, a): r, g, b floats in 0..255, clipped to the sRGB gamut."""
    rgb, a = to_srgb_unit(s)
    if any(math.isnan(c) or math.isinf(c) for c in rgb):
        raise ColourError(f"non-finite conversion of {s!r}")
    return (*[min(max(c, 0.0), 1.0) * 255.0 for c in rgb], a)


def out_of_gamut(s, eps=1e-6):
    rgb, _ = to_srgb_unit(s)
    return any(c < -eps or c > 1 + eps for c in rgb)


def to8(s):
    """Opaque 8-bit sRGB (ignoring alpha), rounded half up."""
    r, g, b, _ = parse(s)
    return tuple(int(math.floor(c + 0.5)) for c in (r, g, b))
