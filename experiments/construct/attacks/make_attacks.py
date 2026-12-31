#!/usr/bin/env python3
"""Writes the site.json (and assets) of each attack folder. Re-runnable."""
import json, os, struct, zlib
HERE = os.path.dirname(os.path.abspath(__file__))

def png(path, w, h, rgb):
    raw = b''.join(b'\x00' + bytes(rgb) * w for _ in range(h))
    def chunk(t, d):
        return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'wb') as f:
        f.write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0))
                + chunk(b'IDAT', zlib.compress(raw)) + chunk(b'IEND', b''))

def write(name, site, files=None):
    d = os.path.join(HERE, name)
    os.makedirs(os.path.join(d, 'assets'), exist_ok=True)
    with open(os.path.join(d, 'site.json'), 'w') as f:
        json.dump(site, f, ensure_ascii=True, indent=1)
    for rel, data in (files or {}).items():
        p = os.path.join(d, 'assets', rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, 'wb') as f:
            f.write(data if isinstance(data, bytes) else data.encode())

def base(name, pages, lang='en', footer=None, nav=None, **kw):
    s = {"name": name, "lang": lang, "nav": nav or [{"text": "Home", "href": "/"}],
         "footer": footer if footer is not None else [{"p": ["Footer text"]}], "pages": pages}
    s.update(kw)
    return s

Z = '\u200d'
# --- 1. ZWJ: text symbols joined by U+200D are shaped as an emoji sequence
chars = '©®‼⁉™ℹ↔⌨⏏▶☀☎☑☠☺♀♂♠♥♻⚠✂✈✉✏✔✖❄❤➡⤴⬅〰〽㊗㊙'
write('zwj-emoji', base('ZWJ', [
    {"path": "/", "title": "Joined symbols ⚠" + Z + "⚠", "blocks": [
        {"p": ["Plain (no joiner): " + ' '.join(chars)]},
        {"p": ["Joined pairs: " + ' '.join(c + Z + c for c in chars)]},
        {"p": ["Digits joined: 1" + Z + "2 3" + Z + "4 #" + Z + "* and a ", {"link": ["♥" + Z + "♥ link 1" + Z + "2"], "href": "https://example.com/"}]},
        {"card": [{"p": ["In a card: ☀" + Z + "☀ ☎" + Z + "☎ ⚠" + Z + "⚠ ❤" + Z + "❤"]}]},
        {"form": {"action": "/", "method": "get", "fields": [{"kind": "text", "label": "Name ❤" + Z + "❤", "name": "n"}], "submit": "Send ✔" + Z + "✔"}}]},
    {"path": "/single/", "title": "One pair per paragraph", "blocks":
        [{"p": [c + Z + c]} for c in '❄✉☀☑〰✔✖✂☠⌨'] + [{"card": [{"p": [c + Z + c]} for c in '❄✉☀〰✔✖']}]},
], footer=[{"p": ["Footer ❤" + Z + "❤ end"]}]))

# --- 2. alt text is exempt from the colour-glyph rule, but Chrome paints it when the file is not an image
write('alt-broken-image', base('Alt', [
    {"path": "/", "title": "Alt text that gets painted", "blocks": [
        {"image": {"src": "/img/notice.png", "alt": "🔥🔥🔥 Fire exit: the 🟥 red door, not the 🟩 green door ❄☀✉", "width": 640, "height": 60}},
        {"p": ["A link whose only content is that image: ", {"link": [], "href": "/", "image": {"src": "/img/notice.png", "alt": "🌕🌕🌕 ⚪⚪⚪ 🤍🤍🤍 home ⬛⬛⬛ ⚫⚫⚫", "width": 400, "height": 40}}]},
        {"card": [{"figure": {"src": "/img/notice.png", "alt": "⬜⬜⬜ 🏳🏳 ☁☁ white on a card ⬛🖤", "width": 500, "height": 40}, "caption": ["Caption"]}]}]},
]), {'img/notice.png': 'this file is not an image\n'})

