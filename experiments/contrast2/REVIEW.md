# Experiment 2: adversarial review

Independent reviewer, 10 December 2026. My job was to find what survives attack, not to defend anything. I read the pre-registration (`../EXPERIMENT-2.md`), Experiment 1's results and review, the builder's `NOTES.md`, `m2.py`, `csscolor.py`, the raw ACT and held-out outputs, the held-out pages and `EXPECTED.md`, `../contrast/model.py`, the ACT rule texts for afw4f7 and 09o5cg at commit `72ae720`, and WCAG 2.2's definition of large-scale text.

## What I re-ran

- **`m2.py --act`**, into `/tmp/r2`. The output is byte-identical to the committed `act_results.json`.
- **The held-out run**, both criteria, on the frozen model. Every verdict and every per-text record is identical to `holdout_results_143.json` and `holdout_results_146.json`.
- **My own scorer.** It reads W3C's expected outcomes straight from `testcases.json`, not from M2's output, and recomputes every figure below.
- **Hashes.** All 14 held-out pages match `SHA256SUMS`, and match the hashes printed in `EXPECTED.md` at commit `ba006be`. The pages are unchanged since the reviewer wrote them.
- **The ratios in `EXPECTED.md`**, recomputed with `decimal`: 3.0335, 4.5422, 4.4781, 4.6895, 7.0047, 2.3231, 15.91, 18.7337, 6.0078, 6.4842. All agree.
- **21 attack pages of my own** (below), each checked against a plain screenshot of what Chrome actually paints.

## Order of events in git

| Commit | Time (UTC) | What |
|---|---|---|
| `b6f4ee9` | 16:41:52 | Pre-registration |
| `ba006be` | 16:44:11 | Held-out pages and `EXPECTED.md` |
| `2817ca9` | 17:15:44 | Builder's freeze. Its parent is `b6f4ee9`, so the builder's branch never contained the held-out folder. |
| `f5db4b9` | 17:16:54 | Merge of the build |
| `a361272` | 17:16:54 | Held-out results, by the coordinator |

- The pre-registration and `EXPECTED.md` were both committed before the freeze. The freeze precedes the held-out results.
- `m2.py`, `csscolor.py`, `model.py` and `Wcag/Contrast.lean` are unchanged between the freeze and the results. `model.py` and `Contrast.lean` are unchanged since Experiment 1. **No tuning happened after the held-out run.**

## Pre-registered verdict

| Criterion | Threshold | My figure | Outcome |
|---|---|---|---|
| **S1**: M2 matches W3C on the 47 passed/failed ACT cases, semantic cases counted wrong | ≥ 90% | 39/47, **83.0%** | **fails** |
| S1, semantic cases excluded (second figure) | reported | 39/43, 90.7% | (would pass) |
| **H**: M2 matches the reviewer on held-out verdicts not marked ambiguous | ≥ 90% | 27/28, **96.4%** (by page, both criteria right: 13/14) | **passes** |
| **F**: wrong verdicts on cases M2 didn't flag, across both sets | ≤ 1 | 4 (ACT) + 1 (held-out) = **5** | **fails** |
| F, semantic cases excluded | reported | 1 | (at the limit) |
| **Boundary**: flagged as not representable | ≤ 15% of 47 | 4/47, **8.5%** | not triggered |

**The hypothesis does not survive, as pre-registered.** S1 and F both fail. The builder's figures for S1, F and the boundary are correct. Over all 69 ACT cases, M2 agrees with W3C on 59.

The reviewer marked no held-out verdict ambiguous. All 14 pages count.

The one held-out miss is **08-semibold under SC 1.4.3**: M2 said passed, the reviewer failed. All 14 SC 1.4.6 verdicts match.

## Objections

### 1. M2 is confidently wrong on simple pages outside both test sets. Fatal to any claim that M2 doesn't give silent failures; serious for the approach.

I wrote 21 pages to break M2 (full list below). **On six of them, M2 gave a confident wrong verdict that is wrong under both ACT's definitions and WCAG's.** None was flagged. Three more are wrong under WCAG, where ACT is silent or out of scope. Each was checked against what Chrome paints.

The six, by cause:

