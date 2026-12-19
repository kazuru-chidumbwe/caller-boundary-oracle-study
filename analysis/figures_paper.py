#!/usr/bin/env python3
"""Figure 2 of the paper (fig-evolution.png): gmrtd release strip, outcome per mechanism and arm for every
release. Figure 1 comes from figure_pipeline.py (analysis/out/figure-pipeline.png); Figures S1 and S2 of the supplementary material from figure_behaviour.py and figure_t13.py.

Inputs are the committed outputs of the analysis scripts; nothing is re-run here.
Usage: python analysis/figures_paper.py [--out DIR]   (default analysis/out)
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
# Outcome colours as in Figure S1 of the supplementary material (figure_behaviour.py): darker means less of the failure reaches the caller.
COL = {"silent": "#104281", "status_only": "#2a78d6", "surfaced": "#86b6ef",
       "not_applicable": "#bdbdbd", "abort": "#762a83", "no_return": "#40004b"}
LABEL = {"silent": "silent", "status_only": "status-only", "surfaced": "surfaced",
         "not_applicable": "not applicable", "abort": "abort (panic)", "no_return": "no return"}
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8, "axes.spines.top": False,
                     "axes.spines.right": False, "savefig.dpi": 600, "savefig.bbox": "tight"})


def evolution(out: Path) -> None:
    d = json.loads((ROOT / "analysis/out/version-sweep.json").read_text(encoding="utf-8"))
    rels = list(d)
    cols = [("PACE", "default"), ("PACE", "allow-fallback"), ("PACE", "guard"),
            ("CA", "default"), ("CA", "guard"), ("AA", "default"), ("AA", "guard")]
    fig, ax = plt.subplots(figsize=(7.2, 4.4))
    for i, rel in enumerate(rels):
        runs = d[rel]["runs"]
        for j, (mech, arm) in enumerate(cols):
            if not runs:
                ax.add_patch(plt.Rectangle((j, i), 1, 1, facecolor="white", edgecolor="#bdbdbd", hatch="////", linewidth=0.3))
                continue
            c = Counter(v["outcome"] for k, v in runs.items() if k.split("|")[1:] == [mech, arm])
            if not c:
                ax.add_patch(plt.Rectangle((j, i), 1, 1, facecolor="white", edgecolor="#d9d9d9", linewidth=0.3))
                continue
            tot, x = sum(c.values()), j
            for k in ("surfaced", "status_only", "silent", "not_applicable"):
                if c[k]:
                    wdt = c[k] / tot
                    ax.add_patch(plt.Rectangle((x, i), wdt, 1, facecolor=COL[k], edgecolor="white", linewidth=0.3))
                    x += wdt
    ax.set_xlim(0, len(cols))
    ax.set_ylim(len(rels), 0)
    ax.set_xticks([j + 0.5 for j in range(len(cols))],
                  [f"{m}\n{a.replace('allow-fallback', 'opt-in')}" for m, a in cols], fontsize=7)
    ax.xaxis.tick_top()
    ax.set_yticks([i + 0.5 for i in range(len(rels))], rels, fontsize=6.5)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.tick_params(length=0)
    handles = [Patch(color=COL[k]) for k in ("surfaced", "status_only", "silent", "not_applicable")]
    handles.append(Patch(facecolor="white", edgecolor="#969696", linewidth=0.6))
    handles.append(Patch(facecolor="white", edgecolor="#bdbdbd", hatch="////"))
    ax.legend(handles, ["surfaced", "status-only", "silent", "not applicable", "arm not in the release",
                        "does not build with the driver"],
              ncol=6, fontsize=6.5, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.01))
    fig.savefig(out / "fig-evolution.png")
    fig.savefig(out / "fig-evolution.pdf")
    plt.close(fig)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=ROOT / "analysis" / "out")
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    for f in (evolution,):
        f(a.out)
        print("wrote", f.__name__)


if __name__ == "__main__":
    main()
