#!/usr/bin/env python3
"""Measure the verifiability of WCAG 2.2, obligation by obligation.

Usage:
  python3 -I measure.py <wcag22.json> <obligations-dir> <act-repo> <axe-repo> <out-dir> [--no-lean]

Inputs, all pinned:
  - the WCAG 2.2 text (data/wcag22.json, from tag WCAG22-20241212)
  - the decomposition: <obligations-dir>/obligations.yaml and logic.yaml
  - W3C ACT Rules data (w3c/wcag-act-rules at obligations/act-commit.txt)
  - axe-core's rule definitions (dequelabs/axe-core at obligations/axe-core-commit.txt)
  - the Lean sources in Wcag/

Validation fails loudly (exit 1) if:
  - an obligation's quotation is not in its criterion's normative text;
  - a criterion in force has no obligations, or no logic formula;
  - a formula does not parse, cites an unknown letter, leaves an obligation
    out, or uses a letter with the wrong polarity for its kind;
  - the text says "except" or "unless" and no exception is recorded, or says
    "at least one of" or "either" and the formula has no "or";
  - an ACT rule cited does not exist, is deprecated, or is not mapped by ACT
    to that criterion;
  - an ACT rule that ACT maps to a criterion in force is not cited anywhere;
  - a Lean name cited does not exist.

None of that proves the decomposition is faithful. It catches defects of
the kinds tests/adversarial.py introduces. What it cannot catch is listed
in reports/adversarial-tests.md.

Nothing is weighted. Every figure is a count with its denominator.
"""
import glob
import itertools
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

import yaml

args = [a for a in sys.argv[1:] if not a.startswith("--")]
NO_LEAN = "--no-lean" in sys.argv
WCAG, OBL_DIR, ACT, AXE, OUT = args[:5]
OBL_DIR, OUT = Path(OBL_DIR), Path(OUT)
ROOT = Path(__file__).resolve().parent.parent

MODES = ["det-tree", "det-render", "det-behaviour", "sem-component",
         "sem-instance", "empirical", "experiential"]
KINDS = ["req", "app", "exc", "case"]
DET = {"det-tree", "det-render", "det-behaviour"}


def norm(s):
    s = s.lower().replace("’", "'")
    s = re.sub(r"\s+", " ", s)
    s = re.sub(r" ([,.;:)])", r"\1", s)
    s = re.sub(r"\( ", "(", s)
    return s.strip()


def scnum(x):
    return [int(p) for p in x.split(".")]


# ---- a tiny parser for the logic formulas -------------------------------------
def parse(src):
    toks = re.findall(r"->|[a-z]|[&|!()]|\S", src)
    pos = [0]

    def peek():
        return toks[pos[0]] if pos[0] < len(toks) else None

    def take(t=None):
        tok = peek()
        if tok is None or (t and tok != t):
            raise ValueError(f"expected {t or 'a term'} at token {pos[0]} in {src!r}")
        pos[0] += 1
        return tok

    def imp():
        left = disj()
        if peek() == "->":
            take("->")
            return ("->", left, imp())
        return left

    def disj():
        x = conj()
        while peek() == "|":
            take("|")
            x = ("|", x, conj())
        return x

    def conj():
        x = neg()
        while peek() == "&":
            take("&")
            x = ("&", x, neg())
        return x

    def neg():
        if peek() == "!":
            take("!")
            return ("!", neg())
        if peek() == "(":
            take("(")
            x = imp()
            take(")")
            return x
        tok = take()
        if not re.fullmatch(r"[a-z]", tok):
            raise ValueError(f"unexpected {tok!r} in {src!r}")
        return ("var", tok)

    tree = imp()
    if peek() is not None:
        raise ValueError(f"trailing {peek()!r} in {src!r}")
    return tree


def polarities(t, pol=1, acc=None):
    """Each letter's polarity: +1 if making it true can only help the formula
    hold, -1 if it can only hurt."""
    acc = acc if acc is not None else defaultdict(set)
    op = t[0]
    if op == "var":
        acc[t[1]].add(pol)
    elif op == "!":
        polarities(t[1], -pol, acc)
    elif op in "&|":
        polarities(t[1], pol, acc)
        polarities(t[2], pol, acc)
    elif op == "->":
        polarities(t[1], -pol, acc)
        polarities(t[2], pol, acc)
    return acc


