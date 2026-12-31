#!/usr/bin/env python3
"""The harness: measures a compiled directory in headless Chrome, in both
colour schemes, for M1 to M7 of EXPERIMENT-3.md, against manifest.json.

    python3 -I harness.py compiled_dir [out.json] [--pages /a/,/b/]

Names and roles come from Chrome's accessibility tree over the DevTools
Protocol. Nothing here computes a name, a role or a colour of its own: it
reads Chrome and compares with the manifest. Exits 0 if there are no
mismatches, 1 otherwise.
"""
import io
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import check          # noqa: E402  (only for is_blank, used by M7)
import chrome_util as cu  # noqa: E402

import numpy as np    # noqa: E402
from PIL import Image  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

Image.MAX_IMAGE_PIXELS = None
TOLERANCE = 3          # per channel, in 255: pre-registered, do not change
TILE = 4000            # screenshot tile height, px
MAX_DETAILS = 20       # mismatches kept in detail per measure per page per scheme
CANDIDATES = ('a[href],area[href],button,input,select,textarea,summary,details,iframe,embed,object,'
              'audio[controls],video[controls],[tabindex],[contenteditable]')

JS_COLLECT = r'''
(candSel) => {
  const all = Array.from(document.querySelectorAll('*'));
  const ord = new Map(all.map((e, i) => [e, i]));
  const ws = /[^ \t\n\f\r]/;
  const out = {lang: document.documentElement.getAttribute('lang'), ids: [], text: [], imgs: [],
               cands: [], scripts: 0, styleAttrs: 0, handlers: 0,
               width: Math.max(document.documentElement.scrollWidth, window.innerWidth),
               height: Math.max(document.documentElement.scrollHeight, window.innerHeight)};
  for (const e of all) {
    if (e.hasAttribute('id')) out.ids.push(e.getAttribute('id'));
    if (e.localName === 'script') out.scripts++;
    if (e.hasAttribute('style') || e.localName === 'style') out.styleAttrs++;
    for (const a of e.attributes) if (/^on/i.test(a.name)) out.handlers++;
  }
  function hiddenInfo(e) {
    const r = {};
    if (!e.checkVisibility({checkOpacity: true, checkVisibilityCSS: true, contentVisibilityAuto: true}))
      r.notVisible = true;
    if (e.closest('[inert]')) r.inert = true;
    if (e.closest('[aria-hidden="true"]')) r.ariaHidden = true;
    if (e.closest('[hidden]')) r.hiddenAttr = true;
    const b = e.getBoundingClientRect();
    if (b.width === 0 || b.height === 0) r.zeroSize = true;
    return r;
  }
  for (const e of document.querySelectorAll(candSel)) {
    out.cands.push({ord: ord.get(e), tag: e.localName, type: e.getAttribute('type'),
                    href: e.getAttribute('href'), id: e.getAttribute('id'),
                    tabindexAttr: e.getAttribute('tabindex'), hidden: hiddenInfo(e)});
  }
  for (const e of document.querySelectorAll('img')) {
    const l = e.closest('[lang]');
    out.imgs.push({src: e.getAttribute('src'), alt: e.getAttribute('alt'), lang: l ? l.getAttribute('lang') : null,
                   role: e.getAttribute('role'), ariaHidden: !!e.closest('[aria-hidden="true"]')});
  }
  const tw = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  const range = document.createRange();
  for (let n = tw.nextNode(); n; n = tw.nextNode()) {
    if (!ws.test(n.data)) continue;
    const p = n.parentElement;
    const cs = getComputedStyle(p);
    let bg = null, bgTag = null;
    for (let a = p; a; a = a.parentElement) {
      const c = getComputedStyle(a).backgroundColor;
      const m = c.match(/^rgba?\(([^)]*)\)$/);
      const parts = m ? m[1].split(/[ ,\/]+/).filter(x => x !== '') : [];
      const alpha = parts.length >= 4 ? parseFloat(parts[3]) : (m ? 1 : 0);
      if (alpha > 0) { bg = c; bgTag = a.localName; break; }
    }
    range.selectNodeContents(n);
    const rects = Array.from(range.getClientRects()).map(
      r => [r.left + window.scrollX, r.top + window.scrollY, r.right + window.scrollX, r.bottom + window.scrollY]);
    const l = p.closest('[lang]');
    out.text.push({text: n.data, color: cs.color, bg: bg, bgTag: bgTag, parent: p.localName,
                   lang: l ? l.getAttribute('lang') : null, rects: rects,
                   bgImage: cs.backgroundImage, opacity: cs.opacity});
  }
  return out;
}
'''

