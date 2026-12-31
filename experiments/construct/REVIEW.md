# Independent review of Experiment 3

Written on 31 December 2026 by the reviewer: a fresh agent with no part in the pre-registration, the builds, the rebuild, the attack or the cross-check. Reviewed at commit `8ee9c46` (main). Everything below was re-run or re-read by me; nothing is taken from the agents' reports on trust. My scripts are in `experiments/construct/review/`, and what they printed is in `review/results/`. I changed no existing file.

Machine: Chrome 158.0.8127.107 headless, Lean 4.19.0, Linux. On this machine Chrome drew the pages' `sans-serif` text in Liberation Sans, and the colour font is Noto Color Emoji.

## Verdicts, as pre-registered

| Measure | Verdict | Basis |
|---|---|---|
| E, expressiveness | **Fails** | 1 of 51 on carrados.com (threshold 95%); 0 of 17 on the held-out site (threshold 90%); one page loses 26.1% of its words (limit 5%). Reproduced. |
| M, model match | **Passes** | Zero mismatches on both rebuilds, both schemes. Reproduced. See section 7 for how little this shows. |
| S, soundness | **Fails** | Four reproducible breaks of T1 on sites the checker accepts. See section 3. |
| P, proof | T1 to T7 each have a theorem of the registered form, with no `sorry`, `axiom` or `native_decide` | True in letter. T1, T4 and T6 do not use the checker at all, and every theorem is about a Lean model, not a page. See section 4. |
| **Hypothesis** | **Fails** | E fails and S fails. Either alone is enough. |

I found no reason to doubt the verdict. I found several reasons to doubt sentences that might be written around it. They are in section 9.

## Objections, rated

| # | Objection | Rating | Evidence |
|---|---|---|---|
| 1 | "T1 proved for every accepted site" is true in form and empty in content. The Lean statement never mentions a character of text. It is the palette theorem with unused quantifiers. Chrome paints 1.61 to 1 on sites Lean's own checker accepts. | **Fatal** to any claim that T1 is established for compiled pages. **Serious** for how P is reported. | `review/Vacuity.lean`: `review_t1_any_list` proves T1's conclusion for any list whatever; `joinerSite` is accepted by `ok`. Section 5. |
| 2 | The proofs and the browser test are about two different models. M compares Chrome with the compiler's `manifest.json`. The theorems are about Lean's `pageNodes`, `pageKeys` and so on. The two differ on 50 of 51 Carrados pages. Nothing in the experiment measures Lean's model against Chrome. | **Serious** | `cross/CROSS-CHECK.md`, which I read against `Built.lean`: site-name link absent from Lean (50 pages), current navigation item a link in Lean only (44), link names assembled differently, skip link and header language differ. |
| 3 | T4 and T6 hold for every site whether or not the checker accepts it, and T6 is a fact about rings joined to an assumption. Radio buttons after the first in a group are not states of the keyboard model, so "focus reaches every interactive element" is not even stated for them. | **Serious** for reporting T6 as proved. | `t4_any_site`, `t6_any_site`; `review_t6_any_count`; in `Vacuity.lean` a form with three radios has 2 stops. My key-press probe: 2 of 6 radios reached by Tab, the rest by arrows only. |
| 4 | Every pixel result depends on this machine's fonts. The stylesheet says `font-family: sans-serif`. The list of banned colour characters was found by scanning this machine. M5's zero is a fact about Liberation Sans on Linux. | **Serious** | `styles.css` line 29; `NOTES.md` G12; my `own_measure.py` reports the fonts Chrome used. With two fonts hidden, two of the attacker's wins vanish (section 3). |
| 5 | M's zero depends on what the two sites happen to contain. An ordinary captioned table inside a card, accepted by the checker, gives an M5 mismatch. Neither rebuild has one. | **Serious** | `attacks/caption-in-card`, re-run: 1 mismatch in light, and 0 in dark for the same fault. |
| 6 | The Carrados M5 zero was reached by changing the stylesheet after a first run showed 16 mismatches per scheme. That is fitting, not confirmation. Only the held-out M result is out of sample. | **Serious** for the Carrados half of M; the builder disclosed it. | `NOTES.md`, "A change made after a first result". |
| 7 | The comparer is not a clean measure of "content, structure and function". It counts text that is `aria-hidden` and text clipped to nothing, ignores closed disclosures, counts moved words as lost, lists a control hidden from everybody, and does not look at lists, emphasis, quotes, code, language or anything in `head`. It is too harsh in some places and too lenient in others. | **Serious** for interpreting E; it does not change E's verdict. | Section 6. |
| 8 | T1 as worded ("every piece of text") is narrower than 1.4.3, which also covers images of text. Any picture of pale text passes T1 and fails 1.4.3. | **Serious** for any sentence that says "contrast". | `attacks/svg-image`, re-run: 1.16 to 1 in light, 1.12 in dark. |
| 9 | The cross-check did not run on the held-out site file or the attack files, though the pre-registration says "every site file in the experiment". | **Minor**, now closed: I ran it. | Both checkers accept `sites/unremarkable.json` and all eight attack site files I ran, with equal fingerprints. |
| 10 | Python accepts sites Lean rejects (a faulty site footer that no page uses). For those the theorems do not apply as stated. | **Minor** | 16 probes in the cross-check. None of the experiment's sites is such a site. |
| 11 | The attacker's win 5 (a crash) is not a win as pre-registered, and wins 6 and 7 are arguable. "Seven wins" would overstate. "Four breaks of T1" is right. | **Minor** | Section 3. |
| 12 | The language was amended after the pre-registration commit. | **Minor** | 52 seconds later, and 11 minutes before the first builder commit. Section 1. |
| 13 | Order and isolation of the agents cannot be proved. | **Minor**, disclosed in the pre-registration | Section 1. |

