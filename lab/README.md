# Checks behind single numbers of the paper

One folder per check. Each ran on Testbed A (Debian 13, kernel 6.12) with the harness commit given, except the iOS runs, which ran in GitHub Actions on macOS. The full run records of each are in `runs-checks.tar.zst` or `runs-record.tar.zst` of the archived record; the folders here hold the summaries, scripts and per-run results that the paper cites.

| Folder | What it checks | Harness | Paper |
| --- | --- | --- | --- |
| `v101/` | The run of record: every eMRTD suite at HushProbe 1.0.1, its predictions and their comparison (2,049 of 2,049 entries as predicted), and the tables of Section 5 from it with the iOS run | `40c96b7` | 4.7, 5.2, 5.3, Tables 4 and A.1, Figure 2 |
| `ios-49092439102/` | NFCPassportReader 2.3.3 on iOS at HushProbe 1.0.1 (CI run 49092439102): per-run records, 87 of 87 entries as predicted | `40c96b7` | 5.2, Table 4 |
| `superseded/h3/` | Every eMRTD suite at commit `80c02f9` (pace, ca-aa, controls, independent, independent-repeat, u6-jmrtd, u7-bac, u7b-bac, passauf 0.2.1, PACE steps 2 to 4, Chip Authentication on the independent chip), then the WebAuthn held-out run; logs per suite | `80c02f9` | Earlier evaluation, superseded by `v101/` |
| `ios-43924982064/` | NFCPassportReader 2.3.3, 3.0.0 and 3.0.1 on iOS (CI run 43924982064): test logs and per-run records | `d96600d` | 5.3 (D3) |
| `superseded/final-analysis/` | Analysis of the `h3/` runs with the iOS run 43924982064 (`h3-ios-analysis/`: behaviour, agreement, cross-check and repeat tables; `h3-ios-ca-analysis/` with the Chip Authentication runs) and the scripts that draw the behaviour figure from them | `80c02f9` | Earlier evaluation, superseded by `v101/` |
| `a59b/` | PACE failure kinds at General Authenticate steps 2 to 4 on the independent chip, every PACE arm (ledger A7) | `8bb47e7` | Ledger A7; rerun in `v101/` |
| `a59c/` | The same steps for passauf 0.2.1, 41 of 41 as predicted | `2a4b71a` | Ledger A7 |
| `a59ca/` | Chip Authentication on the independent chip, 130 of 130 as predicted (ledger A8) | `80c02f9` | Ledger A8; rerun in `v101/` |
| `aa-verify/` | JMRTD arm whose caller verifies the Active Authentication signature against DG15, on 0.8.9 and 0.8.10: 168 of 168 runs as expected. `harness-b6ba984/` holds the driver, suite and runner, which are not part of any HushProbe release | `b6ba984` | 5.3, 6.1 |
| `jmrtd0810/` | Every JMRTD entry on 0.8.9 and on 0.8.10 with the same driver: 33 of 197 entries change, all as predicted; per-run records of both releases in `0.8.9/` and `0.8.10/` | `6db4bbe` | 5.1, 5.3 (D2, D10) |
| `n10b/` | NFCPassportReader commit replays (35a2e4f, 4541285, 9e02fab and their parents) in the iOS Simulator: predictions, suites, the harness changes as patches on `40c96b7`, and the result (`RESULT.md`) | `40c96b7` + patches | 5.1 |
| `n10b-50477191620/`, `n10b-50479291954/`, `n10b-50497777170/` | Per-run records, chip and broker logs of the three replay runs (CI runs 50477191620, 50479291954 and 50497777170); their Xcode test logs are in `runs-n10b.tar.zst` of the archived record | `7c748dd`, `c3d23ea`, `f7e0a0a` | 5.1 |
| `r1/` | gmrtd 1.9.1 against the expectations for the authentication opt-in: 192 of 192 as predicted | `93dd3a2` | 5.3 (D1) |
| `l2/` | gmrtd fixes of 1.4.0 measured on 1.9.1 (D4, D5), 168 of 168 as predicted; `t63/` is the deterministic check of D5 | `30bb4a5` | 5.3 (D4, D5) |
| `superseded/l2-INVALID-guard-check/` | First run of the same check, archived as invalid because one expectation was encoded wrongly (`WHY.txt`) | `9816be8` | Table S1 |
| `r3/` | gmrtd 1.10.0, which carries the fix for D11 | `4be62ac` | 5.3 (D11) |
| `l3/` | emrtd-dotnet at its newest commit `bdfddd0` behaves as the pinned commit: every suite verifies, 148 of 148 records name the commit | `9816be8` | 5.3 |
| `t64/` | dmrtd elliptic-curve coordinates encoded with the library's own encoder, current master against pull request #53 (D6) | n/a | 5.3 (D6) |
| `l1/` | The newest WebAuthn releases, predicted from each release's source diff: 186 of 186 pairs as predicted | `9816be8` | 5.4 |
| `superseded/a58/` | WebAuthn reachability probe, placement v2 (ledger change 9); the fido2-net-lib build failed, so this run is invalid for that arm | `45f30aa` | 4.6, Table S1 |
| `a58b/` | The same probe rerun with every arm built | `1723d3b` | 4.6 |
| `mutation-v101/` | Logs of the eMRTD mutation run that `mutation/out/` scores (main and secure-messaging sides, reachability probe) | `40c96b7` | 5.1 |
| `full-comparison/` | Two further baselines on the same mutation records: a full comparison of what the library returns, and the same comparing only which fields are set | `40c96b7` (records) | 5.1, Table 3 |
| `change-reading/` | Code reading of every distinct failure-reporting change the mutation analysis found | `40c96b7` (records) | 4.6, 5.1, Table S1 |
| `m0487-pace/` | Mutant M1-0487-O2 at gmrtd v1.1.3 and v1.3.2, whose site every step passes through, run with the PACE suite as well: 24 pairs move from surfaced to status-only, seen by the any-error check and the accept-or-reject comparison and missed by the conformance verdict | `40c96b7` | 5.1 |

