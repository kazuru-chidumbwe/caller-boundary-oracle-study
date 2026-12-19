# M1-0487-O2 with the PACE suite

Site M1-0487 is the last error check of gmrtd's `ReadDocument`, which every step passes through. The reduced suite
runs a mutant only for its site's step, here Chip Authentication. Reading every reached mutant that no oracle killed
(`mutation/out/UNDETECTED-ALL-133.md`) showed that its O2 mutant, which drops every error `ReadDocument` returns,
would change what the caller is told about a PACE failure at v1.1.3 and v1.3.2, where gmrtd returns that failure as
an error. This check runs the two mutants with the PACE suite as well.

Run: HushProbe `40c96b7`, Testbed A, 15 December 2026, the mutation runner unchanged. `mutants-m0487-pace.jsonl` holds
the two rows of `mutation/mutants.jsonl` with `"step": "PACE"`. `runs/` holds the reference and mutant results
(`done.json` of each). The predictions were written before the run.

| # | Prediction | Result |
| --- | --- | --- |
| 1 | Both reference sets reproduce | Holds: 69 runs each, identical in 3 runs |
| 2 | Default role: the 12 PACE failure entries per release move from surfaced to status-only | Holds: 24 pairs |
| 3 | Guard role (surfaced) and fallback role (status-only) unchanged | Holds |
| 4 | Otherwise only the proprietary-parameters control differs (any error, accept-or-reject) | Holds |
| 5 | On the 24 pairs: caller-boundary oracle, any error and accept-or-reject 24; conformance verdict 0 | Holds |
| 6 | One new distinct change (site, operator, caller role) | Holds |

The pairs are of the class surfaced to status-only, which the conformance verdict cannot see (Section S6 of the
supplementary material). The counts of Table 3 come from the mutation run of record and do not include this check.
