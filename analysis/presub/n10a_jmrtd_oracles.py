"""N10a: the four oracles on JMRTD 0.8.9 vs 0.8.10 (same driver, run 20261116T060510Z), from the raw run records.
Usage: python3 n10a_jmrtd_oracles.py MUTATION_DIR DATA_DIR"""
import json, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, sys.argv[1])
from score import verdicts  # noqa: E402
d = Path(sys.argv[2])
def load(v):
    out = {}
    for f in (d / v).glob("*/*.json"):
        r = json.loads(f.read_text()); out[f.parent.name] = r
    return out
a, b = load("0.8.9"), load("0.8.10")
print("records", len(a), len(b))
SC = {"silent", "status_only", "surfaced"}
c = Counter(); kinds = Counter()
for k in sorted(set(a) & set(b)):
    va, vb = verdicts(a[k]), verdicts(b[k])
    if va["cbo"] in SC and vb["cbo"] in SC and va["cbo"] != vb["cbo"]:
        c["changed"] += 1; kinds[(k.split("-")[0], va["cbo"], vb["cbo"])] += 1
        for o in ("any_error", "output", "p4"): c[o] += va[o] != vb[o]
print(dict(c)); [print(k, n) for k, n in sorted(kinds.items())]
