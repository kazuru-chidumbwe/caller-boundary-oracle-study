#!/usr/bin/env python3
"""Recompute the rates of Table 6 (TABLE6.md) and check them against the published aggregates.

Every rate and Wilson 95% interval is recomputed from its count and the scored repositories. Found and Sampled must
equal the aggregates. For C1 to C3, C6 and C7 the counts must also equal the aggregates; C4 and C5 were scored after
the steps described in TABLE6.md, so the aggregates hold their rates as collected, which are checked in turn (the
aggregates store intervals to four decimals, checked to within 0.0001).

Usage: python3 -I prevalence/check_table6.py prevalence/TABLE6.md prevalence/aggregates
"""

import json
import math
import re
import sys
from pathlib import Path


def wilson(k, n, z=1.96):
    p = k / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return centre - half, centre + half


def cell(k, n):
    lo, hi = wilson(k, n)
    return f"{k}, {100 * k / n:.1f} [{100 * lo:.1f}, {100 * hi:.1f}]"


table, agg_dir = Path(sys.argv[1]).read_text(encoding="utf-8"), Path(sys.argv[2])
bad = 0
for row in re.findall(r"^\| (C\d)( , socket reachable|, socket reachable)? \| ([^|]+)\|([^|]*)\|([^|]*)\|([^|]*)\| ([^|]+) \| ([^|]+) \|$",
                      table, flags=re.M):
    ch, sub, _lib, found, sampled, scored, r_file, r_repo = (x.strip() for x in row)
    agg = json.loads((agg_dir / f"{ch}.json").read_text(encoding="utf-8"))
    n = int(scored)
    checks = []
    for name, text in (("r_file", r_file), ("r_repo", r_repo)):
        if n == 0:
            checks.append((name, text == "n/a"))
            continue
        k = int(text.split(",")[0])
        checks.append((name, text == cell(k, n)))
        if not sub and ch not in ("C4", "C5"):
            checks.append((f"{name} = aggregates", k == agg[name] and n == agg["sampled_repos"]))
    if not sub:
        checks.append(("found, sampled = aggregates",
                       int(found.replace(",", "")) == agg["population_repos"] and int(sampled) == agg["sampled_repos"]))
    if not sub and agg["sampled_repos"]:
        for name in ("r_file", "r_repo"):  # the aggregates' own rates, as collected
            lo, hi = wilson(agg[name], agg["sampled_repos"])
            checks.append((f"aggregates {name}", all(abs(x - y) <= 1e-4 for x, y in zip(agg[f"{name}_wilson95"], (lo, hi)))
                           and agg[f"{name}_pct"] == round(100 * agg[name] / agg["sampled_repos"], 1)))
    failed = [c for c, ok in checks if not ok]
    bad += bool(failed)
    print(f"{ch}{sub}: {'ok' if not failed else 'FAILED ' + ', '.join(failed)} ({len(checks)} checks)")
print("Table 6: all rates recomputed" if not bad else f"Table 6: {bad} rows failed")
sys.exit(1 if bad else 0)
