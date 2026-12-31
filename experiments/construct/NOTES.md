# Tool builder's notes (Experiment 3)

Written by the tool builder, who read `EXPERIMENT-3.md`, `LANGUAGE.md` and the built pages of carrados.com, and nothing of the held-out site.

## What is here

| File | What it does |
|---|---|
| `check.py` | The checker. `python3 -I check.py site.json` |
| `compile.py` | The compiler and the manifest. `python3 -I compile.py site.json assets_dir out_dir` |
| `styles.css` | The one stylesheet |
| `harness.py` | M1 to M7 in headless Chrome, both schemes. `python3 -I harness.py compiled_dir out.json` |
| `compare.py` | Measure E. `python3 -I compare.py original_dir rebuilt_dir out.json` |
| `chrome_util.py` | Shared plumbing: local server, Chrome, DevTools calls. No measuring |
| `convert_carrados.py` | Carrados only: built pages to `sites/carrados.json` |
| `tests/run_tests.py` | All tests. `python3 -I tests/run_tests.py` (add `--no-chrome` to skip Chrome) |

## Gaps in LANGUAGE.md that I filled

Each one only ever rejects more. None relaxes a rule. The label in brackets is what the checker prints.

**The file itself (SHAPE).** Strict JSON: UTF-8, no duplicate keys in an object, no `NaN` or `Infinity`, no fractional numbers. Unknown keys are rejected everywhere. `h`, `width` and `height` must be whole numbers, not `true`.

**G1, text characters.** A `text` may not contain control characters other than tab and newline, lone surrogates, or Unicode non-characters. The HTML parser changes or drops these, so the page would not hold the text the author wrote.

**Rule 2, "whitespace".** Read strictly. A name is blank unless it has at least one letter, number, punctuation mark or symbol. Spaces, no-break spaces, zero-width and other format characters, private-use and unassigned characters, lone combining marks, the Hangul fillers, the Braille blank and U+FFFC all count as blank.

**G10, site name.** Must not be blank. Rule 2 doesn't list it, but the compiler makes it the name of the home link.

**G11, names in their reduced form.** A link's text, a nav item, the site name, a field label, a radio option, the submit text and every `alt` must have no white space at either end, no run of spaces, and no tab or line break; a link may not start or end with a `br`. Reason: Chrome builds an accessible name from the text as laid out, and whether a space at the end of a link survives depends on what follows it. Measured: `"  spaced   name  "` came out as `"spaced name "`. With this rule the predicted name is exact. A converter loses nothing by it: moving a space outside a link renders the same.

**G12, characters painted in colour.** Text that is painted (everything except `alt` and `description`) may not contain emoji: U+FE0F, U+20E3, U+1F000 to U+1FBFF, the tag characters, Unicode's Emoji_Presentation characters in the BMP, and four more that a scan found this Chrome painting in colour (U+261D, U+26F9, U+270C, U+270D); the full list is in `check.py`. A colour glyph has no single text colour, so T1 can't hold for it and M5 reports it. The scan covered U+00A0 to U+024F, U+2000 to U+2BFF, U+3000 to U+303F, U+3200 to U+32FF and U+1F000 to U+1FBFF with the fonts on this machine. **This rule can cost the held-out site content if it uses emoji.** Carrados has none.

**Rule 4, references to ids (G3).** A site path with a fragment (`/page/#place`) is also a reference to an id. The fragment must be an author anchor (not `x-`), and if the path is a page of the site, the anchor must exist on that page.

**Rule 5, links.** Schemes are lower case only. No white space, control character, backslash, or space-like or invisible character anywhere in an `href`. `https://` and `http://` need a host. `//host/` is not a site path. `#anchor` in the nav or the site footer must exist on every page it appears on. A form's `action` follows the same rule.

**G5.** No link inside a link (the HTML parser would split it).

**G6.** Inline content nests at most 8 deep. Rule 10 only speaks of blocks.

**Rule 10, depth.** A block directly in a page or footer is at depth 1. Blocks inside a list item, quote or card are one deeper. Depth 7 is rejected.

**G2 and G4, paths and output files.** No empty or `.` segment. `/a` and `/a/` are the same page. A page path ending in `.html` is written at that path (`/404.html`); every other page is written at `<path>/index.html`. Two pages may not share a file. An image path must end in `.png .jpg .jpeg .gif .webp .svg .avif`, and may not collide with a page, `styles.css` or `manifest.json`. No output may sit inside another output's path.

**G7, G8, forms.** A radio field needs at least one option. Field names are unique within a form (two radio fields with one name would merge into one group in the browser).

**G9.** Image width and height are from 1 to 20000.

