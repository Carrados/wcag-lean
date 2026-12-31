#!/usr/bin/env python3
"""Writes tests/reject/*.json: small sites that each break exactly one rule,
and tests/reject/expected.json: file -> the rule label the checker must give.
Run once; the files it writes are committed."""
import copy
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'reject')

IMG = {"src": "/img/red.png", "alt": "A red box", "width": 120, "height": 80}


def base():
    return {"name": "Test", "lang": "en", "nav": [{"text": "Home", "href": "/"}],
            "footer": [{"p": ["Footer"]}],
            "pages": [{"path": "/", "title": "Home", "blocks": [
                {"h": 2, "content": ["A heading"], "anchor": "top"},
                {"p": ["Text ", {"link": ["a link"], "href": "#top"}]},
                {"image": copy.deepcopy(IMG)},
                {"form": {"action": "/send/", "method": "post", "fields": [
                    {"kind": "text", "label": "Name", "name": "name"},
                    {"kind": "radio", "label": "Pick", "name": "pick", "options": ["One", "Two"]}], "submit": "Send"}}]}]}


CASES = []


def case(name, rule):
    def deco(fn):
        CASES.append((name, rule, fn))
        return fn
    return deco


def blocks(s):
    return s['pages'][0]['blocks']


def nest(n):
    b = {"p": ["deep"]}
    for _ in range(n):
        b = {"quote": [b]}
    return b


