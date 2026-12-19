# Hand check of reached mutants that no oracle killed (mutation run of record, HushProbe 40c96b7)

Population: 133 mutants whose site ran on at least one arm (`reach.json`) and for which no oracle saw any change.
Sample: 30, drawn by `mutation/equivalence_sample.py` (seed 20261008). Each mutant was classified by reading the
mutated code at the pinned library version and its runs against the reference runs.

Fault points of the mutation suites: PACE at MSE:Set AT and at General Authenticate steps 1 to 4 (steps 2 and 4
on the independent chip), Active Authentication at INTERNAL AUTHENTICATE with 6300, 6700, 6A80 and 6F00.

| Class | Count | Meaning |
| --- | ---: | --- |
| Not exercised | 17 | The check only matters for a fault outside the fault model: a malformed or malicious value from the chip, or a local error |
| Masked | 11 | The mutant skips a failure check at or near the injection point, but a later step fails and reports the same failure, so what the caller is told does not change |
| Equivalent | 2 | The changed branch cannot run, or changes nothing the caller can observe |

No sampled mutant is a failure-reporting change that the oracles missed.

| Mutant | Site | Class | Reason |
| --- | --- | --- | --- |
| M1-0086-b861835-O2 | gmrtd pace.go:401 | Not exercised | Error only for an invalid EC point from the chip (as M1-0083) |
| M1-0025-b861835-O2 | gmrtd chipauth/chip_auth.go:58 | Not exercised | Error only for a DG14 without a usable CA public key |
| M1-0406-x-O1 | dmrtd pace.dart:768 | Masked | The step-4 catch no longer throws, so PACE returns as if established; the next read is refused by the chip ("Security status not satisfied"), so the caller still gets an error (surfaced, as the reference's PACEError) |
| M1-0082-8fea245-O2 | gmrtd pace/pace.go:337 | Not exercised | As M1-0082-b861835 |
| M1-0073-64bd6ab-O2 | gmrtd auth_token.go:99, 104 | Not exercised | Token computation with invalid keys (as M1-0073-8fea245) |
| M1-0085-b861835-O2 | gmrtd pace.go:397 | Not exercised | Malformed dynamic-authentication object (as M1-0085-8fea245) |
| M1-0722-b861835-O1 | gmrtd nfc_session.go:113 | Masked | On a refused INTERNAL AUTHENTICATE the empty response is returned without error; `ValidateActiveAuthSignature` (active_auth.go:232) then fails and records the same AA failure (as M1-0002) |
| M1-0780-x-O2 | JMRTD PACEProtocol.java:827 | Equivalent | The check only writes a log line |
| M1-0722-64bd6ab-O1 | gmrtd nfc_session.go:113 | Masked | On a refused INTERNAL AUTHENTICATE the empty response is returned without error; `ValidateActiveAuthSignature` (active_auth.go:232) then fails and records the same AA failure (as M1-0002) |
| M1-0130-x-O5 | JMRTD AAAPDUSender.java:106 | Masked | On a refused INTERNAL AUTHENTICATE both branches return the response data (defect D2); a successful AA never occurs in the suite |
| M1-0049-8fea245-O5 | gmrtd nfc_session.go:108 | Masked | As M1-0049-64bd6ab-O5: on a refused AA the inverted branch returns an error as the status check below would |
| M1-0725-b861835-O1 | gmrtd nfc_session.go:162 | Masked | A refused General Authenticate returns empty data without error; every PACE step decodes it next (`decodeDynAuthData`, pace.go:251-260: "missing tag 7C"), the same PACE failure |
| M1-0322-x-O2 | emrtd-dotnet Pace.cs:168 | Not exercised | As M1-0322-x-O1: the response is not a 7C object only when malformed; on a refused step line 170 throws the same CardException with the same status word |
| M1-0101-b861835-O2 | gmrtd pace.go:635 | Not exercised | Nonce decryption error (as M1-0077) |
| M1-0130-x-O2 | JMRTD AAAPDUSender.java:106 | Masked | As M1-0130-x-O5: on a refused INTERNAL AUTHENTICATE both branches return the response data (defect D2) |
| M1-0513-x-O3 | dmrtd pace.dart:766 | Masked | As M1-0406: the catch body is removed, same refused read, same outcome |
| M1-0078-8fea245-O2 | gmrtd pace.go:254 | Not exercised | TLV decode error on a malformed response |
| M1-0028-64bd6ab-O2 | gmrtd chip_auth.go:137 | Not exercised | DG14 without usable CA information (as M1-0025) |
| M1-0086-64bd6ab-O2 | gmrtd pace.go:401 | Not exercised | Error only for an invalid EC point from the chip (as M1-0083) |
| M1-0316-x-O1 | emrtd-dotnet Pace.cs:101 | Equivalent | `DocumentReader` passes only a supported PACE info (DocumentReader.cs:105), so the removed throw cannot run through the library's reader |
| M1-0081-b861835-O2 | gmrtd pace.go:331 | Masked | Step-2 failure (not in the mutation suite): the decode on line 335 would error, same failure |
| M1-0002-8fea245-O5 | gmrtd activeauth/active_auth.go:228 | Masked | After a refused AA, signature validation fails and records the same failure |
| M1-0078-64bd6ab-O2 | gmrtd pace/pace.go:253 | Not exercised | Error only for undecodable TLV from the chip |
| M1-0076-8fea245-O2 | gmrtd pace.go:215 | Not exercised | Unsupported cipher (as M1-0076-64bd6ab) |
| M1-0049-b861835-O2 | gmrtd nfc_session.go:108 | Not exercised | DoAPDU error only on a transport failure; AA has no channel faults in the fault model |
| M1-0070-64bd6ab-O2 | gmrtd pace/auth_token.go:72 | Not exercised | Error only for an unsupported cipher |
| M1-0072-64bd6ab-O2 | gmrtd auth_token.go:99, 104 | Not exercised | Token computation with invalid keys (as M1-0073-8fea245) |
| M1-0081-64bd6ab-O2 | gmrtd pace.go:331 | Masked | Step-2 failure (not in the mutation suite): the decode on line 335 would error, same failure |
| M1-0024-8fea245-O2 | gmrtd chipauth/chip_auth.go:53 | Not exercised | Error only for a DG14 without CA information |
| M1-0049-64bd6ab-O2 | gmrtd iso7816/nfc_session.go:108 | Not exercised | Transport errors during AA are not injected (AA cells inject status words) |
