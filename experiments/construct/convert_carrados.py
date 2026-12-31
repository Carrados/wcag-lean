#!/usr/bin/env python3
"""Convert the built pages of carrados.com into the page language.

    python3 -I convert_carrados.py built_dir sites/carrados.json sites/carrados-assets

Specific to Carrados. Whatever the language cannot say is dropped and
recorded in the "losses" list printed at the end and written next to the
site file as carrados-losses.json. Nothing is smuggled in: the converter
writes only the data the language defines.
"""
import collections
import json
import os
import re
import shutil
import sys

from bs4 import BeautifulSoup, NavigableString, Tag, Comment

ANCHOR_RE = re.compile(r'^[a-z][a-z0-9-]*$')
INLINE_TAGS = {'a', 'em', 'i', 'strong', 'b', 'code', 'br', 'span', 'img', 'svg', 'abbr', 'cite', 'q', 'sup', 'sub',
               'small', 'mark', 'time', 'kbd', 's', 'del', 'ins', 'u'}
MARK_COLOUR = '#767676'      # one fixed grey that shows on both page backgrounds

losses = collections.OrderedDict()   # description -> list of pages


def lose(what, page):
    losses.setdefault(what, [])
    if page not in losses[what]:
        losses[what].append(page)


def ws(s):
    """Collapse ASCII white space, as HTML rendering does (no-break spaces are kept)."""
    return re.sub(r'[ \t\n\r\x0c]+', ' ', s)