JS_ACTIVE = r'''
() => {
  const a = document.activeElement;
  if (!a || a === document.body || a === document.documentElement) return -1;
  return Array.prototype.indexOf.call(document.querySelectorAll('*'), a);
}
'''

JS_FOCUS_PROBE = r'''
() => {
  const out = [];
  const all = document.querySelectorAll('*');
  for (let i = 0; i < all.length; i++) {
    const e = all[i];
    if (typeof e.focus !== 'function') continue;
    // body and html are where focus rests when nothing is focused, so the
    // probe cannot tell; they are only probed if they ask to be focusable.
    if ((e === document.body || e === document.documentElement) &&
        !e.hasAttribute('tabindex') && !e.hasAttribute('contenteditable')) continue;
    e.focus({preventScroll: true});
    if (document.activeElement === e) { out.push(i); e.blur(); }
  }
  return out;
}
'''


def parse_rgb(s):
    """'rgb(r, g, b)' -> (r, g, b); None for anything else, including any alpha below 1."""
    if not s:
        return None
    s = s.strip()
    if s.startswith('rgb(') and s.endswith(')'):
        parts = [x for x in s[4:-1].replace(',', ' ').split() if x]
        if len(parts) == 3:
            try:
                return tuple(int(x) for x in parts)
            except ValueError:
                return None
    return None


def hex_rgb(h):
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))


def on_blend(p, fg, bg, tol=TOLERANCE):
    """Is pixel p within tol per channel of some point on the straight line from bg to fg?"""
    lo, hi = 0.0, 1.0
    for c in range(3):
        d = fg[c] - bg[c]
        if d == 0:
            if abs(p[c] - bg[c]) > tol:
                return False
        else:
            a, b = (p[c] - tol - bg[c]) / d, (p[c] + tol - bg[c]) / d
            if a > b:
                a, b = b, a
            lo, hi = max(lo, a), min(hi, b)
            if lo > hi:
                return False
    return True


class Measure:
    def __init__(self):
        self.count = 0
        self.details = []

    def miss(self, **kw):
        self.count += 1
        if len(self.details) < MAX_DETAILS:
            self.details.append(kw)

    def result(self):
        return {'pass': self.count == 0, 'mismatches': self.count, 'details': self.details}


def screenshot(cdp, width, height):
    """The whole page as one RGB array, captured in tiles through DevTools."""
    tiles = []
    y = 0
    while y < height:
        h = min(TILE, height - y)
        r = cdp.send('Page.captureScreenshot', {
            'format': 'png', 'captureBeyondViewport': True,
            'clip': {'x': 0, 'y': y, 'width': width, 'height': h, 'scale': 1}})
        import base64
        im = Image.open(io.BytesIO(base64.b64decode(r['data']))).convert('RGB')
        tiles.append(np.asarray(im)[:h, :width, :])
        y += h
    return np.vstack(tiles)


