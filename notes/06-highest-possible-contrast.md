# Note 6: ACT's "highest possible contrast" passes text that can't be read

**Label:** observed. ACT discloses the limit itself; this note gives a minimal example. **Date:** 10 December 2026; written up 31 December 2026. **Text:** W3C ACT Rules at commit `72ae720`, rule `afw4f7` (text has minimum contrast).

## The claim

W3C's ACT rule for text contrast passes a character if the *highest possible* contrast between its foreground colours and its background colours meets the threshold. When the background isn't one flat colour, a single contrasting pixel behind a character is enough to pass it, even if the rest of the character has almost no contrast.

## In plain words

Black text on a near-black background (`#222`) has a contrast of about 1.3 to 1. Nobody can read it. Now draw one thin white line, one pixel high, through the middle of the line of text. Every character now has some white behind it. Black against white is 21 to 1. So, read literally, every character passes.

The page is `experiments/contrast2/attack-pages/a10-hpc-stripe.html`.

## Evidence

- ACT's definition of "highest possible contrast": the highest contrast ratio between two sets of colours, taking the darkest of one against the brightest of the other. It is in `content/rules/afw4f7/index.md` of w3c/wcag-act-rules at the pinned commit.
- The rule's own Background section says that passing the rule does not mean the text has sufficient colour contrast, and that there is no clear method for judging legibility when only some pixels contrast enough.
- `experiments/contrast2/REVIEW.md`, objection 4: the reviewer's page, and the model's verdict on it ("passed", as ACT's definitions require).

## Check it yourself

Open the page in a browser. Then work the rule through by hand: the background colours behind each character include white; the foreground is black; the highest possible contrast is 21 to 1.

## Limits

- **This is not a hidden flaw.** ACT says plainly that a pass under this rule doesn't establish that the criterion is met. The rule is designed to find definite failures: if even the best case is below the threshold, the text certainly fails.
- The example is artificial. How often real pages pass this way isn't known.
- It concerns the ACT rule, not WCAG. WCAG itself doesn't say how to measure contrast over a background that isn't one colour (see note 5).

## Why it matters

It's a precise instance of a general point: for most rules, "the automated check passed" means "no failure was found", not "the requirement is met". Across W3C's ACT data, automated rules can show a failure for 25 of 234 Level A and AA obligations, and can establish that the obligation is met for 3. Those figures count ACT's proposed rules as well as its approved ones. With approved rules only, they are 17 and 1. See the measurement in the repository README.
