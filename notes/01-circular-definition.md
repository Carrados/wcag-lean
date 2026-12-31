# Note 1: one circular definition, "content" and "presentation"

**Label:** proved. **Date:** found 9 December 2026; written up 31 December 2026. **Text:** WCAG 2.2, 12 December 2024.

## The claim

In WCAG 2.2's glossary, the definition of "content" links to "presentation", and the definition of "presentation" links to "content". That is the only circle. Leave out that one link, and every chain of definitions comes to an end.

## In plain words

WCAG defines "content" as what is to be communicated to the user, including the markup that defines its structure, presentation and interactions. It defines "presentation" as the rendering of the content. Each definition leans on the other. No other pair, or longer loop, of the 101 defined terms does this.

## Evidence

- `extract/extract.py` reads the glossary from W3C's source and records every link from one term's definition to another term.
- `Wcag/Checks.lean`, theorem `content_presentation_circle`: both links exist.
- Theorem `no_other_circle`: no chain of definition links, avoiding the link from "presentation" to "content", ever returns to where it started. The proof gives every term a rank and shows every other link goes strictly downhill (`ranked`).

## Check it yourself

Follow "Run it" in the repository README. `lake build` re-checks both theorems.

## Limits

- Only **links** count. If a definition uses a word without linking it, that use isn't seen.
- Only the normative definition text counts. Links inside notes and examples are recorded separately and left out.
- A circular pair is normal in an ordinary dictionary, and readers cope. It matters for formal work: one of the two terms has to be taken as a starting point and not defined by the other.
- This says nothing about whether either definition is unclear in practice.

## Earlier work found

None found that reports this, in the web and arXiv search recorded in `RELATED-WORK.md`. That search didn't cover paywalled databases or W3C's issue tracker in full.
