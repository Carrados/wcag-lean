# Cross-check: the Python checker against the Lean checker (Experiment 3)

Written by the cross-checker on 31 December 2026. It read `EXPERIMENT-3.md`, `LANGUAGE.md`, `Wcag/Built.lean`, `LEAN-NOTES.md`, `check.py`, `compile.py` and `NOTES.md`, changed none of them, and saw nothing of the held-out site.

The Lean theorems T2, T3, T5 and T7 say "for every site `s`, if `ok s = true` then …". Real pages are let through by `check.py`. So a theorem covers a real site only if Lean's `ok` accepts the same site. This file reports whether it does.

## What was run

- `json2lean.py` turns a site JSON file into a Lean file that defines the same site as a `Wcag.Built.Site` and evaluates `Wcag.Built.ok` on it with `#eval`. It checks no rule. Where the JSON holds something the Lean types can't hold, it stops and says what (shown below as "no Lean term").
- A **fingerprint** guards the conversion. The converter encodes the site as a list of numbers while it reads the JSON. Lean encodes the `Site` it ended up with the same way (`encSite` in `prelude.lean`). The two hashes must be equal. They were equal on all 339 files that have a Lean term, the 54,000-word Carrados site included. So no string was changed by escaping, and no list lost or gained an element.
- `verdict.py` runs `python3 -I check.py` and Lean on a file. `run_all.py` does that for every site file of the experiment and for 299 probes written for this check (`make_probes.py`, files in `probes/`).
- `funcs.lean` and `funcs_check.py` compare the small string tests one by one, away from whole sites.
- `compare_models.py` compares Lean's models of each page with the compiler's `manifest.json`.

Lean 4.19.0 from `/tmp/leantc` was used; it was already there, nothing was fetched. `lake build` succeeded locally. Carrados takes about 12 seconds in Lean.

## Verdicts

| | Experiment's files (90) | Probes (299) |
|---|---|---|
| Both accept | 3 | 68 |
| Both reject | 45 | 132 |
| Python rejects, Lean accepts | 19 | 59 |
| Python rejects, and the file has no Lean term | 23 | 24 |
| **Python accepts, Lean rejects** | **0** | **13** |
| **Python accepts, and the file has no Lean term** | **0** | **3** |
| Fingerprint mismatches | 0 | 0 |

The experiment's files are `sites/carrados.json`, the two files in `tests/valid/` and the 87 in `tests/reject/` (`expected.json` is not a site). The full tables, one row per file, are in `results/verdicts.md`; the raw results are in `results/verdicts.json`.

**On every site file of the experiment, no file that Python accepts is rejected by Lean.** Python accepts three: `sites/carrados.json`, `tests/valid/kitchen.json` and `tests/valid/hostile.json`. Lean's `ok` is `true` on all three, on the same site (fingerprints equal).

## Python accepts, Lean rejects: one cause, 16 probes

All 16 are the same thing: **a site footer that no page uses.**

`check.py` checks the site's `footer` only "in the context of each page" that shows it (and once on its own if the site has no pages). If every page has its own `footer`, the site footer is never looked at beyond being a list (`Checker.site`, the loop over `shaped`, and the `if not pages:` branch above it). Lean checks it always: `sitePartsOk` runs `itemOk`, `itemLevelOk` and the depth rule over `s.footer` whatever the pages do (gap 6 in `LEAN-NOTES.md`).

Each probe is the two-line base site, one page with its own footer, and a site footer holding one fault:

| Probe | The unused site footer holds | Lean's reason |
|---|---|---|
| `a02` | a blank heading | rule 2 |
| `a03` | a heading of level 5 | heading level |
| `a04` | an image with neither `alt` nor `decorative` | rule 3 |
| `a05` | an image with both | rule 3 |
| `a06` | a link inside a link | Lean's gap 1 |
| `a07` | a link with a blank name | rule 2 |
| `a08` | a text run with `lang: "english"` | rule 6 |
| `a09` | blocks nested 7 deep | rule 10 |
| `a10` | a field named `1x` | rule 9 |
| `a11` | a form with a blank submit text | rule 2 |
| `a12` | a heading with anchor `x-main` | rule 4 |
| `a13` | an image whose `src` is `../a.png` | rule 11 |
| `a18` | a radio option that is blank | rule 2 |
| `a14` | `[42, "text", null]`: not blocks at all | no Lean term |
| `a15` | `{"script": "alert(1)"}`: an unknown block | no Lean term |
| `a17` | a string with a lone surrogate (`\ud800`) | no Lean term |

