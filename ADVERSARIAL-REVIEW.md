# Adversarial review

This project's aim is not to defend its thesis. It is to find out which parts survive sustained attempts to destroy them. This document records each attack, what it found, and what changed. Original results are kept, not overwritten:

- Version 1 of the measurement: [`reports/history/v1-2026-12-10-measurement.md`](reports/history/v1-2026-12-10-measurement.md)
- Version 1 of the README: [`reports/history/v1-2026-12-10-README.md`](reports/history/v1-2026-12-10-README.md)
- Every change is in the git history.

## Review 1: 10 December 2026

An independent reviewer reproduced the headline arithmetic of version 1, then raised eight methodological objections. All eight were upheld, in whole or in part.

### 1. Obligation completeness

**Objection.** Matching quotations shows an obligation comes from the text. It doesn't show the decomposition preserves the requirements, their logic, scope conditions, exceptions and alternatives.

**Upheld.** Quotation matching was the only check.

**What changed.**
- Each criterion now has a **logic formula** (`obligations/logic.yaml`) saying how its obligations combine: and, or, not, implies. `measure.py` checks that every formula parses, uses every obligation of its criterion, uses no others, and gives each letter the right **polarity**. A requirement or exception can only make the criterion easier to satisfy when it holds; an applicability condition can only make it harder.
- New structural checks: if the text says "except" or "unless", an exception must be recorded. If it says "at least one of" or "either", the formula must contain an "or". Where a check doesn't fit, it can be waived only with a written reason, and every waiver is listed in the report (two so far).
- A **text-coverage** figure: the share of each criterion's words that fall inside some quotation. Low coverage flags a criterion for review.

**What this found in version 1's decomposition.** Writing the formulas and running the new checks exposed omissions:
- Missing exceptions: 1.4.13 (presentation controlled by the user agent), 2.4.13 (indicator determined by the user agent), 2.5.4 (accessibility-supported interface), 2.5.5, 2.5.7 and 2.5.8 (user agent control), 3.2.3 and 3.2.6 (change initiated by the user), 3.3.7 (security; information no longer valid), 2.2.2 (essential auto-updating).
- Missing scope conditions: 1.3.5 (technology support), 1.4.5 (technologies can achieve the presentation), 1.4.12 (markup languages), 2.4.7, 2.4.11 and 2.4.12 (keyboard focus), 2.5.2 (single-pointer functionality), 3.2.6 (repeated across pages).
- Missing requirements: 1.4.8 (paragraph spacing), 1.4.10 (the 256-pixel height case), 2.2.1 (the Adjust and Extend alternatives were collapsed into one).
- Alternatives collapsed into a single quotation: 1.2.1 (alternative *or* audio track), 3.3.7 (auto-populated *or* selectable).
- Wrong kinds: 1.1.1's situations are case selectors, not exceptions; 1.3.1(b) and 2.1.2(b) are scope conditions, not requirements; 1.4.5(a) is a requirement, not a scope condition.

The obligation count went from 266 to 294 at all levels (A and AA: 184 to 208).

**What survives.** Completeness is still **not proved**. The checks catch the kinds of defect listed under point 8. They can't show that a formula captures WCAG's meaning. Three criteria are still below 60% text coverage (1.4.7, 1.4.12, 2.1.4), all because their lists of values or labels aren't quoted word for word.

### 2. Formalisation coverage

**Objection.** A Lean declaration's existence doesn't mean an obligation is formalised. `focusOrder` says nothing about preserving meaning and operability.

**Upheld.** Version 1 counted any linked Lean name as "formalised in Lean today" (4, later 6, of the A and AA obligations).

**What changed.** Each obligation's formalisation now has a level:
- **term-only**: Lean defines a term the obligation uses, not the obligation itself. 2.4.3(b) and `focusOrder` are now classed here.
- **partial**: Lean states a narrowed part of the obligation.
- **full**: Lean states the whole obligation, given the model.

Separately, it records whether a checker for it is **proved sound**. Lean now carries a theorem, `none_fully_formalised`, so claiming a full formalisation later is a visible change that has to be argued.

**Result.** A and AA: 1 term-only, 6 partial, **0 full**, and 1 with a checker proved sound (2.1.2).

### 3. Keyboard traps

**Objection.** A counterexample to the formal model isn't a counterexample to WCAG. Look at other criteria too.