def has_or(t):
    return t[0] == "|" or (t[0] != "var" and any(has_or(x) for x in t[1:]))


# ---- load ---------------------------------------------------------------------
errors = []
wcag = json.load(open(WCAG, encoding="utf-8"))
scs = {s["num"]: s for s in wcag["structure"] if s["kind"] == "sc"}
term_def = {t["id"]: norm(t.get("definition", "")) for t in wcag["terms"]}
terms_used = defaultdict(set)  # criterion section id -> terms its normative text links to
for r_ in wcag["term_refs"]:
    if r_["target"] and r_["role"] == "text":
        terms_used[r_["in"]].add(r_["target"])
in_force = [n for n, s in scs.items() if s["level"]]
obl_src = yaml.safe_load(open(OBL_DIR / "obligations.yaml", encoding="utf-8"))
logic = {str(k): v for k, v in yaml.safe_load(open(OBL_DIR / "logic.yaml", encoding="utf-8")).items()}

act_root = Path(ACT) / "_data" / "wcag-act-rules"
act_commit = (ROOT / "obligations" / "act-commit.txt").read_text().strip()
axe_commit = (ROOT / "obligations" / "axe-core-commit.txt").read_text().strip()
rules = {}
for r in json.load(open(act_root / "rules.json"))["act-rules"]:
    fm = r["frontmatter"]
    sc_map = {k.split(":")[1]: v for k, v in (fm.get("accessibility_requirements") or {}).items()
              if k.startswith("wcag") and "forConformance" in v}
    rules[fm["id"]] = {"name": fm["name"], "approved": not r["proposed"],
                       "deprecated": r["deprecated"], "sc": sc_map}
tool_type = {t["uniqueKey"]: t["type"] for t in
             yaml.safe_load(open(act_root / "act-implementations.yml"))}
complete_by = defaultdict(set)
for f in sorted(glob.glob(str(act_root / "implementations" / "*.json"))):
    for m in json.load(open(f))["actRuleMapping"]:
        if m["consistency"] == "complete":
            complete_by[m["ruleId"]].add(Path(f).stem)
AUTOMATED = sorted(k for k, t in tool_type.items() if t == "Automated tool")

# axe-core: which criteria its own rules claim, by tag. A claim, not evidence.
compact = {n.replace(".", ""): n for n in scs}
axe_claims = defaultdict(lambda: {"rules": [], "experimental": []})
for f in sorted(glob.glob(str(Path(AXE) / "lib" / "rules" / "*.json"))):
    d = json.load(open(f))
    tags = d.get("tags", [])
    for t in tags:
        m = re.fullmatch(r"wcag(\d{3,4})", t)
        if m and m.group(1) in compact:
            key = "experimental" if "experimental" in tags else "rules"
            axe_claims[compact[m.group(1)]][key].append(d["id"])

lean_src = "\n".join(Path(p).read_text() for p in glob.glob(str(ROOT / "Wcag" / "*.lean"))
                     if not p.endswith("Obligations.lean"))
lean_names = set(re.findall(r"^(?:theorem|def|abbrev|structure|inductive)\s+([\w.]+)", lean_src, re.M))

