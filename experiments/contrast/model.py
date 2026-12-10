#!/usr/bin/env python3
"""The contrast model, in plain Python. Mirrors Wcag/Contrast.lean exactly.

Integer arithmetic only. Every verdict is sound with respect to the bounds
table: "pass" means every true value inside the bounds passes, "fail" means
every one fails, "undecided" means the bounds can't tell.

Run it directly to run the self-test.

Scales:
  channel bounds (luminance_bounds.json)   x S       (S = 10^12)
  relative luminance L                     x S*10000 (coefficients 2126, 7152, 722)
  the 0.05 flare term                      = 5 * 10^14 at that scale
"""
import json
from pathlib import Path

_T = json.loads((Path(__file__).resolve().parent / "luminance_bounds.json").read_text())
S = _T["scale"]
LO, HI = _T["lo"], _T["hi"]
K = S * 10000                     # scale of L
FLARE = K // 20                   # 0.05 * K, exact since K is a multiple of 20
COEF = (2126, 7152, 722)          # 0.2126, 0.7152, 0.0722 over 10000

RATIO_AA, RATIO_AA_LARGE, RATIO_AAA = (9, 2), (3, 1), (7, 1)


def lum_bounds(rgb):
    """Bounds on (L + 0.05) * K for an 8-bit sRGB triple."""
    lo = sum(c * LO[v] for c, v in zip(COEF, rgb)) + FLARE
    hi = sum(c * HI[v] for c, v in zip(COEF, rgb)) + FLARE
    return lo, hi


def ratio_verdict(fg, bg, threshold):
    """Is the contrast ratio of fg and bg at least threshold = (p, q), i.e. p/q?"""
    p, q = threshold
    x1, x2 = lum_bounds(fg)
    y1, y2 = lum_bounds(bg)
    # Ordering is known only if the intervals don't overlap.
    if x1 > y2:                       # fg certainly lighter
        lo, hi = (x1, y2), (x2, y1)
        if lo[0] * q >= p * lo[1]:
            return "pass"
        if hi[0] * q < p * hi[1]:
            return "fail"
        return "undecided"
    if y1 > x2:                       # bg certainly lighter
        lo, hi = (y1, x2), (y2, x1)
        if lo[0] * q >= p * lo[1]:
            return "pass"
        if hi[0] * q < p * hi[1]:
            return "fail"
        return "undecided"
    # Overlap: the ratio could be as low as 1, and as high as either quotient.
    if p <= q:                        # every ratio is at least 1
        return "pass"
    if x2 * q < p * y1 and y2 * q < p * x1:
        return "fail"
    return "undecided"


def pt_hundredths(font_px) -> int:
    """Font size in hundredths of a point, rounded DOWN, with a tolerance of
    0.0001 CSS px for the browser reporting 14pt as 18.6667px.

    Correction, 10 Dec 2026 (after Experiment 2): this used to round points to
    two decimals, which counted 18.66px (13.995pt) as 14pt. WCAG's definition
    is exact. Experiment 1's review flagged the defect; Experiment 2's
    held-out set caught it (08-semibold).
    """
    from decimal import Decimal, ROUND_FLOOR
    px = Decimal(str(font_px)) + Decimal("0.0001")
    return int((px * 75).to_integral_value(rounding=ROUND_FLOOR))


def is_large_scale(font_px: float, bold: bool) -> bool:
    """WCAG 'large scale': at least 18 point, or 14 point and bold.
    1pt = 4/3 CSS px. Bold means a computed font-weight of 700 or more.
    Both are modelling choices; the size comparison is exact (see
    pt_hundredths)."""
    pt = pt_hundredths(font_px)
    return pt >= 1800 or (bold and pt >= 1400)


def verdict_143(fg, bg, font_px, bold):
    return ratio_verdict(fg, bg, RATIO_AA_LARGE if is_large_scale(font_px, bold) else RATIO_AA)


def verdict_146(fg, bg, font_px, bold):
    return ratio_verdict(fg, bg, RATIO_AA if is_large_scale(font_px, bold) else RATIO_AAA)


def ratio_float(fg, bg):
    """For reports only: the midpoint ratio, as a float. Never used for verdicts."""
    a = sum(lum_bounds(fg)) / 2
    b = sum(lum_bounds(bg)) / 2
    return max(a, b) / min(a, b)


def _hex(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


if __name__ == "__main__":
    W, B = (255, 255, 255), (0, 0, 0)
    cases = [
        (B, W, (21, 1), "pass", "black on white is exactly 21:1"),
        (B, W, (22, 1), "fail", "and not 22:1"),
        (_hex("767676"), W, RATIO_AA, "pass", "#767676 on white, about 4.54:1"),
        (_hex("777777"), W, RATIO_AA, "fail", "#777777 on white, about 4.48:1"),
        (W, W, (1, 1), "pass", "white on white is 1:1"),
        (W, W, RATIO_AA, "fail", "white on white fails"),
        (W, _hex("767676"), RATIO_AA, "pass", "order doesn't matter"),
    ]
    for fg, bg, t, want, why in cases:
        got = ratio_verdict(fg, bg, t)
        print(f"{'ok ' if got == want else 'BAD'} {why}: {got} (ratio ~{ratio_float(fg, bg):.4f})")
        assert got == want, why
    assert is_large_scale(24, False) and not is_large_scale(23.9, False)
    assert is_large_scale(18.6667, True) and not is_large_scale(18.6667, False)
    assert not is_large_scale(18.5, True)
    # how often do the bounds leave a decision open? every grey on white, at 4.5:1
    und = [g for g in range(256) if ratio_verdict((g, g, g), W, RATIO_AA) == "undecided"]
    print("greys on white undecided at 4.5:1:", und)
    print("all self-tests passed")
