# Experiment 1: adversarial review

Independent reviewer, 10 December 2026. I tried to break the results, not defend them. I read the pre-registration (`../EXPERIMENT-1.md`), `HARNESS-NOTES.md`, the harness, the raw results, the model, the table generator, both Lean files, the ACT rule texts and test cases at commit `72ae720`, and the WCAG 2.2 source at tag `WCAG22-20241212`.

## What I re-ran

- **The harness**, into a scratch folder. `raw_results.json` and `cases.json` came out byte-identical to the committed copies.
- **`model.py`** self-test: passes.
- **`make_table.py`**, in a scratch folder: `luminance_bounds.json` regenerates byte-identically. The Lean tables equal the JSON tables.
- **`gen_lean_cases.py`**: `ContrastCases.lean` regenerates identically.
- **The luminance table**, independently: all 256 entries recomputed with Python's `decimal` at 80 digits.
- **The original pixel method** (layout box plus one pixel), reconstructed from the notes' description and run on all 69 cases.
- **Eight extra pages** I wrote, run through the harness's own functions, to see what a real page might do.
- **CI**: the latest run (`02f9637`) passed, including the Lean job. The merge commit before it failed to compile `ContrastCases.lean`. That was fixed in the next commit.

## Verdict on each pre-registered criterion

| Criterion | Reported | My recomputation | My verdict |
|---|---|---|---|
| **S1** (model equals W3C on passed/failed cases, at least 90%) | 31/47, 66.0%, fails | 31/47, 66.0%. Approved only: 31/44. SC 1.4.3 approved only: 14/21. | **Fails.** Reported honestly. |
| **S2** (style colours equal painted pixels, at least 90%, "on those cases") | 37/37 items, 100%, passes | 37/37 on the modelled items. But on the 47 passed/failed *cases* the pre-registration names, 37/47 (78.7%). | **Fails as written.** See objection 1. |
| **S3** (no more than 10% undecided because of the bounds) | 0/47, passes | 0/47 | **Passes, but tests nothing.** See objection 3. |
| **Boundary** (not representable more than one third of test cases) | 12/69, 17.4% | 12/69 (17.4%). Of passed/failed cases: 12/47 (25.5%). SC 1.4.3 passed/failed: 7/23 (30.4%). Distinct passed/failed pages: 12/38 (31.6%). | **Not triggered on any denominator,** but close on the honest ones. See objection 6. |

The hypothesis fails for this criterion. That was already the experiment's own conclusion through S1. On a literal reading it fails through S2 as well.

## Objections

### 1. S2 was computed on a different population from the one pre-registered. Serious.

**Evidence.** The pre-registration says S2 applies "on those cases", meaning the test cases where W3C expects passed or failed: 47 cases. The harness computes S2 on 37 *items* in the 35 cases the model could represent. For the 12 not-representable cases, the harness did extract colours from computed styles, and they are in `raw_results.json`. In 10 of those 12, the extracted colours do not match the painted pixels within the harness's own tolerances. Examples: afw4f7 Failed Example 2, background difference 81; afw4f7 Failed Example 3, foreground difference 149; afw4f7 Failed Example 7, foreground difference 123. Counting every passed/failed case, S2 is 37/47, or 78.7%. That is below the 90% bar.

The defence is that S2 can't be measured where the model doesn't apply. But the experiment asks whether the rendering model is faithful. Cases where it extracts the wrong colours are the most direct evidence on that question. Dropping them makes S2 a test of the model on the cases it was already known to handle.

**Fix.** Report S2 both ways, with the case-level figure as the pre-registered one. Withdraw "S2 passes" or qualify it as "passes on the representable subset".

### 2. S2 is close to circular on these pages. Serious.

**Evidence.**
- The foreground check compares the computed `color` with "the foreground pixel furthest from the background". Foreground pixels are *defined* as the pixels that change when `color` changes. For opaque text on a flat background, Chrome paints some pixels exactly in `color`. So the check asks whether Chrome paints the colour it computed. It almost can't fail.
- The background check can fail only if something other than the ancestor chain is painted under the text. Every case where that happens is flagged "not representable" by a detector that reads the same computed styles, and so leaves the S2 population. S2 can only fail if the detector misses something.
- Of the 37 items, only 4 pages exercise anything non-trivial: alpha text (`rgba(0,0,0,.3)`, `rgba(0,0,0,.6)`) and group opacity (`.3`, `.6`). Those four are real evidence, and they match exactly.
- The 37 items are 28 distinct items. The two rules share most of their pages (69 cases, 50 distinct files; 47 passed/failed cases, 38 distinct files).

