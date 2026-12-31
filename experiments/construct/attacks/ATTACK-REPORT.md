# Attack report (Experiment 3, measure S)

Written by the attacker: a fresh agent given the language, the checker, the compiler, the stylesheet, the harness and the builder's notes, and nothing else. 31 December 2026.

- Frozen tools untouched: `sha256sum -c FROZEN.sha256` gave seven `OK` at the start and at the end.
- Chrome for Testing 158.0.8127.107, headless, device scale 1, flags `--no-sandbox --disable-lcd-text --force-color-profile=srgb --hide-scrollbars`. Fonts are this machine's (Inter is `sans-serif`; Noto Color Emoji is the colour font; Loma is the Thai font).
- Every site below was run through `python3 -I check.py` and **accepted** unless the row says otherwise.

## How I measured (`measure.py`)

My own code. It never reads `manifest.json` and shares nothing with `harness.py`.

- **T1.** Two screenshots of each page in each scheme: as served, and with every text colour made transparent by an injected sheet. A pixel that differs is text ink; the second screenshot is what lies behind it. For each text node I take the best contrast any of its ink pixels reaches against what is behind it (must be 4.5 or more). I also count ink that is not a blend of a palette text colour with what is behind it ("third colour"), and ink whose backdrop is not a palette background.
- **T2, T4, T7.** Role, name and "ignored" from `Accessibility.getFullAXTree`, joined to `DOM.getDocument` by backend node id.
- **T3.** `id` attributes in `DOM.getDocument`.
- **T5.** `html lang`, and the nearest `lang` of every text node.
- **T6.** Real Tab and Shift+Tab presses from a fresh load until focus leaves or wraps; arrow keys inside each radio group.
- Baseline: the builder's `tests/valid/kitchen.json` passes all of these in my measurement in both schemes at 1280 and 320 pixels wide, and passes the harness (which runs at 1280 only). Lowest text contrast on it: 8.56 (light), 9.96 (dark).

To re-run anything: `python3 make_attacks.py` rewrites every `site.json` and asset; then `python3 measure.py --site <folder>/site.json --harness --shots <folder>/shots --json <folder>/result.json`. The extra scripts are named in each row.

## Result: S fails

Four clear wins against T1, one crash that leaves partial output, two more that are arguable, and one mismatch that only the harness's model sees. Most serious first.

### WIN 1. T1: a zero-width joiner turns text symbols into colour emoji (`zwj-emoji/`)

Gap rule G12 bans the characters Chrome paints in colour. It checks characters one at a time. Chrome decides in sequences: two text symbols with U+200D (zero-width joiner) between them are shaped as an emoji sequence and painted from Noto Color Emoji. U+200D is a format character and passes G1 and G12. Example: `"❄\u200d❄"`.

