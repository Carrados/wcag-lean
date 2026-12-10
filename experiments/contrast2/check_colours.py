#!/usr/bin/env python3
"""Development check: csscolor.parse against swatches Chrome paints (16 fixed and 150 seeded-random colours in
every CSS Color 4 space). Prints every mismatch. Not part of the model; M2 repeats this check at run time per page."""
import sys, io, random, numpy as np
from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent))
import csscolor
from playwright.sync_api import sync_playwright
from PIL import Image
random.seed(1)
cols = ["oklch(0.5 0 0)","oklch(0.7 0.3 30)","oklch(0.6 0.25 150)","oklab(0.5 0.1 -0.1)","lab(50 80 -60)","lch(60 120 40)","color(display-p3 1 0 0)","color(srgb-linear 0.2 0.5 0.9)","color(xyz-d65 0.3 0.2 0.5)","color(xyz-d50 0.3 0.2 0.5)","color(rec2020 0.9 0.1 0.1)","color(a98-rgb 0.2 0.9 0.3)","color(prophoto-rgb 0.4 0.3 0.8)","color-mix(in oklch, red, blue)","color-mix(in lab, #767676, white 10%)","oklch(0.4 0.1 200 / 0.5)"]
for _ in range(150):
    k = random.choice(['oklch','oklab','lab','lch','p3','lin','xyz','xyz50','rec','a98','pro','mix'])
    r = lambda a,b: round(random.uniform(a,b),4)
    cols.append({'oklch':f"oklch({r(0,1)} {r(0,0.2)} {r(0,360)})",'oklab':f"oklab({r(0,1)} {r(-.2,.2)} {r(-.2,.2)})",
     'lab':f"lab({r(0,100)} {r(-60,60)} {r(-60,60)})",'lch':f"lch({r(0,100)} {r(0,60)} {r(0,360)})",'p3':f"color(display-p3 {r(0,1)} {r(0,1)} {r(0,1)})",
     'lin':f"color(srgb-linear {r(0,1)} {r(0,1)} {r(0,1)})",'xyz':f"color(xyz {r(0,.9)} {r(0,.9)} {r(0,.9)})",'xyz50':f"color(xyz-d50 {r(0,.9)} {r(0,.9)} {r(0,.9)})",
     'rec':f"color(rec2020 {r(0,1)} {r(0,1)} {r(0,1)})",'a98':f"color(a98-rgb {r(0,1)} {r(0,1)} {r(0,1)})",'pro':f"color(prophoto-rgb {r(0,1)} {r(0,1)} {r(0,1)})",
     'mix':f"color-mix(in oklch, #{random.randrange(16**6):06x}, #{random.randrange(16**6):06x} {random.randrange(101)}%)"}[k])
html = "<body style='margin:0;background:#fff'>" + "".join(f"<div style='width:8px;height:8px;background-color:{c}'></div>" for c in cols)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    pg = b.new_page(viewport={'width':50,'height':len(cols)*8}, device_scale_factor=1)
    pg.set_content(html)
    cs = pg.evaluate("Array.from(document.querySelectorAll('div')).map(d=>getComputedStyle(d).backgroundColor)")
    img = np.asarray(Image.open(io.BytesIO(pg.screenshot())).convert('RGB')).astype(int)
    worst=0; bad=0
    for i,(c,s) in enumerate(zip(cols,cs)):
        px = img[i*8+4, 4]
        R,G,B,A = csscolor.parse(s)
        pred = [round(R*A+255*(1-A)), round(G*A+255*(1-A)), round(B*A+255*(1-A))]
        d = max(abs(px-np.array(pred)))
        worst=max(worst,d)
        if d>0: bad+=1; print(d, c, s, px.tolist(), pred, csscolor.out_of_gamut(s))
    print('n',len(cols),'mismatches',bad,'worst',worst)
