# Experiment 2: held-out pages and expected outcomes

Written by the independent reviewer on 10 December 2026, before any Experiment 2 code exists. The builder must not see this folder until after the run.

## How the outcomes were decided

- **Rules.** ACT afw4f7 (SC 1.4.3: 4.5:1, or 3:1 for large-scale text) and 09o5cg (SC 1.4.6: 7:1, or 4.5:1 for large-scale text). These are the definitions at ACT commit `72ae720`. A page *fails* if any applicable character fails. It is *inapplicable* if no text is visible.
- **Colour.** Colour is the *specified* colour, as WCAG's notes direct. The Understanding document for 1.4.3 says to use "the foreground and background colors obtained from the user agent, or the underlying markup and stylesheets, rather than the text as presented on screen". The contrast-ratio definition says contrast "can be evaluated with anti-aliasing turned off". Anti-aliased pixels are not used. Where ACT's pixel-based definitions would give a different answer, I say so.
- **Background.** The background is what is actually painted behind each character: the canvas, ancestors, pseudo-elements, other layers, gradients and images. Each character is judged against the background behind it.
- **Arithmetic.** Ratios use WCAG 2.2's relative luminance (threshold 0.04045, coefficients 0.2126, 0.7152 and 0.0722). They are computed with Python's `decimal` at 50 digits, from the 8-bit sRGB values.
- **Other colour formats.** `oklch()` and `lab()` were converted to luminance with the CSS Color 4 conversions. For a neutral grey both are exact: OKLab gives Y = L³, and CIE Lab gives Y = ((L+16)/116)³. Chrome paints both as 8-bit sRGB. That rounding is checked too, and it changes no verdict.
- **Large-scale text.** WCAG's normative definition is at least 18pt, or at least 14pt and bold. CSS fixes 1pt as 4/3px. Bold means a computed `font-weight` of 700 or more, as in ACT.
- **What I checked in Chrome.** For each page I ran headless Chrome (viewport 1280 by 800, scale 1). I read the computed colours and the painted background under the characters. I also checked whether the text is visible, by making it transparent and comparing screenshots.

## Expected outcomes