class Page:
    def __init__(self, rel, built):
        self.rel, self.built = rel, built
        self.path = '/' if rel == 'index.html' else ('/' + rel[:-len('index.html')] if rel.endswith('/index.html') else '/' + rel)
        self.images = []

    # ---- images ----
    def image(self, img):
        src = img.get('src', '')
        if not re.fullmatch(r'/[a-z0-9\-_./]*', src) or '..' in src:
            lose('image dropped: its address %r is not a site path the language allows' % src, self.path)
            return None
        try:
            w, h = int(img.get('width')), int(img.get('height'))
        except (TypeError, ValueError):
            lose('image dropped: no width and height: %s' % src, self.path)
            return None
        self.images.append(src)
        alt = img.get('alt')
        if alt is None:
            lose('image without an alt attribute dropped: %s' % src, self.path)
            return None
        if img.get('class'):
            lose('image class %s (sizing and placement)' % ' '.join(img['class']), self.path)
        if alt.strip() == '':
            return {'src': src, 'decorative': True, 'width': w, 'height': h}
        return {'src': src, 'alt': ws(alt).strip(), 'width': w, 'height': h}

    # ---- inline ----
    def inlines(self, nodes):
        out = []
        for n in nodes:
            out.extend(self.inline(n))
        return merge(out)

    def inline(self, n):
        if isinstance(n, Comment):
            return []
        if isinstance(n, NavigableString):
            return [ws(str(n))]
        name = n.name
        if name in ('em', 'i'):
            return [{'em': self.inlines(n.children)}]
        if name in ('strong', 'b'):
            return [{'strong': self.inlines(n.children)}]
        if name == 'code':
            return [{'code': n.get_text()}]
        if name == 'br':
            return [{'br': True}]
        if name == 'a':
            href = n.get('href')
            if href is None:
                return self.inlines(n.children)
            imgs = n.find_all('img')
            image = None
            if imgs:
                image = self.image(imgs[0])
                if len(imgs) > 1:
                    lose('second image inside one link dropped', self.path)
            for a in ('aria-label', 'title', 'rel', 'target'):
                if n.get(a) is not None:
                    lose('link attribute %s dropped' % a, self.path)
            body = self.inlines([c for c in n.children if not (isinstance(c, Tag) and c.name == 'img')])
            before, body, after = tidy_link(body)
            link = {'link': body, 'href': href}
            if image is not None:
                link['image'] = image
            return before + [link] + after
        if name == 'span':
            if n.get('lang'):
                return [{'t': ws(n.get_text()), 'lang': n['lang']}]
            if n.get('class'):
                lose('span class %s (styling)' % ' '.join(n['class']), self.path)
            return self.inlines(n.children)
        if name == 'img':
            lose('image inside running text (not in a link) dropped: %s' % n.get('src'), self.path)
            return []
        if name == 'svg':
            lose('inline SVG inside text dropped', self.path)
            return []
        lose('inline element <%s> flattened to its text' % name, self.path)
        return self.inlines(n.children)

    # ---- blocks ----
    def blocks(self, nodes):
        out, run = [], []

        def flush():
            if run:
                items = self.inlines(run)
                del run[:]
                items = strip_edges(items)
                if items:
                    out.append({'p': items})
        for n in nodes:
            if isinstance(n, Comment):
                continue
            if isinstance(n, NavigableString):
                if str(n).strip():
                    run.append(n)
                elif run:
                    run.append(n)
                continue
            if n.name in INLINE_TAGS and not (n.name == 'img'):
                run.append(n)
                continue
            flush()
            out.extend(self.block(n))
        flush()
        return out

    def block(self, n):
        name = n.name
        if name == 'p':
            kids = [c for c in n.children if not (isinstance(c, NavigableString) and not str(c).strip())]
            if n.get('class'):
                lose('paragraph class %s (styling)' % ' '.join(n['class']), self.path)
            if len(kids) == 1 and isinstance(kids[0], Tag) and kids[0].name == 'img':
                im = self.image(kids[0])
                return [{'image': im}] if im else []
            items = strip_edges(self.inlines(n.children))
            return [{'p': items}]
        if name in ('h2', 'h3', 'h4', 'h5', 'h6'):
            level = int(name[1])
            if level > 4:
                lose('heading level %d written as level 4' % level, self.path)
                level = 4
            b = {'h': level, 'content': strip_edges(self.inlines(n.children))}
            ident = n.get('id')
            if ident is not None:
                if ANCHOR_RE.fullmatch(ident) and not ident.startswith('x-'):
                    b['anchor'] = ident
                else:
                    lose('heading id %r is not an anchor the language allows; dropped' % ident, self.path)
            return [b]
        if name in ('ul', 'ol'):
            items = []
            for li in n.find_all('li', recursive=False):
                items.append(self.blocks(li.children))
            return [{'list': items, 'ordered': name == 'ol'}]
        if name == 'blockquote':
            return [{'quote': self.blocks(n.children)}]
        if name == 'pre':
            return [{'code': n.get_text()}]
        if name == 'hr':
            return [{'rule': True}]
        if name == 'img':
            im = self.image(n)
            return [{'image': im}] if im else []
        if name == 'figure':
            img, cap = n.find('img'), n.find('figcaption')
            im = self.image(img) if img else None
            if im is None:
                lose('figure without a usable image dropped', self.path)
                return []
            return [{'figure': im, 'caption': strip_edges(self.inlines(cap.children)) if cap else []}]
        if name == 'table':
            t = {'head': [], 'rows': []}
            cap = n.find('caption')
            if cap:
                t['caption'] = strip_edges(self.inlines(cap.children))
            thead = n.find('thead')
            if thead:
                trs = thead.find_all('tr')
                if len(trs) > 1:
                    lose('table with more than one heading row: extra rows dropped', self.path)
                if trs:
                    t['head'] = [strip_edges(self.inlines(c.children)) for c in trs[0].find_all(['th', 'td'])]
            else:
                lose('table without a heading row: given an empty one', self.path)
            for tr in n.find_all('tr'):
                if thead and tr.find_parent('thead') is thead:
                    continue
                cells = tr.find_all(['th', 'td'])
                if any(c.name == 'th' for c in cells):
                    lose('row heading cell (th in the table body) written as a plain cell', self.path)
                if any(c.get('colspan') or c.get('rowspan') for c in cells):
                    lose('table cell spanning rows or columns', self.path)
                t['rows'].append([strip_edges(self.inlines(c.children)) for c in cells])
            return [{'table': t}]
        if name in ('div', 'section', 'article'):
            if n.get('class') and n.get('class') != ['prose']:
                lose('wrapper class %s' % ' '.join(n['class']), self.path)
            return self.blocks(n.children)
        lose('block element <%s> dropped' % name, self.path)
        return []


