#!/usr/bin/env python3
"""Scan every character check.py would accept as 'visible' painted text
(category L, N, P or S, not in INVISIBLE, not in COLOUR_GLYPH_RANGES), drawn
by Chrome with the frozen stylesheet's font settings, for:
  - colour: pixels that are not grey (a colour font ignoring the text colour)
  - blank: no ink at all (an 'invisible' character that counts as a name)
Skips CJK ideographs, Hangul syllables, Tangut, Khitan, Nushu (one glyph style each).
Writes scan.json.   python3 scan.py [lang]
"""
import io, json, os, sys, unicodedata, functools, http.server, threading
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..'))
import check
LANG = sys.argv[1] if len(sys.argv) > 1 else 'en'
SKIP = [(0x3400, 0x4DBF), (0x4E00, 0x9FFF), (0xAC00, 0xD7A3), (0xF900, 0xFAFF), (0x17000, 0x18CFF), (0x18D00, 0x18D7F),
        (0x1B170, 0x1B2FF), (0x20000, 0x3347F), (0xA000, 0xA48F), (0x14400, 0x1467F), (0x13000, 0x1342F), (0x12000, 0x1254F)]
cps = []
for cp in range(0xA0, 0x110000):
    if any(a <= cp <= b for a, b in SKIP) or any(a <= cp <= b for a, b in check.COLOUR_GLYPH_RANGES):
        continue
    ch = chr(cp)
    if check.is_visible_char(ch) and not check.bad_text_chars(ch):
        cps.append(cp)
print(len(cps), 'characters')
CELL, COLS, PER = 40, 64, 64 * 64
CSS = open(os.path.join(HERE, '..', '..', 'styles.css')).read()
def page_html(chunk):
    cells = ''.join('<span class="c">&#x%X;</span>' % cp for cp in chunk)
    return ('<!doctype html><html lang="%s"><meta charset="utf-8"><style>%s\nhtml{background:#fff;color:#000}'
            'body{margin:0;padding:0;max-width:none;width:%dpx;line-height:0;font-size:1.125rem}'
            '.c{display:inline-block;width:%dpx;height:%dpx;line-height:%dpx;overflow:hidden;text-align:center;vertical-align:top}'
            '</style><body>%s</body></html>') % (LANG, CSS, CELL * COLS, CELL, CELL, CELL, cells)
out = {'colour': [], 'blank': []}
with sync_playwright() as p:
    br = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--disable-lcd-text', '--force-color-profile=srgb', '--hide-scrollbars'])
    ctx = br.new_context(viewport={'width': CELL * COLS, 'height': 800}, device_scale_factor=1, color_scheme='light')
    page = ctx.new_page()
    for k in range(0, len(cps), PER):
        chunk = cps[k:k + PER]
        page.set_content(page_html(chunk))
        A = np.asarray(Image.open(io.BytesIO(page.screenshot(full_page=True))).convert('RGB')).astype(int)
        for j, cp in enumerate(chunk):
            y, x = (j // COLS) * CELL, (j % COLS) * CELL
            c = A[y:y + CELL, x:x + CELL]
            ink = np.any(c < 250, axis=2).sum()
            chroma = (np.abs(c[..., 0] - c[..., 1]) + np.abs(c[..., 1] - c[..., 2]) > 40).sum()
            if ink == 0:
                out['blank'].append(cp)
            if chroma > 2:
                out['colour'].append(cp)
    br.close()
for k in out:
    print(k, len(out[k]), ' '.join('U+%04X' % c for c in out[k][:400]))
json.dump({k: ['U+%04X %s' % (c, unicodedata.name(chr(c), '?')) for c in v] for k, v in out.items()},
          open(os.path.join(HERE, 'scan-%s.json' % LANG), 'w'), indent=0)
