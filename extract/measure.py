#!/usr/bin/env python3
"""Measure the verifiability of WCAG 2.2, obligation by obligation.

Usage:
  python3 -I measure.py <data/wcag22.json> <obligations.yaml> <act-repo> <out-dir>

Inputs, all pinned:
  - the WCAG 2.2 text (data/wcag22.json, from tag WCAG22-20241212)
  - the obligation decomposition (obligations/obligations.yaml, editorial)
  - W3C ACT Rules data (w3c/wcag-act-rules at obligations/act-commit.txt)
  - the Lean sources in Wcag/

Validation fails loudly. Every obligation must quote the normative text of
its criterion, every ACT rule it cites must exist and be mapped by ACT to
that criterion, every Lean name must exist, and every ACT rule that ACT maps
to a criterion in force must be assigned to an obligation, so automated
coverage cannot be understated by leaving rules out.

Nothing is weighted. Every figure is a count with its denominator.

Outputs:
  reports/measurement.json   every figure, and the per-obligation table
  reports/measurement.md     the same, readable
  Wcag/Obligations.lean      the table as Lean data, with the counts as theorems
"""
import glob
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import yaml

WCAG, OBL, ACT, OUT = sys.argv[1:5]
OUT = Path(OUT)
ROOT = Path(__file__).resolve().parent.parent

MODES = ["det-tree", "det-render", "det-behaviour", "sem-component",
         "sem-instance", "empirical", "experiential"]
KINDS = ["req", "app", "exc"]
DET = {"det-tree", "det-render", "det-behaviour"}


def norm(s):
    s = s.lower().replace("’", "'")
    s = re.sub(r"\s+", " ", s)
    s = re.sub(r" ([,.;:)])", r"\1", s)
    s = re.sub(r"\( ", "(", s)
    return s.strip()


errors = []
wcag = json.load(open(WCAG, encoding="utf-8"))
scs = {s["num"]: s for s in wcag["structure"] if s["kind"] == "sc"}
in_force = [n for n, s in scs.items() if s["level"]]
obl_src = yaml.safe_load(open(OBL, encoding="utf-8"))

# ---- ACT data -----------------------------------------------------------
act_root = Path(ACT) / "_data" / "wcag-act-rules"
act_commit = (ROOT / "obligations" / "act-commit.txt").read_text().strip()
rules = {}
for r in json.load(open(act_root / "rules.json"))["act-rules"]:
    fm = r["frontmatter"]
    sc_map = {}
    for k, v in (fm.get("accessibility_requirements") or {}).items():
        if k.startswith("wcag") and "forConformance" in v:
            sc_map[k.split(":")[1]] = v
    rules[fm["id"]] = {"name": fm["name"], "approved": not r["proposed"],
                       "deprecated": r["deprecated"], "sc": sc_map}
tool_type = {t["uniqueKey"]: t["type"] for t in
             yaml.safe_load(open(act_root / "act-implementations.yml"))}
complete_by = defaultdict(set)  # rule -> tools whose implementation is complete
for f in sorted(glob.glob(str(act_root / "implementations" / "*.json"))):
    key = Path(f).stem
    for m in json.load(open(f))["actRuleMapping"]:
        if m["consistency"] == "complete":
            complete_by[m["ruleId"]].add(key)
AUTOMATED = sorted(k for k, t in tool_type.items() if t == "Automated tool")

# ---- Lean names -----------------------------------------------------------
lean_src = "\n".join(Path(p).read_text() for p in glob.glob(str(ROOT / "Wcag" / "*.lean"))
                     if not p.endswith("Obligations.lean"))
lean_names = set(re.findall(r"^(?:theorem|def|abbrev|structure|inductive)\s+([\w.]+)", lean_src, re.M))