# ---- validate -------------------------------------------------------------------
rows, seen_sc, assigned, coverage, waivers = [], set(), defaultdict(set), {}, []
for entry in obl_src:
    sc = str(entry["sc"])
    if sc not in scs:
        errors.append(f"{sc}: not a WCAG 2.2 success criterion")
        continue
    if sc in seen_sc:
        errors.append(f"{sc}: listed twice")
    seen_sc.add(sc)
    text = norm(scs[sc]["text"])
    covered = [False] * len(text)
    obls = entry["obligations"]
    ids = [o["id"] for o in obls]
    kinds = {o["id"]: o["kind"] for o in obls}
    if len(set(ids)) != len(ids):
        errors.append(f"{sc}: duplicate obligation ids")
    for o in obls:
        oid = f"{sc}{o['id']}"
        if o["kind"] not in KINDS:
            errors.append(f"{oid}: unknown kind {o['kind']}")
        for mo in [o["mode"]] + o.get("contested", []):
            if mo not in MODES:
                errors.append(f"{oid}: unknown mode {mo}")
        sp = norm(o["span"])
        if o.get("term"):
            tid = o["term"]
            if tid not in term_def:
                errors.append(f"{oid}: unknown glossary term {tid}")
            else:
                if tid not in terms_used[scs[sc]["id"]]:
                    errors.append(f"{oid}: term {tid} is not used by the text of {sc}")
                if sp not in term_def[tid]:
                    errors.append(f"{oid}: span not found in the definition of {tid}: {o['span']!r}")
        else:
            i = text.find(sp)
            if i < 0:
                errors.append(f"{oid}: span not found in the normative text: {o['span']!r}")
            while i >= 0:
                covered[i:i + len(sp)] = [True] * len(sp)
                i = text.find(sp, i + 1)
        for rid in o.get("act", []):
            r = rules.get(rid)
            if r is None:
                errors.append(f"{oid}: ACT rule {rid} does not exist")
            elif r["deprecated"]:
                errors.append(f"{oid}: ACT rule {rid} is deprecated")
            elif sc not in r["sc"]:
                errors.append(f"{oid}: ACT rule {rid} is not mapped to {sc} by ACT")
            else:
                assigned[sc].add(rid)
        formal = o.get("formal", {})
        if formal and formal.get("level") not in ("term-only", "partial", "full"):
            errors.append(f"{oid}: unknown formal level {formal.get('level')}")
        names = (formal.get("names", []) + formal.get("proved", []) + formal.get("model_defects", [])
                 + o.get("findings", []) + o.get("composes", {}).get("proved", [])
                 + o.get("composes", {}).get("counterexample", []))
        for n in names:
            if n not in lean_names:
                errors.append(f"{oid}: Lean name {n} not found")

        acts = [rules[r] | {"id": r} for r in o.get("act", []) if r in rules]
        auto = sorted({t for r in acts for t in complete_by[r["id"]] if t in AUTOMATED})
        auto_appr = sorted({t for r in acts if r["approved"] for t in complete_by[r["id"]] if t in AUTOMATED})
        est = any(any(t in AUTOMATED for t in complete_by[r["id"]])
                  and r["sc"].get(sc, {}).get("passed") == "satisfied" for r in acts)
        est_appr = any(r["approved"] and any(t in AUTOMATED for t in complete_by[r["id"]])
                       and r["sc"].get(sc, {}).get("passed") == "satisfied" for r in acts)
        rows.append({
            "id": oid, "sc": sc, "level": scs[sc]["level"], "kind": o["kind"],
            "mode": o["mode"], "contested": o.get("contested", []), "group": o.get("group"),
            "span": o["span"], "term": o.get("term", ""), "note": o.get("note", ""),
            "act": o.get("act", []),
            "act_detect_approved": bool(auto_appr), "act_detect_any": bool(auto),
            "act_establish_approved": est_appr, "act_establish_any": est, "act_tools": auto,
            "formal_level": formal.get("level", ""), "formal_names": formal.get("names", []),
            "formal_proved": formal.get("proved", []),
            "composes_proved": o.get("composes", {}).get("proved", []),
            "composes_counterexample": o.get("composes", {}).get("counterexample", []),
            "composes_condition": o.get("composes", {}).get("condition", ""),
        })

    if scs[sc]["level"]:
        if sc not in logic:
            errors.append(f"{sc}: no logic formula")
        else:
            try:
                tree = parse(logic[sc])
            except ValueError as e:
                errors.append(f"{sc}: {e}")
                tree = None
            if tree:
                pols = polarities(tree)
                for v in pols:
                    if v not in kinds:
                        errors.append(f"{sc}: formula uses {v}, which is not an obligation")
                for v in ids:
                    if v not in pols:
                        errors.append(f"{sc}: obligation {v} is missing from the formula")
                for v, ps in pols.items():
                    k = kinds.get(v)
                    if k in ("req", "exc") and ps != {1}:
                        errors.append(f"{sc}: {k} {v} has the wrong polarity in the formula")
                    if k == "app" and ps != {-1}:
                        errors.append(f"{sc}: applicability {v} has the wrong polarity in the formula")
                waive = entry.get("waive", {})
                for k_, why in waive.items():
                    waivers.append({"sc": sc, "check": k_, "reason": why})
                if (re.search(r"\b(except|unless)\b", text) and "exc" not in kinds.values()
                        and "exception" not in waive):
                    errors.append(f"{sc}: the text has an exception but no exc obligation")
                if (re.search(r"at least one of|\beither\b", text) and not has_or(tree)
                        and "alternatives" not in waive):
                    errors.append(f"{sc}: the text offers alternatives but the formula has no 'or'")
    words = list(re.finditer(r"[a-z0-9]+", text))
    coverage[sc] = round(sum(covered[m.start()] for m in words) / len(words), 3) if words else 1.0

