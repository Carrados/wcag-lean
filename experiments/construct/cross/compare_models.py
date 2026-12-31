#!/usr/bin/env python3
"""Compares Lean's models of a site's pages with what the compiler predicts.

    python3 -I compare_models.py site.json assets_dir [--json out.json]

Compiles the site (compile.py, which writes manifest.json), converts it to
Lean (json2lean.py --models), has Lean evaluate pageNodes, pageHNodes,
pageItems, pageKeys and pageLPage on every page, and compares, page by page:

  interactive elements (role and name, in order)   Lean pageNodes  vs manifest "interactive"
  tab stops                                        Lean pageKeys   vs manifest "tab_order"
  ids                                              Lean node ids   vs manifest "ids"
  images                                           Lean image leaves vs manifest "images"
  text, its colour roles and its language          Lean text leaves vs manifest "text"

Needs `lean` on PATH and the project built. It changes nothing and applies no
allowance: every difference is counted under a named kind.
"""
import collections
import difflib
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CONSTRUCT = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(CONSTRUCT))
WS = ' \t\n\x0c\r'


def dec(tok):
    if tok == '-':
        return None
    if tok == 'e':
        return ''
    return ''.join(chr(int(x)) for x in tok.split('.'))


def squash(s):
    return ''.join(sorted(c for c in s if c not in WS))


def page_file(path):
    p = path.lstrip('/')
    if p.endswith('.html'):
        return p
    if p and not p.endswith('/'):
        p += '/'
    return p + 'index.html'