**Upheld.** Version 1 called the cycle page "a gap in the criterion itself". That overstated it. The page fails **2.1.1 Keyboard**, because a component can never be reached. That's now proved (`cyclePage_fails_2_1_1`). WCAG as a whole catches it. What remains true is narrower: 2.1.2 *on its own* doesn't guarantee page-level escape.

**New finding, stated carefully.** A harder page passes both 2.1.1 and 2.1.2 in the model (`oneWay_satisfies_2_1_1`, `oneWay_satisfies_2_1_2`). Yet once focus leaves the first component, it never returns (`oneWay_no_return`). Whether WCAG counts this as a trap depends on the word "component" in 2.1.2, which WCAG's glossary doesn't define. Read the second and third components as one, and the same page *fails* 2.1.2 (`oneWay_coarse_traps`). This is recorded as an **open interpretive question about WCAG**, not as a counterexample to it. The model also leaves out the browser's own controls (reload, the address bar), which a real user always has.

**Not yet investigated:** 2.4.3 Focus Order, 2.4.7 Focus Visible, 3.2.1 On Focus, all bearing on the same pages.

### 4. Name and role

**Objection.** Test whitespace-only names, invalid roles and other cases the simplified model lets through.

**Upheld, with proofs.** The version 1 check accepts a name that is a single space (`namesAndRoles_accepts_blank`) and any role string, such as "banana" (`namesAndRoles_accepts_bogus_role`). Both are proved.

**What changed.** A strengthened check, `namesAndRolesStrict`, requires a name containing a non-whitespace character and a recognised ARIA widget role. It rejects both cases (proved), still composes under the same condition (`namesAndRolesStrict_compose`), and is now the one cited for 4.1.2.

**What it guarantees, given the model:** every node the tree exposes as interactive has a non-blank computed name and a recognised widget role.

**What is outside the model:** names from content or subtree text; CSS-generated content; hidden content in name calculation; multiple ids in `aria-labelledby`; precedence beyond `aria-labelledby` first; whether a name is meaningful; interactive elements the tree fails to expose; required states and properties per role; and whether the model matches real browsers.

### 5. The "by construction" figure

**Objection.** 78.8% is a classification-based hypothesis, not a proved upper bound.

**Upheld.** It was a count of obligations classified as deterministic or decidable once per component. Nothing about it was proved.

**What changed.** It's renamed throughout as a **hypothesis: construction candidates**, and the report says plainly that no bound is proved. Version 2: 169 of 208 at A and AA (81.2%), rising because the review added scope conditions and exceptions, many of them deterministic. What *is* proved is the composition count: 4 of 208 obligations compose under a stated construction rule, and naive composition is refuted for the same 4. The other 204 haven't been investigated.

### 6. Automated coverage

**Objection.** Coverage evidenced by ACT implementation reports isn't the same as what testing tools can actually do.

**Upheld.** Version 1 called it "current automated testing coverage".

**What changed.** The figure is now labelled **ACT-evidenced**, with its limits stated both ways. Tools have many rules with no ACT counterpart, so the true figure could be higher. Consistency on ACT test cases is not accuracy on real pages, so it could also be lower.

As a separate line of evidence, the report now reads **axe-core's own rule tags**, which are claims rather than evidence. At A and AA, axe-core has at least one rule tagged for 22 of 55 criteria, against 19 with ACT-evidenced detection. It claims rules for 7 criteria (1.2.1, 1.2.2, 1.4.1, 2.2.2, 2.4.1, 2.5.8, 3.3.2) where ACT data shows no automated detection.

**Still not measured:** what tools actually catch on real pages. That would need a benchmark of real pages with known defects, which this project doesn't have.

### 7. Sensitivity

**Objection.** Show how reasonable alternative decompositions and classifications change the headline figures.

**Done.** Now generated for every scope. For A and AA:

| Variant | Obligations | Deterministic | Construction candidates |
|---|---|---|---|
| Baseline | 208 | 63.5% | 81.2% |
| All 17 contested readings taken | 208 | 62.0% | 77.4% |
| Every combination of contested readings (131,072) | 208 | 61.1% to 64.4% | |
| Only the tree model counts (no rendering or behaviour model) | 208 | 22.1% | 39.9% |
| Requirements only (no scope or exception obligations) | 103 | 77.7% | 81.6% |
| Alternatives counted once | 197 | 61.4% | 80.2% |
| Criterion as the unit, deterministic in every obligation | 55 criteria | 20.0% | |

