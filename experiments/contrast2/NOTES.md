# Experiment 2: M2 build notes (builder)

How M2 works, every interpretation it makes, what it does on the W3C ACT test cases, and what it can't do. Read with the pre-registration, [`../EXPERIMENT-2.md`](../EXPERIMENT-2.md). Results for the held-out set aren't here: I haven't opened `holdout/`, and the model is frozen at the commit that adds this file.

## Running it

```
cd experiments/contrast2
python3 -I m2.py --sc 1.4.3 page1.html page2.html ... --out results.json
python3 -I m2.py --sc 1.4.6 page1.html page2.html ... --out results.json
python3 -I m2.py --act [--act-dir /home/claude/act-src] [--out act_results.json]
```

- `--sc` picks the criterion: 1.4.3 (ACT rule afw4f7: 4.5:1, or 3:1 for large-scale text) or 1.4.6 (rule 09o5cg: 7:1, or 4.5:1). Files can be given by any path; each is loaded as a `file://` URI. The output is JSON: `results[]`, one entry per file, with `verdict` (`passed`, `failed`, `inapplicable`, `not-representable` or `undecided`), `reasons` (the flags behind a not-representable verdict), `page_flags`, `notes`, `semantic_condition` (see below), and `texts[]`, one entry per text node with its colours, size, threshold, flags and every character's bounding box, highest possible contrast and verdict. A one-line verdict per file is printed to stderr.
- `--act` runs all 69 ACT test cases for afw4f7 and 09o5cg from `content-assets/wcag-act-rules/testcases.json` and writes `act_results.json` with a summary. The test cases use site-absolute asset paths (`/WAI/content-assets/wcag-act-rules/...`); in `--act` mode those `file://` requests are served from the ACT checkout. Nothing else differs between the two modes.
- `dev_check.py` runs M2 on the development pages under both criteria and compares with `dev-pages/EXPECTED.json`. `check_colours.py` is the colour-conversion check described below.

`-I` works: `m2.py` loads `../contrast/model.py` and `csscolor.py` by file path, not through `sys.path`.

**Environment.** Google Chrome for Testing 158.0.8127.107 at `/usr/bin/google-chrome`, launched by Playwright 1.63.0 (`chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])`), viewport 1280 by 800, device scale factor 1. Python 3.13, NumPy, Pillow. ACT rules checkout at commit `72ae72097aef`. Two runs of `--act` gave byte-identical `act_results.json`.

## The model, as built

For each file:

