# TLS outcomes per arm (17 faults, pass 1; passes agree: True)

| Arm | Surfaced | Status-only | Silent | Not applicable | Silent faults |
| --- | ---: | ---: | ---: | ---: | --- |
| openssl-strict | 15 | 0 | 1 | 1 | T-CN |
| openssl-nohost | 13 | 0 | 3 | 1 | T-CN, T-HOST, T-WILD |
| openssl-none | 1 | 14 | 1 | 1 | T-CN |
| gnutls-strict | 15 | 0 | 2 | 0 | T-CN, T-EKU |
| gnutls-manual | 1 | 14 | 2 | 0 | T-CN, T-EKU |
| mbedtls362-required | 15 | 0 | 1 | 1 | T-CN |
| mbedtls362-nohost | 13 | 0 | 3 | 1 | T-CN, T-HOST, T-WILD |
| mbedtls362-optional | 3 | 12 | 1 | 1 | T-CN |
| mbedtls368-required | 15 | 0 | 1 | 1 | T-CN |
| mbedtls368-nohost | 16 | 0 | 0 | 1 | none |
| mbedtls368-optional | 3 | 12 | 1 | 1 | T-CN |
| go-default | 16 | 0 | 1 | 0 | T-REV |
| go-skipverify | 1 | 0 | 16 | 0 | T-CAFALSE, T-CN, T-CRIT, T-EKU, T-EXP, T-HOST, T-KU, T-NC, T-NOBC, T-NYV, T-PATHLEN, T-REV, T-ROOT, T-SELF, T-SIG, T-WILD |
| jsse-https | 15 | 0 | 2 | 0 | T-CN, T-REV |
| jsse-socket | 13 | 0 | 4 | 0 | T-CN, T-HOST, T-REV, T-WILD |
| rustls-default | 15 | 0 | 2 | 0 | T-KU, T-REV |
| node-default | 15 | 0 | 1 | 1 | T-CN |
| node-permissive | 1 | 14 | 1 | 1 | T-CN |
| python-default | 15 | 0 | 1 | 1 | T-CN |
| python-nohost | 13 | 0 | 3 | 1 | T-CN, T-HOST, T-WILD |
| python-none | 1 | 0 | 15 | 1 | T-CAFALSE, T-CN, T-CRIT, T-EKU, T-EXP, T-HOST, T-KU, T-NC, T-NOBC, T-NYV, T-PATHLEN, T-ROOT, T-SELF, T-SIG, T-WILD |
| dotnet-default | 15 | 0 | 2 | 0 | T-CN, T-REV |
| dotnet-callback | 1 | 14 | 2 | 0 | T-CN, T-REV |

All 391 fault pairs: 231 surfaced, 80 status_only, 66 silent, 14 not_applicable.
Delivered, leaving out the arms that refuse every certificate (mbedtls368-nohost): 361 pairs, 215 surfaced, 80 status_only, 66 silent.
