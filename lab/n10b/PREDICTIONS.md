# N10b: replay of three historical NFCPassportReader changes (predictions, written before any run)

Three upstream commits changed what NFCPassportReader tells its caller after a failure. Each commit and its parent
are built with the unchanged driver of this branch (from HushProbe 40c96b7, the run of record) and run on the
harness chip. The predictions below are the `expect_outcome` values of `n10b/suites/ios-n10b-<commit>.json`, committed
before the workflow runs. A build that fails is reported as such, with its log.

| Pair (parent -> commit) | Date | Change (upstream message) | Cells |
| --- | --- | --- | --- |
| c30b19b -> 35a2e4f | 2021-03-15 | "No longer fails if PACE fails" | 26 PACE status-word cells, 2 controls |
| c526b42 -> 4541285 | 2022-06-12 | "Now sets correct CA Status when CA fails" | 13 CA status-word cells, 2 controls |
| ff771ca -> 9e02fab | 2023-03-22 | "report errors back instead of returning nil" | 26 PACE, 13 CA, 13 AA status-word cells, 3 controls |

Scope: status-word cells of `suites/ios.json` on the harness chip, with the same scenario names and profiles. The
three transport-channel cells per PACE fault point and the independent chip are left out.

`n10b/profiles/CTRL-ca-success.json` is NEW on this branch and is not part of the run of record at 40c96b7:
the harness DG14 profile with `trusted_chain` and no injected failure, so that the chip completes Chip
Authentication (MSE:Set KAT, `simulator/document_chip.go` caSetKAT). Its result is used only as the no-fault Chip
Authentication state of these pairs and is never added to any run-of-record count. The replay's manifests and
this profile live under `n10b/`, outside `suites/` and `profiles/`, so the catalogue and coverage checks of the
run of record do not see them.

## Driver changes on this branch

- `HUSHPROBE_NFCPR_LEGACY`: releases before the async rewrite (bab735a, 2021-07-29) read through `startReading()`
  and report once through `scanCompletedHandler`; the driver sets `tagReader` and waits for that callback (120 s
  guard; a run that does not finish is recorded as a harness error, not scored).
- `HUSHPROBE_NFCPR_NO_SKIP`: 2021 releases have no `skipPACE`/`skipCA`; PACE and Chip Authentication always run.
- `HUSHPROBE_NFCPR_NO_AA_CHALLENGE`: none of the six commits has `aaChallenge`; Active Authentication uses the
  library's random challenge.
- One visibility patch per commit (`drivers/ios/nfcpassportreader-test-visibility-<commit>.patch`): only
  `private var` becomes `var` for the properties the driver sets; no other line changes.

## Pair 1: 35a2e4f (PACE)

Source facts. In both builds the PACE handler stops at the first error at MSE:Set AT or General Authenticate step 1
(`PACEHandler.swift` handleError) and the reader tests success as `sw1 == 0x90 && sw2 == 0x00`
(`TagReader.swift:343`), so every injected status word is an error. The 35a2e4f change to `EVP_PKEY_CTX_new` is in
step 3 key exchange (`PACEHandler.swift:275` at c30b19b), after both fault points. On 6700 to General Authenticate
the reader resends the command with Le 256 (`TagReader.swift:146-150`): a later PACE command after the fault.

| Cells | c30b19b | 35a2e4f | Why |
| --- | --- | --- | --- |
| 25 PACE status words (MSE 13, GA 12) | surfaced | status-only | Before: `invalidateSession` calls `scanCompletedHandler(nil, error)`. After: `PACEStatus = .failed`, select, BAC, read completes |
| PACE GA 6700 | not applicable | not applicable | Resent General Authenticate after the fault |
| CTRL-bac-only, CTRL-pace-proprietary-params | not applicable | not applicable | Controls |

## Pair 2: 4541285 (Chip Authentication)

Source facts. The harness DG14 offers id-CA-ECDH-3DES, so the reader sends MSE:Set KAT (INS 22, 41A6, Le 256,
`TagReader.swift:78`); the chip injects the CA status word on 41A4 and 41A6. On the error the handler tries the
next key; with none left it calls `completedHandler(true)` at c526b42 and `(false)` at 4541285, and the reader sets
`chipAuthenticationStatus = .success` (c526b42) or `success ? .success : .failed` (4541285). The chip keeps the BAC
session keys after a refused CA, so the data-group reads go on. 4541285 also stops protecting Le for MSE with
Le >= 256 (no DO97), which changes the no-fault command; `CTRL-ca-success` shows the no-fault CA state on both sides.

