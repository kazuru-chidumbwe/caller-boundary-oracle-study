<!-- artifact_version=1 suite=ios-nfcpr3 commit=d96600d1b8d833fa1f131264dc95cba906ac4c93 -->
| cell | library | variant | N | silent | status-only | surfaced | n/a | invalid | classes | ≥95% |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| CELL-AA-nfcpassportreader-default | nfcpassportreader | default | 13 | 0 | 0 | 13 | 0 | 0 | 1 | yes |
| CELL-CTRL-bac-only-nfcpassportreader-default | nfcpassportreader | default | 1 | 0 | 0 | 0 | 1 | 0 | 1 | n/a |
| CELL-VSC-AA-nfcpassportreader-default | nfcpassportreader | default | 13 | 0 | 0 | 13 | 0 | 0 | 1 | yes |
| CELL-VSC-pace-success-nfcpassportreader-default | nfcpassportreader | default | 1 | 0 | 0 | 0 | 1 | 0 | 1 | n/a |

Canonical manifest: `artifact-manifest.json` · commit `d96600d1b8d833fa1f131264dc95cba906ac4c93`

In-process simulators are deterministic (no RNG, no concurrency). Each profile is therefore run at N=1; multi-profile cells (e.g. the 50-profile AC-01 sweep) establish consistency across profiles, not repeated identical trials. The ≥95% finding threshold applies only to multi-profile cells (n ≥ 2); single-profile cells are reported with the threshold marked not applicable.
