#!/usr/bin/env python3
"""NOT THE FROZEN COMPARER. A copy of compare.py with one line added, made by
the rebuilder after the freeze. Its figures are not pre-registered and decide
nothing. The frozen compare.py gives the result of the experiment.

The one change: when collecting "visible text" (and so heading text), a
subtree marked aria-hidden="true" is skipped. compare.py already honours
aria-hidden for images (such an image counts as decorative) and reads link
names and landmarks from the accessibility tree, but for text it counts
aria-hidden content. unremarkable.me writes its name twice in one place: once
clipped to nothing for the eye and exposed to assistive technology, once
visible and aria-hidden. A sighted reader sees one word and a screen reader
says one word; compare.py counts two. See results/unremarkable-summary.md.

Original description follows.

The comparer: measure E of EXPERIMENT-3.md.

    python3 -I compare.py original_dir rebuilt_dir [out.json]

Loads every .html file of both directories in headless Chrome (pages are
paired by their path in the directory) and extracts, from the body in
reading order: the visible text; headings (level, text); links (resolved
target, accessible name); images (file name, alt, or "decorative");
landmarks; table cells; form controls (kind, label, name). A page is fully
preserved if all seven are equal.

The only normalisations: runs of white space become one space and the ends
are trimmed; class names, wrapper elements and id values are ignored. A link
to a place on a page is compared by where it lands (the text that starts at
the target), not by the id's spelling. An inline SVG marked aria-hidden
counts as a decorative image. Nothing else is forgiven. Definitions that had
to be chosen are listed in NOTES.md.
"""
import difflib
import json
import os
import re
import sys
from urllib.parse import unquote, urlsplit

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import chrome_util as cu  # noqa: E402

from playwright.sync_api import sync_playwright  # noqa: E402

CATEGORIES = ('text', 'headings', 'links', 'images', 'landmarks', 'tables', 'forms')
LANDMARK_ROLES = {'banner', 'navigation', 'main', 'contentinfo', 'complementary', 'region', 'form', 'search'}
MAX_DIFF_LINES = 60

JS_EXTRACT = r'''
() => {
  const all = Array.from(document.querySelectorAll('*'));
  const ord = new Map(all.map((e, i) => [e, i]));
  const squash = s => s.replace(/\s+/g, ' ').trim();
  const shown = e => e.checkVisibility({checkVisibilityCSS: true});
  const SKIP = new Set(['script', 'style', 'noscript', 'template', 'title', 'desc', 'head']);
  // Visible text: the DOM text of every rendered text node, in order, with a
  // space wherever a block-level box or a <br> starts or ends.
  function visibleText(root) {
    const parts = [];
    (function walk(n) {
      if (n.nodeType === 3) { if (n.parentElement && shown(n.parentElement)) parts.push(n.data); return; }
      if (n.nodeType !== 1) return;
      if (SKIP.has(n.localName)) return;
      if (n.getAttribute('aria-hidden') === 'true') return;   // NOT PRE-REGISTERED: the one change from compare.py
      const d = getComputedStyle(n).display;
      if (d === 'none') return;
      if (n.localName === 'textarea') return;
      const block = !(d.startsWith('inline') || d === 'contents' || d.startsWith('ruby'));
      if (block || n.localName === 'br') parts.push(' ');
      for (const c of n.childNodes) walk(c);
      if (block) parts.push(' ');
    })(root);
    return squash(parts.join(''));
  }
  const out = {};
  out.text = visibleText(document.body);
  out.headings = Array.from(document.querySelectorAll('h1,h2,h3,h4,h5,h6,[role="heading"]')).filter(shown).map(h => {
    const m = /^h([1-6])$/.exec(h.localName);
    const level = h.getAttribute('aria-level') || (m ? m[1] : '2');
    return [parseInt(level, 10), visibleText(h)];
  });
  out.links = Array.from(document.querySelectorAll('a[href],area[href]')).filter(shown).map(a => (
    {ord: ord.get(a), href: a.href, raw: a.getAttribute('href')}));
  // Images: img, top-level svg, and role=img. Decorative: empty alt, role
  // presentation or none, or aria-hidden on it or an ancestor.
  out.images = [];
  for (const e of document.querySelectorAll('img,svg,[role="img"]')) {
    if (e.parentElement && e.parentElement.closest('svg,[role="img"]')) continue;
    if (!shown(e)) continue;
    const role = e.getAttribute('role');
    const hidden = !!e.closest('[aria-hidden="true"]');
    if (e.localName === 'img') {
      let file = '';
      try { file = new URL(e.currentSrc || e.src, location.href).pathname.split('/').pop(); } catch (x) {}
      const alt = e.getAttribute('alt');
      if (hidden || alt === '' || role === 'presentation' || role === 'none') out.images.push({decorative: true});
      else out.images.push({file: file, alt: alt === null ? null : squash(alt)});
    } else {
      if (hidden || role === 'presentation' || role === 'none') out.images.push({decorative: true});
      else {
        const t = e.querySelector('title');
        out.images.push({file: '', alt: squash(e.getAttribute('aria-label') || (t ? t.textContent : '') || '')});
      }
    }
  }
  out.tables = Array.from(document.querySelectorAll('table')).filter(shown).map(t => {
    const rows = [];
    if (t.caption) rows.push(['caption', visibleText(t.caption)]);
    for (const r of t.rows) rows.push(Array.from(r.cells).map(c => c.localName + ': ' + visibleText(c)));
    return rows;
  });
  out.controls = Array.from(document.querySelectorAll('input,textarea,select,button')).filter(
    e => !(e.localName === 'input' && (e.getAttribute('type') || '').toLowerCase() === 'hidden')).map(e => {
    let kind = e.localName;
    if (e.localName === 'input') kind = (e.getAttribute('type') || 'text').toLowerCase();
    if (e.localName === 'button') kind = 'button:' + (e.getAttribute('type') || 'submit').toLowerCase();
    return {ord: ord.get(e), kind: kind, name: e.getAttribute('name') || '', shown: shown(e)};
  });
  // Where each id lands: the first 60 non-space characters of the page's text from that element on.
  out.landings = {};
  const end = document.createRange();
  for (const e of document.querySelectorAll('[id],a[name]')) {
    const r = document.createRange();
    r.setStartBefore(e);
    r.setEnd(document.body, document.body.childNodes.length);
    const s = r.toString().replace(/\s+/g, '').slice(0, 60);
    for (const key of [e.getAttribute('id'), e.localName === 'a' ? e.getAttribute('name') : null])
      if (key && !(key in out.landings)) out.landings[key] = s;
  }
  out.ords = all.length;
  return out;
}
'''


