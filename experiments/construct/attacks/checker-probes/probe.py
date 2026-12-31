#!/usr/bin/env python3
"""Cheap probes of check.py itself: each line is a site variant and whether the checker accepts it."""
import copy, json, os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
CHECK = os.path.join(HERE, '..', '..', 'check.py')
BASE = {"name": "S", "lang": "en", "nav": [], "footer": [], "pages": [{"path": "/", "title": "T", "blocks": [
    {"h": 2, "content": ["H"], "anchor": "a"}, {"p": [{"link": ["x"], "href": "/"}]},
    {"form": {"action": "/", "method": "get", "fields": [{"kind": "text", "label": "L", "name": "n"}], "submit": "S"}}]}]}
def run(label, raw):
    with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False, encoding='utf-8') as f:
        f.write(raw)
    r = subprocess.run([sys.executable, '-I', CHECK, f.name], capture_output=True, text=True)
    os.unlink(f.name)
    print('%-8s %-62s %s' % ('ACCEPT' if r.returncode == 0 else 'reject', label, '' if r.returncode == 0 else r.stdout.splitlines()[0][:70]))
def variant(label, fn):
    s = copy.deepcopy(BASE); fn(s); run(label, json.dumps(s))
link = lambda s: s['pages'][0]['blocks'][1]['p'][0]
for h in ['//evil.example/', '/\\evil.example/', 'javascript:alert(1)', 'JAVASCRIPT:alert(1)', ' javascript:alert(1)', 'data:text/html,x', 'HTTPS://example.com/',
          'https://', 'https:example.com', '/a\tb', '/a b', '/x#x-main', '#x-main', '/#a', '/#nope', '/?q=1#a', '/%2f%2fevil.example', '/..%2f..%2f', '/../../etc',
          'https://example.com/#x-main', 'http://127.0.0.1/#x-f1', 'mailto:', 'tel:', 'vbscript:x', 'blob:x', 'file:///etc/passwd', '/\u200bx', '/x\u00a0', 'ftp://x']:
    variant('href %r' % h, lambda s, h=h: link(s).__setitem__('href', h))
for a in ['x-main', 'x-f1', 'A', '1a', 'a b', 'a', '']:
    variant('second anchor %r' % a, lambda s, a=a: s['pages'][0]['blocks'].append({"h": 2, "content": ["H"], "anchor": a}))
for n in ['x-main', 'x-f1', 'id', 'N', '1n', 'n']:
    variant('second field name %r' % n, lambda s, n=n: s['pages'][0]['blocks'][2]['form']['fields'].append({"kind": "text", "label": "L", "name": n}))
for p in ['/styles.css', '/manifest.json', '/index.html', '/a/../b', '/a//b', '/./a', '/A', '/a.svg', '/.htaccess', '/' + 'a' * 300]:
    variant('second page path %r' % p[:40], lambda s, p=p: s['pages'].append({"path": p, "title": "T", "blocks": []}))
for l in ['und', 'zxx', 'qq', 'und-Zsye', 'en-u-em-emoji', 'e', 'english', 'en_GB', 'en-', '']:
    variant('site lang %r' % l, lambda s, l=l: s.__setitem__('lang', l))
for t in ['\U0001D159', '\U0001D9FF', '\u200b', '\u00a0', '\u2800', '\u3164', '\ufffc', '\u034f', '.', '\u202e']:
    variant('link text U+%04X' % ord(t), lambda s, t=t: link(s).__setitem__('link', [t]))
raw = json.dumps(BASE)
run('duplicate key "lang"', raw[:-1] + ', "lang": "fr"}')
run('float width', raw.replace('"blocks": [', '"blocks": [{"image": {"src": "/a.png", "alt": "a", "width": 1.0, "height": 1}}, ', 1))
run('width 1e2', raw.replace('"blocks": [', '"blocks": [{"image": {"src": "/a.png", "alt": "a", "width": 1e2, "height": 1}}, ', 1))
run('width true', raw.replace('"blocks": [', '"blocks": [{"image": {"src": "/a.png", "alt": "a", "width": true, "height": 1}}, ', 1))
run('width 5000 digits', raw.replace('"blocks": [', '"blocks": [{"image": {"src": "/a.png", "alt": "a", "width": %s, "height": 1}}, ' % ('9' * 5000), 1))
run('NaN', raw.replace('"blocks": [', '"blocks": [{"image": {"src": "/a.png", "alt": "a", "width": NaN, "height": 1}}, ', 1))
run('lone surrogate in text', raw.replace('"T"', '"T\\ud800"', 1))
run('NUL in text', raw.replace('"T"', '"T\\u0000"', 1))
run('BOM at start', '\ufeff' + raw)
run('block with two kinds (p and code)', raw.replace('{"p": [', '{"code": "x", "p": [', 1))
run('link in link', raw.replace('"link": ["x"]', '"link": [{"link": ["y"], "href": "/"}]', 1))
run('link in em in link', raw.replace('"link": ["x"]', '"link": [{"em": [{"link": ["y"], "href": "/"}]}]', 1))
run('7 levels of quote', json.dumps(dict(BASE, footer=[{"quote": [{"quote": [{"quote": [{"quote": [{"quote": [{"quote": [{"quote": []}]}]}]}]}]}]}])))