| Cells | c526b42 | 4541285 | Why |
| --- | --- | --- | --- |
| 13 CA status words | silent | status-only | Before: the failure is recorded as success. After: `.failed` |
| CTRL-ca-success | not applicable, CA status success | not applicable, CA status success | No failure injected. If CA does not complete at c526b42, the silent before-value is the old `completedHandler(true)` masking a CA that never worked; that is still a silent report and will be stated |
| CTRL-bac-only | not applicable | not applicable | Control |

## Pair 3: 9e02fab (data-group read)

Source facts. Both commits are after bab735a, so the reader tests failure as `sw1 != 0x90 && sw2 != 0x00`
(`TagReader.swift:271`): a status word with SW2 = 00 counts as success, as in 2.3.3 (#272). 9e02fab changes only
`readDataGroup`: after its retries it throws the last error instead of returning nil.

Prediction: no change between ff771ca and 9e02fab on any cell, unless a data-group read fails after the fault, in
which case the outcome may move from silent or status-only to surfaced; the records show which. Absolute values: the
2.3.3 expectations of `suites/ios.json` for the same cells (PACE MSE: SW2 = 00 not applicable, 6982/6A80/6A88/6FFF
status-only; PACE GA: status-only; CA: SW2 = 00 not applicable, the other four status-only; AA: SW2 = 00
status-only, 6982/6A80/6A88/6FFF surfaced), controls not applicable. The primary prediction is the equality of the
pair; a difference from 2.3.3 on both sides alike is reported as a difference between releases, not as an effect
of 9e02fab.

## Oracles

Each run is scored by the caller-boundary oracle and, from the same records, by any error, accept-or-reject and
ICAO P4 (`mutation/score.py` verdicts). Expected: pair 1 is seen by the caller-boundary oracle and by any error and
accept-or-reject, not by ICAO P4 (surfaced and status-only both indicate the failure); pair 2 is seen by the
caller-boundary oracle and ICAO P4, not by any error or accept-or-reject (no error on either side).

## Harness changes after the first run (19 December 2026; predictions above unchanged)

Run 50476231251 (head 09afd00) gave no scorable result for the Chip Authentication control on four rows and no
result at all on the c526b42 and 4541285 rows. Two harness faults, fixed without touching any prediction:

- The chip broker served only `profiles/`, so `CTRL-ca-success` under `n10b/profiles/` got no chip (7c748dd).
- Upstream 0921281 (2022-06-01, "Fixed issue with continuing scan after read session has been invalidated")
  stops reading data groups when `readerSession` is nil. In the simulator it is always nil, so c526b42 and
  4541285 never called `scanCompletedHandler`. The two patches for those commits add `hushprobeHarnessSession`,
  true while the read is open and set false where the library invalidates its session, and the two guards test
  `readerSession != nil || hushprobeHarnessSession`. The driver sets it under `HUSHPROBE_NFCPR_SESSION_GUARD`.
  c30b19b and 35a2e4f predate 0921281 and are unchanged. When the 120 s guard fires, the driver now closes the
  socket, so a stuck read no longer blocks the runs after it.
- The stand-in does not model a session the system invalidates (tag lost, session time limit), which on a
  device reports an unexpected error; that concerns only transport cells, which N10b leaves out.

## Harness change after the third run (19 December 2026; predictions above unchanged)

Run 50479291954 (head c3d23ea) crashed on c526b42: the test tag called each `sendCommand` completion on the
caller's stack, which CoreNFC never does. In the callback era the reader starts Chip Authentication from the DG14
branch and removes DG14 from its list only afterwards (c526b42 `PassportReader.swift`, `removeFirst()` after
`doChipAuthentication`). With a direct completion, a Chip Authentication that fails on its first command finished
before that removal, so the reader read DG14 again and restarted Chip Authentication until the stack overflowed.
Under `HUSHPROBE_NFCPR_LEGACY` the test tag now delivers every completion asynchronously on one serial queue, as
a reader session does. The async-era builds wrap the callback in a continuation and keep the direct call, so
the run of record is unchanged. All four callback-era rows (c30b19b, 35a2e4f, c526b42, 4541285) are rerun with
this ordering and that run is their record; the earlier c30b19b and 35a2e4f results serve as a comparison.