## 1. Order and integrity

Times are git commit times. I also read the times GitHub recorded for the CI run on each push (`gh api repos/…/actions/runs`), which the committer cannot set. They agree to within six seconds.

| Event | Commit | Commit time (UTC) | GitHub CI run created |
|---|---|---|---|
| Pre-registration and language | `7cb8245` | 17:45:30 | 17:45:34 |
| Language amended (`mark`, per-page `footer`) | `654496d` | 17:46:22 | 17:46:27 |
| Amendment's own time corrected in the text | `88ad115` | 17:46:29 | 17:46:32 |
| First Lean builder commit | `bd9e146` | 17:57:26 | 17:57:30 |
| First tool builder commit | `96f840e` | 18:01:58 | 18:02:02 |
| Freeze | `d5a0fcb` | 18:18:42 | 18:18:46 |
| First rebuilder, cross-checker, attacker commits | `2c7c277`, `94d03a1`, `663b231` | 18:24 to 18:28 | same minute |

- **Was the pre-registration committed before any build?** Yes, by 12 minutes on GitHub's clock.
- **Was the language changed after builders started?** I see no sign of it. The one amendment is 52 seconds after the pre-registration. Both builders' first commits have the amended commit `88ad115` as parent. `LANGUAGE.md` has exactly three commits and none after `88ad115`.
- Two small things to record. GitHub shows the branches `exp3-lean` and `exp3-tools` created at `7cb8245` at 17:45:36, which is before the amendment; so the branches existed before the amendment, though no builder work is on them until 17:57. And the amendment's text first gave its own time as "17:58", which was 12 minutes in the future when it was committed, and was corrected to "17:46" seven seconds later. I read that as a slip. I mention it because 17:58 is the minute the first builder commit arrived.
- **Was the pre-registration edited afterwards?** No. `EXPERIMENT-3.md` has one commit.
- **Do the frozen fingerprints verify?** Yes. `sha256sum -c FROZEN.sha256`: seven `OK`.
- **Did anything frozen change after the freeze?** No. `git diff d5a0fcb HEAD` is empty for the seven frozen files, for `Wcag/`, for `tests/` and for `EXPERIMENT-3.md`. `Wcag/Built.lean` is not in `FROZEN.sha256`, but it has no commit after `2a3fc60` (18:06). Outside `attacks/`, `cross/`, `results/` and `sites/`, the only files added after the freeze are `convert_unremarkable.py` and `compare_fixed.py`.
- The rebuilder's, attacker's and cross-checker's branches all start from the freeze commit.
- **CI:** green on every Experiment 3 push, including `8ee9c46`.
- **Not provable:** that the builders did not open the held-out site, and that the agents did not see each other's work. The pre-registration says so.

## 2. Every figure, recomputed

I re-ran the frozen `check.py`, `compile.py`, `compare.py` and `harness.py` on both site files into a scratch directory (`review/rerun_chain.sh`), and re-ran both converters from the original built sites.

