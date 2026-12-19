"""N5: where mutants are lost, per library and operator: compile, run, reach, applicability (delivery changed),
breakage on controls, failure-reporting change.
Columns after "reached" overlap: one pair can show breakage, a delivery change and a reporting change. Uses per_arm.py's own pairing, verdicts and reachability rule.
Usage: python3 n5_losses_by_library_operator.py MUTATION_DIR RUNS_DIR"""
import json, sys
from collections import Counter, defaultdict
from pathlib import Path
mdir, runs = Path(sys.argv[1]), Path(sys.argv[2])
sys.path.insert(0, str(mdir))
from per_arm import SCORED, arm_of, is_control, ORACLES  # noqa: E402
from score import effective, verdicts  # noqa: E402
reach = json.loads((mdir / "out" / "reach.json").read_text())
refs = {d.name[4:]: {r["scenario_id"]: r for r in json.loads((d / "done.json").read_text())["runs"]}
        for d in runs.glob("REF-*") if (d / "done.json").exists()}
gen = Counter(); notap = Counter(); comp = Counter(); ran = Counter()
pairs = {}
for line in (mdir / "mutants.jsonl").read_text().splitlines():
    if line.strip():
        m = json.loads(line)
        (gen if m["status"] == "ok" else notap)[(m["library"], m["operator"])] += 1
for d in sorted(runs.glob("M1-*")):
    f = d / "done.json"
    if not f.exists(): continue
    res = json.loads(f.read_text()); m = res["mutant"]; k = (m["library"], m["operator"])
    if res["build"] != "ok": continue
    comp[k] += 1
    if any(r["status"] != "ok" for r in res["runs"]): continue
    ref = refs.get(f"{m['library']}-{m['version']}")
    if ref is None: continue
    ran[k] += 1
    for run in res["runs"]:
        r0 = ref[run["scenario_id"]]; run = effective(run, r0); v, v0 = verdicts(run), verdicts(r0)
        key = (m["mutant_id"], arm_of(run, m["library"]))
        p = pairs.setdefault(key, {"lo": k, "lib": m["library"], "ver": m["version"], "site": m["site_id"], "arm": key[1],
                                   "delivered": set(), "delivery": set(), "control": set()})
        kind = "control" if is_control(run["scenario_id"]) else ("delivered" if v0["cbo"] in SCORED and v["cbo"] in SCORED else "delivery")
        p[kind] |= {o for o in ORACLES if v[o] != v0[o]}
for p in pairs.values():
    rr = reach.get(f"{p['lib']}-{p['ver']}", {}).get("reached", {})
    p["reached"] = any(p["site"] in s for sid, s in rr.items() if arm_of({"scenario_id": sid}, p["lib"]) == p["arm"])
T = defaultdict(Counter)
for p in pairs.values():
    t = T[p["lo"]]; t["pairs"] += 1; t["reached"] += p["reached"]
    rep = "cbo" in p["delivered"]; dl = "cbo" in p["delivery"] and not rep; br = bool(p["control"])
    t["reporting"] += rep; t["delivery_only"] += dl; t["breakage"] += br
    if p["reached"]:
        t["reached_reporting"] += rep; t["reached_delivery_only"] += dl; t["reached_breakage"] += br
        t["reached_unchanged"] += not (rep or dl or br)
cols = ["not_applied", "applied", "compiled", "ran", "pairs", "reached", "reached_unchanged", "reached_breakage",
        "reached_delivery_only", "reached_reporting", "delivery_only", "breakage", "reporting"]
print("| library | operator | " + " | ".join(cols) + " |"); print("| --- | --- |" + " ---: |" * len(cols))
S = Counter()
for k in sorted(set(gen) | set(notap) | set(T)):
    row = {"not_applied": notap[k], "applied": gen[k], "compiled": comp[k], "ran": ran[k], **T[k]}; S.update(row)
    print(f"| {k[0]} | {k[1]} | " + " | ".join(str(row.get(c, 0)) for c in cols) + " |")
print("| all | | " + " | ".join(str(S[c]) for c in cols) + " |")
