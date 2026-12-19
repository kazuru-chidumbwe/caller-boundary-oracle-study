#!/usr/bin/env python3
"""Write suites/aa-verify.json: JMRTD Active Authentication under three integrator patterns, two releases.

Arms: propagate and catch-continue (as in ca-aa and independent), and propagate-verify, which verifies the
returned response against the DG15 key as JMRTD's reference Passport.verifyAA does (drivers/jmrtd JmrtdRead).
Profiles: the 13 refused INTERNAL AUTHENTICATE status words on the harness chip (profiles/aa) and on the
independent chip (profiles/independent/VSC-aa-*), the trusted harness chip that signs (OPT-AA-ok) and the
trusted harness chip that answers 9000 with a signature that does not verify (OPT-AA-bad-signature).

Every expectation below was written from source before any run of this suite (scripts/aa_verify_check.py
compares each run with it, per release):
- JMRTD doAA (AAProtocol, 0.8.9 and 0.8.10 alike) sends INTERNAL AUTHENTICATE and returns the response in an
  AAResult without verifying it; the caller is meant to verify (AAResult carries the key for that).
- 0.8.9 returns the data of an error answer as the response (bug #90): no exception for any of the 13 words on
  either chip (published runs: silent in both arms). The response is then not a signature, so it fails the
  verification: propagate-verify is surfaced.
- 0.8.10 throws for the 13 words on both chips (lab/jmrtd0810: propagate surfaced 26 of 26, catch-continue
  silent): propagate-verify is surfaced through the doAA exception, so the response is never checked.
- OPT-AA-ok: no fault, so not_applicable in every arm; the step succeeds and the genuine 128-byte signature
  of the trusted chip (simulator/trusted_chip.go aaSign) verifies.
- OPT-AA-bad-signature: the chip answers 9000 with a 128-byte response altered in one byte (delivered fault).
  doAA returns it normally in both releases, so propagate and catch-continue record success: silent. The
  verification rejects it: surfaced.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SWS = ["6300", "6700", "6800", "6900", "6982", "6a00", "6a80", "6a88", "6b00", "6c00", "6e00", "6f00", "6fff"]
ARMS = ["propagate", "catch-continue", "propagate-verify"]
RELEASES = ["0.8.9", "0.8.10"]


def expect(kind: str, arm: str, release: str) -> dict:
    """Outcome plus the observations and verifier fields that must hold (None: field not checked)."""
    if kind == "refused":
        if arm == "catch-continue":
            return {"outcome": "silent", "fired": True, "returned_error": False}
        if arm == "propagate":
            return {"outcome": "silent" if release == "0.8.9" else "surfaced", "fired": True,
                    "returned_error": release != "0.8.9"}
        if release == "0.8.9":   # doAA returns the error data; it does not verify
            return {"outcome": "surfaced", "fired": True, "failed": True, "returned_error": True,
                    "aa_signature_verified": False}
        return {"outcome": "surfaced", "fired": True, "failed": True, "returned_error": True,
                "aa_signature_verified": None}   # doAA throws before any check
    if kind == "ok":
        e = {"outcome": "not_applicable", "fired": False, "failed": False, "succeeded": True,
             "returned_error": False}
        if arm == "propagate-verify":
            e.update({"aa_signature_verified": True, "aa_response_length": 128})
        return e
    if kind == "bad-signature":
        if arm == "propagate-verify":
            return {"outcome": "surfaced", "fired": True, "failed": True, "succeeded": False,
                    "returned_error": True, "aa_signature_verified": False, "aa_response_length": 128}
        return {"outcome": "silent", "fired": True, "failed": False, "succeeded": True, "returned_error": False}
    raise ValueError(kind)


def main() -> None:
    profiles = [(f"profiles/aa/AA-internal-authenticate-{sw}.json", "AA", "refused") for sw in SWS]
    profiles += [(f"profiles/independent/VSC-aa-internal-authenticate-{sw}.json", "VSC-AA", "refused") for sw in SWS]
    profiles += [("profiles/nfcpr-optin/OPT-AA-ok.json", "AA-trusted-ok", "ok"),
                 ("profiles/nfcpr-optin/OPT-AA-bad-signature.json", "AA-trusted-bad-signature", "bad-signature")]
    entries = []
    for path, cell, kind in profiles:
        pid = json.loads((ROOT / path).read_text())["id"]
        for arm in ARMS:
            entries.append({
                "scenario_id": f"{pid}-jmrtd-{arm}", "test_case": pid, "library": "jmrtd", "variant": arm,
                "cell": cell, "kind": kind, "driver": "java", "integrator": arm, "profile": path,
                "expect": {r: expect(kind, arm, r) for r in RELEASES},
            })
    suite = {"suite_id": "aa-verify",
             "description": "JMRTD Active Authentication: propagate, catch-continue and propagate-verify (caller "
                            "verifies the response against DG15) on 0.8.9 and 0.8.10; 13 refused status words on "
                            "both chips, a trusted chip that signs and one that answers 9000 with a bad signature.",
             "seed": 1, "n": 1, "releases": RELEASES, "entries": entries}
    out = ROOT / "suites/aa-verify.json"
    out.write_text(json.dumps(suite, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(f"{out}: {len(entries)} entries")


if __name__ == "__main__":
    main()
