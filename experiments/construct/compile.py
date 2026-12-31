#!/usr/bin/env python3
"""The compiler for the Experiment 3 page language.

    python3 -I compile.py site.json assets_dir out_dir

Refuses a site the checker rejects. Writes one HTML file per page, the fixed
styles.css, the referenced images, and manifest.json: what the compiler
predicts a browser will show. The manifest is computed from the site JSON by
the predict_* functions; it never reads the HTML the render_* functions wrote.
"""
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import check  # noqa: E402

PALETTE = {
    'light': {'page': '#FFFFFF', 'surface': '#F2F2F2', 'text': '#1A1A1A',
              'muted': '#454545', 'link': '#0B3D91', 'visited': '#5B2A86'},
    'dark': {'page': '#121212', 'surface': '#1E1E1E', 'text': '#F2F2F2',
             'muted': '#C8C8C8', 'link': '#A8CBFF', 'visited': '#DCC6F8'},
}
CSP = ("default-src 'none'; img-src 'self'; style-src 'self'; "
       "base-uri 'none'; form-action 'self' https: http: mailto: tel:")
SKIP_TEXT = 'Skip to main content'   # the compiler's own words, always marked lang="en"
NAV_LABEL = 'Main'
CHROME_LANG = 'en'
INPUT_TYPES = {'text': 'text', 'email': 'email', 'tel': 'tel', 'url': 'url', 'checkbox': 'checkbox'}


# ---------------------------------------------------------------------------
# Shared facts about a page (not HTML): language, current nav item, ids.
# ---------------------------------------------------------------------------
def page_lang(site, page):
    return page.get('lang', site['lang'])


def is_home(page):
    return check.page_file(page['path']) == 'index.html'


def nav_is_current(href, page):
    """A nav item is current if it points at this page, or at the section
    (a path ending in /, other than the home page) this page is inside."""
    if not href.startswith('/') or '?' in href or '#' in href:
        return False
    if check.page_file(href) == check.page_file(page['path']):
        return True
    return href.endswith('/') and href != '/' and page['path'].startswith(href)


def page_footer(site, page):
    """(blocks, lang) of the footer this page gets."""
    if 'footer' in page:
        return page['footer'], page_lang(site, page)
    return site['footer'], site['lang']


def page_title(site, page):
    if page['title'] == site['name']:
        return page['title']
    return '%s \u2014 %s' % (page['title'], site['name'])


# ---------------------------------------------------------------------------
# Rendering: site JSON -> HTML text. Every author string goes through esc()
# or attr(); nothing else is ever concatenated into the output.
# ---------------------------------------------------------------------------
def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def attr(s):
    return ('"' + s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
            .replace('"', '&quot;').replace("'", '&#39;') + '"')