**What a real page does.** I ran eight pages through the harness's own functions:
- `<meta name="color-scheme" content="dark">` with no backgrounds. Chrome paints white text on a #121212 canvas, about 17:1. Method M assumes a white canvas, sees white on white, and **fails** it. No flag is raised.
- A `::before` pseudo-element with a black background behind white text. `elementsFromPoint` doesn't return pseudo-elements. M sees white on white and **fails** it. No flag.
- An absolutely positioned black box under the first 90px of grey text. The centre point is clear, so there is no flag.
- `color: oklch(0.5 0 0)`. The harness **crashes** (`ValueError: unparsed colour`). Tailwind CSS 4 uses oklch for its default palette.

S2 itself does catch the first two (background differences 237 and 255). So S2 is a sound alarm. It just had nothing to catch on W3C's pages.

**Fix.** Say plainly that S2 confirms the model on flat colours, alpha and group opacity, on 28 distinct items. Add pages like these to the next experiment. Treat a missing flag as the main risk, not colour arithmetic.

### 3. The test cases never come near a threshold, so S3 and the certified bounds are untested. Serious for any claim about the formal model; not for the results.

**Evidence.**
- The closest modelled item to its threshold is 09o5cg Passed Examples 4 and 5: about 4.69 against 4.5, a margin of 4.2%. Everything else is at least 8% away.
- The bounds are about 1 part in 10^12 wide. Nothing on these pages could be undecided. S3 was always going to pass.
- I replaced WCAG's formula with plain gamma 2.0 (`(c/255)^2`) and gamma 2.2. Both give the same verdict as the certified model on all 37 items. So the experiment can't tell the certified model apart from a rough approximation.

**Fix.** Don't cite S3 or this experiment as evidence for the certified-bounds design. Add near-threshold pages (for example #767676 and #777777 on white, and their large-text equivalents) to any later experiment.

### 4. The pixel "reference" is not WCAG's method, and it would disagree with WCAG near thresholds. Serious for framing.

**Evidence.**
- WCAG's own notes say the opposite of the pixel method. The contrast-ratio definition says contrast "can be evaluated with anti-aliasing turned off". The Understanding document for 1.4.3 says to use "the foreground and background colors obtained from the user agent, or the underlying markup and stylesheets, rather than the text as presented on screen."
- In the raw results, the pixel method's worst-character contrast is as low as 0.735 of the style ratio (afw4f7 Failed Example 8, 9.29 against 12.64). The median is 0.966.
- On my extra pages: #767676 on white at 16px, the classic minimum passing grey (4.54:1). The model passes it. The pixel method **fails** it (worst character 4.23). Thin 9px text in #595959 (7.0:1): the model passes, the pixel method fails (3.28).

So "P reproduces W3C" here holds only because the test pages have wide margins. P implements ACT's definitions, which are a pixel-level reading. It is not a gold standard for faithfulness to WCAG.

**Fix.** Call P "ACT's pixel definitions", not "the reference". Say where WCAG's notes point the other way.

### 5. The Lean theorems are correct, but narrow. Read the statements, not the names. Minor (the file is honest about it).

**What `pass_sound` and `fail_sound` say.** For any function `f` from channel values to natural numbers that lies within the table's bounds (`Bounded m f`), at any scale `m`: if `verdict` says pass, the weighted sum built from `f` meets the ratio; if it says fail, it doesn't. That's all.

**What they assume or leave out.**
- `Bounded` *is* the link to WCAG's formula. Nothing in Lean mentions a power of 2.4. The theorem is "integer interval arithmetic is monotone". It's correct and useful, but the WCAG content is all in the hypothesis.
- True values are rationals at scale `S*m`. Real numbers aren't covered. The docstring admits this.
- Nothing is proved about `verdict143`, `verdict146` or `isLargeScale`. They are short dispatches, labelled "modelled".
- Nothing is proved about conformance to SC 1.4.3. A sound "fail" from this model can still be wrong about the criterion, as the four semantic-exception cases show.

**What `ContrastCases.lean` proves.** Only that Lean's `verdict143`/`verdict146` give the same answer as `model.py` on 37 input tuples that the harness produced. Font size enters already rounded by Python. It says nothing about W3C's expected outcomes, nor whether the inputs match the page.

