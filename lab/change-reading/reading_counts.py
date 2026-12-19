#!/usr/bin/env python3
"""Counts of the failure-reporting changes after the code reading, from changes.json and the reading.

The code reading (lab/change-reading/README.md) puts every row of changes.json in class A (failure-reporting
change, no control run changed), B (failure-reporting change on delivered runs; the mutant also changes a control
run) or C (not reporting: the call returns an error on every run). Two rules follow, applied after scoring and
leaving mutation/per_arm.py unchanged:
  1. Class C rows leave the set.
  2. A caller option that the faulted step never reads does not make a new caller role: each row listed under
     "merge" as [row, same_as_row] counts as one change with the row it names. The two rows must have the same
     site, operator, library, transitions, detecting oracles and control result.
Pairs are not deduplicated, so merged rows keep their pairs.

reading.json: {"changes": "changes.json", "classes": {"A": [rows], "B": [rows], "C": [rows]},
               "merge": [[row, same_as_row], ...]}    rows are 1-based positions in changes.json

Usage: python3 -I reading_counts.py reading.json [changes.json]
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

ORACLES = (("any_error", "any error"), ("output", "accept-or-reject comparison"), ("p4", "conformance verdict"))


def main() -> None:
    rpath = Path(sys.argv[1])
    reading = json.loads(rpath.read_text(encoding="utf-8"))
    cpath = Path(sys.argv[2]) if len(sys.argv) > 2 else rpath.parent / reading["changes"]
    data = json.loads(cpath.read_text(encoding="utf-8"))
    ch = data["changes"]
    n = len(ch)
    cls = {}
    for c, rows in reading["classes"].items():
        for r in rows:
            if r in cls:
                sys.exit(f"row {r} in two classes")
            cls[r] = c
    if sorted(cls) != list(range(1, n + 1)):
        missing = sorted(set(range(1, n + 1)) - set(cls))
        extra = sorted(set(cls) - set(range(1, n + 1)))
        sys.exit(f"every row of {cpath.name} needs one class: missing {missing}, unknown {extra}")
    merged = {}
    for r, same in reading.get("merge", []):
        a, b = ch[r - 1], ch[same - 1]
        for k in ("site", "operator", "library", "transitions", "seen_by", "control_changed_by"):
            if a[k] != b[k]:
                sys.exit(f"merge {r} -> {same}: {k} differs ({a[k]!r} vs {b[k]!r})")
        if cls[r] != cls[same] or cls[r] == "C":
            sys.exit(f"merge {r} -> {same}: classes {cls[r]}, {cls[same]}")
        merged[r] = same
    kept = [i for i in range(1, n + 1) if cls[i] != "C"]
    distinct = [i for i in kept if i not in merged]
    pairs = sum(ch[i - 1]["pairs"] for i in kept)
    sites = sorted({ch[i - 1]["site"] for i in kept})
    libs = Counter()
    for i in kept:
        libs[ch[i - 1]["library"]] += ch[i - 1]["pairs"]
    site_lib = Counter()
    for s in sites:
        site_lib[next(ch[i - 1]["library"] for i in kept if ch[i - 1]["site"] == s)] += 1
    by_class = Counter(cls[i] for i in distinct)
    det = {k: sum(k in ch[i - 1]["seen_by"] for i in distinct) for k, _ in ORACLES}
    miss = {k: len(distinct) - v for k, v in det.items()}

    print(f"changes.json: {n} rows, {data.get('reporting_pairs')} failure-reporting pairs, "
          f"{data.get('distinct_changes')} distinct changes (site, operator, caller role)")
    print(f"class C removed: rows {[i for i in range(1, n + 1) if cls[i] == 'C']}, "
          f"{sum(ch[i - 1]['pairs'] for i in range(1, n + 1) if cls[i] == 'C')} pairs")
    print(f"merged: {sorted(merged.items())}")
    print(f"distinct changes: {len(distinct)} ({by_class['A']} A, {by_class['B']} B)")
    print(f"pairs: {pairs}")
    print(f"sites: {len(sites)} ({', '.join(f'{v} {k}' for k, v in sorted(site_lib.items()))}): {', '.join(sites)}")
    print(f"pairs by library: {dict(sorted(libs.items()))}")
    for k, name in ORACLES:
        print(f"detected by {name}: {det[k]} (missed {miss[k]})")
    print("JSON " + json.dumps({"rows": n, "distinct": len(distinct), "A": by_class["A"], "B": by_class["B"],
                                "pairs": pairs, "sites": len(sites), "sites_by_library": dict(site_lib),
                                "detected": det, "missed": miss}))


if __name__ == "__main__":
    main()
