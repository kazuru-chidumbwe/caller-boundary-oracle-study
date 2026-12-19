<!-- artifact_version=1 suite=a59b-pace-steps-passauf-v021 commit=2a4b71a2ee0c539aa0f3fceb8f1499e90203c752 -->
| cell | library | variant | N | silent | status-only | surfaced | n/a | invalid | classes | ≥95% |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| CELL-VSC-PACE-passauf-v0.2.1 | passauf | v0.2.1 | 41 | 3 | 29 | 9 | 0 | 0 | 9 | no |

Canonical manifest: `artifact-manifest.json` · commit `2a4b71a2ee0c539aa0f3fceb8f1499e90203c752`

In-process simulators are deterministic (no RNG, no concurrency). Each profile is therefore run at N=1; multi-profile cells (e.g. the 50-profile AC-01 sweep) establish consistency across profiles, not repeated identical trials. The ≥95% finding threshold applies only to multi-profile cells (n ≥ 2); single-profile cells are reported with the threshold marked not applicable.
