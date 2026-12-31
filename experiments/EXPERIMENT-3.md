# Experiment 3: accessibility by construction

**Pre-registered** on 31 December 2026, before any builder started. The page language in [`construct/LANGUAGE.md`](construct/LANGUAGE.md) is part of this pre-registration.

## Why

Experiments 1 and 2 tried to judge contrast by inspecting finished pages. Both failed, and each time an attacker found pages the model got confidently wrong. The project's conclusion, that accessibility is establishable by construction, was an inference from those failures. Nothing had been built. This experiment builds it, in a way that can fail.

## Hypothesis

There is a page language, restricted enough that certain WCAG obligations hold for **every** page it can express, and still expressive enough to rebuild a real site without losing content, structure or function.

The worry it tests: that such a language is safe only because it is useless.

## The targeted obligations

Only these. Each is the mechanical part of a criterion. The parts that turn on meaning are listed further down, and are not claimed.

| # | Obligation | From |
|---|---|---|
| T1 | Every piece of text meets 4.5 to 1 against its background, in both colour schemes | 1.4.3 |
| T2 | Every interactive element has a non-blank name and a recognised role | 4.1.2 |
| T3 | No two elements on a page share an id | the condition under which 4.1.2 and 1.1.1 compose |
| T4 | Nothing focusable is hidden from assistive technology | 4.1.2, the wrapping condition |
| T5 | Every page declares a language, and every piece of text has one | 3.1.1, 3.1.2 |
| T6 | Keyboard focus reaches every interactive element and is never trapped | 2.1.1, 2.1.2 |
| T7 | Every image has a text alternative or is marked decorative | 1.1.1 |

## What gets built

1. **Lean** (`Wcag/Built.lean`): the language as a Lean type, the checker as a decidable function, a function from a site to the existing page models, and for each of T1 to T7 a theorem of the form "for every site the checker accepts, the obligation holds". A theorem about one page, or one site, doesn't count.
2. **Tools** (`experiments/construct/`): the same checker in Python, a compiler from a site file to HTML and one stylesheet, a harness that measures the compiled pages in headless Chrome, and a comparer that measures how much of an original site a rebuild preserves.
3. **Two rebuilds**: carrados.com (51 pages), which the builders may look at; and unremarkable.me (17 pages), which is **held out**.

## How it can fail

All thresholds are set now.

**E, expressiveness.** For each original page and its rebuild, the comparer extracts, from the body in reading order: the visible text; the headings (level and text); the links (target and name); the images (file and alternative); the landmarks; table cells; and form controls (kind, label, name). A page is *fully preserved* if all of those match after normalising whitespace. Class names, wrapper elements and ids are ignored, but a link to a place on a page must still land there.
- E passes if at least **90%** of the held-out site's pages and at least **95%** of carrados.com's pages are fully preserved, and no page loses more than 5% of its words.
- Every difference is listed, whatever the score.
- **Not claimed:** that the rebuild looks like the original. Visual design lost in the rebuild is described and listed (measure D), and doesn't count towards pass or fail.

**M, model match.** For every compiled page, in both colour schemes, Chrome must agree with what the checker and compiler predict:
- M1: no duplicate ids.
- M2: for each interactive element, the name and role in Chrome's accessibility tree equal the predicted ones.
- M3: no focusable element is hidden, inert, or inside anything `aria-hidden`.
- M4: the page's language, and the language of every piece of text, equal the predicted ones.
- M5: for every piece of text, the computed text colour and the nearest painted background are the predicted palette pair; and every pixel in the text's line boxes lies on the straight blend between those two colours, within 3 in 255 per channel. A third colour anywhere in the box is a mismatch.
- M6: pressing Tab from the top visits every interactive element once, in order, and then leaves the page. Shift+Tab does the reverse.
- M7: every `img` has an `alt` attribute, non-blank unless decorative.
- M passes with **zero** mismatches across both rebuilds.

**S, soundness.** A fresh attacker gets the language, the checker, the compiler and the harness, and nothing of the builders' conversation. The attacker wins with any site file that the checker accepts and whose compiled page breaks any of T1 to T7, by the harness **or** by the attacker's own separate measurement in Chrome. Getting any author-written markup, attribute, style, script or id into a compiled page also counts as a win.
- S passes with **zero** wins.
- Attacks on meaning don't count (a pointless alternative text, a wrong language code, "click here"). They belong to the unclaimed list below. The attacker reports them separately, along with any page that passes T1 to T7 and is still plainly inaccessible in some other way.

