#!/usr/bin/env python3
"""Checks of VERIFY-LAB-RESULTS.md part A on the aa-verify run of record, read from the raw artifacts.

Usage on Testbed A: python3 verify_aav.py RUN_DIR SUITE_JSON PREVIOUS_SUMMARY_JSON
(previous = lab jmrtd0810 SUMMARY.json, the 16 Nov release check of the same AA profiles in two arms)."""
import glob
import hashlib
import json
import sys
from pathlib import Path

run, suite_path, prev_path = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
suite = json.loads(suite_path.read_text())
summary = json.loads((run / "SUMMARY.json").read_text())
prov = json.loads((run / "PROVENANCE.json").read_text())
fails = []


def check(cond, msg):
    if not cond:
        fails.append(msg)


# 1. Complete: one artifact per (entry, release), counts reconcile.
entries = suite["entries"]
check(len(entries) == 84, f"suite has {len(entries)} entries, not 84")
check(summary["n_runs"] == 168 == len(summary["rows"]), "SUMMARY does not hold 168 rows")
keys = [(r["scenario"], r["release"]) for r in summary["rows"]]
check(len(set(keys)) == 168, "duplicate rows")
arts = {}
for e in entries:
    for rel in suite["releases"]:
        files = glob.glob(str(run / rel / e["scenario_id"] / "*.json"))
        check(len(files) == 1, f"{rel} {e['scenario_id']}: {len(files)} artifacts")
        if files:
            arts[(e["scenario_id"], rel)] = (e, json.loads(Path(files[0]).read_text()))
print(f"1 complete: {len(arts)} artifacts for 168 expected runs")

# 2. No transient failures: no driver error, no stray JVM failure in stderr, no timeout.
bad_err = 0
for (sid, rel), _ in arts.items():
    err = (run / rel / sid / "driver.stderr.txt").read_text()
    if "Exception in thread" in err or "Timeout" in err or "Connection refused" in err:
        bad_err += 1
        fails.append(f"{rel} {sid}: stderr {err[-200:]!r}")
print(f"2 transient: {bad_err} runs with a driver-level failure in stderr")

# 3. Right inputs: commit, profile, arm, test case, release jar.
wrong = 0
for (sid, rel), (e, a) in arts.items():
    p = a.get("provenance", {})
    commit = p.get("harness_commit") or p.get("git_commit") or p.get("commit")
    ok = (str(commit).startswith(prov["harness_commit"][:7]) and a["integrator"] == e["integrator"]
          and a["test_case"] == e["test_case"] and a["library"] == "jmrtd")
    if not ok:
        wrong += 1
        fails.append(f"{rel} {sid}: inputs differ (commit {commit}, arm {a['integrator']})")
for rel, r in prov["releases"].items():
    check(r["jmrtd_version"] == rel, f"jar for {rel} embeds {r['jmrtd_version']}")
check(prov["releases"]["0.8.9"]["jmrtd_jar_sha256"].startswith("89959d0c"), "0.8.9 jar hash differs from the pin")
check(prov["releases"]["0.8.10"]["jmrtd_jar_sha256"].startswith("a912d148"), "0.8.10 jar hash differs from 16 Nov")
print(f"3 inputs: {wrong} runs with wrong commit, arm or test case; jar versions and hashes checked")

# 4 and 5 (by rule): controls and the DG15 read in every verify run.
ctrl = [(k, a) for k, (e, a) in arts.items() if e["kind"] == "ok"]
check(len(ctrl) == 6 and all(a["outcome"] == "not_applicable" and a["observation"]["succeeded"] for _, a in ctrl),
      "positive control failed")
dg15 = [k for k, (e, a) in arts.items() if e["integrator"] == "propagate-verify" and (a.get("read_err") or "").startswith("DG15:")]
check(not dg15, f"DG15 read failed in {dg15}")
print(f"4 controls: {len(ctrl)} positive-control runs, all not_applicable with the step succeeded")
print(f"5 lookups: DG15 read failed in {len(dg15)} propagate-verify runs")

# 7. Compared with the previous run (16 Nov release check: same profiles, propagate and catch-continue).
prev = {r["scenario"]: r for r in json.loads(prev_path.read_text())["rows"]}
same = changed = 0
for (sid, rel), (e, a) in arts.items():
    if sid in prev and rel in prev[sid]:
        if prev[sid][rel] == a["outcome"]:
            same += 1
        else:
            changed += 1
            fails.append(f"{rel} {sid}: {prev[sid][rel]} on 16 Nov, {a['outcome']} now")
print(f"7 previous run: {same} runs equal to the 16 Nov release check, {changed} changed")

# 8. Checksums of the files to harvest.
for f in ["RESULT.md", "SUMMARY.json", "PROVENANCE.json"]:
    print(f"8 sha256 {f} {hashlib.sha256((run / f).read_bytes()).hexdigest()}")

print("FAILS:" if fails else "ALL SCRIPTED CHECKS PASS")
for f in fails:
    print(" -", f)