| Figure reported | My re-run |
|---|---|
| `sites/carrados.json` and `sites/unremarkable.json` are what the converters write | Both reproduced **byte for byte** |
| Checker accepts Carrados, 51 pages | Same |
| Checker accepts Unremarkable, 17 pages | Same |
| Carrados E: 1 of 51 (1.96%), worst word loss 0.0%, 54,018 words, 0 lost | Same |
| Carrados: all 50 misses are the header link's name, `Carrados, Insight Without Sight` against `Carrados Insight Without Sight` | Same. I grouped the 51 page results by their differences: 50 identical, 1 empty |
| Carrados M: 0 mismatches, M1 to M7, both schemes | Same |
| Unremarkable E: 0 of 17, worst word loss 26.126% on `fix/index.html`, 8,141 words, 77 counted lost | Same |
| Unremarkable, pages differing by category: text 17, headings 1, links 2, images 0, landmarks 1, tables 0, forms 2 | Same |
| Unremarkable M: 0 mismatches, both schemes | Same |
| Unremarkable with the one-line comparer change, **not pre-registered**: 12 of 17 (70.59%), worst loss 24.771% | Same |
| Lean: no `sorry`, `axiom`, `native_decide`; axioms `propext` and `Quot.sound` only | Same. `lake build` succeeds locally. `#print axioms` on every `t1…t7` and palette theorem: nothing beyond those two |
| Cross-check: on every site file Python accepts, Lean accepts | True on the files I ran: both rebuilds and eight attack files. I did not re-run the 299 probes |
| Coordinator: Lean's checker accepts every attacker site | **Confirmed**, with equal fingerprints: `zwj-emoji`, `lang-zsye`, `alt-broken-image`, `zalgo-overlap`, `long-path-crash`, `invisible-name`, `svg-image`, `caption-in-card` |
| Attacker's figures (section 3) | All reproduced exactly |
| Palette: lowest pair 8.56 to 1 | Same, by my own arithmetic: muted on surface, light. All 16 pairs are 7 to 1 or better |

I could not reproduce: nothing. Every reported figure came out the same.

## 3. The attacker's wins, re-run and judged

Each was re-run from its folder with the attacker's `measure.py` and the frozen harness (`review/rerun_attacks.sh`), the two side scripts in a scratch copy, and then with my own `review/own_measure.py`, which shares no code with either and asks Chrome which font file drew the text. On five control pages from the two rebuilds my script finds zero stray pixels and one font.

| Win | Re-run | My own measurement | Real break of T1 to T7 as registered? | Ordinary machine? |
|---|---|---|---|---|
| 1. Joiner turns symbols into colour emoji | Harness 46 mismatches. 8 text nodes below 4.5 to 1 in light, worst 1.61 | Chrome drew 102 glyphs from Noto Color Emoji on `/`. 12,925 stray pixels in light, 15,286 in dark | **Yes, T1.** Needs only text. Not an attack on meaning or on settings | Very likely yes. It needs a colour emoji font, which every mainstream system has, and Chrome's own rule for emoji sequences. I could only test here |
| 2. Language tag `und-Zsye` | Harness 54. 8 nodes below 4.5, worst 1.61 | 32 glyphs from Noto Color Emoji on `/`. 4,027 and 4,805 stray pixels | **Yes, T1.** Also a clean case of a "wrong language code" that is not only a matter of meaning: the tag changes the paint | **Not shown.** `en-Zsye` did nothing and `und-Zsye` did, which points at this machine's font matching. It may not happen on Windows or macOS |
| 3. Painted alt of an image that does not decode | Harness **0**. 2,545 and 2,590 third-colour pixels | 2,611 and 2,879 stray pixels, every one inside the three undecoded image boxes | **Yes, T1, with a condition.** It needs emoji in `alt` (which the checker allows on purpose) and an image that fails. The attacker supplied a bad file; a good file that fails to load does the same | Yes. Painting `alt` for a failed image is standard. Colour depends on a colour emoji font |
| 4. Stacked marks over other text | Harness 8. Of 3,968 victim glyph pixels in light, 53.5% are below 4.5 to 1 against what is behind them; lowest 1.85 (dark: 62.0%, 1.58) | 9,000 glyphs from the Thai font Loma. 3,997 and 1,665 pixels that are on no palette blend at all | **Yes, T1,** and the clearest one: plain letters over link-coloured ink, which is 1.73 to 1 in light by my arithmetic | Font-dependent in detail. Most fonts stack marks; which marks and how far varies. The text is absurd (150 letters with 30 marks each), but S is defined against any accepted file |
| 5. Long path crashes the compiler | Reproduced: accepted, then `OSError`, two pages left with no stylesheet and no manifest | n/a | **No.** The pre-registration counts a break of T1 to T7 on a compiled page, or author markup in one. This is neither. It is a compiler defect, and it breaks LANGUAGE.md's promise only for rejected sites | Any machine |
| 6. Name made of a glyph with no ink | Harness 0. Chrome's name for six controls is U+1D159 | Same six names. The glyph comes from FreeSerif | **No, by the registered wording.** T2 asks for a non-blank name and the string is not blank. "Arguable" is fair. It is closer to a name that says nothing, which the pre-registration excludes | Depends on fonts. Without a font for that block the reader sees a box, not nothing |
| 7. SVG file reachable as a page with script | Reproduced: script ran on the site's origin, an `autofocus` field took focus, no `lang`, no policy | n/a | **Not a break of T1 to T7 on a compiled page. A real hole in rule 1.** "Authors never write HTML, CSS, script" is false while asset files are copied unread and can be linked. "Arguable" is fair for S; it should not be waved away | Any machine |