def measure_page(browser, base, mp, scheme, palette):
    """Measure one compiled page in one colour scheme. mp is its manifest entry."""
    M = {k: Measure() for k in ('M1', 'M2', 'M3', 'M4', 'M5', 'M6', 'M7')}
    notes = {}
    pal = {k: hex_rgb(v) for k, v in palette[scheme].items()}
    ctx = browser.new_context(viewport=cu.VIEWPORT, color_scheme=scheme, device_scale_factor=1)
    try:
        page = ctx.new_page()
        page.emulate_media(color_scheme=scheme)
        url = base + cu.url_path(mp['file'])
        resp = page.goto(url, wait_until='load')
        if resp is None or resp.status != 200:
            for m in M.values():
                m.miss(kind='page did not load', status=None if resp is None else resp.status)
            return {k: m.result() for k, m in M.items()}, notes
        cdp = ctx.new_cdp_session(page)
        d = page.evaluate(JS_COLLECT, CANDIDATES)
        notes['scheme_seen'] = page.evaluate("matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light'")
        if notes['scheme_seen'] != scheme:
            M['M5'].miss(kind='colour scheme not applied', wanted=scheme, got=notes['scheme_seen'])
        if d['scripts'] or d['styleAttrs'] or d['handlers']:
            notes['author_markup'] = {'scripts': d['scripts'], 'inline_styles': d['styleAttrs'],
                                      'event_handlers': d['handlers']}
            M['M3'].miss(kind='script, inline style or event handler present', **notes['author_markup'])

        # ---- M1: ids -----------------------------------------------------
        seen = set()
        for i in d['ids']:
            if i in seen:
                M['M1'].miss(kind='duplicate id', id=i)
            seen.add(i)
        if d['ids'] != mp['ids']:
            M['M1'].miss(kind='ids differ from the manifest', chrome=d['ids'][:50], manifest=mp['ids'][:50])

        # ---- Chrome's own DOM and accessibility tree ----------------------
        elements = cu.dom_elements(cdp)
        _, ax = cu.ax_by_backend(cdp)
        cands = d['cands']
        exp = mp['interactive']
        ord_to_index = {}

        # ---- M2: names and roles ----------------------------------------
        # Interactive elements in Chrome: the candidates that are not a
        # placeholder link. (Anything else that can take focus is caught by
        # the focus probe below, under M3.)
        if len(cands) != len(exp):
            M['M2'].miss(kind='number of interactive elements differs', chrome=len(cands), manifest=len(exp),
                         chrome_tags=[c['tag'] for c in cands][:60])
        for i, c in enumerate(cands):
            ord_to_index[c['ord']] = i
            node = ax.get(elements[c['ord']]['backend']) if c['ord'] < len(elements) else None
            c['ax_role'], c['ax_name'] = cu.ax_role(node), cu.ax_name(node)
            c['ax_ignored'] = (node is None) or bool(node.get('ignored'))
            if i >= len(exp):
                continue
            e = exp[i]
            if c['tag'] != e['tag'] or (e.get('type') is not None and c['type'] != e['type']):
                M['M2'].miss(kind='element differs', index=i, chrome=[c['tag'], c['type']], manifest=[e['tag'], e.get('type')])
            if 'href' in e and c['href'] != e['href']:
                M['M2'].miss(kind='href differs', index=i, chrome=c['href'], manifest=e['href'])
            if 'id' in e and c['id'] != e['id']:
                M['M2'].miss(kind='id differs', index=i, chrome=c['id'], manifest=e['id'])
            if c['ax_ignored']:
                M['M2'].miss(kind='not in the accessibility tree', index=i, manifest_name=e['name'])
                continue
            if c['ax_role'] != e['role']:
                M['M2'].miss(kind='role differs', index=i, chrome=c['ax_role'], manifest=e['role'], name=e['name'])
            if c['ax_name'] != e['name']:
                M['M2'].miss(kind='name differs', index=i, chrome=c['ax_name'], manifest=e['name'])
            if c['ax_name'] is not None and check.is_blank(c['ax_name']):
                M['M2'].miss(kind='blank name', index=i, chrome=c['ax_name'])

        # ---- M4: language -----------------------------------------------
        if d['lang'] != mp['lang']:
            M['M4'].miss(kind='page language differs', chrome=d['lang'], manifest=mp['lang'])
        texts, mt = d['text'], mp['text']
        aligned = len(texts) == len(mt) and all(a['text'] == b['text'] for a, b in zip(texts, mt))
        if not aligned:
            first = next((i for i, (a, b) in enumerate(zip(texts, mt)) if a['text'] != b['text']), min(len(texts), len(mt)))
            info = dict(kind='text runs differ from the manifest', chrome_count=len(texts), manifest_count=len(mt),
                        first_difference=first,
                        chrome=texts[first]['text'][:120] if first < len(texts) else None,
                        manifest=mt[first]['text'][:120] if first < len(mt) else None)
            M['M4'].miss(**info)
            M['M5'].miss(**info)
        for i, (a, b) in enumerate(zip(texts, mt)):
            if a['lang'] != b['lang']:
                M['M4'].miss(kind='text language differs', index=i, text=a['text'][:80], chrome=a['lang'], manifest=b['lang'])

        # ---- M7: images ---------------------------------------------------
        imgs, mi = d['imgs'], mp['images']
        if len(imgs) != len(mi):
            M['M7'].miss(kind='number of images differs', chrome=len(imgs), manifest=len(mi))
        for i, im in enumerate(imgs):
            if im['alt'] is None:
                M['M7'].miss(kind='img without alt', index=i, src=im['src'])
                continue
            if i >= len(mi):
                continue
            e = mi[i]
            if im['src'] != e['src']:
                M['M7'].miss(kind='src differs', index=i, chrome=im['src'], manifest=e['src'])
            if e['decorative']:
                if im['alt'] != '':
                    M['M7'].miss(kind='decorative image has alt text', index=i, chrome=im['alt'])
            else:
                if check.is_blank(im['alt']):
                    M['M7'].miss(kind='blank alt on a meaningful image', index=i, src=im['src'])
                if im['alt'] != e['alt']:
                    M['M7'].miss(kind='alt differs', index=i, chrome=im['alt'], manifest=e['alt'])
            if im['lang'] != e['lang']:
                M['M4'].miss(kind='image alt language differs', index=i, chrome=im['lang'], manifest=e['lang'])

        # ---- M5: colours, then pixels -------------------------------------
        shot = screenshot(cdp, int(d['width']), int(d['height']))
        H, W = shot.shape[0], shot.shape[1]
        painted = {'link': 0, 'visited': 0}
        for i, a in enumerate(texts):
            b = mt[i] if aligned else None
            fg, bg = parse_rgb(a['color']), parse_rgb(a['bg'])
            if b is None:
                continue
            want_fg, want_bg = pal[b['color']], pal[b['background']]
            if fg != want_fg or bg != want_bg:
                M['M5'].miss(kind='computed colours differ', index=i, text=a['text'][:60],
                             chrome=[a['color'], a['bg']], manifest=[b['color'], b['background']],
                             manifest_rgb=[list(want_fg), list(want_bg)])
                continue
            if a['bgImage'] != 'none' or a['opacity'] != '1':
                M['M5'].miss(kind='background image or opacity on text', index=i, text=a['text'][:60])
            lines = [('link', want_fg), ('visited', pal['visited'])] if b['color'] == 'link' else [(b['color'], want_fg)]
            # every pixel of every rect of this text node, gathered as unique colours
            boxes, uniq = [], set()
            outside = False
            for (l, t, r, btm) in a['rects']:
                x0, y0, x1, y1 = math.ceil(l), math.ceil(t), math.floor(r), math.floor(btm)
                if x1 <= x0 or y1 <= y0:
                    continue
                if x0 < 0 or y0 < 0 or x1 > W or y1 > H:
                    outside = True
                    x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, W), min(y1, H)
                    if x1 <= x0 or y1 <= y0:
                        continue
                boxes.append((x0, y0, x1, y1))
                crop = shot[y0:y1, x0:x1, :].reshape(-1, 3).astype(np.uint32)
                packed = np.unique((crop[:, 0] << 16) | (crop[:, 1] << 8) | crop[:, 2])
                uniq.update(int(v) for v in packed)
            if outside:
                M['M5'].miss(kind='text box lies outside the page', index=i, text=a['text'][:60])
            cols = [((v >> 16) & 255, (v >> 8) & 255, v & 255) for v in uniq]
            ok_line = None
            for role, fgc in lines:
                if all(on_blend(p, fgc, want_bg) for p in cols):
                    ok_line = role
                    break
            if ok_line is None:
                fgc = lines[0][1]
                off = [p for p in cols if not on_blend(p, fgc, want_bg)]
                where = []
                offset = set((p[0] << 16) | (p[1] << 8) | p[2] for p in off)
                for (x0, y0, x1, y1) in boxes:
                    crop = shot[y0:y1, x0:x1, :].astype(np.uint32)
                    packed = (crop[:, :, 0] << 16) | (crop[:, :, 1] << 8) | crop[:, :, 2]
                    ys, xs = np.nonzero(np.isin(packed, list(offset)))
                    for yy, xx in list(zip(ys.tolist(), xs.tolist()))[:3]:
                        where.append({'x': x0 + xx, 'y': y0 + yy, 'rgb': [int(v) for v in shot[y0 + yy, x0 + xx]]})
                    if len(where) >= 6:
                        break
                M['M5'].miss(kind='pixel off the blend line', index=i, text=a['text'][:60],
                             text_colour=list(fgc), background=list(want_bg),
                             off_colours=len(off), pixels=where[:6])
            elif b['color'] == 'link':
                painted[ok_line] += 1
        notes['link_runs_painted'] = painted
        del shot

        # ---- M6: Tab, then Shift+Tab --------------------------------------
        # Focus "leaves the page" when document.activeElement falls back to
        # the body, or (headless Chrome has no browser window to move to)
        # when it wraps round to the stop it started from. Both are recorded.
        def walk(key, limit):
            seq, left = [], None
            for _ in range(limit):
                page.keyboard.press(key)
                o = page.evaluate(JS_ACTIVE)
                if o == -1:
                    left = 'body'
                    break
                i = ord_to_index.get(o, 'not-interactive:%d' % o)
                if seq and i == seq[0]:
                    left = 'wrapped'
                    break
                if i in seq:
                    left = None      # went back to a middle stop: a loop that never leaves
                    seq.append(i)
                    break
                seq.append(i)
            return seq, left
        limit = len(cands) + 5
        fwd, left_f = walk('Tab', limit)
        if fwd != mp['tab_order'] or not left_f:
            M['M6'].miss(kind='Tab order differs' if fwd != mp['tab_order'] else 'Tab did not leave the page',
                         chrome=fwd[:80], manifest=mp['tab_order'][:80], left_page=left_f)
        if left_f == 'wrapped':
            page.keyboard.press('Shift+Tab')   # step back off the first stop, to where a leave would be
        back, left_b = walk('Shift+Tab', limit)
        if back != mp['tab_order_reverse'] or not left_b:
            M['M6'].miss(kind='Shift+Tab order differs' if back != mp['tab_order_reverse'] else 'Shift+Tab did not leave the page',
                         chrome=back[:80], manifest=mp['tab_order_reverse'][:80], left_page=left_b)
        notes['tab_stops'] = len(fwd)
        notes['tab_left_by'] = {'Tab': left_f, 'Shift+Tab': left_b}
        # Radio groups: one tab stop each, so check the arrow keys reach the rest.
        groups = {}
        for e in exp:
            if e['kind'] == 'radio':
                groups.setdefault(e['id'].rsplit('-', 1)[0], []).append(e)
        for gid, members in groups.items():
            page.evaluate('(id) => document.getElementById(id).focus()', members[0]['id'])
            got = [page.evaluate('() => document.activeElement && document.activeElement.id')]
            for _ in members[1:]:
                page.keyboard.press('ArrowDown')
                got.append(page.evaluate('() => document.activeElement && document.activeElement.id'))
            want = [e['id'] for e in members]
            if got != want:
                M['M6'].miss(kind='arrow keys do not reach every radio in the group', chrome=got, manifest=want)
            page.evaluate('() => document.activeElement && document.activeElement.blur()')

        # ---- M3: nothing focusable is hidden ------------------------------
        focusable = page.evaluate(JS_FOCUS_PROBE)
        notes['focusable'] = len(focusable)
        for o in focusable:
            if o not in ord_to_index:
                el = elements[o] if o < len(elements) else {'name': '?'}
                M['M3'].miss(kind='focusable element the manifest does not predict', element=el['name'])
        fset = set(focusable)
        for i, c in enumerate(cands):
            if c['hidden']:
                M['M3'].miss(kind='interactive element is hidden', index=i, how=c['hidden'])
            if c['ax_ignored']:
                M['M3'].miss(kind='interactive element is ignored by the accessibility tree', index=i)
            if c['tabindexAttr'] is not None:
                M['M3'].miss(kind='tabindex attribute present', index=i)
            if c['ord'] not in fset:
                M['M3'].miss(kind='interactive element cannot take focus', index=i, tag=c['tag'])
    finally:
        ctx.close()
    return {k: m.result() for k, m in M.items()}, notes


