#!/usr/bin/env python3
"""Turn a site JSON file (LANGUAGE.md) into a Lean file that defines the same
site as a `Wcag.Built.Site` and evaluates `Wcag.Built.ok` on it.

    python3 -I json2lean.py site.json out.lean [--models]

Exit 0: out.lean written; a line `PY_FP <hash> <count>` is printed. Running the
Lean file prints `LEAN_OK true|false` and `LEAN_FP <hash> <count>`; the two FP
lines must be equal, or the converter (or Lean's reading of a string literal)
has changed the site.
Exit 3: the file holds something the Lean types cannot express. Nothing is
written; one line `INEXPRESSIBLE <where>: <why>` is printed. The converter
never guesses.

It shares no code with check.py. It does not check any rule of the language:
it only maps each JSON field to the Lean field of the same meaning.

How each JSON shape maps (Built.lean section 1, LEAN-NOTES.md "Narrowed"):
  image      {src, alt?, decorative?, width, height} -> Image; alt absent = none;
             decorative absent = false; decorative true/false = that Bool.
  inline     string -> .text; {t,lang} -> .span; {em} {strong} {code} -> same;
             {br:true} -> .br; {link,href,image?} -> .link.
  block      {h,content,anchor?} -> .h; {p}; {list,ordered}; {quote}; {code};
             {rule:true}; {image}; {figure,caption}; {table:{caption?,head,rows}};
             {card}; {form:{action,method,fields,submit}}.
  field      kind radio -> .radio label name options; the six other kinds ->
             .input kind label name required (required absent = false).
  page/site  field for field; an absent optional key is `none`.
Inexpressible (recorded, not guessed): any unknown or missing key, any value of
the wrong JSON type, `null`, a negative or fractional number, `br`/`rule` that
is not `true`, a `method` or `kind` outside the lists, a lone surrogate in a
string, a duplicate key, a file that is not UTF-8 JSON.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
KINDS = ('text', 'email', 'tel', 'url', 'textarea', 'checkbox')
HOIST = 1200        # an expression longer than this becomes its own `def`


class Inexpressible(Exception):
    def __init__(self, where, why):
        Exception.__init__(self, '%s: %s' % (where, why))


# ---------------------------------------------------------------- reading
def read_json(path):
    try:
        with open(path, 'rb') as f:
            data = f.read()
    except OSError as e:
        raise Inexpressible('file', 'cannot be read: %s' % e)
    try:
        text = data.decode('utf-8')
    except UnicodeDecodeError as e:
        raise Inexpressible('file', 'not UTF-8: %s' % e)

    def pairs(ps):
        d = {}
        for k, v in ps:
            if k in d:
                raise Inexpressible('file', 'duplicate key %r in an object' % k)
            d[k] = v
        return d

    def const(name):
        raise Inexpressible('file', '%s is not a JSON value the types hold' % name)

    try:
        return json.loads(text, object_pairs_hook=pairs, parse_constant=const)
    except Inexpressible:
        raise
    except (ValueError, RecursionError) as e:
        raise Inexpressible('file', 'not JSON: %s' % e)


# ---------------------------------------------------------------- Lean text
def lean_str(s, where):
    """A Lean string literal for s. Printable ASCII is written as itself,
    `"` and `\\` are escaped, every other character up to U+FFFF is written
    \\uXXXX, and characters above U+FFFF are written raw (Lean has no longer
    escape). A surrogate has no Lean Char."""
    out = ['"']
    for ch in s:
        o = ord(ch)
        if 0xD800 <= o <= 0xDFFF:
            raise Inexpressible(where, 'string holds a lone surrogate U+%04X; Lean strings cannot' % o)
        if ch == '"':
            out.append('\\"')
        elif ch == '\\':
            out.append('\\\\')
        elif 0x20 <= o <= 0x7E:
            out.append(ch)
        elif o <= 0xFFFF:
            out.append('\\u%04X' % o)
        else:
            out.append(ch)
    out.append('"')
    return ''.join(out)


class Conv:
    def __init__(self):
        self.defs = []       # (name, type, expr)
        self.n = 0
        self.enc = []        # the number encoding, built from the JSON

    # -- helpers --
    def hoist(self, typ, expr):
        if len(expr) <= HOIST:
            return expr
        self.n += 1
        name = 'd%d' % self.n
        self.defs.append((name, typ, expr))
        return name

    def obj(self, v, where, required, optional=()):
        if not isinstance(v, dict):
            raise Inexpressible(where, 'expected an object, got %s' % type(v).__name__)
        for k in v:
            if k not in required and k not in optional:
                raise Inexpressible(where, 'unknown key %r: the Lean type has no such field' % k)
        for k in required:
            if k not in v:
                raise Inexpressible(where, 'missing key %r: the Lean field is not optional' % k)

    def lst(self, v, where):
        if not isinstance(v, list):
            raise Inexpressible(where, 'expected a list, got %s' % type(v).__name__)
        return v

    def s(self, v, where):
        if not isinstance(v, str):
            raise Inexpressible(where, 'expected a string, got %s' % type(v).__name__)
        lit = lean_str(v, where)
        self.enc.append(len(v))
        self.enc.extend(ord(c) for c in v)
        return lit

    def nat(self, v, where):
        if type(v) is not int or v < 0:
            raise Inexpressible(where, 'expected a natural number, got %r' % (v,))
        self.enc.append(v)
        return str(v)

    def boolean(self, v, where):
        if v is not True and v is not False:
            raise Inexpressible(where, 'expected true or false, got %r' % (v,))
        self.enc.append(1 if v else 0)
        return 'true' if v else 'false'

    def opt(self, d, key, f, where):
        if key in d:
            self.enc.append(1)
            return '(some %s)' % f(d[key], where + '.' + key)
        self.enc.append(0)
        return 'none'

    def many(self, items, f, where):
        """Encode a list the way the Lean side does: 1 before each element, 0 at the end."""
        out = []
        for i, x in enumerate(items):
            self.enc.append(1)
            out.append(f(x, '%s[%d]' % (where, i)))
        self.enc.append(0)
        return out

    # -- the language --
    def image(self, im, where):
        self.obj(im, where, ('src', 'width', 'height'), ('alt', 'decorative'))
        src = self.s(im['src'], where + '.src')
        alt = self.opt(im, 'alt', self.s, where)
        dec = self.boolean(im['decorative'], where + '.decorative') if 'decorative' in im else self.boolean(False, where)
        w = self.nat(im['width'], where + '.width')
        h = self.nat(im['height'], where + '.height')
        return '({ src := %s, alt := %s, decorative := %s, width := %s, height := %s } : Image)' % (src, alt, dec, w, h)

    def inlines(self, lst, where):
        parts = self.many(self.lst(lst, where), self.inline, where)
        return self.hoist('Inlines', '(mkI [%s])' % ', '.join(parts))

    def inline(self, x, where):
        if isinstance(x, str):
            self.enc.append(1)
            return self.hoist('Inline', '(Inline.text (s := %s))' % self.s(x, where))
        if not isinstance(x, dict):
            raise Inexpressible(where, 'an inline is a string or an object, got %s' % type(x).__name__)
        if 't' in x:
            self.obj(x, where, ('t', 'lang'))
            self.enc.append(2)
            e = '(Inline.span (s := %s) (lang := %s))' % (self.s(x['t'], where + '.t'), self.s(x['lang'], where + '.lang'))
        elif 'em' in x:
            self.obj(x, where, ('em',))
            self.enc.append(3)
            e = '(Inline.em (xs := %s))' % self.inlines(x['em'], where + '.em')
        elif 'strong' in x:
            self.obj(x, where, ('strong',))
            self.enc.append(4)
            e = '(Inline.strong (xs := %s))' % self.inlines(x['strong'], where + '.strong')
        elif 'code' in x:
            self.obj(x, where, ('code',))
            self.enc.append(5)
            e = '(Inline.code (s := %s))' % self.s(x['code'], where + '.code')
        elif 'br' in x:
            self.obj(x, where, ('br',))
            if x['br'] is not True:
                raise Inexpressible(where, 'br is %r; Lean has only the line break itself' % (x['br'],))
            self.enc.append(6)
            e = 'Inline.br'
        elif 'link' in x:
            self.obj(x, where, ('link', 'href'), ('image',))
            self.enc.append(7)
            xs = self.inlines(x['link'], where + '.link')
            href = self.s(x['href'], where + '.href')
            img = self.opt(x, 'image', self.image, where)
            e = '(Inline.link (xs := %s) (href := %s) (image := %s))' % (xs, href, img)
        else:
            raise Inexpressible(where, 'unknown inline with keys %s' % sorted(x))
        return self.hoist('Inline', e)

    def blocks(self, lst, where):
        parts = self.many(self.lst(lst, where), self.block, where)
        return self.hoist('Blocks', '(mkB [%s])' % ', '.join(parts))

    def field(self, f, where):
        if not isinstance(f, dict):
            raise Inexpressible(where, 'a field is an object')
        kind = f.get('kind')
        if isinstance(kind, str) and kind == 'radio':
            self.obj(f, where, ('kind', 'label', 'name', 'options'))
            self.enc.append(2)
            label = self.s(f['label'], where + '.label')
            name = self.s(f['name'], where + '.name')
            opts = self.many(self.lst(f['options'], where + '.options'), self.s, where + '.options')
            return '(Field.radio (label := %s) (name := %s) (options := [%s]))' % (label, name, ', '.join(opts))
        if isinstance(kind, str) and kind in KINDS:
            self.obj(f, where, ('kind', 'label', 'name'), ('required',))
            self.enc.append(1)
            self.enc.append(KINDS.index(kind) + 1)
            label = self.s(f['label'], where + '.label')
            name = self.s(f['name'], where + '.name')
            req = self.boolean(f['required'], where + '.required') if 'required' in f else self.boolean(False, where)
            return '(Field.input (kind := InputKind.%s) (label := %s) (name := %s) (required := %s))' % (
                kind, label, name, req)
        raise Inexpressible(where + '.kind', 'field kind %r is not one the Lean type has' % (kind,))

    def form(self, f, where):
        self.obj(f, where, ('action', 'method', 'fields', 'submit'))
        action = self.s(f['action'], where + '.action')
        m = f['method']
        if not isinstance(m, str) or m not in ('get', 'post'):
            raise Inexpressible(where + '.method', 'method %r is not get or post' % (m,))
        self.enc.append(1 if m == 'get' else 2)
        fields = self.many(self.lst(f['fields'], where + '.fields'), self.field, where + '.fields')
        submit = self.s(f['submit'], where + '.submit')
        return '({ action := %s, method := Method.%s, fields := [%s], submit := %s } : Form)' % (
            action, m, ', '.join(fields), submit)

    def table(self, t, where):
        self.obj(t, where, ('head', 'rows'), ('caption',))
        cap = self.opt(t, 'caption', self.inlines, where)
        head = self.many(self.lst(t['head'], where + '.head'), self.inlines, where + '.head')

        def row(r, w):
            return '[%s]' % ', '.join(self.many(self.lst(r, w), self.inlines, w))
        rows = self.many(self.lst(t['rows'], where + '.rows'), row, where + '.rows')
        return '({ caption := %s, head := [%s], rows := [%s] } : Table)' % (cap, ', '.join(head), ', '.join(rows))

    def block(self, b, where):
        if not isinstance(b, dict):
            raise Inexpressible(where, 'a block is an object, got %s' % type(b).__name__)
        if 'h' in b:
            self.obj(b, where, ('h', 'content'), ('anchor',))
            self.enc.append(1)
            level = self.nat(b['h'], where + '.h')
            content = self.inlines(b['content'], where + '.content')
            anchor = self.opt(b, 'anchor', self.s, where)
            e = '(Block.h (level := %s) (content := %s) (anchor := %s))' % (level, content, anchor)
        elif 'p' in b:
            self.obj(b, where, ('p',))
            self.enc.append(2)
            e = '(Block.p (content := %s))' % self.inlines(b['p'], where + '.p')
        elif 'list' in b:
            self.obj(b, where, ('list', 'ordered'))
            self.enc.append(3)
            items = self.many(self.lst(b['list'], where + '.list'), self.blocks, where + '.list')
            ordered = self.boolean(b['ordered'], where + '.ordered')
            e = '(Block.list (items := mkBL [%s]) (ordered := %s))' % (', '.join(items), ordered)
        elif 'quote' in b:
            self.obj(b, where, ('quote',))
            self.enc.append(4)
            e = '(Block.quote (bs := %s))' % self.blocks(b['quote'], where + '.quote')
        elif 'code' in b:
            self.obj(b, where, ('code',))
            self.enc.append(5)
            e = '(Block.code (s := %s))' % self.s(b['code'], where + '.code')
        elif 'rule' in b:
            self.obj(b, where, ('rule',))
            if b['rule'] is not True:
                raise Inexpressible(where, 'rule is %r; Lean has only the rule itself' % (b['rule'],))
            self.enc.append(6)
            e = 'Block.rule'
        elif 'image' in b:
            self.obj(b, where, ('image',))
            self.enc.append(7)
            e = '(Block.image (img := %s))' % self.image(b['image'], where + '.image')
        elif 'figure' in b:
            self.obj(b, where, ('figure', 'caption'))
            self.enc.append(8)
            img = self.image(b['figure'], where + '.figure')
            e = '(Block.figure (img := %s) (caption := %s))' % (img, self.inlines(b['caption'], where + '.caption'))
        elif 'table' in b:
            self.obj(b, where, ('table',))
            self.enc.append(9)
            e = '(Block.table (t := %s))' % self.table(b['table'], where + '.table')
        elif 'card' in b:
            self.obj(b, where, ('card',))
            self.enc.append(10)
            e = '(Block.card (bs := %s))' % self.blocks(b['card'], where + '.card')
        elif 'form' in b:
            self.obj(b, where, ('form',))
            self.enc.append(11)
            e = '(Block.form (f := %s))' % self.form(b['form'], where + '.form')
        else:
            raise Inexpressible(where, 'unknown block with keys %s' % sorted(b))
        return self.hoist('Block', e)

    def nav(self, n, where):
        self.obj(n, where, ('text', 'href'))
        return '({ text := %s, href := %s } : NavItem)' % (self.s(n['text'], where + '.text'), self.s(n['href'], where + '.href'))

    def page(self, p, where):
        self.obj(p, where, ('path', 'title', 'blocks'), ('lang', 'description', 'footer'))
        path = self.s(p['path'], where + '.path')
        title = self.s(p['title'], where + '.title')
        lang = self.opt(p, 'lang', self.s, where)
        desc = self.opt(p, 'description', self.s, where)
        blocks = self.blocks(p['blocks'], where + '.blocks')
        footer = self.opt(p, 'footer', self.blocks, where)
        e = '({ path := %s, title := %s, lang := %s, description := %s, blocks := %s, footer := %s } : Page)' % (
            path, title, lang, desc, blocks, footer)
        self.n += 1
        name = 'page%d' % self.n
        self.defs.append((name, 'Page', e))
        return name

    def site(self, s):
        self.obj(s, 'site', ('name', 'lang', 'nav', 'footer', 'pages'), ('mark',))
        name = self.s(s['name'], 'site.name')
        lang = self.s(s['lang'], 'site.lang')
        mark = self.opt(s, 'mark', self.image, 'site')
        nav = self.many(self.lst(s['nav'], 'site.nav'), self.nav, 'site.nav')
        footer = self.blocks(s['footer'], 'site.footer')
        pages = self.many(self.lst(s['pages'], 'site.pages'), self.page, 'site.pages')
        e = '({ name := %s, lang := %s, mark := %s, nav := [%s], footer := %s, pages := [%s] } : Site)' % (
            name, lang, mark, ', '.join(nav), footer, ', '.join(pages))
        self.defs.append(('site', 'Site', e))


def fnv(nums):
    h = 14695981039346656037
    for n in nums:
        h = ((h ^ (n & 0xFFFFFFFFFFFFFFFF)) * 1099511628211) & 0xFFFFFFFFFFFFFFFF
    return h


def convert(path, models=False):
    """Return (lean_source, fingerprint, count). Raises Inexpressible."""
    obj = read_json(path)
    c = Conv()
    try:
        c.site(obj)
    except RecursionError:
        raise Inexpressible('site', 'nested too deeply for this converter to walk')
    with open(os.path.join(HERE, 'prelude.lean'), encoding='utf-8') as f:
        out = [f.read()]
    out.append('namespace Cross.Gen\nopen Wcag Wcag.Built Cross\n')
    for name, typ, expr in c.defs:
        out.append('def %s : %s := %s\n' % (name, typ, expr))
    out.append('#eval Cross.report site\n')
    if models:
        out.append('#eval Cross.dumpModels site\n')
    out.append('end Cross.Gen\n')
    return ''.join(out), fnv(c.enc), len(c.enc)


def main(argv):
    args = [a for a in argv[1:] if not a.startswith('--')]
    if len(args) != 2:
        print('usage: python3 -I json2lean.py site.json out.lean [--models]', file=sys.stderr)
        return 2
    try:
        src, fp, count = convert(args[0], '--models' in argv)
    except Inexpressible as e:
        print('INEXPRESSIBLE %s' % e)
        return 3
    with open(args[1], 'w', encoding='utf-8', newline='\n') as f:
        f.write(src)
    print('PY_FP %d %d' % (fp, count))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
