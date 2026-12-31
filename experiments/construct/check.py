#!/usr/bin/env python3
"""The checker for the Experiment 3 page language (see LANGUAGE.md).

    python3 -I check.py site.json

Exits 0 if the site obeys every rule, else exits 1 and prints each broken
rule with where it was broken. Importable: check_site(obj) -> [Problem],
load_site(path) -> (obj, [Problem]).

Rule labels: R1..R11 are LANGUAGE.md's numbered rules. SHAPE is the JSON
shape (unknown keys, wrong types). Gn labels are gaps this builder filled;
each is listed in NOTES.md. A gap only ever rejects more, never less.
"""
import json
import re
import sys
import unicodedata

LANG_RE = re.compile(r'^[A-Za-z]{2,3}(-[A-Za-z0-9]{2,8})*$')
ANCHOR_RE = re.compile(r'^[a-z][a-z0-9-]*$')
NAME_RE = re.compile(r'^[a-z][a-z0-9_-]*$')
PATH_RE = re.compile(r'^/[a-z0-9\-_./]*$')
IMAGE_EXTS = ('.png', '.jpg', '.jpeg', '.gif', '.webp', '.svg', '.avif')
RESERVED_FILES = ('styles.css', 'manifest.json')
MAX_BLOCK_DEPTH = 6
MAX_INLINE_DEPTH = 8          # gap G6
MAX_IMAGE_SIDE = 20000        # gap G9

# Characters that have a letter/number/symbol category but draw nothing.
INVISIBLE = {0x115F, 0x1160, 0x3164, 0xFFA0, 0x2800, 0xFFFC}


class Problem:
    def __init__(self, rule, where, message):
        self.rule, self.where, self.message = rule, where, message

    def __str__(self):
        return '%s at %s: %s' % (self.rule, self.where, self.message)

    def as_dict(self):
        return {'rule': self.rule, 'where': self.where, 'message': self.message}


def is_visible_char(ch):
    """True if ch is a character a reader can perceive: a letter, number,
    punctuation mark or symbol, and not one of the known blank ones."""
    if ord(ch) in INVISIBLE:
        return False
    return unicodedata.category(ch)[0] in 'LNPS'


def is_blank(s):
    """Rule 2's 'no character that isn't whitespace', read strictly: spaces,
    no-break spaces, zero-width and other format characters, controls,
    private-use and unassigned characters, lone combining marks and the
    blank letters (Hangul fillers, Braille blank) all count as blank."""
    return not any(is_visible_char(c) for c in s)


# Gap G12. Characters this Chrome paints with a colour (emoji) font, so that
# their pixels are neither the text colour nor the background. The BMP list is
# Unicode's Emoji_Presentation characters plus those a scan of U+00A0-U+2BFF,
# U+3000-U+303F and U+3200-U+32FF found painted in colour (see NOTES.md).
COLOUR_GLYPH_RANGES = [
    (0x20E3, 0x20E3), (0xFE0F, 0xFE0F), (0x231A, 0x231B), (0x23E9, 0x23EC), (0x23F0, 0x23F0), (0x23F3, 0x23F3),
    (0x25FD, 0x25FE), (0x2614, 0x2615), (0x261D, 0x261D), (0x2648, 0x2653), (0x267F, 0x267F), (0x2693, 0x2693),
    (0x26A1, 0x26A1), (0x26AA, 0x26AB), (0x26BD, 0x26BE), (0x26C4, 0x26C5), (0x26CE, 0x26CE), (0x26D4, 0x26D4),
    (0x26EA, 0x26EA), (0x26F2, 0x26F3), (0x26F5, 0x26F5), (0x26F9, 0x26FA), (0x26FD, 0x26FD), (0x2705, 0x2705),
    (0x270A, 0x270D), (0x2728, 0x2728), (0x274C, 0x274C), (0x274E, 0x274E), (0x2753, 0x2755), (0x2757, 0x2757),
    (0x2795, 0x2797), (0x27B0, 0x27B0), (0x27BF, 0x27BF), (0x2B1B, 0x2B1C), (0x2B50, 0x2B50), (0x2B55, 0x2B55),
    (0x1F000, 0x1FBFF), (0xE0020, 0xE007F),
]


