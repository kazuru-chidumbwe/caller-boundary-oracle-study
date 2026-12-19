"""N6: WebAuthn held-out run (harness 0f5983b), per arm: development and held-out cases, held-out outcomes.
Usage: python -I n6_webauthn_breakdown.py webauthn/heldout
Reads run-0f5983b/results.jsonl and expectations.json from that folder. The results file is byte-identical to
HushProbe commit 6282048; the table is identical to the one computed from the expectations at HushProbe 26e1d88."""
import collections, json, pathlib, sys
base = pathlib.Path(sys.argv[1])
rows = [json.loads(l) for l in (base / "run-0f5983b" / "results.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
exp = json.loads((base / "expectations.json").read_text(encoding="utf-8"))
tab = collections.OrderedDict(); tot = collections.Counter()
for r in rows:
    arm = r["library"]; e = exp[arm][r["case"]]
    t = tab.setdefault(arm, collections.Counter())
    t["pairs"] += 1
    if not e["held_out"]: t["development"] += 1; continue
    t["held_out"] += 1
    ok = r["outcome"] == e["outcome"]; t["as_predicted"] += ok
    ctrl = e["outcome"] == "not_applicable" and "positive control" in e["reason"]
    if ctrl: t["controls"] += 1; t["controls_accepted"] += bool(r["ceremony_accepted"])
    else: t["faults"] += 1; t[r["outcome"]] += 1
    tot.update({k: v for k, v in [("held_out", 1), ("as_predicted", ok)]})
cols = ["pairs", "development", "held_out", "as_predicted", "faults", "surfaced", "status_only", "silent", "not_applicable", "controls", "controls_accepted"]
print("| arm | " + " | ".join(cols) + " |"); print("| --- |" + " ---: |" * len(cols))
sums = collections.Counter()
for arm, t in tab.items():
    sums.update(t); print(f"| {arm} | " + " | ".join(str(t[c]) for c in cols) + " |")
print("| all | " + " | ".join(str(sums[c]) for c in cols) + " |")
