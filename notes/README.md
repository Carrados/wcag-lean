# Notes on the text of WCAG 2.2

Short notes, one finding each. Every note says what is claimed, how it was checked, how to check it yourself, and where its limits are.

They are about the **text** of WCAG 2.2 (the W3C Recommendation of 12 December 2024) and of W3C's ACT Rules. They are not about any website.

**Status of all of these:** produced by AI agents directed by Charli-Jo Tyrer, 9 and 10 December 2026; written up 31 December 2026. Not peer reviewed. No human expert has yet checked them line by line. None has been raised with W3C. If you think one is wrong, please open an issue.

Each note carries one of these labels:

- **Proved**: a statement checked by Lean's kernel. It holds exactly as written in the Lean file, about the data extracted from WCAG. Whether the Lean statement says what the English says is for a reader to judge.
- **Checked by program**: a script counted or compared something. Reproducible, not proved.
- **A reading**: an editorial judgement about what the text means. Each one quotes its source so it can be challenged.
- **Observed**: seen in an experiment on real browser output.

## The notes

1. [One circular definition: "content" and "presentation"](01-circular-definition.md). Proved.
2. [WCAG 2.2's internal references and claims about itself hold up](02-internal-references-hold.md). Checked by program, and proved. A clean result.
3. [Conditions hidden in definitions](03-conditions-hidden-in-definitions.md). A reading, with every quotation checked by program.
4. ["Component" in 2.1.2 No Keyboard Trap](04-component-in-2-1-2.md). Proved, about a model. The question it raises is about the text.
5. [Two references for contrast: specified colours, or painted pixels](05-two-references-for-contrast.md). A reading, plus an observation.
6. [ACT's "highest possible contrast" passes text that can't be read](06-highest-possible-contrast.md). Observed. ACT discloses the limit; this note gives a minimal example.

## What these notes are not

- They are not a claim that WCAG is badly written. A 101-term glossary with one circular pair and no broken links is carefully made.
- They are not proposals for changing WCAG.
- They do not say anything is new to the people who write and maintain WCAG. Some of this will be well known to them. What's added is that each point is pinned to the text, and reproducible.