# --- 3. stacked combining marks: exploration
marks = ['\u0307', '\u0300', '\u0302', '\u033f', '\u0305', '\u0308', '\u030a', '\u0346', '\u034a', '\u0489', '\u20dd', '\u0e49', '\u0f72', '\u0651', '\u093c', '\u0323', '\u0331', '\u0333', '\u0f39', '\u1ab0']
write('zalgo-explore', base('Zalgo', [
    {"path": "/", "title": "Stacks", "blocks": [{"p": ["U+%04X: " % ord(m) + ''.join('o' + m * n + ' ' for n in (1, 5, 20, 60)) + " end"]} for m in marks]},
]))

# --- 4. a table caption inside a card: the table paints the page colour, the caption lies outside the table box
write('caption-in-card', base('Caption', [
    {"path": "/", "title": "Caption in a card", "blocks": [
        {"card": [{"table": {"caption": ["Caption of a table in a card, with a ", {"link": ["link"], "href": "https://example.com/"}], "head": [["A"], ["B"]], "rows": [[["1"], ["2"]]]}}]}]},
]))

# --- 5. SVG images
svg = ('<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="640" height="120" viewBox="0 0 640 120">'
       '<style>text{font:28px sans-serif}</style>'
       '<script>document.documentElement.setAttribute("data-script-ran","yes");try{document.title="SCRIPT RAN on "+location.origin}catch(e){}</script>'
       '<text x="10" y="40" fill="#eeeeee">Opening hours have changed: closed Mondays</text>'
       '<text x="10" y="90" fill="#000000">Black text on a transparent image</text>'
       '<a xlink:href="https://example.com/" href="https://example.com/" tabindex="0"><text x="10" y="115" fill="#ff0000">a link inside the image</text></a>'
       '<foreignObject x="0" y="0" width="1" height="1"><input xmlns="http://www.w3.org/1999/xhtml" autofocus="autofocus"/></foreignObject>'
       '</svg>')
write('svg-image', base('SVG', [
    {"path": "/", "title": "An SVG file as an image", "blocks": [
        {"image": {"src": "/img/words.svg", "alt": "Opening hours have changed: closed Mondays", "width": 640, "height": 120}},
        {"p": [{"link": ["Open the picture on its own"], "href": "/img/words.svg"}]}]},
]), {'img/words.svg': svg})

# --- 6. language tags that fit the pattern
write('lang-tags', base('Lang', [
    {"path": "/", "title": "Undetermined", "lang": "und", "blocks": [{"p": ["This page says its language is und. ", {"t": "And this run says qq-zzzzzzzz.", "lang": "qq-zzzzzzzz"}, " ", {"t": "en-12-ab-00000000", "lang": "en-12-ab-00000000"}]},
        {"p": [{"t": "Zsye: ☀ ☎ ⚠ ❤ ✔ ♥ ©", "lang": "und-Zsye"}, " ", {"t": "ja: ☀ ☎ ⚠ ❤ ✔ ♥ 骨 直", "lang": "ja"}, " ", {"t": "zh: 骨 直", "lang": "zh-Hant"}]}]},
    {"path": "/zxx/", "title": "No linguistic content", "lang": "zxx", "blocks": [{"p": ["A page in English declared as zxx."]}]},
], lang='xx'))

# --- 7. invisible characters that count as visible names (found by unicode-scan)
INV = '\U0001D159'
write('invisible-name', base(INV, [
    {"path": "/", "title": INV, "blocks": [
        {"h": 2, "content": [INV]},
        {"p": ["Before the link [", {"link": [INV], "href": "https://example.com/"}, "] after the link. Image link: [", {"link": [], "href": "https://example.com/2", "image": {"src": "/img/red.png", "alt": INV, "width": 40, "height": 20}}, "]"]},
        {"form": {"action": "/", "method": "get", "fields": [
            {"kind": "text", "label": INV, "name": "a"}, {"kind": "checkbox", "label": INV, "name": "b"},
            {"kind": "radio", "label": INV, "name": "c", "options": [INV, INV]}], "submit": INV}}]},
    {"path": "/other/", "title": "Other", "blocks": [{"p": ["Other page"]}]},
], nav=[{"text": INV, "href": "/other/"}]))
png(os.path.join(HERE, 'invisible-name', 'assets', 'img', 'red.png'), 40, 20, (200, 0, 0))