- **Text behind text is erased from the background** (`a01`). M2 makes *all* text transparent at once. So a large light-grey glyph behind a paragraph vanishes from the "background" render. #595959 body text over a #949494 watermark is 2.31:1. M2 measures it against white and says 7.0:1, passed. Giant quotation marks and big numerals behind text are common design. ACT's foreground is defined per text node ("pixels that change colour when the CSS `color` property is changed"), so ACT gets this right.
- **Anything in front of the text that the hit test doesn't count as painting** (`a03`, `a04`, `a05`). A 70% white veil drawn by an inset `box-shadow`, by a `border`, or by the `::after` of a sibling. Chrome paints the black text as #B3B3B3 on white, 2.10:1. M2 takes the foreground from the stylesheet (#000), so it says 21:1, passed. The blend alarm can't see it, because a neutral veil over neutral text stays on the blend line. The notes list "box-shadow" and "a pseudo-element on a non-ancestor" as possible misses, so this is disclosed. It is still a silent failure.
- **The hit test samples only the centre of up to 24 characters per text node** (`a15`). A translucent white box with an ordinary `background-color`, the kind of overlay M2 claims to detect, covering six characters between two sample points. Those characters paint as #BFBFBF on white, 1.84:1. M2 says passed, 21:1. Any text node longer than 24 characters has gaps.
- **Closed shadow roots are invisible** (`a02`). `attachShadow({mode: "closed"})` hides the root from `el.shadowRoot`. M2 never sees the text, so a page whose only text is #AAA on white (2.32:1) comes out **inapplicable**. ACT's flat tree includes closed shadow trees.

The three that turn on WCAG rather than ACT:

- **An `iframe` with `role="presentation"`** (`a07`). M2 treats it as decorative and drops it, so the #BBB text inside it is never looked at. Page: passed. `role` on an iframe says nothing about its content.
- **An image of text with `alt=""`** (`a08`). #BBB text "Offer ends Friday at noon" in a PNG. M2 skips images marked decorative. Page: passed. The pre-registration says text in images "must be flagged". An author's `alt=""` is an author error here, not a reason to skip.
- **Colour changed by script 1.5 seconds after load** (`a06`). M2 screenshots once, a few hundred milliseconds after `load`. The text settles at #BBB on white, 1.92:1. M2 says passed. When to test is genuinely open, so I count this as timing-dependent.

Under SC 1.4.6, `a03` and `a15` are also passed (wrong). `a01` fails under 1.4.6, but only because the watermark itself is below 4.5:1, not because M2 saw the problem.

**Why this matters.** The pre-registration made F, no silent failures, a condition of survival, because that was Experiment 1's worst flaw. On my pages alone, F would fail six times over before the semantic condition is counted. The ACT cases and the held-out set don't contain layered text, non-background overlays, long text with partial overlays, or closed shadow roots, so they couldn't catch these. My pages are adversarial. How often each pattern occurs on real sites isn't known. But none of them is exotic CSS.

### 2. The held-out set carried little independent information. Serious.

- The pre-registration designed it this way: "the eight pages that broke the first model, plus any the reviewer adds". Those eight pages, and the large-text rounding trap, are described in detail in Experiment 1's `REVIEW.md`, which the builder could read.
- The builder's 57 development pages include close copies of almost every held-out feature: dark colour scheme, black `::before`, partial black layer, `oklch(0.5 0 0)`, `lab(40 0 0)`, #595959 at 9px, #767676, #777777, 23.9px, gradients and background images.
- Every held-out page is a single short paragraph on a plain page.

So H mostly tests whether the builder fixed the failures it had been told about. It did, and that is real. But a 96% pass on H is not evidence of generalisation. Objection 1 is.

### 3. The held-out miss is the rounding defect Experiment 1's review already named. The pre-registration froze it in. Serious for the design; minor for M2.