for sc in in_force:
    if sc not in seen_sc:
        errors.append(f"{sc}: in force but has no obligations")
for rid, r in rules.items():
    if not r["deprecated"]:
        for sc in r["sc"]:
            if sc in in_force and rid not in assigned[sc]:
                errors.append(f"ACT rule {rid} ({r['name']}) maps to {sc} but no obligation cites it")

if errors:
    for e in errors:
        print("ERROR:", e)
    sys.exit(1)

# ---- measures ---------------------------------------------------------------------
rows = [r for r in rows if scs[r["sc"]]["level"]]
SCOPES = {"A": {"A"}, "A+AA": {"A", "AA"}, "All (A+AA+AAA)": {"A", "AA", "AAA"}}


def frac(n, d):
    return {"n": n, "of": d, "percent": round(100 * n / d, 1) if d else None}


def core(rs, mode_of=lambda r: r["mode"]):
    D = len(rs)
    return {
        "obligations": D,
        "act_detect": frac(sum(r["act_detect_any"] for r in rs), D),
        "deterministic": frac(sum(mode_of(r) in DET for r in rs), D),
        "construction_candidate": frac(sum(mode_of(r) in DET | {"sem-component"} for r in rs), D),
        "per_item_semantic_or_beyond": frac(
            sum(mode_of(r) in {"sem-instance", "empirical", "experiential"} for r in rs), D),
    }


