# Caller-boundary oracles: study materials

[![reproduce](https://github.com/kazuru-chidumbwe/caller-boundary-oracle-study/actions/workflows/reproduce.yml/badge.svg)](https://github.com/kazuru-chidumbwe/caller-boundary-oracle-study/actions/workflows/reproduce.yml)

Materials of the study "Caller-Boundary Oracles: Testing Whether Security Libraries Tell Their Callers About Failures" (S. Kazuru). The harness that ran every experiment is HushProbe, public at https://github.com/kazuru-chidumbwe/hushprobe; the eMRTD results come from its version 1.0.1, archived at https://doi.org/10.5281/zenodo.25132564. This repository holds what is specific to the study: the expected outcomes, the run results, the mutation analysis, the analysis scripts and the checks behind the paper's numbers. It is archived, together with the run archives listed below, at https://doi.org/10.5281/zenodo.24726702.

## Terms

The generated files use the short names of the code; the paper uses the terms on the right.

| In the files | In the paper |
| --- | --- |
| CBO, `cbo` | caller-boundary oracle |
| any error, `any_error` | any-error check (did the call return or throw an error) |
| output differential, `output` | accept-or-reject comparison |
| ICAO P4 verdict, `p4` | conformance verdict (ICAO inspection-system conformity, Doc 9303 and TR Part 4) |
| full, `full_presence` | full comparison of what the library returns (with and without the error text) |
| surfaced, status-only, silent, not applicable | the behaviour classes |
| arm | a library plus a caller choice |
| harness chip, independent chip | the two eMRTD fault peers |

## Layout

| Path | Content |
| --- | --- |
| `PREREGISTRATION-LEDGER.md` | Every set of expected outcomes, the commit that fixed it before its run, and every later change |
| `classifier/` | Fingerprint of the outcome classifier used for every run |
| `suites/`, `profiles/` | Study suites and the profiles that generate them (fault, step and expected outcome per entry) |
| `analysis/` | Analysis scripts, expected outcomes of the release checks, the status-signal mapping per library (`STATUS-SIGNAL-MAPPING.md`), the gmrtd version sweep (`out/VERSION-SWEEP.md`) and their outputs in `analysis/out/`, among them Figures 1 to 4; in `analysis/presub/`, the counts behind Tables S6 and S10 to S13 and the historical changes of Section 5.1, each script with its output |
| `mutation/` | Mutation design, operators, mutants, scoring, per-arm results (`out/PER-ARM.md`), the WebAuthn application (`t62/`) and the real failure-reporting changes (`REAL-FAULTS.md`) |
| `mining/` | Census of the libraries and the list of failure-handling sites the operators target |
| `passauf/heldout/` | Held-out passauf run with its expectations and comparison |
| `webauthn/` | WebAuthn held-out design, development run and held-out run, with its counts (`heldout/counts.py`, `heldout/COUNTS.txt`) |
| `tls/` | TLS arm: expectations from source, run, baselines and the outcomes per arm (`per_arm.py`, `PER-ARM.md`) |
| `examples/t13-consequence/` | The consequence demonstration |
| `prevalence/` | Prevalence of status reading among public callers: design and predictions, queries, code and aggregate results (`TABLE6.md`); per-repository labels are not published |
| `scripts/` | Run scripts of the study suites and release checks |
| `lab/` | The run of record (`lab/v101/`) and the checks behind single numbers of the paper, one folder each (`lab/README.md`) |
| `INFRASTRUCTURE-DEFECTS.md` | Defects found in the chips and drivers, and how each was resolved |
| `UPSTREAM-REPORTS.md` | Every report to the maintainers and its status |

Short folder names such as `t13`, `t62`, `t63`, `a58b` or `u6` are the identifiers the runs were recorded under, and the archived run records use the same names; `lab/README.md` says what each folder checks and which part of the paper it supports.

## Reproduce

```
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
PYTHON=.venv/bin/python sh reproduce.sh                       # from this repository alone
PYTHON=.venv/bin/python sh reproduce.sh --record <dir>/run-of-record-40c96b7 --mutation <dir>
```

`reproduce.sh` reruns the analysis behind each table, count and figure and compares the result with the committed
output: text line for line, figures pixel for pixel. From this repository alone it checks the run files against their
checksums and reruns the iOS predictions, the code reading of Table 3, Table S5 and the TLS totals, the WebAuthn
counts, Table 6, Figure 2 and Figures S1 and S2 of the supplementary material. Table 6 is recomputed from its counts and the published aggregates, because the
per-repository labels are not published (`prevalence/README.md`). `--record` takes the folder that
`runs-record.tar.zst` of the archived record unpacks to and reruns every eMRTD table of Section 5 and the numbers the
paper quotes. `--mutation` takes the folder of `runs-mutation.tar.zst` and reruns Table 3 and the mutation counts. Each form also
reruns the counts in `analysis/presub/` that its inputs allow: from this repository alone, Table S13 and the
historical changes of Section 5.1 and Section S15; with `--record`, Tables S10 to S12; with `--mutation`, Table S6.
The workflow in `.github/workflows/reproduce.yml` runs the first form on every push.

## Archived with this repository (Zenodo record)

| File | Content |
| --- | --- |
| `runs-record.tar.zst` | Run records of every eMRTD suite at HushProbe 1.0.1, harness commit `40c96b7` (`lab/v101/`), and of the NFCPassportReader suites in the iOS Simulator (GitHub Actions run 49092439102, `lab/ios-49092439102/`) |
| `runs-mutation.tar.zst` | Run records of the mutation analysis (eMRTD main and secure-messaging sides, the reachability probe and the WebAuthn application) and of the PACE-suite check of one site (`lab/m0487-pace/`) |
| `runs-domains.tar.zst` | WebAuthn and TLS run folders kept on the test host beside the results in `webauthn/` and `tls/` |
| `runs-checks.tar.zst` | Run records of the release checks and follow-up runs (`lab/README.md`) |
| `runs-n10b.tar.zst` | The Xcode test logs of the NFCPassportReader replay runs, whose per-run records and chip logs are in `lab/n10b-50477191620/`, `lab/n10b-50479291954/` and `lab/n10b-50497777170/` |
| `runs-earlier.tar.zst` | Every earlier, superseded or invalid run, with the reason in its folder name, among them the eMRTD runs at harness commits `80c02f9` (`lab/superseded/h3/`), `9d4ecb1` and `ba87947`, and the mutation run at `40c96b7` before PACE steps 2 and 4 were added. Table S1 of the supplementary material lists the discarded and invalid ones |
| `harness-<commit>.tar.gz` | The harness source at each commit the paper names, with the list of files it holds |

Each run folder holds the per-run JSON records and the run's manifest (harness commit, library pins, tool versions and checksums). The fault peer of the TLS arm generates a throwaway test PKI for each run, so `runs-domains.tar.zst` holds private keys of test certificates only.

Library sources are pinned by commit in the harness and fetched by its bootstrap scripts rather than redistributed. Mutation work trees, which are copies of those sources, are left out of the run archives; `mutation/mutants.jsonl` holds every edit.

## Licence

Code (`*.py`, `*.sh`, `*.java`, `*.dart`) is under the MIT licence (`LICENSE`). Data, results and text are under Creative Commons Attribution 4.0 International (`LICENSES/CC-BY-4.0.txt`). Excerpts of the libraries' own source, in `mutation/mutants.jsonl`, `lab/change-reading/sites-code.txt` and the patches under `analysis/t63/`, remain under the licences of those projects.

## Citation

See `CITATION.cff`.
