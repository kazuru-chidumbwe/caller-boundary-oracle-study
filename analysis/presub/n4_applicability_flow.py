"""N4: applicability flow per arm of the main eMRTD suites (unmutated), and applicability agreement between the
two chips. Same loading, arm names and cross-check pairing as study analysis/analyze.py.
Reasons for a non-control run that is not applicable, from the record:
  further_cmd   the peer saw a further command of the failed step after the fault (peer_report.after_fault)
  ended_before  the read ended in an error before the fault was reached (fired false, returned_error true)
  further_cmd   also, for records without a peer report (iOS: the collector set fired from chip reports that
                were not archived), when the APDU trace shows the faulted command answered with the injected
                status word and the next command is one of the same step (MSE:Set AT INS 22, General
                Authenticate INS 86)
  no_peer_rec   fired false, no peer report, and the trace does not show that
Usage: python -I n4_applicability_flow.py STUDY_REPO LOG_DIR... IOS_RUN_DIR"""
import re, sys
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(sys.argv[1]) / "analysis"))
from analyze import load_runs, arm, chip, point, fault_kind, LABEL, ORDER, SCORED  # noqa: E402

runs = [r for r in load_runs([Path(p) for p in sys.argv[2:]]) if r["_suite"] != "independent-repeat"]


def is_control(r):
    return r["test_case"].startswith(("CTRL-", "VSC-pace-success"))


def reason(r):
    if r["outcome"] in SCORED:
        return "scored"
    if r["outcome"] != "not_applicable":
        return r["outcome"]
    if is_control(r):
        return "control"
    pr, o = r.get("peer_report") or {}, r["observation"]
    if pr.get("after_fault"):
        return "further_cmd"
    if not o["fired"] and o["returned_error"]:
        return "ended_before"
    if not o["fired"] and not pr:
        sw = fault_kind(r["test_case"])
        tr = r.get("trace") or []
        for j, x in enumerate(tr[:-1]):
            if x["rapdu"].upper().endswith(sw) and not x.get("success") and tr[j + 1]["capdu"][2:4].upper() in ("22", "86"):
                return "further_cmd"
        return "no_peer_rec"
    return "OTHER"


COLS = ["runs", "control", "faults", "scored", "further_cmd", "ended_before", "no_peer_rec", "OTHER"]
T = defaultdict(Counter)
for r in runs:
    t = T[arm(r)]; t["runs"] += 1; t["faults"] += not is_control(r); t[reason(r)] += 1
print("| arm | " + " | ".join(COLS) + " |"); print("| --- |" + " ---: |" * len(COLS))
S = Counter()
for a in sorted(T, key=lambda a: ORDER.get(a, 99)):
    S.update(T[a]); print(f"| {LABEL.get(a, '/'.join(a))} | " + " | ".join(str(T[a][c]) for c in COLS) + " |")
print("| all | " + " | ".join(str(S[c]) for c in COLS) + " |")

pts = defaultdict(dict)
for r in runs:
    if is_control(r):
        continue
    key = (arm(r), r["mechanism"], re.sub(r"_step1$", "", point(r).replace("general_authenticate_step1", "general_authenticate")),
           fault_kind(r["test_case"]))
    pts[key][chip(r)] = r
A = Counter(); diff = []
for key, v in pts.items():
    if "harness" in v and "independent" in v:
        h, i = v["harness"]["outcome"] in SCORED, v["independent"]["outcome"] in SCORED
        A[("both applicable" if h and i else "both not applicable" if not (h or i) else
           "harness only" if h else "independent only")] += 1
        if h != i:
            diff.append((LABEL.get(key[0]), key[1], key[2], key[3], v["harness"]["outcome"], v["independent"]["outcome"],
                         reason(v["harness"]), reason(v["independent"])))
        if h and i:
            A["same outcome"] += v["harness"]["outcome"] == v["independent"]["outcome"]
print(f"\nFault cells run on both chips: {sum(A[k] for k in ('both applicable', 'both not applicable', 'harness only', 'independent only'))}; " + ", ".join(f"{k} {n}" for k, n in A.items()))
for d in sorted(diff, key=str):
    print("  differ:", " | ".join(map(str, d)))
