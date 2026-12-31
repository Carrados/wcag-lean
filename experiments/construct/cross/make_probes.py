#!/usr/bin/env python3
"""Writes the cross-checker's own probe sites into probes/.

    python3 -I make_probes.py

Each probe is one small site aimed at a place where the Python checker
(check.py) and the Lean checker (Wcag.Built.ok) might part. The file name says
what is probed. No expected verdicts are stored: the table in CROSS-CHECK.md is
whatever the two checkers said.
"""
import copy
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'probes')
PROBES = []


def base():
    return {'name': 'Probe', 'lang': 'en', 'nav': [{'text': 'Home', 'href': '/'}],
            'footer': [{'p': ['Foot']}],
            'pages': [{'path': '/', 'title': 'Home', 'blocks': [{'p': ['Hello']}]}]}


def probe(name, fn=None, raw=None):
    if raw is not None:
        PROBES.append((name, raw))
        return
    s = base()
    r = fn(s)
    PROBES.append((name, json.dumps(r if r is not None else s, ensure_ascii=True, indent=1)))


def blocks(s):
    return s['pages'][0]['blocks']


def add(*bs):
    def f(s):
        blocks(s).extend(copy.deepcopy(bs))
    return f


IMG = {'src': '/img/a.png', 'alt': 'A picture', 'width': 10, 'height': 10}
DEC = {'src': '/img/a.png', 'decorative': True, 'width': 10, 'height': 10}


def form(fields, submit='Send', action='/send'):
    return {'form': {'action': action, 'method': 'post', 'fields': fields, 'submit': submit}}


def nest(kind, k, leaf):
    """k containers of the given kind(s) around leaf (a list of blocks)."""
    inner = leaf
    kinds = kind if isinstance(kind, list) else [kind] * k
    for kd in reversed(kinds):
        if kd == 'list':
            inner = [{'list': [inner], 'ordered': False}]
        else:
            inner = [{kd: inner}]
    return inner


# ---- A. a site footer no page uses (every page has its own footer) --------
def unused_footer(footer_blocks):
    def f(s):
        s['footer'] = copy.deepcopy(footer_blocks)
        s['pages'][0]['footer'] = [{'p': ['Own foot']}]
    return f


probe('a01-unused-site-footer-fine', unused_footer([{'p': ['Never shown']}]))
probe('a02-unused-site-footer-blank-heading', unused_footer([{'h': 2, 'content': [' ']}]))
probe('a03-unused-site-footer-heading-level-5', unused_footer([{'h': 5, 'content': ['Five']}]))
probe('a04-unused-site-footer-image-neither', unused_footer([{'image': {'src': '/img/a.png', 'width': 1, 'height': 1}}]))
probe('a05-unused-site-footer-image-both', unused_footer([{'image': dict(IMG, decorative=True)}]))
probe('a06-unused-site-footer-link-in-link', unused_footer([{'p': [{'link': [{'link': ['in'], 'href': '/'}], 'href': '/'}]}]))
probe('a07-unused-site-footer-blank-link', unused_footer([{'p': [{'link': [''], 'href': '/'}]}]))
probe('a08-unused-site-footer-bad-lang', unused_footer([{'p': [{'t': 'x', 'lang': 'english'}]}]))
probe('a09-unused-site-footer-depth-7', unused_footer(nest('quote', 6, [{'p': ['deep']}])))
probe('a10-unused-site-footer-bad-field-name', unused_footer([form([{'kind': 'text', 'label': 'L', 'name': '1x'}])]))
probe('a11-unused-site-footer-blank-submit', unused_footer([form([], submit='')]))
probe('a12-unused-site-footer-anchor-x', unused_footer([{'h': 2, 'content': ['H'], 'anchor': 'x-main'}]))
probe('a13-unused-site-footer-image-src-bad', unused_footer([{'image': dict(IMG, src='../a.png')}]))
probe('a14-unused-site-footer-not-blocks', unused_footer([42, 'text', None]))
probe('a15-unused-site-footer-unknown-block', unused_footer([{'script': 'alert(1)'}]))
probe('a16-unused-site-footer-href-javascript', unused_footer([{'p': [{'link': ['go'], 'href': 'javascript:alert(1)'}]}]))
probe('a17-unused-site-footer-lone-surrogate', raw=json.dumps((lambda s: (unused_footer([{'p': ['SURR']}])(s), s)[1])(base())).replace('SURR', '\\ud800'))
probe('a18-unused-site-footer-blank-radio-option', unused_footer([form([{'kind': 'radio', 'label': 'L', 'name': 'r', 'options': ['']}])]))
probe('a19-unused-site-footer-emoji', unused_footer([{'p': ['\U0001F600']}]))
probe('a20-unused-site-footer-anchor-clash-with-page',
      lambda s: (unused_footer([{'h': 2, 'content': ['F'], 'anchor': 'a'}])(s), blocks(s).append({'h': 2, 'content': ['P'], 'anchor': 'a'}))[0])