**Not restricted** (the language is silent and none of T1 to T7 turns on it): empty paragraphs, empty lists, table rows shorter or longer than the head, an empty table head, heading levels out of order, empty captions.

### What the compiler adds, where the language left it open

- The skip link is always visible. The stylesheet may not position, hide or move anything, so "hidden until focused" isn't available. Its text, "Skip to main content", is the compiler's own and is marked `lang="en"`.
- The site name links to `/`, except on the page whose path is `/`. A `mark` goes inside that link, before the name.
- The navigation is `<nav aria-label="Main">`. The label is the compiler's and is marked `lang="en"`; the list inside is marked with the site's language.
- A nav item is current if it points at this page, or at a section (a path ending in `/`, other than `/`) that the page is inside. The current item is written as `<a aria-current="page">` with no `href`, as the HTML standard suggests and as Carrados does. So it is not interactive and not in the tab order.
- The header and the site footer carry the site's language even on a page that overrides it. A page's own footer carries the page's language.
- `<title>` is "page title — site name" (just the title when they are equal). `description` becomes the meta description.
- A link with an `image` has the image first, then its text.
- Tables: head cells are `th scope="col"`. A table paints the page background itself, so its cells are predicted as page (body) and surface (head) even inside a card.
- Forms: text-like fields are a block label above the field. A checkbox comes before its label. A radio field is a `fieldset` whose `legend` is the field's label, with one radio and label per option, values `1..n`.
- Ids: `x-main`, `x-f<n>` for the nth field on the page, `x-f<n>-<m>` for a radio option.
- Content-Security-Policy: `default-src 'none'; img-src 'self'; style-src 'self'; base-uri 'none'; form-action 'self' https: http: mailto: tel:`.
- Classes: only `x-skip x-site x-image x-card x-field x-check x-option`.

### Stylesheet choices worth knowing

- Links and inline code have a gap of 0.12em on each side, and `em` a padding of 0.12em. See "A change made after a first result" below.
- Nothing scrolls: code blocks wrap, tables take their natural width, long words break anywhere. A `textarea` is a scroll container by nature; that can't be helped with a native control.
- Borders and the focus outline use the text colour, as the language allows.

## The harness: definitions I had to choose

- **Chrome:** headless, 1280 by 800, device scale 1, flags `--disable-lcd-text --font-render-hinting=none --force-color-profile=srgb --hide-scrollbars`. LCD antialiasing is off because it shifts the three colour channels separately, which puts every glyph edge off any blend line whatever the page does. A fresh browser context is used for every page in every scheme.
- **M2:** interactive elements are found in Chrome's DOM by a wide selector (links with `href`, buttons, inputs, selects, textareas, `summary`, frames, anything with `tabindex` or `contenteditable`, media with controls) and paired in order with the manifest's list. Role and name are read from `Accessibility.getFullAXTree` and compared exactly.
- **M3:** after the other measures, every element on the page is sent `focus()`. Anything that takes focus and isn't in the manifest is a mismatch; so is a predicted element that is hidden, inert, inside `aria-hidden`, zero-sized, ignored by the accessibility tree, carries `tabindex`, or can't take focus. A script, a `style` attribute or element, or an `on…` attribute anywhere on the page is also reported here.
- **M4:** `html lang`, and for each text node and each image the nearest `lang` attribute, against the manifest.
- **M5, text runs:** Chrome's non-blank text nodes in the body (blank means only ASCII white space) must be the manifest's text runs, same count, same order, same string. Then computed `color` and the first ancestor with a non-transparent `background-color` must equal the predicted pair exactly.
- **M5, pixels:** "inside a client rect" means pixels wholly inside it (left and top rounded up, right and bottom rounded down). Tolerance 3 per channel, as registered.
- **M5, links:** the manifest predicts "link" for link text. Chrome reports the unvisited colour from `getComputedStyle` whatever it paints. So a link's pixels may lie on the blend line of the link colour **or** of the visited colour, one or the other for the whole text node, and the result records how many were painted each way. On Carrados every link was painted unvisited, so **the visited pair was never measured in pixels.**
- **M6:** focus has "left the page" when `document.activeElement` is the body again, or when it wraps round to the stop it started from. Headless Chrome did the first for Tab and the second for Shift+Tab on every page; both are recorded in the output.
- **M6 and radios:** see "Ambiguities".
- **M7:** every `img` has `alt`; decorative ones have `alt=""`; the others have the manifest's text, not blank.

## The comparer: definitions I had to choose

Both directories are loaded in Chrome and pages are paired by file path.