**What this shows.** The figures are robust to disputed readings of single obligations, which move them by about 2 points. They're moderately sensitive to how finely the text is split, about 14 points. They're **overwhelmingly** sensitive to one assumption: whether faithful models of rendering and behaviour can be built. Without them, the deterministic share falls from 63.5% to 22.1%. That assumption is now the thesis's centre of gravity, and testing it is the most important next step.

### 8. Adversarial regression tests

**Objection.** Deliberately introduce methodological defects and see whether the pipeline catches them.

**Done.** `tests/adversarial.py` runs in CI and introduces 20 defects into a copy of the obligations ([`reports/adversarial-tests.md`](reports/adversarial-tests.md)).

**Caught (15):** dropped obligations, dropped exceptions (where the text says "unless"), a deleted criterion, a paraphrased quotation, an ACT rule cited for the wrong criterion, an ACT rule left out, a non-existent Lean theorem, an exception used the wrong way round, "at least one of" turned into "all of", a requirement used as a condition, an unknown mode, a syntax error, and a duplicate id.

**Known blind spots (5), which the tests document:**
- a misclassified mode;
- a requirement dropped consistently from both files;
- "and" weakened to "or" where the text has no keyword;
- an ACT rule credited to the wrong obligation of the right criterion;
- a claim of full formalisation (measure.py accepts it, but the Lean theorem `none_fully_formalised` fails the build, so CI catches it overall).

If a blind spot starts being caught, the test fails, so this list can't go stale silently.

## What survives review 1