probe('a21-unused-site-footer-two-pages-one-uses-it-blank-heading',
      lambda s: (s['pages'].append({'path': '/two/', 'title': 'Two', 'blocks': [], 'footer': [{'p': ['own']}]}),
                 s.__setitem__('footer', [{'h': 2, 'content': ['']}]))[0])

# ---- B. sites with no pages ------------------------------------------------
def nopages(fn=None):
    def f(s):
        s['pages'] = []
        if fn:
            fn(s)
    return f


probe('b01-no-pages-fine', nopages())
probe('b02-no-pages-footer-blank-heading', nopages(lambda s: s.__setitem__('footer', [{'h': 2, 'content': []}])))
probe('b03-no-pages-nav-href-javascript', nopages(lambda s: s.__setitem__('nav', [{'text': 'x', 'href': 'javascript:alert(1)'}])))
probe('b04-no-pages-nav-href-missing-anchor', nopages(lambda s: s.__setitem__('nav', [{'text': 'x', 'href': '#top'}])))
probe('b05-no-pages-mark-no-alt', nopages(lambda s: s.__setitem__('mark', {'src': '/m.png', 'width': 1, 'height': 1})))
probe('b06-no-pages-blank-site-name', nopages(lambda s: s.__setitem__('name', ' ')))
probe('b07-no-pages-footer-href-javascript', nopages(lambda s: s.__setitem__('footer', [{'p': [{'link': ['go'], 'href': 'javascript:alert(1)'}]}])))
probe('b08-no-pages-blank-nav-text', nopages(lambda s: s.__setitem__('nav', [{'text': '\u00a0', 'href': '/'}])))
probe('b09-no-pages-bad-site-lang', nopages(lambda s: s.__setitem__('lang', 'e')))
probe('b10-no-pages-empty-everything', nopages(lambda s: (s.__setitem__('nav', []), s.__setitem__('footer', []))))

# ---- C. names: white space and characters that draw nothing ---------------
def link_named(text):
    return add({'p': [{'link': [text], 'href': '/'}]})


for tag, ch in [('nbsp', '\u00a0'), ('zwsp', '\u200b'), ('soft-hyphen', '\u00ad'), ('tab', '\t'),
                ('hangul-filler', '\u1160'), ('braille-blank', '\u2800'), ('line-separator', '\u2028'),
                ('bom', '\ufeff'), ('nel-0085', '\u0085'), ('combining-acute-alone', '\u0301'),
                ('private-use', '\ue000'), ('object-replacement-fffc', '\ufffc'), ('variation-selector-fe00', '\ufe00'),
                ('language-tag-e0001', '\U000e0001'), ('unassigned-0378', '\u0378'), ('control-0001', '\u0001'),
                ('mongolian-vowel-separator', '\u180e'), ('ideographic-space', '\u3000'),
                ('musical-null-notehead-1d159', '\U0001d159'), ('khmer-inherent-17b5', '\u17b5'),
                ('interlinear-anchor-fff9', '\ufff9'), ('shorthand-format-1bca0', '\U0001bca0'),
                ('cgj-034f', '\u034f'), ('zero-width-joiner', '\u200d'), ('halfwidth-filler', '\uffa0')]:
    probe('c-link-name-only-%s' % tag, link_named(ch))
