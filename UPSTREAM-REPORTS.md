# Reports to the maintainers

Every report made from this study, through each project's own tracker or forum, and its status on 18 December 2026. Defect ids are those of Table 5 in the paper; the WebAuthn and TLS reports are in Table S18 of the supplementary material.

## Defects (Table 5)

| Id | Project | Report | Status |
| --- | --- | --- | --- |
| D1 | gmrtd | Issue #525: opt-in to fail a read when the document cannot be authenticated | Opt-in `RequireAuthenticDocument` added by the maintainer (#537), released in 1.4.0; default unchanged |
| D2, D10 | JMRTD | Bugs #90 and #91 | Fixed in 0.8.10 |
| D3 | NFCPassportReader | Confirming review of pull request #272 (third party) | Applied by the maintainer, released in 3.0.0 |
| D4 | gmrtd | Pull request #523: fallback when the PACE parameters are not supported | Merged, released in 1.4.0 |
| D5 | gmrtd | Pull request #524: shared secret left-padded to the field size | Merged, released in 1.4.0 |
| D6 | dmrtd | Issue #51 | Open; third-party pull request #53 |
| D7 | dmrtd | Issue #52 and pull request #54 | Open |
| D8, D9 | passauf | Issues #16 and #17 | Fixed in 0.2.1 |
| D11 | gmrtd | Issue #572 and pull request #582: a failed BAC ends the read | Merged, released in 1.10.0 |

## Failure reporting in WebAuthn and TLS libraries

| Project | Report | Status |
| --- | --- | --- |
| fido2-net-lib | Issue #689 | Fixed (#690), released in 4.3.0 |
| py_webauthn | Issues #289 and #294 | Open |
| java-webauthn-server | Issue #526 | Open; third-party pull request #538 |
| SimpleWebAuthn | Discussion #815; issue #831, closed by us as a duplicate of #825 | The same gap was fixed in 14.2.0 through issue #825, opened by another team |
| GnuTLS | Reproduction added to the existing issue #808 | Open |

## Opt-ins that turn status-only outcomes into errors

| Project | Report | Status |
| --- | --- | --- |
| passauf | Pull requests #18 and #19 | Merged, released in 0.3.0 |
| emrtd-dotnet | Issue #3 and pull request #4 | Open |
| NFCPassportReader | Pull request #285 | Open |

## Reader applications

| Project | Report | Status |
| --- | --- | --- |
| passport-reader (JMRTD integrator, Section 5.2) | Issue #104: a failed PACE is only logged, and the result screen does not show which access control was used | Open |

## Test infrastructure

| Project | Report | Status |
| --- | --- | --- |
| vsmartcard (the independent chip) | Issues #341 and #342, pull requests #343 and #344 | Merged |

The author wrote the gmrtd change that made a recorded PACE error fail closed by default (pull request #446, released in 1.1.3); see Section 9 of the paper.