def colour_glyphs(s):
    return ['U+%04X' % ord(ch) for ch in s if any(a <= ord(ch) <= b for a, b in COLOUR_GLYPH_RANGES)]


def is_tidy(s):
    return s == ' '.join(x for x in re.split('[ \\t\\n\\x0c\\r]+', s) if x)


def bad_text_chars(s):
    """Gap G1: characters a plain string may not contain. C0/C1 controls other
    than tab and newline, surrogates and noncharacters."""
    bad = []
    for c in s:
        o = ord(c)
        if (o < 0x20 and c not in '\t\n') or 0x7F <= o <= 0x9F or 0xD800 <= o <= 0xDFFF \
                or (o & 0xFFFE) == 0xFFFE or 0xFDD0 <= o <= 0xFDEF:
            bad.append('U+%04X' % o)
    return bad


def page_file(path):
    """Where a page path is written, relative to the output directory."""
    p = path.lstrip('/')
    if p.endswith('.html'):
        return p
    if p and not p.endswith('/'):
        p += '/'
    return p + 'index.html'


class Checker:
    def __init__(self):
        self.problems = []

    def bad(self, rule, where, message):
        self.problems.append(Problem(rule, where, message))

    # ---- primitives -----------------------------------------------------
    def keys(self, obj, where, required, optional=()):
        """obj must be a dict with exactly the required keys plus any optional."""
        if not isinstance(obj, dict):
            self.bad('SHAPE', where, 'expected an object, got %s' % type(obj).__name__)
            return False
        ok = True
        for k in obj:
            if k not in required and k not in optional:
                self.bad('SHAPE', where, 'unknown key %r' % k)
                ok = False
        for k in required:
            if k not in obj:
                self.bad('SHAPE', where, 'missing key %r' % k)
                ok = False
        return ok

    def text(self, v, where, painted=True):
        if not isinstance(v, str):
            self.bad('R1', where, 'text must be a plain string, got %s' % type(v).__name__)
            return False
        bad = bad_text_chars(v)
        if bad:
            self.bad('G1', where, 'text contains control or non-characters: %s' % ', '.join(bad[:5]))
            return False
        if painted:
            col = colour_glyphs(v)
            if col:
                self.bad('G12', where, 'text contains characters painted with a colour font (emoji): %s' % ', '.join(col[:5]))
                return False
        return True

    def nonblank(self, v, where, what, name=True):
        if self.text(v, where):
            if is_blank(v):
                self.bad('R2', where, '%s is blank' % what)
            elif name:
                self.tidy(v, where, what)

    def tidy(self, v, where, what):
        """Gap G11: a string a browser turns into an accessible name must
        already be in the form the browser would reduce it to: no white space
        at either end, and no white space but single spaces inside."""
        if not is_tidy(v):
            self.bad('G11', where, '%s has white space at an end, a run of spaces, or a tab or line break' % what)

    def lang(self, v, where):
        if not isinstance(v, str) or not LANG_RE.fullmatch(v):
            self.bad('R6', where, 'lang %r does not match the language pattern' % (v,))

    def boolean(self, v, where):
        if v is not True and v is not False:
            self.bad('SHAPE', where, 'expected true or false')

    def is_list(self, v, where):
        if not isinstance(v, list):
            self.bad('SHAPE', where, 'expected a list, got %s' % type(v).__name__)
            return False
        return True

    def path(self, v, where):
        if not isinstance(v, str) or not PATH_RE.fullmatch(v):
            self.bad('R11', where, 'path %r must start with / and use only a-z 0-9 - _ . /' % (v,))
            return False
        if '..' in v:
            self.bad('R11', where, 'path %r contains ..' % v)
            return False
        segs = v.split('/')[1:]
        if segs and segs[-1] == '':
            segs = segs[:-1]
        if any(s in ('', '.') for s in segs):
            self.bad('G2', where, 'path %r has an empty or dot segment' % v)
            return False
        return True

    # ---- href -----------------------------------------------------------
    def href(self, v, where, ctx):
        """ctx: dict with 'anchors' (set, this page) and 'site_anchors'
        (page file -> set of anchors)."""
        if not isinstance(v, str):
            self.bad('R5', where, 'href must be a string')
            return
        if any(ord(c) <= 0x20 or 0x7F <= ord(c) <= 0x9F or c == '\\' for c in v) or bad_text_chars(v):
            self.bad('R5', where, 'href %r contains whitespace, a control character or a backslash' % v)
            return
        if any(unicodedata.category(c) in ('Zs', 'Zl', 'Zp', 'Cf', 'Cs', 'Co', 'Cn') for c in v):
            self.bad('R5', where, 'href %r contains a space-like, invisible or unassigned character' % v)
            return
        for scheme in ('https://', 'http://'):
            if v.startswith(scheme):
                host = v[len(scheme):]
                if not host or host[0] in '/?#@:':
                    self.bad('R5', where, 'href %r has no host' % v)
                return
        for scheme in ('mailto:', 'tel:'):
            if v.startswith(scheme):
                if len(v) == len(scheme):
                    self.bad('R5', where, 'href %r is empty after the scheme' % v)
                return
        if v.startswith('#'):
            a = v[1:]
            if not ANCHOR_RE.fullmatch(a) or a.startswith('x-'):
                self.bad('R4', where, 'href %r is not a reference to an author anchor' % v)
            elif a not in ctx['anchors']:
                self.bad('R5', where, 'href %r: no such anchor on this page' % v)
            return
        if v.startswith('/'):
            if v.startswith('//'):
                self.bad('R5', where, 'href %r is not a site path (it names another host)' % v)
                return
            path, _, frag = v.partition('#')
            if '#' in v:
                # Gap G3: a fragment on a site path is a reference to an id.
                if not ANCHOR_RE.fullmatch(frag) or frag.startswith('x-'):
                    self.bad('R4', where, 'href %r: fragment is not an author anchor' % v)
                    return
                tf = page_file(path.partition('?')[0])
                if tf in ctx['site_anchors'] and frag not in ctx['site_anchors'][tf]:
                    self.bad('R5', where, 'href %r: no such anchor on that page' % v)
            return
        self.bad('R5', where, 'href %r is not https, http, mailto, tel, a site path or #anchor' % v)

    # ---- images ---------------------------------------------------------
    def image(self, im, where, ctx):
        if not isinstance(im, dict):
            self.bad('SHAPE', where, 'image must be an object')
            return
        has_alt, has_dec = 'alt' in im, 'decorative' in im
        if has_alt and has_dec:
            self.bad('R3', where, 'image has both alt and decorative')
        elif not has_alt and not has_dec:
            self.bad('R3', where, 'image has neither alt nor decorative')
        self.keys(im, where, ('src', 'width', 'height'), ('alt', 'decorative'))
        if has_alt:
            if self.text(im['alt'], where + '.alt', painted=False):
                if is_blank(im['alt']):
                    self.bad('R3', where + '.alt', 'alt is blank')
                else:
                    self.tidy(im['alt'], where + '.alt', 'alt')
        if has_dec and im['decorative'] is not True:
            self.bad('R3', where + '.decorative', 'decorative must be true')
        if 'src' in im:
            if self.path(im['src'], where + '.src'):
                if not im['src'].endswith(IMAGE_EXTS):
                    self.bad('G4', where + '.src', 'image path must end in one of %s' % ' '.join(IMAGE_EXTS))
                else:
                    ctx['images'].append((im['src'], where))
        for k in ('width', 'height'):
            if k in im:
                v = im[k]
                if type(v) is not int or v < 1 or v > MAX_IMAGE_SIDE:
                    self.bad('G9' if type(v) is int else 'SHAPE', where + '.' + k,
                             '%s must be a whole number from 1 to %d' % (k, MAX_IMAGE_SIDE))

    # ---- inline ---------------------------------------------------------
    def inlines(self, lst, where, ctx, depth=1, in_link=False):
        if not self.is_list(lst, where):
            return
        for i, x in enumerate(lst):
            self.inline(x, '%s[%d]' % (where, i), ctx, depth, in_link)

    def inline(self, x, where, ctx, depth, in_link):
        if isinstance(x, str):
            self.text(x, where)
            return
        if not isinstance(x, dict):
            self.bad('SHAPE', where, 'inline must be text or an object')
            return
        if depth > MAX_INLINE_DEPTH:
            self.bad('G6', where, 'inline content nests more than %d deep' % MAX_INLINE_DEPTH)
            return
        if 't' in x:
            if self.keys(x, where, ('t', 'lang')):
                self.text(x['t'], where + '.t')
                self.lang(x['lang'], where + '.lang')
        elif 'em' in x:
            if self.keys(x, where, ('em',)):
                self.inlines(x['em'], where + '.em', ctx, depth + 1, in_link)
        elif 'strong' in x:
            if self.keys(x, where, ('strong',)):
                self.inlines(x['strong'], where + '.strong', ctx, depth + 1, in_link)
        elif 'code' in x:
            if self.keys(x, where, ('code',)):
                self.text(x['code'], where + '.code')
        elif 'br' in x:
            if self.keys(x, where, ('br',)) and x['br'] is not True:
                self.bad('SHAPE', where, 'br must be true')
        elif 'link' in x:
            if not self.keys(x, where, ('link', 'href'), ('image',)):
                return
            if in_link:
                self.bad('G5', where, 'a link inside a link')
            self.inlines(x['link'], where + '.link', ctx, depth + 1, True)
            self.href(x['href'], where + '.href', ctx)
            if 'image' in x:
                self.image(x['image'], where + '.image', ctx)
            name = inline_text(x['link'])
            im = x.get('image')
            if isinstance(im, dict) and isinstance(im.get('alt'), str):
                name += im['alt']
            if is_blank(name):
                self.bad('R2', where, 'link has a blank name')
            elif not is_tidy(inline_text(x['link'], names_only=False)) or link_has_edge_break(x['link']):
                self.bad('G11', where, 'link text has white space at an end, a run of spaces, a tab or line '
                                       'break, or a br at an end')
        else:
            self.bad('SHAPE', where, 'unknown inline %s' % sorted(x))

    # ---- blocks ---------------------------------------------------------
    def blocks(self, lst, where, ctx, depth=1):
        if not self.is_list(lst, where):
            return
        for i, b in enumerate(lst):
            self.block(b, '%s[%d]' % (where, i), ctx, depth)

    def block(self, b, where, ctx, depth):
        if not isinstance(b, dict):
            self.bad('SHAPE', where, 'block must be an object')
            return
        if depth > MAX_BLOCK_DEPTH:
            self.bad('R10', where, 'blocks nest more than %d deep' % MAX_BLOCK_DEPTH)
            return
        if 'h' in b:
            if not self.keys(b, where, ('h', 'content'), ('anchor',)):
                return
            if type(b['h']) is not int or b['h'] not in (2, 3, 4):
                self.bad('SHAPE', where + '.h', 'heading level must be 2, 3 or 4')
            self.inlines(b['content'], where + '.content', ctx)
            if is_blank(inline_text(b['content'])):
                self.bad('R2', where, 'heading is blank')
            if 'anchor' in b:
                a = b['anchor']
                if not isinstance(a, str) or not ANCHOR_RE.fullmatch(a):
                    self.bad('R4', where + '.anchor', 'anchor %r does not match ^[a-z][a-z0-9-]*$' % (a,))
                elif a.startswith('x-'):
                    self.bad('R4', where + '.anchor', 'anchor %r starts with x-' % a)
                elif a in ctx['seen_anchors']:
                    self.bad('R4', where + '.anchor', 'anchor %r is used twice on this page' % a)
                else:
                    ctx['seen_anchors'].add(a)
        elif 'p' in b:
            if self.keys(b, where, ('p',)):
                self.inlines(b['p'], where + '.p', ctx)
        elif 'list' in b:
            if not self.keys(b, where, ('list', 'ordered')):
                return
            self.boolean(b['ordered'], where + '.ordered')
            if self.is_list(b['list'], where + '.list'):
                for i, item in enumerate(b['list']):
                    self.blocks(item, '%s.list[%d]' % (where, i), ctx, depth + 1)
        elif 'quote' in b:
            if self.keys(b, where, ('quote',)):
                self.blocks(b['quote'], where + '.quote', ctx, depth + 1)
        elif 'code' in b:
            if self.keys(b, where, ('code',)):
                self.text(b['code'], where + '.code')
        elif 'rule' in b:
            if self.keys(b, where, ('rule',)) and b['rule'] is not True:
                self.bad('SHAPE', where, 'rule must be true')
        elif 'image' in b:
            if self.keys(b, where, ('image',)):
                self.image(b['image'], where + '.image', ctx)
        elif 'figure' in b:
            if self.keys(b, where, ('figure', 'caption')):
                self.image(b['figure'], where + '.figure', ctx)
                self.inlines(b['caption'], where + '.caption', ctx)
        elif 'table' in b:
            if not self.keys(b, where, ('table',)):
                return
            t = b['table']
            if not self.keys(t, where + '.table', ('head', 'rows'), ('caption',)):
                return
            if 'caption' in t:
                self.inlines(t['caption'], where + '.table.caption', ctx)
            if self.is_list(t['head'], where + '.table.head'):
                for i, cell in enumerate(t['head']):
                    self.inlines(cell, '%s.table.head[%d]' % (where, i), ctx)
            if self.is_list(t['rows'], where + '.table.rows'):
                for i, row in enumerate(t['rows']):
                    if self.is_list(row, '%s.table.rows[%d]' % (where, i)):
                        for j, cell in enumerate(row):
                            self.inlines(cell, '%s.table.rows[%d][%d]' % (where, i, j), ctx)
        elif 'card' in b:
            if self.keys(b, where, ('card',)):
                self.blocks(b['card'], where + '.card', ctx, depth + 1)
        elif 'form' in b:
            if self.keys(b, where, ('form',)):
                self.form(b['form'], where + '.form', ctx)
        else:
            self.bad('SHAPE', where, 'unknown block %s' % sorted(b))

    def form(self, f, where, ctx):
        if not self.keys(f, where, ('action', 'method', 'fields', 'submit')):
            return
        self.href(f['action'], where + '.action', ctx)
        if f['method'] not in ('get', 'post') or not isinstance(f['method'], str):
            self.bad('SHAPE', where + '.method', 'method must be "get" or "post"')
        self.nonblank(f['submit'], where + '.submit', 'submit text')
        if not self.is_list(f['fields'], where + '.fields'):
            return
        names = set()
        for i, fld in enumerate(f['fields']):
            w = '%s.fields[%d]' % (where, i)
            if not isinstance(fld, dict):
                self.bad('SHAPE', w, 'field must be an object')
                continue
            kind = fld.get('kind')
            if kind == 'radio':
                if not self.keys(fld, w, ('kind', 'label', 'name', 'options')):
                    continue
                if self.is_list(fld['options'], w + '.options'):
                    if not fld['options']:
                        self.bad('G7', w + '.options', 'a radio field needs at least one option')
                    for j, o in enumerate(fld['options']):
                        self.nonblank(o, '%s.options[%d]' % (w, j), 'radio option')
            elif isinstance(kind, str) and kind in ('text', 'email', 'tel', 'url', 'textarea', 'checkbox'):
                if not self.keys(fld, w, ('kind', 'label', 'name'), ('required',)):
                    continue
                if 'required' in fld:
                    self.boolean(fld['required'], w + '.required')
            else:
                self.bad('R8', w + '.kind', 'field kind %r is not one of the listed kinds' % (kind,))
                continue
            self.nonblank(fld['label'], w + '.label', 'field label')
            n = fld['name']
            if not isinstance(n, str) or not NAME_RE.fullmatch(n):
                self.bad('R9', w + '.name', 'field name %r does not match ^[a-z][a-z0-9_-]*$' % (n,))
            elif n in names:
                self.bad('G8', w + '.name', 'field name %r is used twice in this form' % n)
            else:
                names.add(n)

    # ---- site -----------------------------------------------------------
    def site(self, s):
        if not self.keys(s, 'site', ('name', 'lang', 'nav', 'footer', 'pages'), ('mark',)):
            return
        self.nonblank(s['name'], 'site.name', 'site name')      # gap G10
        self.lang(s['lang'], 'site.lang')
        if not (self.is_list(s['nav'], 'site.nav') and self.is_list(s['footer'], 'site.footer')
                and self.is_list(s['pages'], 'site.pages')):
            return
        pages = s['pages']
        # First pass: page shapes, paths and each page's anchors.
        files = {}
        site_anchors = {}
        shaped = []
        for i, p in enumerate(pages):
            w = 'site.pages[%d]' % i
            if not self.keys(p, w, ('path', 'title', 'blocks'), ('lang', 'description', 'footer')):
                shaped.append(None)
                continue
            shaped.append(p)
            if self.path(p['path'], w + '.path'):
                f = page_file(p['path'])
                if f in files:
                    self.bad('G2', w + '.path', 'path %r is the same page as %s' % (p['path'], files[f]))
                files[f] = w
                site_anchors[f] = collect_anchors(p.get('blocks')) | collect_anchors(
                    p['footer'] if 'footer' in p else s['footer'])
        all_images = []
        nav_ok = True
        for i, n in enumerate(s['nav']):
            w = 'site.nav[%d]' % i
            if not self.keys(n, w, ('text', 'href')):
                nav_ok = False
                continue
            self.nonblank(n['text'], w + '.text', 'nav item')
        if 'mark' in s:
            ctx = {'anchors': set(), 'site_anchors': site_anchors, 'images': all_images, 'seen_anchors': set()}
            self.image(s['mark'], 'site.mark', ctx)
        if not pages:
            # The site footer and nav are otherwise checked in the context of each page.
            ctx = {'anchors': set(), 'site_anchors': site_anchors, 'images': all_images, 'seen_anchors': set()}
            self.blocks(s['footer'], 'site.footer', ctx)
            if nav_ok:
                for i, n in enumerate(s['nav']):
                    self.href(n['href'], 'site.nav[%d].href' % i, ctx)
        for i, p in enumerate(shaped):
            if p is None:
                continue
            w = 'site.pages[%d]' % i
            self.nonblank(p['title'], w + '.title', 'page title', name=False)
            if 'lang' in p:
                self.lang(p['lang'], w + '.lang')
            if 'description' in p:
                self.text(p['description'], w + '.description', painted=False)
            own_footer = 'footer' in p
            footer = p['footer'] if own_footer else s['footer']
            anchors = collect_anchors(p['blocks']) | collect_anchors(footer)
            ctx = {'anchors': anchors, 'site_anchors': site_anchors, 'images': all_images, 'seen_anchors': set()}
            self.blocks(p['blocks'], w + '.blocks', ctx)
            self.blocks(footer, (w + '.footer') if own_footer else ('site.footer (on %s)' % w), ctx)
            if nav_ok:
                for j, n in enumerate(s['nav']):
                    self.href(n['href'], 'site.nav[%d].href (on %s)' % (j, w), ctx)
        # Output files must not collide (gaps G2, G4).
        outs = dict(files)
        for src, where in all_images:
            f = src.lstrip('/')
            if f in files:
                self.bad('G4', where, 'image path %r is also a page' % src)
            outs.setdefault(f, where)
        for r in RESERVED_FILES:
            if r in outs:
                self.bad('G4', outs[r], 'path collides with the compiler\'s own file %r' % r)
            outs.setdefault(r, 'compiler')
        names = sorted(outs)
        for a in names:
            parts = a.split('/')
            for k in range(1, len(parts)):
                prefix = '/'.join(parts[:k])
                if prefix in outs:
                    self.bad('G2', outs[a], 'output %r lies inside another output %r' % (a, prefix))
        # De-duplicate messages for the site footer and nav, which are checked once per page.
        seen, uniq = set(), []
        for pr in self.problems:
            key = (pr.rule, re.sub(r' \(on site\.pages\[\d+\]\)', '', pr.where), pr.message)
            if key not in seen or '(on ' not in pr.where:
                uniq.append(pr)
            seen.add(key)
        self.problems = uniq