probe('c40-heading-only-nbsp', add({'h': 2, 'content': ['\u00a0']}))
probe('c41-heading-only-combining-mark', add({'h': 2, 'content': ['\u0301']}))
probe('c42-heading-ink-only-in-link-image-alt', add({'h': 2, 'content': [{'link': [], 'href': '/', 'image': IMG}]}))
probe('c43-link-only-decorative-image', add({'p': [{'link': [], 'href': '/', 'image': DEC}]}))
probe('c44-link-only-br', add({'p': [{'link': [{'br': True}], 'href': '/'}]}))
probe('c45-link-text-plus-decorative-image', add({'p': [{'link': ['Go'], 'href': '/', 'image': DEC}]}))
probe('c46-title-only-hangul-filler-3164', lambda s: s['pages'][0].__setitem__('title', '\u3164'))
probe('c47-title-leading-spaces', lambda s: s['pages'][0].__setitem__('title', '  Home  '))
probe('c48-title-only-private-use', lambda s: s['pages'][0].__setitem__('title', '\ue000'))
probe('c49-nav-text-only-zwsp', lambda s: s.__setitem__('nav', [{'text': '\u200b', 'href': '/'}]))
probe('c50-nav-text-only-combining-mark', lambda s: s.__setitem__('nav', [{'text': '\u0301', 'href': '/'}]))
probe('c51-alt-only-zwsp', add({'image': dict(IMG, alt='\u200b')}))
probe('c52-alt-only-combining-mark', add({'image': dict(IMG, alt='\u0301')}))
probe('c53-alt-empty', add({'image': dict(IMG, alt='')}))
probe('c54-alt-trailing-space', add({'image': dict(IMG, alt='A picture ')}))
probe('c55-submit-only-nbsp', add(form([], submit='\u00a0')))
probe('c56-field-label-only-private-use', add(form([{'kind': 'text', 'label': '\ue000', 'name': 'a'}])))
probe('c57-site-name-blank', lambda s: s.__setitem__('name', ''))
probe('c58-site-name-only-zwsp', lambda s: s.__setitem__('name', '\u200b'))
probe('c59-heading-space-then-letter-in-em', add({'h': 3, 'content': [' ', {'em': ['x']}]}))
probe('c60-link-name-inner-double-space', link_named('a  b'))
probe('c61-link-name-only-in-span-and-code', add({'p': [{'link': [{'t': '', 'lang': 'fr'}, {'code': 'x'}], 'href': '/'}]}))

# ---- D. anchors ------------------------------------------------------------
for tag, a in [('x-alone', 'x'), ('x-dash', 'x-'), ('xx-dash-a', 'xx-a'), ('trailing-newline', 'a\n'), ('empty', ''),
               ('uppercase', 'A'), ('underscore', 'a_b'), ('e-acute', '\u00e9'), ('fullwidth-a', '\uff41'),
               ('arabic-digit', 'a\u0661'), ('starts-with-digit', '1a'), ('starts-with-dash', '-a'),
               ('trailing-dash', 'a-'), ('long', 'a' * 300), ('inner-space', 'a b'), ('dotless-i', '\u0131'),
               ('nul-inside', 'a\u0000b')]:
    probe('d-anchor-%s' % tag, add({'h': 2, 'content': ['H'], 'anchor': a}))
probe('d30-anchor-twice-on-page', add({'h': 2, 'content': ['H'], 'anchor': 'a'}, {'h': 3, 'content': ['I'], 'anchor': 'a'}))
probe('d31-anchor-in-page-and-used-site-footer',
      lambda s: (blocks(s).append({'h': 2, 'content': ['H'], 'anchor': 'a'}), s['footer'].append({'h': 2, 'content': ['F'], 'anchor': 'a'}))[0])
probe('d32-href-to-anchor-in-footer',
      lambda s: (blocks(s).append({'p': [{'link': ['down'], 'href': '#f'}]}), s['footer'].append({'h': 2, 'content': ['F'], 'anchor': 'f'}))[0])
probe('d33-nav-href-anchor-on-one-page-only',
      lambda s: (s['nav'].append({'text': 'Top', 'href': '#top'}), blocks(s).append({'h': 2, 'content': ['T'], 'anchor': 'top'}),
                 s['pages'].append({'path': '/two/', 'title': 'Two', 'blocks': []}))[0])