**Which is right by LANGUAGE.md?** Lean. The grammar says a site's `footer` is `[block]`, and "a site that breaks any rule is rejected". A blank heading in the site footer breaks rule 2 whether or not a page shows it, and `[42]` is not a `[block]`. Python's reading is narrower than the file allows: it accepts sites that are not in the language.

**Does it matter?** Nothing unchecked reaches a page: the compiler never emits a footer no page uses. But the theorems as stated do not apply to such a site, because `ok s` is false. They would apply if `check.py` checked the site footer once regardless, or if the theorems asked only for `pageOk` on each page. Neither is the cross-checker's to change. Carrados is not such a site: one of its 51 pages uses the site footer, so Python checks it.

Two neighbours of this hole where both checkers accept, noted because a reader might expect otherwise: an unused site footer with a `javascript:` link (`a16`) and with a link to an anchor that exists nowhere (`m03`). Lean's `sitePartsOk` doesn't check hrefs, and Python doesn't check the footer. Neither reaches a page.

**Nothing else was found.** The other 283 probes and all 90 experiment files gave no case of Python accepting what Lean refuses. The function-level comparison says why that is likely to hold beyond the probes (below).

## Python rejects, Lean accepts: 78 files, by cause

All expected: `NOTES.md` lists these as rules the Python checker adds, and `LEAN-NOTES.md` lists the matching things Lean leaves unchecked.

