# Note 4: "component" in 2.1.2 No Keyboard Trap

**Label:** proved, about a model. The question it raises is about the text. **Date:** 10 December 2026; written up, with a correction, 31 December 2026. **Text:** WCAG 2.2, 12 December 2024.

## The claim

1. SC 2.1.2 says that if keyboard focus can be moved to "a component of the page", it can be moved away from that component. The word "component" there is not linked to any definition. WCAG's glossary does define "user interface component" (a part of the content perceived as a single control for a distinct function), but 2.1.2 doesn't use that term.
2. Whether a simple page passes or fails 2.1.2 can depend on how "component" is read: as each control, or as a group of controls.
3. On its own, 2.1.2 doesn't guarantee a keyboard user can get back to where they were, or out of a loop. 2.1.1 Keyboard catches some of those cases, not all.

## In plain words

Picture three controls: A, B and C. Tab moves focus from A to B. From then on, Tab moves between B and C, for ever. Nothing returns to A.

- Every control can be reached. So 2.1.1 passes, in this model.
- Focus can always be moved away from A, away from B, and away from C. So if each control is a "component", 2.1.2 passes.
- If B and C together are one component (a widget, say, or a dialog), focus can never leave it. Then 2.1.2 fails.

Same page, two readings, opposite results.

## Evidence

All in `Wcag/Keyboard.lean`, where a page is modelled as a set of focus positions, the component each belongs to, and where each key moves focus.

- `oneWay_satisfies_2_1_1` and `oneWay_satisfies_2_1_2`: the page passes both, with each control as its own component.
- `oneWay_no_return`: once focus has left A, no sequence of keys brings it back.
- `oneWay_coarse_traps`: with B and C read as one component, the same page has a keyboard trap.
- `cyclePage_satisfies_2_1_2` and `cyclePage_fails_2_1_1`: a different page, where two controls pass focus between themselves and a third can't be reached, passes 2.1.2 but fails 2.1.1. So WCAG as a whole catches that one.
- Two checkers, `escape_certificate_sound` and `trap_certificate_sound`, are proved sound: given a short piece of evidence, they establish "no trap" or "trap" for a page in the model.

## Check it yourself

Follow "Run it" in the repository README. `lake build` re-checks every theorem.

## Limits

- **This is about a model, not about WCAG directly.** The model has focus positions and keys. It leaves out time, scripts that rewrite the page, pointer input, and the browser's own controls. A real user can always reload the page or use the address bar. So the three-control page is an awkward page, not a prison.
- **It isn't a counterexample to WCAG.** It shows the result depends on a reading, and that the text doesn't fix the reading.
- WCAG's informative "Understanding" document for 2.1.2 says the intent is that focus isn't trapped within subsections of content. That favours the coarser reading, under which the three-control page fails, and it may well settle the question in practice. It wasn't formalised here, and informative text isn't part of what conformance is measured against.
- Whether the one-way page would bother anyone in real use is not something this note can say.

## Corrections

- The first version of this project (10 December 2026) called the cycle page "a gap in the criterion itself". That was withdrawn the same day, after review: the page fails 2.1.1.
- Until 31 December 2026, the README said WCAG "doesn't define" the word component. That was too loose. WCAG defines "user interface component"; 2.1.2 just doesn't use it. The Lean file's own comment had this right. The summary didn't.

## Earlier work found

The page model is essentially the Keyboard Focus Flow Graph of Chiou, Alotaibi and Halfond (University of Southern California), who use it to *detect* keyboard failures on real pages. What's added here is proof about the model, and the observation about the word "component". See `RELATED-WORK.md`.