class Renderer:
    def __init__(self, site, page):
        self.site, self.page = site, page
        self.fields = 0

    def image(self, im):
        alt = '' if im.get('decorative') is True else im['alt']
        return '<img src=%s alt=%s width="%d" height="%d">' % (attr(im['src']), attr(alt), im['width'], im['height'])

    def inlines(self, lst):
        return ''.join(self.inline(x) for x in lst)

    def inline(self, x):
        if isinstance(x, str):
            return esc(x)
        if 't' in x:
            return '<span lang=%s>%s</span>' % (attr(x['lang']), esc(x['t']))
        if 'em' in x:
            return '<em>%s</em>' % self.inlines(x['em'])
        if 'strong' in x:
            return '<strong>%s</strong>' % self.inlines(x['strong'])
        if 'code' in x:
            return '<code>%s</code>' % esc(x['code'])
        if 'br' in x:
            return '<br>'
        if 'link' in x:
            img = self.image(x['image']) if 'image' in x else ''
            return '<a href=%s>%s%s</a>' % (attr(x['href']), img, self.inlines(x['link']))
        raise ValueError('unknown inline')

    def blocks(self, lst):
        return ''.join(self.block(b) for b in lst)

    def block(self, b):
        if 'h' in b:
            ident = ' id=%s' % attr(b['anchor']) if 'anchor' in b else ''
            return '<h%d%s>%s</h%d>\n' % (b['h'], ident, self.inlines(b['content']), b['h'])
        if 'p' in b:
            return '<p>%s</p>\n' % self.inlines(b['p'])
        if 'list' in b:
            tag = 'ol' if b['ordered'] else 'ul'
            items = ''.join('<li>\n%s</li>\n' % self.blocks(item) for item in b['list'])
            return '<%s>\n%s</%s>\n' % (tag, items, tag)
        if 'quote' in b:
            return '<blockquote>\n%s</blockquote>\n' % self.blocks(b['quote'])
        if 'code' in b:
            return '<pre><code>%s</code></pre>\n' % esc(b['code'])
        if 'rule' in b:
            return '<hr>\n'
        if 'image' in b:
            return '<p class="x-image">%s</p>\n' % self.image(b['image'])
        if 'figure' in b:
            return '<figure>%s<figcaption>%s</figcaption></figure>\n' % (
                self.image(b['figure']), self.inlines(b['caption']))
        if 'table' in b:
            t = b['table']
            out = ['<table>\n']
            if 'caption' in t:
                out.append('<caption>%s</caption>\n' % self.inlines(t['caption']))
            out.append('<thead>\n<tr>%s</tr>\n</thead>\n' % ''.join(
                '<th scope="col">%s</th>' % self.inlines(c) for c in t['head']))
            out.append('<tbody>\n')
            for row in t['rows']:
                out.append('<tr>%s</tr>\n' % ''.join('<td>%s</td>' % self.inlines(c) for c in row))
            out.append('</tbody>\n</table>\n')
            return ''.join(out)
        if 'card' in b:
            return '<div class="x-card">\n%s</div>\n' % self.blocks(b['card'])
        if 'form' in b:
            return self.form(b['form'])
        raise ValueError('unknown block')

    def form(self, f):
        out = ['<form action=%s method="%s">\n' % (attr(f['action']), 'post' if f['method'] == 'post' else 'get')]
        for fld in f['fields']:
            self.fields += 1
            fid = 'x-f%d' % self.fields
            name = attr(fld['name'])
            req = ' required' if fld.get('required') is True else ''
            kind = fld['kind']
            if kind == 'radio':
                out.append('<fieldset>\n<legend>%s</legend>\n' % esc(fld['label']))
                for j, opt in enumerate(fld['options'], 1):
                    oid = '%s-%d' % (fid, j)
                    out.append('<p class="x-option"><input type="radio" id="%s" name=%s value="%d">'
                               '<label for="%s">%s</label></p>\n' % (oid, name, j, oid, esc(opt)))
                out.append('</fieldset>\n')
            elif kind == 'checkbox':
                out.append('<p class="x-check"><input type="checkbox" id="%s" name=%s%s>'
                           '<label for="%s">%s</label></p>\n' % (fid, name, req, fid, esc(fld['label'])))
            elif kind == 'textarea':
                out.append('<p class="x-field"><label for="%s">%s</label>'
                           '<textarea id="%s" name=%s%s></textarea></p>\n' % (fid, esc(fld['label']), fid, name, req))
            else:
                out.append('<p class="x-field"><label for="%s">%s</label>'
                           '<input type="%s" id="%s" name=%s%s></p>\n' % (
                               fid, esc(fld['label']), INPUT_TYPES[kind], fid, name, req))
        out.append('<p><button type="submit">%s</button></p>\n</form>\n' % esc(f['submit']))
        return ''.join(out)

    def page_html(self):
        site, page = self.site, self.page
        lang = page_lang(site, page)
        out = ['<!doctype html>\n<html lang=%s>\n<head>\n<meta charset="utf-8">\n' % attr(lang)]
        out.append('<meta http-equiv="Content-Security-Policy" content="%s">\n' % CSP)
        out.append('<meta name="viewport" content="width=device-width, initial-scale=1">\n')
        out.append('<meta name="color-scheme" content="light dark">\n')
        out.append('<title>%s</title>\n' % esc(page_title(site, page)))
        if 'description' in page:
            out.append('<meta name="description" content=%s>\n' % attr(page['description']))
        out.append('<link rel="stylesheet" href="/styles.css">\n</head>\n<body>\n')
        out.append('<p class="x-skip" lang="%s"><a href="#x-main">%s</a></p>\n' % (CHROME_LANG, SKIP_TEXT))
        out.append('<header lang=%s>\n' % attr(site['lang']))
        mark = self.image(site['mark']) if 'mark' in site else ''
        if is_home(page):
            out.append('<p class="x-site">%s%s</p>\n' % (mark, esc(site['name'])))
        else:
            out.append('<p class="x-site"><a href="/">%s%s</a></p>\n' % (mark, esc(site['name'])))
        out.append('<nav aria-label="%s" lang="%s">\n<ul lang=%s>\n' % (NAV_LABEL, CHROME_LANG, attr(site['lang'])))
        for n in site['nav']:
            if nav_is_current(n['href'], page):
                out.append('<li><a aria-current="page">%s</a></li>\n' % esc(n['text']))
            else:
                out.append('<li><a href=%s>%s</a></li>\n' % (attr(n['href']), esc(n['text'])))
        out.append('</ul>\n</nav>\n</header>\n<main id="x-main">\n')
        out.append('<h1>%s</h1>\n' % esc(page['title']))
        out.append(self.blocks(page['blocks']))
        fblocks, flang = page_footer(site, page)
        out.append('</main>\n<footer lang=%s>\n%s</footer>\n</body>\n</html>\n' % (attr(flang), self.blocks(fblocks)))
        return ''.join(out)