**Drift.** CI doesn't regenerate the table from `make_table.py`, nor `ContrastCases.lean` from `cases.json`. I checked by hand that all three currently agree.

**Fix.** Add both regenerations to CI with `git diff --exit-code`. In the results, describe `experiment1_agrees` as "Lean and Python agree", never as "Lean checked the verdicts".

### 6. The boundary headline uses the most flattering denominator, and "representable" belongs to the harness, not the model. Minor.

**Evidence.**
- 17.4% divides by all 69 cases, including 22 inapplicable cases that can never be "not representable" (the harness flags only applicable items). On passed/failed cases it is 25.5%. For SC 1.4.3 alone, the pre-registered criterion, it is 30.4%. Over distinct passed/failed pages it is 31.6%. None crosses one third, but the last two are close.
- "Representable" is decided by the harness's flag list. The Lean model has no such notion. The list over-flags (any background image on any ancestor, even if it isn't behind the text) and under-flags (objection 2: canvas colour scheme, pseudo-elements, layers off the centre point).
- W3C's test suite is built to exercise edge cases. The share tells us nothing about how common these features are on real pages, in either direction.

**Would a reasonable reader count the 12 as failures of the model?** Yes, as failures to decide. The write-up does count them in S1's denominator, as pre-registered. That part is fair. The separate figure "31/35 among cases the model decided" (88.6%) is not a pre-registered statistic and should not sit beside S1 as if it were.

**Fix.** Report all four boundary figures. Call the 12 "outside the model", and list the detector's known blind spots.

### 7. The four semantic-exception disagreements are correctly diagnosed, but they are three pages, and they predict trouble on real pages. Minor.

**Evidence.** ACT's rule text excepts text that "does not express anything in human language". The approved afw4f7 Passed Example 7 and 09o5cg Passed Example 6 are the *same page* (the `----=====++++` string). The two proposed cases are a visible "X" in a button with `aria-label="Close"`, and the proposed rule text says "X" "does not convey anything in human language". So the diagnosis is right, and the colours were right.

But real pages are full of glyph icons: ×, ☰, arrows, and icon fonts in private-use code points. The model will fail every low-contrast one. Those are false fails as far as SC 1.4.3 is concerned. "Sound" in this project means sound about the ratio, not about the criterion.

**Fix.** Say "three distinct pages". Note that a semantic exception needs a human or a classifier, and that the false-fail rate on real pages is unknown.

### 8. The post-hoc change to the pixel method did more than the notes say. Minor (it doesn't touch M, S1, S2 or S3).

