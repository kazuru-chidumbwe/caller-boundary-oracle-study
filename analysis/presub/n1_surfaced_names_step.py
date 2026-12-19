"""N1: for every surfaced run of the main eMRTD suites, what the caller's error says.

Classes (first rule that matches):
  panic           the read panicked (passauf; the driver catches it as passauf's own FFI does)
  later_step      the error comes from a step after the faulted one (it names that later step)
  transport       a transport or stream error that names no step
  names_step      the error text names the faulted mechanism (PACE, Chip or Active Authentication)
  own_call        the error is thrown by the call the caller made for that step alone (dmrtd), and the text
                  gives only the status word or a parse failure
  sw_whole_read   the text gives only the status word, from the one call that reads the whole document
                  (NFCPassportReader startReading), so the caller cannot tell which step failed
The caller's error is the field the driver sets returned_error from (docs/DRIVERS.md at 40c96b7): gmrtd
read_document_err, else guard_err (guard arm); every other library read_err.
Sensitivity: relabel surfaced runs outside names_step and own_call as a fourth outcome and recompute the
pairwise agreement of analyze.py over cells both arms scored.
Usage: python -I n1_surfaced_names_step.py STUDY_REPO LOG_DIR... IOS_RUN_DIR"""
import itertools, re, sys
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(sys.argv[1]) / "analysis"))
from analyze import load_runs, arm, LABEL, ORDER, SCORED, cohen_kappa  # noqa: E402

GMRTD_STEP = {"PACE": ("[performPace]", "[DoPACE]"), "CA": ("[DoChipAuth]",), "AA": ("[DoActiveAuth]",)}


def caller_error(r):
    if r["library"] == "gmrtd":
        return r.get("read_document_err") or r.get("guard_err") or ""
    return r.get("read_err") or ""


def classify(r):
    e, lib, mech = caller_error(r), r["library"], r["mechanism"]
    if e.startswith("panic"):
        return "panic"
    if lib == "gmrtd":
        if any(t in e for t in GMRTD_STEP[mech]):
            return "names_step"
        if "[selectMrtdApplication]" in e:
            return "later_step"
    if lib == "jmrtd":
        prefix = e.split(":", 1)[0]
        return "names_step" if prefix == mech else "later_step"
    if lib == "emrtd-dotnet" and e.startswith(("IOException", "EndOfStreamException")):
        return "transport"
    if lib == "nfcpassportreader":
        if e.startswith("io("):
            return "transport"
        if e.startswith("ResponseError("):
            return "sw_whole_read"
    if lib == "dmrtd":
        if mech == "PACE" and e.startswith("PACEError"):
            return "names_step"
        if e.startswith(("PassportError", "ArgumentError")):
            return "own_call"
    return "UNCLASSIFIED"


runs = load_runs([Path(p) for p in sys.argv[2:]])
single = [r for r in runs if r["_suite"] != "independent-repeat"]
scored = [r for r in single if r["outcome"] in SCORED]
surf = [r for r in single if r["outcome"] == "surfaced"]
print(f"single runs {len(single)}, scored {len(scored)}, surfaced {len(surf)}")
cls = {id(r): classify(r) for r in surf}
CLASSES = ["names_step", "own_call", "later_step", "transport", "panic", "sw_whole_read", "UNCLASSIFIED"]
tab = defaultdict(Counter)
for r in surf:
    tab[(arm(r), r["mechanism"])][cls[id(r)]] += 1
print("\n| arm | mechanism | surfaced | " + " | ".join(CLASSES) + " |")
print("| --- | --- | ---: |" + " ---: |" * len(CLASSES))
tot = Counter()
for (a, m), c in sorted(tab.items(), key=lambda kv: (ORDER.get(kv[0][0], 99), kv[0][1])):
    tot.update(c)
    print(f"| {LABEL.get(a, '/'.join(a))} | {m} | {sum(c.values())} | " + " | ".join(str(c[k]) for k in CLASSES) + " |")
print(f"| all | | {sum(tot.values())} | " + " | ".join(str(tot[k]) for k in CLASSES) + " |")

print("\nNot names_step or own_call, by arm and test case:")
for r in sorted(surf, key=lambda r: (ORDER.get(arm(r), 99), r["test_case"])):
    if cls[id(r)] not in ("names_step", "own_call"):
        print(f"  {cls[id(r)]:13} {LABEL.get(arm(r), '/'.join(arm(r)))} | {r['test_case']} | {caller_error(r)[:110]}")


def agreement(label):
    by_cell = defaultdict(dict)
    for r in scored:
        by_cell[r["test_case"]][arm(r)] = label(r)
    arms = sorted({a for c in by_cell.values() for a in c}, key=lambda a: ORDER.get(a, 99))
    out = {}
    for a, b in itertools.combinations(arms, 2):
        shared = [c for c in by_cell.values() if a in c and b in c]
        if shared:
            xa, xb = [c[a] for c in shared], [c[b] for c in shared]
            out[(a, b)] = (len(shared), sum(x == y for x, y in zip(xa, xb)), cohen_kappa(xa, xb))
    return out


base = agreement(lambda r: r["outcome"])
strict = agreement(lambda r: "surfaced_unattributed" if r["outcome"] == "surfaced"
                   and cls[id(r)] not in ("names_step", "own_call") else r["outcome"])
changed = [(k, base[k], strict[k]) for k in base if base[k][1] != strict[k][1]]
print(f"\nPairwise agreement: {len(base)} arm pairs; {len(changed)} change when unattributed surfaced runs are a fourth outcome")
for (a, b), x, y in changed:
    print(f"  {LABEL.get(a)} vs {LABEL.get(b)}: shared {x[0]}, same {x[1]} -> {y[1]}, kappa {x[2]:.2f} -> {y[2]:.2f}")
