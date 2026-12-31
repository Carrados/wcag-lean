#!/usr/bin/env python3
"""Convert the built pages of unremarkable.me into the Experiment 3 page language.

    python3 -I convert_unremarkable.py built_dir sites/unremarkable.json sites/unremarkable-assets

Written by the rebuilder, for this one site. It writes only the data the
language defines. Whatever the language or the frozen checker cannot say is
dropped, or written in the nearest honest way, and recorded as a loss with the
page it is on (sites/unremarkable-losses.json, and printed at the end).

Choices this converter makes, each recorded as a loss where it applies:

- A boxed note (the "Design fiction" note, "Before you send"), a full-width
  band (a named section on the home page), a boxed list item (the work cards,
  the fix loop) and the transcript disclosure all become a `card`.
- A `details` disclosure becomes a card that is always open: its summary as a
  paragraph, then its content.
- An image inside a paragraph or list item becomes an image block of its own,
  in the same place in reading order.
- A hint paragraph tied to a field by aria-describedby becomes part of that
  field's label, because a form in the language holds only fields.
- Any other text inside a form (a template slot, a group's legend, a
  paragraph) moves to just before the form, in its original order.
- Checkboxes that share one name get one name each: `<name>-<value>`.
- A field hidden from everybody (the spam trap) is dropped.
- Server template slots written as text (`{{ERROR}}` and so on) are kept as
  the plain text they are in the built page.
"""
import collections
import json
import os
import re
import shutil
import sys

from bs4 import BeautifulSoup, NavigableString, Tag, Comment

ANCHOR_RE = re.compile(r'^[a-z][a-z0-9-]*$')
NAME_RE = re.compile(r'^[a-z][a-z0-9_-]*$')
SRC_RE = re.compile(r'^/[a-z0-9\-_./]*$')
INLINE_TAGS = {'a', 'em', 'i', 'strong', 'b', 'code', 'br', 'span', 'abbr', 'cite', 'q', 'sup', 'sub',
               'small', 'mark', 'time', 'kbd', 's', 'del', 'ins', 'u', 'label'}
CARD_CLASSES = {'as-if', 'before-you-send'}
CARD_ITEM_LISTS = {'cards', 'loop'}          # lists whose items are drawn as boxes
SLOT_RE = re.compile(r'\{\{[^}]*\}\}')
COMPILER_SKIP_TEXT = 'Skip to main content'
COMPILER_NAV_LABEL = 'Main'

losses = collections.OrderedDict()           # description -> list of pages


def lose(what, page):
    losses.setdefault(what, [])
    if page not in losses[what]:
        losses[what].append(page)


def ws(s):
    """Collapse ASCII white space, as HTML rendering does (no-break spaces are kept)."""
    return re.sub(r'[ \t\n\r\x0c]+', ' ', s)


def merge(items):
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
    """Remove white space (and nothing else) at the two ends of a block's inline content."""
    items = list(items)
    while items and isinstance(items[0], str):
        items[0] = items[0].lstrip(' ')
        if items[0] == '':
            items.pop(0)
        else:
            break
    while items and isinstance(items[-1], str):
        items[-1] = items[-1].rstrip(' ')
        if items[-1] == '':
            items.pop()
        else:
            break
    return items


def tidy_link(body):
    """The checker wants link text with no space at either end: such spaces
    move outside the link, where they render the same."""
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


def classes(n):
    return n.get('class') or []


def said_text(n):
    """The text of an element as it is spoken: without anything aria-hidden."""
    parts = []
    for d in n.descendants:
        if isinstance(d, NavigableString) and not isinstance(d, Comment):
            if not any(isinstance(a, Tag) and a.get('aria-hidden') == 'true' for a in d.parents if a is not n.parent):
                parts.append(str(d))
    return ws(''.join(parts)).strip()