| Cause (Python's label) | Files | What it is |
|---|---|---|
| R5, stricter links | 16 | `//host`, a backslash, white space, a control or invisible character in an `href`, `https://` with no host, empty `mailto:` or `tel:`, a fragment missing on another page. Lean takes any string starting `/`, `https://`, `http://`, `mailto:` or `tel:` |
| R5, a site with no pages | 3 | navigation and footer links of a site with no pages (`b03`, `b04`, `b07`). Lean checks links only on a page |
| R2, stricter blank test | 12 | a name made only of a lone combining mark, a private-use or unassigned character, U+FFFC, a variation selector, a language tag, or a format character outside Lean's list |
| R2, site name (gap G10) | 4 | a blank site name. Lean doesn't check the site name |
| G1 | 6 | control characters and non-characters in text (one also blank, R2) |
| G2 | 8 | empty or `.` path segments, two pages with one file, an output inside another |
| G4 | 5 | an image path that isn't an image type, or collides with a page or a compiler file |
| G11 | 5 | names not in reduced form (spaces at an end, runs of spaces, tabs) |
| G12 | 4 | emoji in painted text |
| G6 | 3 | inlines nested more than 8 deep |
| G9 | 3 | image width 0 or over 20000 |
| G7 | 3 | a radio field with no options (in one, the field name is bad too: Lean checks a radio's name only on its options, so with none it is never checked) |
| G8 | 2 | a field name used twice in a form |
| R4 (gap G3) | 2 | a site path whose fragment is a compiler id (`/#x-main`) |
| R3 | 2 | an `alt` made only of a combining mark; `"decorative": false` beside an `alt` (Lean reads `false` as absent, as its notes say) |

47 more files have no Lean term and Python rejects them: unknown keys, wrong types, `null`, fractional or negative numbers, `br` or `rule` that isn't `true`, a `method` or `kind` outside the lists, duplicate keys, files that aren't JSON. The Lean types can't say these, which is the language doing its job.

## The small tests, compared one by one

`results/functions.txt`:

```
ANCHOR    16105 strings, 149 accepted by both, 0 differences
FIELD     16105 strings, 312 accepted by both, 0 differences
PATH      16105 strings, 386 accepted by both, 0 differences
LANGA     88573 strings, 730 accepted by both, 0 differences
LANGB     19608 strings,  48 accepted by both, 0 differences
BLANK   66 characters blank to Lean; 147168 visible to Python; 0 visible to Python but blank to Lean; 964830 visible to Lean but blank to Python
CLASSES Lean isLower is exactly a-z: True; Lean isAlphanum is exactly A-Za-z0-9: True
```

- Lean's `anchorOk`, `fieldNameOk`, `pathOk` and `langOk` give the same answer as `check.py`'s regular expressions on every string of up to 4 characters over `a x 1 - _ . / A newline é space`, and for language tags on every string of up to 10 characters over `a 1 -`. This is a test on short strings, not a proof of equality.
- Over all 1,112,064 Unicode characters: every character Python counts as visible is visible to Lean. So a name Python finds non-blank, Lean finds non-blank. This one is exhaustive.
- Lean's `Char.isLower` and `isAlphanum` are ASCII only, like the regular expressions. No Unicode letter slips into an anchor, a name, a path or a language tag in either.

Reading the two checkers side by side, with those facts: on a site with at least one page, every check `pageOk` makes is also made by `check.py`, at least as strictly. The one check Lean makes that Python can skip is `sitePartsOk` on the site footer. That is the hole above, and it is the only one found.

## Do the models match the compiled pages?

`compare_models.py` had Lean evaluate `pageNodes`, `pageHNodes`, `pageItems`, `pageKeys` and `pageLPage` on every page, and set them beside the compiler's `manifest.json`. Full output: `results/models-*.md`.

### Interactive elements: role, name, order

| | Carrados (51 pages) | kitchen (4) | hostile (2) |
|---|---|---|---|
| In the manifest | 1257 | 60 | 66 |
| In Lean's model | 1251 | 60 | 65 |
| Same role, name and position in both | 1207 | 54 | 45 |
| **Site-name home link: compiled page has it, Lean doesn't** | **50** | **3** | **1** |
| **Current navigation item: a link in Lean, plain text in the compiled page** | **44** | **3** | **0** |
| Name differs in spacing or order of parts | 0 | 3 | 20 |
| Role differs | 0 | 0 | 0 |
| Name differs in its characters | 0 | 0 | 0 |
| Content elements out of step | 0 | 0 | 0 |

- **The site name.** Confirmed: Lean's `headItems` makes the site name plain text. The compiler makes it a link to `/` on every page except the home page. That is 50 of Carrados's 51 pages, 54 pages across the three sites. Each is an interactive element with a name (the site name, after the mark's `alt` if it has one) that **no Lean theorem speaks about**. T2 does not cover it. `check.py`'s rule G10 (site name not blank) is what keeps that link named, and nothing in Lean checks the site name.
- **The current navigation item.** The compiler writes it as `<a aria-current="page">` with no `href`: not a link, not focusable. Lean's `navItems` makes every navigation item a link. 44 on Carrados, 47 in all. Here Lean's model has an element the page lacks, so T2 claims a little more than the page needs.
- **Names.** Lean joins a link's parts with nothing between them and puts an image's `alt` last. The compiler puts the image first and a space round it, and turns a line break into a space. 23 link names differ that way (`"linebreak"` in Lean, `"line break"` in the page). None on Carrados. Lean's notes say this: the name is guaranteed not blank, not guaranteed equal.
- Everything else lines up: 1207 of 1207 remaining elements on Carrados have the same role and name in the same order.

### Tab stops

Lean's keyboard ring has 1251 stops on Carrados against the manifest's 1257. Every page's difference is exactly the home link (one more in the page) and the current navigation item (one fewer). After those two, no page differs, on any of the three sites. A radio group is one stop in both.

### Ids, images, hidden nodes, page language

- Ids: same number on every page, and the same author anchors in the same order. The compiler's own ids are spelled differently (`x-f1` against `x-` and a run of `i`): 21 on the two test sites, none on Carrados, which has no forms. Lean's notes say the spelling is a stand-in.
- Images: the same images with the same `alt` and decorative flag, in the same order, on every page of all three sites. Lean's hidden nodes are exactly the decorative images.
- Page language: the same on every page.

### Text, colour roles and language of each run

Compared character by character (white space left out). The text is identical on every page of all three sites: 270,188 characters on Carrados. Differences in what the text is tagged with:

| Difference | Carrados | kitchen | hostile | Why |
|---|---|---|---|---|
| Colour: Lean `text`, compiler `link` | 50 runs | 3 | 1 | the site name, a link in the page |
| Colour: Lean `link`, compiler `text` | 44 runs | 3 | 0 | the current navigation item |
| Background: Lean `surface`, compiler `page` | 0 | 1 | 0 | a table inside a card: the compiler's table paints the page colour |
| Language: Lean page language, compiler `en` (the skip link's text, which the compiler always marks `lang="en"`) | 51 runs | 4 | 1 | one per page whose language isn't `en` |
| Language: Lean page language, compiler site language | 0 | 4 | 7 | the header on a page that overrides the site's language (the compiler keeps the header, and the site footer where a page shows it, in the site's language) |

On hostile the site language is itself `en`, so the tool reports the skip link and the header of its French page together as 8 runs tagged `en`; the split into 1 and 7 above is by reading the manifest.

None of these touches T1: all sixteen palette pairs pass, so swapping `text` for `link` or `surface` for `page` stays inside the proved set. The language rows do touch T5's model: Lean says the skip link and the header are in the page's language; the page says `en` and the site's language. On Carrados that is "Skip to main content" tagged `en` in the page and `en-GB` in the model.

Also not in the manifest at all: Lean's colour model gives each field a second pair (`text` on `surface`, the text typed into it). It has no string, so there is nothing to compare.

## Conclusion, in plain English

1. **The Lean theorems apply as stated to all three sites the Python checker accepts in this experiment:** `sites/carrados.json`, `tests/valid/kitchen.json`, `tests/valid/hostile.json`. Lean's checker accepts each, and the fingerprint shows it was looking at the same site.
2. **The two checkers are not the same checker.** Python is stricter almost everywhere (78 files). Lean is stricter in exactly one place: a site footer that no page uses. A site can pass Python with rubbish there and fail Lean. For such a site the theorems do not apply as stated, though the rubbish never reaches a page. Whether the held-out site is like that takes one command (below).
3. **The model the proofs are about is close to the compiled pages but not equal.** Same text, same images, same ids, same content links and controls in the same order with the same roles. It differs in the page chrome: the site name is a link in the page and not in the model (so T2 is silent about one interactive element on every page but the home page); the current navigation item is a link in the model and not in the page; link names with an image or a line break differ in spacing; the skip link's and header's language differ. These are the measure M's business, not proof, as `LEAN-NOTES.md` says. They are counted here so nobody takes "proved" to cover them.
4. What this check does not show: that the checkers agree on every possible site. The verdicts are tests on 389 files; the string tests are tested on short strings; only the blank-character comparison is exhaustive.

## Running it on a new file

```
experiments/construct/cross/run_one.sh path/to/site.json [more.json ...]
```

It prints, for each file, Python's verdict with its rule labels, Lean's verdict with the part of `ok` that failed, whether the fingerprints match, and one result line. Exit status 1 if any file is accepted by Python and refused by Lean (or has no Lean term), or a fingerprint differs. It looks for Lean in `$LEAN_BIN`, then `/tmp/leantc/lean-4.19.0-linux/bin`, then `PATH`, and builds the project if it isn't built.

For the models: `python3 -I experiments/construct/cross/compare_models.py site.json assets_dir` (with `lean` on `PATH`).

To redo everything: `python3 -I make_probes.py`, `python3 -I run_all.py`, then `funcs.lean` and `funcs_check.py` as their headers say.

## Where the converter may be unfaithful

- **Key-to-field mapping is by reading, not by the fingerprint.** The fingerprint proves Lean holds what the converter read, string for string and in order. It would not catch the converter reading the wrong JSON key into a Lean field, because the same read feeds both sides. The mapping is written with Lean's named arguments (`(label := …) (name := …)`) from JSON keys of the same names, and 177 files where both checkers reject for a fault in one particular field are evidence it is right. It is in the docstring of `json2lean.py` to be read.
- **`"decorative": false`** becomes `decorative := false`, the same as absent, following `LEAN-NOTES.md`. Python rejects any file that has it, so no accepted site depends on this.
- **Heading level** is passed as any natural number (0, 1, 5 …); `required` is passed and Lean then ignores it; `description` and `method` are passed and ignored.
- **Lists** are built with three helper functions (`mkI`, `mkB`, `mkBL` in `prelude.lean`) from Lean list literals. The fingerprint covers them.
- **Strings**: printable ASCII as itself, other characters up to U+FFFF as `\uXXXX`, higher ones raw. NUL, backslashes, quotes, line breaks, a string ending in a backslash and astral characters were all probed and came through (fingerprints equal). A lone surrogate has no Lean character: reported as "no Lean term", never replaced.
- **"No Lean term" is the converter's call.** It is strict: unknown keys, `null`, wrong types, fractions. A file Python accepts never hit it except through the unused site footer.
- **Size and depth**: tried up to Carrados (610 KB) and 150 levels of inline nesting. A far larger or deeper file might exhaust Lean's stack; `run_one.sh` would then say ERROR, not give a wrong verdict.
- **In the model comparison**, `itemTexts` (in `prelude.lean`) is the cross-checker's own pairing of each string with the role pair `itemRuns` gives it. `itemRuns` itself carries no strings.