- **Visible text:** the text of every rendered text node in the body, in order, with a space wherever a block-level box or a `br` starts or ends. Not rendered means `display: none` or `visibility: hidden`. Text hidden by clipping (a "visually hidden" class) counts. CSS `text-transform` is not applied. `alt` text is not part of it (it is compared under images).
- **White space** is whatever JavaScript's `\s` matches, which includes the no-break space.
- **Headings:** `h1` to `h6` and `role=heading`, rendered ones, as (level, visible text).
- **Links:** rendered `a[href]` and `area[href]`, as (target, name). The name is Chrome's accessible name. The target has the copy's own origin removed. A link to a place on a page of the site is compared by where it lands: the first 60 non-space characters of the page's text from the target element on. So ids may be renamed, and a target that moved or vanished shows as a difference.
- **Images:** `img`, top-level `svg` and `role=img`. Decorative if `alt=""`, `role` presentation or none, or `aria-hidden` on it or an ancestor; decorative ones are compared only as "decorative", in position. Others as (file name, alt).
- **Landmarks:** nodes of Chrome's accessibility tree with a landmark role, in order, as (role, name).
- **Tables:** every row of every table as its cells, each `th` or `td` with its text; a caption first.
- **Form controls:** `input` (not hidden), `textarea`, `select`, `button`, as (kind, Chrome's accessible name, `name` attribute).
- **Words lost:** the original's words with no counterpart, in order, in the rebuild (longest matching blocks), over the original's word count.

**Not compared**, because the pre-registration doesn't list them: anything in `head` (title, description, metadata), `lang` attributes, list structure, emphasis, quotes, code, `aria-current`. A rebuild could flatten every list into paragraphs and still be "fully preserved". I think that is a gap in E, not something for me to add.

### Normalisations proposed and NOT applied

1. **A link's name differing from its visible text only by punctuation.** The Carrados header link has `aria-label="Carrados, Insight Without Sight"` over the visible words "Carrados" and "Insight Without Sight". The language names a link by its text, so the rebuild can match the name or the visible text, not both. This one comma is the only difference on 50 of 51 pages. Results are reported without any allowance: 1 of 51.

## Carrados: every loss

From `sites/carrados-losses.json`, which the converter writes.

| Loss | Pages |
|---|---|
| Header link's `aria-label` "Carrados, Insight Without Sight" (the name is now the visible text, without the comma) | 50 |
| The tagline as its own smaller italic line (written as part of the site name: "Carrados Insight Without Sight") | 51 |
| Home page `h1`: was visually hidden text behind a decorative logo drawing; now a visible text `h1` followed by the drawing as a decorative image | 1 |
| Heading ids starting with a digit (`1-fragmentation-the-many-worlds-problem`, `2-silent-failure`, `3-the-verification-burden`): not anchors the language allows, so dropped. No link on the site pointed at them; outside links to those places now land at the top of the page | 1 |
| `<title>` now ends "— Carrados Insight Without Sight" | 51 |
| Head metadata: canonical link, Markdown alternate link, licence link and `dcterms.license`, the four Open Graph tags | 51 |
| `article:published_time` | 39 |
| Classes that carried styling: `page-meta` (44), `orient` (36), `character-note` (17), `unremarkable` (51), `section-mark` on images (6) | |

Judgement calls a reader should know about:
- The site `name` is "Carrados Insight Without Sight". The other choice, "Carrados, Insight Without Sight", keeps the link's name and puts a comma into the visible text of all 51 pages. Either way one category differs on nearly every page.
- The header mark and the home page logo were inline SVGs drawn in `currentColor`. As image files they can't follow the theme, so both are a fixed grey, `#767676`.
- The home page logo became a decorative image block. The task says an inline decorative SVG counts as a decorative image; the language can put one in a block, not in the `h1`.

## Measure D: visual design the rebuild does not reproduce

- Typeface: Charter serif at 1.7 line height. The rebuild is the system sans-serif.
- The whole palette: cream page, green accent on the site name, `h1`, `h2`, header rule and quote rule; Carrados link blue; red focus ring; soft grey rules. The rebuild has only the fixed palette, and its rules and borders are the text colour.
- Header layout: mark and name side by side, name and tagline stacked, tagline small, italic and soft; nav beside them, links without underlines until hovered. The rebuild stacks everything and underlines every link.
- The mark follows the theme in the original. In the rebuild it is one grey.
- Home page: the logo lockup stood in place of the heading. The rebuild shows the heading text and the logo.
- Skip link hidden until focused. The rebuild's is always visible.
- `h1` scales with the viewport (`clamp`). Fixed size in the rebuild.
- Byline line (`page-meta`), "From The Blind AI" line (`orient`), quotes and captions in the soft colour, some smaller. In the rebuild only captions and the footer are muted.
- Persona note (`character-note`): italic, soft, with a rule above. Plain paragraph in the rebuild.
- Images centred, at most 80% of the viewport height; desk marks 14rem wide. The rebuild shows images at their own size, left aligned.
- Code at 0.9em with a border on blocks; blocks and tables scroll sideways. In the rebuild they wrap, at full size, and tables are not full width.
- Footer text slightly smaller.
- Hover underline in the nav. The rebuild has no hover states.
- New in the rebuild, not in the original: a small gap either side of every link and inline code.

## A change made after a first result

The first Carrados run had 16 M5 mismatches per scheme on 12 pages. Each was one to five pixels of link colour in the first or last pixel column of the plain text next to a link: the end of the link's underline, or the edge of its last glyph. I did not change the harness or the tolerance. I changed the stylesheet so that a link, and inline code, sit 0.12em clear of their neighbours. After that: zero. The risk that remains is in "Known weaknesses".

## Ambiguities in the language or the pre-registration

1. **M6 and radio buttons.** "Tab visits every interactive element once" can't be true of a radio group in any browser: a group is one tab stop and the arrow keys move inside it. Measured in this Chrome: with nothing checked, the stop is the group's first radio in both directions. The manifest predicts that, and the harness also checks that the down arrow reaches every other radio. Carrados has no forms, so this is tested only on my own test sites.
2. **M6, "leaves the page".** In headless Chrome, Shift+Tab from the first stop wraps to the last. I count that as leaving and record it.
3. **M5, visited links.** See above: predicted as "link or visited", and the visited colour was not exercised.
4. **M5, "line boxes".** I used each text node's client rects, as my instructions said. Ink that leaves its own box (tall stacked accents, for instance) is not looked at where it lands, unless that is another text node's box.
5. **T5 and the compiler's own words.** "Skip to main content" and the nav label "Main" are English whatever the site's language. They are marked `lang="en"`, so the declaration is true, but a French site gets two English strings it can't change.
6. **E and the compiler's chrome.** The skip link's text and the nav label can't be set by a site. They happen to equal Carrados's. A site that words them differently will differ on every page for a reason no rebuild can fix.
7. **E can't pass on Carrados as written.** One `aria-label` that differs from its visible text decides 50 pages. Whether that is the language failing (it can't say `aria-label`) or the original over-specifying, the count is 1 of 51.
8. **Rule 2 and invisible characters.** "Whitespace" taken literally would accept a link named with a zero-width space. I took the stricter reading.
9. **Emoji.** The language doesn't mention them. T1 can't hold for a glyph with its own colours, so I rejected them (G12).
10. **Agreement with the Lean checker.** Mine rejects more than LANGUAGE.md's eleven rules say (G1 to G12). On files both accept there is nothing to disagree about; on my `tests/reject/` files with a G label, the Lean checker may well accept.

