# HushProbe 1.0.1 eMRTD run of record

Every eMRTD suite at HushProbe 1.0.1 (harness commit `40c96b7`), run once on Testbed A (Debian 13, kernel 6.12) on 13 December 2026, from 09:26:49Z to 10:35:43Z, with a clean work tree before and after. Every eMRTD number of the paper comes from this run and from the iOS run of NFCPassportReader at the same commit (CI run 49092439102, `../ios-49092439102/`). The per-run records are in `runs-record.tar.zst` of the archived record; `run/SHA256SUMS` lists every file of the run folder.

| Path | Content |
| --- | --- |
| `run/v101c-run.sh` | The run script: each suite through `scripts/run_suite.sh` and the verifier, the three crosscheck suites through `hushprobe crosscheck`, the passauf build check and the clean-tree check |
| `run/progress.log` | Start and end of each suite, the crosscheck results, the passauf build check and the tree state after the run |
| `run/<suite>.log`, `run/<suite>.crosscheck` | Output of each suite and of each crosscheck |
| `run/logs/suite-<suite>-<UTC>/summary.md` | The summary each suite wrote beside its records |
| `run/HARNESS-COMMIT`, `run/HARNESS-STATUS` | The commit checked out, and `git status --porcelain` before the run (empty) |
| `predictions/` | The predicted outcome of every entry, written before any run at 1.0.1, and the comparison with the run (ledger A9 and A10) |
| `analysis/` | The tables of Section 5 (`analysis/analyze.py` over this run and the iOS run), the numbers the paper quotes from them, and the rescoring of passauf 0.2.0 against its held-out expectations |

## Predictions and comparison

`predictions/predictions.csv` holds the prediction for each of the 2,049 entries of the 14 suites: the suite's expected outcome at HushProbe `9eb5ab4`, with the outcome each entry had at the earlier harness `80c02f9` and the 1.0.1 change that can reach it. `predictions-addendum.csv` replaces 5 rows for `9d4ecb1`, which adds the emrtd-dotnet resend on 6Cxx; no entry was predicted to change at `40c96b7`. `comparison.csv` compares every entry with the run: 2,049 of 2,049 match. It has 2,048 rows because the two passauf 0.2.1 PACE positive controls (one single run and one of 100 runs) share a scenario id, so their 101 runs are compared in one row. The iOS files do the same for NFCPassportReader (87 entries): `predictions-ios-addendum-40c96b7.csv` replaces 13 rows: the 4 of `predictions-ios-addendum.csv`, and 9 Chip Authentication cells on the harness chip that the after-fault rule of ledger section B makes not applicable, and `compare_ios.py` writes `comparison-ios.csv` from the records in `../ios-49092439102/ios-runs`: 87 of 87 match.

```
python -I predictions/compare_ios.py ../ios-49092439102/ios-runs predictions/predictions-ios.csv predictions/predictions-ios-addendum-40c96b7.csv predictions/comparison-ios.csv
```

## Analysis

```
python -I ../../analysis/analyze.py <logs>/suite-pace-2* <logs>/suite-ca-aa-* <logs>/suite-controls-* <logs>/suite-independent-2* <logs>/suite-independent-repeat-* <logs>/suite-independent-ca-* ../ios-49092439102/ios-runs --out analysis
python -I analysis/v101_numbers.py analysis > analysis/NUMBERS.txt
python -I analysis/passauf_heldout_v101.py <logs> analysis/passauf-expectations.json > analysis/PASSAUF-HELDOUT.txt
```

`<logs>` is `v101c-run/logs` of `runs-record.tar.zst`. The first command reads 1,957 runs (1,257 single-run entries and 700 repeat runs) and writes the tables in `analysis/`. `passauf-expectations.json` holds the passauf entries of the suites at the commits that fixed them before passauf's first run (`af4a92d`, and `8bb47e7` for General Authenticate steps 2 to 4), as ledger A6 and A7 record.