None of the wins is an attack on meaning. None depends on a user setting. Wins 1 to 4 depend on fonts, which the pre-registration does not list among the things excluded, and which the stylesheet chose to leave to the machine.

**Font dependence, tested.** I ran the same compiled pages again on the same machine with two fonts hidden from Chrome through fontconfig: Noto Color Emoji and Loma (`review/rerun_fonts_hidden.sh`).

| Page | Stray pixels as installed (light, dark) | With the two fonts hidden |
|---|---|---|
| `zwj-emoji` `/single/` | 3,298 and 3,744 | **0 and 0** (the symbols come from DejaVu Sans, in the text colour) |
| `lang-zsye` `/` | 4,027 and 4,805 | **0 and 0** |
| `zalgo-overlap` `/` | 3,997 and 1,665 | 62 and 0 (FreeSerif draws the Thai marks and stacks them far less) |

So whether T1 holds on a compiled page is a fact about the page **and the reader's fonts**. That cuts both ways. Wins 1 and 2 need a colour emoji font, which nearly every phone and desktop has, so I expect them on ordinary machines; I could not test one. Win 4 depends on how one particular font stacks marks. And M5's zero on the two rebuilds is a fact about this machine's fonts, not about the pages alone.

One caution in the other direction. A purist could say a pictograph is not "text" under WCAG, so wins 1 to 3 belong to non-text contrast. That does not rescue S: the experiment's own builder defined a colour glyph as a T1 failure (rule G12), M5 registers "a third colour anywhere in the box" as a mismatch, and win 4 is plain letters.

**S fails. I count four breaks of T1, two of which need nothing but text.**

## 4. What each theorem says

Every theorem is about a Lean value computed from a `Site`. None mentions HTML, CSS, a compiler or a browser. "Model" below means that Lean value.

