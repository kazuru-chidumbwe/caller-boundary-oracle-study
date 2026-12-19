# Every reached mutant that no oracle killed (mutation run of record, HushProbe 40c96b7)

Population: the 133 mutants whose site ran on at least one arm (`reach.json`) and for which no oracle saw any change
on any run, listed by `mutation/equivalence_sample.py --n 200`. Every one was classified by reading the mutated code
at the pinned library version and its runs against the reference runs. The 30 mutants of the random sample
(`EQUIVALENCE-SAMPLE.md`) keep their reading; a mutant whose site and operator match a sampled one in another gmrtd
release (same code) shares its reading.

Fault points of the mutation suites: PACE at MSE:Set AT and at General Authenticate steps 1 to 4 (steps 2 and 4
on the independent chip), Chip Authentication at MSE:Set AT, Active Authentication at INTERNAL AUTHENTICATE with
6300, 6700, 6A80 and 6F00.

| Class | Count |
| --- | ---: |
| Not exercised | 84 |
| Masked | 44 |
| Equivalent | 5 |

Not exercised: the check only matters for a fault outside the fault model (a malformed or malicious value from the
chip, or a local error). Masked: a later step reports the same failure, so what the caller is told does not change.
Equivalent: the changed branch cannot run, or changes nothing the caller can observe.

No mutant is a failure-reporting change that the oracles missed.

