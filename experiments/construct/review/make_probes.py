#!/usr/bin/env python3
"""Reviewer's probes (step 8 of the review). Writes three site files into review/probes/."""
import json, os
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'probes')
def site(pages, **kw):
    s = {"name": "Probe", "lang": "en", "nav": [{"text": "Home", "href": "/"}], "footer": [{"p": ["Foot"]}], "pages": pages}
    s.update(kw); return s
def L(content, href="https://example.org/"): return {"p": [{"link": content, "href": href}]}

# A. Names that Chrome may compute differently from the compiler's prediction.
names = [
    ["a\u00adb"], ["a\u200bb"], ["a\u3000b"], ["a\u2028b"], ["a\u2029b"], ["a\u0085b"], ["a\ufeffb"], ["a\u180eb"],
    ["\u202eabc"], ["a\u00a0b"], ["a\u2003b"], ["a\u2009b"], ["x\u0301"], ["a", {"br": True}, {"br": True}, "b"],
    ["a", {"code": "b"}, "c"], ["a ", {"em": [" b "]}, " c"], [{"em": [{"strong": ["a"]}]}, {"code": " "}, "b"],
    [{"t": "a", "lang": "fr"}, {"t": "b", "lang": "de"}], ["\u00a0a"], ["a\u00a0"], ["\u200ba"], ["a\u200d"], ["\u2060a\u2060"],
    ["a\tb"], ["a\nb"], ["a  b"], [" a"], ["a\u200e"], ["\u061ca"],
]
blocks = [L(n) for n in names]
blocks.append({"form": {"action": "/", "method": "post", "submit": "Go\u00a0now", "fields": [
    {"kind": "text", "label": "a\u00adb", "name": "f1"}, {"kind": "text", "label": "a\u3000b", "name": "f2"},
    {"kind": "checkbox", "label": "a\u2028b", "name": "f3"}, {"kind": "textarea", "label": "\u202eabc", "name": "f4"},
    {"kind": "radio", "label": "G", "name": "f5", "options": ["a\u200bb", "x\u0301", "a\u2003b"]}]}})
json.dump(site([{"path": "/", "title": "Names", "blocks": blocks}]), open(os.path.join(HERE, 'names-all.json'), 'w'), ensure_ascii=True, indent=1)
# one file per link name, so that one rejected name does not hide the rest
for i, n in enumerate(names):
    json.dump(site([{"path": "/", "title": "Names", "blocks": [L(n)]}]), open(os.path.join(HERE, 'name-%02d.json' % i), 'w'), ensure_ascii=True)

# B. References to ids and places through hrefs.
hrefs = ["/#%78-main", "/#%78%2Dmain", "/?a=1#x-main", "/?#x-main", "/index.html#x-main", "/#here", "/#%68ere", "/#x-f1",
         "#%68ere", "/%2e%2e/", "/a%2fb", "/other/#x-main", "/other/?q#x-f1", "/#", "#", "/#here#x-main", "/#:~:text=Probe",
         "/other/#:~:text=x", "https://example.org/#x-main", "/\u00e9", "/#HERE", "/##x-main", "/%23x-main", "/;x#x-main"]
for i, h in enumerate(hrefs):
    pages = [{"path": "/", "title": "Frag", "blocks": [{"h": 2, "content": ["Here"], "anchor": "here"}, L(["go"], h),
              {"form": {"action": "/", "method": "get", "submit": "Go", "fields": [{"kind": "text", "label": "T", "name": "t"}]}}]},
             {"path": "/other/", "title": "Other", "blocks": [{"p": ["x"]}]}]
    json.dump(site(pages), open(os.path.join(HERE, 'href-%02d.json' % i), 'w'), ensure_ascii=True)
json.dump(hrefs, open(os.path.join(HERE, 'hrefs.json'), 'w'), ensure_ascii=True)

# C. Keyboard and structure: the same radio name in two forms, a label far from its control's
# neighbours (form in a card in a list in a quote), a page with nothing but its title.
def form(n): return {"form": {"action": "/", "method": "post", "submit": "Send " + n, "fields": [
    {"kind": "radio", "label": "Colour " + n, "name": "colour", "options": ["Red", "Blue", "Green"]},
    {"kind": "checkbox", "label": "Agree " + n, "name": "agree"},
    {"kind": "text", "label": "Name " + n, "name": "name", "required": True}]}}
pages = [{"path": "/", "title": "Keys", "blocks": [{"p": [{"link": ["first link in main"], "href": "/empty/"}]}, form("one"),
          {"quote": [{"list": [[{"card": [form("two")]}]], "ordered": True}]},
          {"table": {"caption": ["Cap ", {"link": ["cap link"], "href": "/empty/"}], "head": [["H"]], "rows": [[[{"link": ["cell link"], "href": "/empty/"}]]]}}]},
         {"path": "/empty/", "title": "Empty", "blocks": []}]
json.dump(site(pages, nav=[{"text": "Home", "href": "/"}, {"text": "Empty", "href": "/empty/"}]), open(os.path.join(HERE, 'keys.json'), 'w'), ensure_ascii=True, indent=1)
print('written', len(names), 'name probes,', len(hrefs), 'href probes, keys.json')