# ---- validate and build the table -----------------------------------------
rows = []
seen_sc = set()
assigned = defaultdict(set)  # sc -> rules assigned
for entry in obl_src:
    sc = str(entry["sc"])
    if sc not in scs:
        errors.append(f"{sc}: not a WCAG 2.2 success criterion")
        continue
    if sc in seen_sc:
        errors.append(f"{sc}: listed twice")
    seen_sc.add(sc)
    text = norm(scs[sc]["text"])
    ids = set()
    for o in entry["obligations"]:
        oid = f"{sc}{o['id']}"
        if o["id"] in ids:
            errors.append(f"{oid}: duplicate id")
        ids.add(o["id"])
        if o["kind"] not in KINDS:
            errors.append(f"{oid}: unknown kind {o['kind']}")
        if o["mode"] not in MODES:
            errors.append(f"{oid}: unknown mode {o['mode']}")
        if norm(o["span"]) not in text:
            errors.append(f"{oid}: span not found in the normative text: {o['span']!r}")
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
        names = o.get("lean", []) + o.get("gap", []) + sum(
            (o.get("composes", {}).get(k, []) for k in ("proved", "counterexample")), [])
        for n in names:
            if n not in lean_names:
                errors.append(f"{oid}: Lean name {n} not found")

        acts = [rules[r] | {"id": r} for r in o.get("act", []) if r in rules]

        def auto_tools(approved_only):
            return sorted({t for r in acts if (r["approved"] or not approved_only)
                           for t in complete_by[r["id"]] if t in AUTOMATED})

        def establishes(approved_only):
            return any((r["approved"] or not approved_only)
                       and any(t in AUTOMATED for t in complete_by[r["id"]])
                       and r["sc"].get(sc, {}).get("passed") == "satisfied" for r in acts)

        rows.append({
            "id": oid, "sc": sc, "level": scs[sc]["level"], "kind": o["kind"],
            "mode": o["mode"], "group": o.get("group"), "span": o["span"],
            "note": o.get("note", ""), "act": o.get("act", []),
            "auto_detect_approved": bool(auto_tools(True)),
            "auto_detect_any": bool(auto_tools(False)),
            "auto_establish_approved": establishes(True),
            "auto_establish_any": establishes(False),
            "auto_tools": auto_tools(False),
            "lean": o.get("lean", []),
            "composes_proved": o.get("composes", {}).get("proved", []),
            "composes_counterexample": o.get("composes", {}).get("counterexample", []),
            "composes_condition": o.get("composes", {}).get("condition", ""),
            "gap": o.get("gap", []),
        })

for sc in in_force:
    if sc not in seen_sc:
        errors.append(f"{sc}: in force but has no obligations")
for rid, r in rules.items():
    if r["deprecated"]:
        continue
    for sc in r["sc"]:
        if sc in in_force and rid not in assigned[sc]:
            errors.append(f"ACT rule {rid} ({r['name']}) maps to {sc} but no obligation cites it")

if errors:
    for e in errors:
        print("ERROR:", e)
    sys.exit(1)

# ---- measures ---------------------------------------------------------------
rows = [r for r in rows if scs[r["sc"]]["level"]]
SCOPES = {"A": {"A"}, "A+AA": {"A", "AA"}, "All (A+AA+AAA)": {"A", "AA", "AAA"}}


def frac(n, d):
    return {"n": n, "of": d, "percent": round(100 * n / d, 1) if d else None}


measures = {}
for scope, levels in SCOPES.items():
    rs = [r for r in rows if r["level"] in levels]
    crit = sorted({r["sc"] for r in rs}, key=lambda x: [int(p) for p in x.split(".")])
    by_sc = defaultdict(list)
    for r in rs:
        by_sc[r["sc"]].append(r)
    D = len(rs)
    m = {"obligations": D, "criteria": len(crit)}
    m["1_current_automated"] = {
        "detects_failures_approved_rules": frac(sum(r["auto_detect_approved"] for r in rs), D),
        "detects_failures_incl_proposed_rules": frac(sum(r["auto_detect_any"] for r in rs), D),
        "establishes_satisfaction_approved_rules": frac(sum(r["auto_establish_approved"] for r in rs), D),
        "establishes_satisfaction_incl_proposed_rules": frac(sum(r["auto_establish_any"] for r in rs), D),
        "criteria_with_any_obligation_detectable": frac(
            sum(any(r["auto_detect_any"] for r in v) for v in by_sc.values()), len(crit)),
        "criteria_with_every_obligation_established": frac(
            sum(all(r["auto_establish_any"] for r in v) for v in by_sc.values()), len(crit)),
    }
    m["2_formal_verification"] = {
        "deterministic_given_a_model": frac(sum(r["mode"] in DET for r in rs), D),
        "by_model": {k: frac(sum(r["mode"] == k for r in rs), D) for k in sorted(DET)},
        "criteria_deterministic_in_every_obligation": frac(
            sum(all(r["mode"] in DET for r in v) for v in by_sc.values()), len(crit)),
        "formalised_in_lean_today": frac(sum(bool(r["lean"]) for r in rs), D),
    }
    m["3_by_construction"] = {
        "upper_bound_deterministic_or_once_per_component": frac(
            sum(r["mode"] in DET | {"sem-component"} for r in rs), D),
        "establishable_before_use_incl_per_item_authoring": frac(
            sum(r["mode"] not in {"empirical", "experiential"} for r in rs), D),
        "composition_proved_under_a_stated_condition": frac(sum(bool(r["composes_proved"]) for r in rs), D),
        "naive_composition_refuted_in_lean": frac(sum(bool(r["composes_counterexample"]) for r in rs), D),
        "composition_unknown": frac(sum(not r["composes_proved"] and not r["composes_counterexample"]
                                        for r in rs), D),
    }
    m["4_evidence_required"] = {k: frac(sum(r["mode"] == k for r in rs), D) for k in MODES}
    m["by_kind"] = {k: frac(sum(r["kind"] == k for r in rs), D) for k in KINDS}
    m["automated_by_mode"] = {
        k: {"obligations": sum(r["mode"] == k for r in rs),
            "detected": sum(r["mode"] == k and r["auto_detect_any"] for r in rs)} for k in MODES}
    measures[scope] = m