def link_has_edge_break(lst):
    """True if an inline list starts or ends with a br (at any depth)."""
    def edge(l, last):
        if not isinstance(l, list) or not l:
            return False
        x = l[-1] if last else l[0]
        if isinstance(x, dict):
            if 'br' in x:
                return True
            for k in ('em', 'strong'):
                if k in x:
                    return edge(x[k], last)
        return False
    return edge(lst, False) or edge(lst, True)


def inline_text(lst, names_only=True):
    """The text content of an inline list (what a browser would use as the
    content of a name), tolerant of wrong shapes. With names_only=False a br
    counts as a space, so that white space on either side of it is seen."""
    out = []
    if not isinstance(lst, list):
        return ''
    for x in lst:
        if isinstance(x, str):
            out.append(x)
        elif isinstance(x, dict):
            if 'br' in x and not names_only:
                out.append(' ')
            if isinstance(x.get('t'), str):
                out.append(x['t'])
            elif isinstance(x.get('code'), str):
                out.append(x['code'])
            for k in ('em', 'strong', 'link'):
                if k in x:
                    out.append(inline_text(x[k], names_only))
            if 'link' in x and isinstance(x.get('image'), dict) and isinstance(x['image'].get('alt'), str):
                out.append(x['image']['alt'])
    return ''.join(out)


