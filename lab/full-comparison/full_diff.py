#!/usr/bin/env python3
"""A full-result differential baseline on the existing eMRTD mutation records (no new runs).

Adds a fifth oracle to per_arm.py: "full" flags a run when anything the caller receives from the call differs
from the same run of the unmutated library. What the caller receives, per driver (from the run artifacts):
  gmrtd         read_document_err, guard_err and the session fields pace_err, bac_err, bac_success,
                chip_auth_err, active_auth_err
  jmrtd         read_err (what the read routine throws to the application)
  emrtd-dotnet  access_control, read_err   (the library log is not returned to the caller)
  dmrtd         access_control, read_err
Two variants: "full" compares the values (error text included); "full_presence" compares only which fields
are set (non-empty or true), so differences in error wording alone do not count.
Pairs, arms, delivery rules and the rerun rule are exactly those of per_arm.py; the script first reproduces
its counts (EXPECT_JSON below) and stops if they differ.

Usage on Testbed A: python3 full_diff.py STUDY_MUTATION_DIR RUNS_DIR EXPECT_JSON
EXPECT_JSON holds the per_arm.py counts to reproduce: pairs, reporting, mutants, sites, distinct, any_error,
output, p4 (distinct-change detections), as mutation/out/PER-ARM.md gives them.
"""
import json
import sys
from collections import Counter
from pathlib import Path

mut = Path(sys.argv[1]).resolve()
runs_dir = Path(sys.argv[2]).resolve()
X = json.loads(Path(sys.argv[3]).read_text())
sys.path.insert(0, str(mut))
from score import verdicts as base_verdicts  # noqa: E402
from per_arm import arm_of, is_control, SCORED, RANK, mcnemar_exact  # noqa: E402

FIELDS = {
    "gmrtd": ["read_document_err", "guard_err", "pace_err", "bac_err", "bac_success", "chip_auth_err",
              "active_auth_err"],
    "jmrtd": ["read_err"],
    "emrtd-dotnet": ["access_control", "read_err"],
    "dmrtd": ["access_control", "read_err"],
}
BASE = runs_dir.parent
_cache: dict = {}
missing = Counter()


def returned(run: dict, library: str):
    path = run.get("artifact")
    if not path:
        missing["no artifact path"] += 1
        return None
    p = BASE / path
    if p not in _cache:
        try:
            _cache[p] = json.loads(p.read_text())
        except OSError:
            missing["artifact unreadable"] += 1
            _cache[p] = None
    a = _cache[p]
    if a is None:
        return None
    return tuple((f, a.get(f)) for f in FIELDS[library])


def verdicts(run: dict, library: str) -> dict:
    v = dict(base_verdicts(run))
    r = returned(run, library)
    v["full"] = r
    v["full_presence"] = None if r is None else tuple((f, bool(x)) for f, x in r)
    return v


def effective(run: dict, ref: dict, library: str) -> dict:
    reruns = run.get("reruns") or ([run["rerun"]] if run.get("rerun") else [])
    for rerun in reruns:
        if rerun.get("status") == "ok" and verdicts(rerun, library) == verdicts(ref, library):
            return ref
    return run


ORACLES = ("cbo", "any_error", "output", "p4", "full", "full_presence")
refs = {d.name[4:]: {r["scenario_id"]: r for r in json.loads((d / "done.json").read_text())["runs"]}
        for d in runs_dir.glob("REF-*") if (d / "done.json").exists()}
pairs: dict = {}
from collections import defaultdict  # noqa: E402
NOISE: dict = defaultdict(set)
for d in sorted(runs_dir.glob("M1-*")):
    res = json.loads((d / "done.json").read_text())
    m = res["mutant"]
    if res["build"] != "ok" or any(r["status"] != "ok" for r in res["runs"]):
        continue
    ref = refs.get(f"{m['library']}-{m['version']}")
    if ref is None:
        continue
    lib = m["library"]
    for run in res["runs"]:
        r0 = ref[run["scenario_id"]]
        # The published oracles keep per_arm.py's rerun rule exactly; the full oracles use the same rule on
        # their own verdicts.
        from score import effective as base_effective  # noqa: E402
        run_b = base_effective(run, r0)
        run_f = effective(run, r0, lib)
        vb, vb0 = base_verdicts(run_b), base_verdicts(r0)
        vf, vf0 = verdicts(run_f, lib), verdicts(r0, lib)
        key = (m["mutant_id"], arm_of(run, lib))
        p = pairs.setdefault(key, {"library": lib, "operator": m["operator"], "site": m["site_id"],
                                   "delivered": set(), "delivery": set(), "control": set(), "changes": []})
        if is_control(run["scenario_id"]):
            kind = "control"
        elif vb0["cbo"] in SCORED and vb["cbo"] in SCORED:
            kind = "delivered"
        else:
            kind = "delivery"
        seen = {o for o in ("cbo", "any_error", "output", "p4") if vb[o] != vb0[o]}
        seen |= {o for o in ("full", "full_presence") if vf[o] != vf0[o]}
        p[kind] |= seen
        if kind == "delivered" and "cbo" not in seen and ("full" in seen or "full_presence" in seen):
            changed = sorted(f for (f, x), (_, y) in zip(vf["full"], vf0["full"]) if x != y)
            pres = sorted(f for (f, x), (_, y) in zip(vf["full_presence"], vf0["full_presence"]) if x != y)
            NOISE[(lib, m["operator"], vb0["cbo"], tuple(changed), tuple(pres))].add(key)
        if kind == "delivered" and "cbo" in seen:
            p["changes"].append((vb0["cbo"], vb["cbo"], tuple(sorted(seen - {"cbo"}))))

