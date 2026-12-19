# NFCPassportReader commit replays (Section 5.1)

Three NFCPassportReader changes that alter failure reporting were replayed with the code of each commit and of its
parent, in the iOS Simulator on GitHub Actions macOS runners, with the harness at HushProbe commit 40c96b7, which HushProbe
1.0.1 contains, plus the changes in `harness-patches/`.

| Change | Parent | Commit | Date | Result |
| --- | --- | --- | --- | --- |
| PACE failure no longer ends the read | c30b19b | 35a2e4f | 2021-03-15 | 25 PACE outcomes surfaced to status-only; any error 25, accept or reject 25, conformance verdict 0 |
| Chip Authentication status records the failure | c526b42 | 4541285 | 2022-06-12 | 13 Chip Authentication outcomes silent to status-only; any error 0, accept or reject 0, conformance verdict 13 |
| The read throws its last error instead of returning nothing | ff771ca | 9e02fab | 2023-03-22 | no change: 55 entries, 34 scored (30 status-only, 4 surfaced), 21 not applicable |

The counts are `analysis/presub/n10b-nfcpr-oracles.txt`, made by `analysis/presub/n10b_nfcpr_oracles.py` from the
records in `lab/n10b-50477191620/`, `lab/n10b-50479291954/` and `lab/n10b-50497777170/`; the Xcode test logs of
the three runs are in `runs-n10b.tar.zst` of the archived record. The first two runs give the same outcome and
statuses on all 166 cells of the 2021 and 2023 rows, the third gives the same on the 56 cells of the 2021 rows, and
every outcome matches the predictions in `PREDICTIONS.md`, committed before any run (harness commit 779786c).

## Runs

| GitHub Actions run | Harness commit | Rows used |
| --- | --- | --- |
| 50476231251 | 09afd00 | not used: the chip broker refused the profile path of the Chip Authentication control, which then had no chip (fixed in 7c748dd) |
| 50477191620 | 7c748dd | c30b19b, 35a2e4f, ff771ca, 9e02fab; the 2022 rows hung (cancelled) |
| 50479291954 | c3d23ea | c30b19b, 35a2e4f, ff771ca, 9e02fab; the 2022 rows crashed |
| 50480037564 | f7e0a0a | none: not started, because of a billing limit on the account |
| 50497777170 | f7e0a0a | c526b42, 4541285; c30b19b and 35a2e4f as a check; the ff771ca job reached no chip (connection refused on every cell), so 9e02fab is not scored from this run |

Run 50497777170 ran in a repository made for it, holding one commit with the tree of f7e0a0a without the phone
relay script, which no replay uses. The repository was removed after the run.

## Harness changes (`harness-patches/`)

Patches 0001 to 0003 on 40c96b7 give harness commit 7c748dd, 0001 to 0005 give c3d23ea, and 0001 to 0006 give
f7e0a0a, the harness of run 50497777170.

- Per-commit patches that make NFCPassportReader's internal properties visible to the test target (`private var` to
  `var`). They touch no failure handling.
- A driver path for the callback API that NFCPassportReader used before commit bab735a, under the Swift flag
  `HUSHPROBE_NFCPR_LEGACY`, with flags for commits that have no Active Authentication challenge.
- The suites and the Chip Authentication control profile under `suites/` and `profiles/`, which the run of record does
  not contain (the control `CTRL-ca-success` is new). The workflow matrix of this branch has no 2.3.3 row.
- For the 2022 rows only: a stand-in for the NFC reader session, because upstream commit 0921281 (2022-06-01) reads
  only while `readerSession` is set, which it never is in the simulator.

## The record for the callback-era rows

The section "Harness change after the third run" of `PREDICTIONS.md` names the run after harness commit f7e0a0a as
the record for the callback-era rows. That run is 50497777170. f7e0a0a delivers the test tag's command completions on
a serial queue instead of at once. In the 2021 code a new command can start before the last one is handled only on the
branch from data group 14 to Chip Authentication, and no c30b19b or 35a2e4f cell starts Chip Authentication: the Chip
Authentication status is `notDone` in 28 of 28 cells. The c30b19b and 35a2e4f records of run 50497777170 equal those
of run 50479291954 on all 56 cells (outcome, the PACE, Chip Authentication and Active Authentication statuses, and the
observation). ff771ca and 9e02fab use the current API and are not affected by f7e0a0a.

35a2e4f also changes the PACE key generation (`EVP_PKEY_CTX_new` in `doStep3KeyExchange`). That code runs only after General
Authenticate step 2, so after every faulted step. It has no effect on the 25 changed outcomes.

## 4541285

The 2022 rows did not complete in the first two runs: first because of the session guard above, then because the
reader recursed on data group 14 when the test tag answered at once: the reader removes data group 14 from its list
only after Chip Authentication has started, and a failure answered at once re-entered the read loop before that
removal. Harness commit f7e0a0a fixes the second. In run 50497777170 all 15 cells of both commits ran. The 13 Chip
Authentication status words move from silent at c526b42 to status-only at 4541285, as predicted, and the two controls
are not applicable at both. In `CTRL-ca-success` Chip Authentication completes with status success at both commits,
so the silent outcomes at c526b42 do not come from a Chip Authentication that never worked.

## Key material

The uploaded chip folders and broker logs were checked for private keys before deposit; none was found.