measures = {}
for scope, levels in SCOPES.items():
    rs = [r for r in rows if r["level"] in levels]
    by_sc = defaultdict(list)
    for r in rs:
        by_sc[r["sc"]].append(r)
    D, C = len(rs), len(by_sc)
    axe_sc = [s for s in by_sc if axe_claims[s]["rules"]]
    m = {"obligations": D, "criteria": C}
    m["1_automated"] = {
        "act_evidenced_detects_failures_approved_rules": frac(sum(r["act_detect_approved"] for r in rs), D),
        "act_evidenced_detects_failures_incl_proposed": frac(sum(r["act_detect_any"] for r in rs), D),
        "act_evidenced_establishes_approved_rules": frac(sum(r["act_establish_approved"] for r in rs), D),
        "act_evidenced_establishes_incl_proposed": frac(sum(r["act_establish_any"] for r in rs), D),
        "criteria_with_act_evidenced_detection": frac(
            sum(any(r["act_detect_any"] for r in v) for v in by_sc.values()), C),
        "criteria_axe_core_claims_a_rule_for": frac(len(axe_sc), C),
        "criteria_axe_core_claims_but_no_act_evidence": sorted(
            (s for s in axe_sc if not any(r["act_detect_any"] for r in by_sc[s])), key=scnum),
    }
    m["2_formal_verification"] = {
        "deterministic_given_a_model_classification": frac(sum(r["mode"] in DET for r in rs), D),
        "by_model": {k: frac(sum(r["mode"] == k for r in rs), D) for k in sorted(DET)},
        "criteria_deterministic_in_every_obligation": frac(
            sum(all(r["mode"] in DET for r in v) for v in by_sc.values()), C),
        "lean_term_only": frac(sum(r["formal_level"] == "term-only" for r in rs), D),
        "lean_partial_specification": frac(sum(r["formal_level"] == "partial" for r in rs), D),
        "lean_full_specification": frac(sum(r["formal_level"] == "full" for r in rs), D),
        "lean_checker_proved_sound": frac(sum(bool(r["formal_proved"]) for r in rs), D),
    }
    m["3_by_construction"] = {
        "hypothesis_candidates_deterministic_or_once_per_component": frac(
            sum(r["mode"] in DET | {"sem-component"} for r in rs), D),
        "composition_proved_under_a_stated_condition": frac(sum(bool(r["composes_proved"]) for r in rs), D),
        "naive_composition_refuted": frac(sum(bool(r["composes_counterexample"]) for r in rs), D),
        "composition_not_investigated": frac(
            sum(not r["composes_proved"] and not r["composes_counterexample"] for r in rs), D),
    }
    m["4_evidence_called_for"] = {k: frac(sum(r["mode"] == k for r in rs), D) for k in MODES}
    m["sourced_from_definitions"] = frac(sum(bool(r["term"]) for r in rs), D)
    m["criteria_with_a_definition_sourced_obligation"] = frac(
        sum(any(r["term"] for r in v) for v in by_sc.values()), C)
    m["automated_by_mode"] = {k: {"obligations": sum(r["mode"] == k for r in rs),
                                  "act_detected": sum(r["mode"] == k and r["act_detect_any"] for r in rs)}
                              for k in MODES}

    contested = [r for r in rs if r["contested"]]
    alt = {r["id"]: r["contested"][0] for r in contested}
    combos = []
    if len(contested) <= 20:
        for bits in itertools.product([0, 1], repeat=len(contested)):
            pick = {r["id"]: (alt[r["id"]] if bit else r["mode"]) for r, bit in zip(contested, bits)}
            combos.append(sum(pick.get(r["id"], r["mode"]) in DET for r in rs))
    groups_seen, collapsed = set(), []
    for r in rs:
        key = (r["sc"], r["group"])
        if r["group"] is None or key not in groups_seen:
            collapsed.append(r)
        if r["group"] is not None:
            groups_seen.add(key)
    m["sensitivity"] = {
        "baseline": core(rs),
        "contested_readings_all_taken": core(rs, lambda r: alt.get(r["id"], r["mode"])),
        "deterministic_range_over_every_contested_combination": {
            "min": frac(min(combos), D) if combos else None,
            "max": frac(max(combos), D) if combos else None,
            "combinations": len(combos), "contested_obligations": len(contested)},
        "only_tree_models_count_as_deterministic": core(
            rs, lambda r: "sem-instance" if r["mode"] in {"det-render", "det-behaviour"} else r["mode"]),
        "coarser_requirements_only": core([r for r in rs if r["kind"] == "req"]),
        "alternatives_counted_once": core(collapsed),
        "criterion_as_unit": {
            "criteria": C,
            "act_detect": frac(sum(any(r["act_detect_any"] for r in v) for v in by_sc.values()), C),
            "deterministic_every_obligation": frac(
                sum(all(r["mode"] in DET for r in v) for v in by_sc.values()), C),
            "deterministic_any_obligation": frac(
                sum(any(r["mode"] in DET for r in v) for v in by_sc.values()), C),
        },
    }
    measures[scope] = m

in_force_cov = {k: v for k, v in coverage.items() if scs[k]["level"]}
text_cov = {"criteria": len(in_force_cov),
            "mean_word_coverage": round(sum(in_force_cov.values()) / len(in_force_cov), 3),
            "below_60_percent": sorted((k for k, v in in_force_cov.items() if v < 0.6), key=scnum),
            "per_criterion": in_force_cov}

