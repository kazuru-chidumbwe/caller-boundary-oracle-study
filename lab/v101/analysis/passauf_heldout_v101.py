"""Score passauf v0.2.0 in the 1.0.1 run of record against the expectations written from its source before its
first run (passauf-expectations.json: the passauf entries of suites/pace, independent, independent-repeat and
controls at harness commit af4a92d, and of suites/a59b-pace-steps.json, GA steps 2 to 4, at 8bb47e7).
A cell matches when every run has the expected outcome; not_applicable runs (a command after the fault) are not
scored and reported apart.
Usage: python -I passauf_heldout_v101.py <logs_dir> [<passauf-expectations.json>]"""
import collections
import glob
import json
import sys
from pathlib import Path

logs = sys.argv[1]
exp_file = sys.argv[2] if len(sys.argv) > 2 else Path(__file__).resolve().parent / "passauf-expectations.json"
expectations = json.load(open(exp_file, encoding="utf-8"))
exp_main, exp_steps = expectations["main"], expectations["steps"]
runs = collections.defaultdict(list)
for d in ("pace", "independent-2", "independent-repeat", "controls", "a59b-pace-steps",
          "independent-pace-steps"):
    for f in glob.glob(f"{logs}/suite-{d}*/*passauf*.json"):
        r = json.load(open(f, encoding="utf-8"))
        if "observation" in r and r["variant"] == "default":
            runs[(d in ("a59b-pace-steps", "independent-pace-steps"), r["test_case"])].append(r["outcome"])
for name, steps, exp in (("MSE:Set AT, GA step 1, controls, independent (af4a92d)", False, exp_main),
                         ("GA steps 2 to 4 (8bb47e7)", True, exp_steps)):
    cells = {tc: o for (s, tc), o in runs.items() if s == steps}
    missing = sorted(set(exp) - set(cells))
    match, mism, na = [], [], []
    for tc, outs in sorted(cells.items()):
        want = exp.get(tc)
        if want is None:
            print("   no expectation:", tc)
            continue
        allowed = want if isinstance(want, list) else [want]
        if all(o == "not_applicable" for o in outs) and "not_applicable" not in allowed:
            na.append(tc)
        elif all(o in allowed for o in outs):
            match.append(tc)
        else:
            mism.append((tc, want, collections.Counter(outs)))
    print(f"== {name}: cells {len(cells)} (runs {sum(len(v) for v in cells.values())}), "
          f"matched {len(match)}, not matched {len(mism)}, not applicable (not scored) {len(na)}, "
          f"expected but not run {len(missing)}")
    for m in mism:
        print("   MISMATCH", m)
    for t in na:
        print("   NA", t, "expected", exp[t])