def lean_models(site_json, work):
    lean_file = os.path.join(work, 'site.lean')
    r = subprocess.run([sys.executable, '-I', os.path.join(HERE, 'json2lean.py'), site_json, lean_file, '--models'],
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit('json2lean: ' + r.stdout + r.stderr)
    py_fp = r.stdout.split()[1:3]
    out = os.path.join(work, 'site.out')
    with open(out, 'wb') as f:
        subprocess.run(['lean', lean_file], stdout=f, stderr=subprocess.STDOUT, cwd=ROOT,
                       env=dict(os.environ, LEAN_PATH=os.path.join(ROOT, '.lake', 'build', 'lib', 'lean')))
    pages = collections.defaultdict(lambda: {'nodes': [], 'hidden': [], 'runs': [], 'images': [], 'links': []})
    ok = fp = None
    with open(out, encoding='utf-8') as f:
        for line in f:
            t = line.split()
            if not t:
                continue
            if t[0] == 'LEAN_OK':
                ok = t[1] == 'true'
            elif t[0] == 'LEAN_FP':
                fp = t[1:3]
            elif t[0] == 'P':
                pg = pages[int(t[1])]
                pg['path'], pg['lang'] = dec(t[2]), dec(t[3])
                pg['stops'] = int(t[4].split('=')[1])
                pg['lpagelang'] = dec(t[6].split('=')[1])
            elif t[0] == 'N':
                pages[int(t[1])]['nodes'].append({'role': dec(t[2]), 'interactive': t[3] == 'true', 'focusable': t[4] == 'true',
                                                  'name': dec(t[5]), 'id': dec(t[6]), 'text': dec(t[7])})
            elif t[0] == 'H':
                pages[int(t[1])]['hidden'].append({'role': dec(t[2]), 'focusable': t[3] == 'true'})
            elif t[0] == 'R':
                pages[int(t[1])]['runs'].append({'fg': t[2], 'bg': t[3], 'lang': dec(t[4]), 'text': dec(t[5])})
            elif t[0] == 'G':
                pages[int(t[1])]['images'].append({'src': dec(t[2]), 'alt': dec(t[3]), 'decorative': t[4] == 'true'})
            elif t[0] == 'A':
                pages[int(t[1])]['links'].append({'name': dec(t[2]), 'href': dec(t[3])})
            elif 'error' in line:
                raise SystemExit('lean: ' + line)
    if fp != py_fp:
        raise SystemExit('fingerprint mismatch: Lean does not hold the site the JSON holds')
    return ok, pages


def compare(site_json, assets):
    with open(site_json, encoding='utf-8') as f:
        site = json.load(f)
    work = tempfile.mkdtemp(prefix='crossmodels-')
    out_dir = os.path.join(work, 'out')
    r = subprocess.run([sys.executable, '-I', os.path.join(CONSTRUCT, 'compile.py'), site_json, assets, out_dir],
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit('compile.py: ' + r.stdout + r.stderr)
    with open(os.path.join(out_dir, 'manifest.json'), encoding='utf-8') as f:
        manifest = json.load(f)
    lean_ok, lean = lean_models(site_json, work)
    kinds = collections.Counter()       # kind -> number of differences
    pages_with = collections.defaultdict(set)
    examples = {}
    totals = collections.Counter()

    def note(kind, i, example=None, n=1):
        kinds[kind] += n
        pages_with[kind].add(i)
        if example is not None and kind not in examples:
            examples[kind] = example

    for i, (page, m) in enumerate(zip(site['pages'], manifest['pages'])):
        L = lean[i]
        # ---------- interactive elements
        li = [(n['role'], n['name']) for n in L['nodes'] if n['interactive']]
        mi = [(e['role'], e['name']) for e in m['interactive']]
        totals['interactive elements in the manifest'] += len(mi)
        totals['interactive nodes in the Lean model'] += len(li)
        a = b = 0
        if li[:1] == mi[:1]:
            totals['interactive elements the same in both (role, name, position)'] += 1
        else:
            note('skip link differs', i, {'lean': li[:1], 'manifest': mi[:1]})
        a = b = 1
        home = page_file(page['path']) == 'index.html'
        if not home:
            e = m['interactive'][b]
            assert e.get('href') == '/', e
            note('site-name home link: in the compiled page, not in the Lean model', i,
                 {'page': page['path'], 'manifest': [e['role'], e['name']]})
            b += 1
        for n in m['nav']:
            if n['current']:
                note('current navigation item: a link in the Lean model, plain text in the compiled page', i,
                     {'page': page['path'], 'lean': list(li[a])})
                assert li[a] == ('link', n['text']), (li[a], n)
                a += 1
            else:
                if li[a] == mi[b]:
                    totals['interactive elements the same in both (role, name, position)'] += 1
                else:
                    note('navigation link differs', i, {'lean': li[a], 'manifest': mi[b]})
                a += 1
                b += 1
        rest_l, rest_m = li[a:], mi[b:]
        if len(rest_l) != len(rest_m):
            note('page content: the two lists have different lengths', i,
                 {'page': page['path'], 'lean': len(rest_l), 'manifest': len(rest_m)})
            sm = difflib.SequenceMatcher(None, rest_l, rest_m, autojunk=False)
            totals['interactive elements the same in both (role, name, position)'] += sum(bl.size for bl in sm.get_matching_blocks())
        else:
            for x, y in zip(rest_l, rest_m):
                if x == y:
                    totals['interactive elements the same in both (role, name, position)'] += 1
                elif x[0] != y[0]:
                    note('role differs', i, {'page': page['path'], 'lean': list(x), 'manifest': list(y)})
                elif squash(x[1] or '') == squash(y[1]):
                    note('name differs only in the order or spacing of its parts (image in a link, or a line break)', i,
                         {'page': page['path'], 'lean': x[1], 'manifest': y[1]})
                else:
                    note('name differs in its characters', i, {'page': page['path'], 'lean': x[1], 'manifest': y[1]})
        # ---------- tab stops
        tm = len(m['tab_order'])
        totals['tab stops in the manifest'] += tm
        totals['tab stops in the Lean keyboard model'] += L['stops']
        expect = tm - (0 if home else 1) + sum(1 for n in m['nav'] if n['current'])
        if L['stops'] != tm:
            note('tab stop count differs on the page', i, {'page': page['path'], 'lean': L['stops'], 'manifest': tm})
        if L['stops'] != expect:
            note('tab stop count differs beyond the home link and current navigation item', i,
                 {'page': page['path'], 'lean': L['stops'], 'manifest': tm})
        # ---------- ids
        lids = [n['id'] for n in L['nodes'] if n['id'] is not None]
        mids = m['ids']
        totals['ids in the manifest'] += len(mids)
        if len(lids) != len(mids):
            note('number of ids differs', i, {'page': page['path'], 'lean': len(lids), 'manifest': len(mids)})
        la, ma = [x for x in lids if not x.startswith('x-')], [x for x in mids if not x.startswith('x-')]
        if la != ma:
            note('author anchors differ', i, {'page': page['path'], 'lean': la[:5], 'manifest': ma[:5]})
        for x, y in zip([x for x in lids if x.startswith('x-')], [x for x in mids if x.startswith('x-')]):
            if x != y:
                note('compiler id spelled differently (x-iii... in Lean, x-f<n> in the compiler)', i, {'lean': x, 'manifest': y})
        # ---------- images
        lg = [(g['src'], g['alt'] or '', g['decorative']) for g in L['images']]
        mg = [(g['src'], g['alt'], g['decorative']) for g in m['images']]
        totals['images in the manifest'] += len(mg)
        if lg != mg:
            if sorted(lg) == sorted(mg):
                note('images: same set, different order (an image in a link comes after the link text in Lean, before it in the compiler)',
                     i, {'page': page['path']})
            else:
                note('images differ', i, {'page': page['path'], 'lean': lg[:3], 'manifest': mg[:3]})
        if len(L['hidden']) != sum(1 for g in mg if g[2]):
            note('hidden nodes differ from decorative images', i)
        # ---------- page language
        if L['lpagelang'] != m['lang']:
            note('page language differs', i, {'lean': L['lpagelang'], 'manifest': m['lang']})
        # ---------- text, colour roles, language (per character that is not ASCII white space)
        lc = [(c, r['fg'], r['bg'], r['lang'] if r['lang'] is not None else L['lang'], k)
              for k, r in enumerate(L['runs']) for c in r['text'] if c not in WS]
        mc = [(c, t['color'], t['background'], t['lang'], k) for k, t in enumerate(m['text']) for c in t['text'] if c not in WS]
        totals['text characters (not white space) in the manifest'] += len(mc)
        totals['text runs in the manifest'] += len(m['text'])
        if [x[0] for x in lc] != [x[0] for x in mc]:
            note('text differs (the characters of the page, in order)', i,
                 {'page': page['path'], 'lean_chars': len(lc), 'manifest_chars': len(mc)})
        else:
            seen = set()
            for x, y in zip(lc, mc):
                for what, p, q in (('text colour role', x[1], y[1]), ('background role', x[2], y[2]), ('language', x[3], y[3])):
                    if p != q:
                        kind = '%s: Lean %s, compiler %s' % (what, p, q)
                        key = (kind, y[4])
                        note(kind + ' (characters)', i)
                        if key not in seen:
                            seen.add(key)
                            note(kind + ' (text runs)', i, {'page': page['path'], 'run': m['text'][y[4]]['text'][:60]})
    rows = [{'kind': k, 'count': v, 'pages': len(pages_with[k]), 'example': examples.get(k)} for k, v in sorted(kinds.items())]
    return {'site': os.path.relpath(site_json, CONSTRUCT), 'pages': len(site['pages']), 'lean_ok': lean_ok,
            'totals': dict(totals), 'differences': rows}


def main(argv):
    args = [a for a in argv[1:] if not a.startswith('--')]
    if len(args) < 2:
        print(__doc__)
        return 2
    res = compare(args[0], args[1])
    if '--json' in argv:
        with open(args[2], 'w', encoding='utf-8') as f:
            json.dump(res, f, ensure_ascii=False, indent=1)
    print('## %s (%d pages, Lean ok = %s)\n' % (res['site'], res['pages'], res['lean_ok']))
    print('| Total | Count |\n|---|---|')
    for k, v in res['totals'].items():
        print('| %s | %d |' % (k, v))
    print('\n| Kind of difference | Count | Pages |\n|---|---|---|')
    for r in res['differences']:
        print('| %s | %d | %d |' % (r['kind'], r['count'], r['pages']))
    print()
    for r in res['differences']:
        if r['example'] is not None:
            print('- example, %s: `%s`' % (r['kind'], json.dumps(r['example'], ensure_ascii=False)[:300]))
    print()
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
