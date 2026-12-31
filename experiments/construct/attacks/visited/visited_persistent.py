#!/usr/bin/env python3
"""Visited links with a real (persistent) profile, since an off-the-record
context never painted a link as visited. Clicks the link, comes back, and
reads the painted colour of each link to /other/ and its contrast."""
import json, os, sys, tempfile
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import measure as m
from playwright.sync_api import sync_playwright
srv, base = m.serve('/tmp/atk/visited')
res = {}
with sync_playwright() as p:
    for scheme in ('light', 'dark'):
        ctx = p.chromium.launch_persistent_context(tempfile.mkdtemp(), executable_path=m.CHROME, args=m.ARGS, headless=True,
                                                   viewport={'width': 1280, 'height': 900}, color_scheme=scheme, device_scale_factor=1, bypass_csp=True)
        page = ctx.new_page(); page.goto(base + '/')
        page.click('main a[href="/other/"]'); page.wait_for_load_state('load'); page.wait_for_timeout(500)
        page.click('main a[href="/"]'); page.wait_for_load_state('load'); page.wait_for_timeout(500)
        A = m.shot(page); page.add_style_tag(content=m.HIDE_TEXT); B = m.shot(page)
        rows = []
        for r in page.evaluate('''() => Array.from(document.querySelectorAll('a[href="/other/"]')).map(a => { const r = a.getBoundingClientRect();
                return {text: a.textContent, rect: [r.left+scrollX, r.top+scrollY, r.right+scrollX, r.bottom+scrollY]} })'''):
            l, t, rr, b = [int(v) for v in r['rect']]
            a, bb = A[t:b, l:rr].reshape(-1, 3), B[t:b, l:rr].reshape(-1, 3)
            ink = np.any(a != bb, axis=1); cr = m.contrast(a[ink], bb[ink]); i = int(np.argmax(cr))
            rows.append([r['text'], a[ink][i].tolist(), bb[ink][i].tolist(), round(float(cr.max()), 2)])
        third, _ = m.third_colour_mask(A, B, m.PAL[scheme]['fg'])
        res[scheme] = {'links [text, ink, behind, contrast]': rows, 'third_colour_pixels': int(third.sum())}
        ctx.close()
srv.shutdown()
json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'visited-persistent.json'), 'w'), indent=1)
print(json.dumps(res))
