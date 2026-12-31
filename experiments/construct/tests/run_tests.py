#!/usr/bin/env python3
"""Runs every test of the Experiment 3 tools.

    python3 -I tests/run_tests.py            # everything (needs Chrome)
    python3 -I tests/run_tests.py --no-chrome

1. Every file in tests/reject/ is rejected, for the one rule named in
   expected.json, and the compiler refuses it.
2. Every file in tests/valid/ is accepted.
3. Hostile strings: the compiled pages contain only the compiler's own
   elements, attributes, classes and ids, and the hostile text survives as text.
4. The stylesheet uses nothing on LANGUAGE.md's forbidden list.
5. (Chrome) The harness finds no mismatch on the valid sites, and does find
   each fault planted in a copy.
6. (Chrome) The comparer says a page equals itself, and finds planted differences.
"""
import json
import os
import re
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
import check      # noqa: E402
import compile as compiler  # noqa: E402

from bs4 import BeautifulSoup  # noqa: E402

FAILS = []
COUNT = [0]


def ok(cond, what):
    COUNT[0] += 1
    if not cond:
        FAILS.append(what)
        print('FAIL: ' + what)


# What a compiled page may contain, and nothing else.
ALLOWED = {
    'html': {'lang'}, 'head': set(), 'body': set(), 'title': set(),
    'meta': {'charset', 'http-equiv', 'content', 'name'}, 'link': {'rel', 'href'},
    'p': {'class', 'lang'}, 'a': {'href', 'aria-current'}, 'header': {'lang'}, 'footer': {'lang'},
    'nav': {'aria-label', 'lang'}, 'ul': {'lang'}, 'ol': set(), 'li': set(), 'main': {'id'},
    'h1': set(), 'h2': {'id'}, 'h3': {'id'}, 'h4': {'id'}, 'em': set(), 'strong': set(), 'code': set(),
    'br': set(), 'span': {'lang'}, 'img': {'src', 'alt', 'width', 'height'}, 'blockquote': set(),
    'pre': set(), 'hr': set(), 'figure': set(), 'figcaption': set(), 'table': set(), 'caption': set(),
    'thead': set(), 'tbody': set(), 'tr': set(), 'th': {'scope'}, 'td': set(), 'div': {'class'},
    'form': {'action', 'method'}, 'label': {'for'}, 'input': {'type', 'id', 'name', 'required', 'value'},
    'textarea': {'id', 'name', 'required'}, 'fieldset': set(), 'legend': set(), 'button': {'type'},
}
CLASSES = {'x-skip', 'x-site', 'x-image', 'x-card', 'x-field', 'x-check', 'x-option'}
HREF_OK = re.compile(r'^(https://|http://|mailto:|tel:|/(?!/)|#[a-z])')


def collect_strings(o, out):
    if isinstance(o, str):
        out.append(o)
    elif isinstance(o, dict):
        for k, v in o.items():
            if k not in ('kind', 'method', 'name', 'src', 'lang', 'anchor'):
                collect_strings(v, out)
    elif isinstance(o, list):
        for v in o:
            collect_strings(v, out)


def test_rejects():
    with open(os.path.join(HERE, 'reject', 'expected.json')) as f:
        expected = json.load(f)
    files = sorted(f for f in os.listdir(os.path.join(HERE, 'reject')) if f != 'expected.json')
    ok(set(files) == set(expected), 'reject/ files match expected.json')
    ok(len(files) >= 25, 'at least 25 reject cases (%d)' % len(files))
    for f in files:
        site, problems = check.load_site(os.path.join(HERE, 'reject', f))
        rules = sorted(set(p.rule for p in problems))
        ok(rules == [expected[f]], 'reject/%s: expected only %s, got %s' % (f, expected[f], rules))
        if site is not None:
            tmp = tempfile.mkdtemp()
            try:
                compiler.compile_site(site, os.path.join(HERE, 'assets'), os.path.join(tmp, 'out'))
                ok(False, 'reject/%s: the compiler compiled it' % f)
            except ValueError:
                ok(not os.path.exists(os.path.join(tmp, 'out')), 'reject/%s: nothing written' % f)
            finally:
                shutil.rmtree(tmp, ignore_errors=True)
    print('rejects: %d files' % len(files))


