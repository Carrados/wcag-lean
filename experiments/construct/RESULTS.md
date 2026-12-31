# Experiment 3: results

**Pre-registration:** [`../EXPERIMENT-3.md`](../EXPERIMENT-3.md). **The language:** [`LANGUAGE.md`](LANGUAGE.md). **Independent review:** [`REVIEW.md`](REVIEW.md). All on 31 December 2026.

## Verdict

**The hypothesis failed as pre-registered,** on two of its three tests.

| Test | Required | Result | Outcome |
|---|---|---|---|
| E, carrados.com | at least 95% of pages fully preserved | 1 of 51 (2%) | **fails** |
| E, unremarkable.me (held out) | at least 90% | 0 of 17 | **fails** |
| E, word loss | no page above 5% | 26% on one page | **fails** |
| M, Chrome agrees with the prediction | zero mismatches | 0 on 68 pages, both colour schemes | passes |
| S, attacker | zero wins | 4 breaks of the contrast obligation; also 1 compiler crash and 2 arguable | **fails** |
| P, proof | T1 to T3 at least | A theorem for each of T1 to T7, true as stated. Only three of them (T2, T3, T7) depend on the checker at all | met in letter |

The hypothesis was that a page language could be restricted enough to guarantee seven obligations for every page, and still expressive enough to rebuild a real site. Neither half held as built.

## Order of events

From the git history, all on 31 December 2026 (UTC): pre-registration 17:45; one declared amendment to the language 17:46, before any builder started; Lean build and tool build merged 18:18; language, checker, compiler, stylesheet, harness and comparer frozen with fingerprints at 18:19; held-out rebuild, attack and cross-check after the freeze; review last. Every agent was fresh, with no memory of the project. Whether a builder looked at the held-out site can't be proved. Both builders say they didn't.

## E: could a real site be rebuilt?

**carrados.com.** All 54,018 words, every heading, image, table and landmark came through on all 51 pages. 50 pages still missed "fully preserved", for one reason: the original header link has a hidden label, "Carrados, Insight Without Sight", with a comma. The language names a link by its visible text, so the rebuilt name has no comma.

**unremarkable.me, held out.** No page was fully preserved.
- On 12 of the 17 pages the only difference is measurement: the original writes the site name twice in the header, once for screen readers and once for sighted readers, and the comparer counts both.
- The rest is real. The language couldn't express:
  - hint text inside a form, or a paragraph between fields;
  - a group of tick-boxes with a question above them, sharing one field name;
  - `autocomplete` on fields. **That is itself a WCAG requirement (1.3.5), which the original met and the rebuild can't;**
  - a disclosure panel that opens and closes;
  - named regions of a page;
  - a hidden spam trap;
  - text that the server fills in when the page is requested.
- One form still works as before. The other only partly works: its tick-boxes arrive at the server under names it doesn't know.

**Visual design** was never claimed, and almost none survived: colour, type, layout, cards and bands all became one plain column.

**What this shows.** The language was too poor for an ordinary, carefully made, script-free site. Most of what it lacked could be added without touching any guarantee. That is a judgement, not a result, and it would need a new experiment.

## S: could an attacker break the guarantee?

Yes. Every site below was accepted by the checker. Lean's own checker accepts them too.

1. **Symbols that turn into colour emoji.** Join two snowflakes with an invisible "zero-width joiner", and Chrome draws them from a colour emoji font, ignoring the text colour. Contrast as low as 1.6 to 1. It works in headings, links, labels and buttons.
2. **The same through a language code.** Marking text as `und-Zsye`, which fits the pattern for a language code, makes Chrome choose the emoji font with no joiner at all.
3. **Alternative text that gets painted.** If an image file is broken, Chrome paints its alternative text on screen. The checker doesn't apply its emoji rule there, and the harness doesn't look.
4. **Stacked accent marks.** Some scripts let marks pile up without limit. A link's marks spilled across the lines above and below it: over half of the neighbouring text fell below 4.5 to 1.

The reviewer re-ran all four and confirmed them, with one caution: **they depend on the fonts on the test machine.** With the colour emoji font hidden from Chrome, the first two disappear and the fourth nearly does. Only one machine was tested. Most people's machines do have a colour emoji font.

Not counted as wins: a very long page address is accepted and then crashes the compiler part-way, leaving half a site. That's a defect in the compiler, not a break of an obligation.

Two more are arguable: a name made of a character that draws nothing; and an SVG picture file that, opened directly through a link, runs its own script.

**What nobody broke.** The attacker found no way to get markup, an attribute, a style, a script or an id into a compiled page. No duplicate id, no hidden focusable element, no keyboard trap, no missing image alternative. The reviewer tried again at those, with 29 odd link names, 24 kinds of link target and several keyboard probes, and also found nothing. All four breaks are against contrast. That is an absence of a found break, on one browser and one machine. S has no partial pass, and this isn't one.

## The central finding: a true proof and a failing page

Lean has a theorem for contrast: every piece of text gets a colour pair that meets 4.5 to 1. It is true. Lean's checker accepts all four winning attack sites. Chrome shows failing contrast on them.

Both are true because they are about different things. The reviewer showed exactly how. The colour model **throws the text away**. It keeps only a label for each piece of text, such as "body text on the page background", and the theorem says that label's two colours pass. It would be just as true of a site the checker rejected. It never looks at a single character.

Between that label and the screen sit things the model leaves out:
- which font draws each character, which depends on its neighbours, the declared language and the fonts installed;
- whether that font uses the text colour at all. A colour emoji font doesn't;
- whether the ink stays inside its own line;
- whether only text is painted as text. A broken image paints its alternative text;
- whether an image file really is an image.