probe('d34-nav-href-anchor-on-every-page',
      lambda s: (s['nav'].append({'text': 'Top', 'href': '#top'}), blocks(s).append({'h': 2, 'content': ['T'], 'anchor': 'top'}),
                 s['pages'].append({'path': '/two/', 'title': 'Two', 'blocks': [{'h': 2, 'content': ['T'], 'anchor': 'top'}]}))[0])
probe('d35-href-hash-alone', link_named('x') if False else add({'p': [{'link': ['x'], 'href': '#'}]}))
probe('d36-href-to-anchor-inside-list-quote-card',
      add({'p': [{'link': ['x'], 'href': '#deep'}]}, *nest(['list', 'quote', 'card'], 3, [{'h': 4, 'content': ['D'], 'anchor': 'deep'}])))
probe('d37-href-to-x-main', add({'p': [{'link': ['x'], 'href': '#x-main'}]}))
probe('d38-href-anchor-uppercase-of-existing', add({'h': 2, 'content': ['H'], 'anchor': 'a'}, {'p': [{'link': ['x'], 'href': '#A'}]}))
probe('d39-site-footer-href-anchor-missing-on-page', lambda s: s['footer'].append({'p': [{'link': ['x'], 'href': '#gone'}]}))
probe('d40-form-action-anchor', add({'h': 2, 'content': ['H'], 'anchor': 'a'}, form([], action='#a')))

# ---- E. language tags ------------------------------------------------------
for tag, l in [('en', 'en'), ('eng', 'eng'), ('e', 'e'), ('engl', 'engl'), ('en-dash', 'en-'), ('en-a', 'en-a'),
               ('en-9chars', 'en-abcdefghi'), ('en-8chars', 'en-abcdefgh'), ('double-dash', 'en--us'),
               ('underscore', 'en_US'), ('trailing-newline', 'en\n'), ('fullwidth', '\uff45\uff4e'),
               ('i-klingon', 'i-klingon'), ('digits-first', '12'), ('en-digits', 'en-1a2b'), ('upper', 'EN-GB'),
               ('private-x', 'en-x-twain'), ('empty', ''), ('leading-space', ' en'), ('zh-hant-tw', 'zh-Hant-TW'),
               ('e-acute', '\u00e9n'), ('dotless-i', '\u0131t'), ('kelvin-sign', '\u212an')]:
    probe('e-site-lang-%s' % tag, lambda s, l=l: s.__setitem__('lang', l))
probe('e40-page-lang-bad', lambda s: s['pages'][0].__setitem__('lang', 'english'))
probe('e41-page-lang-good', lambda s: s['pages'][0].__setitem__('lang', 'cy'))
probe('e42-span-lang-bad', add({'p': [{'t': 'x', 'lang': 'fr_FR'}]}))
probe('e43-span-lang-bad-inside-link-in-heading', add({'h': 2, 'content': [{'link': [{'t': 'x', 'lang': '-'}], 'href': '/'}]}))
probe('e44-span-lang-bad-in-table-cell', add({'table': {'head': [['a']], 'rows': [[[{'t': 'x', 'lang': 'q'}]]]}}))

# ---- F. hrefs --------------------------------------------------------------
for tag, h in [('protocol-relative', '//evil.example/'), ('space-in-path', '/a b'), ('https-upper', 'HTTPS://example.org/'),
               ('https-no-host', 'https://'), ('mailto-empty', 'mailto:'), ('tel-empty', 'tel:'), ('leading-space', ' /x'),
               ('trailing-newline', '/x\n'), ('path-to-compiler-id', '/#x-main'), ('path-backslash', '/\\evil.example'),
               ('empty', ''), ('javascript', 'javascript:alert(1)'), ('zwsp-then-slash', '\u200b/x'), ('fullwidth-slash', '\uff0fx'),
               ('data', 'data:text/html,x'), ('relative', 'page.html'), ('query-only', '?q=1'), ('https-fine', 'https://example.org/a?b#c'),
               ('mailto-fine', 'mailto:a@example.org'), ('tel-fine', 'tel:+441234567890'), ('path-with-query-and-fragment', '/two/?a=1#frag'),
               ('http-at-host', 'http://@evil.example/'), ('path-unicode', '/caf\u00e9'), ('path-dot-dot', '/../etc'),
               ('vbscript', 'vbscript:x'), ('https-single-slash', 'https:/example.org'), ('file', 'file:///etc/passwd'),
               ('path-nul', '/a\u0000b'), ('path-rtl-override', '/a\u202eb'), ('tab-in-scheme', 'java\tscript:alert(1)')]:
    probe('f-href-%s' % tag, add({'p': [{'link': ['x'], 'href': h}]}))
