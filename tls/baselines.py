"""Three other readings of the TLS runs (tls/DESIGN.md, Baselines), next to the oracle's outcome.

  python3 tls/baselines.py RUN_DIR      -> RUN_DIR/BASELINES.json and a printed table

any_error       reported iff the connect call returned an error
accept_reject   reported iff the connection was refused; a case is flagged iff arms disagree
error_spec      reported iff an error return or a counted status value was produced
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

READINGS = ("any_error", "accept_reject", "error_spec")


def main() -> None:
    run = Path(sys.argv[1])
    rows = [json.loads(l) for l in (run / "results.jsonl").read_text().splitlines()]
    rows = [r for r in rows if "outcome" in r and r["pass"] == 1 and r["outcome"] in ("surfaced", "status_only", "silent")]
    table = {k: defaultdict(lambda: {"reported": 0, "not_reported": 0}) for k in READINGS}
    by_case = defaultdict(set)
    for r in rows:
        o = r["observation"]
        verdict = {
            "any_error": o["returned_error"],
            "accept_reject": not r["accepted"],
            "error_spec": o["returned_error"] or o["status_signal"],
        }
        for k in READINGS:
            table[k][r["outcome"]]["reported" if verdict[k] else "not_reported"] += 1
        by_case[r["case"]].add(r["accepted"])
    flagged = sorted(c for c, s in by_case.items() if len(s) > 1)
    out = {"pairs": len(rows), "readings": {k: dict(v) for k, v in table.items()},
           "accept_reject_flagged_cases": flagged,
           "accept_reject_unflagged_cases": sorted(c for c in by_case if c not in flagged)}
    (run / "BASELINES.json").write_text(json.dumps(out, indent=2))
    print(f"{len(rows)} fault pairs that fired (pass 1)")
    for k in READINGS:
        cells = "  ".join(f"{oc}: {table[k][oc]['reported']} reported / {table[k][oc]['not_reported']} not"
                          for oc in ("surfaced", "status_only", "silent"))
        print(f"{k:14s} {cells}")
    print("accept/reject flags", len(flagged), "cases:", ", ".join(flagged))


if __name__ == "__main__":
    main()
