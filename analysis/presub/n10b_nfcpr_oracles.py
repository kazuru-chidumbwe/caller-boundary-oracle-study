"""N10b: the four oracles on NFCPassportReader commit pairs replayed in the iOS Simulator (GitHub Actions).
Usage: python n10b_nfcpr_oracles.py MUTATION_DIR RUN_DIR BEFORE AFTER
RUN_DIR holds one folder per commit with ios-runs/*.json (lab/n10b-<run id>/)."""
import json, re, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, sys.argv[1])
from score import verdicts  # noqa: E402
run = Path(sys.argv[2])
def load(v):
    out = {}
    for f in (run / v / "ios-runs").glob("*.json"):
        if f.name in ("artifact-manifest.json", "summary.json"): continue
        r = json.loads(f.read_text(encoding="utf-8"))
        out[re.sub(r"-\d{8}T\d{6}Z-\d{6}$", "", f.stem)] = r
    return out
x, y = sys.argv[3], sys.argv[4]
a, b = load(x), load(y)
print(run.name, x, "->", y, "records", len(a), len(b), "common", len(set(a) & set(b)))
SC = {"silent", "status_only", "surfaced"}
c = Counter(); kinds = Counter(); before = Counter(); after = Counter()
for k in sorted(set(a) & set(b)):
    va, vb = verdicts(a[k]), verdicts(b[k]); before[va["cbo"]] += 1; after[vb["cbo"]] += 1
    if va["cbo"] in SC and vb["cbo"] in SC and va["cbo"] != vb["cbo"]:
        c["changed"] += 1; kinds[(va["cbo"], vb["cbo"])] += 1
        for o in ("any_error", "output", "p4"): c[o] += va[o] != vb[o]
print(" ", x, dict(before)); print(" ", y, dict(after)); print(" ", dict(c)); print(" ", dict(kinds))