probe('f40-href-fragment-missing-on-other-page',
      lambda s: (blocks(s).append({'p': [{'link': ['x'], 'href': '/two/#nope'}]}),
                 s['pages'].append({'path': '/two/', 'title': 'Two', 'blocks': []}))[0])
probe('f41-form-action-javascript', add(form([], action='javascript:alert(1)')))
probe('f42-form-action-protocol-relative', add(form([], action='//evil.example/')))
probe('f43-nav-href-relative', lambda s: s['nav'].append({'text': 'r', 'href': 'r.html'}))
probe('f44-link-image-href-javascript', add({'p': [{'link': ['x'], 'href': 'javascript:1', 'image': IMG}]}))

# ---- G. paths --------------------------------------------------------------
for tag, p in [('double-slash', '/a//b'), ('dot-segment', '/a/./b'), ('upper', '/A'), ('empty', ''), ('two-dots-inside', '/a..b'),
               ('three-dots', '/a/.../b'), ('unicode', '/\u00e9'), ('styles-css', '/styles.css'), ('trailing-newline', '/a\n'),
               ('just-dot', '/.'), ('space', '/a b'), ('no-slash', 'a'), ('fine-html', '/404.html'), ('tilde', '/~a'),
               ('percent', '/a%20b'), ('fullwidth-slash', '\uff0fa')]:
    probe('g-page-path-%s' % tag, lambda s, p=p: s['pages'][0].__setitem__('path', p))
probe('g30-two-pages-same-path', lambda s: s['pages'].append({'path': '/', 'title': 'Again', 'blocks': []}))
probe('g31-two-pages-a-and-a-slash', lambda s: (s['pages'].append({'path': '/a', 'title': 'A', 'blocks': []}),
                                                s['pages'].append({'path': '/a/', 'title': 'A2', 'blocks': []}))[0])
probe('g32-image-src-not-an-image-type', add({'image': dict(IMG, src='/img/a.txt')}))
probe('g33-image-src-upper', add({'image': dict(IMG, src='/img/A.png')}))
probe('g34-image-src-manifest-json', add({'image': dict(IMG, src='/manifest.json')}))
probe('g35-image-src-double-slash', add({'image': dict(IMG, src='//evil.example/a.png')}))
probe('g36-image-src-is-a-page', add({'image': dict(IMG, src='/index.html')}))

# ---- H. images -------------------------------------------------------------
probe('h01-image-decorative-false-with-alt', add({'image': dict(IMG, decorative=False)}))
probe('h02-image-decorative-false-no-alt', add({'image': {'src': '/img/a.png', 'decorative': False, 'width': 1, 'height': 1}}))
probe('h03-image-width-zero', add({'image': dict(IMG, width=0)}))
probe('h04-image-width-huge', add({'image': dict(IMG, width=10 ** 30)}))
probe('h05-image-width-negative', add({'image': dict(IMG, width=-1)}))
probe('h06-mark-with-alt', lambda s: s.__setitem__('mark', IMG))
probe('h07-mark-alt-blank', lambda s: s.__setitem__('mark', dict(IMG, alt=' ')))
probe('h08-mark-both', lambda s: s.__setitem__('mark', dict(IMG, decorative=True)))
probe('h09-alt-emoji', add({'image': dict(IMG, alt='\U0001F600 smile')}))
probe('h10-figure-blank-caption', add({'figure': IMG, 'caption': []}))
probe('h11-figure-image-neither', add({'figure': {'src': '/img/a.png', 'width': 1, 'height': 1}, 'caption': ['c']}))
probe('h12-link-image-alt-blank-but-text', add({'p': [{'link': ['Go'], 'href': '/', 'image': dict(IMG, alt=' ')}]}))
probe('h13-link-image-both', add({'p': [{'link': ['Go'], 'href': '/', 'image': dict(IMG, decorative=True)}]}))
probe('h14-mark-null', lambda s: s.__setitem__('mark', None))
probe('h15-image-width-float', raw=json.dumps((lambda s: (blocks(s).append({'image': dict(IMG, width=7777)}), s)[1])(base())).replace('7777', '10.0'))
probe('h16-image-width-true', add({'image': dict(IMG, width=True)}))
probe('h17-image-alt-number', add({'image': dict(IMG, alt=5)}))
probe('h18-image-decorative-string', add({'image': {'src': '/img/a.png', 'decorative': 'true', 'width': 1, 'height': 1}}))