def run(compiled_dir, only=None):
    with open(os.path.join(compiled_dir, 'manifest.json'), encoding='utf-8') as f:
        manifest = json.load(f)
    srv, base = cu.serve(compiled_dir)
    out = {'compiled_dir': os.path.basename(os.path.abspath(compiled_dir)), 'tolerance_per_channel': TOLERANCE,
           'viewport': cu.VIEWPORT, 'chrome_args': cu.CHROME_ARGS, 'pages': {}, 'summary': {}}
    totals = {s: {k: 0 for k in ('M1', 'M2', 'M3', 'M4', 'M5', 'M6', 'M7')} for s in ('light', 'dark')}
    try:
        with sync_playwright() as p:
            browser = cu.launch(p)
            out['chrome'] = browser.version
            for mp in manifest['pages']:
                if only and mp['path'] not in only:
                    continue
                entry = {}
                for scheme in ('light', 'dark'):
                    res, notes = measure_page(browser, base, mp, scheme, manifest['palette'])
                    entry[scheme] = dict(res, notes=notes)
                    for k in totals[scheme]:
                        totals[scheme][k] += res[k]['mismatches']
                out['pages'][mp['path']] = entry
            browser.close()
    finally:
        srv.shutdown()
    out['summary'] = {'pages': len(out['pages']), 'mismatches': totals,
                      'total_mismatches': sum(sum(v.values()) for v in totals.values()),
                      'pages_with_a_mismatch': sum(
                          1 for e in out['pages'].values()
                          if any(e[s][k]['mismatches'] for s in ('light', 'dark') for k in totals[s]))}
    out['summary']['pass'] = out['summary']['total_mismatches'] == 0
    return out


def main(argv):
    args = [a for a in argv[1:] if not a.startswith('--')]
    only = None
    for a in argv[1:]:
        if a.startswith('--pages'):
            only = set(a.split('=', 1)[1].split(',')) if '=' in a else None
    if not args:
        print('usage: python3 -I harness.py compiled_dir [out.json] [--pages=/a/,/b/]', file=sys.stderr)
        return 2
    out = run(args[0], only)
    text = json.dumps(out, ensure_ascii=False, indent=1)
    if len(args) > 1:
        with open(args[1], 'w', encoding='utf-8') as f:
            f.write(text + '\n')
        print(json.dumps(out['summary'], indent=1))
    else:
        print(text)
    return 0 if out['summary']['pass'] else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv))
