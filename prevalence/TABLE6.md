# Table 6 of the paper: scored rates, predictions and the copy check

Search dates: 12 December 2026 (C1 to C5) and 13 December 2026 (C6, C7). Found: repositories in the collected hits
after the exclusions of `DESIGN.md`. Scored: sampled repositories that select the setting on a client or verifier
path. Rates in per cent with Wilson 95% intervals (z = 1.96).

| Channel | Library | Found | Sampled | Scored | R_file | R_repo |
| --- | --- | ---: | ---: | ---: | --- | --- |
| C1 | gmrtd | 0 | 0 | 0 | n/a | n/a |
| C2 | NFCPassportReader | 54 | 54 | 54 | 16, 29.6 [19.1, 42.8] | 19, 35.2 [23.8, 48.5] |
| C3 | go-webauthn | 1,599 | 200 | 200 | 65, 32.5 [26.4, 39.3] | 79, 39.5 [33.0, 46.4] |
| C4 | Node.js tls | 1,115 | 200 | 182 | 4, 2.2 [0.9, 5.5] | 6, 3.3 [1.5, 7.0] |
| C4, socket reachable | Node.js tls | | | 43 | 4, 9.3 [3.7, 21.6] | 4, 9.3 [3.7, 21.6] |
| C5 | OpenSSL | 2,725 | 200 | 145 | 60, 41.4 [33.7, 49.5] | 86, 59.3 [51.2, 67.0] |
| C6 | Mbed TLS | 426 | 200 | 200 | 122, 61.0 [54.1, 67.5] | 137, 68.5 [61.8, 74.5] |
| C7 | GnuTLS | 600 | 200 | 200 | 142, 71.0 [64.4, 76.8] | 152, 76.0 [69.6, 81.4] |

C1 to C3 were enumerated. For C4 to C7, each query that reported more than 1,000 hits was split by file size, and
one random page of 100 hits was drawn from each size range that still reported more than 1,000 (`search_log` in
`aggregates/`). C4: of the 200 sampled, 18 are filter errors (7 matches only in comments; 11 copies of other
projects, matches in strings and browser code); of the 182, 139 pass the setting to a library that returns no socket
(wrapped) and 43 can reach it. C5: 145 of the 200 sampled are client code or shared client and server code. The
`aggregates/` files give the rates of C4 and C5 as collected, before these steps.

## Predictions (written before any data were collected)

| Id | Prediction | Result | Outcome |
| --- | --- | --- | --- |
| P1 | C4 R_file below 10% | 2.2% | held |
| P2 | C5 R_file below 25% | 41.4% | not held |
| P3 | C6 R_file above 50% | 61.0% | held |
| P4 | C7 R_repo below 50% | 76.0% | not held |
| P5 | C3 R_repo below 25% | 39.5% | not held |
| P6 | C1 R_repo below 50% | no caller outside the library and the harness | not testable |
| P7 | C2 R_repo below 50% | 35.2% | held |
| P8 | R_repo below 50% in every channel except C6 | C5 59.3%, C7 76.0% | not held |

## Copies of one project as one unit (`units.py`; a unit reads if any member reads)

| Channel | Units | R_file | R_repo |
| --- | ---: | --- | --- |
| C2 | 51 | 29.4 | 35.3 |
| C3 | 134 | 38.1 | 48.5 |
| C4 | 161 | 2.5 | 3.7 |
| C5 | 108 | 41.7 | 59.3 |
| C6 | 127 | 60.6 | 66.1 |
| C7 | 101 | 63.4 | 70.3 |

The largest change is C3 R_repo, 39.5 to 48.5. No prediction changes its outcome.

## Audits

Ten sampled repositories per channel were read by hand at the matched lines and the call site. C2, C3, C4, C6 and
C7: no label wrong. C5: the filter was wrong in 5 of 10 before the client rule of `DESIGN.md` (changes, item 3).
