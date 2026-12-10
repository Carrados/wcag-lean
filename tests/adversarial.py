#!/usr/bin/env python3
"""Adversarial regression tests for the measurement pipeline.

Usage: python3 -I tests/adversarial.py <wcag22.json> <act-repo> <axe-repo>

Each test copies obligations/ to a scratch folder, deliberately introduces
one methodological defect, runs extract/measure.py on the damaged copy, and
records whether validation caught it.

Two kinds of test:
  expect "caught":  the pipeline must reject the defect. If it doesn't, the
                    test fails and so does CI.
  expect "missed":  a known blind spot. The pipeline is not expected to
                    catch it, and the test documents that. If one of these
                    starts being caught, the test fails too, so the
                    documentation is updated rather than left stale.

Results are written to reports/adversarial-tests.md.
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

WCAG, ACT, AXE = sys.argv[1:4]
ROOT = Path(__file__).resolve().parent.parent
MEASURE = ROOT / "extract" / "measure.py"

O, L = "obligations.yaml", "logic.yaml"

TESTS = [
    # (name, file, old, new, expect, message fragment, what it represents)
    ("Remove an obligation the formula still uses", O,
     '  - {id: c, kind: req, mode: sem-component, span: "the user is advised of the method for moving focus away"}\n', "",
     "caught", "which is not an obligation", "Dropping part of a requirement"),
    ("Remove an exception from the obligations only", O,
     '  - {id: c, kind: exc, mode: det-behaviour, span: "the data is preserved for more than 20 hours"}\n', "",
     "caught", "which is not an obligation", "Silently dropping an exception"),
    ("Remove an exception from the formula only", L, '2.2.6: "a & !c -> b"', '2.2.6: "a -> b"',
     "caught", "missing from the formula", "Formula and obligations disagree"),
    ("Delete a whole criterion", O, "- sc: 2.4.6\n  obligations:\n  - {id: a, kind: req, mode: sem-instance, span: \"headings and labels describe topic or purpose\", act: [b49b2e, cc0f0a]}\n", "",
     "caught", "in force but has no obligations", "A criterion left out of the denominator"),
    ("Paraphrase a quotation", O, 'span: "headings and labels describe topic or purpose"',
     'span: "headings and labels explain the topic or purpose"',
     "caught", "span not found", "Obligation not traceable to the normative text"),
    ("Cite an ACT rule for the wrong criterion", O,
     'span: "has a contrast ratio of at least 7:1", act: [09o5cg]', 'span: "has a contrast ratio of at least 7:1", act: [09o5cg, afw4f7]',
     "caught", "is not mapped to 1.4.6", "Inflating automated coverage with an unrelated rule"),
    ("Leave out an ACT rule", O, 'span: "has a contrast ratio of at least 4.5:1", act: [afw4f7]',
     'span: "has a contrast ratio of at least 4.5:1"',
     "caught", "maps to 1.4.3 but no obligation cites it", "Understating automated coverage"),
    ("Cite a Lean theorem that does not exist", O, "formal: {level: partial, names: [langsCorrect]}",
     "formal: {level: partial, names: [langsCorrectProved]}",
     "caught", "Lean name langsCorrectProved not found", "Claiming formalisation that isn't there"),
    ("Use an exception the wrong way round", L,
     '1.4.3: "c & i & !d & !e & !f & !g & !h -> (a | b | j)"', '1.4.3: "c & i & d & !e & !f & !g & !h -> (a | b | j)"',
     "caught", "exc d has the wrong polarity", "An exception that makes the criterion harder to meet"),
    ("Turn 'at least one of' into 'all of'", L, '2.1.4: "a -> (b | c | d)"', '2.1.4: "a -> (b & c & d)"',
     "caught", "offers alternatives but the formula has no 'or'", "Alternatives lost"),
    ("Use a requirement as a condition", L, '4.1.2: "a & f -> b & c & d & e"', '4.1.2: "b & f -> a & c & d & e"',
     "caught", "wrong polarity", "Logical structure inverted"),
    ("Unknown mode", O, 'span: "the default human language of each web page can be programmatically determined"',
     'span: "the default human language of each web page can be programmatically determined", contested: [vibes]',
     "caught", "unknown mode vibes", "Classification outside the scheme"),
    ("Formula syntax error", L, '3.2.1: "c -> a & b"', '3.2.1: "c -> a &"', "caught", "expected a term", "Unparseable logic"),
    ("Duplicate obligation id", O,
     '  - {id: a, kind: req, mode: det-behaviour, span: "when any user interface component receives focus, it does not initiate a change of context"}',
     '  - {id: a, kind: req, mode: det-behaviour, span: "when any user interface component receives focus, it does not initiate a change of context"}\n  - {id: a, kind: req, mode: det-behaviour, span: "it does not initiate a change of context"}',
     "caught", "duplicate obligation ids", "Ambiguous references"),
    ("Quote a definition that doesn't contain the words", O,
     'term: dfn-pause, span: "not resumed until requested by user", note: "a paused sound must stay paused; automatic resumption fails"',
     'term: dfn-pause, span: "not resumed unless requested by user", note: "a paused sound must stay paused; automatic resumption fails"',
     "caught", "span not found in the definition of dfn-pause", "A definition-sourced obligation not traceable to the definition"),
    ("Source an obligation from a term the criterion doesn't use", O,
     'term: dfn-pause, span: "not resumed until requested by user", note: "a paused sound must stay paused; automatic resumption fails"',
     'term: dfn-emergency, span: "a sudden, unexpected situation", note: "a paused sound must stay paused; automatic resumption fails"',
     "caught", "term dfn-emergency is not used by the text of 1.4.2", "Importing conditions from a definition the criterion never invokes"),
    # Known blind spots
    ("Misclassify a mode", O, 'span: "headings and labels describe topic or purpose"', 'span: "headings and labels describe topic or purpose", mode: det-tree',
     "missed", "", "Calling a semantic obligation deterministic. Nothing in the pipeline judges a mode."),
    ("Swap 'and' for 'or' where the text has no alternative keyword", L, '4.1.2: "a & f -> b & c & d & e"', '4.1.2: "a & f -> b | c | d | e"',
     "missed", "", "Weakening the logic. Polarity is unchanged, so the check passes."),
]

# A blind spot needs both edits at once, so it is listed separately.
COMBINED = [
    ("Remove an exception from both files", [
        (O, '  - {id: c, kind: exc, mode: det-behaviour, span: "the data is preserved for more than 20 hours"}\n', ""),
        (L, '2.2.6: "a & !c -> b"', '2.2.6: "a -> b"')],
     "caught", "the text has an exception but no exc obligation", "An exception dropped consistently, where the text says 'unless'"),
    ("Drop a requirement from both files", [
        (O, '  - {id: h, kind: req, mode: det-render, span: "paragraph spacing is at least 1.5 times larger than the line spacing"}\n', ""),
        (L, '1.4.8: "a -> b & c & d & e & h & (g -> f)"', '1.4.8: "a -> b & c & d & e & (g -> f)"')],
     "missed", "", "A requirement removed consistently from both files. Only the text-coverage figure moves."),
    ("Move an ACT rule to the wrong obligation of the right criterion", [
        (O, 'span: "has a contrast ratio of at least 4.5:1", act: [afw4f7]', 'span: "has a contrast ratio of at least 4.5:1"'),
        (O, 'span: "text that is part of a logo or brand name"}', 'span: "text that is part of a logo or brand name", act: [afw4f7]}')],
     "missed", "", "Automated coverage credited to the wrong obligation. The rule-to-criterion check passes."),
    ("Claim full formalisation", [
        (O, "formal: {level: partial, names: [langsCorrect]}", "formal: {level: full, names: [langsCorrect]}")],
     "missed", "", "Overclaiming formalisation. measure.py accepts it; the Lean theorem none_fully_formalised then fails the build, so CI catches it overall."),
]


def run(edits):
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        d = tmp / "obligations"
        shutil.copytree(ROOT / "obligations", d)
        for f, old, new in edits:
            p = d / f
            t = p.read_text()
            if old not in t:
                return None, f"setup failed: text to change not found in {f}"
            p.write_text(t.replace(old, new, 1))
        r = subprocess.run([sys.executable, "-I", str(MEASURE), WCAG, str(d), ACT, AXE,
                            str(tmp / "out"), "--no-lean"], capture_output=True, text=True)
        return r.returncode != 0, r.stdout + r.stderr


cases = [(n, [(f, o, nw)], e, msg, why) for n, f, o, nw, e, msg, why in TESTS] + \
        [(n, eds, e, msg, why) for n, eds, e, msg, why in COMBINED]
lines = ["# Adversarial regression tests\n",
         "Generated by `tests/adversarial.py`. Each test introduces one methodological defect into a "
         "copy of the obligations and checks whether `extract/measure.py` rejects it.\n",
         "| Defect introduced | Represents | Expected | Result |", "|---|---|---|---|"]
failed = 0
for name, edits, expect, msg, why in cases:
    caught, out = run(edits)
    if caught is None:
        ok, result = False, out
    else:
        got = "caught" if caught else "missed"
        ok = got == expect and (not msg or not caught or msg in out)
        result = got + ("" if ok else f" (UNEXPECTED; output: {out.strip()[:200]})")
    failed += not ok
    lines.append(f"| {name} | {why} | {expect} | {result} |")
    print(("PASS " if ok else "FAIL ") + name)
lines += ["", f"{len(cases) - failed} of {len(cases)} behaved as expected.", "",
          "The tests marked *missed* are the pipeline's known blind spots. Validation checks traceability "
          "and logical structure. It cannot check that a reading is right: a misclassified mode, a "
          "requirement dropped consistently from both files, a logic weakened without changing polarity, "
          "or a rule credited to the wrong obligation of the right criterion all pass. Those need human "
          "or independent review of the YAML, line by line."]
(ROOT / "reports" / "adversarial-tests.md").write_text("\n".join(lines) + "\n")
sys.exit(1 if failed else 0)