tools = {t: sum(t in r["auto_tools"] for r in rows) for t in AUTOMATED}

result = {
    "sources": {"wcag": wcag["source"], "act_rules": {"repo": "https://github.com/w3c/wcag-act-rules",
                                                       "commit": act_commit}},
    "assumptions": [
        "The obligation decomposition and each obligation's mode are editorial readings of the "
        "normative text. Each quotes its source words and can be challenged line by line.",
        "A mode names the kind of verification an obligation needs, not who or what performs it.",
        "Deterministic means decidable given a sufficiently faithful model of the accessibility "
        "tree, the rendering, or behaviour. Building and validating those models is open work.",
        "Automated detection: the obligation is cited by an ACT rule that at least one tool of "
        "type 'Automated tool' implements with 'complete' consistency, per W3C's ACT data.",
        "Automated establishment: as detection, and the rule's ACT mapping says a pass means the "
        "criterion is 'satisfied', not 'further testing needed'.",
        "ACT implementation reports are taken as published by W3C. They are not re-run here.",
        "Alternatives ('at least one of the following') are listed as separate obligations sharing "
        "a group, and counted individually.",
        "Obligations are counted, never weighted. Effort, risk and frequency are not measured.",
        "Obligation counts depend on how finely the text is split. Criterion-level figures are "
        "reported alongside, so a reader can see both units.",
        "4.1.1 Parsing is obsolete and excluded.",
    ],
    "automated_tools": AUTOMATED,
    "obligations_detected_per_tool": tools,
    "measures": measures,
    "obligations": rows,
}
OUT.mkdir(parents=True, exist_ok=True)
(OUT / "measurement.json").write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n")


# ---- readable report --------------------------------------------------------
def pct(f):
    return f"{f['n']} of {f['of']} ({f['percent']}%)"


L = []
w = L.append
w("# Verifiability of WCAG 2.2: measurement\n")
w("Generated by `extract/measure.py`. Do not edit by hand. Every figure is a count "
  "with its denominator. Nothing is weighted.\n")
w(f"Sources: WCAG 2.2 at `{wcag['source']['tag']}`; W3C ACT Rules at `{act_commit[:12]}`.\n")
w("## Assumptions\n")
for a in result["assumptions"]:
    w(f"- {a}")
w("")
for scope, m in measures.items():
    w(f"## Scope: {scope}\n")
    w(f"Denominator: **{m['obligations']} obligations** across **{m['criteria']} success criteria**.\n")
    a = m["1_current_automated"]
    w("### 1. Current automated testing\n")
    w(f"- Can detect some failures (approved ACT rules): {pct(a['detects_failures_approved_rules'])}")
    w(f"- Can detect some failures (including proposed rules): {pct(a['detects_failures_incl_proposed_rules'])}")
    w(f"- Can establish the obligation is met (approved rules): {pct(a['establishes_satisfaction_approved_rules'])}")
    w(f"- Can establish the obligation is met (including proposed): {pct(a['establishes_satisfaction_incl_proposed_rules'])}")
    w(f"- Criteria where at least one obligation is detectable: {pct(a['criteria_with_any_obligation_detectable'])}")
    w(f"- Criteria where every obligation can be established: {pct(a['criteria_with_every_obligation_established'])}\n")
    f = m["2_formal_verification"]
    w("### 2. Theoretical formal verification\n")
    w(f"- Deterministic, given a sufficient model: {pct(f['deterministic_given_a_model'])}")
    for k, v in f["by_model"].items():
        w(f"  - {k}: {pct(v)}")
    w(f"- Criteria deterministic in every obligation: {pct(f['criteria_deterministic_in_every_obligation'])}")
    w(f"- Formalised in Lean today: {pct(f['formalised_in_lean_today'])}\n")
    c = m["3_by_construction"]
    w("### 3. Accessibility by construction\n")
    w(f"- Upper bound, deterministic or decidable once per component: {pct(c['upper_bound_deterministic_or_once_per_component'])}")
    w(f"- Establishable before use, including per-item authoring: {pct(c['establishable_before_use_incl_per_item_authoring'])}")
    w(f"- Composition proved in Lean, under a stated construction rule: {pct(c['composition_proved_under_a_stated_condition'])}")
    w(f"- Naive composition refuted in Lean: {pct(c['naive_composition_refuted_in_lean'])}")
    w(f"- Composition unknown: {pct(c['composition_unknown'])}\n")
    w("### 4. Evidence each obligation calls for\n")
    for k, v in m["4_evidence_required"].items():
        d = m["automated_by_mode"][k]
        w(f"- {k}: {pct(v)}; automated detection exists for {d['detected']} of these")
    w("")