reporting = {k: p for k, p in pairs.items() if "cbo" in p["delivered"]}
n_mut = len({k[0] for k in reporting})
n_site = len({p["site"] for p in reporting.values()})
print(f"reproduce: pairs {len(pairs)} ({X['pairs']}), reporting {len(reporting)} ({X['reporting']}), mutants {n_mut} ({X['mutants']}), sites {n_site} ({X['sites']})")
if (len(pairs), len(reporting), n_mut, n_site) != (X["pairs"], X["reporting"], X["mutants"], X["sites"]):
    sys.exit("does not reproduce per_arm.py: stop")
print("artifact problems:", dict(missing) or "none")

out = {"reproduced": True, "artifact_problems": dict(missing)}
# 1. Failure-reporting pairs (delivered runs): detection per oracle, and McNemar against the caller-boundary oracle.
det = {o: sum(o in p["delivered"] for p in reporting.values()) for o in ORACLES}
out["reporting_pairs"] = {"n": len(reporting), "detected": det}
print("reporting pairs detected:", det)
# Distinct changes: deduplicate by site, operator and caller role, exactly as per_arm.py lines 150-159.
def role(arm: str) -> str:
    for pin in ("8fea245", "64bd6ab", "b861835"):
        arm = arm.replace(f"-{pin}-", "-")
    return arm


dedup: dict = {}
for (mid, arm), p in reporting.items():
    dedup.setdefault((p["site"], p["operator"], role(arm)), set()).update(p["delivered"])
ddet = {o: sum(o in s for s in dedup.values()) for o in ORACLES}
print(f"distinct changes {len(dedup)} ({X['distinct']}): detected", ddet)
if len(dedup) != X["distinct"] or ddet["any_error"] != X["any_error"] or ddet["output"] != X["output"] or ddet["p4"] != X["p4"]:
    sys.exit("distinct counts do not reproduce per_arm.py: stop")
out["distinct_changes"] = {"n": len(dedup), "detected": ddet}
# 2. By kind of change, and direction.
kinds = {}
for k, p in reporting.items():
    for before, after, others in p["changes"]:
        e = kinds.setdefault((before, after), {"pairs": set(), "seen": Counter()})
        if k not in e["pairs"]:
            e["pairs"].add(k)
            for o in others:
                e["seen"][o] += 1
out["by_kind"] = []
for (b, a), e in sorted(kinds.items(), key=lambda kv: -len(kv[1]["pairs"])):
    row = {"before": b, "after": a, "direction": "hides" if RANK[a] < RANK[b] else "reveals",
           "pairs": len(e["pairs"]), **{o: e["seen"][o] for o in ORACLES[1:]}}
    out["by_kind"].append(row)
    print(row)
# 3. Flags that are not failure-reporting changes: delivered runs where the caller-boundary outcome is unchanged,
#    and control runs.
for o in ("any_error", "output", "p4", "full", "full_presence"):
    out.setdefault("flags_without_reporting_change", {})[o] = {
        "pairs_flagged_on_delivered_runs_without_cbo_change": sum(
            (o in p["delivered"]) and ("cbo" not in p["delivered"]) for p in pairs.values()),
        "pairs_flagged_on_control_runs": sum(o in p["control"] for p in pairs.values()),
        "pairs_flagged_anywhere": sum(bool(o in p["delivered"] or o in p["control"] or o in p["delivery"])
                                      for p in pairs.values()),
    }
print(json.dumps(out["flags_without_reporting_change"], indent=1))
cbo_any = sum(bool("cbo" in p["delivered"] or "cbo" in p["control"] or "cbo" in p["delivery"]) for p in pairs.values())
out["cbo_pairs_flagged_anywhere"] = cbo_any
print("cbo pairs flagged anywhere:", cbo_any)
for o in ("full", "full_presence"):
    b = sum(("cbo" in p["delivered"]) and (o not in p["delivered"]) for p in reporting.values())
    out.setdefault("mcnemar_vs_cbo_reporting_pairs", {})[o] = {"cbo_only": b, "p": mcnemar_exact(b, 0)}
out["noise_on_delivered_runs"] = [
    {"library": l, "operator": o, "outcome_unchanged": c, "fields_value_changed": list(fv),
     "fields_presence_changed": list(fp), "pairs": len(ks)}
    for (l, o, c, fv, fp), ks in sorted(NOISE.items(), key=lambda kv: -len(kv[1]))]
for r in out["noise_on_delivered_runs"]:
    print("noise", r)
Path("FULL-COMPARISON.json").write_text(json.dumps(out, indent=1) + "\n")
print("wrote FULL-COMPARISON.json")
