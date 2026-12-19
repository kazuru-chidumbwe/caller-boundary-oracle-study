"""Figures 4 and 5 from the final runs with the iOS run (h3-ios-ca-analysis/behaviour.csv), drawn with the harness's
own figure code.

Figure 4: analysis/figure_behaviour.py --csv <behaviour.csv>.
Figure 5: figures_paper.outcome_mix with ROOT pointed at a scratch tree holding behaviour.csv and the passauf
held-out results the function also reads.
usage: python make_figs_h3.py <harness repo> <paper figures dir>
"""
import importlib.util, shutil, subprocess, sys, tempfile
from pathlib import Path

H = Path(sys.argv[1]).resolve()
FIG = Path(sys.argv[2]).resolve()
BEH = Path(__file__).resolve().parent / "h3-ios-ca-analysis" / "behaviour.csv"

subprocess.run([sys.executable, str(H / "analysis/figure_behaviour.py"), "--csv", str(BEH),
                "--out", str(FIG / "figure-4-behaviour.png")], check=True)

with tempfile.TemporaryDirectory() as td:
    T = Path(td)
    (T / "analysis/out").mkdir(parents=True)
    shutil.copy(BEH, T / "analysis/out/behaviour.csv")
    src = H / "passauf/heldout/run-f1553f2"
    shutil.copytree(src, T / "passauf/heldout/run-f1553f2")
    spec = importlib.util.spec_from_file_location("figures_paper", H / "analysis/figures_paper.py")
    fp = importlib.util.module_from_spec(spec); spec.loader.exec_module(fp)
    fp.ROOT = T
    out = T / "out"; out.mkdir()
    fp.outcome_mix(out)
    shutil.copy(out / "fig-outcome-mix.png", FIG / "figure-5-outcome-mix.png")
print("figures 4 and 5 written to", FIG)