def compile_valid(name, tmp):
    site, problems = check.load_site(os.path.join(HERE, 'valid', name + '.json'))
    ok(not problems, 'valid/%s.json accepted (%s)' % (name, [str(p) for p in problems][:3]))
    out = os.path.join(tmp, name)
    compiler.compile_site(site, os.path.join(HERE, 'assets'), out)
    return site, out


def test_hostile(tmp):
    for name in ('hostile', 'kitchen'):
        site, out = compile_valid(name, tmp)
        with open(os.path.join(out, 'manifest.json'), encoding='utf-8') as f:
            manifest = json.load(f)
        for mp in manifest['pages']:
            with open(os.path.join(out, mp['file']), encoding='utf-8') as f:
                html = f.read()
            for parser in ('lxml', 'html.parser'):
                soup = BeautifulSoup(html, parser)
                ids = []
                for el in soup.find_all(True):
                    ok(el.name in ALLOWED, '%s %s: element <%s> (%s)' % (name, mp['path'], el.name, parser))
                    for a, v in el.attrs.items():
                        ok(a in ALLOWED.get(el.name, set()), '%s %s: attribute %s on <%s> (%s)' % (name, mp['path'], a, el.name, parser))
                        ok(not a.lower().startswith('on') and a != 'style', '%s %s: handler or style attribute %s' % (name, mp['path'], a))
                    for c in el.get('class', []):
                        ok(c in CLASSES, '%s %s: class %s' % (name, mp['path'], c))
                    if el.has_attr('id'):
                        ids.append(el['id'])
                    if el.name in ('a',) and el.has_attr('href'):
                        ok(HREF_OK.match(el['href']) is not None, '%s %s: href %r' % (name, mp['path'], el['href']))
                    if el.name == 'form':
                        ok(HREF_OK.match(el['action']) is not None, '%s %s: action %r' % (name, mp['path'], el['action']))
                ok(ids == mp['ids'], '%s %s: ids are exactly the manifest\'s (%s)' % (name, mp['path'], parser))
                ok(len(ids) == len(set(ids)), '%s %s: no duplicate ids' % (name, mp['path']))
                ok(all(i.startswith('x-') or re.fullmatch(r'[a-z][a-z0-9-]*', i) for i in ids), '%s %s: id shapes' % (name, mp['path']))
                ok(len(soup.find_all('h1')) == 1 and len(soup.find_all('main')) == 1, '%s %s: one h1, one main' % (name, mp['path']))
                ok(len(soup.find_all('title')) == 1 and len(soup.find_all('body')) == 1, '%s %s: one title, one body' % (name, mp['path']))
                ok(len(soup.find_all('meta', attrs={'http-equiv': 'Content-Security-Policy'})) == 1, '%s %s: one CSP' % (name, mp['path']))
            # Every hostile string on this page survives as text, not markup.
            soup = BeautifulSoup(html, 'lxml')
            page_text = soup.get_text() + ' '.join(str(v) for el in soup.find_all(True) for v in el.attrs.values())
            page = [p for p in site['pages'] if p['path'] == mp['path']][0]
            strings = []
            collect_strings(page['blocks'], strings)
            missing = [s for s in strings if s not in page_text]
            ok(not missing, '%s %s: author strings missing from the page: %r' % (name, mp['path'], missing[:3]))
            ok('<script' not in html.lower().replace('&lt;script', ''), '%s %s: a script tag in the source' % (name, mp['path']))
    print('hostile strings: checked')


