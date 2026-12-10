# Experiment 2: results

**Pre-registration:** [`../EXPERIMENT-2.md`](../EXPERIMENT-2.md). **Held-out set:** [`holdout/`](holdout/), written by the first experiment's reviewer before the build. **Builder's notes:** [`NOTES.md`](NOTES.md). **Independent review:** [`REVIEW.md`](REVIEW.md).

**Order of events, from the git history:** pre-registration 16:41, held-out pages and expected outcomes 16:44, builder's freeze 17:15, held-out run 17:16, all on 10 December 2026. The builder was a fresh agent with no memory of the project's conversation, working in a copy of the repository that didn't contain the held-out folder. Whether it read that folder anyway can't be proved either way. The reviewer found no sign that it did.

## Verdict

**The hypothesis failed as pre-registered**, on two of three criteria.

| Criterion | Required | Result | Outcome |
|---|---|---|---|
| S1: agreement with W3C's 47 pass/fail test cases | ≥ 90% | 39 of 47 (83.0%) | **fails** |
| S1, semantic cases excluded (reported, not a criterion) | | 39 of 43 (90.7%) | |
| H: agreement with the held-out set | ≥ 90% | 27 of 28 verdicts (96.4%) | passes |
| F: confident wrong verdicts (not flagged) | ≤ 1 | 5 (4 on W3C's cases, 1 held-out) | **fails** |
| Boundary: cases flagged as not representable | ≤ 15% | 4 of 47 (8.5%) | not triggered |

Both the builder's figures and the reviewer's independent recomputation agree. Every run reproduced byte for byte, and the held-out pages' fingerprints match.

## Where the failures came from

All five confident errors fall into two classes, neither of them rendering:

1. **The semantic condition (4 errors).** WCAG's glossary says text only counts if it expresses something in human language. A row of symbols or an "X" close button isn't text, so the criterion doesn't apply. The model was told not to judge that, and the pre-registration counted these cases against it. Rendering played no part: the colours were right every time.
2. **A rounding defect (1 error, the only held-out miss).** The shared threshold code rounded font sizes to two decimal places, so 18.66px bold (13.995pt) counted as 14pt large text and passed. WCAG's definition is exact. **Experiment 1's reviewer flagged this defect by name, and it wasn't fixed.** The pre-registration then required the threshold code to be reused unchanged, which locked the defect in.

On the rendering itself, the model made no confident errors on either test set. Every page that broke Experiment 1's model got the right verdict here: a dark colour scheme, a `::before` background, a partial layer, a gradient, a background image, `oklch()` and `lab()` colours, and near-threshold values.

## What the independent review found beyond the criteria

- **The held-out set was weaker than intended.** Most of its pages tested failures described publicly in Experiment 1's review, and the builder had already written its own development pages for exactly those cases. A pass on it says less than a truly unseen set would.
- **Out of sample, the model is confidently wrong.** On 21 new attack pages, the reviewer found **6 confident wrong verdicts that are wrong under both WCAG and ACT**:
  - text over a light watermark that vanishes when the model hides all text at once (the model says 7.0:1; the truth is 2.31:1);
  - text inside a closed shadow root, which the model never sees;
  - three ways of laying a translucent white veil over text (box-shadow, a sibling's `::after`, a border), where the model reads the stylesheet colour and says 21:1 while the screen shows 2.10:1;
  - a translucent box over six characters, between the points the model samples.

  Three more were wrong under WCAG only. The review rates this objection **fatal** to any claim that the model has no silent failures.
- **ACT's own definition lets failures through.** "Highest possible contrast" passes text that mostly fails, so long as one background pixel contrasts enough. A single thin white line behind black text on dark grey is enough. The model implements ACT correctly; the definition is the problem. ACT itself says a pass doesn't establish sufficient contrast.

## What survives

- **A large improvement on the rendering side.** On W3C's cases, S1 rose from 31 of 47 to 39 of 47, and the cases flagged as unrepresentable fell from 12 to 4. On the held-out set, 27 of 28 verdicts were right.
- **The diagnosis.** Contrast verification breaks into three separable problems: rendering, a semantic condition, and exact thresholds. Only the first is a rendering problem, and only the second needs judgement.
- **Reproducibility, and an honest record.**

## What doesn't

- Any claim that a faithful rendering model for contrast has been built. It handles the cases it was designed for, and is silently wrong on simple pages it wasn't.
- Any upgrade of the "58% deterministic" figure. It stays **unsupported**.

## Corrections made after the experiment

These were made after the results were recorded. They don't change the experiment's verdict, and the frozen model at commit `2817ca9` is left as it was.

- **The rounding defect is fixed.** Sizes are now compared exactly, rounding down with a tolerance of 0.0001px, so 14pt reported as 18.6667px still counts as large text, while 18.66px doesn't. It changed no Experiment 1 verdict, and Lean's cross-check of those verdicts still passes.

## What this means

Two experiments in, the pattern is clear. Each round of modelling fixes the failures it was aimed at, and an independent attacker then finds new ones outside them. That's how testing behaves, not proof. A rendering model built by patching cases can't be faithful *in general*, because nothing guarantees it has seen every way a page can paint. The honest conclusion is that **"deterministic, given a sufficient model" is doing too much work**. For rendering obligations, a sufficient model would have to be the browser's own paint, measured where the user's pixels are, and checked against WCAG's specified-colour reference. Whether that can be done soundly is still an open question, and these two experiments are evidence that it's hard.

The by-construction route doesn't depend on this. A site built from components that only use flat, specified colours, with no overlays, avoids every failure class found here. It can be checked against the formal model exactly, without any rendering model at all. That's a narrower claim than the one these experiments tested, and probably a more achievable one.