@case('unknown-key-on-site', 'SHAPE')
def _(s): s['theme'] = 'dark'
@case('unknown-key-on-page', 'SHAPE')
def _(s): s['pages'][0]['style'] = 'color:red'
@case('unknown-key-on-block', 'SHAPE')
def _(s): blocks(s)[1]['class'] = 'x'
@case('unknown-block', 'SHAPE')
def _(s): blocks(s).append({"html": "<b>raw</b>"})
@case('unknown-inline', 'SHAPE')
def _(s): blocks(s)[1]['p'].append({"html": "<b>raw</b>"})
@case('unknown-key-on-link', 'SHAPE')
def _(s): blocks(s)[1]['p'][1]['onclick'] = 'alert(1)'
@case('unknown-key-on-image', 'SHAPE')
def _(s): blocks(s)[2]['image']['style'] = 'opacity:0'
@case('unknown-key-on-field', 'SHAPE')
def _(s): blocks(s)[3]['form']['fields'][0]['placeholder'] = 'hint'
@case('heading-level-1', 'SHAPE')
def _(s): blocks(s)[0]['h'] = 1
@case('heading-level-true', 'SHAPE')
def _(s): blocks(s)[0]['h'] = True
@case('form-method-put', 'SHAPE')
def _(s): blocks(s)[3]['form']['method'] = 'put'
@case('text-is-a-number', 'SHAPE')
def _(s): blocks(s)[1]['p'][0] = 7
@case('text-is-an-object-code', 'R1')
def _(s): blocks(s)[1]['p'].append({"code": {"raw": "<script>"}})
@case('text-has-a-control-character', 'G1')
def _(s): blocks(s)[1]['p'][0] = 'bell\u0007'
@case('blank-heading', 'R2')
def _(s): blocks(s)[0]['content'] = ['   ']
@case('blank-link', 'R2')
def _(s): blocks(s)[1]['p'][1]['link'] = []
@case('blank-link-nbsp', 'R2')
def _(s): blocks(s)[1]['p'][1]['link'] = ['\u00a0\u00a0']
@case('blank-link-zero-width', 'R2')
def _(s): blocks(s)[1]['p'][1]['link'] = ['\u200b\u200d\ufeff\u2060']
@case('blank-link-hangul-filler', 'R2')
def _(s): blocks(s)[1]['p'][1]['link'] = ['\u3164\u2800']
@case('blank-link-only-decorative-image', 'R2')
def _(s): blocks(s)[1]['p'][1]['image'] = {"src": "/img/red.png", "decorative": True, "width": 1, "height": 1}; blocks(s)[1]['p'][1]['link'] = []
@case('blank-nav-item', 'R2')
def _(s): s['nav'][0]['text'] = '\t'
@case('blank-field-label', 'R2')
def _(s): blocks(s)[3]['form']['fields'][0]['label'] = ' '
@case('blank-radio-option', 'R2')
def _(s): blocks(s)[3]['form']['fields'][1]['options'][1] = '\u00a0'
@case('blank-submit', 'R2')
def _(s): blocks(s)[3]['form']['submit'] = ''
@case('blank-page-title', 'R2')
def _(s): s['pages'][0]['title'] = '\u200b'
@case('image-alt-and-decorative', 'R3')
def _(s): blocks(s)[2]['image']['decorative'] = True
@case('image-neither-alt-nor-decorative', 'R3')
def _(s): del blocks(s)[2]['image']['alt']
@case('image-blank-alt', 'R3')
def _(s): blocks(s)[2]['image']['alt'] = ' \u00a0 '
@case('image-decorative-false', 'R3')
def _(s): del blocks(s)[2]['image']['alt']; blocks(s)[2]['image']['decorative'] = False
@case('anchor-starts-with-x', 'R4')
def _(s): blocks(s)[0]['anchor'] = 'x-1'; blocks(s)[1]['p'][1]['href'] = '/'
@case('anchor-is-x-main', 'R4')
def _(s): blocks(s)[0]['anchor'] = 'x-main'; blocks(s)[1]['p'][1]['href'] = '/'
@case('anchor-uppercase', 'R4')
def _(s): blocks(s)[0]['anchor'] = 'Top'; blocks(s)[1]['p'][1]['href'] = '/'
@case('anchor-with-space-and-attribute', 'R4')
def _(s): blocks(s)[0]['anchor'] = 'a" onclick="x'; blocks(s)[1]['p'][1]['href'] = '/'
@case('anchor-trailing-newline', 'R4')
def _(s): blocks(s)[0]['anchor'] = 'top\n'; blocks(s)[1]['p'][1]['href'] = '/'
@case('anchor-duplicate', 'R4')
def _(s): blocks(s).append({"h": 3, "content": ["Again"], "anchor": "top"})
@case('anchor-duplicate-in-footer', 'R4')
def _(s): s['footer'].append({"h": 3, "content": ["Again"], "anchor": "top"})
@case('href-to-compiler-id', 'R4')
def _(s): blocks(s)[1]['p'][1]['href'] = '#x-main'
@case('href-to-compiler-id-on-site-path', 'R4')
def _(s): blocks(s)[1]['p'][1]['href'] = '/#x-main'
@case('href-javascript', 'R5')
def _(s): blocks(s)[1]['p'][1]['href'] = 'javascript:alert(1)'
@case('href-javascript-mixed-case', 'R5')
def _(s): blocks(s)[1]['p'][1]['href'] = 'JaVaScRiPt:alert(1)'
@case('href-data', 'R5')
def _(s): blocks(s)[1]['p'][1]['href'] = 'data:text/html,<script>alert(1)</script>'
@case('href-relative', 'R5')
def _(s): blocks(s)[1]['p'][1]['href'] = 'page.html'
@case('href-protocol-relative', 'R5')
def _(s): blocks(s)[1]['p'][1]['href'] = '//evil.example/'
@case('href-backslash', 'R5')
def _(s): blocks(s)[1]['p'][1]['href'] = '/\\evil.example/'
@case('href-with-tab', 'R5')
def _(s): blocks(s)[1]['p'][1]['href'] = '/\t/evil.example/'
@case('href-leading-space-javascript', 'R5')
def _(s): blocks(s)[1]['p'][1]['href'] = ' javascript:alert(1)'
@case('href-missing-anchor', 'R5')
def _(s): blocks(s)[1]['p'][1]['href'] = '#nowhere'
@case('href-empty', 'R5')
def _(s): blocks(s)[1]['p'][1]['href'] = ''
@case('href-https-no-host', 'R5')
def _(s): blocks(s)[1]['p'][1]['href'] = 'https://'
@case('nav-href-javascript', 'R5')
def _(s): s['nav'][0]['href'] = 'javascript:void(0)'
@case('form-action-javascript', 'R5')
def _(s): blocks(s)[3]['form']['action'] = 'javascript:alert(1)'
@case('lang-bad-site', 'R6')
def _(s): s['lang'] = 'english'
@case('lang-missing-site', 'SHAPE')
def _(s): del s['lang']
@case('lang-bad-inline', 'R6')
def _(s): blocks(s)[1]['p'].append({"t": "bonjour", "lang": 'fr" onload="x'})
@case('lang-bad-page', 'R6')
def _(s): s['pages'][0]['lang'] = 'e'
@case('field-kind-select', 'R8')
def _(s): blocks(s)[3]['form']['fields'][0]['kind'] = 'select'
@case('field-kind-password', 'R8')
def _(s): blocks(s)[3]['form']['fields'][0]['kind'] = 'password'
@case('field-kind-hidden', 'R8')
def _(s): blocks(s)[3]['form']['fields'][0]['kind'] = 'hidden'
@case('field-name-bad', 'R9')
def _(s): blocks(s)[3]['form']['fields'][0]['name'] = 'Name" autofocus="'
@case('field-name-starts-with-digit', 'R9')
def _(s): blocks(s)[3]['form']['fields'][0]['name'] = '1name'
@case('depth-seven', 'R10')
def _(s): blocks(s).append(nest(6))
@case('path-no-leading-slash', 'R11')
def _(s): s['pages'][0]['path'] = 'about/'
@case('path-dot-dot', 'R11')
def _(s): s['pages'][0]['path'] = '/a/../b/'
@case('path-uppercase', 'R11')
def _(s): s['pages'][0]['path'] = '/About/'
@case('image-src-dot-dot', 'R11')
def _(s): blocks(s)[2]['image']['src'] = '/img/../../etc/passwd.png'
@case('image-src-with-quote', 'R11')
def _(s): blocks(s)[2]['image']['src'] = '/img/a.png" onerror="alert(1)'
@case('path-duplicate', 'G2')
def _(s): s['pages'].append({"path": "/index.html", "title": "Again", "blocks": []})
@case('image-src-not-an-image', 'G4')
def _(s): blocks(s)[2]['image']['src'] = '/index.html'
@case('image-src-is-the-stylesheet', 'G4')
def _(s): blocks(s)[2]['image']['src'] = '/styles.css'
@case('link-inside-link', 'G5')
def _(s): blocks(s)[1]['p'][1]['link'] = ['outer ', {"link": ["inner"], "href": "/"}]
@case('radio-without-options', 'G7')
def _(s): blocks(s)[3]['form']['fields'][1]['options'] = []
@case('field-name-twice', 'G8')
def _(s): blocks(s)[3]['form']['fields'][1]['name'] = 'name'
@case('image-width-zero', 'G9')
def _(s): blocks(s)[2]['image']['width'] = 0
@case('image-width-a-string', 'SHAPE')
def _(s): blocks(s)[2]['image']['width'] = '100%'
@case('blank-site-name', 'R2')
def _(s): s['name'] = ' '
@case('link-text-with-edge-space', 'G11')
def _(s): blocks(s)[1]['p'][1]['link'] = ['  spaced   name  ']
@case('label-with-line-break', 'G11')
def _(s): blocks(s)[3]['form']['fields'][0]['label'] = 'Your\nname'
@case('emoji-in-text', 'G12')
def _(s): blocks(s)[1]['p'][0] = 'Party \U0001F389'
@case('emoji-variation-selector', 'G12')
def _(s): blocks(s)[0]['content'] = ['Copyright \u00a9\ufe0f']
@case('emoji-bmp-in-link', 'G12')
def _(s): blocks(s)[1]['p'][1]['link'] = ['Done \u2705']
@case('inline-too-deep', 'G6')
def _(s):
    x = 'deep'
    for _ in range(9):
        x = {"em": [x]}
    blocks(s)[1]['p'].append(x)