CSS_FORBIDDEN_PROPS = ['opacity', 'box-shadow', 'text-shadow', 'filter', 'backdrop-filter', 'mix-blend-mode',
                       'transform', 'position', 'float', 'z-index', 'animation', 'animation-name', 'transition',
                       'visibility', 'overflow', 'overflow-x', 'overflow-y', 'background-image', 'background',
                       'content', 'clip', 'clip-path', 'mask', 'translate', 'rotate', 'scale', 'inset', 'top', 'left',
                       'right', 'bottom', 'text-indent', 'border-image', 'will-change', 'contain', 'appearance']
CSS_COLOUR_WORDS = set('''transparent currentcolor aliceblue antiquewhite aqua aquamarine azure beige bisque black
blanchedalmond blue blueviolet brown burlywood cadetblue chartreuse chocolate coral cornflowerblue cornsilk crimson
cyan darkblue darkcyan darkgoldenrod darkgray darkgreen darkgrey darkkhaki darkmagenta darkolivegreen darkorange
darkorchid darkred darksalmon darkseagreen darkslateblue darkslategray darkslategrey darkturquoise darkviolet
deeppink deepskyblue dimgray dimgrey dodgerblue firebrick floralwhite forestgreen fuchsia gainsboro ghostwhite gold
goldenrod gray green greenyellow grey honeydew hotpink indianred indigo ivory khaki lavender lavenderblush lawngreen
lemonchiffon lightblue lightcoral lightcyan lightgoldenrodyellow lightgray lightgreen lightgrey lightpink
lightsalmon lightseagreen lightskyblue lightslategray lightslategrey lightsteelblue lightyellow lime limegreen
linen magenta maroon mediumaquamarine mediumblue mediumorchid mediumpurple mediumseagreen mediumslateblue
mediumspringgreen mediumturquoise mediumvioletred midnightblue mintcream mistyrose moccasin navajowhite navy
oldlace olive olivedrab orange orangered orchid palegoldenrod palegreen paleturquoise palevioletred papayawhip
peachpuff peru pink plum powderblue purple rebeccapurple red rosybrown royalblue saddlebrown salmon sandybrown
seagreen seashell sienna silver skyblue slateblue slategray slategrey snow springgreen steelblue tan teal thistle
tomato turquoise violet wheat white whitesmoke yellow yellowgreen canvas canvastext linktext visitedtext
activetext buttonface buttontext buttonborder field fieldtext highlight highlighttext selecteditem
selecteditemtext mark marktext graytext accentcolor accentcolortext'''.split())


