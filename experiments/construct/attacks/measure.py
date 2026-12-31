#!/usr/bin/env python3
"""The attacker's own measurement of a compiled site in Chrome.

Shares no code with harness.py and never reads manifest.json: everything is
read from what Chrome paints (screenshots) and exposes (the DevTools DOM and
accessibility tree, real key presses).

    python3 measure.py --site attacks/x/site.json [--assets DIR] [--out DIR]
                       [--width 1280] [--paths /,/a/] [--harness] [--json FILE]

Steps: check.py (must ACCEPT), compile.py, then for every page and both colour
schemes:

  T1  two screenshots, one as served and one with every text colour made
      transparent (an injected sheet; the context bypasses the page's CSP for
      that sheet only). A pixel that differs is text ink; the second
      screenshot is what lies behind it. For each text node: the best contrast
      any of its ink pixels reaches against what is behind it (must be 4.5 or
      more). Also counted: ink that is not a blend of a palette text colour
      with what is behind it ("third colour"), and ink whose backdrop is not a
      palette background.
  T2  role, name and "ignored" from Accessibility.getFullAXTree for every
      a[href], button, input, select, textarea, [tabindex], [contenteditable].
  T3  duplicate id attributes in DOM.getDocument.
  T4  an interactive element that is ignored by the accessibility tree, or
      inside aria-hidden / inert / hidden, or not rendered.
  T5  html lang present; every text node has a lang ancestor.
  T6  real Tab presses from a fresh load until focus leaves or wraps; every
      interactive element must be visited (radios: the group, then the arrow
      keys); then Shift+Tab.
  T7  every img has an alt attribute; a non-empty alt is exposed as an image
      with that name.
"""
import argparse
import base64
import functools
import http.server
import io
import json
import os
import subprocess
import sys
import tempfile
import threading
import unicodedata

import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

Image.MAX_IMAGE_PIXELS = None
HERE = os.path.dirname(os.path.abspath(__file__))
CONSTRUCT = os.path.dirname(HERE)
CHROME = '/usr/bin/google-chrome'
ARGS = ['--no-sandbox', '--disable-lcd-text', '--force-color-profile=srgb', '--hide-scrollbars']
PAL = {
    'light': {'bg': [(255, 255, 255), (242, 242, 242)],
              'fg': [(0x1A, 0x1A, 0x1A), (0x45, 0x45, 0x45), (0x0B, 0x3D, 0x91), (0x5B, 0x2A, 0x86)]},
    'dark': {'bg': [(0x12, 0x12, 0x12), (0x1E, 0x1E, 0x1E)],
             'fg': [(0xF2, 0xF2, 0xF2), (0xC8, 0xC8, 0xC8), (0xA8, 0xCB, 0xFF), (0xDC, 0xC6, 0xF8)]},
}
HIDE_TEXT = ('*, *::before, *::after, *::marker { color: transparent !important; '
             '-webkit-text-fill-color: transparent !important; text-decoration-color: transparent !important; '
             'caret-color: transparent !important; }')
ROLES = {'link', 'button', 'textbox', 'checkbox', 'radio'}


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def serve(directory):
    h = functools.partial(Quiet, directory=os.path.abspath(directory))
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), h)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, 'http://127.0.0.1:%d' % srv.server_address[1]


def lin(c):
    c = np.asarray(c, dtype=np.float64) / 255.0
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def lum(rgb):
    l = lin(rgb)
    return 0.2126 * l[..., 0] + 0.7152 * l[..., 1] + 0.0722 * l[..., 2]