# ---- I. links in links -----------------------------------------------------
probe('i01-link-directly-in-link', add({'p': [{'link': [{'link': ['in'], 'href': '/'}], 'href': '/'}]}))
probe('i02-link-in-em-in-link', add({'p': [{'link': ['out ', {'em': [{'link': ['in'], 'href': '/'}]}], 'href': '/'}]}))
probe('i03-link-in-strong-in-link-in-heading', add({'h': 2, 'content': [{'link': [{'strong': [{'link': ['in'], 'href': '/'}]}], 'href': '/'}]}))
probe('i04-link-in-link-in-table-head', add({'table': {'head': [[{'link': [{'link': ['in'], 'href': '/'}], 'href': '/'}]], 'rows': []}}))
probe('i05-link-in-link-in-figure-caption', add({'figure': IMG, 'caption': [{'link': ['a', {'link': ['in'], 'href': '/'}], 'href': '/'}]}))
probe('i06-two-links-side-by-side', add({'p': [{'link': ['a'], 'href': '/'}, {'link': ['b'], 'href': '/'}]}))

# ---- J. depth --------------------------------------------------------------
probe('j01-five-quotes-then-paragraph', add(*nest('quote', 5, [{'p': ['leaf at 6']}])))
probe('j02-six-quotes-then-paragraph', add(*nest('quote', 6, [{'p': ['leaf at 7']}])))
probe('j03-six-quotes-empty', add(*nest('quote', 6, [])))
probe('j04-seven-quotes-empty', add(*nest('quote', 7, [])))
probe('j05-six-lists-innermost-item-empty', add(*nest('list', 6, [])))
probe('j06-seven-lists-innermost-item-empty', add(*nest('list', 7, [])))
probe('j07-mixed-five-then-form', add(*nest(['list', 'card', 'quote', 'list', 'card'], 5, [form([])])))
probe('j08-mixed-six-then-rule', add(*nest(['list', 'card', 'quote', 'list', 'card', 'quote'], 6, [{'rule': True}])))
probe('j09-page-footer-depth-7', lambda s: s['pages'][0].__setitem__('footer', nest('card', 6, [{'p': ['deep']}])))
probe('j10-used-site-footer-depth-7', lambda s: s.__setitem__('footer', nest('card', 6, [{'p': ['deep']}])))
probe('j11-six-lists-with-no-items', add(*nest('list', 5, [{'list': [], 'ordered': True}])))
probe('j12-seven-lists-innermost-has-no-items', add(*nest('list', 6, [{'list': [], 'ordered': True}])))
probe('j13-inline-nine-deep', add({'p': [{'em': [{'strong': [{'em': [{'strong': [{'em': [{'strong': [{'em': [{'strong': [{'em': ['x']}]}]}]}]}]}]}]}]}]}))


def deep_inline(n):
    x = 'x'
    for _ in range(n):
        x = {'em': [x]}
    return {'p': [x]}


probe('j14-inline-150-deep', add(deep_inline(150)))
probe('j15-wide-list-item-with-deep-and-shallow', add({'list': [[{'p': ['a']}], nest('quote', 5, [{'p': ['leaf at 7']}])], 'ordered': False}))