def test_styles():
    with open(os.path.join(ROOT, 'styles.css'), encoding='utf-8') as f:
        css = f.read()
    css = re.sub(r'/\*.*?\*/', '', css, flags=re.S)
    low = css.lower()
    palette = set()
    for scheme in compiler.PALETTE.values():
        palette.update(v.lower() for v in scheme.values())
    hexes = re.findall(r'#[0-9a-f]+\b', low)
    ok(hexes and all(h in palette for h in hexes), 'stylesheet: every hex colour is in the palette (%s)' % sorted(set(hexes) - palette))
    ok(set(hexes) == palette, 'stylesheet: uses the whole palette, nothing else')
    for fn in ('rgb(', 'rgba(', 'hsl(', 'hsla(', 'hwb(', 'lab(', 'lch(', 'oklab(', 'oklch(', 'color(', 'color-mix(',
               'light-dark(', 'gradient(', 'url(', 'image(', 'image-set(', 'element(', 'attr(', 'calc(-', '@import',
               '@keyframes', '@font-face', '!important', 'expression('):
        ok(fn not in low, 'stylesheet: no %s' % fn)
    # declarations
    props = set()
    for sel_block in re.finditer(r'([^{}]+)\{([^{}]*)\}', low):
        sel, body = sel_block.group(1).strip(), sel_block.group(2)
        ok(not re.search(r':hover|:active|:focus(?!-visible)|:focus-within|:target|::?before|::?after|::selection|:checked|:disabled|:invalid|:valid', sel),
           'stylesheet: no state or generated-content selector (%s)' % sel)
        for d in body.split(';'):
            if ':' not in d:
                continue
            prop, val = d.split(':', 1)
            prop, val = prop.strip(), val.strip()
            props.add(prop)
            if prop.startswith('--'):
                ok(re.fullmatch(r'#[0-9a-f]{6}', val) is not None, 'stylesheet: custom property %s is a palette colour' % prop)
                continue
            ok(prop not in CSS_FORBIDDEN_PROPS, 'stylesheet: forbidden property %s' % prop)
            ok(not (prop == 'display' and 'none' in val), 'stylesheet: display none')
            ok(not (prop.startswith('margin') and re.search(r'(^|\s)-', val)), 'stylesheet: negative margin (%s)' % d.strip())
            words = set(re.findall(r'[a-z]+', re.sub(r'var\(--[a-z]+\)', '', val)))
            if prop in ('color', 'background-color', 'accent-color', 'outline', 'outline-color', 'caret-color',
                        'text-decoration-color', 'column-rule') or prop.startswith('border'):
                ok(not (words & CSS_COLOUR_WORDS), 'stylesheet: colour word in %s' % d.strip())
            if prop in ('color', 'background-color', 'accent-color'):
                ok(re.fullmatch(r'var\(--(page|surface|text|muted|link|visited)\)', val) is not None,
                   'stylesheet: %s is not a palette role' % d.strip())
            if ':focus-visible' in sel:
                ok(prop in ('outline', 'outline-offset'), 'stylesheet: :focus-visible sets only the outline')
    for need in ('a:visited', 'a:link'):
        ok(need in low, 'stylesheet: %s is set explicitly' % need)
    m = re.search(r'input, textarea, button \{([^}]*)\}', low)
    ok(m and 'color: var(--text)' in m.group(1) and 'background-color: var(--surface)' in m.group(1),
       'stylesheet: fields, textareas and buttons have text and background set from the table')
    # text colours only ever sit on backgrounds of the same scheme: both come from one :root block
    roots = re.findall(r':root\s*\{([^}]*)\}', low)
    ok(len(roots) == 2, 'stylesheet: one :root block per scheme')
    for scheme, body in zip(('light', 'dark'), roots):
        got = dict((k, v.strip()) for k, v in re.findall(r'--([a-z]+)\s*:\s*([^;]+);', body))
        ok(got == {k: v.lower() for k, v in compiler.PALETTE[scheme].items()}, 'stylesheet: %s palette matches LANGUAGE.md' % scheme)
    print('stylesheet: checked (%d properties used: %s)' % (len(props), ' '.join(sorted(p for p in props if not p.startswith('--')))))