class Page:
    def __init__(self, rel):
        self.rel = rel
        if rel == 'index.html':
            self.path = '/'
        elif rel.endswith('/index.html'):
            self.path = '/' + rel[:-len('index.html')]
        else:
            self.path = '/' + rel
        self.images = []

    # ---- images ----
    def image(self, img):
        src = img.get('src', '')
        if not SRC_RE.fullmatch(src) or '..' in src:
            lose('image dropped: its address %r is not a site path the language allows' % src, self.path)
            return None
        try:
            w, h = int(img.get('width')), int(img.get('height'))
        except (TypeError, ValueError):
            lose('image dropped: no width and height: %s' % src, self.path)
            return None
        alt = img.get('alt')
        if alt is None:
            lose('image without an alt attribute dropped: %s' % src, self.path)
            return None
        self.images.append(src)
        if classes(img):
            lose('image class "%s": its size, placement or animation' % ' '.join(classes(img)), self.path)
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
        if n.get('aria-hidden') == 'true':
            lose('inline content hidden from assistive technology (aria-hidden) dropped: %r' % ws(n.get_text()).strip(), self.path)
            return []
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
            for a in ('aria-label', 'title', 'rel', 'target'):
                if n.get(a) is not None:
                    lose('link attribute %s dropped' % a, self.path)
            if classes(n):
                lose('link class "%s": its styling (a button-like or display-type link is now a plain underlined link)'
                     % ' '.join(classes(n)), self.path)
            imgs = n.find_all('img')
            image = self.image(imgs[0]) if imgs else None
            if len(imgs) > 1:
                lose('second image inside one link dropped', self.path)
            body = self.inlines([c for c in n.children if not (isinstance(c, Tag) and c.name == 'img')])
            before, body, after = tidy_link(body)
            link = {'link': body, 'href': href}
            if image is not None:
                link['image'] = image
            return before + [link] + after
        if name == 'span':
            if n.get('lang'):
                return [{'t': ws(n.get_text()), 'lang': n['lang']}]
            if classes(n):
                lose('span class "%s": its styling' % ' '.join(classes(n)), self.path)
            return self.inlines(n.children)
        lose('inline element <%s> flattened to its text' % name, self.path)
        return self.inlines(n.children)

    # ---- blocks ----
    def blocks(self, nodes, where='block'):
        """Block children. Runs of inline content become paragraphs; an image
        in such a run becomes an image block of its own, in place."""
        out, run = [], []

        def flush():
            if run:
                items = strip_edges(self.inlines(run))
                del run[:]
                if items:
                    out.append({'p': items})
        for n in nodes:
            if isinstance(n, Comment):
                continue
            if isinstance(n, NavigableString):
                if str(n).strip() or run:
                    if str(n).strip() and SLOT_RE.search(str(n)):
                        lose('server template slot %s: kept as the plain text it is in the built page (the site\'s '
                             'Worker replaces it with markup at request time, which no checker has seen)'
                             % ' '.join(SLOT_RE.findall(str(n))), self.path)
                    run.append(n)
                continue
            if n.name == 'img':
                flush()
                im = self.image(n)
                if im:
                    if where == 'inline-run':
                        lose('an image inside a paragraph or list item is now an image block of its own, in the same place', self.path)
                    out.append({'image': im})
                continue
            if n.name in INLINE_TAGS:
                run.append(n)
                continue
            flush()
            out.extend(self.block(n))
        flush()
        return out

    def block(self, n):
        name = n.name
        cls = classes(n)
        if name == 'p':
            if cls:
                lose('paragraph class "%s": its styling (size, typeface, colour, width)' % ' '.join(cls), self.path)
            if n.get('id'):
                lose('id on a paragraph dropped (%s)' % n['id'], self.path)
            if n.find('img') is not None:
                return self.blocks(n.children, where='inline-run')
            items = strip_edges(self.inlines(n.children))
            return [{'p': items}] if items else []
        if name in ('h2', 'h3', 'h4', 'h5', 'h6'):
            level = int(name[1])
            if level > 4:
                lose('heading level %d written as level 4' % level, self.path)
                level = 4
            if cls:
                lose('heading class "%s": its styling or layout' % ' '.join(cls), self.path)
            b = {'h': level, 'content': strip_edges(self.inlines(n.children))}
            ident = n.get('id')
            if ident is not None:
                if ANCHOR_RE.fullmatch(ident) and not ident.startswith('x-'):
                    b['anchor'] = ident
                else:
                    lose('heading id %r is not an anchor the language allows; dropped' % ident, self.path)
            return [b]
        if name in ('ul', 'ol'):
            if cls:
                lose('list class "%s": its layout (columns, grid, drawn numbers, rules, spacing)' % ' '.join(cls), self.path)
            boxed = bool(CARD_ITEM_LISTS & set(cls))
            items = []
            for li in n.find_all('li', recursive=False):
                inner = self.blocks(li.children, where='inline-run')
                items.append([{'card': inner}] if boxed else inner)
            return [{'list': items, 'ordered': name == 'ol'}]
        if name == 'blockquote':
            if n.get('cite'):
                lose('blockquote cite attribute dropped (the source is still linked in the text below it)', self.path)
            return [{'quote': self.blocks(n.children)}]
        if name == 'pre':
            return [{'code': n.get_text()}]
        if name == 'hr':
            return [{'rule': True}]
        if name == 'figure':
            img, cap = n.find('img'), n.find('figcaption')
            im = self.image(img) if img else None
            if im is None:
                lose('figure without a usable image dropped', self.path)
                return []
            if cls:
                lose('figure class "%s": its placement (floated beside the text on wide screens) and size' % ' '.join(cls), self.path)
            return [{'figure': im, 'caption': strip_edges(self.inlines(cap.children)) if cap else []}]
        if name == 'div':
            if CARD_CLASSES & set(cls):
                lose('boxed note (div class "%s": panel colour with a thick accent rule on the left): now a card' % ' '.join(cls), self.path)
                return [{'card': self.blocks(n.children)}]
            if cls:
                lose('wrapper class "%s"' % ' '.join(cls), self.path)
            return self.blocks(n.children)
        if name == 'section':
            label = None
            if n.get('aria-labelledby'):
                target = n.find(id=n['aria-labelledby'])
                label = ws(target.get_text()).strip() if target else None
            if label:
                lose('named region landmark %r (section with aria-labelledby): the language has no regions; now a card' % label, self.path)
            if cls:
                lose('section class "%s": a full-width coloured band (inverted or accent colours): now a card' % ' '.join(cls), self.path)
            return [{'card': self.blocks(n.children)}]
        if name == 'details':
            summary = n.find('summary', recursive=False)
            stext = ws(summary.get_text()).strip() if summary else ''
            lose('disclosure widget (details/summary, %r): the language has none; now a card that is always open, '
                 'its summary a plain paragraph, so its content is always shown and there is no button' % stext, self.path)
            inner = [{'p': [stext]}] if stext else []
            inner += self.blocks([c for c in n.children if c is not summary])
            return [{'card': inner}]
        if name == 'form':
            return self.form(n)
        lose('block element <%s> dropped' % name, self.path)
        return []

    # ---- forms ----
    def form(self, n):
        pre, fields = [], []
        submit = None
        if classes(n):
            lose('form class "%s": its styling' % ' '.join(classes(n)), self.path)
        action, method = n.get('action', ''), (n.get('method') or 'get').lower()

        def moved(text, what):
            pre.append({'p': [text]})
            lose('%s inside the form moved to just before the form (a form in the language holds only fields): %r'
                 % (what, text if len(text) < 90 else text[:87] + '...'), self.path)

        def control_attrs(c):
            for a in sorted(c.attrs):
                if a in ('id', 'name', 'type', 'required', 'class'):
                    continue
                v = c.get(a)
                if a.startswith('{{') or (isinstance(v, str) and SLOT_RE.search(v)):
                    lose('server template slot in a field (%s): the field can no longer be given back filled in or '
                         'ticked after an error' % (a if a.startswith('{{') else '%s="%s"' % (a, v)), self.path)
                else:
                    lose('field attribute %s dropped (name=%s)' % (a if a in ('aria-describedby', 'tabindex') else '%s="%s"' % (a, v), c.get('name')), self.path)

        def field(box):
            label = box.find('label')
            control = box.find(['input', 'textarea', 'select'])
            if control is None or label is None:
                lose('form group without a label and a control dropped', self.path)
                return
            text = ws(label.get_text()).strip()
            if label.find('span', class_='optional'):
                lose('label span "optional": its lighter styling (the words are kept in the label)', self.path)
            for hint in box.find_all('p'):
                h = ws(hint.get_text()).strip()
                lose('hint for the field %r was a description (aria-describedby) in a paragraph of its own: now the '
                     'end of the field\'s label, so the field\'s accessible name is longer' % control.get('name'), self.path)
                text = text + ' ' + h
            if control.name == 'textarea':
                kind = 'textarea'
                if SLOT_RE.search(control.get_text()):
                    lose('server template slot in a field (textarea content %s): the field can no longer be given back '
                         'filled in after an error' % control.get_text().strip(), self.path)
            elif control.name == 'select':
                lose('select list dropped (name=%s)' % control.get('name'), self.path)
                return
            else:
                kind = (control.get('type') or 'text').lower()
                if kind not in ('text', 'email', 'tel', 'url', 'checkbox'):
                    lose('input of type %s dropped (name=%s)' % (kind, control.get('name')), self.path)
                    return
            control_attrs(control)
            f = {'kind': kind, 'label': text, 'name': control.get('name', '')}
            if control.has_attr('required'):
                f['required'] = True
            fields.append(f)

        for c in n.children:
            if isinstance(c, Comment):
                continue
            if isinstance(c, NavigableString):
                t = ws(str(c)).strip()
                if t:
                    if SLOT_RE.search(t):
                        lose('server template slot %s: kept as the plain text it is in the built page (the site\'s '
                             'Worker replaces it with markup at request time, which no checker has seen)' % t, self.path)
                    moved(t, 'text')
                continue
            cls = classes(c)
            if c.get('aria-hidden') == 'true':
                inner = c.find(['input', 'textarea'])
                lose('hidden spam-trap field dropped (label %r, name=%s, hidden from everybody: off screen, aria-hidden, '
                     'tabindex -1). The language cannot hide anything. Its label text goes with it'
                     % (ws(c.find('label').get_text()).strip() if c.find('label') else '', inner.get('name') if inner else None), self.path)
                continue
            if c.name == 'fieldset':
                legend = c.find('legend')
                boxes = c.find_all('input')
                if legend is not None:
                    lt = ws(legend.get_text()).strip()
                    lose('checkbox group (fieldset with a legend): the language groups only radio buttons, so the '
                         'group is gone and its question is no longer tied to its choices', self.path)
                    moved(lt, 'group question (legend)')
                for box in boxes:
                    lab = c.find('label', attrs={'for': box.get('id')})
                    if (box.get('type') or '').lower() != 'checkbox' or lab is None:
                        lose('control in a group dropped (name=%s)' % box.get('name'), self.path)
                        continue
                    new_name = '%s-%s' % (box.get('name'), box.get('value'))
                    if not NAME_RE.fullmatch(new_name):
                        lose('checkbox dropped: no name the language allows (%s)' % new_name, self.path)
                        continue
                    lose('checkboxes sharing the name %r, each with its own value: the checker allows a name once in a '
                         'form and the language has no values, so each is now named <name>-<value> and sends "on"'
                         % box.get('name'), self.path)
                    for a in sorted(box.attrs):
                        if a.startswith('{{'):
                            lose('server template slot in a field (%s): the field can no longer be given back filled in or '
                                 'ticked after an error' % a, self.path)
                    fields.append({'kind': 'checkbox', 'label': ws(lab.get_text()).strip(), 'name': new_name})
                if c.find('ul') is not None:
                    lose('list class "choices": the choices were a list of %d items; now bare checkboxes' % len(boxes), self.path)
                continue
            if c.name == 'div' and 'field' in cls:
                field(c)
                continue
            if c.name == 'p' and c.find('button') is not None:
                b = c.find('button')
                if (b.get('type') or 'submit').lower() != 'submit':
                    lose('button of type %s dropped' % b.get('type'), self.path)
                    continue
                submit = ws(b.get_text()).strip()
                continue
            if c.name == 'p':
                moved(ws(c.get_text()).strip(), 'paragraph')
                if c.find(['a', 'strong', 'em']):
                    lose('inline markup in a paragraph moved out of a form', self.path)
                continue
            lose('element <%s> inside a form dropped' % c.name, self.path)
        if submit is None:
            lose('form without a submit button dropped', self.path)
            return pre
        return pre + [{'form': {'action': action, 'method': method, 'fields': fields, 'submit': submit}}]