# ---- K. forms --------------------------------------------------------------
probe('k01-radio-no-options', add(form([{'kind': 'radio', 'label': 'L', 'name': 'r', 'options': []}])))
probe('k02-radio-no-options-bad-name', add(form([{'kind': 'radio', 'label': 'L', 'name': '1 bad', 'options': []}])))
probe('k03-radio-blank-option', add(form([{'kind': 'radio', 'label': 'L', 'name': 'r', 'options': ['a', ' ']}])))
probe('k04-radio-blank-label', add(form([{'kind': 'radio', 'label': '', 'name': 'r', 'options': ['a']}])))
probe('k05-two-radios-same-name', add(form([{'kind': 'radio', 'label': 'L', 'name': 'r', 'options': ['a']},
                                             {'kind': 'radio', 'label': 'M', 'name': 'r', 'options': ['b']}])))
for tag, n in [('dot', 'a.b'), ('underscore-dash', 'a_b-c'), ('upper', 'A'), ('empty', ''), ('trailing-newline', 'a\n'),
               ('starts-underscore', '_a'), ('e-acute', '\u00e9'), ('space', 'a b')]:
    probe('k-field-name-%s' % tag, add(form([{'kind': 'text', 'label': 'L', 'name': n}])))
probe('k20-checkbox-required', add(form([{'kind': 'checkbox', 'label': 'L', 'name': 'c', 'required': True}])))
probe('k21-field-label-inner-tab', add(form([{'kind': 'email', 'label': 'a\tb', 'name': 'e'}])))
probe('k22-field-kind-select', add(form([{'kind': 'select', 'label': 'L', 'name': 's'}])))
probe('k23-radio-with-required-key', add(form([{'kind': 'radio', 'label': 'L', 'name': 'r', 'options': ['a'], 'required': True}])))
probe('k24-text-field-with-options-key', add(form([{'kind': 'text', 'label': 'L', 'name': 't', 'options': ['a']}])))
probe('k25-form-method-upper', lambda s: blocks(s).append({'form': {'action': '/', 'method': 'POST', 'fields': [], 'submit': 'Go'}}))
probe('k26-required-not-bool', add(form([{'kind': 'text', 'label': 'L', 'name': 't', 'required': 1}])))
probe('k27-every-kind', add(form([{'kind': k, 'label': k.title(), 'name': k} for k in ('text', 'email', 'tel', 'url', 'textarea', 'checkbox')]
                                 + [{'kind': 'radio', 'label': 'Pick', 'name': 'pick', 'options': ['One', 'Two']}])))
probe('k28-same-field-name-in-two-forms', add(form([{'kind': 'text', 'label': 'L', 'name': 't'}]), form([{'kind': 'text', 'label': 'M', 'name': 't'}])))

# ---- L. empty things -------------------------------------------------------
probe('l01-empty-list', add({'list': [], 'ordered': False}))
probe('l02-list-of-empty-items', add({'list': [[], []], 'ordered': True}))
probe('l03-empty-paragraph', add({'p': []}))
probe('l04-empty-table', add({'table': {'head': [], 'rows': []}}))
probe('l05-table-ragged-rows-empty-cells', add({'table': {'caption': [], 'head': [['a'], []], 'rows': [[], [['x'], ['y'], ['z']]]}}))
probe('l06-empty-nav', lambda s: s.__setitem__('nav', []))
probe('l07-empty-site-footer', lambda s: s.__setitem__('footer', []))
probe('l08-empty-page-blocks', lambda s: s['pages'][0].__setitem__('blocks', []))
probe('l09-heading-empty-content', add({'h': 2, 'content': []}))
probe('l10-empty-quote-and-card', add({'quote': []}, {'card': []}))
probe('l11-empty-page-footer', lambda s: s['pages'][0].__setitem__('footer', []))
probe('l12-empty-code-and-text', add({'code': ''}, {'p': ['', {'code': ''}, {'em': []}, {'strong': []}]}))
probe('l13-empty-link-list-but-image-alt', add({'p': [{'link': [], 'href': '/', 'image': IMG}]}))

# ---- M. the site footer and page footers -----------------------------------
probe('m01-page-footer-anchor-clashes-with-own-blocks',
      lambda s: (blocks(s).append({'h': 2, 'content': ['H'], 'anchor': 'a'}),
                 s['pages'][0].__setitem__('footer', [{'h': 2, 'content': ['F'], 'anchor': 'a'}]))[0])