def test_chrome(tmp):
    import harness
    import compare
    # 5a: no mismatch on the valid sites
    for name in ('kitchen', 'hostile'):
        out = os.path.join(tmp, name)
        res = harness.run(out)
        ok(res['summary']['pass'], 'harness: %s has no mismatch (%s)' % (name, json.dumps(res['summary']['mismatches'])))
    # 5b: planted faults in a copy of kitchen are each found
    src = os.path.join(tmp, 'kitchen')
    plants = {
        'M1': lambda h: h.replace('<h2 id="heading-two">', '<h2 id="x-main">', 1),
        'M2': lambda h: h.replace('>a link</a>', ' aria-label="Something else">a link</a>', 1),
        'M3': lambda h: h.replace('<p>Plain text, ', '<p aria-hidden="true">Plain text, ', 1),
        'M4': lambda h: h.replace('<span lang="fr">', '<span lang="de">', 1),
        'M6': lambda h: h.replace('<button type="submit">', '<button type="submit" tabindex="1">'),
        'M7': lambda h: h.replace(' alt="A red box"', '', 1),
    }
    for m, fn in plants.items():
        d = os.path.join(tmp, 'plant-' + m)
        shutil.copytree(src, d)
        p = os.path.join(d, 'index.html')
        with open(p, encoding='utf-8') as f:
            h = f.read()
        h2 = fn(h)
        ok(h2 != h, 'plant %s changed the page' % m)
        with open(p, 'w', encoding='utf-8') as f:
            f.write(h2)
        res = harness.run(d, only={'/'})
        got = res['summary']['mismatches']
        ok(got['light'][m] > 0 and got['dark'][m] > 0, 'harness: planted %s fault is found (%s)' % (m, json.dumps(got['light'])))
    for label, edit in (('third colour', lambda c: c.replace('a:link { color: var(--link); }', 'a:link { color: #777777; }')),
                        ('wrong background', lambda c: c.replace('.x-card { background-color: var(--surface);', '.x-card { background-color: var(--page);')),
                        ('text shadow', lambda c: c + '\np { text-shadow: 1px 1px 0 #ff0000; }\n'),
                        ('hidden link', lambda c: c + '\nfooter a { visibility: hidden; }\n')):
        d = os.path.join(tmp, 'plant-css-' + label.replace(' ', '-'))
        shutil.copytree(src, d)
        p = os.path.join(d, 'styles.css')
        with open(p, encoding='utf-8') as f:
            c = f.read()
        c2 = edit(c)
        ok(c2 != c, 'plant %s changed the stylesheet' % label)
        with open(p, 'w', encoding='utf-8') as f:
            f.write(c2)
        res = harness.run(d, only={'/'})
        got = res['summary']['mismatches']
        m = 'M3' if label == 'hidden link' else 'M5'
        ok(got['light'][m] > 0 and got['dark'][m] > 0, 'harness: planted %s is found under %s (%s)' % (label, m, json.dumps(got['light'])))
    # 6: the comparer
    same = compare.compare(src, src)
    ok(same['summary']['pages_fully_preserved'] == same['summary']['pages_original'] == 4, 'comparer: a site equals itself')
    edits = {
        'text': lambda h: h.replace('Quoted text', 'Quoted', 1),
        'headings': lambda h: h.replace('<h3>Card heading</h3>', '<h4>Card heading</h4>', 1),
        'links': lambda h: h.replace('<h2 id="heading-two">', '<h2>', 1).replace('<h3>Hostile strings</h3>', '<h3 id="heading-two">Hostile strings</h3>', 1),
        'images': lambda h: h.replace('alt="A red box"', 'alt="A box"', 1),
        'landmarks': lambda h: h.replace('<nav aria-label="Main"', '<nav aria-label="Primary"', 1),
        'tables': lambda h: h.replace('<td>cell 3</td>', '<td>cell three</td>', 1),
        'forms': lambda h: h.replace('name="email"', 'name="mail"', 1),
    }
    for cat, fn in edits.items():
        d = os.path.join(tmp, 'edit-' + cat)
        shutil.copytree(src, d)
        p = os.path.join(d, 'index.html')
        with open(p, encoding='utf-8') as f:
            h = f.read()
        h2 = fn(h)
        ok(h2 != h, 'edit %s changed the page' % cat)
        with open(p, 'w', encoding='utf-8') as f:
            f.write(h2)
        res = compare.compare(src, d)
        e = res['pages']['index.html']
        ok(cat in e['differs_in'] and not e['fully_preserved'], 'comparer: an edited %s is found (%s)' % (cat, e['differs_in']))
        ok(res['summary']['pages_fully_preserved'] == 3, 'comparer: the other pages still match after the %s edit' % cat)
    d = os.path.join(tmp, 'edit-missing')
    shutil.copytree(src, d)
    os.remove(os.path.join(d, 'second', 'index.html'))
    res = compare.compare(src, d)
    ok(res['summary']['pages_missing_in_rebuild'] == ['second/index.html'] and res['summary']['worst_percent_words_lost'] == 100.0,
       'comparer: a missing page counts as wholly lost')
    print('chrome: harness and comparer checked')


def main(argv):
    tmp = tempfile.mkdtemp(prefix='exp3-tests-')
    try:
        test_rejects()
        test_hostile(tmp)
        test_styles()
        if '--no-chrome' not in argv:
            test_chrome(tmp)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print('%d checks, %d failed' % (COUNT[0], len(FAILS)))
    return 1 if FAILS else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
