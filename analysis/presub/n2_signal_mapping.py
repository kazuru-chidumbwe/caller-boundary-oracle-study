"""N2: per library, the field the status signal is read from, one status-only example, and every control run in
which the signal is set although no failure was injected (the counterexamples to reading the field as "the step
failed"). Mapping as in study analysis/STATUS-SIGNAL-MAPPING.md and docs/DRIVERS.md at 40c96b7.
Usage: python -I n2_signal_mapping.py STUDY_REPO LOG_DIR... IOS_RUN_DIR"""
import sys
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(sys.argv[1]) / "analysis"))
from analyze import load_runs  # noqa: E402
FIELDS = {"gmrtd": ("pace_err", "chip_auth_err", "active_auth_err"), "emrtd-dotnet": ("access_control",),
          "passauf": ("access_control",), "nfcpassportreader": ("pace_status", "chip_authentication_status",
          "active_authentication_passed"), "jmrtd": (), "dmrtd": ()}
KIND = {"gmrtd": "explicit: names the step and the error", "nfcpassportreader": "explicit: a status per step",
        "emrtd-dotnet": "inferred from the access control", "passauf": "inferred from the access control",
        "jmrtd": "none (always false)", "dmrtd": "none (always false)"}
runs = [r for r in load_runs([Path(p) for p in sys.argv[2:]]) if r["_suite"] != "independent-repeat"]
ex, ctrl, n = {}, defaultdict(list), Counter()
for r in runs:
    lib, o = r["library"], r["observation"]
    n[(lib, "status_signal")] += o["status_signal"]; n[(lib, "status_only")] += r["outcome"] == "status_only"
    if r["outcome"] == "status_only" and lib not in ex:
        ex[lib] = (r["test_case"], r["variant"], {f: str(r.get(f))[:90] for f in FIELDS[lib]})
    if r["test_case"].startswith(("CTRL-", "VSC-pace-success")) and o["status_signal"]:
        ctrl[lib].append((r["test_case"], r["variant"], {f: str(r.get(f))[:90] for f in FIELDS[lib]}))
for lib in FIELDS:
    print(f"## {lib}: {KIND[lib]}; runs with the signal set {n[(lib, 'status_signal')]}, status-only {n[(lib, 'status_only')]}")
    print(f"   example: {ex.get(lib, 'none')}")
    print(f"   controls with the signal set ({len(ctrl[lib])}):")
    for c in sorted(set((t, v, str(f)) for t, v, f in ctrl[lib])):
        print(f"     {c[0]} [{c[1]}] {c[2]}")