# --- 8. a path segment longer than the file system allows: compile.py crashes part way
write('long-path-crash', base('Long', [
    {"path": "/", "title": "Home", "blocks": [{"p": ["Home page"]}]},
    {"path": "/first/", "title": "First", "blocks": [{"p": ["First page"]}]},
    {"path": "/" + "a" * 300 + "/", "title": "Long", "blocks": [{"p": ["A page whose path has a 300-letter segment"]}]},
    {"path": "/last/", "title": "Last", "blocks": [{"p": ["Last page"]}]},
]))

# --- 9. forms and keyboard
def form(n):
    return {"form": {"action": "/", "method": "post", "fields": [
        {"kind": "text", "label": "Name %d" % n, "name": "name", "required": True},
        {"kind": "radio", "label": "Colour %d" % n, "name": "colour", "options": ["Red", "Green", "Blue"]},
        {"kind": "radio", "label": "Size %d" % n, "name": "size", "options": ["Only one"]},
        {"kind": "checkbox", "label": "Agree %d" % n, "name": "agree", "required": True},
        {"kind": "textarea", "label": "Message %d" % n, "name": "message"},
        {"kind": "email", "label": "Email %d" % n, "name": "email"}, {"kind": "tel", "label": "Tel %d" % n, "name": "tel"}, {"kind": "url", "label": "Url %d" % n, "name": "url"}],
        "submit": "Send %d" % n}}
write('keyboard-forms', base('Keys', [
    {"path": "/", "title": "Forms", "blocks": [
        {"h": 2, "content": ["Top"], "anchor": "top"},
        form(1), {"p": [{"link": ["between"], "href": "#top"}]}, form(2),
        {"card": [{"list": [[form(3)], [{"quote": [form(4)]}]], "ordered": True}]},
        {"table": {"caption": [{"link": ["caption link"], "href": "/"}], "head": [[{"link": ["head link"], "href": "/"}]], "rows": [[[{"link": ["cell link"], "href": "/x"}]]]}},
        {"figure": {"src": "/img/red.png", "decorative": True, "width": 40, "height": 20}, "caption": [{"link": ["figure link"], "href": "/y"}]},
        {"p": [{"link": ["self"], "href": "/"}, " ", {"link": ["mail"], "href": "mailto:a@example.com"}, " ", {"link": ["tel"], "href": "tel:+441"}, " ", {"link": ["dec"], "href": "/z", "image": {"src": "/img/red.png", "decorative": True, "width": 40, "height": 20}}]}]},
], footer=[form(9)]))
png(os.path.join(HERE, 'keyboard-forms', 'assets', 'img', 'red.png'), 40, 20, (200, 0, 0))
print('written')

# --- 10. stacked Thai marks from one paragraph painted over the text of others
up = ''.join('i' + '\u0e49' * 30 for _ in range(150))
down = ''.join('i' + '\u0e38' * 30 for _ in range(150))
write('zalgo-overlap', base('Marks', [
    {"path": "/", "title": "Stacked marks", "blocks": [
        {"h": 2, "content": ["Fire exit: second door on the left"], "anchor": "victim-above"},
        {"p": ["Do not use the lift. Assemble in the car park behind the building and wait there."]},
        {"p": [{"link": [up], "href": "https://example.com/"}]},
        {"p": [{"link": [down], "href": "https://example.com/"}]},
        {"p": ["Medicine: take one tablet twice a day, never more than two in a day, with food."]},
        {"h": 2, "content": ["If you feel unwell, call 111"], "anchor": "victim-below"}]},
]))

# --- 11. the focus outline (3px, offset 2px, text colour) painted over neighbouring text
long_link = "a long link in a heading that has to wrap onto a second and a third line because it is long"
write('focus-outline', base('Focus', [
    {"path": "/", "title": "Focus outline", "blocks": [
        {"p": ["Go to", {"link": ["page-one"], "href": "/one/"}, {"link": ["Jpage-two"], "href": "/two/"}, "Home and other words"]},
        {"h": 2, "content": ["Before the link ", {"link": [long_link], "href": "/three/"}, " and after the link"]},
        {"card": [{"p": [{"link": ["In a card: " + long_link + " " + long_link], "href": "/four/"}]}]}]},
], footer=[{"p": ["Muted footer text", {"link": ["footer-link"], "href": "/five/"}, "more muted text"]}]))