# ---------------------------------------------------------------------------
# Prediction: site JSON -> manifest. A separate walk, sharing no HTML.
# ---------------------------------------------------------------------------
ASCII_WS = ' \t\n\x0c\r'


def ax_name(s):
    """How Chrome reduces a string to an accessible name: runs of ASCII
    white space become one space, and the ends are trimmed."""
    out, in_ws = [], False
    for c in s:
        if c in ASCII_WS:
            in_ws = True
        else:
            if in_ws and out:
                out.append(' ')
            in_ws = False
            out.append(c)
    return ''.join(out)


class Predictor:
    """Walks one page and records what a browser should show."""

    def __init__(self, site, page):
        self.site, self.page = site, page
        self.fields = 0
        self.ids = []
        self.interactive = []
        self.text = []
        self.images = []
        self.buf = None      # pending text run: [text, colour, background, lang]
        self.names = []      # stack of name collectors for open links

    # -- text runs --
    def flush(self):
        if self.buf is not None:
            t = self.buf
            self.buf = None
            if any(c not in ASCII_WS for c in t[0]):
                self.text.append({'text': t[0], 'color': t[1], 'background': t[2], 'lang': t[3]})

    def add_text(self, s, st):
        if s == '':
            return
        if self.buf is None:
            self.buf = [s, st['color'], st['bg'], st['lang']]
        else:
            self.buf[0] += s
        for n in self.names:
            n.append(s)

    def add_image(self, im, st):
        self.flush()
        dec = im.get('decorative') is True
        self.images.append({'src': im['src'], 'alt': '' if dec else im['alt'], 'decorative': dec,
                            'lang': st['lang'], 'width': im['width'], 'height': im['height']})
        if not dec:
            for n in self.names:
                n.append(' ' + im['alt'] + ' ')

    def add_interactive(self, **kw):
        kw['index'] = len(self.interactive)
        kw.setdefault('tab_forward', True)
        kw.setdefault('tab_backward', True)
        self.interactive.append(kw)

    # -- inline --
    def inlines(self, lst, st):
        for x in lst:
            self.inline(x, st)

    def inline(self, x, st):
        if isinstance(x, str):
            self.add_text(x, st)
        elif 't' in x:
            self.flush()
            self.add_text(x['t'], dict(st, lang=x['lang']))
            self.flush()
        elif 'em' in x or 'strong' in x:
            self.flush()
            self.inlines(x['em'] if 'em' in x else x['strong'], st)
            self.flush()
        elif 'code' in x:
            self.flush()
            self.add_text(x['code'], dict(st, bg='surface'))
            self.flush()
        elif 'br' in x:
            self.flush()
            for n in self.names:
                n.append('\n')
        elif 'link' in x:
            self.flush()
            self.link(x['href'], x.get('image'), lambda s: self.inlines(x['link'], s), st)

    def link(self, href, image, body, st):
        self.flush()
        collector = []
        self.names.append(collector)
        inner = dict(st, color='link')
        if image is not None:
            self.add_image(image, inner)
        body(inner)
        self.flush()
        self.names.pop()
        self.add_interactive(kind='link', tag='a', role='link', name=ax_name(''.join(collector)), href=href)

    # -- blocks --
    def blocks(self, lst, st):
        for b in lst:
            self.block(b, st)

    def block(self, b, st):
        self.flush()
        if 'h' in b:
            if 'anchor' in b:
                self.ids.append(b['anchor'])
            self.inlines(b['content'], st)
        elif 'p' in b:
            self.inlines(b['p'], st)
        elif 'list' in b:
            for item in b['list']:
                self.blocks(item, st)
                self.flush()
        elif 'quote' in b:
            self.blocks(b['quote'], st)
        elif 'code' in b:
            self.add_text(b['code'], dict(st, bg='surface'))
        elif 'rule' in b:
            pass
        elif 'image' in b:
            self.add_image(b['image'], st)
        elif 'figure' in b:
            self.add_image(b['figure'], st)
            self.inlines(b['caption'], dict(st, color='muted'))
        elif 'table' in b:
            t = b['table']
            cell = dict(st, bg='page')       # the table paints its own background
            if 'caption' in t:
                self.inlines(t['caption'], dict(cell, color='muted'))
                self.flush()
            for c in t['head']:
                self.inlines(c, dict(cell, bg='surface'))
                self.flush()
            for row in t['rows']:
                for c in row:
                    self.inlines(c, cell)
                    self.flush()
        elif 'card' in b:
            self.blocks(b['card'], dict(st, bg='surface'))
        elif 'form' in b:
            self.form(b['form'], st)
        self.flush()

    def form(self, f, st):
        for fld in f['fields']:
            self.fields += 1
            fid = 'x-f%d' % self.fields
            kind = fld['kind']
            if kind == 'radio':
                self.add_text(fld['label'], st)
                self.flush()
                n = len(fld['options'])
                for j, opt in enumerate(fld['options'], 1):
                    oid = '%s-%d' % (fid, j)
                    self.ids.append(oid)
                    # Chrome gives a radio group with nothing checked one tab
                    # stop, its first radio, in both directions. The arrow keys
                    # reach the others (the harness checks that too).
                    self.add_interactive(kind='radio', tag='input', type='radio', role='radio',
                                         name=ax_name(opt), id=oid, field=fld['name'], group_label=fld['label'],
                                         tab_forward=(j == 1), tab_backward=(j == 1))
                    self.add_text(opt, st)
                    self.flush()
            elif kind == 'checkbox':
                self.ids.append(fid)
                self.add_interactive(kind='checkbox', tag='input', type='checkbox', role='checkbox',
                                     name=ax_name(fld['label']), id=fid, field=fld['name'],
                                     required=fld.get('required') is True)
                self.add_text(fld['label'], st)
                self.flush()
            else:
                self.add_text(fld['label'], st)
                self.flush()
                self.ids.append(fid)
                self.add_interactive(kind=kind, tag='textarea' if kind == 'textarea' else 'input',
                                     type=None if kind == 'textarea' else kind, role='textbox',
                                     name=ax_name(fld['label']), id=fid, field=fld['name'],
                                     required=fld.get('required') is True)
        self.add_interactive(kind='submit', tag='button', type='submit', role='button', name=ax_name(f['submit']))
        self.add_text(f['submit'], dict(st, color='text', bg='surface'))
        self.flush()

    def predict(self):
        site, page = self.site, self.page
        lang = page_lang(site, page)
        # skip link
        self.link('#x-main', None, lambda s: self.add_text(SKIP_TEXT, s),
                  {'color': 'text', 'bg': 'page', 'lang': CHROME_LANG})
        # header
        hst = {'color': 'text', 'bg': 'page', 'lang': site['lang']}
        if is_home(page):
            if 'mark' in site:
                self.add_image(site['mark'], hst)
            self.add_text(site['name'], hst)
            self.flush()
        else:
            self.link('/', site.get('mark'), lambda s: self.add_text(site['name'], s), hst)
        nav = []
        for n in site['nav']:
            cur = nav_is_current(n['href'], page)
            nav.append({'text': n['text'], 'href': n['href'], 'current': cur})
            if cur:
                self.flush()
                self.add_text(n['text'], hst)
                self.flush()
            else:
                self.link(n['href'], None, lambda s, n=n: self.add_text(n['text'], s), hst)
        # main
        self.ids.append('x-main')
        mst = {'color': 'text', 'bg': 'page', 'lang': lang}
        self.add_text(page['title'], mst)
        self.flush()
        # ids are listed in document order: x-main comes before the blocks' ids
        self.blocks(page['blocks'], mst)
        fblocks, flang = page_footer(site, page)
        self.blocks(fblocks, {'color': 'muted', 'bg': 'page', 'lang': flang})
        return {
            'path': page['path'],
            'file': check.page_file(page['path']),
            'lang': lang,
            'title': page_title(site, page),
            'ids': self.ids,
            'interactive': self.interactive,
            'tab_order': [e['index'] for e in self.interactive if e['tab_forward']],
            'tab_order_reverse': [e['index'] for e in reversed(self.interactive) if e['tab_backward']],
            'text': self.text,
            'language_runs': [{'text': t['text'], 'lang': t['lang']} for t in self.text if t['lang'] != lang],
            'images': self.images,
            'nav': nav,
        }


