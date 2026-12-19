#!/bin/bash
# eMRTD R3: gmrtd v1.10.0 recheck (Testbed A). v1.10.0 (19 Nov 2026) carries the D11 fix (PR #582,
# performBac fails closed). Same groups and runner as R1 (U1 groups E1 to E12, BAC cells B1 to B4, reference v1.3.2);
# harness branch jmrtd-0810 at 4be62ac, expectations analysis/r3_expectations.json committed before the run
# (prediction: B1 and B3 now surface an error; every other cell as in R1). Work tree ~/cbo/r3, out ~/cbo/r3-run,
# progress ~/cbo/r3.progress, flag ~/cbo/R3-DONE.
set -u
export PATH=/usr/local/go/bin:$PATH GOTOOLCHAIN=go1.26.10
source ~/cbo/_vendor/vsmartcard.env
C=4be62ac
W=~/cbo/r3; O=~/cbo/r3-run; P=~/cbo/r3.progress; L=~/cbo/r3.log
rm -f ~/cbo/R3-DONE
: > $P; : > $L
log(){ echo "[$(date +%F' '%H:%M:%S)] $*" >> $P; }
fail(){ log "FAILED: $*"; exit 1; }
git -C ~/cbo/_vendor/gmrtd fetch -q --tags origin >> $L 2>&1 || fail "fetch gmrtd tags"
git -C ~/cbo/_vendor/gmrtd rev-parse -q --verify v1.10.0 >/dev/null || fail "tag v1.10.0 missing"
log "gmrtd v1.10.0 = $(git -C ~/cbo/_vendor/gmrtd rev-parse --short v1.10.0^{commit})"
rm -rf $W $O && cp -a ~/cbo/u7b $W && cd $W || fail "work tree"
git fetch -q ~/cbo/jmrtd0810-r3.bundle jmrtd-0810:refs/heads/r3 && git checkout -q r3 && git reset -q --hard $C || fail "checkout $C"
log "start: $(git rev-parse --short HEAD) dirty=$(git status --porcelain --untracked-files=no | wc -l)"
rm -f bin/chip-serve
go build -o bin/chip-serve ./cmd/chip-serve >> $L 2>&1 || fail "go build chip-serve (see $L)"
log "chip-serve built: $(sha256sum bin/chip-serve | cut -c1-16)"
python3 analysis/u1_authentic.py --vendor ~/cbo/_vendor --out $O --expectations analysis/r3_expectations.json >> $L 2>&1; rc=$?
log "R3 rc=$rc $(grep -h 'Mismatches' $O/U1-RESULT.md 2>/dev/null)"
[ $rc -eq 0 ] || fail "R3 run rc=$rc (3 = positive control failed; see $L)"
log "post: dirty=$(git status --porcelain --untracked-files=no | wc -l)"
log "R3 DONE"; touch ~/cbo/R3-DONE