Experiments 1 and 2 found that a page can't be judged by modelling what a browser paints. This experiment met the same wall from the other side: restricting what an author can write controls the stylesheet, not the browser's text machinery.

## M: did Chrome agree with the prediction?

On both rebuilt sites, yes: no mismatch on 68 pages in either colour scheme, over 1,555 interactive elements and 5,164 pieces of text. That is real evidence that for ordinary content the compiler does what it says.

But the harness also reported nothing on two of the attacker's wins. It checks the cases its builder thought of. And it measured one browser, one window size, and never a visited link.

## P: what was proved, read carefully

There is a theorem for each of T1 to T7, with no gaps and only Lean's standard axioms. Read by their statements, not their names, they fall into two groups.

**Three are real.** They are false without the checker, and true with it:
- **T2:** if the checker accepts a site, every interactive element in the model has a name with a visible character and a role from a fixed list.
- **T3:** if accepted, no two ids in the model are the same.
- **T7:** if accepted, every image is either marked decorative or has a non-blank alternative.

**Three are true of any site at all, accepted or not,** because of how the model is written:
- **T1** (contrast): about colour labels, as above.
- **T4** (nothing focusable is hidden): the model has no way to hide anything except a decorative image.
- **T6** (keyboard): a fact about a ring of tab stops. The ring is assumed, not derived from the page. The reviewer found the model doesn't even count radio buttons after the first in a group.

**T5** (language) is in between: it shows every piece of text has a language code of the right shape. `und-Zsye` has the right shape.

All seven are about Lean's model of a page, and the model is not the page:
- The model has no link on the site name. The compiled pages do: 50 of Carrados's 51 pages have a link that no theorem covers.
- The model makes the current menu item a link. The page makes it plain text.
- The browser check (M) compared Chrome with the compiler's own prediction, not with Lean's model. So M passing doesn't confirm the proofs.
- T1 says "text", which is narrower than WCAG's 1.4.3. Words inside a picture pass T1 at any contrast.
- One hole between the two checkers: a site footer that no page uses is checked by Lean and not by Python. No site in the experiment has one.

On every site file in the experiment, whatever the Python checker accepted, Lean's checker accepted too.

## A fair summary

The reviewer's, which the coordinator adopts:

> We built a deliberately restricted way of writing web pages, and set out in advance to show two things: that any page written in it is guaranteed to meet seven accessibility requirements, and that it can still rebuild two real websites. It failed both tests. The rebuilt sites did not match the originals closely enough, partly because our measuring tool had flaws and partly because the language lacked ordinary things such as hints on form fields and sections that open and close; and an independent attacker produced accepted pages with unreadable text, using characters that the browser draws in its own colours or stacks on top of other writing. What survived is narrower and still worth having: nobody found a way to break the structural guarantees (names, ids, keyboard order, image alternatives) on real compiled pages in one browser on one machine, and the formal proofs are correct, but they are proofs about a simplified description of a page, not about what a browser paints.

Three ways to overstate this: "all seven were proved"; "the browser confirmed the proofs"; "it only failed on a comma". Three ways to understate it: "construction doesn't work"; "it couldn't rebuild the site" (77 of 8,141 words were counted lost on the held-out site, most of them only moved); "the proofs are empty".

## How much of the rebuild failure was the measure, the language, or the idea

The reviewer sorted the losses three ways. **This is an estimate made after seeing the held-out site. It is not evidence.**

- **The measure:** the site name counted twice; words that moved counted as lost; an always-open panel counted as extra words. The comparer was also too lenient elsewhere: it ignores lists, emphasis, language marks, everything in the page head, and what a form actually sends.
- **The language, avoidably:** a spoken name or tagline for the site (all 50 Carrados misses); hints and paragraphs inside forms; tick-box groups; named regions; `autocomplete`; page metadata. A second version could add these without touching a guarantee.
- **The idea, unavoidably:** the panel that opens and closes; text the server fills in; possibly the hidden spam trap; and all visual design.

If only the last group remained, the reviewer estimates 51 of 51 on Carrados and 14 to 16 of 17 on the held-out site, against a pass mark of 90%. That is a reason to test a second version on a new site. It is not a pass.

## What this doesn't show

- That construction can't work. A richer language, a font with known coverage and no fallback, and a limit on stacking marks might close the holes found here. Or an attacker might find the next ones. Only another pre-registered test would say.
- Anything about sites less disciplined than these two.
- Anything about other browsers or assistive technology.

## Corrections and housekeeping

- The frozen tools are unchanged from the freeze (`FROZEN.sha256`).
- One not-pre-registered figure is recorded and labelled: with one line changed in the comparer, 12 of 17 held-out pages are fully preserved. E fails either way.
- The Carrados browser check first showed 16 colour mismatches per scheme. The tool builder changed the stylesheet, not the harness, and re-ran. Only the held-out site's zero is a true first-time result.
- An ordinary captioned table inside a card, which the checker accepts, gives a colour mismatch in the harness. Neither rebuilt site has one. So "zero mismatches" is a fact about these two sites.

## Defects to fix before any next experiment

Carried forward under the rule adopted after Experiment 2.

1. Ship one font with known coverage, and no fallback, in place of `sans-serif`.
2. Read and check image files. Refuse SVG, or serve it only as an image.
3. Put the site-name link, the current menu item, and the compiler's rules for building names into the Lean model.
4. Compare Lean's model with Chrome directly, not through the compiler's prediction.
5. Make the Python checker check a site footer even when no page uses it.
6. Make the contrast theorem depend on the text, or stop calling it a contrast theorem.
7. Model the keyboard from the page, including every radio button.
8. Use a new held-out site. This one has now been seen.
9. Fix the comparer: don't count hidden duplicates, do count lists, emphasis, page metadata and what forms send.