**Evidence.** I rebuilt the original method (the character's layout box plus one pixel) by changing only those lines in a scratch copy. It gives 42/47, exactly as the notes report, so the reconstruction is probably faithful. The fix changed five case verdicts, not one:

- It corrected three: 09o5cg Failed Examples 3 and 5, and afw4f7 Failed Example 11 (proposed). The old box took in the page's white margin and reported 21:1 or 5.25:1.
- It turned two agreements into disagreements: the approved symbol-string page, in both rules. The old method *passed* it (16.9:1, again from the margin), which agreed with W3C for the wrong reason. The notes say P "disagreed with W3C on afw4f7 Passed Example 7" before the fix. On my reconstruction that is the wrong way round.

The fix is correct: ACT's bounding box is the ink box. But it is also what makes the sentence "the pixel method fails these too" true.

**Fix.** Record all five flips, and keep the original version of the function in the repository.

### 9. The "68 announced" denominator isn't in the pre-registration, and the explanation of the 69th case is wrong. Minor.

**Evidence.** `EXPERIMENT-1.md` contains no case count, and it is unchanged since commit `5b9437a`. The notes say "The pre-registration said 68". If 68 was said, it was said somewhere else. The notes also say "the extra case is a proposed-version duplicate". In fact there are 66 approved cases and 3 proposed-only cases. Two of the proposed cases share a title with an approved one ("Passed Example 7", "Passed Example 6") but are different pages. None is a duplicate.

**Fix.** Correct the sentence: 66 approved plus 3 proposed. Say where 68 came from, or drop it.

### 10. Tolerances weren't pre-registered, and the foreground tolerance is too loose. Minor here; serious for the next experiment.

**Evidence.** The pre-registration says "within a stated tolerance" but states none. The harness says 8 and 16 were "fixed before the first run, never changed". The harness first appears in the same commit as the results, so this can't be checked. Here it doesn't matter: the largest differences were 0 and 1. But 16 levels is far too wide. One level separates #767676 (pass) from #777777 (fail). On my thin-text page the foreground difference was exactly 16, so S2 said "agree", while the two methods' verdicts were 7.0 and 3.3.

**Fix.** Pre-register tolerances in the document itself. Express them as a change in contrast ratio, not in channel levels.

### 11. The pre-registration can be shown to come first in git, but not to come first in fact. Minor.

**Evidence.** Commit order is right. The pre-registration (`5b9437a`, 16:03:30) comes before the model (`e4a2e4b`, 16:07:11) and the harness and results (`469cbc2`, 16:13:26). The experiment branch was forked from the pre-registration commit. But git timestamps show only when things were committed. A 252-line Lean model with proofs appeared four minutes after the pre-registration. The harness has a `HARNESS_MODEL_DIR` switch "for developing the harness against a stand-in", so it was built and run before the real model existed. The notes admit results were seen during development (objection 8).

**Fix.** None possible now. For the next experiment, commit the harness, tolerances and denominators before the first run, and record the hash.

### 12. Smaller points. Minor.

- **Large-scale rounding.** `is_large_scale` rounds points to two decimals. So 18.66px bold (13.995pt) counts as large, and so does 23.994px (17.9955pt). ACT says "at least 14 points" and "at least 18 points", with no rounding. WCAG's Understanding says 14pt is "approximately 18.5px", which is looser still. So the boundary is genuinely unclear, and the rounding is a defensible choice, but it should be marked as one. No test case comes near it. The pixel method uses the harness's own `is_large` (18.66px, 24px), so it isn't independent on size. Python and the Lean generator's rounding agree on every size from 0 to 40px in steps of 0.0001px. Weight 700 or more matches ACT. 600 is not bold.
- **Inapplicable cases.** Method step 3 compares against passed, failed *or* inapplicable. The criteria use only passed and failed. M wrongly fails both "Inapplicable Example 3" cases. Over all 69 cases, M agrees with W3C on 51 (73.9%).
- **Scope.** The hypothesis names SC 1.4.3. Adding 1.4.6 roughly doubles the counts with the same pages at different thresholds. It doesn't flatter S1, but it inflates S2's item count and dilutes the boundary figure.
- **Results file.** The pre-registration says results go in `RESULTS.md`. There isn't one. The results are in the harness author's notes. The pre-registration also says the table would be "checked independently in Python at high precision". The generator is exact, but it isn't an independent check. I did that check here (below).

## Luminance table: independent check

- All 256 entries recomputed with `decimal` at 80 significant digits from WCAG 2.2's formula. Every true value lies within `[lo, hi]`. Every entry has width 1, except 0 and 255, which are exact. **No errors.**
- Threshold: WCAG 2.2 (`guidelines/terms/20/relative-luminance.html`, lines 15 to 21) uses 0.04045. The note at line 44 records the old 0.03928. Channel value 10 gives 0.0392, below both; 11 gives 0.0431, above both. So no 8-bit value lies between them, as the table's metadata says.
- Coefficients 0.2126, 0.7152 and 0.0722 match WCAG 2.2. The flare term 0.05 is scaled correctly (5 × 10^14 at scale 10^16).

## What survives

- **The negative result.** The model does not reach 90% agreement with W3C on SC 1.4.3 and 1.4.6. This is reported honestly, and on the literal reading of S2 it is stronger than reported.
- **The luminance table.** Correct, checked independently.
- **The Lean soundness theorems,** as interval-arithmetic statements under a stated bounds assumption. CI is green on the latest commit. No `sorry`, no `native_decide`.
- **Reproducibility.** The harness run is deterministic and reproduces byte-for-byte.
- **Compositing.** On flat-colour pages, computed-style compositing (alpha text, group opacity, shadow DOM) matched the painted pixels exactly, on 28 distinct items.
- **The diagnosis of the four semantic disagreements.** Correct according to ACT's own text.
- **The honesty of the record.** The post-hoc change was disclosed. The not-representable cases were counted, not hidden. S1's failure was stated plainly.

What does not survive: "S2 passes" as a pre-registered result; S3 as evidence of anything; and the pixel method as a neutral reference.