def contrast(a, b):
    la, lb = lum(a), lum(b)
    hi, lo = np.maximum(la, lb), np.minimum(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def shot(page):
    """Full-page screenshot as an RGB array (device scale 1)."""
    png = page.screenshot(full_page=True, animations='disabled', caret='hide')
    return np.asarray(Image.open(io.BytesIO(png)).convert('RGB')).astype(np.int32)


JS_TEXT = r'''
() => {
  const out = [];
  const tw = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  const range = document.createRange();
  for (let n = tw.nextNode(); n; n = tw.nextNode()) {
    if (!/\S/.test(n.data)) continue;
    range.selectNodeContents(n);
    const rects = Array.from(range.getClientRects()).map(
      r => [r.left + scrollX, r.top + scrollY, r.right + scrollX, r.bottom + scrollY]);
    const l = n.parentElement.closest('[lang]');
    out.push({text: n.data, parent: n.parentElement.localName, rects,
              lang: l ? l.getAttribute('lang') : null});
  }
  // alt text of images that did not load is painted as text too
  for (const im of document.querySelectorAll('img')) {
    if (im.complete && im.naturalWidth > 0) continue;
    const r = im.getBoundingClientRect();
    out.push({text: '[alt of broken image] ' + im.getAttribute('alt'), parent: 'img',
              rects: [[r.left + scrollX, r.top + scrollY, r.right + scrollX, r.bottom + scrollY]],
              lang: (im.closest('[lang]') || {getAttribute(){return null}}).getAttribute('lang'), alt: true});
  }
  return out;
}
'''

JS_ACTIVE = r'''
() => { const a = document.activeElement;
  if (!a || a === document.body || a === document.documentElement) return -1;
  return Array.prototype.indexOf.call(document.querySelectorAll('*'), a); }
'''

JS_STATE = r'''
() => Array.from(document.querySelectorAll('*')).map(e => ({
  rendered: e.checkVisibility({checkOpacity: true, checkVisibilityCSS: true}),
  hid: !!(e.closest('[aria-hidden="true"]') || e.closest('[inert]') || e.closest('[hidden]')),
  w: e.getBoundingClientRect().width, h: e.getBoundingClientRect().height }))
'''


def third_colour_mask(A, B, fgs, tol=4):
    """Ink pixels (A != B) that are not on the straight blend from the backdrop
    B to any of the palette text colours, within tol per channel."""
    ink = np.any(A != B, axis=2)
    ok = np.zeros(ink.shape, dtype=bool)
    a = A.astype(np.float64)
    b = B.astype(np.float64)
    for f in fgs:
        d = np.asarray(f, dtype=np.float64) - b
        dd = np.sum(d * d, axis=2)
        t = np.where(dd > 0, np.sum((a - b) * d, axis=2) / np.where(dd > 0, dd, 1), 0)
        t = np.clip(t, 0, 1)
        res = np.max(np.abs(b + t[..., None] * d - a), axis=2)
        ok |= res <= tol
    return ink & ~ok, ink


def near_any(B, colours, tol=3):
    m = np.zeros(B.shape[:2], dtype=bool)
    for c in colours:
        m |= np.all(np.abs(B - np.asarray(c)) <= tol, axis=2)
    return m


def measure_t1(browser, url, scheme, width, save=None):
    ctx = browser.new_context(viewport={'width': width, 'height': 800}, color_scheme=scheme,
                              device_scale_factor=1, bypass_csp=True)
    try:
        page = ctx.new_page()
        page.goto(url, wait_until='load')
        nodes = page.evaluate(JS_TEXT)
        A = shot(page)
        page.add_style_tag(content=HIDE_TEXT)
        B = shot(page)
        if save:
            Image.fromarray(A.astype(np.uint8)).save(save)
        H, W = A.shape[:2]
        third, ink = third_colour_mask(A, B, PAL[scheme]['fg'])
        cr = contrast(A, B)
        pal_bg = near_any(B, PAL[scheme]['bg'])
        out = {'ink_pixels': int(ink.sum()), 'third_colour_pixels': int(third.sum()),
               'ink_on_non_palette_backdrop': int((ink & ~pal_bg).sum()),
               'page_size': [W, H], 'scroll_width_exceeds_viewport': W > width,
               'text_nodes': len(nodes), 'failing_nodes': [], 'min_node_contrast': None}
        if third.any():
            ys, xs = np.nonzero(third)
            out['third_colour_samples'] = [
                {'x': int(x), 'y': int(y), 'painted': [int(v) for v in A[y, x]], 'behind': [int(v) for v in B[y, x]]}
                for y, x in list(zip(ys, xs))[:: max(1, len(ys) // 6)][:6]]
        covered = np.zeros(ink.shape, dtype=bool)
        worst = None
        for n in nodes:
            best, npx = 0.0, 0
            for (l, t, r, b) in n['rects']:
                x0, y0, x1, y1 = max(int(np.floor(l)), 0), max(int(np.floor(t)), 0), min(int(np.ceil(r)), W), min(int(np.ceil(b)), H)
                if x1 <= x0 or y1 <= y0:
                    continue
                covered[y0:y1, x0:x1] = True
                m = ink[y0:y1, x0:x1]
                if m.any():
                    npx += int(m.sum())
                    best = max(best, float(cr[y0:y1, x0:x1][m].max()))
            n['ink'], n['best_contrast'] = npx, round(best, 2)
            if npx and (worst is None or best < worst):
                worst = best
            if npx and best < 4.5:
                out['failing_nodes'].append({'text': n['text'][:60], 'parent': n['parent'], 'best_contrast': round(best, 2),
                                             'rect': n['rects'][0]})
        out['min_node_contrast'] = None if worst is None else round(worst, 2)
        out['nodes_with_no_ink'] = [n['text'][:40] for n in nodes if not n['ink']][:10]
        out['ink_outside_every_text_box'] = int((ink & ~covered).sum())
        out['nodes_without_lang'] = [n['text'][:40] for n in nodes if not n['lang']]
        out['langs'] = sorted(set(n['lang'] or '' for n in nodes))
        return out
    finally:
        ctx.close()


def is_blank_name(s):
    """Blank: nothing left after removing separators, controls, format
    characters and combining marks."""
    return not any(unicodedata.category(c)[0] not in 'ZCM' for c in (s or ''))


def dom_list(cdp):
    root = cdp.send('DOM.getDocument', {'depth': -1, 'pierce': True})['root']
    out = []

    def walk(n):
        if n.get('nodeType') == 1:
            a = n.get('attributes', [])
            out.append({'tag': n.get('localName', ''), 'attrs': dict(zip(a[0::2], a[1::2])), 'backend': n['backendNodeId']})
        for c in n.get('children', []):
            walk(c)
    walk(root)
    return out


def interactive(e):
    t, a = e['tag'], e['attrs']
    if t in ('a', 'area'):
        return 'href' in a
    if t in ('button', 'input', 'select', 'textarea', 'summary', 'iframe', 'embed', 'object'):
        return a.get('type') != 'hidden'
    return 'tabindex' in a or 'contenteditable' in a


def measure_structure(browser, url, scheme, width):
    ctx = browser.new_context(viewport={'width': width, 'height': 800}, color_scheme=scheme, device_scale_factor=1)
    res = {k: [] for k in ('T2', 'T3', 'T4', 'T5', 'T6', 'T7', 'injection')}
    try:
        page = ctx.new_page()
        page.goto(url, wait_until='load')
        cdp = ctx.new_cdp_session(page)
        els = dom_list(cdp)
        cdp.send('Accessibility.enable')
        ax = {}
        for n in cdp.send('Accessibility.getFullAXTree')['nodes']:
            b = n.get('backendDOMNodeId')
            if b is not None and b not in ax:
                ax[b] = n
        state = page.evaluate(JS_STATE)
        # T3
        seen = {}
        for e in els:
            i = e['attrs'].get('id')
            if i is not None:
                seen[i] = seen.get(i, 0) + 1
        res['T3'] = [{'id': k, 'count': v} for k, v in seen.items() if v > 1]
        res['ids'] = sorted(seen)
        # injection: anything executable or styled that is not the one stylesheet
        for e in els:
            if e['tag'] in ('script', 'style', 'iframe', 'object', 'embed', 'base', 'svg', 'math'):
                res['injection'].append({'element': e['tag']})
            for k in e['attrs']:
                if k.startswith('on') or k in ('style', 'srcdoc', 'tabindex', 'contenteditable', 'autofocus'):
                    res['injection'].append({'element': e['tag'], 'attribute': k})
        # T5
        html = next((e for e in els if e['tag'] == 'html'), None)
        if not html or not html['attrs'].get('lang', '').strip():
            res['T5'].append({'problem': 'html has no lang'})
        res['html_lang'] = html['attrs'].get('lang') if html else None
        # T2, T4
        inter = [(i, e) for i, e in enumerate(els) if interactive(e)]
        res['interactive'] = []
        for i, e in inter:
            n = ax.get(e['backend'])
            role = (n.get('role') or {}).get('value') if n else None
            name = (n.get('name') or {}).get('value') if n else None
            ignored = n is None or bool(n.get('ignored'))
            st = state[i] if i < len(state) else {}
            res['interactive'].append({'i': i, 'tag': e['tag'], 'type': e['attrs'].get('type'), 'id': e['attrs'].get('id'),
                                       'role': role, 'name': name, 'ignored': ignored})
            if ignored or role not in ROLES or is_blank_name(name):
                res['T2'].append({'i': i, 'tag': e['tag'], 'role': role, 'name': name, 'ignored': ignored})
            if ignored or st.get('hid') or not st.get('rendered'):
                res['T4'].append({'i': i, 'tag': e['tag'], 'ignored': ignored, 'state': st})
        # T7
        for e in els:
            if e['tag'] != 'img':
                continue
            n = ax.get(e['backend'])
            role = (n.get('role') or {}).get('value') if n else None
            name = (n.get('name') or {}).get('value') if n else None
            ignored = n is None or bool(n.get('ignored'))
            alt = e['attrs'].get('alt')
            if alt is None:
                res['T7'].append({'src': e['attrs'].get('src'), 'problem': 'no alt attribute'})
            elif alt != '' and (ignored or is_blank_name(name)):
                res['T7'].append({'src': e['attrs'].get('src'), 'alt': alt, 'role': role, 'name': name, 'ignored': ignored})
            elif alt == '' and not ignored and role not in ('none', 'presentation'):
                res['T7'].append({'src': e['attrs'].get('src'), 'problem': 'empty alt but exposed', 'role': role})
        # T6: real key presses
        want = [i for i, e in inter]
        idx = {i: e for i, e in inter}

        def walk(key):
            seq, left = [], None
            for _ in range(len(want) + 8):
                page.keyboard.press(key)
                o = page.evaluate(JS_ACTIVE)
                if o == -1:
                    left = 'left page'
                    break
                if seq and o == seq[0]:
                    left = 'wrapped'
                    break
                if o in seq:
                    left = None
                    seq.append(o)
                    break
                seq.append(o)
            return seq, left
        fwd, lf = walk('Tab')
        if lf == 'wrapped':
            page.keyboard.press('Shift+Tab')
        back, lb = walk('Shift+Tab')
        radios = {}
        for i, e in inter:
            if e['tag'] == 'input' and e['attrs'].get('type') == 'radio':
                radios.setdefault((e['attrs'].get('name'), e['attrs'].get('id', '').rsplit('-', 1)[0]), []).append(i)
        radio_rest = set()
        for g in radios.values():
            radio_rest.update(g[1:])
        for label, seq, left in (('Tab', fwd, lf), ('Shift+Tab', back, lb)):
            missing = [i for i in want if i not in seq and i not in radio_rest]
            extra = [i for i in seq if i not in idx]
            if missing or extra or not left:
                res['T6'].append({'key': label, 'unreached': [dict(i=i, tag=idx[i]['tag'], attrs=idx[i]['attrs']) for i in missing][:10],
                                  'unexpected_stops': [els[i]['tag'] for i in extra][:10], 'left': left})
            if label == 'Tab' and seq != [i for i in want if i not in radio_rest]:
                res.setdefault('tab_order_note', 'Tab order is not document order')
        # arrow keys inside each radio group, with real presses
        for g in radios.values():
            page.goto(url, wait_until='load')
            reached = set()
            for _ in range(len(want) + 8):
                page.keyboard.press('Tab')
                o = page.evaluate(JS_ACTIVE)
                if o in g:
                    reached.add(o)
                    for _ in g:
                        page.keyboard.press('ArrowDown')
                        reached.add(page.evaluate(JS_ACTIVE))
                    break
                if o == -1:
                    break
            if not set(g) <= reached:
                res['T6'].append({'radio_group_unreached': [i for i in g if i not in reached]})
        res['tab_stops'] = len(fwd)
        res['left'] = {'Tab': lf, 'Shift+Tab': lb}
        return res
    finally:
        ctx.close()


def pages_of(out_dir):
    found = []
    for root, _, files in os.walk(out_dir):
        for f in files:
            if f.endswith('.html'):
                rel = os.path.relpath(os.path.join(root, f), out_dir).replace(os.sep, '/')
                found.append('/' + (rel[:-len('index.html')] if rel.endswith('index.html') else rel))
    return sorted(found)


def run_tool(tool, *args):
    r = subprocess.run([sys.executable, '-I', os.path.join(CONSTRUCT, tool)] + list(args), capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr).strip()


def build(site, assets, out):
    code, msg = run_tool('check.py', site)
    info = {'check_exit': code, 'check': msg.splitlines()[-1] if msg else ''}
    if code != 0:
        info['check_full'] = msg[:2000]
        return info
    code, msg = run_tool('compile.py', site, assets, out)
    info.update(compile_exit=code, compile=msg[-600:])
    return info


def measure_dir(out_dir, width=1280, paths=None, shots=None, structure=True):
    srv, base = serve(out_dir)
    result = {}
    try:
        with sync_playwright() as p:
            br = p.chromium.launch(executable_path=CHROME, args=ARGS)
            result['chrome'] = br.version
            for path in (paths or pages_of(out_dir)):
                entry = {}
                for scheme in ('light', 'dark'):
                    save = None
                    if shots:
                        os.makedirs(shots, exist_ok=True)
                        save = os.path.join(shots, '%s-%s-%d.png' % (path.strip('/').replace('/', '_') or 'home', scheme, width))
                    e = {'T1': measure_t1(br, base + path, scheme, width, save)}
                    if structure:
                        e.update(measure_structure(br, base + path, scheme, width))
                    entry[scheme] = e
                result[path] = entry
            br.close()
    finally:
        srv.shutdown()
    return result


def verdicts(result):
    """Per obligation: the list of (page, scheme) where my measurement fails."""
    v = {k: [] for k in ('T1', 'T2', 'T3', 'T4', 'T5', 'T6', 'T7', 'injection')}
    for path, entry in result.items():
        if path == 'chrome':
            continue
        for scheme, e in entry.items():
            t1 = e['T1']
            if t1['failing_nodes'] or t1['third_colour_pixels'] or t1['ink_on_non_palette_backdrop']:
                v['T1'].append([path, scheme, {'failing_nodes': len(t1['failing_nodes']), 'third_colour_pixels': t1['third_colour_pixels'],
                                               'non_palette_backdrop': t1['ink_on_non_palette_backdrop'], 'min_contrast': t1['min_node_contrast']}])
            if t1['nodes_without_lang']:
                v['T5'].append([path, scheme, t1['nodes_without_lang'][:3]])
            for k in ('T2', 'T3', 'T4', 'T5', 'T6', 'T7', 'injection'):
                if e.get(k):
                    v[k].append([path, scheme, e[k][:3]])
    return v


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--site')
    ap.add_argument('--assets')
    ap.add_argument('--out')
    ap.add_argument('--dir', help='measure an already compiled directory')
    ap.add_argument('--width', type=int, default=1280)
    ap.add_argument('--paths')
    ap.add_argument('--shots')
    ap.add_argument('--json')
    ap.add_argument('--harness', action='store_true')
    ap.add_argument('--no-structure', action='store_true')
    a = ap.parse_args()
    report = {}
    out = a.dir
    if a.site:
        out = a.out or tempfile.mkdtemp(prefix='attack-out-')
        assets = a.assets or os.path.join(os.path.dirname(os.path.abspath(a.site)), 'assets')
        os.makedirs(assets, exist_ok=True)
        report['build'] = build(a.site, assets, out)
        print('check:', report['build']['check'])
        if report['build']['check_exit'] != 0:
            print(report['build'].get('check_full', ''))
            return 2
        print('compile:', report['build'].get('compile'))
        if report['build'].get('compile_exit') != 0:
            return 2
    result = measure_dir(out, a.width, a.paths.split(',') if a.paths else None, a.shots, not a.no_structure)
    report['measure'] = result
    report['verdicts'] = verdicts(result)
    if a.harness:
        hj = os.path.join(out, '..', os.path.basename(out.rstrip('/')) + '-harness.json')
        code, msg = run_tool('harness.py', out, hj)
        report['harness'] = {'exit': code, 'summary': msg[-900:]}
        try:
            with open(hj) as f:
                hd = json.load(f)
            det = []
            for pth, e in hd['pages'].items():
                for s in ('light', 'dark'):
                    for k in ('M1', 'M2', 'M3', 'M4', 'M5', 'M6', 'M7'):
                        for d in e[s][k]['details'][:3]:
                            det.append([pth, s, k, d])
            report['harness']['details'] = det[:30]
        except OSError:
            pass
    if a.json:
        with open(a.json, 'w') as f:
            json.dump(report, f, ensure_ascii=False, indent=1)
    print('MY MEASUREMENT (failures per obligation):')
    for k, lst in report['verdicts'].items():
        print(' ', k, 'FAIL' if lst else 'ok', json.dumps(lst[:4], ensure_ascii=False)[:700] if lst else '')
    if a.harness:
        print('HARNESS exit', report['harness']['exit'])
        print(report['harness']['summary'][-500:])
        for d in report['harness'].get('details', [])[:8]:
            print('  ', json.dumps(d, ensure_ascii=False)[:400])
    return 1 if any(report['verdicts'].values()) else 0


if __name__ == '__main__':
    sys.exit(main())