def merge(items):
    """Join neighbouring strings and drop empty ones."""
    out = []
    for x in items:
        if isinstance(x, str):
            if x == '':
                continue
            if out and isinstance(out[-1], str):
                out[-1] = ws(out[-1] + x)
                continue
        out.append(x)
    return out


def strip_edges(items):
    """Remove white space at the two ends of a block's inline content (HTML does not render it)."""
    items = list(items)
    while items and isinstance(items[0], str) and items[0].lstrip(' ') != items[0]:
        items[0] = items[0].lstrip(' ')
        if items[0] == '':
            items.pop(0)
        else:
            break
    while items and isinstance(items[-1], str) and items[-1].rstrip(' ') != items[-1]:
        items[-1] = items[-1].rstrip(' ')
        if items[-1] == '':
            items.pop()
        else:
            break
    return items


def tidy_link(body):
    """The checker wants link text with no space at either end: move such
    spaces outside the link, where they render the same."""
    before, after = [], []
    body = list(body)
    if body and isinstance(body[0], str) and body[0].startswith(' '):
        before = [' ']
        body[0] = body[0].lstrip(' ')
        if body[0] == '':
            body.pop(0)
    if body and isinstance(body[-1], str) and body[-1].endswith(' '):
        after = [' ']
        body[-1] = body[-1].rstrip(' ')
        if body[-1] == '':
            body.pop()
    return before, body, after


def write_svg(svg, dest):
    """Save an inline SVG as an image file, with currentColor made a fixed grey."""
    for a in ('class', 'aria-hidden', 'focusable'):
        if svg.has_attr(a):
            del svg[a]
    svg['xmlns'] = 'http://www.w3.org/2000/svg'
    text = str(svg).replace('currentColor', MARK_COLOUR).replace('viewbox=', 'viewBox=')
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with open(dest, 'w', encoding='utf-8') as f:
        f.write(text)