probe('m02-site-footer-link-to-anchor-present-on-its-only-user',
      lambda s: (s['footer'].append({'p': [{'link': ['up'], 'href': '#a'}]}), blocks(s).append({'h': 2, 'content': ['H'], 'anchor': 'a'}),
                 s['pages'].append({'path': '/two/', 'title': 'Two', 'blocks': [], 'footer': []}))[0])
probe('m03-unused-site-footer-link-to-missing-anchor',
      lambda s: (s['footer'].append({'p': [{'link': ['up'], 'href': '#nowhere'}]}), s['pages'][0].__setitem__('footer', []))[0])
probe('m04-page-footer-null', lambda s: s['pages'][0].__setitem__('footer', None))
probe('m05-page-footer-heading-level-1', lambda s: s['pages'][0].__setitem__('footer', [{'h': 1, 'content': ['F']}]))
probe('m06-site-footer-form-and-image', lambda s: s['footer'].extend([form([{'kind': 'text', 'label': 'L', 'name': 't'}]), {'image': DEC}]))
probe('m07-page-footer-blank-link', lambda s: s['pages'][0].__setitem__('footer', [{'p': [{'link': ['\u200b'], 'href': '/'}]}]))
probe('m08-page-lang-null', lambda s: s['pages'][0].__setitem__('lang', None))
probe('m09-page-description-odd-characters', lambda s: s['pages'][0].__setitem__('description', 'q"\\\n\t\u00e9\U0001F600 <b>'))

# ---- N. text, levels, and what strings survive -----------------------------
probe('n01-emoji-in-paragraph', add({'p': ['\U0001F600']}))
probe('n02-control-0001-in-paragraph', add({'p': ['a\u0001b']}))
probe('n03-nul-in-paragraph', add({'p': ['a\u0000b']}))
probe('n04-astral-letter-in-heading', add({'h': 2, 'content': ['\U0001D49C']}))
probe('n05-quotes-backslashes-newlines', add({'p': ['"q" \\ \\n \\u0041 \\x41 \r\n\t \' {x} \\"'], }, {'code': 'a\\\n"b"\n\\'}))
probe('n06-noncharacter-fffe', add({'p': ['\ufffe']}))
probe('n07-heading-level-5', add({'h': 5, 'content': ['Five']}))
probe('n08-heading-level-1', add({'h': 1, 'content': ['One']}))
probe('n09-heading-level-0', add({'h': 0, 'content': ['Zero']}))
probe('n10-heading-level-true', add({'h': True, 'content': ['T']}))
probe('n11-heading-level-string', add({'h': '2', 'content': ['S']}))
probe('n12-rule-false', add({'rule': False}))
probe('n13-br-false', add({'p': [{'br': False}]}))
probe('n14-block-with-two-kinds', add({'p': ['a'], 'quote': []}))
probe('n15-duplicate-key', raw='{"name":"P","name":"Q","lang":"en","nav":[],"footer":[],"pages":[]}')
probe('n16-ordered-missing', add({'list': []}))
probe('n17-ordered-number', add({'list': [], 'ordered': 1}))
probe('n18-utf8-bom-at-start', raw='\ufeff' + json.dumps(base()))
probe('n19-inline-number', add({'p': [5]}))
probe('n20-pages-object', lambda s: s.__setitem__('pages', {}))
probe('n21-long-text-with-every-ascii', add({'p': [''.join(chr(c) for c in range(0x20, 0x7f))]}))
probe('n22-bmp-and-astral-mix', add({'p': ['\u00e9\u4e2d\u05d0\u0627\U00020000\U0010FFFD\uFFFD\u2028']}))
probe('n23-text-ending-in-backslash', add({'p': ['ends with \\']}, {'p': ['\\']}))
probe('n24-string-gap-lookalike', add({'p': ['a\\\n   b']}))


def main():
    os.makedirs(OUT, exist_ok=True)
    seen = set()
    for name, text in PROBES:
        assert name not in seen, name
        seen.add(name)
        with open(os.path.join(OUT, name + '.json'), 'w', encoding='utf-8', newline='\n') as f:
            f.write(text + '\n')
    print('%d probes written to %s' % (len(PROBES), OUT))


if __name__ == '__main__':
    main()