| Mutant | Site | Step | Class | Reason |
| --- | --- | --- | --- | --- |
| M1-0367-x-O1 | dmrtd ecdh_pace.dart:386 | PACE | Not exercised | Only for an unknown ECDH domain parameter ID |
| M1-0369-x-O2 | dmrtd icc.dart:91 | PACE | Masked | A refused step 1 is no longer thrown at the command; PACE still ends in an error further on (every run surfaced, as the reference) |
| M1-0370-x-O1 | dmrtd icc.dart:92 | PACE | Masked | As M1-0369 |
| M1-0371-x-O2 | dmrtd icc.dart:109 | PACE | Masked | As M1-0369, for step 2 or 3 |
| M1-0372-x-O1 | dmrtd icc.dart:110 | PACE | Masked | As M1-0369, for step 2 or 3 |
| M1-0373-x-O2 | dmrtd icc.dart:127 | PACE | Masked | As M1-0369, for step 4 (every run surfaced, as the reference; compare M1-0406) |
| M1-0374-x-O1 | dmrtd icc.dart:128 | PACE | Masked | As M1-0373 |
| M1-0375-x-O2 | dmrtd icc.dart:142 | AA | Masked | A refused INTERNAL AUTHENTICATE is no longer thrown at the command; AA still ends in an error further on (every run surfaced, as the reference) |
| M1-0375-x-O5 | dmrtd icc.dart:142 | AA | Masked | On a refused INTERNAL AUTHENTICATE as M1-0375-x-O2. A successful AA would now throw, but no run of its suite contains one (no INS 88 in the controls; as M1-0130-x-O5) |
| M1-0376-x-O1 | dmrtd icc.dart:143 | AA | Masked | As M1-0375-x-O2 |
| M1-0406-x-O1 | dmrtd pace.dart:768 | PACE | Masked | The step-4 catch no longer throws, so PACE returns as if established; the next read is refused by the chip ("Security status not satisfied"), so the caller still gets an error (surfaced, as the reference's PACEError) |
| M1-0407-x-O3 | dmrtd pace.dart:771 | PACE | Masked | The outer ECDH catch is emptied; PACE returns as if established and the next read is refused, an error both times (as M1-0406) |
| M1-0408-x-O1 | dmrtd pace.dart:773 | PACE | Masked | As M1-0407 |
| M1-0413-x-O1 | dmrtd pace.dart:966 | PACE | Not exercised | Only for an unsupported PACE domain parameter in EF.CardAccess |
| M1-0419-x-O3 | dmrtd pace.dart:1040 | PACE | Masked | As M1-0407, for the outer PACE catch |
| M1-0420-x-O1 | dmrtd pace.dart:1042 | PACE | Masked | As M1-0407, for the outer PACE catch |
| M1-0513-x-O3 | dmrtd pace.dart:766 | PACE | Masked | As M1-0406: the catch body is removed, same refused read, same outcome |
| M1-0316-x-O1 | emrtd-dotnet Pace.cs:101 | PACE | Equivalent | `DocumentReader` passes only a supported PACE info (DocumentReader.cs:105), so the removed throw cannot run through the library's reader |
| M1-0317-x-O1 | emrtd-dotnet Pace.cs:123 | PACE | Not exercised | Point at infinity only from a malicious mapping point |
| M1-0318-x-O1 | emrtd-dotnet Pace.cs:130 | PACE | Not exercised | Only when the chip reflects the terminal's public key |
| M1-0319-x-O2 | emrtd-dotnet Pace.cs:140 | PACE | Masked | Without the 6300 check, `final.EnsureSuccess` (Pace.cs:142) throws a CardException with the same status word; only the message differs |
| M1-0322-x-O1 | emrtd-dotnet Pace.cs:168 | PACE | Not exercised | As M1-0322-x-O2: the response is not a 7C object only when malformed; on a refused step line 170 throws the same CardException |
| M1-0322-x-O2 | emrtd-dotnet Pace.cs:168 | PACE | Not exercised | As M1-0322-x-O1: the response is not a 7C object only when malformed; on a refused step line 170 throws the same CardException with the same status word |
| M1-0324-x-O1 | emrtd-dotnet Pace.cs:176 | PACE | Not exercised | Only for an invalid EC point from the chip |
| M1-0002-64bd6ab-O2 | gmrtd active_auth.go:228 | AA | Masked | A refused INTERNAL AUTHENTICATE is no longer returned as an error; `ValidateActiveAuthSignature` (active_auth.go:232) then fails on the empty response and records the same AA failure (as M1-0002-O5) |
| M1-0002-64bd6ab-O5 | gmrtd active_auth.go:228 | AA | Masked | As M1-0002-8fea245-O5 (same code): After a refused AA, signature validation fails and records the same failure |
| M1-0002-8fea245-O2 | gmrtd active_auth.go:228 | AA | Masked | A refused INTERNAL AUTHENTICATE is no longer returned as an error; `ValidateActiveAuthSignature` (active_auth.go:232) then fails on the empty response and records the same AA failure (as M1-0002-O5) |
| M1-0002-8fea245-O5 | gmrtd active_auth.go:228 | AA | Masked | After a refused AA, signature validation fails and records the same failure |
| M1-0002-b861835-O2 | gmrtd active_auth.go:229 | AA | Masked | A refused INTERNAL AUTHENTICATE is no longer returned as an error; `ValidateActiveAuthSignature` (active_auth.go:232) then fails on the empty response and records the same AA failure (as M1-0002-O5) |
| M1-0002-b861835-O5 | gmrtd active_auth.go:229 | AA | Masked | As M1-0002-8fea245-O5 (same code): After a refused AA, signature validation fails and records the same failure |
| M1-0024-64bd6ab-O2 | gmrtd chip_auth.go:53 | CA | Not exercised | As M1-0024-8fea245-O2 (same code): Error only for a DG14 without CA information |
| M1-0024-8fea245-O2 | gmrtd chip_auth.go:53 | CA | Not exercised | Error only for a DG14 without CA information |
| M1-0024-b861835-O2 | gmrtd chip_auth.go:53 | CA | Not exercised | As M1-0024-8fea245-O2 (same code): Error only for a DG14 without CA information |
| M1-0025-64bd6ab-O2 | gmrtd chip_auth.go:58 | CA | Not exercised | As M1-0025-b861835-O2 (same code): Error only for a DG14 without a usable CA public key |
| M1-0025-8fea245-O2 | gmrtd chip_auth.go:58 | CA | Not exercised | As M1-0025-b861835-O2 (same code): Error only for a DG14 without a usable CA public key |
| M1-0025-b861835-O2 | gmrtd chip_auth.go:58 | CA | Not exercised | Error only for a DG14 without a usable CA public key |
| M1-0026-64bd6ab-O2 | gmrtd chip_auth.go:85 | CA | Not exercised | `selectChipAuthParams` fails only for a DG14 without usable CA information (as M1-0024, M1-0025) |
| M1-0026-8fea245-O2 | gmrtd chip_auth.go:85 | CA | Not exercised | `selectChipAuthParams` fails only for a DG14 without usable CA information (as M1-0024, M1-0025) |
| M1-0026-b861835-O2 | gmrtd chip_auth.go:85 | CA | Not exercised | `selectChipAuthParams` fails only for a DG14 without usable CA information (as M1-0024, M1-0025) |
| M1-0028-64bd6ab-O2 | gmrtd chip_auth.go:137 | CA | Not exercised | DG14 without usable CA information (as M1-0025) |
| M1-0028-8fea245-O2 | gmrtd chip_auth.go:137 | CA | Not exercised | As M1-0028-64bd6ab-O2 (same code): DG14 without usable CA information (as M1-0025) |
| M1-0028-b861835-O2 | gmrtd chip_auth.go:137 | CA | Not exercised | As M1-0028-64bd6ab-O2 (same code): DG14 without usable CA information (as M1-0025) |
| M1-0031-64bd6ab-O2 | gmrtd chip_auth.go:193 | CA | Not exercised | `algInfo` fails only for an unknown CA protocol OID in DG14 |
| M1-0031-8fea245-O2 | gmrtd chip_auth.go:193 | CA | Not exercised | `algInfo` fails only for an unknown CA protocol OID in DG14 |
| M1-0031-b861835-O2 | gmrtd chip_auth.go:193 | CA | Not exercised | `algInfo` fails only for an unknown CA protocol OID in DG14 |
| M1-0037-64bd6ab-O2 | gmrtd chip_auth.go:415 | CA | Not exercised | Error only for a malformed CA public key in DG14 |
| M1-0037-8fea245-O2 | gmrtd chip_auth.go:415 | CA | Not exercised | Error only for a malformed CA public key in DG14 |
| M1-0037-b861835-O2 | gmrtd chip_auth.go:415 | CA | Not exercised | Error only for a malformed CA public key in DG14 |
| M1-0049-64bd6ab-O2 | gmrtd nfc_session.go:108 | AA | Not exercised | Transport errors during AA are not injected (AA cells inject status words) |
| M1-0049-64bd6ab-O5 | gmrtd nfc_session.go:108 | AA | Masked | As M1-0049-8fea245-O5 (same code): As M1-0049-64bd6ab-O5: on a refused AA the inverted branch returns an error as the status check below would |
| M1-0049-8fea245-O2 | gmrtd nfc_session.go:108 | AA | Not exercised | As M1-0049-b861835-O2 (same code): DoAPDU error only on a transport failure; AA has no channel faults in the fault model |
| M1-0049-8fea245-O5 | gmrtd nfc_session.go:108 | AA | Masked | As M1-0049-64bd6ab-O5: on a refused AA the inverted branch returns an error as the status check below would |
| M1-0049-b861835-O2 | gmrtd nfc_session.go:108 | AA | Not exercised | DoAPDU error only on a transport failure; AA has no channel faults in the fault model |
| M1-0049-b861835-O5 | gmrtd nfc_session.go:108 | AA | Masked | As M1-0049-8fea245-O5 (same code): As M1-0049-64bd6ab-O5: on a refused AA the inverted branch returns an error as the status check below would |
| M1-0070-64bd6ab-O2 | gmrtd auth_token.go:72 | PACE | Not exercised | Error only for an unsupported cipher |
| M1-0070-8fea245-O2 | gmrtd auth_token.go:72 | PACE | Not exercised | As M1-0070-64bd6ab-O2 (same code): Error only for an unsupported cipher |
| M1-0070-b861835-O2 | gmrtd auth_token.go:72 | PACE | Not exercised | As M1-0070-64bd6ab-O2 (same code): Error only for an unsupported cipher |
| M1-0071-64bd6ab-O2 | gmrtd auth_token.go:77 | PACE | Not exercised | `cmac.Sum` fails only for an unusable cipher or key, a local error |
| M1-0071-8fea245-O2 | gmrtd auth_token.go:77 | PACE | Not exercised | `cmac.Sum` fails only for an unusable cipher or key, a local error |
| M1-0071-b861835-O2 | gmrtd auth_token.go:77 | PACE | Not exercised | `cmac.Sum` fails only for an unusable cipher or key, a local error |
| M1-0072-64bd6ab-O2 | gmrtd auth_token.go:99 | PACE | Not exercised | Token computation with invalid keys (as M1-0073-8fea245) |
| M1-0072-8fea245-O2 | gmrtd auth_token.go:99 | PACE | Not exercised | As M1-0072-64bd6ab-O2 (same code): Token computation with invalid keys (as M1-0073-8fea245) |
| M1-0072-b861835-O2 | gmrtd auth_token.go:101 | PACE | Not exercised | As M1-0072-64bd6ab-O2 (same code): Token computation with invalid keys (as M1-0073-8fea245) |
| M1-0073-64bd6ab-O2 | gmrtd auth_token.go:104 | PACE | Not exercised | Token computation with invalid keys (as M1-0073-8fea245) |
| M1-0073-8fea245-O2 | gmrtd auth_token.go:104 | PACE | Not exercised | As M1-0073-64bd6ab-O2 (same code): Token computation with invalid keys (as M1-0073-8fea245) |
| M1-0073-b861835-O2 | gmrtd auth_token.go:106 | PACE | Not exercised | As M1-0073-64bd6ab-O2 (same code): Token computation with invalid keys (as M1-0073-8fea245) |
| M1-0074-64bd6ab-O2 | gmrtd pace.go:182 | PACE | Not exercised | Skips an unsupported PACE protocol listed in EF.CardAccess; every suite lists supported ones (the three releases differ only in a comment) |
| M1-0074-8fea245-O2 | gmrtd pace.go:182 | PACE | Not exercised | Skips an unsupported PACE protocol listed in EF.CardAccess; every suite lists supported ones (the three releases differ only in a comment) |
| M1-0074-b861835-O2 | gmrtd pace.go:182 | PACE | Not exercised | Skips an unsupported PACE protocol listed in EF.CardAccess; every suite lists supported ones (the three releases differ only in a comment) |
| M1-0076-64bd6ab-O2 | gmrtd pace.go:214 | PACE | Not exercised | As M1-0076-8fea245-O2 (same code): Unsupported cipher (as M1-0076-64bd6ab) |
| M1-0076-8fea245-O2 | gmrtd pace.go:215 | PACE | Not exercised | Unsupported cipher (as M1-0076-64bd6ab) |
| M1-0076-b861835-O2 | gmrtd pace.go:214 | PACE | Not exercised | As M1-0076-8fea245-O2 (same code): Unsupported cipher (as M1-0076-64bd6ab) |
| M1-0077-64bd6ab-O2 | gmrtd pace.go:221 | PACE | Not exercised | CBC decryption of the nonce fails only for a malformed encrypted nonce; a refused step 1 is caught before it |
| M1-0077-8fea245-O2 | gmrtd pace.go:222 | PACE | Not exercised | CBC decryption of the nonce fails only for a malformed encrypted nonce; a refused step 1 is caught before it |
| M1-0077-b861835-O2 | gmrtd pace.go:221 | PACE | Not exercised | CBC decryption of the nonce fails only for a malformed encrypted nonce; a refused step 1 is caught before it |
| M1-0078-64bd6ab-O2 | gmrtd pace.go:253 | PACE | Not exercised | Error only for undecodable TLV from the chip |
| M1-0078-8fea245-O2 | gmrtd pace.go:254 | PACE | Not exercised | TLV decode error on a malformed response |
| M1-0078-b861835-O2 | gmrtd pace.go:253 | PACE | Not exercised | As M1-0078-8fea245-O2 (same code): TLV decode error on a malformed response |
| M1-0079-64bd6ab-O2 | gmrtd pace.go:292 | PACE | Not exercised | `password.Type` fails only for an unusable password, a local error |
| M1-0079-8fea245-O2 | gmrtd pace.go:293 | PACE | Not exercised | `password.Type` fails only for an unusable password, a local error |
| M1-0079-b861835-O2 | gmrtd pace.go:292 | PACE | Not exercised | `password.Type` fails only for an unusable password, a local error |
| M1-0081-64bd6ab-O2 | gmrtd pace.go:331 | PACE | Masked | Step-2 failure (not in the mutation suite): the decode on line 335 would error, same failure |
| M1-0081-8fea245-O2 | gmrtd pace.go:332 | PACE | Masked | As M1-0081-b861835-O2 (same code): Step-2 failure (not in the mutation suite): the decode on line 335 would error, same failure |
| M1-0081-b861835-O2 | gmrtd pace.go:331 | PACE | Masked | Step-2 failure (not in the mutation suite): the decode on line 335 would error, same failure |
| M1-0082-64bd6ab-O2 | gmrtd pace.go:336 | PACE | Not exercised | As M1-0082-8fea245-O2 (same code): As M1-0082-b861835 |
| M1-0082-8fea245-O2 | gmrtd pace.go:337 | PACE | Not exercised | As M1-0082-b861835 |
| M1-0082-b861835-O2 | gmrtd pace.go:336 | PACE | Not exercised | As M1-0082-8fea245-O2 (same code): As M1-0082-b861835 |
| M1-0083-64bd6ab-O2 | gmrtd pace.go:340 | PACE | Not exercised | Error only for an invalid mapping EC point from the chip |
| M1-0083-8fea245-O2 | gmrtd pace.go:341 | PACE | Not exercised | Error only for an invalid mapping EC point from the chip |
| M1-0083-b861835-O2 | gmrtd pace.go:340 | PACE | Not exercised | Error only for an invalid mapping EC point from the chip |
| M1-0084-64bd6ab-O2 | gmrtd pace.go:392 | PACE | Masked | A refused step 3 is no longer an error; `decodeDynAuthData(0x84)` (pace.go:396) fails on the empty response, the same PACE failure (as M1-0725) |
| M1-0084-8fea245-O2 | gmrtd pace.go:393 | PACE | Masked | A refused step 3 is no longer an error; `decodeDynAuthData(0x84)` (pace.go:396) fails on the empty response, the same PACE failure (as M1-0725) |
| M1-0084-b861835-O2 | gmrtd pace.go:392 | PACE | Masked | A refused step 3 is no longer an error; `decodeDynAuthData(0x84)` (pace.go:396) fails on the empty response, the same PACE failure (as M1-0725) |
| M1-0085-64bd6ab-O2 | gmrtd pace.go:397 | PACE | Not exercised | As M1-0085-b861835-O2 (same code): Malformed dynamic-authentication object (as M1-0085-8fea245) |
| M1-0085-8fea245-O2 | gmrtd pace.go:398 | PACE | Not exercised | As M1-0085-b861835-O2 (same code): Malformed dynamic-authentication object (as M1-0085-8fea245) |
| M1-0085-b861835-O2 | gmrtd pace.go:397 | PACE | Not exercised | Malformed dynamic-authentication object (as M1-0085-8fea245) |
| M1-0086-64bd6ab-O2 | gmrtd pace.go:401 | PACE | Not exercised | Error only for an invalid EC point from the chip (as M1-0083) |
| M1-0086-8fea245-O2 | gmrtd pace.go:402 | PACE | Not exercised | As M1-0086-b861835-O2 (same code): Error only for an invalid EC point from the chip (as M1-0083) |
| M1-0086-b861835-O2 | gmrtd pace.go:401 | PACE | Not exercised | Error only for an invalid EC point from the chip (as M1-0083) |
| M1-0098-64bd6ab-O2 | gmrtd pace.go:608 | PACE | Not exercised | `password.Key` fails only for an unusable password, a local error |
| M1-0098-8fea245-O2 | gmrtd pace.go:585 | PACE | Not exercised | `password.Key` fails only for an unusable password, a local error |
| M1-0098-b861835-O2 | gmrtd pace.go:608 | PACE | Not exercised | `password.Key` fails only for an unusable password, a local error |
| M1-0099-64bd6ab-O2 | gmrtd pace.go:620 | PACE | Masked | A refused step 1 is no longer an error; `decodeDynAuthData(0x80)` (pace.go:627) fails on the empty response, the same PACE failure |
| M1-0099-8fea245-O2 | gmrtd pace.go:597 | PACE | Masked | A refused step 1 is no longer an error; `decodeDynAuthData(0x80)` (pace.go:627) fails on the empty response, the same PACE failure |
| M1-0099-b861835-O2 | gmrtd pace.go:620 | PACE | Masked | A refused step 1 is no longer an error; `decodeDynAuthData(0x80)` (pace.go:627) fails on the empty response, the same PACE failure |
| M1-0100-64bd6ab-O2 | gmrtd pace.go:628 | PACE | Not exercised | Decode error only for a malformed step-1 response; a refused step 1 is caught at line 620 |
| M1-0100-8fea245-O2 | gmrtd pace.go:605 | PACE | Not exercised | Decode error only for a malformed step-1 response; a refused step 1 is caught at line 620 |
| M1-0100-b861835-O2 | gmrtd pace.go:628 | PACE | Not exercised | Decode error only for a malformed step-1 response; a refused step 1 is caught at line 620 |
| M1-0101-64bd6ab-O2 | gmrtd pace.go:635 | PACE | Not exercised | As M1-0101-b861835-O2 (same code): Nonce decryption error (as M1-0077) |
| M1-0101-8fea245-O2 | gmrtd pace.go:612 | PACE | Not exercised | As M1-0101-b861835-O2 (same code): Nonce decryption error (as M1-0077) |
| M1-0101-b861835-O2 | gmrtd pace.go:635 | PACE | Not exercised | Nonce decryption error (as M1-0077) |
| M1-0110-64bd6ab-O2 | gmrtd pace.go:748 | PACE | Not exercised | `keyForPassword` fails only for an unusable password, a local error (as M1-0098) |
| M1-0110-8fea245-O2 | gmrtd pace.go:725 | PACE | Not exercised | `keyForPassword` fails only for an unusable password, a local error (as M1-0098) |
| M1-0110-b861835-O2 | gmrtd pace.go:748 | PACE | Not exercised | `keyForPassword` fails only for an unusable password, a local error (as M1-0098) |
| M1-0487-8fea245-O2 | gmrtd reader.go:177 | CA | Not exercised | `ReadDocument` drops the error of `runSteps`, but at this release (v0.45.0) no injected failure makes `ReadDocument` return one: gmrtd records PACE, CA and AA failures in the session (default role status-only), and the guard role raises its error after `ReadDocument` returns. No suite of the study can show this mutant |
| M1-0488-64bd6ab-O2 | gmrtd reader.go:329 | PACE | Not exercised | Error only when EF.CardAccess cannot be read; no suite faults that read |
| M1-0488-8fea245-O2 | gmrtd reader.go:292 | PACE | Not exercised | Error only when EF.CardAccess cannot be read; no suite faults that read |
| M1-0488-b861835-O2 | gmrtd reader.go:329 | PACE | Not exercised | Error only when EF.CardAccess cannot be read; no suite faults that read |
| M1-0722-64bd6ab-O1 | gmrtd nfc_session.go:113 | AA | Masked | On a refused INTERNAL AUTHENTICATE the empty response is returned without error; `ValidateActiveAuthSignature` (active_auth.go:232) then fails and records the same AA failure (as M1-0002) |
| M1-0722-8fea245-O1 | gmrtd nfc_session.go:113 | AA | Masked | As M1-0722-b861835-O1 (same code): On a refused INTERNAL AUTHENTICATE the empty response is returned without error; `ValidateActiveAuthSignature` (active_auth.go:232) then fails and records the same AA failure (as M1-0002) |
| M1-0722-b861835-O1 | gmrtd nfc_session.go:113 | AA | Masked | On a refused INTERNAL AUTHENTICATE the empty response is returned without error; `ValidateActiveAuthSignature` (active_auth.go:232) then fails and records the same AA failure (as M1-0002) |
| M1-0725-64bd6ab-O1 | gmrtd nfc_session.go:162 | PACE | Masked | As M1-0725-b861835-O1 (same code): A refused General Authenticate returns empty data without error; every PACE step decodes it next (`decodeDynAuthData`, pace.go:251-260: "missing tag 7C"), the same PACE failure |
| M1-0725-8fea245-O1 | gmrtd nfc_session.go:162 | PACE | Masked | As M1-0725-b861835-O1 (same code): A refused General Authenticate returns empty data without error; every PACE step decodes it next (`decodeDynAuthData`, pace.go:251-260: "missing tag 7C"), the same PACE failure |
| M1-0725-b861835-O1 | gmrtd nfc_session.go:162 | PACE | Masked | A refused General Authenticate returns empty data without error; every PACE step decodes it next (`decodeDynAuthData`, pace.go:251-260: "missing tag 7C"), the same PACE failure |
| M1-0130-x-O2 | jmrtd AAAPDUSender.java:106 | AA | Masked | As M1-0130-x-O5: on a refused INTERNAL AUTHENTICATE both branches return the response data (defect D2) |
| M1-0130-x-O5 | jmrtd AAAPDUSender.java:106 | AA | Masked | On a refused INTERNAL AUTHENTICATE both branches return the response data (defect D2); a successful AA never occurs in the suite |
| M1-0131-x-O2 | jmrtd AAAPDUSender.java:110 | AA | Not exercised | The 61xx retry branch; the AA suite injects 6300, 6700, 6A80 and 6F00 |
| M1-0196-x-O2 | jmrtd PACEAPDUSender.java:190 | PACE | Masked | A refused General Authenticate goes on to `TLVUtil.unwrapDO(0x7C, ...)` on the empty response, which throws; PACE fails as in the reference |
| M1-0197-x-O1 | jmrtd PACEAPDUSender.java:191 | PACE | Masked | As M1-0196 |
| M1-0778-x-O2 | jmrtd PACEProtocol.java:671 | PACE | Equivalent | The check only writes a log line |
| M1-0778-x-O5 | jmrtd PACEProtocol.java:671 | PACE | Equivalent | The check only writes a log line |
| M1-0780-x-O2 | jmrtd PACEProtocol.java:827 | PACE | Equivalent | The check only writes a log line |
| M1-0780-x-O5 | jmrtd PACEProtocol.java:827 | PACE | Equivalent | The check only writes a log line (as M1-0780-x-O2) |