def build_manifest(site):
    return {
        'site': site['name'],
        'lang': site['lang'],
        'palette': PALETTE,
        'text_colour_roles': {'text': 'text', 'muted': 'muted', 'link': 'link (painted as visited once the target has been visited)'},
        'pages': [Predictor(site, p).predict() for p in site['pages']],
    }


# ---------------------------------------------------------------------------
def site_images(site):
    """Every image path the site uses, found by walking the JSON."""
    found = []

    def walk(o):
        if isinstance(o, dict):
            if 'src' in o and 'width' in o and 'height' in o:
                found.append(o['src'])
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    walk(site)
    return sorted(set(found))


def compile_site(site, assets_dir, out_dir):
    """Compile an already-loaded site. Raises ValueError if the checker
    rejects it or an image is missing; in that case nothing is written."""
    problems = check.check_site(site)
    if problems:
        raise ValueError('rejected by the checker:\n' + '\n'.join(str(p) for p in problems))
    assets_real = os.path.realpath(assets_dir)
    copies = []
    for src in site_images(site):
        rel = src.lstrip('/')
        source = os.path.realpath(os.path.join(assets_real, rel))
        if not (source == assets_real or source.startswith(assets_real + os.sep)) or not os.path.isfile(source):
            raise ValueError('image %s is not a file inside the assets directory' % src)
        copies.append((source, rel))
    pages = [(check.page_file(p['path']), Renderer(site, p).page_html()) for p in site['pages']]
    manifest = build_manifest(site)
    os.makedirs(out_dir, exist_ok=True)
    for rel, html in pages:
        dest = os.path.join(out_dir, rel)
        os.makedirs(os.path.dirname(dest) or out_dir, exist_ok=True)
        with open(dest, 'w', encoding='utf-8', newline='\n') as f:
            f.write(html)
    for source, rel in copies:
        dest = os.path.join(out_dir, rel)
        os.makedirs(os.path.dirname(dest) or out_dir, exist_ok=True)
        shutil.copyfile(source, dest)
    shutil.copyfile(os.path.join(HERE, 'styles.css'), os.path.join(out_dir, 'styles.css'))
    with open(os.path.join(out_dir, 'manifest.json'), 'w', encoding='utf-8') as f:
        json.dump(manifest, f, ensure_ascii=False, indent=1)
    return manifest


def main(argv):
    if len(argv) != 4:
        print('usage: python3 -I compile.py site.json assets_dir out_dir', file=sys.stderr)
        return 2
    site, problems = check.load_site(argv[1])
    if problems:
        for p in problems:
            print(p)
        print('REJECTED: nothing compiled')
        return 1
    try:
        manifest = compile_site(site, argv[2], argv[3])
    except ValueError as e:
        print('NOT COMPILED: %s' % e)
        return 1
    print('compiled %d page(s) to %s' % (len(manifest['pages']), argv[3]))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