def squash(s):
    return re.sub(r'\s+', ' ', s or '').strip()


def extract_site(browser, directory):
    """{relative file: extraction} for every .html file in a directory."""
    srv, base = cu.serve(directory)
    pages = {}
    try:
        ctx = browser.new_context(viewport=cu.VIEWPORT, color_scheme='light')
        for rel in cu.html_files(directory):
            page = ctx.new_page()
            try:
                page.goto(base + '/' + rel, wait_until='load')
                cdp = ctx.new_cdp_session(page)
                d = page.evaluate(JS_EXTRACT)
                elements = cu.dom_elements(cdp)
                nodes, ax = cu.ax_by_backend(cdp)
                backend_ord = {e['backend']: i for i, e in enumerate(elements)}

                def name_of(o):
                    n = ax.get(elements[o]['backend']) if o < len(elements) else None
                    if n is None or n.get('ignored'):
                        return None
                    return squash(cu.ax_name(n))
                for a in d['links']:
                    a['name'] = name_of(a['ord'])
                for c in d['controls']:
                    c['label'] = name_of(c['ord'])
                marks = []
                for n in nodes:
                    if n.get('ignored'):
                        continue
                    role = cu.ax_role(n)
                    if role in LANDMARK_ROLES and n.get('backendDOMNodeId') in backend_ord:
                        marks.append((backend_ord[n['backendDOMNodeId']], role, squash(cu.ax_name(n))))
                d['landmarks'] = [[r, nm] for _, r, nm in sorted(marks)]
                d['url'] = base + '/' + rel
                pages[rel] = d
            finally:
                page.close()
        ctx.close()
    finally:
        srv.shutdown()
    return pages, base


def resolve_link(href, base, pages):
    """A link target with this copy's own origin removed and, for a link to a
    place on a page of the site, the id replaced by where it lands."""
    if not href.startswith(base + '/') and href != base:
        return href
    u = urlsplit(href)
    target = u.path + ('?' + u.query if u.query else '')
    if not u.fragment:
        return target
    rel = u.path.lstrip('/')
    if rel == '' or rel.endswith('/'):
        rel += 'index.html'
    if rel in pages:
        landing = pages[rel]['landings'].get(unquote(u.fragment))
        return target + ' #-> ' + ('NOWHERE' if landing is None else landing)
    return target + '#' + u.fragment


