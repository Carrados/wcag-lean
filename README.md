# WCAG 2.2 in Lean

WCAG 2.2, turned into structured data and checked with the Lean proof assistant.

Lexifina did this for the US tax code (Title 26). This project starts the same work for the Web Content Accessibility Guidelines. The long-term aim is to make accessibility claims verifiable: anything this project says is either proved by Lean, checked by a script you can rerun, or marked as needing human judgement.

Started by Charli-Jo Tyrer, December 2026.

**Status:** every theorem compiles with no gaps. GitHub Actions re-extracts WCAG 2.2, re-checks it and rebuilds the proofs on every push.

## Source

The [w3c/wcag](https://github.com/w3c/wcag) repository at tag `WCAG22-20241212`, the current W3C Recommendation. The editor's draft is not used.

## Step 1 results: the text itself

### Wiring (checked by script)

- 401 term links: every one resolves to a glossary definition.
- 52 in-document links: none goes nowhere.
- 7 numbered citations ("Success Criterion 4.1.2" and similar): all point at the criterion they name.
- 101 defined terms: none duplicated, none unused.

**0 faults.** WCAG 2.2's wiring is clean, as you'd expect: its build tool (ReSpec) refuses broken term links. The result is still worth having. It's a baseline, and the check will catch a fault if one appears in a later version.

### Proved in Lean (`Wcag/Checks.lean`)

1. **One circular definition.** In the glossary, "content" is defined using "presentation", and "presentation" is defined as a rendering of "content". (`content_presentation_circle`)
2. **No other circles.** Every chain of definitions that loops back on itself has to pass through that one link (`no_other_circle`). The certificate is a ranking of all 101 terms that every other defining link goes strictly down. Links in notes and examples aren't counted as definitions.
3. **The numbering promise holds.** WCAG 2.2 says new criteria were appended to the end of each guideline rather than inserted. That's proved true for both the 2.1 and the 2.2 additions. (`numbering_promise_kept`)
4. **The document's claims about itself hold.** 87 numbered criteria, 86 in force, with 4.1.1 obsolete and carrying no level. The "new in WCAG 2.2" list is accurate and complete on numbers and levels, and the source's "new" markers agree with it. (`new_list_accurate`, `new_list_complete`, `new_marks_agree`, `removed_accurate`)

## Step 2 results: the glossary

### Every term classified (`Wcag/Kinds.lean`)

Each of the 101 terms is sorted by what it would take to check it:

| Kind | Terms | What it needs |
|---|---|---|
| Structural | 28 | A model of the accessibility tree |
| Judgement | 26 | A person: meaning, purpose or intent |
| Behavioural | 15 | A model of time, input and rendering |
| Media | 14 | Time-based media |
| Conformance | 10 | Nothing on the page: these are about the standard itself |
| Measurable | 8 | A formula or threshold over what's rendered |

The sorting is an editorial call. Each line in the file can be challenged. Two things are enforced by Lean: the counts (`kind_counts`), and completeness. If a future WCAG adds a term, the build fails until that term is classified.

So, before any criterion is touched: about a quarter of WCAG's vocabulary needs a person, and that isn't a gap in the tools.

### A first model of a page (`Wcag/Model.lean`)

A page is modelled as its accessibility tree, meaning what assistive technology actually receives. The first structural terms are now Lean definitions: name, role, user interface component, non-text content and sequential navigation. Each one is labelled **faithful**, **narrowed** (with what's left out and why) or **modelled**.

On top of those sit the checkable cores of two criteria: SC 4.1.2 (names and roles) and SC 1.1.1 (a text alternative exists; whether it's *equivalent* stays with a person). Proved for **every** page, not just examples:

- **The checks compose.** A page passes exactly when each of its parts passes. That's the foundation for proving a builder rather than testing every page.
- **Adding non-interactive content never breaks 4.1.2.**

Two small example pages show the definitions bite: a labelled button passes, and an icon-only button with no name fails.

## What is proved and what is checked

Be precise about this, because it's the whole point.

- **Extraction** (`extract/extract.py`) reads the HTML and records facts. It's trusted, but small, and you can rerun it. The CI regenerates `Wcag/Data.lean` from source and fails if it differs from the committed copy.
- **Wiring** (`extract/check_wiring.py`) is a script check, not a proof.
- **Theorems** in `Wcag/Checks.lean` are proved by Lean's kernel from the facts in `Wcag/Data.lean`. If WCAG changes and a statement stops being true, the build fails.
- **Nothing here is about any website yet.** That's step 4.

## Run it

```
git clone --depth 1 --branch WCAG22-20241212 https://github.com/w3c/wcag.git ../wcag-src
pip install beautifulsoup4 lxml
python3 -I extract/extract.py ../wcag-src data
python3 -I extract/check_wiring.py data/wcag22.json
python3 -I extract/gen_lean.py data/wcag22.json Wcag/Data.lean
lake build
```

## Plan

1. ~~Check the text's own wiring.~~ Done.
2. ~~Formalise the glossary.~~ Classification done; first structural terms modelled. More to come as criteria need them.
3. Sort every success criterion into three groups: decidable from the accessibility tree, decidable with a richer model, or needing human judgement.
4. Prove one criterion end to end (2.1.2 No Keyboard Trap), and validate the model against the W3C ACT Rules test cases.
