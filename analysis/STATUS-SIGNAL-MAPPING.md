# What counts as a status signal, per library

The oracle's `status_signal` observation is true when the failure is visible to the caller in a field of what the library returns. Which field that is depends on the library. The mappings of the five development libraries are in the driver code at the snapshot commit `50ef043` (3 October 2026), before any of the evaluation runs they score, and are unchanged since. The passauf mapping was fixed with its driver before the held-out passauf run (ledger A6).

| Library | Field the caller can read | Kind | Where |
| --- | --- | --- | --- |
| gmrtd | The session returned with the document records each step's error (`PaceErr`, `ChipAuthErr`, `ActiveAuthErr`; for access control also `BacErr` where BAC was used, ledger B.8) | Explicit: names the failed step | `internal/gmrtdrun/gmrtdrun.go` (`StatusSignal: session != nil && failed`) |
| NFCPassportReader | `PACEStatus` and `chipAuthenticationStatus` take the value `.failed`; for Active Authentication, `activeAuthenticationPassed` is false while `activeAuthenticationSupported` is true | Explicit for PACE and CA; a result flag for AA | `tools/ios_collect.py` (`step_state`) |
| emrtd-dotnet | The returned document names the access control used; when PACE was offered and the document names BAC, PACE did not complete. The PACE error itself goes only to a log callback | **Indirect**: the caller must infer the failure from the access control | `drivers/dotnet/Program.cs` (`StatusSignal: accessControl is not null && !succeeded`) |
| JMRTD | None: failures are thrown or not reported | n/a | `drivers/jmrtd/.../JmrtdRead.java` (always false) |
| dmrtd | None: failures are thrown | n/a | `drivers/dart/bin/dmrtd_read.dart` (always false) |
| passauf | The returned `DocumentRead.authentication` names the access control used; when PACE was offered and it names BAC, PACE did not complete. The PACE error itself goes only to the library log ("Falling back to BAC.") | **Indirect**: the caller must infer the failure from the access control | `drivers/rust/src/main.rs` (`status_signal = authentication.is_some() && !used_pace`) |

## Sensitivity

Under a strict reading, in which only a field that names the failed step counts, the two indirect mappings change. In the run of record at HushProbe 1.0.1 (`lab/v101/`), the status-only PACE runs of emrtd-dotnet (26 on the harness chip and 12 on the independent chip, 38 runs) and of passauf 0.2.0 (24 and 12, 36 runs) would then be silent, and so would the status-only runs of the suite for General Authenticate steps 2 to 4 (32 of emrtd-dotnet and 29 of passauf 0.2.0). gmrtd and NFCPassportReader name the failed step, so their status-only outcomes remain, and so does the disagreement between the oracles. The mutation study has no failure-reporting change in emrtd-dotnet and does not mutate passauf, so its results do not change.
