#!/usr/bin/env python3
"""Counts of the WebAuthn held-out run (RESULT.md here; Section 5.4 of the paper).

Usage: python3 -I webauthn/heldout/counts.py webauthn/heldout/expectations.json webauthn/heldout/run-0f5983b/results.jsonl \
           [lab/l1/results.jsonl ...]   (later runs, each checked against the same expectations)
"""

import json
import sys
from collections import Counter

expect = json.load(open(sys.argv[1], encoding="utf-8"))
runs = [json.loads(line) for line in open(sys.argv[2], encoding="utf-8")]
held = [r for r in runs if expect[r["library"]][r["case"]].get("held_out")]
faults = [r for r in held if r["fault"]]
controls = [r for r in held if not r["fault"]]
c = Counter(r["outcome"] for r in faults)
print(f"All (arm, case) pairs run: {len(runs)}")
print(f"Held-out pairs: {len(held)}")
print(f"Held-out pairs as expected: {sum(r['outcome'] == expect[r['library']][r['case']]['outcome'] for r in held)}")
print(f"Held-out fault pairs fired: {sum(r['observations']['fired'] for r in faults)} of {len(faults)}")
print(f"Held-out positive controls accepted: {sum(bool(r['ceremony_accepted']) for r in controls)} of {len(controls)}")
print(f"Outcomes of the held-out fault pairs: {c['surfaced']} surfaced, {c['status_only']} status-only, {c['silent']} silent")
for path in sys.argv[3:]:
    later = [json.loads(line) for line in open(path, encoding="utf-8")]
    ok = sum(r["outcome"] == expect[r["library"]][r["case"]]["outcome"] for r in later)
    print(f"{path}: {ok} of {len(later)} pairs as predicted ({len({r['library'] for r in later})} arms)")
