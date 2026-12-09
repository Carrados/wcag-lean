#!/usr/bin/env python3
"""Check the WCAG 2.2 text's own wiring, as Lexifina did for Title 26.

Usage: python3 -I check_wiring.py data/wcag22.json

Exits non-zero if any reference fails. This step is plain Python, not
Lean: see README, "What is proved and what is checked".
"""
import json
import sys

d = json.load(open(sys.argv[1], encoding="utf-8"))
ids = set(d["ids"])
faults = []
faults += [f"term link '{r['text']}' in {r['in']} defines nothing" for r in d["term_refs"] if not r["target"]]
faults += [f"link #{r['target']} in {r['in']} goes nowhere" for r in d["id_refs"] if r["target"] not in ids]
faults += [f"'{c['text']}' in {c['in']} points at {d['numbered'].get(c['target'])}"
           for c in d["citations"] if d["numbered"].get(c["target"]) != c["cited"]]
faults += [f"missing include {m}" for m in d["missing_includes"]]
faults += [f"duplicate id {i}" for i in d["duplicate_ids"]]
faults += [f"term '{t['name']}' defined twice" for t in d["duplicate_term_names"]]
faults += [f"term {t} defined but never used" for t in d["unused_terms"]]

print(f"{len(d['term_refs'])} term links, {len(d['id_refs'])} in-document links, "
      f"{len(d['citations'])} numbered citations, {len(d['terms'])} defined terms checked.")
for f in faults:
    print("FAULT:", f)
print(f"{len(faults)} faults.")
sys.exit(1 if faults else 0)
