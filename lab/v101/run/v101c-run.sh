#!/bin/bash
# HushProbe 1.0.1 eMRTD run of record at 40c96b7 (after-fault counted when secure messaging fails) (Testbed A), harness ~/cbo/v101c at 40c96b7. Every suite through
# scripts/run_suite.sh (run, then classifier/verify_manifest.py against the suite's frozen expectations); a suite whose
# records differ from its expectations is reported, not stopped, so every suite runs. Then hushprobe crosscheck on
# the three crosscheck suites, the passauf build check, and the clean-tree check.
# Output: records ~/cbo/v101c-run/logs/suite-<id>-<UTC>/; per-suite log ~/cbo/v101c-run/<id>.log;
# progress ~/cbo/v101c-run.progress; done flag ~/cbo/V101C-RUN-DONE; pid ~/cbo/v101c-run.pid. Stop: kill $(cat ~/cbo/v101c-run.pid)
set -u
W=~/cbo/v101c; OUT=~/cbo/v101c-run; P=~/cbo/v101c-run.progress; FLAG=~/cbo/V101C-RUN-DONE
WANT=40c96b7d2e042733a96ee250e6b729a23aa597fe
SUITES="pace ca-aa controls independent independent-repeat pace-body-jmrtd bac-only bac-only-access passauf-v021 independent-pace-steps independent-ca crosscheck crosscheck-passauf crosscheck-passauf-v021"
echo $$ > ~/cbo/v101c-run.pid; rm -f "$FLAG"; mkdir -p "$OUT/logs"; : > "$P"
st() { echo "[$(date -u +%FT%TZ)] $*" >> "$P"; }
cd "$W" || { st "no work tree: stopped"; exit 1; }
export PATH="$W/.venv/bin:$HOME/.cargo/bin:/usr/local/go/bin:$PATH" GOTOOLCHAIN=go1.26.12
[[ $(git rev-parse HEAD) == "$WANT" ]] || { st "tree at $(git rev-parse HEAD), not $WANT: stopped"; exit 1; }
st "start: harness $(git rev-parse --short HEAD), dirty=$(git status --porcelain | wc -l), $(go version | cut -d' ' -f3), $(rustc --version | cut -d' ' -f1-2)"
for suite in $SUITES; do
  envs=()
  [[ $suite == *v021 ]] && envs=(HUSHPROBE_PASSAUF_DRIVER=drivers/rust-v0.2.1)
  L=$OUT/logs/suite-$suite-$(date -u +%Y%m%dT%H%M%SZ)
  st "$suite: start ($L)"
  if env "${envs[@]}" MANIFEST=suites/$suite.json LOG_DIR=$L bash scripts/run_suite.sh > "$OUT/$suite.log" 2>&1; then
    st "$suite: all entries verify ($(ls "$L" | grep -c '\.json$') files)"
  else
    st "$suite: VERIFY FAILED ($(grep -c 'VERIFY FAIL' "$OUT/$suite.log") lines): see $OUT/$suite.log"
  fi
  if [[ $suite == crosscheck* ]]; then
    python3 -m hushprobe crosscheck --from "$L" > "$OUT/$suite.crosscheck" 2>&1
    st "$suite: $(grep -E '^pairs' "$OUT/$suite.crosscheck") $(tail -1 "$OUT/$suite.crosscheck")"
  fi
done
# every passauf record of the v0.2.1 suites must name the v0.2.1 commit (05098d8), the others v0.2.0 (48b7cc7)
st "passauf build check: $(python3 - "$OUT/logs" <<'EOF'
import collections, glob, json, sys
c = collections.Counter()
for f in glob.glob(sys.argv[1] + "/suite-*/*-passauf*.json"):
    d = json.load(open(f))
    if "outcome" in d:
        s = f.split("/suite-")[1].split("-2026")[0]
        c[("v021" if s.endswith("v021") else "v020", d.get("provenance", {}).get("passauf_commit", "none")[:7])] += 1
print(dict(c))
EOF
)"
st "post: dirty=$(git status --porcelain | wc -l)"
st "V101 RUN ALL DONE"; touch "$FLAG"
