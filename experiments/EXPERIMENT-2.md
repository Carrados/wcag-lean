# Experiment 2: a contrast model built from what the browser paints

**Status:** pre-registered on 10 December 2026, before any code for it was written. Results go in `experiments/contrast2/RESULTS.md`. This file is not edited after the run, except to link the results.

## Why

Experiment 1 failed. A model that read colours from Chrome's computed styles couldn't represent gradients, background images, pseudo-elements, dark-mode colour schemes or partial layers, and it failed readable text on real pages without flagging anything. See `experiments/contrast/RESULTS.md`.

This experiment tests whether a model built from the **painted background** does better, while keeping WCAG's own reference for the foreground: the specified text colour, not anti-aliased pixels (WCAG 2.2's notes on contrast).

## The model (M2)

- **Background:** render the page twice in headless Chrome. Once as normal, once with the text's fill made transparent. The second render gives the pixels actually painted behind each piece of text, whatever produced them: gradients, images, pseudo-elements, layers or colour schemes.
- **Foreground:** the text's computed colour, with its alpha composited over the painted background.
- **Contrast:** as the ACT rules afw4f7 and 09o5cg define it, using the highest possible contrast between the text colour and the background pixels within the text's bounding box. The thresholds and large-text rule are the ones already formalised in `Wcag/Contrast.lean`, which is reused unchanged.
- **Flags:** text shadows, text inside images, and anything else the builder can't handle must be flagged as not representable, never silently assigned a verdict.
- **The semantic condition on "text"** (it must express something in human language) is not modelled. Cases that turn on it are reported separately.

## Test sets

1. **W3C ACT test cases** for rules afw4f7 (SC 1.4.3) and 09o5cg (SC 1.4.6): all 69 cases, of which 47 expect passed or failed.
2. **A held-out set** of pages written by the independent reviewer from Experiment 1: the eight pages that broke the first model, plus any the reviewer adds. The reviewer records the expected outcome for each page **before** the builder starts, in `experiments/contrast2/holdout/EXPECTED.md`, committed before the build. The builder is instructed not to open that folder until its model is frozen. That's an instruction, not a technical barrier, and is recorded as such.

## What counts as the hypothesis surviving

All three must hold.

- **S1.** On the 47 ACT cases expecting passed or failed, M2's verdict matches W3C's in at least 90%. Cases M2 flags as not representable count as wrong. The cases that turn on the semantic condition count as wrong too; a second figure excluding them is also reported.
- **H.** On the held-out pages, M2 matches the reviewer's expected outcome in at least 90% of verdicts the reviewer did not mark ambiguous.
- **F (no silent failures).** Across both sets, at most one wrong verdict is given on a case M2 did *not* flag. The first model's worst failing was being confidently wrong, and this criterion targets exactly that.

A boundary condition: if M2 flags more than 15% of the 47 ACT cases as not representable, that is reported as a finding against the approach, whatever S1 says.

## What it can't show

- The held-out set is small and was written by one agent. Surviving it is evidence, not proof.
- Contrast is one criterion. This says nothing about reflow, focus visibility or target size.
- If M2 succeeds, it shows a *rendering model* can be faithful. It doesn't make the 63% figure supported. That needs comparable results for behaviour, and for the other rendering criteria.

## Division of work

The reviewer from Experiment 1 writes the held-out pages and expected outcomes first. A builder agent builds M2 and runs it on the ACT cases, then on the held-out set once the model is frozen. A new independent reviewer then attacks the results. The coordinator writes this pre-registration and the results.