def main(argv):
    if len(argv) != 4:
        print('usage: python3 -I convert_carrados.py built_dir site.json assets_dir', file=sys.stderr)
        return 2
    built, out_json, assets = argv[1], argv[2], argv[3]
    rels = []
    for root, _, files in os.walk(built):
        for f in files:
            if f.endswith('.html'):
                rels.append(os.path.relpath(os.path.join(root, f), built).replace(os.sep, '/'))
    rels.sort(key=lambda r: (r != 'index.html', r))
    if os.path.isdir(assets):
        shutil.rmtree(assets)
    os.makedirs(assets)
    site = {'name': None, 'lang': None, 'nav': [], 'footer': [], 'pages': []}
    nav = collections.OrderedDict()
    images = set()
    for rel in rels:
        with open(os.path.join(built, rel), encoding='utf-8') as f:
            soup = BeautifulSoup(f.read(), 'lxml')
        pg = Page(rel, built)
        lang = soup.html.get('lang')
        if site['lang'] is None:
            site['lang'] = lang
        # ---- header ----
        header = soup.body.find('header')
        name_el = header.find(class_='site-name')
        name = ws(' '.join(s.get_text() for s in name_el.find_all('span', class_=['name', 'tagline']))).strip()
        if site['name'] is None:
            site['name'] = name
            svg = name_el.find('svg')
            if svg is not None:
                write_svg(svg, os.path.join(assets, 'mark.svg'))
                site['mark'] = {'src': '/mark.svg', 'decorative': True, 'width': 100, 'height': 100}
        elif name != site['name']:
            lose('header site name differs on this page: %r' % name, pg.path)
        if name_el.name == 'a' and name_el.get('aria-label') and ws(name_el['aria-label']) != name:
            lose('the header link\'s aria-label %r: the language names a link by its visible text, %r'
                 % (name_el['aria-label'], name), pg.path)
        lose('the tagline "Insight Without Sight" as its own smaller italic line: written as part of the site name', pg.path)
        for a in header.find('nav').find_all('a'):
            t = ws(a.get_text()).strip()
            nav.setdefault(t, None)
            if a.get('href'):
                nav[t] = a['href']
        skip = soup.body.find('a', class_='skip')
        if skip is None or ws(skip.get_text()).strip() != 'Skip to main content':
            lose('skip link text differs from the compiler\'s', pg.path)
        # ---- head ----
        head = soup.head
        desc = head.find('meta', attrs={'name': 'description'})
        for m in head.find_all('meta'):
            key = m.get('name') or m.get('property')
            if key and key not in ('viewport', 'description', 'color-scheme'):
                lose('head metadata dropped: meta %s' % key, pg.path)
        for l in head.find_all('link'):
            if 'stylesheet' not in (l.get('rel') or []):
                lose('head metadata dropped: link rel=%s' % ' '.join(l.get('rel') or []), pg.path)
        # ---- main ----
        main_el = soup.body.find('main')
        h1 = main_el.find('h1')
        pre_blocks = []
        logo = h1.find('svg')
        if logo is not None:
            # The home page's h1 is hidden text plus a decorative logo drawing.
            # The language's h1 is text only, so the drawing becomes a
            # decorative image block straight after the h1.
            write_svg(logo.extract(), os.path.join(assets, 'logo-lockup.svg'))
            pre_blocks.append({'image': {'src': '/logo-lockup.svg', 'decorative': True, 'width': 1188, 'height': 390}})
            lose('the home page h1 was visually hidden text behind a logo drawing: now a visible text h1 followed by the drawing as a decorative image', pg.path)
        title = ws(h1.get_text()).strip()
        h1.extract()
        blocks = pre_blocks + pg.blocks(main_el.children)
        page = collections.OrderedDict(path=pg.path, title=title)
        if lang != site['lang']:
            page['lang'] = lang
        if desc is not None and desc.get('content') is not None:
            page['description'] = desc['content']
        page['blocks'] = blocks
        footer = pg.blocks(soup.body.find('footer').children)
        if not site['footer']:
            site['footer'] = footer
        if footer != site['footer']:
            page['footer'] = footer
        site['pages'].append(page)
        images.update(pg.images)
        tp = head.find('title').get_text()
        want = title if title == site['name'] else '%s \u2014 %s' % (title, site['name'])
        if tp != want:
            lose('the <title> text changes (the compiler writes "page title \u2014 site name")', pg.path)
    for t, href in nav.items():
        if href is None:
            lose('nav item %r never appears as a link, so it has no address; dropped' % t, 'site')
            continue
        site['nav'].append({'text': t, 'href': href})
    for src in sorted(images):
        dest = os.path.join(assets, src.lstrip('/'))
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        shutil.copyfile(os.path.join(built, src.lstrip('/')), dest)
    ordered = collections.OrderedDict()
    for k in ('name', 'lang', 'mark', 'nav', 'footer', 'pages'):
        if k in site:
            ordered[k] = site[k]
    with open(out_json, 'w', encoding='utf-8') as f:
        json.dump(ordered, f, ensure_ascii=False, indent=1)
        f.write('\n')
    report = [{'loss': k, 'pages': len(v), 'where': v if len(v) <= 6 else v[:6] + ['... and %d more' % (len(v) - 6)]}
              for k, v in losses.items()]
    with open(os.path.join(os.path.dirname(out_json), 'carrados-losses.json'), 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=1)
        f.write('\n')
    print('%d pages, %d images, %d kinds of loss' % (len(site['pages']), len(images), len(report)))
    for r in report:
        print(' - %s (%d)' % (r['loss'], r['pages']))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
