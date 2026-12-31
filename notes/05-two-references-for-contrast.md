# Note 5: two references for contrast, specified colours or painted pixels

**Label:** a reading, plus an observation. **Date:** 10 December 2026; written up 31 December 2026. **Text:** WCAG 2.2, 12 December 2024; W3C ACT Rules at commit `72ae720`.

## The claim

There are two different things a contrast ratio can be measured between, and W3C's own documents point at both.

1. **Specified colours.** The notes to WCAG's definition of "contrast ratio" say contrast is measured against the *specified* background, that it can be evaluated with anti-aliasing turned off, and that conformance should be evaluated for the colour pairs specified in the content.
2. **Painted pixels.** W3C's ACT rule for contrast (rule `afw4f7`) defines the foreground as the pixels of a character that change when the text colour changes, and says this includes anti-aliased pixels.

On the same page, the two can give different answers.

## In plain words

When a browser draws small text, it blends the edges of each letter with the background to smooth them. So the pixels on screen are mostly paler than the colour the author asked for. If you measure the colours the author wrote, you get one ratio. If you measure the pixels, you get a lower one.

Example, from the independent review of Experiment 1: grey text `#767676` on white, at 16 pixels. By the specified colours it is 4.54 to 1, which passes the 4.5 to 1 threshold. Measured on the worst character's painted pixels, the reviewer got 4.23 to 1, which doesn't.

Separately, "the specified background" stops being a single colour as soon as the background is a gradient, an image, or several layers with transparency. WCAG's notes don't say what the reference is then. ACT fills the gap with its own definitions (see note 6).

## Evidence

- The WCAG notes: the glossary entry for "contrast ratio" in WCAG 2.2.
- The ACT definitions: "Foreground Colors Of Text" and "Background Colors Of Text", in `content/rules/afw4f7/index.md` of w3c/wcag-act-rules at the pinned commit.
- The measurements: `experiments/contrast/REVIEW.md`, objection 4. Across W3C's test cases, the pixel method's ratio for the worst character was as low as 0.735 of the specified-colour ratio, with a median of 0.966.

## Limits

- **The WCAG passages are notes.** Notes are informative, not normative. The normative definition is only the formula. So strictly, the normative text doesn't say which colours go into the formula at all.
- The pixel measurements come from one browser (headless Chrome on Linux), one set of fonts and one anti-aliasing setting. Other set-ups will give other numbers.
- ACT rules are W3C's test rules, not part of WCAG. ACT doesn't claim its definitions are WCAG's.
- Practitioners know that anti-aliasing lowers measured contrast. This note adds only that the two W3C sources can be set side by side, with a concrete case where they disagree at the threshold.

## Why it matters

A checker has to choose a reference before it can be right or wrong. Two tools that choose differently will disagree on borderline text, and both can point to a W3C document. For anyone trying to *establish* that text has enough contrast, the specified-colour reading has a practical advantage: it is fixed by what the author wrote, and doesn't depend on a particular screen.

## Correction

Earlier summaries of this project said "WCAG measures specified colours, not painted pixels". That was too neat. The accurate statement is the one above: WCAG's notes point to specified colours, ACT's rule measures pixels, and the normative text settles neither.