result = {
    "sources": {"wcag": wcag["source"],
                "act_rules": {"repo": "https://github.com/w3c/wcag-act-rules", "commit": act_commit},
                "axe_core": {"repo": "https://github.com/dequelabs/axe-core", "commit": axe_commit}},
    "assumptions": [
        "The obligation decomposition, each obligation's mode, and each criterion's logic formula are "
        "editorial readings of the normative text. Each quotes its source words and can be challenged.",
        "A mode names the kind of verification an obligation calls for, not who or what performs it.",
        "Deterministic is a classification: decidable given a sufficiently faithful model of the tree, "
        "the rendering, or behaviour. Those models are not built, and no bound is proved.",
        "Construction candidates are a research hypothesis, not a proved bound: obligations classified "
        "as deterministic or as decidable once per component.",
        "ACT-evidenced detection: an obligation cited by an ACT rule that some tool of type 'Automated "
        "tool' implements with 'complete' consistency in W3C's ACT data. This is evidence about ACT "
        "rules and their test cases. It is not a measure of what tools can do: tools have many rules "
        "with no ACT counterpart, and consistency on test cases is not accuracy on real pages.",
        "ACT-evidenced establishment: as detection, and ACT says a pass means 'satisfied'.",
        "axe-core claims are the WCAG tags on axe-core's own rules. They are claims, not evidence.",
        "Alternatives are separate obligations sharing a group; the sensitivity analysis also counts "
        "each group once.",
        "Obligations are counted, never weighted.",
        "4.1.1 Parsing is obsolete and excluded.",
    ],
    "text_coverage": text_cov,
    "waived_checks": waivers,
    "automated_tools": AUTOMATED,
    "obligations_act_detected_per_tool": {t: sum(t in r["act_tools"] for r in rows) for t in AUTOMATED},
    "axe_core_claims": {k: v for k, v in sorted(axe_claims.items())},
    "measures": measures,
    "obligations": rows,
}
OUT.mkdir(parents=True, exist_ok=True)
(OUT / "measurement.json").write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n")


def pct(f):
    return f"{f['n']} of {f['of']} ({f['percent']}%)" if f else "n/a"


L = []
w = L.append
w("# Verifiability of WCAG 2.2: measurement\n")
w("Generated by `extract/measure.py`. Do not edit by hand. Every figure is a count with its "
  "denominator. Nothing is weighted. Version 2, after the adversarial review: see "
  "[`ADVERSARIAL-REVIEW.md`](../ADVERSARIAL-REVIEW.md). Version 1 is kept in `reports/history/`.\n")
w(f"Sources: WCAG 2.2 at `{wcag['source']['tag']}`; W3C ACT Rules at `{act_commit[:12]}`; "
  f"axe-core at `{axe_commit[:12]}`.\n")
w("## Assumptions\n")
for a in result["assumptions"]:
    w(f"- {a}")
w("\n## How much of the normative text the obligations quote\n")
w(f"Mean share of each criterion's words that fall inside some obligation's quotation: "
  f"{text_cov['mean_word_coverage']}. Criteria in force below 60%: "
  f"{', '.join(text_cov['below_60_percent']) or 'none'}. Low coverage flags a criterion for review; "
  f"high coverage does not prove the decomposition is complete.\n")
w("Structural checks waived, each with its reason:\n")
for wv in waivers:
    w(f"- {wv['sc']}, {wv['check']}: {wv['reason']}")