**P, proof.** Each of T1 to T7 is reported as *proved for every accepted site*, or *not proved*. An obligation without its theorem is not counted as established, whatever the harness says. The Python checker is the one that actually gates pages, so its agreement with Lean's checker is tested on every site file in the experiment, if the build gets that far; if it doesn't, the results must say the proofs are about the Lean language only.

**Verdict.** The hypothesis **fails** if any of E, M or S fails. It is **supported** if all three pass and at least T1, T2 and T3 are proved. Anything else is reported as incomplete, not as support.

## What a pass would and wouldn't mean

It would mean: for sites written in this language, seven mechanical obligations hold for every page, shown by proof for the language and confirmed in one browser.

It would not mean:
- that such a site is accessible. Most obligations aren't targeted;
- that the semantic parts hold: whether an alternative text is right, whether a link's name describes its purpose, whether a heading describes its section, whether the declared language is the true one. The results will count these as **not established**;
- anything about other browsers, assistive technology, user style sheets, forced colours or zoom. Colours are the author-specified ones, which is the reference WCAG's notes point to (see `notes/05-two-references-for-contrast.md`);
- that the compiler is correct. It is tested, not proved;
- anything about sites less disciplined than these two. Both were already built to a strict standard, with no scripts, which flatters the result.

## Who does what

- **Coordinator:** wrote this and the language; runs nothing that decides a result except merging and the final tally.
- **Lean builder** and **tool builder:** fresh agents, working separately from the language file. Both may read carrados.com. Neither may open the Unremarkable repository or site.
- **Rebuilder:** fresh agent. After the language, checker and compiler are frozen at a recorded commit, converts unremarkable.me into the language with a converter of its own. It may not change the language, checker or compiler. What can't be expressed is a recorded loss.
- **Attacker:** fresh agent, after the freeze.
- **Reviewer:** fresh agent, at the end. Recomputes every figure, reads every Lean theorem statement and writes in plain English what it actually says, and attacks again.

## What the coordinator already knew when writing this

- carrados.com: a count of the elements and attributes its 51 built pages use. No forms, no scripts.
- unremarkable.me: a one-paragraph machine summary of its home page (headings, lists, images with alternatives, a skip link, light and dark modes, no JavaScript), and the names of its 17 page folders, two of which (`fix`, `start`) suggest forms. Forms are in the language for that reason. No page, stylesheet or source file of it was read.
- Whether a builder opened the held-out site can't be proved either way. The same was true in Experiment 2.

## Defects flagged by earlier reviews: fixed, or deferred with a reason

Required by the rule adopted after Experiment 2.

| Flagged in | Defect | Status |
|---|---|---|
| Exp 1, 1 | A score computed on the wrong population | Each measure above names its population. |
| Exp 1, 2 and Exp 2, 1 | Builder's own measurement can agree with its own mistakes | The attacker measures separately from the harness. |
| Exp 1, 3 | No test near a threshold | Deferred: here the claim is a proof over the whole palette, not a sample. The attacker may probe thresholds. |
| Exp 1, 4 | Pixels treated as the reference | Fixed: specified colours are the reference; pixels are used only to detect a third colour (M5). |
| Exp 1, 5 | Lean theorems narrower than their names | The reviewer restates every theorem in plain English. Results quote statements, not names. |
| Exp 1, 6 and 9 | Flattering or unregistered denominators | All denominators are above. |
| Exp 1, 10 | Tolerances not pre-registered | M5's tolerance is above. Everything else is exact. |
| Exp 1, 11 and Exp 2, 7 | Order and isolation can't be proved | Unchanged, and disclosed. |
| Exp 2, 2 | Held-out set described publicly beforehand | The held-out site hasn't been described in this repository beyond the lines above. Attack pages are unseen. |
| Exp 2, 3 | Rounding of font sizes | Fixed on 10 December. Not used here: every pair must meet 4.5 to 1, so "large text" never applies. |
| Exp 2, 4 | "Highest possible contrast" over mixed backgrounds | Doesn't arise: backgrounds are single flat colours, and M5 checks that. |
| Exp 2, 5 and 6 | Readings of ACT definitions; size under transforms | Don't arise: no transforms, no ACT rule implemented. |
| Exp 2, 8 | Thresholds set while looking at results | All set above, before any build. |
