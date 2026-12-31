#!/usr/bin/env python3
"""Reviewer's own check of a compiled directory. Shares no code with harness.py or
the attacker's measure.py, and never reads manifest.json.

    python3 -I own_measure.py compiled_dir [page ...]

For each page and each colour scheme it reports:
  fonts   which font files Chrome really used for the page's text
          (CSS.getPlatformFontsForNode), with glyph counts;
  stray   pixels outside every decoded image that are more than 12 (per channel,
          worst channel) from every straight blend between a palette text colour,
          or a palette background, and a palette background of the same scheme;
  names   role and name of every focusable control in Chrome's accessibility tree.
"""
import functools, http.server, io, json, sys, threading
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

PAL = {'light': {'bg': ['FFFFFF', 'F2F2F2'], 'fg': ['1A1A1A', '454545', '0B3D91', '5B2A86']},
       'dark': {'bg': ['121212', '1E1E1E'], 'fg': ['F2F2F2', 'C8C8C8', 'A8CBFF', 'DCC6F8']}}
def rgb(h): return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], dtype=np.float64)

def stray_mask(img, scheme):
    a = img.astype(np.float64)
    best = np.full(a.shape[:2], 1e9)
    ends = [rgb(x) for x in PAL[scheme]['fg'] + PAL[scheme]['bg']]
    for bg in map(rgb, PAL[scheme]['bg']):
        for e in ends:
            d = e - bg
            n = float(d @ d)
            t = np.zeros(a.shape[:2]) if n == 0 else np.clip(((a - bg) @ d) / n, 0, 1)
            proj = bg + t[..., None] * d
            best = np.minimum(best, np.abs(a - proj).max(axis=2))
    return best > 12

def main():
    root = sys.argv[1]; pages = sys.argv[2:] or ['/']
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=root)
    handler.log_message = lambda *a, **k: None
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = 'http://127.0.0.1:%d' % srv.server_address[1]
    out = {}
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome',
                              args=['--no-sandbox', '--disable-lcd-text', '--force-color-profile=srgb', '--hide-scrollbars'])
        for path in pages:
            for scheme in ('light', 'dark'):
                ctx = b.new_context(viewport={'width': 1280, 'height': 800}, color_scheme=scheme, device_scale_factor=1)
                pg = ctx.new_page(); pg.goto(base + path, wait_until='load')
                cdp = ctx.new_cdp_session(pg)
                cdp.send('DOM.enable'); cdp.send('CSS.enable')
                doc = cdp.send('DOM.getDocument', {'depth': -1})
                fonts = {}
                def walk(n):
                    kids = n.get('children', [])
                    if n.get('nodeType') == 1 and any(k.get('nodeType') == 3 and k.get('nodeValue', '').strip() for k in kids) or n.get('nodeName') == 'IMG':
                        try:
                            for f in cdp.send('CSS.getPlatformFontsForNode', {'nodeId': n['nodeId']})['fonts']:
                                fonts[f['familyName']] = fonts.get(f['familyName'], 0) + f['glyphCount']
                        except Exception:
                            pass
                    for k in kids: walk(k)
                walk(doc['root'])
                png = pg.screenshot(full_page=True)
                img = np.array(Image.open(io.BytesIO(png)).convert('RGB'))
                m = stray_mask(img, scheme)
                rects = pg.evaluate("""() => [...document.images].map(i => {const r=i.getBoundingClientRect();
                    return {x:r.left+scrollX,y:r.top+scrollY,w:r.width,h:r.height,ok:i.complete&&i.naturalWidth>0,alt:i.alt}})""")
                inside_broken = 0
                for r in rects:
                    x0, y0, x1, y1 = int(r['x']), int(r['y']), int(r['x'] + r['w']) + 1, int(r['y'] + r['h']) + 1
                    if r['ok']:
                        m[y0:y1, x0:x1] = False
                    else:
                        inside_broken += int(m[y0:y1, x0:x1].sum())
                ax = cdp.send('Accessibility.getFullAXTree')['nodes']
                names = [(n.get('role', {}).get('value'), n.get('name', {}).get('value'))
                         for n in ax if not n.get('ignored') and any(pr['name'] == 'focusable' and pr['value'].get('value') for pr in n.get('properties', []))
                         and n.get('role', {}).get('value') not in ('RootWebArea',)]
                out[path + ' ' + scheme] = {'fonts': fonts, 'stray_pixels': int(m.sum()), 'stray_in_undecoded_image_boxes': inside_broken,
                                            'page_px': [int(img.shape[1]), int(img.shape[0])],
                                            'undecoded_images': sum(1 for r in rects if not r['ok']),
                                            'controls': len(names),
                                            'names_codepoints': [[r, ' '.join('U+%04X' % ord(c) for c in (nm or '')[:6])] for r, nm in names][:14]}
                ctx.close()
        b.close()
    json.dump(out, sys.stdout, indent=1, ensure_ascii=True); print()

if __name__ == '__main__':
    main()