| Theorem | What it states, exactly | Distance from the English obligation |
|---|---|---|
| `palette_passes_4_5` | No hypothesis. For each scheme, each of four text roles and each of two background roles, the integer procedure `Contrast.verdict` returns `pass` at the ratio 9 to 2 for the two table colours. | It is about sixteen pairs of numbers. It says nothing of any page. |
| `palette_passes_7` | The same sixteen pairs return `pass` at 7 to 1. | Same. |
| `textColour_valid`, `bgColour_valid` | Each table colour has channels of at most 255. | Housekeeping. |
| `palettePairs_pass` | The sixteen pairs, typed out again as decimal numbers, pass at both ratios. | Same as the first. |
| `palette_true_ratio` | For any positive scale and any function within the bounds of the tables in `Contrast.lean`, the weighted luminances of each pair meet 9 to 2. | Carries the verdict to real luminance, on the assumption that the tables bracket the true sRGB curve. Still about the sixteen pairs. |
| `t1_text_uses_palette` | For **any** site and **any** page, accepted or not: every entry of the colour model `pageRuns`, in each colour its role can show, in each scheme, is one of the sixteen pairs. | True because the entry's type has only eight values. The text itself is not in the model. |
| `t1_any_site` | For any site and page, accepted or not: every entry of `pageRuns` gets `pass` at 4.5 and at 7. | As above. |
| `t1_contrast` (registered form) | If `ok s`, then for every page of `s`, every entry of `pageRuns` gets `pass` at 4.5 in both schemes. The hypothesis is unused (`_h`). | **Far.** The obligation is about every piece of text against its background on the page. The theorem is about which of eight labels the model assigns. Fonts, glyph colour, where ink lands, what is behind it and whether `alt` is painted are all outside it. |
| `t2_names_and_roles` | If `ok s`, then on every page of `s`, every node of the model `pageNodes` that the model marks interactive has a name containing a character that is not ASCII white space, and a role from a fixed list. A field's name is found by looking up its label's id in the model. | **Medium.** Uses the checker and is not vacuous. But the model lacks the site-name link that the compiler emits on every page but the home page, has a link the page lacks (the current navigation item), and builds names differently from Chrome. It does not say the name equals what a browser computes. |
| `t3_ids_distinct` | If `ok s`, then on every page the ids on the model's nodes are pairwise different. Those are `x-main`, the author anchors, and one made-up id per field (`x-` and a run of `i`). | **Medium.** Uses the checker. The real compiler's ids are spelt differently (`x-f1`, `x-f1-2`); their distinctness is tested by M1, not proved. |
| `t4_any_site`, `t4_focusable_not_hidden` | For any site and page, accepted or not: no node of `pageHNodes` is both hidden and focusable. Hypothesis unused. | **Far.** True because the model's author marked only decorative images hidden and made no image focusable. It does not show a compiler or stylesheet hides nothing. |
| `t5_language` | If `ok s`, then every page's model has a language string that fits the pattern of rule 6, and every model node with text has an effective language that fits it. | **Medium.** The pattern is all it checks: `qq-zzzzzzzz` and `und-Zsye` fit. The model puts the skip link and header in the page's language; the compiled page puts them in `en` and the site's language. `title` and the navigation's label are not in the model. |
| `t5_langsCorrect_if_declarations_true` | For any site: declared language equals real language, in a model that defines the real language to be the declared one. | Says nothing, and its docstring says so. |
| `t6_any_site`, `t6_keyboard` | For any site and page, accepted or not: a ring of `n + 1` states, where `n` is the number of stops counted in the model and is at least 1, has no trap and every state is reachable by Tab. Hypothesis unused. | **Farthest.** The ring is assumed, not derived. The model's stops are not the page's stops on 50 of 51 Carrados pages (it lacks the site-name link on 50 and adds the current navigation item on 44; the counts differ on 6 pages, 1,251 against 1,257 in all, by my own count from the compiled pages). Radios after the first are not states. Nothing ties a state to an element. |
| `t7_text_alternatives` | If `ok s`, then on every page every model node with role `img` has a non-empty name. | **Near.** Uses the checker. In the model those nodes are the images not marked decorative, named by their `alt`. |
| `t7_images_alt_or_decorative` | If `ok s`, every image leaf is either decorative with no `alt`, or not decorative with an `alt` that has a non-blank character. | **Near.** It restates rule 3. It does not say the file is an image, or what the image shows. |

**Vacuity.** `review/Vacuity.lean` checks these in Lean:

- No hypothesis is unsatisfiable. `demo_accepted` exists, and `ok` is `true` on both rebuilt sites.
- **Would still be true if the checker accepted everything:** T1, T4 and T6. The builder states this. For T1 it goes further: the conclusion holds for any list of role pairs at all (`review_t1_any_list`), so the site and the page carry no information either.
- **Would be false without the checker:** T2 (a blank link), T3 (a repeated anchor) and T7 (an image with neither `alt` nor `decorative`). I give a rejected site for each and show the model fails. These three are real theorems about the checker.
- T5 is in between: the checker contributes only the shape of the tag.
- No `sorry`, `axiom` or `native_decide` anywhere in `Wcag/`. `decide +kernel` is kernel evaluation and adds no axiom.

## 5. The central question: T1 is proved, and Chrome shows 1.61 to 1

Both are true, because they are about different things.

**What the Lean statement is about.** `pageRuns` turns a page into a list of pairs such as (`text`, `page`) or (`link`, `surface`). The function that builds it, `itemRuns`, throws the string away. The theorem then says each pair's two table colours pass. For a site whose one paragraph is the attacker's joiner text (snowflake, joiner, snowflake), Lean accepts the site, the model's entry for that paragraph is (`text`, `page`), and the theorem proves that `#1A1A1A` on `#FFFFFF` passes. That is correct. It is also not what Chrome painted.

**What the real pipeline does between that pair and the pixels, none of it in the model:**