## change-reading: are the changes failure-reporting changes?

`dump_changes.py` reuses the pairing of `mutation/per_arm.py` and `mutation/score.py` unchanged and reads the mutation run records. It reproduces `mutation/out/PER-ARM.md` first: 2,229 (mutant, arm) pairs scored, 95 pairs whose outcome changed on a delivered run, 45 distinct changes after deduplication by site, operator and caller choice. `changes.json` lists each change with its mutants, edits, transitions, an example observation and log tail, and the oracles that changed on control runs of the same pairs. The code around each site, at the version each mutant was built from, is in `sites-code.txt`.

| Class | Changes | Pairs | Rows of `changes.json` |
| --- | ---: | ---: | --- |
| A. Failure-reporting change; the mutant changes no control run | 22 | 63 | 1-14, 17, 18, 21, 22, 25, 26, 29, 30, 38-43 |
| B. Failure-reporting change on delivered runs; the same mutant also changes a control run | 15 | 27 | 15, 16, 19, 20, 23, 24, 27, 28, 31, 32, 35-37, 44, 45 |
| C. Not a failure-reporting change: the call returns an error on every run | 2 | 5 | 33, 34 |

Rows 33 and 34 negate the final error check of gmrtd's `ReadDocument`, so every read returns an error, with or without a failure. They are breakage, not reporting, and the paper excludes them: 90 pairs remain. In gmrtd, a change at Chip or Active Authentication counts once for the default and the BAC-fallback caller choices, because the fallback setting is read only during PACE: `reading.json` lists rows 1, 4, 7, 10, 38 and 41 under `merge` with the default row of the same site and operator, which has the same transitions, detecting oracles and control result. The class column counts changes after this merge. Of the 45 changes, removing the 2 of class C leaves 43, and the six merges leave 37. Of the 37, the any-error check and the accept-or-reject comparison detect 30 each, and the conformance verdict 15 (`COUNTS.txt`).

## full-comparison: full comparison baselines

`full_diff.py` adds two oracles to `mutation/per_arm.py`. **full** flags a run when anything the caller receives differs from the unmutated run (gmrtd: the `ReadDocument` error, the guard error and the session fields; JMRTD: the exception the read throws; emrtd-dotnet and dmrtd: the access control used and the error). **full_presence** compares the same fields, but only whether each is set. Both detect every distinct change. On delivered runs, full flags 261 pairs and full_presence 158. Of those flags, the 90 failure-reporting pairs and the 5 pairs of rows 33 and 34 above are changes in outcome; the rest are changes in error text or in a further field while the outcome stays the same. `RUN.txt` breaks the flags down by kind of change.