def collect_anchors(blocks, depth=0):
    """Every anchor string under a block list, tolerant of wrong shapes."""
    found = set()
    if not isinstance(blocks, list) or depth > MAX_BLOCK_DEPTH + 1:
        return found
    for b in blocks:
        if not isinstance(b, dict):
            continue
        if 'h' in b and isinstance(b.get('anchor'), str):
            found.add(b['anchor'])
        for k in ('quote', 'card'):
            if k in b:
                found |= collect_anchors(b[k], depth + 1)
        if isinstance(b.get('list'), list):
            for item in b['list']:
                found |= collect_anchors(item, depth + 1)
    return found


def check_site(site):
    """Return the list of problems; empty means the site is accepted."""
    c = Checker()
    try:
        c.site(site)
    except RecursionError:
        c.bad('R10', 'site', 'nesting too deep to check')
    return c.problems


def _no_dupes(pairs):
    d = {}
    for k, v in pairs:
        if k in d:
            raise ValueError('duplicate key %r in an object' % k)
        d[k] = v
    return d


def _no_constants(name):
    raise ValueError('%s is not allowed' % name)


def parse_site(data):
    """Strict JSON: UTF-8, no duplicate keys, no NaN or Infinity, no floats."""
    if isinstance(data, bytes):
        data = data.decode('utf-8')

    def no_float(s):
        raise ValueError('number %s is not a whole number' % s)
    return json.loads(data, object_pairs_hook=_no_dupes, parse_constant=_no_constants, parse_float=no_float)


def load_site(path):
    """Return (site or None, problems)."""
    try:
        with open(path, 'rb') as f:
            site = parse_site(f.read())
    except (ValueError, RecursionError, OSError) as e:
        return None, [Problem('SHAPE', 'file', 'not a readable strict JSON file: %s' % e)]
    return site, check_site(site)


def main(argv):
    if len(argv) != 2:
        print('usage: python3 -I check.py site.json', file=sys.stderr)
        return 2
    site, problems = load_site(argv[1])
    if problems:
        for p in problems:
            print(p)
        print('REJECTED: %d problem(s)' % len(problems))
        return 1
    print('ACCEPTED: %d page(s)' % len(site['pages']))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
