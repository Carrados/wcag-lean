# Carrados: results of the tool chain

Produced by `convert_carrados.py`, `check.py`, `compile.py`, `compare.py` and `harness.py`. Chrome 158.0.8127.107, headless. Figures below are read from `carrados-compare.json` and `carrados-harness.json`.

## E, expressiveness

- Pages fully preserved: **1 of 51** (1.96%). The threshold for carrados.com is 95%. **E is not met on Carrados.**
- Worst word loss on any page: **0.0%**. Words in the 51 originals: 54018. Words lost: 0.
- Pages differing, by category: text 0, headings 0, links 50, images 0, landmarks 0, tables 0, forms 0.
- All 50 pages that are not fully preserved differ in one thing only: the header link to `/`. Its accessible name was `Carrados, Insight Without Sight` (an `aria-label`) and is now `Carrados Insight Without Sight` (its visible text). The language has no `aria-label`. The one fully preserved page is the home page, where the site name is not a link.
- No normalisation was added for this. It is listed as a proposal in `NOTES.md`.

## M, model match

| Measure | Light | Dark |
|---|---|---|
| M1 | 0 | 0 |
| M2 | 0 | 0 |
| M3 | 0 | 0 |
| M4 | 0 | 0 |
| M5 | 0 | 0 |
| M6 | 0 | 0 |
| M7 | 0 | 0 |

Total mismatches: **0** across 51 pages in both schemes.

What was measured, per scheme: 1257 interactive elements (all links; Carrados has no forms), 1257 Tab stops, 4320 text runs, 63 images, 301 ids.

Limits of this result:

- Link text painted in the visited colour: 0 runs. The visited pair was never measured in pixels.
- How focus left the page: {"Tab": "body", "Shift+Tab": "wrapped"} on 102 page-runs. Wrapping round is counted as leaving (see `NOTES.md`).
- Carrados has no forms and no cards, so fields, buttons, radio groups and text on the surface colour inside cards were measured only on the test sites in `tests/valid/`.
- A first run had 16 M5 mismatches per scheme on 12 pages: link-coloured pixels at the edge of the plain text beside a link. The stylesheet was changed (a 0.12em gap round links and inline code). The harness and its tolerance were not.

## Every loss

| Loss | Pages |
|---|---|
| the tagline "Insight Without Sight" as its own smaller italic line: written as part of the site name | 51 |
| head metadata dropped: meta dcterms.license | 51 |
| head metadata dropped: meta og:title | 51 |
| head metadata dropped: meta og:description | 51 |
| head metadata dropped: meta og:url | 51 |
| head metadata dropped: meta og:site_name | 51 |
| head metadata dropped: link rel=canonical | 51 |
| head metadata dropped: link rel=alternate | 51 |
| head metadata dropped: link rel=license | 51 |
| the home page h1 was visually hidden text behind a logo drawing: now a visible text h1 followed by the drawing as a decorative image | 1 |
| paragraph class unremarkable (styling) | 51 |
| the <title> text changes (the compiler writes "page title — site name") | 51 |
| the header link's aria-label 'Carrados, Insight Without Sight': the language names a link by its visible text, 'Carrados Insight Without Sight' | 50 |
| head metadata dropped: meta article:published_time | 39 |
| paragraph class page-meta (styling) | 44 |
| paragraph class orient (styling) | 36 |
| paragraph class character-note (styling) | 17 |
| image class section-mark (sizing and placement) | 6 |
| heading id '1-fragmentation-the-many-worlds-problem' is not an anchor the language allows; dropped | 1 |
| heading id '2-silent-failure' is not an anchor the language allows; dropped | 1 |
| heading id '3-the-verification-burden' is not an anchor the language allows; dropped | 1 |

None of these is a loss of words. Visual design not reproduced (measure D) is listed in `NOTES.md`.
