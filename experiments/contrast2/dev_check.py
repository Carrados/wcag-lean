#!/usr/bin/env python3
"""Run M2 on the development pages under both criteria and compare with
dev-pages/EXPECTED.json. Writes dev_results_143.json, dev_results_146.json
and prints a table. ("nr" in EXPECTED means not-representable.)"""
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEV = HERE / "dev-pages"
exp = json.loads((DEV / "EXPECTED.json").read_text())
files = [str(DEV / f"{n}.html") for n in exp]
out = {}
for sc, tag in (("1.4.3", "143"), ("1.4.6", "146")):
    o = HERE / f"dev_results_{tag}.json"
    subprocess.run([sys.executable, "-I", str(HERE / "m2.py"), "--sc", sc, *files, "--out", str(o)],
                   check=True, stderr=subprocess.DEVNULL)
    out[sc] = {Path(r["file"]).stem: r for r in json.loads(o.read_text())["results"]}
agree = total = 0
for n, e in exp.items():
    row = []
    for sc in ("1.4.3", "1.4.6"):
        want = {"nr": "not-representable"}.get(e[sc], e[sc])
        r = out[sc][n]
        ok = r["verdict"] == want
        agree += ok
        total += 1
        row.append(f"{'ok ' if ok else 'XX '}{r['verdict']:<17}")
    reasons = "; ".join(out["1.4.3"][n].get("reasons", []))
    print(f"{n:<28} {' '.join(row)} {reasons[:90]}")
print(f"agreement with the builder's expectations: {agree}/{total}")