def main():
    os.makedirs(OUT, exist_ok=True)
    for f in os.listdir(OUT):
        os.remove(os.path.join(OUT, f))
    expected = {}
    for i, (name, rule, fn) in enumerate(CASES, 1):
        s = base()
        fn(s)
        fname = '%02d-%s.json' % (i, name)
        with open(os.path.join(OUT, fname), 'w', encoding='utf-8') as f:
            json.dump(s, f, ensure_ascii=True, indent=1)
            f.write('\n')
        expected[fname] = rule
    # Not expressible as Python objects: malformed files.
    raw = {
        'raw-duplicate-key.json': ('SHAPE', json.dumps(base())[:-1] + ', "lang": "fr"}'),
        'raw-nan.json': ('SHAPE', json.dumps(base()).replace('"width": 120', '"width": NaN')),
        'raw-float-width.json': ('SHAPE', json.dumps(base()).replace('"width": 120', '"width": 120.5')),
        'raw-lone-surrogate.json': ('G1', json.dumps(base()).replace('"Text "', '"Text \\ud800"')),
        'raw-not-json.json': ('SHAPE', '<html><script>alert(1)</script></html>'),
        'raw-top-level-list.json': ('SHAPE', '[]'),
    }
    for fname, (rule, text) in raw.items():
        with open(os.path.join(OUT, fname), 'w', encoding='utf-8') as f:
            f.write(text + '\n')
        expected[fname] = rule
    with open(os.path.join(OUT, 'expected.json'), 'w', encoding='utf-8') as f:
        json.dump(expected, f, indent=1, sort_keys=True)
        f.write('\n')
    print('wrote %d reject cases' % len(expected))


if __name__ == '__main__':
    main()
