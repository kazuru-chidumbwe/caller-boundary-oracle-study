#!/usr/bin/env python3
"""Outcomes per TLS arm over the 17 faults (Table S5 of the paper) and the totals of Section 5.4.

Usage: python3 -I tls/per_arm.py tls/run-875d0a0/results.jsonl > tls/PER-ARM.md
"""

import json
import sys
from collections import Counter

CLASSES = ("surfaced", "status_only", "silent", "not_applicable")
runs = [json.loads(line) for line in open(sys.argv[1], encoding="utf-8")]
faults = sorted({r["case"] for r in runs if r["case"].startswith("T-")})
arms = list(dict.fromkeys(r["arm"] for r in runs))
by = {(r["arm"], r["case"]): r["outcome"] for r in runs if r["pass"] == 1 and r["case"] in faults}
assert len(by) == len(arms) * len(faults)
agree = all(by[(r["arm"], r["case"])] == r["outcome"] for r in runs if r["pass"] == 2 and r["case"] in faults)

print(f"# TLS outcomes per arm ({len(faults)} faults, pass 1; passes agree: {agree})\n")
print("| Arm | Surfaced | Status-only | Silent | Not applicable | Silent faults |")
print("| --- | ---: | ---: | ---: | ---: | --- |")
total = Counter()
for arm in arms:
    c = Counter(by[(arm, f)] for f in faults)
    total.update(c)
    silent = [f for f in faults if by[(arm, f)] == "silent"]
    print(f"| {arm} | " + " | ".join(str(c[k]) for k in CLASSES) + f" | {', '.join(silent) or 'none'} |")
print(f"\nAll {len(arms) * len(faults)} fault pairs: " + ", ".join(f"{total[k]} {k}" for k in CLASSES) + ".")
refuse_all = [a for a in arms if not any(r["accepted"] for r in runs if r["arm"] == a and r["pass"] == 1)]
d = Counter(by[(a, f)] for a in arms if a not in refuse_all for f in faults if by[(a, f)] != "not_applicable")
print(f"Delivered, leaving out the arms that refuse every certificate ({', '.join(refuse_all) or 'none'}): "
      f"{sum(d.values())} pairs, " + ", ".join(f"{d[k]} {k}" for k in CLASSES[:3]) + ".")