def page_lists(d, base, pages):
    """The seven comparable lists for one extracted page."""
    images = []
    for im in d['images']:
        images.append('decorative' if im.get('decorative') else 'file=%s alt=%s' % (im['file'], json.dumps(im['alt'], ensure_ascii=False)))
    tables = []
    for ti, t in enumerate(d['tables']):
        for ri, row in enumerate(t):
            tables.append('table %d row %d: %s' % (ti + 1, ri, ' | '.join(row)))
    return {
        'text': d['text'].split(' ') if d['text'] else [],
        'headings': ['h%d %s' % (lv, tx) for lv, tx in d['headings']],
        'links': ['%s  [%s]' % (resolve_link(a['href'], base, pages), a['name']) for a in d['links']],
        'images': images,
        'landmarks': ['%s %s' % (r, json.dumps(n, ensure_ascii=False)) for r, n in d['landmarks']],
        'tables': tables,
        'forms': ['%s label=%s name=%s' % (c['kind'], json.dumps(c['label'], ensure_ascii=False), c['name']) for c in d['controls']],
    }


def diff(a, b):
    lines = [l for l in difflib.unified_diff(a, b, 'original', 'rebuilt', lineterm='', n=0)][2:]
    more = len(lines) - MAX_DIFF_LINES
    return lines[:MAX_DIFF_LINES] + (['... %d more diff lines' % more] if more > 0 else [])


def words_lost(a, b):
    """How many of the original's words have no counterpart, in order, in the rebuild."""
    if a == b or not a:
        return 0
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    return len(a) - sum(m.size for m in sm.get_matching_blocks())


def text_diff(a, b):
    """Word-level differences with a little context, for the report."""
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    out = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal':
            continue
        out.append({'after': ' '.join(a[max(0, i1 - 4):i1]), 'original': ' '.join(a[i1:i2])[:300],
                    'rebuilt': ' '.join(b[j1:j2])[:300]})
        if len(out) >= MAX_DIFF_LINES:
            out.append({'more': 'further differences not listed'})
            break
    return out


def compare(original_dir, rebuilt_dir):
    with sync_playwright() as p:
        browser = cu.launch(p)
        orig, obase = extract_site(browser, original_dir)
        new, nbase = extract_site(browser, rebuilt_dir)
        chrome = browser.version
        browser.close()
    out = {'original': os.path.basename(os.path.abspath(original_dir)),
           'rebuilt': os.path.basename(os.path.abspath(rebuilt_dir)), 'chrome': chrome, 'pages': {}}
    preserved, worst = 0, (-1.0, '')
    for rel in sorted(orig):
        if rel not in new:
            n = len(orig[rel]['text'].split(' '))
            out['pages'][rel] = {'fully_preserved': False, 'missing_in_rebuild': True,
                                 'words_original': n, 'words_lost': n, 'percent_words_lost': 100.0}
            worst = max(worst, (100.0, rel))
            continue
        a, b = page_lists(orig[rel], obase, orig), page_lists(new[rel], nbase, new)
        entry = {}
        for cat in CATEGORIES:
            eq = a[cat] == b[cat]
            entry[cat] = {'equal': eq, 'original_count': len(a[cat]), 'rebuilt_count': len(b[cat])}
            if not eq:
                entry[cat]['diff'] = text_diff(a[cat], b[cat]) if cat == 'text' else diff(a[cat], b[cat])
        lost = words_lost(a['text'], b['text'])
        pct = round(100.0 * lost / len(a['text']), 3) if a['text'] else 0.0
        entry['words_original'] = len(a['text'])
        entry['words_rebuilt'] = len(b['text'])
        entry['words_lost'] = lost
        entry['percent_words_lost'] = pct
        entry['fully_preserved'] = all(entry[c]['equal'] for c in CATEGORIES)
        entry['differs_in'] = [c for c in CATEGORIES if not entry[c]['equal']]
        preserved += entry['fully_preserved']
        worst = max(worst, (pct, rel))
        out['pages'][rel] = entry
    by_cat = {c: sum(1 for e in out['pages'].values() if c in e and not e[c]['equal']) for c in CATEGORIES}
    total = len(orig)
    out['summary'] = {
        'pages_original': total,
        'pages_fully_preserved': preserved,
        'percent_fully_preserved': round(100.0 * preserved / total, 2) if total else 0.0,
        'worst_percent_words_lost': worst[0],
        'worst_page': worst[1],
        'pages_differing_by_category': by_cat,
        'pages_missing_in_rebuild': sorted(r for r in orig if r not in new),
        'pages_only_in_rebuild': sorted(r for r in new if r not in orig),
    }
    return out


def main(argv):
    if len(argv) not in (3, 4):
        print('usage: python3 -I compare.py original_dir rebuilt_dir [out.json]', file=sys.stderr)
        return 2
    out = compare(argv[1], argv[2])
    text = json.dumps(out, ensure_ascii=False, indent=1)
    if len(argv) == 4:
        with open(argv[3], 'w', encoding='utf-8') as f:
            f.write(text + '\n')
        print(json.dumps(out['summary'], indent=1))
    else:
        print(text)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