w("")
for scope, m in measures.items():
    w(f"## Scope: {scope}\n")
    w(f"Denominator: **{m['obligations']} obligations** across **{m['criteria']} success criteria**.\n")
    a = m["1_automated"]
    w("### 1. Automated testing\n")
    w("Evidenced by W3C ACT implementation reports (not a measure of tool capability):\n")
    w(f"- Detects some failures, approved rules: {pct(a['act_evidenced_detects_failures_approved_rules'])}")
    w(f"- Detects some failures, including proposed rules: {pct(a['act_evidenced_detects_failures_incl_proposed'])}")
    w(f"- Establishes the obligation is met, approved rules: {pct(a['act_evidenced_establishes_approved_rules'])}")
    w(f"- Establishes the obligation is met, including proposed: {pct(a['act_evidenced_establishes_incl_proposed'])}")
    w(f"- Criteria with any ACT-evidenced detection: {pct(a['criteria_with_act_evidenced_detection'])}\n")
    w("Claimed by axe-core's own rule tags (claims, at criterion level):\n")
    w(f"- Criteria axe-core has at least one rule for: {pct(a['criteria_axe_core_claims_a_rule_for'])}")
    w(f"- Of those, with no ACT-evidenced detection: {', '.join(a['criteria_axe_core_claims_but_no_act_evidence']) or 'none'}\n")
    f = m["2_formal_verification"]
    w("### 2. Formal verification\n")
    w(f"- Classified deterministic, given a sufficient model: {pct(f['deterministic_given_a_model_classification'])}")
    for k, v in f["by_model"].items():
        w(f"  - {k}: {pct(v)}")
    w(f"- Criteria classified deterministic in every obligation: {pct(f['criteria_deterministic_in_every_obligation'])}")
    w(f"- Lean, only a term it uses is defined: {pct(f['lean_term_only'])}")
    w(f"- Lean, a narrowed part is specified: {pct(f['lean_partial_specification'])}")
    w(f"- Lean, fully specified: {pct(f['lean_full_specification'])}")
    w(f"- Lean, a checker for it is proved sound: {pct(f['lean_checker_proved_sound'])}\n")
    c = m["3_by_construction"]
    w("### 3. Accessibility by construction\n")
    w(f"- Hypothesis, not a bound: candidates (deterministic, or decidable once per component): {pct(c['hypothesis_candidates_deterministic_or_once_per_component'])}")
    w(f"- Composition proved in Lean, under a stated construction rule: {pct(c['composition_proved_under_a_stated_condition'])}")
    w(f"- Naive composition refuted in Lean: {pct(c['naive_composition_refuted'])}")
    w(f"- Composition not yet investigated: {pct(c['composition_not_investigated'])}\n")
    w("### 4. Evidence called for, by classification\n")
    for k, v in m["4_evidence_called_for"].items():
        d = m["automated_by_mode"][k]
        w(f"- {k}: {pct(v)}; ACT-evidenced detection for {d['act_detected']}")
    w(f"\nObligations whose source words are in a glossary definition, not the criterion: "
      f"{pct(m['sourced_from_definitions'])}, in {pct(m['criteria_with_a_definition_sourced_obligation'])} criteria.")
    s_ = m["sensitivity"]
    w("\n### Sensitivity\n")
    w("| Variant | Obligations | ACT detection | Deterministic | Construction candidates | Per-item semantic or beyond |")
    w("|---|---|---|---|---|---|")
    for name in ["baseline", "contested_readings_all_taken", "only_tree_models_count_as_deterministic",
                 "coarser_requirements_only", "alternatives_counted_once"]:
        v = s_[name]
        w(f"| {name.replace('_', ' ')} | {v['obligations']} | {v['act_detect']['percent']}% | "
          f"{v['deterministic']['percent']}% | {v['construction_candidate']['percent']}% | "
          f"{v['per_item_semantic_or_beyond']['percent']}% |")
    r_ = s_["deterministic_range_over_every_contested_combination"]
    w(f"\nDeterministic share over all {r_['combinations']} combinations of the "
      f"{r_['contested_obligations']} contested readings: {pct(r_['min'])} to {pct(r_['max'])}.")
    cu = s_["criterion_as_unit"]
    w(f"\nCriterion as the unit: ACT detection in {pct(cu['act_detect'])}; deterministic in every "
      f"obligation {pct(cu['deterministic_every_obligation'])}; in at least one "
      f"{pct(cu['deterministic_any_obligation'])}.\n")
w("## Obligations with ACT-evidenced detection, per automated tool (all levels)\n")
for t, n in result["obligations_act_detected_per_tool"].items():
    w(f"- {t}: {n}")
w("\n## Every obligation\n")
w("| Obligation | Level | Kind | Mode | Contested | ACT | Lean | Composes when | Source words (from the criterion unless a term is named) |")
w("|---|---|---|---|---|---|---|---|---|")
for r in rows:
    det = "establishes" if r["act_establish_any"] else ("detects" if r["act_detect_any"] else "")
    lean = f"{r['formal_level']}: {', '.join(r['formal_names'])}" if r["formal_level"] else ""
    w(f"| {r['id']} | {r['level']} | {r['kind']} | {r['mode']} | {', '.join(r['contested'])} | {det} | "
      f"{lean} | {r['composes_condition']} | {(r['term'] + ': ') if r['term'] else ''}{r['span']} |")