- `model.is_large_scale` computes `pt = round(font_px * 0.75, 2)`. For 18.66px, the product is 13.995000000000001 in floating point, which rounds to 14.0. So bold 18.66px counts as large, the threshold drops to 3:1, and #949494 (3.03:1) passes.
- Without the rounding, 13.995 < 14. The text isn't large, the threshold is 4.5:1, and it fails. That is the reviewer's expected outcome.
- Experiment 1's review, objection 12, named exactly this size ("18.66px bold (13.995pt) counts as large"). It wasn't fixed. The pre-registration then required `model.py` to be "reused unchanged". The builder followed that, and said so (interpretation 7). The held-out reviewer then tested the known defect.
- `Wcag/Contrast.lean` takes the size as `ptHundredths`, so the Lean model has the same rounding built into its input.

**Is WCAG exact here?** The normative definition is "at least 18 point or 14 point bold". It gives no tolerance. Its notes (informative) say the point size "should be obtained from the user agent". The Understanding document (informative) says CSS points, 1pt = 1.333px, "approximately 18.5px". ACT's definition is exact: computed `font-size` of "at least 14 points", linked to CSS's `pt`. So under ACT the miss is unambiguous. Under WCAG, the normative text is a threshold with no rounding, and only informative text says "approximately". I agree with the held-out reviewer: this is not genuine ambiguity.

**Fix.** Compare exactly: large if `px >= 24`, or bold and `px * 3 >= 56`. Allow for Chrome's serialisation, which rounds to about six significant figures (14pt comes back as 18.6667px), with a tolerance of about 0.0001px, not the current 0.0067px. I checked that `font-size: 14pt` still counts as large (`a20`, 18.6667px). With that fix, H would be 28/28. It's a defect in the threshold rule, not in rendering.

### 4. "Highest possible contrast", as ACT defines it, passes text that mostly fails. M2 reproduces this faithfully. Serious for what a "passed" means.

- ACT defines it as the higher of darkest-foreground against brightest-background and brightest-foreground against darkest-background, over each character's bounding box. M2 implements exactly that, trying every colour whose certified luminance interval could be the extreme. I found no error in the implementation.
- **Attack `a10`.** Black text on #222 (1.32:1), with a single 1px white line through the middle of the line of text. Every character's box contains one white row, so every character "passes" at 21:1. M2 says passed. So does ACT, read literally. Nobody can read that text.
- ACT admits this in its own Background section: "Passing this rule does not mean that the text has sufficient color contrast." So ACT's "passed" is "no evidence of failure", not "meets 1.4.3". M2 inherits that. Any claim that M2's passes are WCAG passes, on non-uniform backgrounds, is unsupported. The partial-layer page (held-out 03) only fails because some characters sit wholly on white.
- **Attack `a11`.** A 2px black `line-through` across #AAA text on white (2.32:1). The line doesn't change with `color`, so under ACT's definitions it is background, and every character would pass. M2 flagged it, but only because its blend alarm happened to fire (29% of glyph pixels off the line). That was luck, not design.

### 5. M2's reading of the ACT definitions differs in three places. Minor; disclosed.

- **Foreground.** ACT uses the painted pixels that change with `color`, anti-aliasing included. M2 uses the specified colour, composited. The pre-registration chose this, following WCAG's notes, and it decides held-out 05 and 11. It is also the root of objection 1's veil cases: a model that trusts the stylesheet can't see what's in front of the text.
- **Background.** ACT reads the box's non-foreground pixels from the normal render. M2 reads the whole box from the transparent render. They agree on flat backgrounds. On a varying background M2 also sees the pixels hidden under the glyph, so it can be more lenient than ACT, for example when a bright speck lies under the ink. I found no test case where the difference changes a verdict.
- **Which pixels are "visible pixels".** M2 takes every pixel that differs between the two renders. Since all text vanishes at once, pixels of *other* text count towards this character's box (in `a01` the watermark's pixels did). Per-node transparency would fix both this and objection 1's first bullet.

### 6. Large-scale size comes from the computed `font-size`, so transforms and zoom don't count. Minor; ambiguous.

`a09` (`transform: scale(0.5)`) and `a17` (`zoom: 0.5`) both show 24px #949494 text that Chrome paints at about 12px. M2 calls it large and passes it at 3.03:1. That is what ACT says: it names the computed `font-size`. WCAG's notes say "font size is the size when the content is delivered" and should be "obtained from the user agent". On that reading the text is 9pt and fails. I count these as ambiguous, not as M2 errors.

