# Note 2: WCAG 2.2's internal references and claims about itself hold up

**Label:** checked by program, and proved. **Date:** 9 December 2026; written up 31 December 2026. **Text:** WCAG 2.2, 12 December 2024.

A clean result. It is recorded because a check that finds nothing is still a finding, and because the other notes depend on the extraction being right.

## The claim

1. Every internal reference in WCAG 2.2 points at something that exists: 401 links to glossary terms, 52 links within the document, and 7 numbered citations, across 101 defined terms. **No faults.** No term is defined twice, no id is used twice, and no defined term goes unused.
2. WCAG says new success criteria are added at the end of their guideline, so old numbers never change. That holds for both 2.1 and 2.2.
3. WCAG 2.2's list of what is new is accurate (every entry has the number and level it claims) and complete (nothing new is missing from it).
4. There are 87 numbered criteria. One, 4.1.1 Parsing, is marked obsolete and has no level. 86 are in force.

## Evidence

- `extract/check_wiring.py` does the reference check and prints the counts.
- `Wcag/Checks.lean`: `numbering_promise_kept`, `new_list_accurate`, `new_list_complete`, `new_marks_agree`, `removed_accurate`, `criteria_count`, `in_force_count`.

## Check it yourself

Follow "Run it" in the repository README.

## Limits

- This checks structure, not meaning. A link can exist and still point at the wrong idea.
- The extraction rebuilds the document from W3C's source files the way W3C's own tooling does. If the extraction differs from the published page, these checks are about the extraction. No difference has been found, and none has been searched for exhaustively.
- "Added at the end" is checked by the order of criteria and the version each one first appeared in, as recorded in the source.
