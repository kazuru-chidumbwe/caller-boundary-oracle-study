"""Copies of the same project as one unit (its input and output name repositories and are not published).
Two sampled repositories join one unit when a matched file of each ends in the same last three path components
(the whole path when shorter). Copies of one project at different versions differ in blob but keep their layout.
Prints the multi-member units with their path endings, and the rates per unit (a unit reads if any member reads,
and if all do).
Usage: python -I units.py <run_dir> <channel> [labels_file]"""
import collections
import json
import sys

base, cid = sys.argv[1:3]
labels = json.load(open(sys.argv[3] if len(sys.argv) > 3 else f"{base}/{cid}-labels.json", encoding="utf-8"))
tail = lambda p: "/".join(p.split("/")[-3:])
parent = {r: r for r in labels}


def find(x):
    while parent[x] != x:
        parent[x] = parent[parent[x]]
        x = parent[x]
    return x


owner = {}
for r, v in labels.items():
    for f in v["files"]:
        k = tail(f["path"])
        if k in owner:
            parent[find(r)] = find(owner[k])
        else:
            owner[k] = r
units = collections.defaultdict(list)
for r in labels:
    units[find(r)].append(r)
multi = sorted((u for u in units.values() if len(u) > 1), key=len, reverse=True)
n, k = len(labels), len(units)
print(f"{cid}: sampled {n}, units {k}, multi-member units {len(multi)} holding {sum(map(len, multi))} repositories")
for i, u in enumerate(multi, 1):
    tails = collections.Counter(tail(f["path"]) for r in u for f in labels[r]["files"])
    rf = sorted({labels[r]["r_file"] for r in u}); rr = sorted({labels[r]["r_repo"] for r in u})
    print(f"  U{i:02} size {len(u)} r_file {rf} r_repo {rr} | " + "; ".join(f"{t} x{c}" for t, c in tails.most_common(3)))
for name, agg in (("any member", any), ("all members", all)):
    f = sum(agg(labels[r]["r_file"] for r in u) for u in units.values())
    rr = sum(agg(labels[r]["r_repo"] for r in u) for u in units.values())
    print(f"per unit ({name}): R_file {f}/{k} ({100 * f / k:.1f}%), R_repo {rr}/{k} ({100 * rr / k:.1f}%)")
