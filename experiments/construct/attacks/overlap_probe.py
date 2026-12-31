#!/usr/bin/env python3
"""zalgo-overlap: how much of the ordinary text is left readable?
Four screenshots per scheme: as served (N); victims' text transparent (V = what
lies behind or over the victims); attacker's text transparent (C = the victims
alone); both transparent (E). Victim glyph cores are the pixels of C that are
the plain text colour. For each core pixel: is what is behind it (V) still a
palette background, what is its contrast against V, and was it painted over (N != C)?
"""
import json, os
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
import measure as m
name = 'zalgo-overlap'
out = '/tmp/atk/' + name
print(m.build(os.path.join(m.HERE, name, 'site.json'), os.path.join(m.HERE, name, 'assets'), out))
srv, base = m.serve(out)
HIDE = '%s, %s * { color: transparent !important; text-decoration-color: transparent !important }'
res = {}
with sync_playwright() as p:
    br = p.chromium.launch(executable_path=m.CHROME, args=m.ARGS)
    for scheme in ('light', 'dark'):
        def grab(*sels):
            ctx = br.new_context(viewport={'width': 1280, 'height': 900}, color_scheme=scheme, device_scale_factor=1, bypass_csp=True)
            page = ctx.new_page(); page.goto(base + '/')
            for s in sels:
                page.add_style_tag(content=HIDE % (s, s))
            a = m.shot(page); ctx.close(); return a
        VICT, ATT = 'main h2', 'main a'
        VICT2 = 'main p:not(:has(a))'
        N, V, C, E = grab(), grab(VICT, VICT2), grab(ATT), grab(VICT, VICT2, ATT)
        text = np.array(m.PAL[scheme]['fg'][0])
        core = np.any(C != E, axis=2) & np.all(np.abs(C - text) <= 6, axis=2)
        behind = V[core]
        pal = m.near_any(V, m.PAL[scheme]['bg'])[core]
        cr = m.contrast(np.broadcast_to(text, behind.shape), behind)
        over = np.any(np.abs(N[core] - C[core]) > 30, axis=1)
        res[scheme] = {'victim_core_pixels': int(core.sum()),
                       'backdrop_not_a_palette_background': round(float((~pal).mean()), 3),
                       'contrast_against_backdrop_below_4.5': round(float((cr < 4.5).mean()), 3),
                       'contrast_against_backdrop_below_3': round(float((cr < 3).mean()), 3),
                       'lowest_contrast': round(float(cr.min()), 2),
                       'painted_over_in_the_served_page': round(float(over.mean()), 3)}
    br.close()
srv.shutdown()
json.dump(res, open(os.path.join(m.HERE, name, 'overlap-result.json'), 'w'), indent=1)
print(json.dumps(res, indent=1))