def nav_will_be_current(href, path):
    """The frozen compiler's rule (compile.nav_is_current), restated, to record where it differs."""
    def page_file(p):
        p = p.lstrip('/')
        if p.endswith('.html'):
            return p
        if p and not p.endswith('/'):
            p += '/'
        return p + 'index.html'
    if not href.startswith('/') or '?' in href or '#' in href:
        return False
    if page_file(href) == page_file(path):
        return True
    return href.endswith('/') and href != '/' and path.startswith(href)


def main(argv):
    if len(argv) != 4:
        print('usage: python3 -I convert_unremarkable.py built_dir site.json assets_dir', file=sys.stderr)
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

    site = {'name': None, 'lang': None, 'nav': [], 'footer': None, 'pages': []}
    nav = collections.OrderedDict()
    nav_by_page = {}
    footers = []
    images = set()
    for rel in rels:
        with open(os.path.join(built, rel), encoding='utf-8') as f:
            soup = BeautifulSoup(f.read(), 'lxml')
        pg = Page(rel)
        lang = soup.html.get('lang')
        if site['lang'] is None:
            site['lang'] = lang
        body = soup.body

        # ---- skip link ----
        skip = body.find('a', class_='skip')
        if skip is None or ws(skip.get_text()).strip() != COMPILER_SKIP_TEXT:
            lose('skip link text differs from the compiler\'s', pg.path)
        else:
            lose('skip link: hidden until it takes focus in the original; always visible in the rebuild (the '
                 'stylesheet may not move or hide anything)', pg.path)

        # ---- header ----
        header = body.find('header')
        name_el = header.find(class_='site-name')
        if name_el is None:
            lose('the original header has no site name on this page (it was taken out on purpose, so the name is not '
                 'said twice before the heading); the compiler always writes one, so the rebuild has an extra line '
                 '"Unremarkable" in its header', pg.path)
        else:
            name = said_text(name_el)
            if site['name'] is None:
                site['name'] = name
            elif name != site['name']:
                lose('header site name differs on this page: %r' % name, pg.path)
            if name_el.find(attrs={'aria-hidden': 'true'}) is not None:
                lose('header wordmark: the name was written twice, once for the ear (visually hidden) and once for the '
                     'eye (hidden from assistive technology, in the Fraunces display face with "Un" in accent italic); '
                     'now one plain text name', pg.path)
        hnav = header.find('nav')
        if hnav.get('aria-label') != COMPILER_NAV_LABEL:
            lose('navigation label differs from the compiler\'s', pg.path)
        items = []
        for a in hnav.find_all('a'):
            t = ws(a.get_text()).strip()
            nav.setdefault(t, None)
            if a.get('href'):
                nav[t] = a['href']
            items.append((t, a.get('href'), a.get('aria-current')))
        nav_by_page[pg.path] = items

        # ---- head ----
        head = soup.head
        desc = head.find('meta', attrs={'name': 'description'})
        for m in head.find_all('meta'):
            key = m.get('name') or m.get('property')
            if key and key not in ('viewport', 'description'):
                lose('head metadata dropped: meta %s%s' % (key, ' (content "%s": the page asked search engines not to index it)'
                                                             % m.get('content') if key == 'robots' else ''), pg.path)
        for l in head.find_all('link'):
            rel_ = ' '.join(l.get('rel') or [])
            if rel_ != 'stylesheet':
                lose('head link dropped: rel=%s%s' % (rel_, {
                    'icon': ' (the favicon)', 'preload': ' (the display font)',
                    'alternate': ' (the page\'s Markdown version, for agents)'}.get(rel_, '')), pg.path)
        for s in head.find_all('script'):
            lose('head script dropped: type=%s (structured data for search engines and agents; it is data, and runs nothing)'
                 % s.get('type'), pg.path)

        # ---- main ----
        main_el = body.find('main')
        if main_el.get('tabindex') is not None:
            lose('main tabindex="-1" dropped (it let the skip link move keyboard focus to the main region in every browser)', pg.path)
        h1 = main_el.find('h1')
        if h1.find(attrs={'aria-hidden': 'true'}) is not None:
            lose('the h1 was a drawn wordmark: the name written once for the ear (visually hidden) and once for the eye '
                 '(very large, "Un" in italic accent colour and struck through by hand, so the eye reads "remarkable"); '
                 'now one plain text heading', pg.path)
        title = said_text(h1)
        h1.extract()
        blocks = pg.blocks(main_el.children)
        page = collections.OrderedDict(path=pg.path, title=title)
        if lang != site['lang']:
            page['lang'] = lang
        if desc is not None and desc.get('content') is not None:
            page['description'] = desc['content']
        page['blocks'] = blocks

        # ---- footer ----
        footer = pg.blocks(body.find('footer').children)
        page['_footer'] = footer
        footers.append(json.dumps(footer, sort_keys=True))
        site['pages'].append(page)
        images.update(pg.images)
        page['_title_tag'] = head.find('title').get_text()

    # The site footer is the one most pages share; a page whose footer differs carries its own.
    common = collections.Counter(footers).most_common(1)[0][0]
    site['footer'] = json.loads(common)
    for page in site['pages']:
        f = page.pop('_footer')
        if json.dumps(f, sort_keys=True) != common:
            page['footer'] = f
        tp = page.pop('_title_tag')
        want = page['title'] if page['title'] == site['name'] else '%s \u2014 %s' % (page['title'], site['name'])
        if tp != want:
            lose('the <title> text changes: was %r, the compiler writes %r' % (tp, want), page['path'])

    for t, href in nav.items():
        if href is None:
            lose('nav item %r never appears as a link, so it has no address; dropped' % t, 'site')
            continue
        site['nav'].append({'text': t, 'href': href})
    order = [n['text'] for n in site['nav']]
    for path, items in nav_by_page.items():
        if [t for t, _, _ in items] != order:
            lose('navigation items or their order differ on this page', path)
        for t, href, cur in items:
            target = nav[t]
            will = target is not None and nav_will_be_current(target, path)
            if will and href is not None:
                lose('nav item %r is a link on this page in the original; the compiler marks it as the current page '
                     '(no link), because the page is inside that section' % t, path)
            if not will and href is None:
                lose('nav item %r is the current page (no link) in the original; the compiler writes a link' % t, path)

    for src in sorted(images):
        dest = os.path.join(assets, src.lstrip('/'))
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        shutil.copyfile(os.path.join(built, src.lstrip('/')), dest)

    # Files of the original that are not pages or pictures used by a page: the compiler has no way to carry them.
    carried = set(rels) | {s.lstrip('/') for s in images}
    left = []
    for root, _, files in os.walk(built):
        for f in files:
            r = os.path.relpath(os.path.join(root, f), built).replace(os.sep, '/')
            if r not in carried:
                left.append(r)
    for r in sorted(left):
        lose('file not carried into the rebuild (the compiler writes only pages, their pictures, its stylesheet and '
             'its manifest): %s' % r, 'site')

    ordered = collections.OrderedDict()
    for k in ('name', 'lang', 'mark', 'nav', 'footer', 'pages'):
        if k in site:
            ordered[k] = site[k]
    with open(out_json, 'w', encoding='utf-8') as f:
        json.dump(ordered, f, ensure_ascii=False, indent=1)
        f.write('\n')
    report = [{'loss': k, 'pages': len(v), 'where': v} for k, v in losses.items()]
    with open(os.path.join(os.path.dirname(out_json), 'unremarkable-losses.json'), 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=1)
        f.write('\n')
    print('%d pages, %d images, %d kinds of loss' % (len(site['pages']), len(images), len(report)))
    for r in report:
        print(' - %s (%d)' % (r['loss'], r['pages']))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
