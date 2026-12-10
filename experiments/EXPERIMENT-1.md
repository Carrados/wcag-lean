# Experiment 1: can a rendering model be faithful?

**Status:** pre-registered on 10 December 2026, before any code for it was written or run. Results go in `experiments/contrast/RESULTS.md`. This file is not edited after the run, except to link the results.

## Why this experiment

The sensitivity analysis (see `ADVERSARIAL-REVIEW.md`, point 7) found that the project's central figure rests on one assumption above all. If faithful models of rendering can be built, about 63% of Level A and AA obligations are deterministic. If they can't, about 22% are. This experiment tests that assumption on one criterion, chosen because it's purely about rendering and because W3C publishes test cases with expected outcomes for it.

**Criterion:** SC 1.4.3 Contrast (Minimum): obligations 1.4.3(a) and 1.4.3(b), and the large-scale text rule.

## The hypothesis

A formal model of contrast, with inputs taken from a real browser (Google Chrome, headless), gives the verdict a careful human evaluator would give, on W3C's test cases.

## Method

1. **Formal model (Lean).** Relative luminance and contrast ratio as WCAG defines them, and the 4.5:1 and 3:1 thresholds, with the large-scale text rule. WCAG's formula raises numbers to the power 2.4, which Lean can't evaluate exactly without heavy libraries. So the model works with lower and upper bounds for each of the 256 possible channel values, computed in high precision and rounded outward. Lean proves that the decision procedure is sound *given* that table: it says "pass" only if the lower bound of the ratio clears the threshold, and "fail" only if the upper bound falls short. Otherwise it says "undecided". The table's correctness is an **assumption**, recorded as such and checked independently in Python at high precision.
2. **Extraction (Chrome).** For each W3C ACT test case for rules afw4f7 (1.4.3) and 09o5cg (1.4.6), a script loads the page in headless Chrome and extracts the model's inputs from the browser: the text, its computed colour, the background it is painted on, font size and weight.
3. **Verdict.** The model's verdict is compared with W3C's expected outcome (passed, failed or inapplicable).
4. **Pixel check.** Separately, the script takes a screenshot and samples the pixels actually painted for the text and its background. This checks the model's *inputs* against reality. It's the direct test of "is the rendering model faithful?"

## What counts as the hypothesis surviving

- **S1.** On test cases where W3C expects *passed* or *failed*, the model's verdict agrees in at least 90% of cases, and every disagreement is explained.
- **S2.** On those cases, the colours extracted from computed styles agree with the painted pixels, within a stated tolerance, in at least 90% of cases.
- **S3.** No more than 10% of decidable cases come back "undecided" because of the bounds.

## What counts as it failing, or as a boundary

- If S1 or S2 falls below 90%, the hypothesis fails for this criterion, and the results say so.
- Cases the model can't represent (text over images, gradients, transparency, text shadows, generated content, and so on) are **counted and listed, not excluded silently**. They mark the edge of the rendering model. If they're more than a third of the test cases, that is itself a finding against the assumption, whatever S1 says.

## What this experiment cannot show

- W3C's test cases are small, deliberately constructed pages, not real websites. Surviving here is necessary but not sufficient. Real pages are the next experiment.
- Agreement with W3C's expected outcomes is agreement with expert judgement encoded in test cases, not with disabled users' experience.
- One criterion is not all rendering. A result here says something about colour and text metrics, and nothing about reflow, focus visibility or target size.

## Division of work

Built by a small team of AI agents working in parallel: one on the Lean model, one on the Chrome harness, and one adversarial reviewer who sees only the finished results and tries to break them. Each agent's part is recorded in the results.