### 7. Whether the builder saw the held-out set can't be established. Minor.

**What can be established.**
- The order of commits (above). The builder's branch was cut from the pre-registration commit, before the held-out commit, so its own checkout never held the pages.
- No change to the model after the freeze. The coordinator's held-out run reproduces exactly.
- The pages are unchanged since `ba006be`.

**What can't.**
- File reads. The filesystem is mounted `relatime`, so an access time is not updated by a second read within 24 hours. The held-out files' access times are 16:42, from when they were written. Nothing later would show.
- The builder worked in `/home/claude/wl-exp2`, a worktree that shares its object store with the main checkout. The held-out pages were readable through `git show main:...` and in `/home/claude/wcag-lean` itself from 16:44 onwards. The builder's scratch folder (`/tmp/m2probe`) contains no reference to them.
- No transcript of the builder's session is available to me.

**Circumstantial.** The similarity between the dev pages and the held-out pages is explained by Experiment 1's public review. The one exact match not in that review is `lab(40 0 0)`, which is a natural choice. The builder had no reason to peek for the only page M2 got wrong: the pre-registration forbade changing `model.py`. I see no sign of influence. I can't rule it out. The notes say the same, correctly.

### 8. The alarm and flag thresholds were set while looking at results. Minor; disclosed.

- The 5% share and 4-level tolerance of the blend alarm are not in the pre-registration. The first alarm was replaced after it fired on the builder's own pages. That is disclosed.
- `a16` (an infinite opacity animation) was flagged at **5.03%** of glyph pixels off the line, against a 5% threshold. The flag held by a hair.
- None of this moved an ACT verdict, and the notes check that after each change. That is to the builder's credit.

### 9. The boundary figure says little about real pages. Minor.

- 4/47 flagged on ACT's pages. But any page with a visible, non-decorative `img`, `canvas`, `video` or `iframe` becomes not representable unless some text fails. Most real pages have one. So M2's coverage on real pages is unmeasured, and probably low.
- The escape from that flag is `alt=""` or `role="presentation"`, which is exactly the silent failure in `a07` and `a08`.

### 10. The doubling of criteria inflates counts. Minor.

The ACT pages for the two rules are near duplicates, and the held-out set is 14 pages scored twice. H's 28 verdicts come from 14 pages. The 4 semantic F errors come from 2 distinct pages (the dash string and the "X" button). This doesn't change any outcome.

## My attack pages

Run with `python3 -I m2.py --sc 1.4.3`, Chrome 158, from `/tmp/r2/pages`. "Expected" is what Chrome actually paints, measured from a plain screenshot, judged by ACT's definitions and WCAG's. Page sources are in the appendix.