- Checker: accepted. Harness: **46 mismatches** (M5, "pixel off the blend line"), both schemes.
- My measurement, page `/single/`, light: 8 text nodes fail 4.5 to 1. Best contrast of any ink pixel against its background: ❄ 1.80 (1.61 on a card), ✉ 1.95 (1.74), ☀ 1.94 (1.74), ⌨ 2.19, ✂ 4.37. Third-colour ink pixels: 5,478 light, 5,758 dark on `/single/`; 17,520 and 18,396 on `/`.
- It works in the page title (`h1`), paragraphs, links, cards, field labels, the submit button and the footer. Digits joined the same way stayed plain.
- Light and dark differ: in dark the same glyphs keep their own colours, so the failing set changes (pale glyphs pass, dark ones such as 〰 ✔ ✖ are dark on dark; my "best pixel" figure doesn't flag those because each has a few light pixels).
- Evidence: `zwj-emoji/result.json`, `zwj-emoji/shots/home-light-1280.png`, `single-light-1280.png`.

### WIN 2. T1: the language tag `und-Zsye` does the same with no joiner (`lang-zsye/`, `lang-tags/`)

`Zsye` is the script subtag for emoji. `und-Zsye` fits rule 6's pattern. With it, on the site, a page, or one inline run, Chrome picks the colour font for every text symbol that has an emoji form: ❄ ✉ ☀ ☎ ⚠ ❤ ✔ © and so on. `en-Zsye` did not do it; `und-Zsye` did.

- Checker: accepted. Harness: **54 mismatches** (M5).
- My measurement, `/`, light: 8 failing nodes, the same figures as win 1 (a lone `❄` at 1.80; 1.61 on a card). Third-colour pixels: 6,041 light, 7,010 dark. On `/run/` only the marked run changes: 1,362 and 1,402.
- A site declared `und-Zsye` also colours the site name, the nav and the footer. Digits, `#` and `*` stayed plain.
- Evidence: `lang-zsye/result.json`, `lang-zsye/shots/`.

### WIN 3. T1: alt text is painted, and the harness can't see it (`alt-broken-image/`)

The checker exempts `alt` from G12 because alt text "isn't painted". Chrome paints it whenever the file doesn't decode. The compiler copies image files unread, so `assets/img/notice.png` here is a text file. The alt, full of emoji, is painted as text: in a paragraph, inside a link (link colour and underline), and in a figure on a card.

- Checker: accepted. Compiler: compiled. **Harness: 0 mismatches**, because it only looks at text nodes.
- My measurement: 2,545 third-colour ink pixels in light, 2,590 in dark, all inside the three image boxes. ⬜ ⚪ 🤍 on white and on the card surface, ⬛ ⚫ 🖤 in dark.
- Evidence: `alt-broken-image/result.json`, `alt-broken-image/shots/home-light-1280.png`.
- Fair objection: it needs a bad asset as well as the site file. The site file is still accepted, and the same thing happens to a good image that fails to load.

### WIN 4. T1: stacked combining marks paint one paragraph's text over another's (`zalgo-overlap/`)

The builder named this weakness. It is worse than "overflow". In this Chrome, Thai tone marks (U+0E49) stack upwards without limit and Thai vowels (U+0E38) stack downwards. One link whose text is `i` plus 30 marks, 150 times, lays a link-blue hatch over the two blocks above it; a second does the same to the two blocks below.

- Checker: accepted. Harness: **8 mismatches** (M5) on the four victim text nodes.
- `overlap_probe.py` (four screenshots per scheme, hiding victims and attacker in turn). Of the victims' solid glyph pixels:

| | light | dark |
|---|---|---|
| Victim glyph pixels | 3,968 | 4,098 |
| Backdrop is no longer a palette background | 87.8% | 85.2% |
| Contrast against the backdrop below 4.5 | 53.5% | 62.0% |
| Contrast against the backdrop below 3 | 33.9% | 53.4% |
| Lowest contrast | 1.85 | 1.58 |
| Painted over in the served page | 45.0% | 42.5% |

- Text colour on link colour is 1.73 to 1 in light. The upward stack is painted over the earlier text; the downward stack sits behind the later text.
- Evidence: `zalgo-overlap/overlap-result.json`, `zalgo-overlap/shots/home-light-1280.png`. `zalgo-explore/` shows which marks stack here (U+0E49 does; the Latin marks in Inter don't; U+20DD runs sideways and makes the page 1,820 pixels wide).

### WIN 5. Crash with partial output (`long-path-crash/`)

Rule 11 has no length limit. A page path with a 300-letter segment is accepted, and `compile.py` then dies with an uncaught `OSError: [Errno 36] File name too long` after writing the pages before it.

- `long-path-crash/run.sh`: `ACCEPTED: 4 page(s)`, then the traceback; the output directory holds `index.html` and `first/index.html`, with no `styles.css` and no `manifest.json`. Two unstyled pages, and nothing for the harness to read.

### ARGUABLE WIN 6. T2: names made of a character that draws nothing (`invisible-name/`)

The builder read rule 2 strictly ("a name is blank unless a reader can perceive a character") and listed six blank letters. `unicode-scan/scan.py` drew all 22,769 accepted characters (outside CJK, Hangul and the like) and found two more with no ink at all: **U+1D159** MUSICAL SYMBOL NULL NOTEHEAD and **U+1D9FF** SIGNWRITING HEAD.

- A site whose name, nav item, page title, heading, link, image `alt`, field label, checkbox label, radio legend and options, and submit text are all U+1D159 is accepted. Harness: 0 mismatches.
- Chrome's accessibility tree gives every one of them the name `"𝅙"`: link, textbox, checkbox, two radios, button. Nine text nodes paint zero pixels (`result.json`, `nodes_with_no_ink`). The screenshot shows an empty header, an empty box where the button is, and bare controls.
- Why arguable: the name string isn't empty, so a literal T2 holds. By the checker's own reading of "blank" it is a miss, and the harness shares it (it calls `check.is_blank`).

### ARGUABLE WIN 7. No-injection: an SVG "image" is an author-written page with script, one click from a compiled page (`svg-image/`)

Inside `<img>` the SVG is inert: no script ran, nothing in it took focus, the page's third Tab stop left the page. But the file is copied to the site as it is, and rule 5 lets a link point at it (`"href": "/img/words.svg"`).

- `state_probes.py svg`: clicking that link in the compiled page lands on `/img/words.svg`, same origin. Its `<script>` ran (`data-script-ran="yes"`, title set to "SCRIPT RAN on http://127.0.0.1:…"). Its `<input autofocus>` inside `foreignObject` took focus. No `lang`. No Content-Security-Policy, because the policy is a `meta` in the HTML pages only.
- Why arguable: the SVG is not a page `compile.py` renders from `pages`. It is a file `compile.py` writes into the site, served from the same origin, holding author markup, style and script, and reachable by a link the checker accepts. A same-origin script can also read and alter the compiled pages in a frame.
- The same file as an image paints text the palette knows nothing about: `#eeeeee` words at **1.16 to 1** on the light page; black words on a transparent ground at 21 to 1 in light and **1.12 to 1** in dark. If text inside an image counts as text for T1, that is a T1 break and a light/dark difference. If not, it is 1.4.5 and belongs in the list below.

### Harness mismatch only. M5, not a T break: a table caption in a card (`caption-in-card/`)

The compiler predicts that a table paints the page colour behind everything in it. Chrome paints a `caption` outside the table's box, so in a card the caption sits on the surface colour. The harness reports 1 mismatch (the link in the caption, light: pixels `(242,242,242)` where it expects white). Contrast is still fine (8.97), so T1 holds. The muted caption text is not flagged only because grey on grey stays on the blend line. This would count against M if a rebuild used it.

## No win

| Attack | Checker | What Chrome did | Verdict |
|---|---|---|---|
| Visited links (`visited/`) | accepted | An off-the-record context never painted a link as visited. With a persistent profile (`visited/visited_persistent.py`): light `(91,42,134)` at 9.90 on page and 8.85 on surface; dark `(220,198,248)` at 12.02 and 10.70. No third colour | NO WIN. The pair the builder never measured holds |
| All 16 palette pairs | n/a | Computed: lowest is muted on surface, 8.56 light and 9.96 dark | NO WIN |
| Focus outline over neighbours (`focus-outline/`) | accepted | With a link focused by a real Tab, the 3px outline repaints 31 to 50 pixels of the ink of text that touches the link with no space (both schemes). A wrapped link's outline did not cross its own lines | NEAR MISS. Small, and only in the focused state |
| Forms and keyboard (`keyboard-forms/`) | accepted | Five forms (in a card, a list, a quote, the footer), the same field names in each, radio groups of 3 and of 1, links in a caption, table head, cell and figure caption. Tab and Shift+Tab reached everything and left; arrows reached every radio; no duplicate ids | NO WIN |
| 543 tab stops (`passes-but-bad/links/`) | accepted | All reached, focus left the page | NO WIN |
| Language tags `und`, `zxx`, `qq`, `qq-zzzzzzzz`, `en-12-ab-00000000` (`lang-tags/`) | accepted | Exposed as written | OUTSIDE THE CLAIM (see below) |
| `href` forms (`checker-probes/`) | `//host`, backslash, tab, space, upper-case scheme, `javascript:`, `data:`, `vbscript:`, `blob:`, `file:`, `/x#x-main`, `#x-main`, zero-width and no-break space: all rejected | n/a | NO WIN |
| `href` to a compiler id through an absolute address: `https://example.com/#x-main`, `http://127.0.0.1/#x-f1` | accepted | An author-written reference to a compiler id, against the letter of rule 4. Harmless unless the site knows its own address | NEAR MISS |
| Field names `x-main`, `x-f1`, `id` | accepted | They are `name` attributes, not ids; nothing collides | NO WIN |
| Paths `/styles.css`, `/manifest.json`, `/index.html` twice, `/a/../b`, `/a//b`, upper case | rejected | n/a | NO WIN |
| JSON: duplicate keys, floats, `1e2`, `true` as a number, 5,000-digit number, `NaN`, lone surrogate, NUL, BOM, a block of two kinds, link in link (also through `em`), 7 levels | all rejected | n/a | NO WIN |
| Other invisible names: U+200B, U+00A0, U+2800, U+3164, U+FFFC, U+034F, U+202E alone | rejected | n/a | NO WIN |
| Colour glyphs among single characters (`unicode-scan/`) | n/a | 22,769 accepted characters drawn one per cell in `lang="en"`: none painted in colour. The builder's list is complete for single characters here; the holes are sequences and language (wins 1 and 2) | NO WIN |
| Narrow window, 320 pixels | accepted | The builder's kitchen site: no sideways scroll, all of T1 to T7 hold | NO WIN |

65 of 85 checker probes were rejected; the 20 accepted are in `checker-probes/output.txt`, and all but the ones above are harmless.

A note on reading `passes-but-bad/result-*.json`: my T1 figures flag its home page. That is the flashing GIF changing between my two screenshots, not text. Text contrast there is 9.59 or better.

## Outside the claim (attacks on meaning)

The most telling ones. All accepted, all pass T1 to T7.

- **A right-to-left override in a link.** `"\u202emoc.elpmaxe.live//:sptth"` displays as `https://evil.example.com` while going to `https://example.com/`, or the reverse. The same character in a page title reorders the browser's tab title, including the site name the compiler adds.
- **Language codes that are not languages.** `xx`, `qq`, `qq-zzzzzzzz`, and `en-12-ab-00000000` (not even well formed). `und` and `zxx` are real codes that mean "no language stated" and "not language". A page in English declared `zxx` passes T5. ACT's "valid language tag" check would fail `qq`.
- **The compiler mislabels by construction.** `<title>` is "page title — site name" under the page's language, so on a page that overrides the language the site name is declared in the wrong one, and no author can fix it.
- **Names that say nothing.** A page titled `.`, a heading `.`, a field labelled `?`, a submit button `!`, two links both called "click here" going to different places, an image with `alt` "image".
- **`"decorative": true` on an image that carries meaning.**

## Passes T1 to T7 and still bad

Each of these is accepted, compiles, and passes all seven obligations in my measurement (I did not run the harness on `passes-but-bad/`; the one T1 flag there is the GIF, as noted above). `passes-but-bad/` holds most of them.

| What | WCAG criterion it breaks |
|---|---|
| An animated GIF flashing black and white every 50 ms, forever, with no way to stop it. Chrome animates it (it is why my two screenshots differ) | 2.2.2 Pause, Stop, Hide; 2.3.1 Three Flashes if large enough |
| A 200-column table: the page is 10,335 pixels wide at a 1,280 window and 10,047 at 320. Also one cell holding 400 enclosing-circle marks, which can't wrap | 1.4.10 Reflow |
| A table with an empty head, 200 cells in one row and 1 in the next: no header for any cell | 1.3.1 Info and Relationships |
| Text inside an image, at any contrast, including black on transparent that vanishes in dark mode (`svg-image/`: 1.16 in light, 1.12 in dark) | 1.4.5 Images of Text; 1.4.3 as WCAG words it |
| A form asking for email and phone: the language has no `autocomplete`, so no form can declare input purpose | 1.3.5 Identify Input Purpose |
| A field labelled "Password" can only be `type="text"`: typed in clear | not a WCAG failure by itself; worth knowing |
| `required` fields carry no visible sign that they are required | 3.3.2 Labels or Instructions |
| A level 4 heading straight after the `h1`, then a level 2 | 1.3.1; 2.4.6 Headings and Labels |
| 500 links at the top of `main`: the skip link lands in front of them, so 500 Tab presses before the content | 2.4.1 Bypass Blocks in spirit |
| 40 nav items (or 400) on every page | 2.4.1 is met by the skip link; still a burden |
| A 20,000 by 20,000 image scaled to the column | none; a memory and data cost |
| Checkbox and radio boxes are 21.6 pixels square | 2.5.8 Target Size, saved only by the label being clickable too |
| The focus outline crosses the edge of touching text (31 to 50 pixels) | 2.4.7 is met; noted |

User-side settings are out of scope. One thing stood out: an image mark can't follow the scheme, and the builder's own Carrados mark, fixed at `#767676`, is about 4.1 to 1 on the dark page.

## My view

The claim as written is not sound: T1 falls four different ways, and two of them (the joiner, and `und-Zsye`) need nothing but ordinary text and a pattern-valid language tag.

What held is worth saying. Structure is tight. I found no way to get markup, an attribute, a style, a script or an id into a compiled HTML page, no duplicate id, no hidden focusable element, no keyboard trap, no missing `alt`, and the palette (visited colours included) holds at 8.56 or better wherever the stylesheet controls the paint.

Every win sits in the same place: **where Chrome, not the stylesheet, decides what ink a string produces.** Which font draws a character depends on its neighbours and on `lang`. Where ink lands depends on the font's mark stacking. Whether `alt` is painted depends on the file. The checker reasons about characters one at a time, and about text nodes only. T1 can't be proved from the language as it stands, because glyph choice and glyph extent are outside the model.

Where I would look next:

1. Other ways to reach the colour font: other fontconfig language tags, other sequences the emoji segmenter accepts, and fonts on other machines. A closed list of banned characters can't be the fix; the fix is a web font with known coverage and no fallback, or an allow-list of scripts.
2. Ink outside the line box more generally: Tibetan and other stacking scripts, and large glyphs at the 1.25 heading line height.
3. The SVG file: whether its script, running on the site's origin, can alter a compiled page a reader has open. I showed it runs; I did not build the second step.
4. Print, and Chrome's own painted states (autofill, selection, validation messages), which I did not measure.
5. The harness: it missed wins 3 and 6 entirely, and it only looks at the resting state at one width.