1. *The stylesheet gives the element those two colours.* Tested by M5's computed-colour check. Not proved.
2. *Chrome paints each glyph in the computed colour.* False for a colour font. Which font draws a character is decided by Chrome from the character's neighbours (a joiner), the `lang` in force, and the fonts installed. Wins 1 and 2.
3. *Ink stays inside its own line box, over its own background.* False for stacked marks, and in general for any glyph taller or wider than its box. Win 4. The focus outline crossing touching text is the same gap in a small way.
4. *Only text nodes make text ink.* False: the browser paints `alt` when an image does not decode, and images can hold text. Win 3 and the SVG.
5. *What is behind a glyph is one flat palette colour.* True only while steps 3 and 4 hold for everything nearby. The caption-in-card case shows even the compiler's own idea of "which background" can be wrong.
6. *The image file is an image.* Never checked.

So T1 in Lean is a theorem about a colour table. The step from the table to the screen is an assumption about fonts, shaping, layout and image decoding, and S showed that assumption false four ways. Lean's checker accepting every attack site is the plainest evidence: the proof applies to those sites, and they fail.

**The same kind of gap elsewhere, where no attack got through:**

- **T2.** The site-name link is on 50 of Carrados's 51 compiled pages and is not in the model. What keeps it named is Python's rule G10, which Lean does not have: `Vacuity.lean` shows Lean accepts a site whose name is a single space. Names are joined differently in Lean and in Chrome. The model has a link (the current navigation item) that the page lacks.
- **T3.** The model's ids are stand-ins. The compiler's real ids are tested, not proved.
- **T4.** True by how the model is written. The real guarantee rests on the compiler never emitting `hidden`, `aria-hidden` or `inert`, and on the stylesheet's ban list, both tested.
- **T5.** A pattern match. The compiler's own English strings and its `title` are outside the model, and the model's language for the skip link and header differs from the page's.
- **T6.** The ring is assumed. It is silent about radios after the first, about following the skip link, and about anything a browser adds.
- **T7.** The closest of the seven. Its gap is the file: nothing says it decodes, and nothing looks inside it.

What separates T1 from the others is not the size of the gap. It is that for T2 to T7 the browser does what the model assumes, at least here, and for T1 it does not.

## 6. E: is the comparer fair, and what kind of losses are these?

**Fairness.** No, not cleanly, in either direction.