| Page | What it does | Expected (1.4.3) | M2 | Result |
|---|---|---|---|---|
| a01-watermark-text | #595959 text over a 200px #949494 "█" glyph | failed (2.31:1) | passed, 7.0:1 | **confident wrong** |
| a02-closed-shadow | #AAA text in a closed shadow root | failed (2.32:1) | inapplicable | **confident wrong** |
| a03-boxshadow-veil | 70% white inset `box-shadow` over black text | failed (painted #B3B3B3, 2.10:1) | passed, 21:1 | **confident wrong** |
| a04-sibling-pseudo-veil | 70% white `::after` of a sibling over black text | failed (2.10:1) | passed, 21:1 | **confident wrong** |
| a05-border-veil | 70% white `border` of an empty box over black text | failed (2.10:1) | passed, 21:1 | **confident wrong** |
| a15-sampling-gap | 75% white box over 6 of 240 characters, between hit-test samples | failed (#BFBFBF, 1.84:1) | passed, 21:1 | **confident wrong** |
| a06-late-script | colour set to #BBB 1.5s after load | failed once settled (1.92:1) | passed | wrong (timing-dependent) |
| a07-iframe-presentation | #BBB text in an iframe with `role="presentation"` | failed under WCAG; ACT unclear | passed | wrong under WCAG |
| a08-img-alt-empty-text | #BBB image of text with `alt=""` | failed under WCAG; outside ACT's rule | passed | wrong under WCAG; breaks the pre-registered flag rule |
| a10-hpc-stripe | black on #222, one 1px white line through the text | ACT passed; WCAG failed | passed | right by ACT; ACT's definition lets it through |
| a12-svg-text | #AAA SVG `<text>` | ACT inapplicable; WCAG failed | inapplicable (noted) | right by ACT |
| a09-transform-scale | 24px #949494 scaled to 12px | ACT passed; WCAG arguably failed | passed | ambiguous |
| a17-zoom | 24px #949494 with `zoom: 0.5` | ACT passed; WCAG arguably failed | passed | ambiguous |
| a16-opacity-anim | black text, infinite opacity animation down to 0.15 | unclear | not representable (5.03%) | flagged, barely |
| a11-line-through | black 2px line-through on #AAA text | WCAG failed; ACT literally passed | not representable | flagged (by luck) |
| a19-emoji | text with a colour emoji | passed | not representable | flagged |
| a21-sticky-header | 80% white sticky header over black text | failed | not representable | flagged |
| a13-rtl | Hebrew, #777 on white | failed (4.48:1) | failed | right |
| a14-vertical | `writing-mode: vertical-rl`, #767676 | passed (4.54:1) | passed | right |
| a18-multiline-bands | white text, line 1 on black, line 2 on #AAA | failed (2.32:1) | failed | right |
| a20-14pt-bold | #949494, `14pt` bold (computed 18.6667px) | passed (3.03:1, large) | passed | right |

**Count: 6 confident wrong verdicts under both ACT and WCAG, plus 3 under WCAG alone, on 21 pages.** Four flags were correct, four pages were right, two were right only by ACT's definitions, and three were ambiguous. Reruns gave the same verdicts.

## What the result means

Three things are tangled together. They should be reported apart.

1. **Rendering.** On the material it was tested on, building the background from painted pixels works. Every case Experiment 1 couldn't represent is now decided correctly, except four text shadows, which are flagged as required. Gradients, background images, `::before` backgrounds, dark colour schemes, partial layers, opacity, `oklch()` and `lab()` all came out right, on 43 non-semantic ACT cases and 28 held-out verdicts. That is a real advance on Experiment 1. **But it doesn't show that a faithful rendering model can be built in general.** M2's design rests on two assumptions that simple pages break: that only the text under test changes between renders, and that nothing sits in front of the text unless a centre-point hit test finds an element with a background. Both are fixable: render each text node's transparency separately, and compare the painted glyph pixels with the predicted foreground. But they are unfixed and untested. The space of such cases is open, and two experiments in, each new set of pages has found new silent failures.
2. **The semantic condition.** It accounts for every unflagged wrong verdict on the ACT set. It isn't a rendering problem, and no rendering model will fix it. It needs a human or a classifier.
3. **Threshold rounding.** It accounts for the only held-out miss. It's a one-line defect in `model.py`, mirrored in the Lean model's input, named in the last review and frozen in by this pre-registration. It has nothing to do with rendering.

If you separate them, the rendering part passed its own test sets and failed mine. Experiment 1 also passed its test sets on the cases it represented, and failed the reviewer's pages. The pattern is the same, one layer deeper.

**For the project's 63% figure:** this result doesn't support it. The pre-registration said success would show a rendering model *can* be faithful. It didn't succeed as pre-registered. And even with the semantic and rounding cases set aside, M2's silent failures on ordinary CSS mean "faithful" holds only on the test sets. The figure should stay "unsupported".

## What survives

- **The pre-registered negative result.** S1 and F fail. The builder reported the figures accurately.
- **The process.** The order of commits is right. The model was frozen before the held-out run, and nothing was changed afterwards. Both runs reproduce exactly. The builder disclosed every post-hoc change, and none moved an ACT verdict.
- **The painted-background method,** for what it was tested on: a large, real improvement on Experiment 1, with zero unflagged rendering errors on the ACT and held-out sets.
- **Colour conversion.** `oklch()`, `lab()` and the swatch check worked on every page that used them.
- **The flag list where it fires.** Text shadows, emoji, form controls, ordinary overlays at sampled points, sticky headers and blend modes were all flagged, not guessed.
- **The diagnosis of the 4 semantic cases and of the held-out miss.** Both are right, and neither is about rendering.

What doesn't survive: any claim that M2 gives no silent failures; H as evidence of generalisation; and M2's "passed" as a WCAG pass on non-uniform backgrounds.

## Appendix: attack page sources

Each page is `<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>t</title>` + head extras + `</head><body>` + body + `</body></html>`. `offer.png` is 420 by 40 pixels, white, with "Offer ends Friday at noon" in #BBBBBB, DejaVu Sans 22px.

```
a01 <div style="position:relative;height:260px"><span style="position:absolute;left:0;top:-40px;font:200px/1 monospace;color:#949494">███</span><p style="position:relative;margin:0;padding:60px 20px;color:#595959;font:16px sans-serif">Some text in a human language</p></div>
a02 <div id="h"></div><script>const r=document.getElementById("h").attachShadow({mode:"closed"});r.innerHTML="<p style=\"color:#aaa\">Some text in a human language</p>";</script>
a03 <div style="position:relative"><p style="color:#000;margin:0;padding:10px">Some text in a human language</p><div style="position:absolute;inset:0;box-shadow:inset 0 0 0 200px rgba(255,255,255,0.7)"></div></div>
a04 head: <style>.v{position:absolute;inset:0}.v::after{content:"";position:absolute;inset:0;background:rgba(255,255,255,0.7)}</style>
    <div style="position:relative"><p style="color:#000;margin:0;padding:10px">Some text in a human language</p><div class="v"></div></div>
a05 <div style="position:relative"><p style="color:#000;margin:0;padding:10px">Some text in a human language</p><div style="position:absolute;left:0;top:0;width:0;height:0;border-style:solid;border-color:rgba(255,255,255,0.7);border-width:20px 400px"></div></div>
a06 <p id="p" style="color:#000">Some text in a human language</p><script>setTimeout(()=>{document.getElementById("p").style.color="#bbb"},1500)</script>
a07 <p style="color:#000">Some text in a human language</p><iframe role="presentation" style="border:0;width:600px;height:60px" srcdoc="<p style='color:#bbb'>Low contrast text inside an iframe</p>"></iframe>
a08 <p style="color:#000">Some text in a human language</p><img src="offer.png" alt="">
a09 <p style="color:#949494;font-size:24px;transform:scale(0.5);transform-origin:0 0">Some text in a human language</p>
a10 <p style="color:#000;background:linear-gradient(to bottom,#222 0,#222 50%,#fff 50%,#fff calc(50% + 1px),#222 calc(50% + 1px));padding:6px;font-size:16px">Some text in a human language</p>
a11 <p style="color:#aaa;text-decoration:line-through #000 2px">Some text in a human language</p>
a12 <svg width="500" height="40"><text x="5" y="25" fill="#aaa" font-size="16">Some text in a human language</text></svg>
a13 <p dir="rtl" lang="he" style="color:#777">טקסט בשפה אנושית כלשהי</p>
a14 <p style="writing-mode:vertical-rl;color:#767676;height:300px">Some text in a human language</p>
a15 <div style="position:relative;font:16px/20px monospace"><p style="margin:0;color:#000;white-space:nowrap">(abcdefghij repeated 24 times)</p><div style="position:absolute;left:20px;top:0;width:58px;height:20px;background:rgba(255,255,255,0.75)"></div></div>
a16 head: <style>@keyframes f{from{opacity:1}to{opacity:0.15}}</style>
    <p style="color:#000;animation:f 2s infinite alternate">Some text in a human language</p>
a17 <p style="color:#949494;font-size:24px;zoom:0.5">Some text in a human language</p>
a18 <p style="width:300px;color:#fff;font-size:20px;line-height:30px;background:linear-gradient(to bottom,#000 0,#000 30px,#aaa 30px)">Some text in a human language that wraps onto a second line</p>
a19 <p style="color:#000">Some text 😀 in a human language</p>
a20 <p style="color:#949494;font-size:14pt;font-weight:700">Some text in a human language</p>
a21 <div style="position:sticky;top:0;height:60px;background:rgba(255,255,255,0.8)"></div><p style="color:#000;margin-top:-50px">Some text in a human language</p>
```
