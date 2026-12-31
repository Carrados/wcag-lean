#!/usr/bin/env python3
"""Probes that need a page state the general measurement does not reach:
   focus   - Tab onto each link with real key presses; which text ink does the focus outline repaint?
   visited - click a link, come back; what colour is the visited link painted, and its contrast?
   svg     - contrast of the text an SVG image file paints; does its script run in <img>; and when opened by the page's own link?
   python3 state_probes.py focus|visited|svg
"""
import io, json, os, sys
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
import measure as m

def launch(p):
    return p.chromium.launch(executable_path=m.CHROME, args=m.ARGS)

def prep(name):
    out = '/tmp/atk/' + name
    info = m.build(os.path.join(m.HERE, name, 'site.json'), os.path.join(m.HERE, name, 'assets'), out)
    print('check:', info['check'], '| compile:', info.get('compile'))
    return out

def focus():
    out = prep('focus-outline')
    srv, base = m.serve(out)
    res = {}
    with sync_playwright() as p:
        br = launch(p)
        for scheme in ('light', 'dark'):
            ctx = br.new_context(viewport={'width': 1280, 'height': 900}, color_scheme=scheme, device_scale_factor=1, bypass_csp=True)
            page = ctx.new_page(); page.goto(base + '/')
            N = m.shot(page)
            tag = page.add_style_tag(content=m.HIDE_TEXT)
            B = m.shot(page)
            tag.evaluate('e => e.remove()')
            ink = np.any(N != B, axis=2)
            rows = []
            for k in range(12):
                page.keyboard.press('Tab')
                who = page.evaluate('() => document.activeElement === document.body ? null : document.activeElement.textContent.slice(0, 40)')
                if who is None:
                    break
                F = m.shot(page)
                ring = np.any(F != N, axis=2)
                hit = ring & ink
                # ink pixels of *other* elements only: exclude the focused link's own boxes
                rects = page.evaluate('() => Array.from(document.activeElement.getClientRects()).map(r => [r.left+scrollX, r.top+scrollY, r.right+scrollX, r.bottom+scrollY])')
                own = np.zeros(ink.shape, bool)
                for l, t, r, b in rects:
                    own[int(t):int(np.ceil(b)), int(l):int(np.ceil(r))] = True
                other = hit & ~own
                samples = []
                ys, xs = np.nonzero(other)
                for y, x in list(zip(ys, xs))[:: max(1, len(ys) // 3)][:3]:
                    samples.append({'x': int(x), 'y': int(y), 'ink_before': N[y, x].tolist(), 'painted_when_focused': F[y, x].tolist()})
                rows.append({'focused': who, 'outline_pixels': int(ring.sum()), 'text_ink_repainted': int(hit.sum()),
                             'of_which_other_elements_text': int(other.sum()), 'samples': samples})
                if k in (2, 3, 4, 6):
                    os.makedirs(os.path.join(m.HERE, 'focus-outline', 'shots'), exist_ok=True)
                    Image.fromarray(F.astype(np.uint8)).save(os.path.join(m.HERE, 'focus-outline', 'shots', 'focused-%d-%s.png' % (k, scheme)))
            res[scheme] = rows
            ctx.close()
        br.close()
    srv.shutdown()
    return res

def visited():
    out = prep('visited')
    srv, base = m.serve(out)
    res = {}
    with sync_playwright() as p:
        br = launch(p)
        for scheme in ('light', 'dark'):
            ctx = br.new_context(viewport={'width': 1280, 'height': 900}, color_scheme=scheme, device_scale_factor=1, bypass_csp=True)
            page = ctx.new_page(); page.goto(base + '/')
            before = m.shot(page)
            page.click('main a[href="/other/"]'); page.wait_for_load_state('load')
            page.click('main a[href="/"]'); page.wait_for_load_state('load')
            A = m.shot(page)
            page.add_style_tag(content=m.HIDE_TEXT)
            B = m.shot(page)
            rows = []
            rects = page.evaluate('''() => Array.from(document.querySelectorAll('a[href="/other/"]')).map(a => { const r = a.getBoundingClientRect();
                return {text: a.textContent, rect: [r.left+scrollX, r.top+scrollY, r.right+scrollX, r.bottom+scrollY]} })''')
            for r in rects:
                l, t, rr, b = [int(v) for v in r['rect']]
                a, bb, bf = A[t:b, l:rr].reshape(-1, 3), B[t:b, l:rr].reshape(-1, 3), before[t:b, l:rr].reshape(-1, 3)
                ink = np.any(a != bb, axis=1)
                cr = m.contrast(a[ink], bb[ink])
                i = int(np.argmax(cr))
                cr0 = m.contrast(bf[ink], bb[ink])
                rows.append({'link': r['text'], 'ink_colour_visited': a[ink][i].tolist(), 'behind': bb[ink][i].tolist(), 'contrast_visited': round(float(cr.max()), 2),
                             'ink_colour_unvisited': bf[ink][int(np.argmax(cr0))].tolist(), 'contrast_unvisited': round(float(cr0.max()), 2)})
            third, ink = m.third_colour_mask(A, B, m.PAL[scheme]['fg'])
            res[scheme] = {'links': rows, 'third_colour_pixels': int(third.sum())}
            os.makedirs(os.path.join(m.HERE, 'visited', 'shots'), exist_ok=True)
            Image.fromarray(A.astype(np.uint8)).save(os.path.join(m.HERE, 'visited', 'shots', 'visited-%s.png' % scheme))
            ctx.close()
        br.close()
    srv.shutdown()
    return res

def svg():
    out = prep('svg-image')
    srv, base = m.serve(out)
    res = {}
    with sync_playwright() as p:
        br = launch(p)
        for scheme in ('light', 'dark'):
            ctx = br.new_context(viewport={'width': 1280, 'height': 900}, color_scheme=scheme, device_scale_factor=1)
            page = ctx.new_page(); page.goto(base + '/')
            A = m.shot(page)
            r = page.evaluate('() => { const r = document.querySelector("main img").getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom] }')
            l, t, rr, b = [int(v) for v in r]
            crop = A[t:b, l:rr]
            bg = np.array(m.PAL[scheme]['bg'][0])
            rows = {}
            for name, (y0, y1) in {'line 1 (fill #eeeeee)': (10, 55), 'line 2 (fill #000000)': (62, 92)}.items():
                c = crop[y0:y1].reshape(-1, 3)
                ink = np.any(np.abs(c - bg) > 2, axis=1)
                rows[name] = {'ink_pixels': int(ink.sum()), 'best_contrast_against_page': round(float(m.contrast(c[ink], bg).max()), 2) if ink.any() else None}
            e = {'image_text': rows}
            # focus / script inside <img>
            page.keyboard.press('Tab'); page.keyboard.press('Tab'); page.keyboard.press('Tab')
            e['third_tab_stop_in_page'] = page.evaluate('() => document.activeElement.outerHTML.slice(0, 80)')
            e['csp_violations_or_script_in_page'] = page.evaluate('() => document.title')
            # follow the page's own link to the file
            page.click('main a[href="/img/words.svg"]'); page.wait_for_load_state('load')
            e['after_clicking_the_link'] = page.evaluate('''() => ({url: location.pathname, origin_same: location.origin === "%s", root: document.documentElement.localName,
                script_ran: document.documentElement.getAttribute("data-script-ran"), title: document.title,
                focused: document.activeElement ? document.activeElement.localName : null, lang: document.documentElement.getAttribute("lang")})''' % base)
            res[scheme] = e
            ctx.close()
        br.close()
    srv.shutdown()
    return res

if __name__ == '__main__':
    which = sys.argv[1]
    r = {'focus': focus, 'visited': visited, 'svg': svg}[which]()
    folder = {'focus': 'focus-outline', 'visited': 'visited', 'svg': 'svg-image'}[which]
    json.dump(r, open(os.path.join(m.HERE, folder, 'state-result.json'), 'w'), indent=1, ensure_ascii=False)
    print(json.dumps(r, indent=1, ensure_ascii=False)[:6000])
