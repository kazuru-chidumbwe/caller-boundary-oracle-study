# Source of the eMRTD analysis in this folder

`RESULTS.md`, `agreement.csv`, `behaviour.csv`, `crosscheck.csv`, `repeat.csv` and `sw-dependence.csv` are the output
of `analysis/analyze.py` (sha256 prefix ffdc82dabe35f3d1) on the run of record (`lab/v101/`):

- the eMRTD suite logs `suite-{pace,ca-aa,controls,independent,independent-repeat,independent-ca}-20261213T*Z`, run at
  HushProbe 1.0.1 (harness commit 40c96b7) on Testbed A (Debian 13), every manifest verified;
- the NFCPassportReader suite in the iOS Simulator, GitHub Actions run 49092439102 at harness commit 40c96b7
  (`lab/ios-49092439102/`).

They are the same files as `lab/v101/analysis/`. Totals: 1,957 runs read (1,257 single runs, 700 repeat runs);
1,174 single runs scored (549 surfaced, 511 status-only, 114 silent) and 83 not applicable; 366 of 370 paired cells
agree across the two chips, and 351 of 351 where both runs were applicable (PACE 69, Chip Authentication 129, Active
Authentication 153). In each of the other four pairs, the run on one chip is not applicable.

`figure-behaviour.png` (Figure S1 of the supplementary material) is drawn from `behaviour.csv` by `analysis/figure_behaviour.py`.

The subfolders (`t13`, `u1` to `u7b`) and `VERSION-SWEEP.md` hold the results of the single-purpose runs named in
their own files.