1. **Load and settle.** Load the page, wait for `load`, `document.fonts.ready` and two animation frames.
2. **Collect.** Walk the flat tree (shadow roots and slots included). For every text node: its parent's computed style, applicability (below), and the layout rectangle of every character. A "character" is a grapheme cluster (`Intl.Segmenter`), so combining marks and emoji sequences aren't split.
3. **Render N.** Full-page screenshot, as the page is.
4. **Make text transparent.** Add a constructed stylesheet to the document and to every shadow root: `*, *::before, *::after, *::marker { -webkit-text-fill-color: transparent; text-shadow: none; -webkit-text-stroke-color: transparent; caret-color: transparent; transition: none }`, all `!important`. Decorations (`text-decoration-color`, `text-emphasis-color`) are made transparent only on elements where they're drawn in the text colour, because only then do they change with `color`, which is how ACT defines foreground. `color` itself is *not* changed, so borders, outlines and SVG in `currentColor` stay painted. Transitions are switched off so nothing animates towards the new values.
5. **Check layout.** Collect every character's rectangle again. If any moved by more than 0.01px, the text is flagged.
6. **Render T.** Full-page screenshot of the transparent page. These are the background pixels.
7. **Render T1** (only if some applicable text has an ancestor with `opacity` below 1). Set every such element's opacity to 0.99999 (it stays a stacking context, so paint order doesn't change) and screenshot again. This is used to composite text inside a group opacity exactly (step 10).
8. **Overlays.** With `pointer-events` forced on everywhere, hit-test the middle of up to 24 characters per text node (scrolling them into view). Any element above the text that isn't its ancestor and paints something (a background colour, background image, image, canvas, video, iframe, form control, SVG, filter or backdrop filter) flags the text.
9. **Swatches.** For every text colour that Chrome doesn't serialise as `rgb()` (`oklch()`, `lab()`, `color(display-p3 ...)` and so on), paint a 4px swatch of the colour, made opaque with `color(from <c> srgb r g b / 1)`, and read its pixel.
10. **Per character:**
    - *Visible pixels* are the pixels that differ between N and T, searched inside the character's layout rectangle widened by 1px sideways and 3px up and down (whitespace characters: not widened). No differing pixel: the character isn't visible, so it isn't a test target.
    - *Bounding box*: ACT's definition. The smallest rectangle containing the visible pixels, plus one pixel on every side.
    - *Background colours*: the pixels of T inside that box.
    - *Foreground colours*: the computed `color`, converted to sRGB as Chrome paints it (below), composited over each background pixel with its alpha `a` and the group opacity `α`: `F = round(T + α·a·(c − T1))`. With no group opacity, T1 = T and this is ordinary source-over compositing. With one group opacity it is exact even when the group has its own background (derivation: the painted background is `T = α·G + (1−α)·D` and `T1 = G`, where G is the group's content and D the backdrop; the painted text is `α·(a·c + (1−a)·G) + (1−α)·D`, which equals the formula).
    - *Highest possible contrast*, as ACT defines it: the higher of darkest foreground against brightest background, and brightest foreground against darkest background. "Darkest" and "brightest" use the certified luminance bounds from `luminance_bounds.json`; every colour whose interval could be the extreme is tried. Each pair is decided by `model.verdict_143` or `model.verdict_146` (Experiment 1's `model.py`, unchanged, which mirrors `Wcag/Contrast.lean`), with the large-scale rule `model.is_large_scale` on the computed font size and weight. The character passes if any extreme pair passes, fails if every extreme pair fails, and is undecided otherwise.
    - If the text colour isn't legacy `rgb()` and Chrome's swatch differs from the conversion by one level, the verdict is recomputed with Chrome's value. If the two disagree, the character is *undecided*.
11. **Alarm.** Inside each character's own layout rectangle, every visible pixel of N should be a blend of the background pixel and the composited text colour (that's what anti-aliasing is). If more than 5% of a text node's glyph pixels are more than 4 levels off that blend line, the text is flagged. This uses pixels only as an alarm, never to measure the foreground, which stays the specified colour, as WCAG says.
12. **Aggregate as ACT does.** Each visible character is a test target. A flagged text node contributes "not-representable" for each of its characters. The file is *failed* if any target fails; otherwise *not-representable* if any target is flagged; otherwise *undecided* if any is undecided; otherwise *passed*; and *inapplicable* if there are no targets. Then, if the page has content M2 can't look inside (images and the like, below) and the verdict isn't *failed*, it becomes *not-representable*.

## Colour conversion

`csscolor.py` parses every colour form Chrome 158 returns in computed styles: `rgb()`/`rgba()` (including fractional channels), `color(srgb | srgb-linear | display-p3 | a98-rgb | prophoto-rgb | rec2020 | xyz | xyz-d50 | xyz-d65 ...)`, `lab()`, `lch()`, `oklab()`, `oklch()`, the `none` keyword, alpha after `/`, and `transparent`. (`color-mix()` and relative colours are resolved by Chrome to one of these; `hsl()`, `hwb()` and `light-dark()` come back as `rgb()`.) The conversion is CSS Color 4's sample code: to linear light, to XYZ D65 (Bradford from D50 where needed), to linear sRGB, gamma-encode, **clip** to [0, 1]. Chrome 158 clips when it paints; it doesn't use CSS Color 4's OKLCH gamut mapping. Anything that can't be parsed raises an error that becomes the flag "text colour not understood", never a crash.

Checked against painted swatches (`check_colours.py`): 166 colours, 16 chosen and 150 seeded-random across every space, plus `color-mix()`. 160 match exactly; 6 differ by one level in one channel (rounding; Chrome works in single precision). Two of the six were out of gamut, so clipping matches too. That one-level difference is why step 10 recomputes with Chrome's swatch.

## Applicability, as implemented

From the rule text (afw4f7 and 09o5cg have identical applicability):

- **Text node, child in the flat tree of an HTML element.** Text in SVG is excluded ("not the child of an HTML element"). Text in `script`, `style`, `title`, `head`, `noscript` and `template` is skipped.
- **Visible**, per ACT: making it fully transparent changes some pixel of the document, in the viewport or reachable by scrolling. Implemented per character from N and T over the full-page screenshot. Text with no layout box (`display: none`, closed `details`) has no targets.
- **Disabled ancestor**: an inclusive flat-tree ancestor whose semantic role inherits from `widget` or `group` and which is disabled (matches `:disabled`, or it or a shadow-including ancestor has `aria-disabled="true"`). Semantic role: the first valid token of `role`, else the implicit HTML role (a closed table in `m2.py` covering buttons, links with `href`, inputs by type, `select`, `textarea`, `option`, `fieldset`, `optgroup`, `details`, `tr`, `progress`). `role="none"`/`"presentation"` is honoured unless the element is focusable or has global ARIA attributes (a simplified presentational-roles conflict resolution).
- **Disabled label**: an ancestor used in the accessible name of a disabled widget. Implemented as: the elements its `aria-labelledby` points to; or, if it has none and no `aria-label`, its `<label>` elements. That follows the accessible-name computation's precedence, but not its full recursion.
- **The exception for text that is purely decorative or "does not express anything in human language"** is not modelled, as pre-registered. Each file's `semantic_condition` reports text where it may decide the outcome: text with no letters or digits; text of one or two characters inside an element named by `aria-label`; private-use code points (icon fonts). These notes never change a verdict.

## Interpretation choices

1. **Background pixels include the pixels under the glyph.** ACT's background colours are the box's pixels *excluding* foreground pixels, read from the normal render. M2 reads all of the box from the transparent render, so the pixels under the glyph are the real background there. The two coincide for flat backgrounds; on images and gradients M2 uses slightly more of the background.
2. **The bounding box is ACT's ink box**, from the pixels that change between N and T. So on a character whose ink box reaches past its element's background (the 1px margin), the page's own background counts too, and the character can pass by "highest possible contrast" while its neighbours fail. That is ACT's definition, followed literally. It happens on the ACT pages (for example black on #666 at 18pt, where some characters' boxes reach the white page).
3. **Text is made transparent with `-webkit-text-fill-color`, not `color`.** `color: transparent` would also erase borders and other `currentColor` paint, which aren't text. Generated content (`::before`, `::after` text, list markers) inherits the transparent fill, so it's missing from the background render. That text isn't in a text node, so it's never a test target; it only matters if it sits under other text.
4. **Group opacity**: one opacity ancestor is composited exactly (step 10). Two or more are flagged ("nested group opacity"); the formula isn't exact for them when the groups have their own backgrounds. Chrome stores opacity in 8 bits, so the painted background can be a level off the ideal, and the composited foreground inherits that (for example white text in a 60% black group came out as 254 on 101, not 255 on 102). This is the painted reality, but it means verdicts within a level of a threshold depend on it.
5. **Images of text.** The pre-registration says text inside images must be flagged. A text-node rule can't see inside images, so any visible `img`, `canvas`, `video`, `iframe`, `object`, `embed`, `input type=image` or SVG `image` that isn't marked decorative (`alt=""`, `role=none`/`presentation`) or hidden by `aria-hidden` turns a page's verdict into *not-representable*, unless some text fails (a failure stands whatever the image holds). An `img` that fails to load but shows its alt text is included. Text drawn by form controls (input values, placeholders, button labels, `textarea`, `select`) is treated the same way. **CSS background images are not**: they are measured as background, which is the point of M2. Any text baked into a CSS background image isn't assessed; each file's `notes` says how many elements have CSS background images. SVG `text` is outside the rule's applicability and is only noted.
6. **Colour emoji** are pictures: their pixels don't follow the text colour. A text node whose emoji paints off the blend line, or doesn't respond to the transparent fill, is flagged.
7. **Large scale.** `model.is_large_scale` unchanged: points rounded to two decimals; bold means a computed weight of 700 or more. Size is the computed `font-size` of the text's parent element.
8. **Rounding.** Composited channels are rounded half up. Chrome's own compositing can differ by a level.
9. **Characters with no ink** (spaces, unless underlined) aren't targets. Whitespace characters are searched without widening, so a neighbour's anti-aliasing doesn't make a space a target.

## What M2 flags (never a silent verdict)

Per text node: `text-shadow`; a text stroke; `-webkit-text-fill-color` different from `color`; `background-clip: text`; a CSS filter, `mix-blend-mode` or mask on the text or an ancestor; nested group opacity; `::first-letter` or `::first-line` styling that differs from the element's (on the parent or any ancestor); text drawn by a form control; text in a scroll container and partly outside its scrolled view (it could be scrolled into view, but it's not in the screenshot); an element painted over the text (hit test); a positioned `::before`/`::after` of an ancestor, with a background, not lifted below the text by z-index, that may overlap it (estimated from its computed offsets and size; if they're unknown, it's assumed to overlap); layout changing when the text is made transparent; the fill not becoming transparent; a colour that can't be parsed; a conversion more than one level from Chrome's swatch; colour emoji; and the blend alarm (step 11). Flags that make the visibility test unreliable (fill, stroke, `background-clip: text`, emoji, scroll containers, unparseable colours) flag the text even when no pixel changed.

Per page: content it can't look inside (interpretation 5); the page size changing between renders.

## Results on the W3C ACT test cases

69 cases: 34 for afw4f7 (1.4.3) and 35 for 09o5cg (1.4.6). 47 expect passed or failed, 22 inapplicable. 66 are approved; 3 come only from the proposed rule versions. Full detail is in `act_results.json`.

| Pre-registered measure | Result |
|---|---|
| **S1**, semantic cases counted wrong (as pre-registered) | **39 of 47 (83.0%)**: below the 90% bar |
| S1, the 4 semantic cases excluded | 39 of 43 (90.7%) |
| **Flagged not representable**, of the 47 passed/failed cases | **4 of 47 (8.5%)**: under the 15% boundary |
| **F**: wrong verdicts on cases M2 didn't flag, ACT set | **4** (all four are the semantic cases); 0 excluding them |

By rule: afw4f7 18 of 23, 09o5cg 21 of 24. Approved cases only: 39 of 44 (S1), 39 of 42 excluding the 2 approved semantic cases. Inapplicable cases recognised: 20 of 22. Over all 69: 59 agree.

For comparison, Experiment 1's model scored 31 of 47 on S1 and flagged 12 of 47.

### Every disagreement (10)

**Semantic condition: M2 fails text W3C passes because it expresses no human language (4; unflagged, so these are the 4 for F).** The colours are right in every one; the rule's exception decides.

- afw4f7 Passed Example 7 (approved): `----=====++++…` in black on #666, 3.66:1 against 4.5:1.
- 09o5cg Passed Example 6 (approved): the same page, against 7:1.
- afw4f7 Passed Example 7 (proposed): a button showing "X", `aria-label="Close"`, #666 on black, 3.66:1.
- 09o5cg Passed Example 6 (proposed): the same "X" button, #666 on white, 5.74:1 against 7:1.

M2's `semantic_condition` notes caught all four (no letters or digits; a short text inside an `aria-label`-named button). They're reports only; they don't change the verdict. The list of semantic cases used for the second S1 figure is fixed in `m2.py` (`SEMANTIC_CASES`), from W3C's own descriptions of the test cases, not from M2's output.

**Text shadows: flagged, as the pre-registration requires (4).** What M2 would have said without the flag, from the per-character results:

- afw4f7 Passed Example 3 (#ccc on the black-hole image, black shadow): lowest character 8.52:1, so it would have passed (right).
- 09o5cg Passed Example 3 (white on the black-hole image, black shadow): 13.68:1, would have passed (right).
- afw4f7 Passed Example 4 (black on #737373, white glow): 4.43:1, would have **failed** (wrong; the glow is what lifts it).
- afw4f7 Failed Example 11 (proposed; #666 on white with four grey shadows): 5.74:1, would have **passed** (wrong; the shadows are what sink it).

So the flag prevented two wrong verdicts and cost two right ones. The blend alarm flagged the first three independently (47% to 56% of glyph pixels off the blend line); it didn't fire on Failed Example 11, whose shadows are a grey close to the text colour.

**Images: flagged, where ACT says inapplicable (2).** afw4f7 and 09o5cg Inapplicable Example 5 each contain only an `img` with `alt="example"`. ACT calls them inapplicable because there's no text node. M2 flags them, as the pre-registration requires for text inside images (interpretation 5). In the 09o5cg copy the attribute is misspelt `scr`, so no image loads and Chrome draws the alt text "example" in the broken-image box; that's flagged too. These aren't among the 47, so they don't touch S1 or F.

### What these cases do and don't exercise

- Gradients (4 cases), the black-hole background image (4), a gradient splitting the background (2), alpha text (2), group opacity (2), shadow DOM (4), user-agent defaults (6), large-scale text at 18pt and 14pt bold (6), disabled widgets and labels (12). Every one of the 12 cases Experiment 1 couldn't represent is now decided, except the 4 with text shadows.
- Nothing comes near a threshold. The closest decided characters are 4.69:1 against 4.5:1 (09o5cg Passed Examples 4 and 5) and 4.48:1 against 4.5:1 (afw4f7 Failed Examples 8 and 10, characters whose ink box touches the white page). The certified bounds weren't tested here either.
- No case uses modern colour functions, dark colour schemes, pseudo-element backgrounds or positioned layers. Those were tested only on my own pages.

## Development pages

57 pages in `dev-pages/`, written by me, generated by `dev-pages/make_pages.py`, with my expected verdict for each criterion in `EXPECTED.json` (written from WCAG's and ACT's definitions, before running each page). They cover gradients (3 pages), CSS background images (3), `::before`/`::after` backgrounds behind and over text (5), dark colour schemes (2), partial layers (2), transparency and opacity (5, including group opacity with and without its own background, nested opacity, and translucent background layers), modern colour functions (7: `oklch`, `lab`, `color-mix`, out-of-gamut `display-p3`, oklch backgrounds, relative colour syntax), large-text boundaries (5: 24px vs 23.9px, 14pt bold, 18.5px bold, weight 600), near-threshold greys (4: #767676, #777777, #595959, and #595959 at 9px weight 300), and 21 pages for flags and traps (text shadow, image of text, filter, blend mode, a veil over the text, `::first-letter`, `background-clip: text`, `textarea`, canvas, emoji, scroll container, underlined link, slotted shadow DOM, `transition: all`, a `currentColor` border, text 2000px down the page, white on white, a disabled group, clipped text, a × close button, and a 12-card page with a header and footer).

Final run (`python3 -I dev_check.py`, outputs `dev_results_143.json` and `dev_results_146.json`): **114 of 114 verdicts match my expectations.** That figure is weak evidence: I wrote the pages, and I changed the model while developing against them (next section). The held-out set is the real test.

## Changes made after seeing results

ACT results were seen during development. In order:

1. **First ACT run: 43 of 47 cases flagged** "layout changed when the text was made transparent". Cause: the transparency stylesheet also targeted `::first-letter` and `::first-line`, and creating those pseudo-elements moved glyphs by 1/64px. Fixed by not targeting them (they inherit the transparent fill anyway). Also, the `::first-letter` check compared `opacity`, which isn't inherited, so it flagged every element with group opacity; removed. After these two bug fixes the ACT summary reached its final figures, and **no later change moved any ACT verdict** (checked by rerunning after each).
2. On my development pages, after seeing results: `background-clip: text` and text inside `textarea` were silently inapplicable or passed (now flagged); one page of mine was wrong (a filter page whose text was invisible; fixed the page); the first alarm ("is the exact text colour painted somewhere?") fired on 9px text and on a thin ×, so it was replaced by the blend-line alarm; the blend line can't see a grey veil over grey text, so the hit test for overlays and the `::before`/`::after` overlap check were added; then colour emoji, scroll containers, and the swatch-based *undecided* for one-level conversion differences.

## Limitations

- **The semantic condition** isn't modelled. On the ACT set it accounts for every unflagged wrong verdict. Icon glyphs on real pages will fail the same way.
- **Images flag whole pages.** A page with any visible, non-decorative image is not representable unless some text fails. On real pages that will be common. CSS background images aren't flagged (interpretation 5), so text inside them isn't assessed.
- **Overlay detection is heuristic.** Hit testing finds elements but not pseudo-elements; the `::before`/`::after` check estimates their boxes and approximates paint order (stacking contexts aren't modelled). The blend alarm covers coloured overlays and filters, but not a neutral veil over neutral text. A translucent overlay drawn some other way (for example by a `box-shadow` spreading over the text, or a pseudo-element on a non-ancestor) could be missed.
- **Visibility** is per character, from one transparent render of all text at once. Overlapping text from different nodes, animations, videos and anything that changes between screenshots can confuse it. Content in scroll containers outside their scrolled view is flagged, not scrolled.
- **The search region** for a character's ink is its layout box widened 1px sideways and 3px vertically. Glyphs that overhang further (some italics, large swashes) may be clipped; neighbouring glyphs' anti-aliasing can widen a box by a pixel.
- **Opacity and colour rounding** can move channels by a level (interpretations 4 and 8). The swatch check makes the conversion's own rounding *undecided* where it matters, but compositing rounding isn't covered.
- **One browser, one platform**: Chrome 158 on Linux, grayscale anti-aliasing, fonts installed here. ACT's own text says results depend on the browser.
- **Forced colours, user stylesheets, zoom, print and hover/focus states** aren't rendered.
- **Inputs to `model.py`** are 8-bit sRGB colours and a computed font size. The Lean soundness theorems cover only `ratio_verdict`'s interval arithmetic; nothing about rendering is proved.

## Honour-system note

I was told not to open, list or read anything under `/home/claude/wcag-lean/experiments/contrast2` or `/tmp/rev`, which hold the held-out set. I didn't. My scratch files were under `/tmp/m2probe`. That's an instruction, not a technical barrier, and is recorded as such, as the pre-registration says.
