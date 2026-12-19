"""Numbers the paper quotes from the eMRTD analysis tables, for one analysis output directory.
Usage: python -I v101_numbers.py <analysis_out_dir> [<baseline_out_dir>]
Prints: single-run outcome totals, crosscheck summary by mechanism, status-word dependence rows, the ten
default-arm agreement pairs (median, zeros), repeat rates, and (with a baseline) every changed table row."""
import csv
import re
import statistics
import sys
from pathlib import Path

d = Path(sys.argv[1])
base = Path(sys.argv[2]) if len(sys.argv) > 2 else None


def rows(p, name):
    return list(csv.DictReader(open(p / name, encoding="utf-8")))


res = (d / "RESULTS.md").read_text(encoding="utf-8")
print(res.splitlines()[2])
tot = {}
for r in rows(d, "behaviour.csv"):
    for part in r["outcomes"].split(", "):
        k, v = part.rsplit(" ", 1)
        tot[k] = tot.get(k, 0) + int(v)
print("behaviour.csv outcome totals (single runs incl. iOS):", tot, "sum", sum(tot.values()))

cc = rows(d, "crosscheck.csv")
same = [r for r in cc if r["same"] == "yes"]
scored = [r for r in cc if r["harness chip"] != "not_applicable" and r["independent chip"] != "not_applicable"]
both_na = [r for r in cc if r["harness chip"] == "not_applicable" and r["independent chip"] == "not_applicable"]
one_na = [r for r in cc if (r["harness chip"] == "not_applicable") != (r["independent chip"] == "not_applicable")]
by_mech = {}
for r in scored:
    by_mech[r["mechanism"]] = by_mech.get(r["mechanism"], 0) + 1
print(f"crosscheck: pairs {len(cc)}, same {len(same)}, scored on both {len(scored)} (same {sum(r['same']=='yes' for r in scored)}), "
      f"by mechanism {by_mech}, n/a on both {len(both_na)}, n/a on one {len(one_na)}")
for r in cc:
    if r["same"] != "yes":
        print("   differs:", dict(r))

sw = rows(d, "sw-dependence.csv")
print(f"sw-dependence rows {len(sw)}")
for r in sw:
    print("  ", " | ".join(r.values()))

DEF = ["gmrtd 1.3.2 default", "JMRTD 0.8.9 propagate", "emrtd-dotnet", "dmrtd", "NFCPassportReader"]
ag = rows(d, "agreement.csv")
pairs = [r for r in ag if r["arm A"] in DEF and r["arm B"] in DEF]
vals = [float(r["agreement"]) for r in pairs]
print(f"default pairs (gmrtd 1.3.2): {len(pairs)}, median {statistics.median(vals):.3f}, zeros {sum(v == 0 for v in vals)}")
for r in pairs:
    print("  ", r["arm A"], "/", r["arm B"], r["shared cells"], r["same outcome"], r["agreement"], r["Cohen's kappa"])
DEF2 = ["gmrtd 1.1.3 default"] + DEF[1:]
vals2 = [float(r["agreement"]) for r in ag if r["arm A"] in DEF2 and r["arm B"] in DEF2]
print(f"default pairs (gmrtd 1.1.3): median {statistics.median(vals2):.3f}, zeros {sum(v == 0 for v in vals2)}")

print("repeat:")
for r in rows(d, "repeat.csv"):
    print("  ", " | ".join(r.values()))

if base:
    for name, key in (("behaviour.csv", 4), ("crosscheck.csv", 4), ("repeat.csv", 1), ("agreement.csv", 2)):
        o = {tuple(list(r.values())[:key]): list(r.values())[key:] for r in rows(base, name)}
        n = {tuple(list(r.values())[:key]): list(r.values())[key:] for r in rows(d, name)}
        ch = [k for k in sorted(set(o) | set(n)) if o.get(k) != n.get(k)]
        print(f"== {name}: {len(ch)} rows differ from baseline")
        if name != "agreement.csv":
            for k in ch:
                print("   ", k, o.get(k), "->", n.get(k))
