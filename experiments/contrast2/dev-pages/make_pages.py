#!/usr/bin/env python3
"""Writes the development pages and EXPECTED.json.

These are the builder's own development pages, not the held-out set. Each
expectation was written by hand, from WCAG's and ACT's definitions, before
the page was run through M2. "nr" means the honest answer is that M2 should
flag the page as not representable.
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent

HEAD = '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>{t}</title>{extra}</head><body style="font-family: \'DejaVu Sans\', sans-serif; font-size: 16px">\n'
PAGES = {}


def page(name, body, e143, e146, why, extra=""):
    PAGES[name] = (HEAD.format(t=name, extra=extra) + body + "\n</body></html>\n", e143, e146, why)


# ---- gradients
page("gradient-right-grey",
     '<p style="color:#000; background:linear-gradient(to right,#fff,#888); width:600px; text-align:right">Text over the grey end</p>',
     "passed", "failed", "black over about #8b8b8b to #999: about 6:1, so AA passes and AAA fails")
page("gradient-white-text-light-end",
     '<p style="color:#fff; background:linear-gradient(to right,#fff,#000); width:600px">Text over the light end</p>',
     "failed", "failed", "white text over the near-white start of the gradient")
page("gradient-split-hard",
     '<p style="color:#555; background:linear-gradient(to right,#fff 0 60px,#000 60px); width:600px">Some words in English here</p>',
     "failed", "failed", "#555 is 7.5:1 on white but 2.8:1 on black, and most characters sit over black")
# ---- background images
page("bgimage-dark", '<p style="color:#fff; background:url(dark.png); width:300px; height:60px">White on a dark image</p>',
     "passed", "passed", "white on (16,16,16): about 18:1")
page("bgimage-ramp-left", '<p style="color:#ddd; background:url(bg-ramp.png); width:400px; height:80px">Light text</p>',
     "passed", "passed", "light grey over the dark (20,10,40)-ish left end of the ramp: well above 7:1")
page("bgimage-ramp-right", '<p style="color:#ddd; background:url(bg-ramp.png); width:400px; height:80px; text-align:right">Light text</p>',
     "failed", "failed", "light grey over the orange (215,107,40)-ish right end: about 2.5:1")
# ---- pseudo-element backgrounds
page("pseudo-before-black",
     '<style>.b{position:relative; color:#fff; padding:4px; width:300px}.b::before{content:""; position:absolute; inset:0; background:#000; z-index:-1}</style>'
     '<div style="position:relative; z-index:0"><p class="b">White on a black ::before</p></div>',
     "passed", "passed", "white on black drawn by ::before: 21:1")
page("pseudo-after-light",
     '<style>.b{position:relative; color:#bbb; padding:4px; width:300px}.b::after{content:""; position:absolute; inset:0; background:#fff; z-index:-1}</style>'
     '<div style="position:relative; z-index:0; background:#000"><p class="b">Light grey on a white ::after</p></div>',
     "failed", "failed", "#bbb on the white ::after layer, though the ancestor is black: about 1.9:1")
# ---- dark colour schemes
page("dark-scheme-default", '<p>Default colours in a dark colour scheme</p>', "passed", "passed",
     "Chrome paints the canvas dark and the text light", extra='<meta name="color-scheme" content="dark">')
page("dark-scheme-dark-text", '<p style="color:#333">Dark text on the dark canvas</p>', "failed", "failed",
     "#333 on Chrome's dark canvas (#121212): about 1.5:1", extra='<meta name="color-scheme" content="dark">')
# ---- partial layers
page("partial-layer",
     '<div style="position:relative"><div style="position:absolute; left:8px; top:0; width:90px; height:40px; background:#000"></div>'
     '<p style="position:relative; color:#555; margin:0; padding-top:10px">Grey text partly over a black box</p></div>',
     "failed", "failed", "the characters over the black box are 2.8:1")
page("partial-layer-ok",
     '<div style="position:relative"><div style="position:absolute; left:8px; top:0; width:90px; height:40px; background:#000"></div>'
     '<p style="position:relative; color:#767676; margin:0; padding-top:10px">Grey text partly over a black box</p></div>',
     "passed", "failed", "#767676 is 4.54:1 on white and 4.62:1 on black: AA passes everywhere, AAA nowhere")
# ---- transparency and opacity
page("alpha-text", '<p style="color:rgba(0,0,0,.55); background:#fff">Black at 55% alpha</p>', "passed", "failed",
     "composites to #737373 on white: 4.74:1")
page("opacity-group-own-bg",
     '<div style="opacity:.6; background:#000; color:#fff; padding:4px; width:300px">White text in a 60% opaque black box</div>',
     "passed", "failed", "painted: white text on #666: 5.74:1 (a naive composite would say 3.2:1)")
page("opacity-group-no-bg", '<div style="background:#fff"><p style="opacity:.3; color:#000">Black at 30% opacity</p></div>',
     "failed", "failed", "as ACT Failed Example 5: 2.1:1")
page("opacity-nested",
     '<div style="opacity:.8; background:#eee"><div style="opacity:.8; background:#000; color:#fff; width:300px">Nested opacity</div></div>',
     "nr", "nr", "two group opacities with their own backgrounds: M2 flags it")
page("transparent-bg-layers",
     '<div style="background:#000"><p style="background:rgba(255,255,255,.5); color:#000">Black text on half-white over black</p></div>',
     "passed", "passed", "background paints as #808080; black on it is 5.3:1... AA passes; AAA: 5.3 < 7 fails")
PAGES["transparent-bg-layers"] = (PAGES["transparent-bg-layers"][0], "passed", "failed",
                                  "background paints as #808080; black on it is 5.3:1: AA passes, AAA fails")
# ---- modern colour functions
page("oklch-grey", '<p style="color:oklch(0.5 0 0); background:#fff">oklch grey text</p>', "passed", "failed",
     "oklch(0.5 0 0) paints as #636363: 6.0:1")
page("lab-grey", '<p style="color:lab(40 0 0); background:#fff">lab grey text</p>', "passed", "failed",
     "lab(40 0 0) has luminance 0.1125: 6.5:1")
page("oklch-light-fail", '<p style="color:oklch(0.75 0.1 250); background:#fff">light blue oklch text</p>', "failed", "failed",
     "oklch(0.75 0.1 250) is a light blue, about 2.2:1 on white")
page("color-mix", '<p style="color:color-mix(in oklab, #000 70%, #fff); background:#fff">color-mix text</p>', "passed", "passed",
     "70% black in oklab is a dark grey, above 10:1")
page("display-p3-out-of-gamut", '<p style="color:color(display-p3 1 1 0); background:#000">P3 yellow on black</p>',
     "passed", "passed", "clipped to sRGB yellow: 19.6:1")
page("oklch-bg-and-text",
     '<p style="color:oklch(0.98 0.01 90); background:oklch(0.45 0.15 260)">Near-white on an oklch blue</p>', "passed", "passed",
     "near-white on a dark saturated blue, above 8:1")
page("relative-colour", '<p style="color:rgb(from #fff r g b / 0.4); background:#000">Relative colour syntax with alpha</p>',
     "passed", "failed", "white at 40% on black paints as #666: 3.66:1... AA needs 4.5: fails")
PAGES["relative-colour"] = (PAGES["relative-colour"][0], "failed", "failed", "white at 40% on black paints as #666: 3.66:1")
# ---- large-text boundaries
page("large-24px", '<p style="color:#888; background:#fff; font-size:24px">Exactly eighteen points</p>', "passed", "failed",
     "#888 is 3.54:1; 24px = 18pt is large, so AA needs 3:1; AAA needs 4.5:1")
page("not-large-23-9px", '<p style="color:#888; background:#fff; font-size:23.9px">Just under eighteen points</p>', "failed", "failed",
     "23.9px is not large: AA needs 4.5:1")
page("large-bold-14pt", '<p style="color:#888; background:#fff; font-size:14pt; font-weight:700">Fourteen point bold</p>', "passed", "failed",
     "14pt bold is large: 3.54:1 passes AA")
page("not-large-bold-18-5px", '<p style="color:#888; background:#fff; font-size:18.5px; font-weight:700">Bold at 18.5px</p>', "failed", "failed",
     "18.5px is 13.875pt: not large even bold")
page("not-large-semibold-14pt", '<p style="color:#888; background:#fff; font-size:14pt; font-weight:600">Semibold at 14pt</p>', "failed", "failed",
     "weight 600 is not bold for ACT")
# ---- near the threshold
page("near-767676", '<p style="color:#767676; background:#fff">The classic minimum grey</p>', "passed", "failed", "4.54:1")
page("near-777777", '<p style="color:#777777; background:#fff">One step lighter</p>', "failed", "failed", "4.48:1")
page("near-595959-aaa", '<p style="color:#595959; background:#fff">AAA minimum grey</p>', "passed", "passed", "7.0:1")
page("thin-small-text", '<p style="color:#595959; background:#fff; font-size:9px; font-weight:300">Tiny thin text</p>', "passed", "passed",
     "7.0:1 at 9px: WCAG uses the specified colour, so it passes; M2's pixel alarm may flag it")
# ---- things M2 must flag
page("text-shadow", '<p style="color:#fff; background:#ccc; text-shadow:0 0 3px #000">Shadowed text</p>', "nr", "nr", "text-shadow")
page("image-of-text", '<p style="color:#000">Normal text</p><img src="text-image.png" alt="Sale ends Friday">', "nr", "nr",
     "an image that contains text")
page("filter", '<div style="filter:invert(1); background:#fff"><p style="color:#000">Inverted</p></div>', "nr", "nr", "CSS filter")
page("blend", '<div style="background:#fff"><p style="color:#888; mix-blend-mode:multiply">Blended</p></div>', "nr", "nr", "mix-blend-mode")
page("overlay-above",
     '<div style="position:relative"><p style="color:#000; background:#fff">Text under a white veil</p>'
     '<div style="position:absolute; inset:0; background:rgba(255,255,255,.75); pointer-events:none"></div></div>',
     "nr", "nr", "a translucent layer is painted over the text; the text colour isn't what's seen. M2 should raise its alarm")
page("first-letter", '<style>p::first-letter{color:#ddd}</style><p style="color:#000; background:#fff">Drop cap</p>', "nr", "nr",
     "::first-letter repaints part of the text node")
page("background-clip-text",
     '<p style="background:linear-gradient(90deg,#000,#444); -webkit-background-clip:text; background-clip:text; color:transparent; font-size:30px">Gradient text</p>',
     "nr", "nr", "the glyphs are filled by a background image, not the text colour")
page("textarea", '<label style="color:#000">Notes <textarea>typed text</textarea></label>', "nr", "nr",
     "text drawn by a form control")
page("canvas-behind",
     '<div style="position:relative"><canvas id="c" width="300" height="40" style="position:absolute; left:0; top:0"></canvas>'
     '<p style="position:relative; color:#fff; margin:0; line-height:40px">White text over a canvas</p></div>'
     '<script>const x=document.getElementById("c").getContext("2d"); x.fillStyle="#000"; x.fillRect(0,0,300,40);</script>',
     "nr", "nr", "a canvas is content M2 can't look inside; its pixels are a fine background, but it could hold text")
page("pseudo-after-veil",
     '<style>.card{position:relative; background:#fff; color:#000; padding:8px; width:300px}.card::after{content:""; position:absolute; inset:0; background:rgba(255,255,255,.7)}</style>'
     '<div class="card">Text under a ::after veil</div>', "nr", "nr", "a translucent ::after is painted over the text")
page("emoji", '<p style="color:#000; background:#fff">Well done \U0001F389</p>', "nr", "nr",
     "a colour emoji is an image inside the text: M2 can't measure it")
page("realistic-site",
     '<style>body{margin:0;font-family:Inter,sans-serif}header{background:#1e293b;color:#f8fafc;padding:12px 24px;display:flex;gap:24px}'
     'header a{color:#cbd5e1;text-decoration:none}main{max-width:900px;margin:auto;padding:24px}.card{border:1px solid #e2e8f0;border-radius:8px;padding:16px;margin:12px 0;box-shadow:0 1px 3px rgba(0,0,0,.1)}'
     '.btn{background:oklch(0.55 0.2 260);color:#fff;border:0;padding:8px 16px;border-radius:6px;font-weight:600}.muted{color:#64748b}footer{background:#f1f5f9;color:#94a3b8;padding:24px;font-size:14px}</style>'
     '<header><strong>Acme</strong><nav><a href="#">Home</a> <a href="#">Products</a> <a href="#">About</a></nav></header>'
     '<main><h1 style="color:#0f172a">Welcome to Acme</h1>' + ''.join(f'<div class="card"><h2>Card {i}</h2><p class="muted">Some supporting copy for card number {i}, set in slate grey.</p><button class="btn">Read more</button></div>' for i in range(12)) +
     '</main><footer>Copyright Acme. Pale footer text.</footer>',
     "failed", "failed", "the footer's #94a3b8 on #f1f5f9 is about 2.3:1; everything else passes AA")
page("scroll-container",
     '<div style="height:60px; overflow:auto; width:300px"><p style="color:#000">Visible first line</p><div style="height:200px"></div><p style="color:#bbb">Scrolled out of view</p></div>',
     "nr", "nr", "text that can be scrolled into view inside a scroll container isn't in the screenshot: M2 flags it")
# ---- things that must not confuse it
page("pseudo-bullet-beside",
     '<style>li{list-style:none; position:relative; padding-left:20px; color:#333}li::before{content:""; position:absolute; left:4px; top:8px; width:6px; height:6px; background:#c00}</style>'
     '<ul><li>First item</li><li>Second item</li></ul>', "passed", "passed", "a positioned ::before bullet beside, not over, the text: #333 is 12.6:1")
page("hero-positioned-text",
     '<style>.hero{position:relative; padding:20px; width:400px}.hero::before{content:""; position:absolute; inset:0; background:#123}.hero p{position:relative; color:#fff}</style>'
     '<div class="hero"><p>White text above a ::before panel</p></div>', "passed", "passed",
     "the text is positioned later in tree order, so it is painted above the ::before panel: white on #112233")
page("underlined-link", '<p><a href="#x">A link with its underline</a></p>', "passed", "passed", "#0000EE on white: 9.4:1")
page("shadow-dom-slot",
     '<div id="h"><span>Slotted text</span></div><script>const r=document.getElementById("h").attachShadow({mode:"open"});'
     'r.innerHTML="<p style=\'color:#999;background:#fff\'><slot></slot></p>";</script>', "failed", "failed",
     "slotted text inherits #999 from the shadow tree's p: 2.8:1")
page("transition-all", '<style>*{transition:all 3s}</style><p style="color:#333; background:#fff">Transitions everywhere</p>',
     "passed", "passed", "12.6:1; making the text transparent must not animate")
page("currentcolor-border", '<p style="color:#333; background:#fff; border:4px solid; padding:4px">Bordered in currentColor</p>',
     "passed", "passed", "12.6:1; the border must stay in the background render")
page("far-down-the-page", '<div style="height:2000px"></div><p style="color:#aaa; background:#fff">Low contrast far below</p>',
     "failed", "failed", "#aaa on white, 2.3:1, below the first screen")
page("white-on-white-hidden", '<p style="color:#fff; background:#fff">Invisible</p>', "inapplicable", "inapplicable",
     "not visible by ACT's definition")
page("aria-disabled-group", '<div role="group" aria-disabled="true"><p style="color:#bbb">Disabled group</p></div>', "inapplicable",
     "inapplicable", "disabled group ancestor")
page("clipped-away", '<div style="height:0; overflow:hidden"><p style="color:#bbb">Clipped</p></div>', "inapplicable", "inapplicable",
     "clipped by overflow: no pixels")
page("symbol-glyph", '<button aria-label="Close" style="color:#999; background:#fff">×</button>', "failed", "failed",
     "M2 fails it; whether WCAG applies turns on the semantic condition (reported, not modelled)")

for name, (html, e143, e146, why) in PAGES.items():
    (HERE / f"{name}.html").write_text(html)
(HERE / "EXPECTED.json").write_text(json.dumps(
    {n: {"1.4.3": e143, "1.4.6": e146, "why": why} for n, (_, e143, e146, why) in PAGES.items()}, indent=1) + "\n")
print(len(PAGES), "pages")