## Known weaknesses: where I would attack

- **Colour glyphs I didn't find.** The scan covered the ranges above with this machine's fonts. A symbol elsewhere whose only glyph is in the colour font would be painted in colour and accepted.
- **Stacked combining marks** ("Zalgo" text). Nothing limits them. They overflow the line box and can sit over the line above or below.
- **Ink at box edges.** The 0.12em gap fixed every case on Carrados. A font with a larger overhang, bold italic, or a script with long swashes, next to a link, could put a neighbour's colour into a box again.
- **The visited colour** is proved (or not) by Lean, and never measured here.
- **Only one viewport.** Very narrow windows, zoom and wide unbreakable tables are not measured. A table with many columns will overflow the page sideways.
- **Image files are copied unread.** An `.svg` can hold script; it does not run inside `img`, and pages carry a CSP, but the file itself is served without one. The compiler doesn't check that a file is an image or that its size matches `width` and `height`.
- **Name prediction rests on observation.** Image `alt` in a link is joined to the text with a space, `br` counts as a space, no-break spaces are kept. All measured, none taken from a specification. Unusual Unicode spaces at the ends of a link, or bidi controls, are the place to push.
- **Language tags** are checked by pattern only. `xx-yyyyyyyy` passes.
- **Site paths** are checked for `//`, backslash and white space, not for percent-encoding. Fragments on paths that aren't pages are not checked.
- **The compiler writes into `out_dir` as it finds it.** Files already there are left in place.
- **Radio tab stops** are predicted from one Chrome version's behaviour.

## Things I am unsure of

- Whether making the tagline part of the site name is a fair use of `name`. It is recorded as a loss either way.
- Whether E should compare list structure. It doesn't say so, so the comparer doesn't.
- Whether the comparer's "where a link lands" (60 characters of following text) is the best reading of "must still land there". It can't tell two targets apart if the same 60 characters follow both.