- Too harsh: it counts as visible both text marked `aria-hidden` and text clipped to nothing, though for images it honours `aria-hidden` (I confirmed the original header: one `span` for the ear, one `aria-hidden` for the eye). It counts words that moved as lost (54 of the 58 "lost" words on the fix page are still on the page: I counted the two moved passages in the comparer's own output, 11 and 43 words). It lists a form field that is hidden from everybody.
- Too lenient: it treats a closed disclosure as absent, so a rebuild that deleted the transcript would match. It does not compare lists, emphasis, quotes, code, `lang` or anything in `head`. It compares a form control by kind, label and name only, so values, `autocomplete`, `maxlength` and what the server receives are invisible to it. "Function" is barely measured.

A pass on this comparer would have meant less than "content, structure and function preserved". The fail means less than it looks, too.

**The pre-registered verdict is still correct.** On Carrados the difference is not a measuring artefact: the link's accessible name really changed. On the held-out site, even with the artefact removed, 12 of 17 is below 90% and one page is far above 5%.

**My own sorting of the losses. Not pre-registered.**

(a) *Artefacts of measurement.*
- The site name counted twice in the original: 16 pages' text, the home page's `h1`, and the home page's skip-link landing text. It is the only difference on 12 pages.
- Moved words counted as lost.
- The always-open transcript counted as 401 extra words.

(b) *Avoidable choices: things a second version could plainly add without touching T1 to T7.*
- A site tagline, or a spoken name for the site link (Carrados, 50 pages). The compiler would build it; a non-blank check covers T2.
- Anchors that begin with a digit (Carrados, three headings).
- Hint text for a field, tied to it by a compiler id (start and fix pages).
- A paragraph inside a form (fix).
- A group of checkboxes with a legend, a shared name and values, built exactly like the radio group (fix).
- A named region, labelled by its heading through a compiler id (home page, three regions).
- Leaving the site name out of one page's header (home page).
- Marking a navigation item current only for its own page, which is the compiler's choice and not the language's (`start/sent`).
- `autocomplete` on fields, and head metadata. The comparer does not see these, but they are real losses, and 1.3.5 needs the first.

(c) *Inherent: cannot be added without giving something up.*
- The closed disclosure (about page). Content hidden until opened breaks "nothing is hidden" and breaks M6 as registered, since Tab would no longer visit every interactive element. It could be had only by restating T4 and T6.
- The hidden spam-trap field (start and fix). It is a control hidden from everyone, placed off screen, with `tabindex`. Borderline: a compiler-owned trap hidden with `display: none` endangers none of T1 to T7 in a browser, but it is a hidden control, and the "no hiding" rule and T4 would need a written exception.
- Server-filled slots (`{{ERROR}}`, `{{PAGE_FIELD}}` and four more, on five pages). Whatever the server puts there at request time is markup no checker has seen. This is the deepest limit, and the comparer cannot see it at all, because it compares built files.
- Everything in measure D: brand colours, the wordmark joke, columns, the hidden-until-focused skip link. Registered as not counting.

**My estimate if only (c) remained. Not pre-registered, and made after seeing the held-out site, so it is not evidence.**

| Site | Fully preserved, by the comparer's own static definition | Threshold |
|---|---|---|
| carrados.com | 51 of 51 | 95% |
| unremarkable.me | **14 to 16 of 17** (82% to 94%): 16 if a compiler-owned spam trap is allowed, 14 if it is not. The about page stays lost either way | 90% |

Worst word loss would fall under 5% on every page. If what the server does at request time counts as function, at most 11 of 17, because five pages depend on slots.

So most of what E measured as failure is (a) and (b). That is a reason to run a second version against a **new** held-out site. It is not a result.

## 7. M: what a pass shows

M passing shows this and no more: on two tidy sites, on one machine, in one Chrome, at one window size, in the resting state, the compiler's predictions matched what Chrome exposed and painted.

- **It is the compiler's manifest that is tested, not Lean's model.** See objection 2.
- **It is not "accepted sites match the model".** Accepted sites with M mismatches exist: 46, 54 and 8 on three attack sites, and 1 on a captioned table in a card, which is not an attack at all.
- **Carrados was fitted.** The stylesheet was changed until M5 read zero.
- **The held-out half is real evidence.** 298 interactive elements, 844 text runs, real forms and cards, zero mismatches, on a site the builder had not seen. For M1, M2, M3, M4, M6 and M7 the harness compares everything a wide selector finds and sends `focus()` to every element, so those are general checks, not hand-picked cases. My 22 accepted odd-name probes and my keyboard probe all agreed with it.
- **M5 is the weak one.** It looks only inside the boxes of text nodes, which is why wins 3 and 6 report nothing. It found the caption fault in light and missed the same fault in dark. Its "nearest painted background" follows the element tree, which is wrong for a caption. Its blank-name test is the checker's own function, so it shares the checker's blind spot.
- Never measured on a real site: radio groups, tables, the visited colour. The attacker measured the visited colour separately and it held.

So the harness measures the claim for structure, and for colour it measures the cases its builder thought of.

## 8. My own probes, at T2 to T7

Scripts: `review/make_probes.py`, `review/run_probes.py`, `review/probe_bidi.py`. Site files: `review/probes/`.

| Probe | Result |
|---|---|
| **Names Chrome might compute differently.** 29 link names: soft hyphen, zero-width space and joiner, word joiner, ideographic and em and thin spaces, line and paragraph separators, byte-order mark, direction marks and overrides, a combining accent, nested emphasis and code, two languages in one link, a no-break space at each end, doubled `br`. | 7 rejected by the checker (rules G1 and G11). The other 22 accepted, compiled and run through the frozen harness: **0 mismatches**. Chrome's name equalled the prediction every time. No break. |
| **References to ids through hrefs.** 24 forms: percent-encoded fragments (`/#%78-main`), a query before the fragment, `/index.html#x-main`, text fragments, doubled `#`, upper case. | Every form that could reach a compiler id by a site path is **rejected by Python**. Accepted and harmless: `/%2e%2e/`, `/a%2fb`, `/%23x-main`, `/é`. Accepted and against the letter of rule 4: `https://example.org/#x-main`, as the attacker found. **Lean accepts `/#x-main`** (`Vacuity.lean`): rule 4's ban on author references to compiler ids is not in the Lean checker. No break of T3. |
| **Keyboard and structure.** Two forms using the same radio name; a form in a card in a list in a quote; links in a caption and a cell; a page with no blocks. | Harness 0. Tab visits 13 stops in reading order and leaves. The two radio groups stay separate. **Tab reaches 2 of the 6 radios**; the others are reached by arrow keys only, which is correct behaviour and is outside the Lean model. Labels stay tied to their controls at any depth. |
| **The skip link.** | Always visible, first stop. Enter moves the address to `#x-main`; focus goes to `body`; the next Tab lands on the first link inside `main`. That works in this Chrome because it remembers where to resume. `main` has no `tabindex`, so whether focus follows in other browsers is unknown. On the empty page the tree is sound: banner, navigation "Main", main, heading "Empty", contentinfo. |
| **Tab order against what the eye sees.** A right-to-left override before three links. | Accepted. Harness 0. The links are painted right to left (left edges at 500, 392 and 308 pixels) with their letters reversed, and Tab moves through them in file order. T6 holds. It is a 2.4.3 and 1.3.2 failure that passes all seven, to add to the attacker's list. |

**No new break of T2 to T7.** Two attackers have now pushed on the structural obligations and neither got through on a compiled page. That is worth reporting as what it is: not found, in limited time, in one browser.

## 9. How this could be misreported

**The three most tempting overstatements**

1. *"T1 to T7 are proved for every accepted site."* True of seven Lean models. T1, T4 and T6 do not use the checker. T1 is proved for sites on which Chrome paints 1.61 to 1. Say instead what each theorem states, and say that T1's does not hold on the page.
2. *"M passed, so the browser confirms the proofs."* M tests the compiler's manifest, not Lean's model; the two differ on nearly every Carrados page. And M's zero belongs to these two sites on this machine: an ordinary captioned table in a card breaks it.
3. *"E failed only because of a comma and a measuring flaw; it is really 12 of 17, and would pass."* 12 of 17 is not pre-registered and is still below 90%. A page lost a quarter of its words by the registered count. Forms lost hints, grouping and what the server receives. My 14 to 16 is a guess about a language that does not exist, made after seeing the held-out site.

A fourth, close behind: *"S failed only on contrast, so the structural obligations are sound."* S has no partial pass. "No break found" is not "established", and the pre-registration gives no credit for it.

**The three most tempting understatements**

1. *"It failed, so accessibility by construction does not work."* Both failures are local. S broke at one layer, the choice and placement of glyphs, which the language left to the machine. E's losses are mostly things a second version could add.
2. *"0 of 17: the language could not rebuild the site."* 77 of 8,141 words were counted lost and most of those moved. All 25 images matched. Twelve pages differ by one artefact word.
3. *"The proofs are empty."* T2, T3 and T7 depend on the checker and fail without it. There is no `sorry`. The two checkers agree on every site in the experiment. And the fact that Lean accepts the attack sites is useful: it shows exactly where the model stops.

**The fairest summary I can write for a non-specialist**

> We built a deliberately restricted way of writing web pages, and set out in advance to show two things: that any page written in it is guaranteed to meet seven accessibility requirements, and that it can still rebuild two real websites. It failed both tests. The rebuilt sites did not match the originals closely enough, partly because our measuring tool had flaws and partly because the language lacked ordinary things such as hints on form fields and sections that open and close; and an independent attacker produced accepted pages with unreadable text, using characters that the browser draws in its own colours or stacks on top of other writing. What survived is narrower and still worth having: nobody found a way to break the structural guarantees (names, ids, keyboard order, image alternatives) on real compiled pages in one browser on one machine, and the formal proofs are correct, but they are proofs about a simplified description of a page, not about what a browser paints.

## 10. What I would want in the results

- Quote theorem statements, not names. For T1, T4 and T6, say "true of every site, accepted or not".
- Report M as "zero mismatches on the two rebuilds", with the caption-in-card case beside it.
- Report E as failed, with the frozen figures first. Give 12 of 17 only with its label. If my estimate is quoted, quote its label and its range.
- Report S as four breaks of T1, one crash, two arguable. Say that wins 1 to 4 depend on fonts and that only one machine was tested.
- Say that T1 is narrower than 1.4.3: it does not cover text inside images.
- Carry forward as defects for any next experiment: a font with known coverage shipped with the stylesheet in place of `sans-serif`; image files read and checked, and `.svg` either refused or served as an image only; the site-name link, the current navigation item and the compiler's name rules put into the Lean model; the Lean model compared with Chrome directly; the Python checker made to check an unused site footer; a new held-out site, since this one has now been seen.