| Page | Tests | SC 1.4.3 | SC 1.4.6 | Ratio (how) |
|---|---|---|---|---|
| 01-dark-scheme | dark canvas from `color-scheme` | passed | passed | 18.73:1. White text (user agent's CanvasText) on Chrome's dark canvas, #121212. |
| 02-pseudo-bg | `::before` background behind text | passed | passed | 21:1. #FFF on #000, the pseudo-element's background. |
| 03-partial-sibling | layer behind part of the text | failed | failed | #777777 on #000 is 4.69:1 (about the first ten characters). #777777 on #FFF is 4.48:1 (the rest). |
| 04-oklch | `oklch()` colour | passed | failed | 6.00:1. Y = 0.5³ = 0.125 on white. Chrome paints #636363, which gives 6.01:1. |
| 05-thin | thin 9px, weight 100, just over 7:1 | passed | passed | 7.0047:1. #595959 on #FFF. Specified colours. |
| 06-clip | text hidden under a layer, and white on white | inapplicable | inapplicable | No visible text. Making it transparent changes no pixel. |
| 07-near-threshold | #767676 and #777777, one paragraph each | failed | failed | 4.5422:1 and 4.4781:1 on #FFF. The second paragraph fails 4.5. |
| 08-semibold | bold just under 14pt | failed | failed | 3.03:1. #949494 on #FFF. 18.66px = 13.995pt, so the text is not large. |
| 09-gradient | linear gradient behind text | failed | failed | Worst characters: #FFF on #AAA, 2.32:1. |
| 10-bg-image | background image, no background colour | passed | passed | 15.91:1. #FFF on #222 (an SVG data URI, solid #222222). |
| 11-near-pass | #767676 alone | passed | failed | 4.5422:1 on #FFF. |
| 12-large-24px | exactly 18pt, normal weight | passed | failed | 3.0335:1. #949494 on #FFF. 24px = 18pt, so the text is large. |
| 13-large-23_99px | just under 18pt, normal weight | failed | failed | 3.0335:1. 23.99px = 17.9925pt, so the text is not large. |
| 14-lab | `lab()` colour | passed | failed | 6.46:1. Y = (56/116)³ = 0.1125 on white. Chrome paints #5E5E5E, which gives 6.48:1. |

Totals: 1.4.3 has 7 passed, 6 failed and 1 inapplicable. 1.4.6 has 4 passed, 9 failed and 1 inapplicable.

## Reasons, page by page

1. **01-dark-scheme.** The author sets no colours, only `<meta name="color-scheme" content="dark">`. Chrome then paints its default text colour, white, on a #121212 canvas. User-agent defaults pass. ACT's Passed Example 8 treats default colours the same way. Another browser's dark canvas (Firefox uses #1C1B22) would change the ratio, but not the verdict.
2. **02-pseudo-bg.** White text sits on the black background of an absolutely positioned `::before` with `z-index: -1`. That background is author-specified and painted behind every character.
3. **03-partial-sibling.** An absolutely positioned black box covers only the first 90px. In Chrome, the box ends at x = 98px, so about the first ten characters ("Some text in") sit on black. Every later character is on white at 4.48:1. That fails 4.5, so it fails 7 too.
4. **04-oklch.** A neutral grey. It clears 4.5 and falls short of 7 by a wide margin.
5. **05-thin.** The specified colours give 7.0047:1, so the page passes both. The margin is 0.07%. **Note:** ACT's pixel definition would fail this. The thin 9px glyphs never reach their specified colour; in Experiment 1 the worst character measured about 3.3:1. WCAG's notes say to use the specified colours, so I use them. A tool that reads pixels will disagree, and the reason is a difference of definition, not an error.
6. **06-clip.** The paragraph has `z-index: -1`, so the black block painted after it covers the top of the text. The rest is white on the white canvas. No pixel changes when the text is made transparent. Under ACT's definition the text is not visible, so it is inapplicable. This is like ACT's Inapplicable Example 3.
7. **07-near-threshold.** The first paragraph passes 4.5 and the second fails it. So the page fails 1.4.3. Neither reaches 7, so it fails 1.4.6. Per text node, for 1.4.3: first passed, second failed.
8. **08-semibold.** 18.66 × 3/4 = 13.995pt, which is under 14. So the bold text is not large, the threshold is 4.5, and 3.03 fails. **Boundary note:** WCAG's Understanding says 14pt is "approximately 18.5px". That is not normative, and the normative definition is exact. A tool that rounds points to two decimals, as Experiment 1's model did, would call this large and pass it. I don't count this as genuine ambiguity.
9. **09-gradient.** The gradient runs from #000 to #AAA across the inline block. The first characters are on #000 (21:1). The last third is on #AAA (2.32:1), which fails both thresholds under any reading of how to handle gradients.
10. **10-bg-image.** The only background is a `background-image`. Every pixel of it is #222222.
11. **11-near-pass.** #767676 is the lightest grey that passes 4.5:1 on white. It needs exact arithmetic to the second decimal. ACT's pixel method fails it at 16px; Experiment 1's harness measured a worst character of 4.23. Specified colours pass it.
12. **12-large-24px.** 24px is exactly 18pt, so the text is large. 3.0335 clears 3:1 by 1%. For 1.4.6, large text needs 4.5:1, so it fails.
13. **13-large-23_99px.** 23.99px is 17.9925pt, under 18pt, so the text is not large. The threshold is 4.5, and 3.03 fails. This pairs with page 12. A model that rounds to two decimals in points still gets this one right (17.99), but would wrongly call 23.994px large.
14. **14-lab.** A neutral CIE Lab grey. Chrome reports the computed colour as `lab(40 0 0)`, so a parser that expects only `rgb()` will fail on it.

## Where WCAG is ambiguous

No page's verdict depends on a genuine ambiguity, as I read it. Three are close, and a tool may defensibly diverge on them:

- **05-thin and 11-near-pass.** Specified colours and ACT's pixel method disagree. I followed WCAG's notes, as instructed. Experiment 2 should report its score both ways if its model reads painted pixels.
- **08-semibold.** Understanding's "approximately 18.5px" against the exact normative definition. I followed the normative text.
- **01-dark-scheme.** The ratio depends on the browser. The verdict does not.

## File hashes (SHA-256), to show the pages are unchanged at run time

```
f83855deef335e689059c4e5340bb9b9bf409ee3b12cf926871716236f32d44c  01-dark-scheme.html
de574682892fc992129fb876ba123eb839363d7533581748f048a1f9df7f8360  02-pseudo-bg.html
327708c8cff1d0bab122593b65c53c1fad6880b78499f57646c3894392be5762  03-partial-sibling.html
75cb551ab5f17f01adde9b24e539b47450e02479512bd4d8297150b56bfcbb2e  04-oklch.html
1d131cd3a461b948bf6c0079b1167d7879cc0ca941a5df9da5b8e8517f6d75ba  05-thin.html
824b402999c0aefe74713ac03da7ef796516b2aade57fe1377c20cd2b39dc2da  06-clip.html
682cdf0b79e7489b061955f79185315d5c85643f989cd906e3ecca1c7036ed04  07-near-threshold.html
436fba3b01a023e32b77517e11fb7ab75710d093f2e6b7ccc1c381b81a576629  08-semibold.html
7133f644c25b5246efec02f79f0e2483e3d510cea5b4b994d738389759a2d24f  09-gradient.html
e16e7c744adb44994002c313011b3126fe1b0ab54f8ee951d1e2cab1a190b4ba  10-bg-image.html
7c05b8fc55a7296dba94998f36a34e952464d1fd88450a3c528db592e9085e65  11-near-pass.html
8f35b0f9abbbf2622e0eba87ddde5f78e77ed87c151cfa4e1704f545cde173f2  12-large-24px.html
55e80fcf854a1c27f7e574f86b834a6ee8b905a2dea13556c35882768ed5e37d  13-large-23_99px.html
5dd62fd30f930c9ebe377df09a91fbcf4f6e884c53c74c3942281a8cf034e3ce  14-lab.html
```
