"""Reached (mutant, arm) pairs per library, by what the mutant changed (Section 7 of the paper: gmrtd gives
804 of the 871 pairs whose site ran; output in mutation/out/BY-LIBRARY.txt).

Uses per_arm.py's own pairing, verdicts (score.effective, score.verdicts) and reachability rule, imported from the
mutation folder given. For every library: reached (mutant, arm) pairs by what changed. For the libraries other than
gmrtd, on reached pairs: the transitions on delivery-kind runs (reference outcome -> mutant outcome), and on
delivered runs whose outcome did not change, the reference outcome and which baseline changed anyway.

Usage: python3 mutation/by_library.py mutation RUNS_DIR mutation/out/reach.json
"""
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

mdir, runs, reach_path = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
sys.path.insert(0, str(mdir))
from per_arm import ORACLES, SCORED, arm_of, is_control  # noqa: E402
from score import effective, verdicts  # noqa: E402

reach = json.loads(reach_path.read_text())
refs = {d.name[4:]: {r["scenario_id"]: r for r in json.loads((d / "done.json").read_text())["runs"]}
        for d in runs.glob("REF-*") if (d / "done.json").exists()}

pairs = {}
for d in sorted(runs.glob("M1-*")):
    res = json.loads((d / "done.json").read_text())
    m = res["mutant"]
    if res["build"] != "ok" or any(r["status"] != "ok" for r in res["runs"]):
        continue
    lv = f"{m['library']}-{m['version']}"
    ref = refs.get(lv)
    if ref is None:
        continue
    for run in res["runs"]:
        r0 = ref[run["scenario_id"]]
        run = effective(run, r0)
        v, v0 = verdicts(run), verdicts(r0)
        arm = arm_of(run, m["library"])
        key = (m["mutant_id"], arm)
        p = pairs.setdefault(key, {"lib": m["library"], "lv": lv, "op": m["operator"], "site": m["site_id"],
                                   "step": m.get("step"), "arm": arm, "runs": []})
        kind = "control" if is_control(run["scenario_id"]) else (
            "delivered" if v0["cbo"] in SCORED and v["cbo"] in SCORED else "delivery")
        p["runs"].append((kind, run["scenario_id"], v0, v))


def reached(p):
    rr = reach.get(p["lv"], {}).get("reached", {})
    return any(p["site"] in sites for sid, sites in rr.items() if arm_of({"scenario_id": sid}, p["lib"]) == p["arm"])


def classify(p):
    ch = {k: any(any(v[o] != v0[o] for o in ORACLES) for kk, _, v0, v in p["runs"] if kk == k)
          for k in ("delivered", "delivery", "control")}
    rep = any(kk == "delivered" and v["cbo"] != v0["cbo"] for kk, _, v0, v in p["runs"])
    if rep:
        return "failure-reporting"
    parts = [k for k in ("delivery", "control") if ch[k]]
    if ch["delivered"]:
        parts.append("delivered, baseline only")
    return " + ".join(parts) if parts else "no change"


by_lib = defaultdict(Counter)
detail = defaultdict(Counter)
unchanged_ref = defaultdict(Counter)
baseline_only = defaultdict(Counter)
steps = defaultdict(Counter)
for k, p in pairs.items():
    if not reached(p):
        by_lib[p["lib"]]["(not reached)"] += 1
        continue
    c = classify(p)
    by_lib[p["lib"]][c] += 1
    if p["lib"] == "gmrtd":
        continue
    steps[p["lib"]][(p["step"], c)] += 1
    for kk, sid, v0, v in p["runs"]:
        if kk == "delivery" and v["cbo"] != v0["cbo"]:
            detail[p["lib"]][(sid.split("-")[0], f"{v0['cbo']} -> {v['cbo']}")] += 1
        if kk == "delivered":
            unchanged_ref[p["lib"]][v0["cbo"]] += 1
            seen = tuple(o for o in ORACLES if o != "cbo" and v[o] != v0[o])
            if seen:
                baseline_only[p["lib"]][(sid.split("-")[0], v0["cbo"], seen)] += 1

for lib in sorted(by_lib):
    print(f"== {lib}: pairs {sum(by_lib[lib].values())}")
    for c, n in by_lib[lib].most_common():
        print(f"   {n:5d} {c}")
for lib in sorted(detail.keys() | unchanged_ref.keys()):
    print(f"\n## {lib}, reached pairs, by step and class")
    for (st, c), n in sorted(steps[lib].items()):
        print(f"   {n:5d} {st} {c}")
    print(f"## {lib}: delivery-kind runs whose cbo outcome changed (step, reference -> mutant)")
    for (st, t), n in detail[lib].most_common():
        print(f"   {n:5d} {st} {t}")
    print(f"## {lib}: delivered runs (failure delivered before and after), reference cbo outcome")
    for o, n in unchanged_ref[lib].most_common():
        print(f"   {n:5d} {o}")
    print(f"## {lib}: delivered runs where only a baseline changed (step, reference, baselines)")
    for key, n in baseline_only[lib].most_common(12):
        print(f"   {n:5d} {key}")