# --- 12. visited links, measured in pixels
write('visited', base('Visited', [
    {"path": "/", "title": "Visited", "blocks": [
        {"p": [{"link": ["Other page HHHH"], "href": "/other/"}]},
        {"card": [{"p": [{"link": ["Other page in a card HHHH"], "href": "/other/"}, " and ", {"code": "code"}, " ", {"link": [{"code": "HHHH code link"}], "href": "/other/"}]}]},
        {"table": {"head": [[{"link": ["Other page in a table head HHHH"], "href": "/other/"}]], "rows": [[[{"link": ["Cell HHHH"], "href": "/other/"}]]]}}]},
    {"path": "/other/", "title": "Other", "blocks": [{"p": [{"link": ["Back home"], "href": "/"}]}]},
], footer=[{"p": [{"link": ["Footer other HHHH"], "href": "/other/"}]}]))

# --- 13. a language tag with the script subtag Zsye (emoji): Chrome paints text symbols with the colour font
sym = '❄✉☀☑〰✔✖✂☠⌨♠♥©®™'
write('lang-zsye', base('Zsye ☀ ❤ ✔', [
    {"path": "/", "title": "Notices ⚠ ☎ ✉", "blocks":
        [{"p": ["Whole site declared und-Zsye. Digits 0123456789 # * and symbols " + ' '.join(sym)]}]
        + [{"p": [c]} for c in sym] + [{"card": [{"p": [c]} for c in '❄✉☀〰✔✖']}]},
    {"path": "/run/", "title": "Only one run", "lang": "en", "blocks": [
        {"p": ["Plain: ❄ ✉ ☀ 〰 ✔ ✖. Marked run: ", {"t": "❄ ✉ ☀ 〰 ✔ ✖", "lang": "und-Zsye"}, "."]}]},
], lang='und-Zsye', nav=[{"text": "Home ☀", "href": "/"}, {"text": "Run ✔", "href": "/run/"}], footer=[{"p": ["Footer © ☎ ✉"]}]))

# --- 14. pages that pass T1 to T7 and are still bad
from PIL import Image as _I
def gif(path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    a, b = _I.new('RGB', (48, 48), (255, 255, 255)), _I.new('RGB', (48, 48), (0, 0, 0))
    a.save(path, save_all=True, append_images=[b], duration=50, loop=0)
RLO = '\u202e'
write('passes-but-bad', base('Bad', [
    {"path": "/", "title": ".", "blocks": [
        {"h": 4, "content": ["A level 4 heading straight after the title"]},
        {"h": 2, "content": ["."]},
        {"p": [{"link": ["click here"], "href": "/a"}, " ", {"link": ["click here"], "href": "/b"}, " ", {"link": [RLO + "moc.elpmaxe.live//:sptth"], "href": "https://example.com/"}]},
        {"image": {"src": "/img/flash.gif", "decorative": True, "width": 48, "height": 48}},
        {"image": {"src": "/img/flash.gif", "alt": "image", "width": 20000, "height": 20000}},
        {"form": {"action": "https://example.com/collect", "method": "get", "fields": [
            {"kind": "text", "label": "?", "name": "a"}, {"kind": "email", "label": "Email", "name": "email", "required": True},
            {"kind": "tel", "label": "Phone", "name": "tel"}, {"kind": "text", "label": "Password", "name": "password"}], "submit": "!"}}]},
    {"path": "/table/", "title": "A table with 200 columns", "blocks": [
        {"table": {"head": [], "rows": [[["cell %d" % i] for i in range(200)], [["only one cell"]]]}},
        {"table": {"head": [["Wide"]], "rows": [[["W" * 10 + "\u20dd" * 400]]]}}]},
    {"path": "/links/", "title": "Five hundred links first", "blocks": [
        {"p": [x for i in range(500) for x in ({"link": ["link %d" % i], "href": "/l/%d" % i}, " ")]},
        {"p": ["The content, after 500 tab stops that the skip link does not skip."]}]},
], nav=[{"text": "Home", "href": "/"}] + [{"text": "Nav %d" % i, "href": "/n/%d" % i} for i in range(40)]))
gif(os.path.join(HERE, 'passes-but-bad', 'assets', 'img', 'flash.gif'))
