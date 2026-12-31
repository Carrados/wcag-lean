# The page language (Experiment 3)

Fixed by the coordinator on 31 December 2026, before any builder started. It is part of the pre-registration. Builders may fill gaps, and must record every gap they fill in their notes. They may not relax a rule.

A **site** is one JSON file. Authors write only data. They never write HTML, CSS, script, ids, classes or colours.

## Shape

```
site   = { "name": text, "lang": lang, "mark": image?, "nav": [navitem], "footer": [block], "pages": [page] }
navitem= { "text": text, "href": href }
page   = { "path": path, "title": text, "lang": lang?, "description": text?, "blocks": [block], "footer": [block]? }

block  = { "h": 2|3|4, "content": [inline], "anchor": anchor? }
       | { "p": [inline] }
       | { "list": [[block]], "ordered": bool }
       | { "quote": [block] }
       | { "code": text }
       | { "rule": true }
       | { "image": image }
       | { "figure": image, "caption": [inline] }
       | { "table": { "caption": [inline]?, "head": [[inline]], "rows": [[[inline]]] } }
       | { "card": [block] }
       | { "form": form }

image  = { "src": path, "alt": text, "width": int, "height": int }
       | { "src": path, "decorative": true, "width": int, "height": int }

inline = text
       | { "t": text, "lang": lang }
       | { "em": [inline] } | { "strong": [inline] } | { "code": text } | { "br": true }
       | { "link": [inline], "href": href }
       | { "link": [inline], "href": href, "image": image }

form   = { "action": href, "method": "get"|"post", "fields": [field], "submit": text }
field  = { "kind": "text"|"email"|"tel"|"url"|"textarea"|"checkbox", "label": text, "name": name, "required": bool? }
       | { "kind": "radio", "label": text, "name": name, "options": [text] }
```

The compiler adds the page chrome itself: a skip link to the main content, a header with the site name, the navigation, one `h1` from the page title, the main region, and the footer. If the site has a `mark`, it goes in the header beside the site name. A page's own `footer`, if it has one, replaces the site footer on that page. The compiler marks the navigation item for the current page.

**Amended once, at 17:46 on 31 December 2026, before any builder started:** `mark` and the per-page `footer` were added. The coordinator already knew carrados.com has a header logo and a footer link that differs on each page, and had left them out by oversight.

## Rules a site must pass (the checker)

1. **Text is text.** Every `text` is a plain string. The compiler escapes it. Nothing an author writes can become markup, an attribute, a style or a script.
2. **No blank names.** A heading, a link, a nav item, a field label, a radio option, a form's submit text and a page title must each contain a character that isn't whitespace. A link's name is its text content plus the `alt` of any image in it. A link that holds only a decorative image is rejected.
3. **Images.** Every image has either an `alt` with a non-whitespace character, or `"decorative": true`. Never both, never neither.
4. **Ids belong to the compiler.** An `anchor` must match `^[a-z][a-z0-9-]*$`, must not start with `x-`, and must be unique within its page. Every id the compiler invents starts with `x-`. Authors can't write any other id, and can't write a reference to an id except through `href: "#anchor"`.
5. **Links.** An `href` is one of: `https://…`, `http://…`, `mailto:…`, `tel:…`, a site path starting with `/`, or `#anchor` where that anchor exists on the same page. Nothing else. In particular no `javascript:` and no `data:`.
6. **Language.** `lang` matches `^[A-Za-z]{2,3}(-[A-Za-z0-9]{2,8})*$`. The site must have one. A page may override it. An inline run may override it.
7. **No hiding.** The language has no way to hide content, make it inert, or take it out of the accessibility tree. The only hidden thing the compiler may emit is a decorative image, which is never focusable and never contains anything.
8. **Only native controls.** Interactive elements are `a[href]`, `button[type=submit]`, `input` of the listed kinds, and `textarea`. No `tabindex`, no `autofocus`, no `disabled`, no `placeholder`, no scripts, no event handlers.
9. **Field names** match `^[a-z][a-z0-9_-]*$`. Every field has a label, tied to it by a compiler id.
10. **Depth.** Blocks nest at most 6 deep.
11. **Paths** start with `/`, contain only `a-z 0-9 - _ . /`, and contain no `..`.

A site that breaks any rule is rejected, and nothing is compiled.

## Colour

Authors can't choose colours. The compiler's one stylesheet uses only these, in two schemes chosen by the reader's system setting:

| Role | Light | Dark |
|---|---|---|
| Background: page | `#FFFFFF` | `#121212` |
| Background: surface (cards, code, table headings, fields, buttons) | `#F2F2F2` | `#1E1E1E` |
| Text | `#1A1A1A` | `#F2F2F2` |
| Text: muted (captions, footer) | `#454545` | `#C8C8C8` |
| Text: link | `#0B3D91` | `#A8CBFF` |
| Text: visited link | `#5B2A86` | `#DCC6F8` |

**The palette rule:** every text colour is used only on a background from the same scheme, and all eight text-and-background pairs in each scheme must meet 4.5 to 1. (They were chosen to meet 7 to 1. Whether they do is for Lean to prove, not for this file to assert.) Because every pair passes, it doesn't matter which background a piece of text ends up over, or whether it counts as large.

Borders and focus outlines may use the text colour. They are not text, and non-text contrast (1.4.11) is outside this experiment.

## What the stylesheet may not use

`opacity`, any alpha in a colour, gradients, background images, `box-shadow`, `text-shadow`, `filter`, `backdrop-filter`, `mix-blend-mode`, `transform`, `position` other than `static`, `float`, negative margins, `z-index`, `::before` or `::after` with content, animations, transitions, scroll containers, `visibility`, `display: none`, and any colour not in the table. Fields, textareas and buttons must have their text and background set explicitly from the table. `a:visited` is set explicitly. No state (`:hover`, `:focus`, `:active`) changes a text or background colour.

## What the language deliberately can't say

Text over images. Custom colours or brand colours. Columns and grid layout beyond a single reading column and cards. Dropdown menus, tabs, dialogs, carousels, disclosure widgets, `select` lists. Embedded media. Anything scripted.

Whether a real site can live without those is one of the things the experiment measures.
