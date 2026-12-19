#!/usr/bin/env python3
"""List the deduplicated failure-reporting changes of RQ1 with their mutant edits.

Reuses the pairing of mutation/per_arm.py unchanged (same effective(), verdicts(), arm and role rules) and
reproduces its counts first. No runs; reads the run of record only. For each change it also records whether the
same mutant changed a control run (nothing injected), i.e. whether the mutant breaks the success path too.

Usage: python3 dump_changes.py --runs ~/cbo/mutruns-a53e/runs --mutation DIR_WITH_per_arm_score_mutants --out changes.json
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

RAW = ("observation", "access_control", "tail")


def raw(run: dict) -> dict:
    out = {}
    for k in RAW:
        v = run.get(k)
        out[k] = v[-240:] if k == "tail" and isinstance(v, str) else v
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", type=Path, required=True)
    ap.add_argument("--mutation", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    sys.path.insert(0, str(a.mutation))
    from per_arm import ORACLES, SCORED, arm_of, is_control  # noqa: E402
    from score import effective, verdicts  # noqa: E402

    mutants = {}
    for line in (a.mutation / "mutants.jsonl").read_text().splitlines():
        m = json.loads(line)
        mutants[m["mutant_id"]] = m

    refs = {d.name[4:]: {r["scenario_id"]: r for r in json.loads((d / "done.json").read_text())["runs"]}
            for d in a.runs.glob("REF-*") if (d / "done.json").exists()}
    pairs: dict[tuple, dict] = {}
    for d in sorted(a.runs.glob("M1-*")):
        res = json.loads((d / "done.json").read_text())
        m = res["mutant"]
        if res["build"] != "ok" or any(r["status"] != "ok" for r in res["runs"]):
            continue
        ref = refs.get(f"{m['library']}-{m['version']}")
        if ref is None:
            continue
        for run in res["runs"]:
            r0 = ref[run["scenario_id"]]
            run = effective(run, r0)
            v, v0 = verdicts(run), verdicts(r0)
            key = (m["mutant_id"], arm_of(run, m["library"]))
            p = pairs.setdefault(key, {"library": m["library"], "operator": m["operator"], "site": m["site_id"],
                                       "delivered": set(), "delivery": set(), "control": set(), "changes": []})
            if is_control(run["scenario_id"]):
                kind = "control"
            elif v0["cbo"] in SCORED and v["cbo"] in SCORED:
                kind = "delivered"
            else:
                kind = "delivery"
            seen = {o for o in ORACLES if v[o] != v0[o]}
            p[kind] |= seen
            if kind == "delivered" and "cbo" in seen:
                p["changes"].append({"scenario": run["scenario_id"], "before": v0["cbo"], "after": v["cbo"],
                                     "seen_by": sorted(seen - {"cbo"}), "before_raw": raw(r0), "after_raw": raw(run)})

    reporting = {k: p for k, p in pairs.items() if "cbo" in p["delivered"]}

    def role(arm: str) -> str:
        for pin in ("8fea245", "64bd6ab", "b861835"):
            arm = arm.replace(f"-{pin}-", "-")
        return arm

    dedup: dict[tuple, dict] = {}
    for (mid, arm), p in reporting.items():
        k = (p["site"], p["operator"], role(arm))
        e = dedup.setdefault(k, {"site": p["site"], "operator": p["operator"], "role": role(arm),
                                 "library": p["library"], "seen_by": set(), "mutants": [], "transitions": set(),
                                 "example": None, "control_changed_by": set(), "pairs": 0})
        e["seen_by"] |= p["delivered"] - {"cbo"}
        e["control_changed_by"] |= p["control"]
        e["pairs"] += 1
        m = mutants[mid]
        e["mutants"].append({"mutant_id": mid, "file": m["file"], "line": m["line"], "original": m["original"],
                             "replacement": m["replacement"], "step": m["step"]})
        for c in p["changes"]:
            e["transitions"].add((c["before"], c["after"]))
            if e["example"] is None:
                e["example"] = c
    out = []
    for k in sorted(dedup):
        e = dedup[k]
        e["seen_by"] = sorted(e["seen_by"])
        e["transitions"] = sorted(e["transitions"])
        e["control_changed_by"] = sorted(e["control_changed_by"])
        out.append(e)
    a.out.write_text(json.dumps({"pairs_scored": len(pairs), "reporting_pairs": len(reporting),
                                 "distinct_changes": len(out), "changes": out}, indent=1, default=list))
    print(f"pairs {len(pairs)}; reporting {len(reporting)}; distinct {len(out)}")


if __name__ == "__main__":
    main()
