"""N10a: the four oracles on NFCPassportReader 2.3.3 vs 3.0.0 (pull request #272, D3), one iOS CI job, same harness.
Usage: python n10a_nfcpr_oracles.py MUTATION_DIR JOB_DIR"""
import json, re, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, sys.argv[1])
from score import verdicts  # noqa: E402
job = Path(sys.argv[2])
def load(v):
    out = {}
    for f in (job / f"nfcpr-{v}" / "ios-runs").glob("*.json"):
        if f.name in ("artifact-manifest.json", "summary.json"): continue
        r = json.loads(f.read_text(encoding="utf-8"))
        out[re.sub(r"-\d{8}T\d{6}Z-\d{6}$", "", f.stem)] = r
    return out
a, b = load("2.3.3"), load("3.0.0")
print("records", len(a), len(b), "common", len(set(a) & set(b)))
SC = {"silent", "status_only", "surfaced"}
c = Counter(); kinds = Counter(); before = Counter(); after = Counter()
for k in sorted(set(a) & set(b)):
    va, vb = verdicts(a[k]), verdicts(b[k]); before[va["cbo"]] += 1; after[vb["cbo"]] += 1
    if va["cbo"] in SC and vb["cbo"] in SC and va["cbo"] != vb["cbo"]:
        c["changed"] += 1; kinds[(va["cbo"], vb["cbo"])] += 1
        for o in ("any_error", "output", "p4"): c[o] += va[o] != vb[o]
print("2.3.3", dict(before)); print("3.0.0", dict(after)); print(dict(c)); print(dict(kinds))
