# TLS arm: run of record

Run `tls/run-875d0a0/` at harness `875d0a0` (clean tree), Testbed A, 21 November 2026 07:44 to 07:47 UTC, two passes of 23 arms by 19 cases (874 runs). Oracle `classifier/observability.py` SHA-256 `e29e03ec...1a1bb9`, the value frozen at `f9f253d`. Expectations `tls/expectations.json` committed before any fault run (only the positive-control pilot ran before them).

## Against the predictions

872 of 874 runs as predicted, 0 invalid runs, and the two passes agree on every pair.

The one pair that differs, in both passes, is `go-default | T-KU`: predicted silent, observed surfaced (`x509: invalid signature: parent certificate cannot sign this kind of certificate`). The prediction relied on the comment in `crypto/x509/verify.go` (line 479) that key usage is ignored. That comment applies to the chain-property checks; path building calls `Certificate.CheckSignatureFrom`, which rejects a parent whose KeyUsage is present and lacks certSign (`crypto/x509/x509.go` 939-940, Go 1.26.5). This is a prediction error, not library behaviour the source does not state. The expectation stays as committed.

## Outcomes per arm (17 faults, pass 1)

| Arm | Surfaced | Status-only | Silent | Not applicable | Silent faults |
| --- | ---: | ---: | ---: | ---: | --- |
| openssl-strict | 15 | 0 | 1 | 1 | T-CN |
| openssl-nohost | 13 | 0 | 3 | 1 | T-HOST, T-WILD, T-CN |
| openssl-none | 1 | 14 | 1 | 1 | T-CN |
| gnutls-strict | 15 | 0 | 2 | 0 | T-EKU, T-CN |
| gnutls-manual | 1 | 14 | 2 | 0 | T-EKU, T-CN |
| mbedtls362-required | 15 | 0 | 1 | 1 | T-CN |
| mbedtls362-nohost | 13 | 0 | 3 | 1 | T-HOST, T-WILD, T-CN |
| mbedtls362-optional | 3 | 12 | 1 | 1 | T-CN |
| mbedtls368-required | 15 | 0 | 1 | 1 | T-CN |
| mbedtls368-nohost | 16 | 0 | 0 | 1 | none (every certificate refused, controls included) |
| mbedtls368-optional | 3 | 12 | 1 | 1 | T-CN |
| go-default | 16 | 0 | 1 | 0 | T-REV |
| go-skipverify | 1 | 0 | 16 | 0 | all but T-CV |
| jsse-https | 15 | 0 | 2 | 0 | T-CN, T-REV |
| jsse-socket | 13 | 0 | 4 | 0 | T-HOST, T-WILD, T-CN, T-REV |
| rustls-default | 15 | 0 | 2 | 0 | T-KU, T-REV |
| node-default | 15 | 0 | 1 | 1 | T-CN |
| node-permissive | 1 | 14 | 1 | 1 | T-CN |
| python-default | 15 | 0 | 1 | 1 | T-CN |
| python-nohost | 13 | 0 | 3 | 1 | T-HOST, T-WILD, T-CN |
| python-none | 1 | 0 | 15 | 1 | all but T-CV |
| dotnet-default | 15 | 0 | 2 | 0 | T-CN, T-REV |
| dotnet-callback | 1 | 14 | 2 | 0 | T-CN, T-REV |

Totals over the 391 fault pairs: 231 surfaced, 80 status-only, 66 silent, 14 not applicable (T-REV in the 14 arms of OpenSSL, Mbed TLS, Node.js and Python, whose clients send no status_request, so no staple is delivered). Positive controls: 44 of 46 accepted; the two refused are `mbedtls368-nohost`, as predicted.

## Baselines on the same runs (`BASELINES.json`, pass 1, 377 fired fault pairs)

| Reading | Surfaced (231) | Status-only (80) | Silent (66) |
| --- | --- | --- | --- |
| Any error | 231 reported | 0 reported | 0 reported |
| Accept or reject | 231 reported | 0 reported | 0 reported |
| Error-code specification | 231 reported | 80 reported | 0 reported |

The accept or reject comparison flags 16 of the 17 faults as cases on which the arms disagree (all but T-CV, which every arm refuses), but within a flagged case it cannot tell an arm that kept the failure in a status field from one that dropped it.
