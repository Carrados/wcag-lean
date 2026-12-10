# Experiment 1: results

**Pre-registration:** [`../EXPERIMENT-1.md`](../EXPERIMENT-1.md), committed before any experiment code.
**Independent review:** [`REVIEW.md`](REVIEW.md), by an agent that saw none of the work in progress. Where the review corrected the first reading, this report uses the reviewer's figures and says so.

## Verdict

**The hypothesis failed.** A rendering model built from Chrome's computed styles did not give the verdicts W3C's test cases expect, by the measures fixed in advance.

| Pre-registered criterion | Threshold | Result | Outcome |
|---|---|---|---|
| S1: model verdict matches W3C's, on passed and failed cases | ≥ 90% | 31 of 47 (66.0%) | **fails** |
| S2: extracted colours match painted pixels, "on those cases" | ≥ 90% | 37 of 47 (78.7%) | **fails** (first reported as a pass; see below) |
| S3: undecided because of the bounds | ≤ 10% | 0 of 47 | passes, but tested nothing (see below) |
| Boundary: cases the model can't represent | ≤ one third | 12 of 69 (17.4%); 12 of 47 passed or failed cases (25.5%); 30.4% for 1.4.3 alone; 31.6% of distinct pages | under the limit on every reading, though close on two |

**S2 correction.** The harness reported 37 of 37. That counted only the items the model could represent. The pre-registration says "on those cases", meaning the 47 passed and failed cases. In 10 of the 12 cases the model can't represent, the computed-style colours don't match what's painted. Counted as pre-registered, S2 is 37 of 47 and fails. The reviewer found this.

**S3 is vacuous.** No test case comes within 4% of a threshold, and a crude gamma-2.2 formula gives the same verdicts as the certified model. The certified bounds weren't exercised by these test cases.

## What the 16 disagreements were

- **12 the model can't represent:** text over gradients, background images or text shadows. The model flags them instead of guessing.
- **4 the model got wrong:** in every one, the colours were right. The cause is a condition hidden in WCAG's glossary, which defines "text" as characters expressing something in human language. A row of dashes, or an "X" on a close button, isn't text in that sense, so the criterion doesn't apply. The obligation decomposition in `obligations/` had missed it. This is a new kind of gap: **requirements can hide inside defined terms**. The reviewer notes these are really 3 distinct pages, and that icon glyphs on real pages would trip the same wire.
- The model also wrongly failed 2 cases W3C marks inapplicable (white text on white, hidden from assistive technology). Over all 69 cases, it agrees with W3C on 51 (73.9%).

## What the review found beyond the criteria

1. **Real pages break the model.** On eight small pages of the reviewer's own:
   - dark-mode colour schemes and backgrounds drawn by `::before` make the model wrongly fail readable text, without flagging anything;
   - a layer behind part of the text isn't detected;
   - `oklch()` colours crash the harness.

   The pixel comparison does catch the first two, so S2 works as an alarm, even though the model fails.
2. **The pixel method isn't a neutral reference.** WCAG's own notes say contrast is measured between the specified colours, not the anti-aliased pixels on screen. Measured from pixels, #767676 on white fails at 16px, though it's 4.54:1 and passes WCAG. So "faithful rendering model" has no single meaning: faithful to the stylesheet, or to the screen? **WCAG answers that for contrast (the stylesheet), which makes the screen-reality question a separate one that WCAG doesn't ask.**
3. **The Lean proofs are narrower than their names.** `pass_sound` and `fail_sound` prove that whole-number interval arithmetic is monotone, given that the table's bounds hold. Nothing in Lean mentions the 2.4 power or real numbers. That link is an assumption, checked by the reviewer to 80 digits for all 256 entries and found correct. `ContrastCases.lean` proves only that Lean and Python agree on 37 inputs. It doesn't prove they're right.
4. **A post-run change was misdescribed.** Agent B disclosed changing the pixel method after seeing results, which was right to do. But it said the change moved one case, in the model's favour. The reviewer rebuilt the old method: it moved five, three for the better and two for the worse.
5. **Smaller points:** the pixel tolerances weren't pre-registered, and the reviewer judged them loose. The 37 modelled items are 28 distinct ones, because the two rules share pages.

## What survives

- **The negative result.** It's stronger than first reported.
- **The luminance table.** Correct to 80 digits; WCAG 2.2's threshold (0.04045) is used, and no 8-bit colour is affected by the old one.
- **The Lean theorems, read as what they actually state:** interval arithmetic that is sound given the table.
- **Exact agreement for flat colours with transparency and opacity**, on the pages that test it.
- **Reproducibility.** The reviewer reran everything and got identical outputs, byte for byte.
- **The record.** The post-run change was disclosed, and the cases the model can't represent were counted, not hidden.

## What this means for the thesis

The sensitivity analysis said the project's central figure (about 63% of Level A and AA obligations deterministic) depends on faithful rendering models existing. This is the first test of that, and on the easiest rendering criterion there is, a model built from computed styles didn't pass. The failures fall into three classes, and each has its own remedy:

1. **Representation.** Gradients, images, shadows, pseudo-elements, colour schemes and new colour formats. That's a bigger model, built from the browser's paint data rather than its styles. It's engineering, not a dead end, but it's unproven.
2. **Definitions.** Conditions hidden in glossary terms. Every obligation needs checking against the definitions of the terms it uses. That's methodology, and it affects every criterion, not just this one.
3. **The reference.** WCAG measures contrast between specified colours, not painted pixels. A faithful model has to be faithful to what WCAG measures, and the gap between that and what users see is a separate question.

So the 63% figure should now be read as **unsupported**, not merely conditional, until a rendering model passes an experiment like this one. The project's other results don't depend on rendering and stand as before.

## Fixes made after the review

- The obligation for 1.4.3, and its AAA twin 1.4.6, now records the glossary condition on "text" as its own obligation.
- CI now regenerates the luminance table and the Lean case file and fails if either has drifted.
- `HARNESS-NOTES.md` carries a correction about the post-run change.

## Who did what

Agent A built the Lean model and table. Agent B built the Chrome harness. Agent C, the reviewer, attacked both without seeing how they were built. The coordinating agent wrote the pre-registration and this report. The person directing the project set the research question and the standard of evidence.
