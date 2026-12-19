"""Compare the NFCPassportReader iOS run at HushProbe 1.0.1 with its predictions.

Each run record of the iOS run is joined to its prediction row by test case (the iOS suite has one arm and one chip);
a row of the addendum replaces the row of the same case. Outcomes are compared in the short form of the CSVs
(SU surfaced, ST status_only, S silent, NA not_applicable).
Usage: python -I compare_ios.py <ios_runs_dir> <predictions.csv> <addendum.csv> <out.csv>
"""
import csv
import glob
import json
import sys

runs_dir, pred_csv, add_csv, out_csv = sys.argv[1:5]
SHORT = {"surfaced": "SU", "status_only": "ST", "silent": "S", "not_applicable": "NA", "invalid": "INVALID"}

pred = {r["case"]: r for r in csv.DictReader(open(pred_csv, encoding="utf-8"))}
for r in csv.DictReader(open(add_csv, encoding="utf-8")):
    pred[r["case"]] = r

obs = {}
for f in sorted(glob.glob(f"{runs_dir}/*.json")):
    r = json.load(open(f, encoding="utf-8"))
    if "outcome" not in r:
        continue
    obs.setdefault(r["test_case"], []).append(SHORT[r["outcome"]])

rows, mismatch = [], 0
for case in sorted(set(pred) | set(obs)):
    p = pred.get(case, {}).get("predicted", "")
    o = obs.get(case, [])
    ok = bool(p) and bool(o) and all(x in p.split("|") for x in o)
    mismatch += not ok
    rows.append({"case": case, "predicted": p, "observed": "|".join(sorted(set(o))), "n_observed": len(o),
                 "match": "yes" if ok else "no"})
with open(out_csv, "w", encoding="utf-8", newline="\n") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
print(f"{len(rows)} entries, {sum(r['n_observed'] for r in rows)} runs, {len(rows) - mismatch} match, {mismatch} mismatch")
