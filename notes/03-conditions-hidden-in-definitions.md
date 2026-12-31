# Note 3: conditions hidden in definitions

**Label:** a reading, with every quotation checked by program. **Date:** 10 December 2026; written up 31 December 2026. **Text:** WCAG 2.2, 12 December 2024.

## The claim

Some of what a success criterion requires isn't in the criterion. It's in the glossary definition of a term the criterion uses. Reading every such definition found **35 conditions, in 13 definitions,** that change when a criterion applies, what counts as meeting it, or what is excepted. 26 of them affect Level A or AA criteria.

## In plain words

Take 1.4.3 Contrast (Minimum). It applies to "text". The glossary says text is a sequence of characters expressing something in human language. So a row of dashes, or an "X" used as a close button, isn't text in WCAG's sense, and the contrast rule for text doesn't apply to it. Nothing in the wording of 1.4.3 tells you that. You only find it by following the link.

## How it was found

The first contrast experiment disagreed with W3C's own test cases on exactly this point. That prompted a sweep: for each of the 86 criteria in force, list the terms its text links to (255 uses of 88 terms), read each definition's normative text, and record any condition of that kind. Restatements of what the criterion already says were not counted.

## What was found

By term:

- **text** (1.4.3, 1.4.4, 1.4.6, 1.4.12, 2.5.3): must express something in human language.
- **non-text content** (1.1.1): character sequences that express no human language count as non-text content, so they need text alternatives.
- **name** (4.1.2): a name is text, so it too must express something in human language.
- **user interface component** (2.4.11, 2.4.12, 3.2.1, 3.2.2, 4.1.2): what users *perceive* as a single control.
- **set of web pages** (2.4.5, 2.4.8, 3.2.3, 3.2.4, 3.2.6): pages that share a common purpose and author.
- **synchronized media** (1.2.4 to 1.2.8): excepts media that is an alternative for text and is labelled as such. The criteria don't state that exception themselves.
- **cognitive function test** (3.3.8, 3.3.9): giving your name, e-mail or phone number doesn't count as one. The criteria don't state that.
- **change of context** (3.2.1, 3.2.2, 3.2.5): includes content changes that alter the meaning of the page.
- **label** (2.4.6, 3.3.2): must be presented to the user, not only exposed to software.
- **large scale** (1.4.3, 1.4.6): includes text of "equivalent size" in Chinese, Japanese and Korean fonts, which isn't given as a number.
- **pause** (1.4.2, 2.2.2): paused content must stay paused until the user resumes it.
- **blinking** (2.2.2): depends on whether the effect is meant to draw attention.
- **accessibility supported** (2.5.4): defined by testing with users' assistive technology.

By kind of evidence they call for: 28 of the 35 turn on meaning or perception. One (2.5.4) turns on facts about what users' assistive technology supports.

## Evidence

- Every decision, term by term, including the 75 terms where nothing was added: `obligations/GLOSSARY-SWEEP.md`.
- Each condition is an entry in `obligations/obligations.yaml` with a `term:` field and a quotation.
- `extract/measure.py` fails if a quotation isn't in that term's definition, or if the criterion doesn't use the term.

## Limits

- **Which conditions count as "hidden" is a judgement.** Someone else could draw the line elsewhere, and the count would change. The quotations are checked; the judgement isn't.
- Only terms the criterion's own text **links to** were followed. Conditions reached through a second definition, or through an unlinked word, are mostly not covered. The exception is "name", followed through "text".
- Notes and examples were excluded, because they aren't normative.
- People who work with WCAG daily know many of these. The point is not that they're unknown, but that a reader, or a program, working from the criterion's wording alone will miss them.

## Why it matters

Anything that checks a page against the wording of a criterion, without the definitions, is checking a different rule from the one WCAG states. That includes automated tools and formal models. Ours did exactly this, and got four of W3C's test cases wrong because of it.