(OUT / "measurement.md").write_text("\n".join(L) + "\n")

if NO_LEAN:
    sys.exit(0)

LM = {"det-tree": ".detTree", "det-render": ".detRender", "det-behaviour": ".detBehaviour",
      "sem-component": ".semComponent", "sem-instance": ".semInstance",
      "empirical": ".empirical", "experiential": ".experiential"}
FL = {"": ".notYet", "term-only": ".termOnly", "partial": ".partialSpec", "full": ".fullSpec"}
lv = {"A": ".A", "AA": ".AA", "AAA": ".AAA"}
b = lambda x: "true" if x else "false"
ln = ["/-\n  GENERATED by extract/measure.py from obligations/, WCAG 2.2 and W3C ACT",
      "  Rules data. Do not edit.\n-/", "", "import Wcag.Data", "",
      "namespace Wcag.Obligations", "",
      "inductive Mode where",
      "  | detTree | detRender | detBehaviour | semComponent | semInstance | empirical | experiential",
      "  deriving DecidableEq, Repr", "",
      "def Mode.isDeterministic : Mode → Bool",
      "  | .detTree | .detRender | .detBehaviour => true", "  | _ => false", "",
      "/-- How far Lean has formalised an obligation. -/",
      "inductive Formal where", "  | notYet | termOnly | partialSpec | fullSpec", "  deriving DecidableEq, Repr", "",
      "structure Obligation where", "  id : String", "  level : Level", "  mode : Mode",
      "  actDetect : Bool", "  actEstablish : Bool", "  formal : Formal",
      "  checkerProved : Bool", "  composesProved : Bool", "", "def all : List Obligation := ["]
ln.append(",\n".join(
    f"  ⟨\"{r['id']}\", {lv[r['level']]}, {LM[r['mode']]}, {b(r['act_detect_any'])}, "
    f"{b(r['act_establish_any'])}, {FL[r['formal_level']]}, {b(r['formal_proved'])}, "
    f"{b(r['composes_proved'])}⟩" for r in rows))
ln += ["]", "", "def count (p : Obligation → Bool) : Nat := (all.filter p).length", ""]
m = measures["All (A+AA+AAA)"]
f2 = m["2_formal_verification"]
ln += [
    "/-- The headline counts, all levels, checked by Lean against the table. -/",
    "theorem headline_counts :",
    f"    all.length = {m['obligations']} ∧",
    f"    count (·.actDetect) = {m['1_automated']['act_evidenced_detects_failures_incl_proposed']['n']} ∧",
    f"    count (·.actEstablish) = {m['1_automated']['act_evidenced_establishes_incl_proposed']['n']} ∧",
    f"    count (·.mode.isDeterministic) = {f2['deterministic_given_a_model_classification']['n']} ∧",
    f"    count (fun o => o.formal == .partialSpec) = {f2['lean_partial_specification']['n']} ∧",
    f"    count (fun o => o.formal == .fullSpec) = {f2['lean_full_specification']['n']} ∧",
    f"    count (·.composesProved) = {m['3_by_construction']['composition_proved_under_a_stated_condition']['n']} := by",
    "  decide +kernel", "",
    "/-- Establishment implies detection, as the definitions require. -/",
    "theorem establish_implies_detect : ∀ o ∈ all, o.actEstablish = true → o.actDetect = true := by",
    "  decide +kernel", "",
    "/-- No obligation is fully formalised yet. Recorded so that claiming one",
    "later is a visible change. -/",
    "theorem none_fully_formalised : ∀ o ∈ all, o.formal ≠ .fullSpec := by",
    "  decide +kernel", "",
    "end Wcag.Obligations", ""]
(ROOT / "Wcag" / "Obligations.lean").write_text("\n".join(ln))

print(json.dumps({k: v["sensitivity"]["baseline"] for k, v in measures.items()}, indent=1))