- **Survives:** the proved results about WCAG's text, the proved composition counterexamples and conditions, and the soundness of the 2.1.2 certificate checkers. Detection is not establishment: by ACT's own data, automated rules can establish only 3 of 294 obligations, and all 3 are semantic.
- **Survives, weakened:** "about 60% of obligations are deterministic". True only under the assumption that rendering and behaviour models can be built. Without them, it's about 22%.
- **Withdrawn:** "a gap in 2.1.2 itself" (now: 2.1.2 alone doesn't guarantee escape, and the word "component" is undefined). "Formalised in Lean today: 4" (now: 0 full, 6 partial). "Current automated testing coverage" (now: ACT-evidenced detection). "Upper bound" for construction (now: hypothesis).
- **Open:** whether the decomposition is complete; whether the models match real browsers and assistive technology; whether the other 204 A and AA obligations compose.

## Review 2: Experiment 1, 10 December 2026

The first experiment's results were reviewed by an independent agent that saw none of the work in progress. Full review: [`experiments/contrast/REVIEW.md`](experiments/contrast/REVIEW.md). Results, incorporating the review: [`experiments/contrast/RESULTS.md`](experiments/contrast/RESULTS.md).

- **Upheld: S2 was measured on the wrong population.** First reported as 37 of 37 (a pass). Measured as pre-registered, it's 37 of 47 (a fail).
- **Upheld: S3 tested nothing.** No test case came close enough to a threshold to exercise the certified bounds.
- **Upheld: real pages break the model in ways it doesn't flag** (dark-mode colour schemes, `::before` backgrounds, partial layers, `oklch()`).
- **Upheld: the pixel method isn't a neutral reference.** WCAG measures specified colours, not anti-aliased pixels.
- **Upheld: the Lean proofs are narrower than their names.** They prove interval arithmetic sound given the table; the table's link to WCAG's formula is an assumption, now checked to 80 digits.
- **Upheld: a post-run change was misdescribed** (five cases moved, not one). The harness notes now carry a correction.
- **Fixed:** the hidden glossary condition on "text" is now an obligation for 1.4.3 and 1.4.6, and CI checks that the experiment's generated files haven't drifted.

**Consequence for the project:** the 63% "deterministic" figure is downgraded from conditional to **unsupported** until a rendering model passes a pre-registered test.

## Glossary sweep, 10 December 2026

Prompted by Experiment 1, which found a condition hidden in WCAG's definition of "text". An agent examined every glossary term used by a criterion in force: 88 terms, 255 uses. It found 33 conditions hidden in 12 definitions, now recorded as obligations that quote the definition, with the pipeline checking the quote and that the criterion uses the term. Every decision is in [`obligations/GLOSSARY-SWEEP.md`](obligations/GLOSSARY-SWEEP.md).

- Level A and AA obligations rose from 209 to 234. The deterministic share fell from 63.2% to 58.5%; criteria deterministic in every obligation fell from 11 to 5.
- **Withdrawn:** "no Level A or AA obligation calls for empirical evidence". 2.5.4's exception depends on "accessibility supported", which is empirical by definition.

## Review 3: Experiment 2, 10 December 2026

A fresh reviewer, with no stake in the build, recomputed every figure, reran everything and attacked the model with 21 pages of its own. Full review: [`experiments/contrast2/REVIEW.md`](experiments/contrast2/REVIEW.md).

- **Confirmed:** the pre-registered verdict (fails S1 and F, passes H), the figures, reproducibility, and the commit order.
- **Upheld, fatal:** six confident errors out of sample, wrong under both WCAG and ACT.
- **Upheld, serious:** the held-out set was weakly independent, because its cases had been described publicly beforehand.
- **Upheld, serious:** the rounding defect flagged in review 2 was not fixed before Experiment 2, and the pre-registration froze it in. That was a process failure by the coordinator. Fixed afterwards, as a recorded correction.
- **Upheld, serious:** ACT's "highest possible contrast" lets text pass that mostly fails.

**Process lesson:** a defect flagged by a review must be fixed or explicitly deferred, with a reason, before the next experiment is pre-registered. That now applies to every future experiment.

## Review 4: a look back, 31 December 2026

Three weeks after the work stopped, the coordinator reviewed the whole repository against its own claims. This was not independent: it was done by the same line of AI assistance that did the work.

**What it found.**

- **The README was out of date, and the author had been told otherwise.** It had no Experiment 2 section. Its "Next" list still recommended building a rendering model, the approach that had failed twice. It gave 20 adversarial tests where there are 22, and 204 uninvestigated obligations where there are 230. Fixed.
- **"WCAG doesn't define 'component'" was too loose.** WCAG's glossary defines "user interface component": a part of the content perceived as a single control for a distinct function. SC 2.1.2 doesn't use that term. It says "a component of the page", unlinked. So the accurate statement is that 2.1.2 uses a word it doesn't tie to any definition, and that the outcome depends on whether a group of controls counts as one component. The Lean results are unchanged. The wording is corrected in the README and in [note 4](notes/04-component-in-2-1-2.md). The earlier wording stays in review 1 above, as it was written.
- **"WCAG measures specified colours, not pixels" was also too neat.** The notes to WCAG's definition of contrast ratio point to specified colours. W3C's ACT rule for contrast measures painted pixels, including anti-aliased ones. The two can disagree on the same page. That's now stated in [note 5](notes/05-two-references-for-contrast.md).
- **The reviewer's 21 attack pages from Experiment 2 were never committed.** They're now in `experiments/contrast2/attack-pages/`.
- **The by-construction conclusion had been stated more firmly in conversation than the evidence supports.** It is an inference from two failed experiments. Nothing has been built by construction. The README now says so.
- **Everything was built in two days and checked only by AI agents.** No human expert has read the Lean statements or the obligation readings. The README now says so.

**What changed.** The README, the wording above, the new `notes/` folder, and the attack pages. No figure, proof or experimental result changed.

## Review 5: Experiment 3, 31 December 2026

A fresh reviewer recomputed every figure, re-ran every attack, read every theorem and probed again. Full review: [`experiments/construct/REVIEW.md`](experiments/construct/REVIEW.md). Results, incorporating it: [`experiments/construct/RESULTS.md`](experiments/construct/RESULTS.md).

- **Confirmed:** the pre-registered verdict (E fails, S fails, M passes), every figure, the order of commits, and that the frozen tools were unchanged.
- **Upheld, fatal to any claim that contrast was established for pages:** the Lean contrast theorem never mentions a character of text. Its conclusion holds for any site, accepted or not. Lean accepts the attacker's sites.
- **Upheld, serious:** three of the seven theorems don't depend on the checker. The browser check compared Chrome with the compiler's prediction, not with Lean's model, and the two models differ.
- **Upheld, serious:** every pixel result depends on the test machine's fonts. Two of the four attacks vanish with the colour emoji font hidden.
- **Upheld, serious:** the zero-mismatch result depends on content. An ordinary captioned table in a card gives a mismatch. And the Carrados zero came after the stylesheet was changed to remove 16 mismatches.
- **Upheld, serious for interpretation:** the comparer was too harsh in places and too lenient in others. The verdict stands either way.
- **Corrected in the results before publication:** the coordinator's first draft said all seven obligations were "proved for every accepted site" and that structure "survived". The first is true only in letter. The second is an absence of a found break, not a pass.

**What this does to the project's claims.** "Verifiable by construction, not by inspection", the conclusion drawn after Experiment 2, is **withdrawn as stated**. What the evidence supports is narrower: structural properties were not broken under construction; painted properties were, as they were under inspection.

