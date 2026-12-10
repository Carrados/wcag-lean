> **Correction (independent review, 10 Dec 2026).** The post-run change to the pixel method is described below as moving one case, in the method's favour. The reviewer rebuilt the original method and found it moved five cases: three for the better and two (the approved symbol-string page, under both rules) for the worse. The change is still correct by ACT's definition of the ink box. See `REVIEW.md`, objection 6.

# Experiment 1: harness notes (Agent B)

How the Chrome harness works, every interpretation it makes, and what it found. Read with `../EXPERIMENT-1.md` (pre-registered) and `harness.py`.

Run: `python3 harness.py <path to w3c/wcag-act-rules checkout>`. It writes `raw_results.json` (every case, every text item, every input and finding) and `cases.json` (the modelled items' inputs and verdicts, for generating Lean instances), and prints the summary below.

Environment: Google Chrome, headless, through Playwright; viewport 1280 by 800; device scale factor 1. ACT data at commit `72ae72097aef`.

## Test cases

There are 69 ACT test cases for the two rules: 34 for afw4f7 (SC 1.4.3) and 35 for 09o5cg (SC 1.4.6). Of these, 47 expect *passed* or *failed* and 22 expect *inapplicable*. The pre-registration said 68. The extra case is a proposed-version duplicate. Three cases come only from the proposed rule versions (`approved` is empty in ACT's data). They're included and reported separately below.

The pages are served from a local web server at `/WAI/content-assets/wcag-act-rules/`, so their absolute asset paths (for example the black-hole image) resolve as they do on w3.org.

## Two methods, kept independent

**M, the model method (what is under test).** For each applicable text node, the inputs of the simple rendering model are taken from Chrome's computed styles:

- the text colour, composited
- the background, built by walking up the ancestor chain in the flat tree (shadow DOM included) and compositing each ancestor's `background-color` from the inside out, with group `opacity` applied at each level, over a white canvas
- the font size in CSS px, and whether the computed font-weight is 700 or more

The verdict comes from `model.py` (Agent A's Python mirror of the Lean model), through `verdict_143` or `verdict_146`. The harness doesn't compute model verdicts itself.

**P, the pixel method (the reference).** ACT's own definitions, applied to painted pixels, using no model code:

- *Foreground pixels* are the pixels that change when the CSS `color` property changes. The harness wraps each text node in a span, then screenshots the page with the span's colour set to black and to white. Pixels that differ are foreground. This includes antialiased pixels and any shadow drawn in `currentColor`, as ACT's definition implies.
- *Visible* means making the text transparent changes some pixel.
- The *bounding box* is the ink box: the smallest rectangle containing the character's foreground pixels, plus one pixel on every side. To find a character's ink, the search covers its layout rectangle, widened 1px sideways and 3px vertically.
- *Background pixels* are the non-foreground pixels in that box, taken from the unmodified page.
- The *highest possible contrast* is taken between the darkest and brightest pixels of the two sets. Every character must reach the threshold.

## Applicability, as implemented, and where it had to be interpreted

- Text nodes in the flat tree whose parent is an HTML element. Text in SVG is excluded, as the rule says.
- Whitespace-only text nodes are skipped. Text inside `script`, `style`, `title`, `head`, `noscript` and `template` is skipped.
- **Disabled ancestor.** An ancestor that matches `:disabled`, or that has `aria-disabled="true"` and a widget or group role (a closed list in `harness.py`) or is a native interactive element. *Interpretation:* "inheriting semantic group or widget" is approximated by that list.
- **Disabled label.** Elements referenced by `aria-labelledby` of a disabled widget, or the `labels` of a disabled form control, and their descendants. *Interpretation:* the full "used in the accessible name" relation is approximated by those two routes.
- **Visibility (method M).** Geometric only: the text has a non-empty box, its parent isn't `visibility: hidden`, and the box overlaps the scrollable document. *Interpretation:* this deliberately doesn't use ACT's pixel-based definition of visible, because method M is meant to show what a style-only model can do. Consequence: white-on-white text counts as visible to M. See Inapplicable Example 3 below.
- **The rule's semantic exception** (text that is purely decorative or "does not express anything in human language") is **not implemented**. Neither method has any language detection. Adding a heuristic after seeing the results would have been tuning, so it wasn't done.
- The case verdict is *failed* if any applicable item fails, *not-representable* if any applicable item can't be modelled and none fails, *undecided* if any item is undecided and none fails, *inapplicable* if there are no applicable items, and otherwise *passed*.

## What method M flags as not representable

The harness never drops an item silently. An item is not representable if any of these hold:

- a background image or gradient on any ancestor
- `text-shadow`
- a CSS filter, `mix-blend-mode` or `backdrop-filter` on any ancestor
- a text stroke
- `-webkit-text-fill-color` differing from `color`
- a fully transparent foreground
- a non-ancestor element beneath the middle of the text (found with `elementsFromPoint`) that has a background, or is an image, video, canvas, SVG or iframe

## Tolerances (fixed before the first run, never changed)

- Background: the style-model background and the most common background pixel must differ by at most **8** in every channel.
- Foreground: the style-model foreground and the "solid glyph colour" (the foreground pixel furthest from that background colour) must differ by at most **16** in every channel.

## One change made after the first run

During development, method P disagreed with W3C on afw4f7 Passed Example 7 in a way that turned out to be a harness bug. The first version used the character's *layout* box plus one pixel, which on a 16px line pokes into the page's white margin above and below the paragraph, so white pixels were counted as background. That contradicts ACT's definition, which uses the box around the character's *visible pixels*. It was fixed by switching to the ink box.

This changed **method P only**. Method M, the tolerances and the model are unaffected. Under the original layout-box version, P agreed with W3C on 42 of 47 decidable cases; after the fix, 43 of 47. This is recorded because the fix was made after seeing results.

## Results (real `model.py`; both rules)

| | afw4f7 (1.4.3) | 09o5cg (1.4.6) | Combined |
|---|---|---|---|
| Test cases (passed or failed; inapplicable) | 34 (23; 11) | 35 (24; 11) | 69 (47; 22) |
| **S1** model verdict equals expected, all passed or failed cases | 14/23 (60.9%) | 17/24 (70.8%) | **31/47 (66.0%)** |
| S1, only cases the model decided | 14/16 | 17/19 | 31/35 (88.6%) |
| **S2** style colours match painted pixels, modelled items | 17/17 | 20/20 | **37/37 (100%)**; largest difference 0 (background) and 1 (foreground) |
| **S3** undecided because of the bounds | 0/23 | 0/24 | **0/47** |
| **Boundary:** cases not representable | 7/34 (20.6%) | 5/35 (14.3%) | **12/69 (17.4%)**, under one third |
| Inapplicable cases recognised (M) | 10/11 | 10/11 | 20/22 |
| Reference: ACT pixel method equals expected | 21/23 | 22/24 | 43/47 |

Approved cases only (66): S1 is 31/44. The 3 proposed-only cases: S1 is 0/3.

A verdict recomputed from the painted pixel colours agrees with the model's verdict on all 37 modelled items.

### Read against the pre-registration

- **S1 fails as written** (66.0%, against a 90% bar). Every disagreement is explained below, and none is a case where the model, having decided, used wrong inputs.
- **S2 passes**: 100%, with essentially zero colour error.
- **S3 passes**: no case was undecided because of the bounds.
- **The boundary condition is not triggered**: 17.4% of cases can't be represented, under the one-third line.

### Every disagreement between model and expected (16)

**Not representable (12 cases), so no verdict, by design.** Each involves a feature the model has no inputs for:

- background gradients: afw4f7 Passed 2 and Failed 2; 09o5cg Passed 2 and Failed 2
- a background image: afw4f7 Passed 3 and Failed 3; 09o5cg Passed 3 and Failed 6 (the black-hole image; Passed 3 also has a text shadow)
- a gradient in `background-image` splitting the background: afw4f7 Failed 7; 09o5cg Failed 10
- a text shadow: afw4f7 Passed 4 and Failed 11 (Failed 11 is proposed-only)

In every one of these, method P reproduces W3C's expected verdict. So the pixel definitions handle what the style model can't.

**Model decided, and disagreed (4 cases).** All are the rule's semantic exception for text that "does not express anything in human language":

- afw4f7 Passed Example 7 (approved): the string `----=====++++…` in black on #666, ratio about 3.7 against 4.5. W3C passes it as non-language text; the model fails it.
- afw4f7 Passed Example 7 (proposed): a button whose visible text is "X", #666 on #000. Same exception.
- 09o5cg Passed Example 6 (approved): the symbol string in black on #666, against 7:1. Same.
- 09o5cg Passed Example 6 (proposed): the "X" button, #666 on white. Same.

The pixel method fails these too, for the same reason. These aren't rendering errors: the colours were right (S2), and the gap is a *semantic* obligation (1.4.3's human-language exception) that neither method attempts.

**Inapplicable cases the model got wrong (2).** afw4f7 and 09o5cg Inapplicable Example 3: white-on-white text with `aria-hidden`. ACT calls it not visible, because its pixels don't change when it's made transparent. Method M uses geometric visibility, so it sees the text and fails it. Method P recognises it as not visible.

### Not-representable reasons, counted by item

| Reason | Items |
|---|---|
| background image or gradient behind text | 10 |
| text-shadow | 4 |

Some items have both. Nothing else was triggered in these test cases.

Items excluded as inapplicable, by reason:

| Reason | Items |
|---|---|
| disabled ancestor | 10 |
| disabled label | 4 |
| not visible by geometry | 4 |
| parent not an HTML element (SVG) | 2 |

## Known limitations

- These are small, deliberately built test pages with simple fonts. Real pages bring web fonts, positioned layers, overflow clipping, transforms and animation, none of which the test cases exercise.
- The colour-change method for foreground pixels assumes changing `color` doesn't change layout, and that nothing animates between screenshots. Both hold here; neither is checked in general.
- The `elementsFromPoint` check samples only the middle of the text box, so a layer under part of the text could be missed.
- The ink-box search can pick up a neighbouring character's overhang at the edges. This made no difference here.
- Pseudo-element content (`::before`, `::after`) isn't in a text node, so it's out of scope for both rules and for this harness.
- Font fallback: Failed Example 8 (1.4.3) and Failed Example 11 (1.4.6) ask for Helvetica, which isn't installed, so Chrome substituted a font. The verdicts didn't depend on it.