w("## Obligations detected per automated tool (all levels)\n")
for t, n in tools.items():
    w(f"- {t}: {n}")
w("")
w("## Every obligation\n")
w("| Obligation | Level | Kind | Mode | Automated detection | Lean | Composes when | Source words |")
w("|---|---|---|---|---|---|---|---|")
for r in rows:
    det = "establishes" if r["auto_establish_any"] else ("detects" if r["auto_detect_any"] else "")
    w(f"| {r['id']} | {r['level']} | {r['kind']} | {r['mode']} | {det} | "
      f"{', '.join(r['lean'])} | {r['composes_condition']} | {r['span']} |")
(OUT / "measurement.md").write_text("\n".join(L) + "\n")

# ---- Lean ---------------------------------------------------------------------
LM = {"det-tree": ".detTree", "det-render": ".detRender", "det-behaviour": ".detBehaviour",
      "sem-component": ".semComponent", "sem-instance": ".semInstance",
      "empirical": ".empirical", "experiential": ".experiential"}
lv = {"A": ".A", "AA": ".AA", "AAA": ".AAA"}
b = lambda x: "true" if x else "false"
ln = ["/-\n  GENERATED by extract/measure.py from obligations/obligations.yaml,",
      "  WCAG 2.2 and W3C ACT Rules data. Do not edit.\n-/", "", "import Wcag.Data", "",
      "namespace Wcag.Obligations", "",
      "inductive Mode where",
      "  | detTree | detRender | detBehaviour | semComponent | semInstance | empirical | experiential",
      "  deriving DecidableEq, Repr", "",
      "def Mode.isDeterministic : Mode → Bool",
      "  | .detTree | .detRender | .detBehaviour => true", "  | _ => false", "",
      "/-- One verification obligation. `autoDetect`: some automated tool implements an ACT",
      "rule for it completely. `autoEstablish`: and that rule's pass means satisfied. -/",
      "structure Obligation where", "  id : String", "  level : Level", "  mode : Mode",
      "  autoDetect : Bool", "  autoEstablish : Bool", "  formalised : Bool",
      "  composesProved : Bool", "", "def all : List Obligation := ["]
ln.append(",\n".join(
    f"  ⟨\"{r['id']}\", {lv[r['level']]}, {LM[r['mode']]}, {b(r['auto_detect_any'])}, "
    f"{b(r['auto_establish_any'])}, {b(r['lean'])}, {b(r['composes_proved'])}⟩" for r in rows))
ln += ["]", "", "def count (p : Obligation → Bool) : Nat := (all.filter p).length", ""]
m = measures["All (A+AA+AAA)"]
ln += [
    "/-- The headline counts, all levels. These restate measure.py's figures, and Lean checks",
    "them against the table above. -/",
    "theorem headline_counts :",
    f"    all.length = {m['obligations']} ∧",
    f"    count (·.autoDetect) = {m['1_current_automated']['detects_failures_incl_proposed_rules']['n']} ∧",
    f"    count (·.autoEstablish) = {m['1_current_automated']['establishes_satisfaction_incl_proposed_rules']['n']} ∧",
    f"    count (·.mode.isDeterministic) = {m['2_formal_verification']['deterministic_given_a_model']['n']} ∧",
    f"    count (·.formalised) = {m['2_formal_verification']['formalised_in_lean_today']['n']} ∧",
    f"    count (·.composesProved) = {m['3_by_construction']['composition_proved_under_a_stated_condition']['n']} := by",
    "  decide +kernel", "",
    "/-- Automated establishment implies automated detection, as the definitions require. -/",
    "theorem establish_implies_detect : ∀ o ∈ all, o.autoEstablish = true → o.autoDetect = true := by",
    "  decide +kernel", "",
    "end Wcag.Obligations", ""]
(ROOT / "Wcag" / "Obligations.lean").write_text("\n".join(ln))

print(json.dumps({k: {"obligations": v["obligations"],
                      "auto_detect": v["1_current_automated"]["detects_failures_incl_proposed_rules"],
                      "auto_establish": v["1_current_automated"]["establishes_satisfaction_incl_proposed_rules"],
                      "deterministic": v["2_formal_verification"]["deterministic_given_a_model"]}
                  for k, v in measures.items()}, indent=1))
