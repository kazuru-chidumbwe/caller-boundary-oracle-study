#!/bin/sh
# Regenerate the study's results and compare them with the committed outputs.
#
#   sh reproduce.sh                      from this repository alone: checksums, iOS predictions, the code reading,
#                                        Table S5 and the TLS totals, the WebAuthn counts, Table 6, Figs. 2, S1 and S2
#   sh reproduce.sh --record DIR         also every eMRTD table of Section 5 and the numbers the paper quotes, from
#                                        run-of-record-40c96b7/ of runs-record.tar.zst in the archived record
#   sh reproduce.sh --mutation DIR       also Table 3 and the mutation counts (eMRTD and WebAuthn), from the folder
#                                        runs-mutation.tar.zst of the archived record unpacks to
#
# Every output must match the committed one: text line for line (line endings aside), figures pixel for pixel. The
# figures need the Matplotlib release in requirements.txt (python3 -m venv .venv && .venv/bin/pip install -r
# requirements.txt, then PYTHON=.venv/bin/python sh reproduce.sh). Table 6 is checked from its counts and the
# published aggregates: the per-repository labels behind it are not published (prevalence/README.md). Exit status 1
# on any failed check.
set -u
PY=${PYTHON:-python3}
case $PY in */*) PY=$(cd "$(dirname "$PY")" && pwd)/$(basename "$PY") ;; esac
$PY -c "" 2>/dev/null || { echo "FAIL  no Python at $PY (set PYTHON)"; exit 1; }
RECORD= MUT=
while [ $# -gt 0 ]; do
  case $1 in
    --record) RECORD=$(cd "$2" && pwd) || exit 1; shift 2 ;;
    --mutation) MUT=$(cd "$2" && pwd) || exit 1; shift 2 ;;
    *) echo "usage: sh reproduce.sh [--record DIR] [--mutation DIR]"; exit 1 ;;
  esac
done
cd "$(dirname "$0")"
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT
FAIL=0
ok() { echo "PASS  $*"; }
bad() { echo "FAIL  $*"; FAIL=1; }
same() {  # same LABEL NEW COMMITTED
  tr -d '\r' < "$2" > "$TMP/new" && tr -d '\r' < "$3" > "$TMP/old"
  if cmp -s "$TMP/new" "$TMP/old"; then ok "$1"; else bad "$1 differs from $3"; diff "$TMP/new" "$TMP/old" | head -5; fi
}
run() {  # run LABEL COMMITTED COMMAND...: run the command, compare its output with the committed file
  label=$1 committed=$2; shift 2
  "$@" > "$TMP/out" && same "$label" "$TMP/out" "$committed" || bad "$label (command failed)"
}

# 1. Committed run files against the checksums written when each run ended
for d in lab/v101/run lab/ios-49092439102 lab/r3 lab/t64 tls/run-875d0a0; do
  n=$(cd "$d" && sha256sum --ignore-missing -c SHA256SUMS 2>/dev/null | grep -c ': OK$')
  bad_n=$(cd "$d" && sha256sum --ignore-missing -c SHA256SUMS 2>/dev/null | grep -c -v ': OK$')
  if [ "$bad_n" -eq 0 ] && [ "$n" -gt 0 ]; then ok "checksums $d ($n files present)"; else bad "checksums $d"; fi
done

# 2. Tables and counts from the records in this repository
P=lab/v101/predictions
$PY -I $P/compare_ios.py lab/ios-49092439102/ios-runs $P/predictions-ios.csv $P/predictions-ios-addendum-40c96b7.csv \
  "$TMP/comparison-ios.csv" > /dev/null \
  && same "iOS prediction comparison" "$TMP/comparison-ios.csv" $P/comparison-ios.csv || bad "iOS prediction comparison"
run "code reading of the failure-reporting changes (Table 3 rows)" lab/change-reading/COUNTS.txt \
  $PY -I lab/change-reading/reading_counts.py lab/change-reading/reading.json
run "TLS outcomes per arm (Table S5) and totals" tls/PER-ARM.md \
  $PY -I tls/per_arm.py tls/run-875d0a0/results.jsonl
run "WebAuthn held-out and later-release counts" webauthn/heldout/COUNTS.txt \
  $PY -I webauthn/heldout/counts.py webauthn/heldout/expectations.json webauthn/heldout/run-0f5983b/results.jsonl \
  lab/l1/results.jsonl
run "Table 6 rates against the aggregates" prevalence/TABLE6-CHECK.txt \
  $PY -I prevalence/check_table6.py prevalence/TABLE6.md prevalence/aggregates

# 3. Figure 2 of the paper and Figures S1 and S2 of the supplement from the committed tables and records
fig() {  # fig LABEL NEW COMMITTED
  if $PY -I - "$2" "$3" <<'EOF'
import sys
from PIL import Image, ImageChops
a, b = Image.open(sys.argv[1]).convert("RGB"), Image.open(sys.argv[2]).convert("RGB")
sys.exit(0 if a.size == b.size and ImageChops.difference(a, b).getbbox() is None else 1)
EOF
  then ok "$1 pixel-identical"; else bad "$1 differs from $3 (Matplotlib release? see requirements.txt)"; fi
}
$PY -I analysis/figure_behaviour.py --csv analysis/out/behaviour.csv --out "$TMP/figure-behaviour.png" > /dev/null \
  && fig "Figure S1" "$TMP/figure-behaviour.png" analysis/out/figure-behaviour.png || bad "Figure S1"
$PY -I analysis/figures_paper.py --out "$TMP" > /dev/null \
  && fig "Figure 2" "$TMP/fig-evolution.png" analysis/out/fig-evolution.png || bad "Figure 2"
$PY -I analysis/figure_t13.py "$TMP/figure-7-consequence" > /dev/null \
  && fig "Figure S2" "$TMP/figure-7-consequence.png" analysis/out/t13/figure-7-consequence.png || bad "Figure S2"

# 4. With the archived run of record: every eMRTD table of Section 5 and the numbers the paper quotes
if [ -n "$RECORD" ]; then
  R=$RECORD; L=$R/v101c-run/logs
  $PY -I analysis/analyze.py "$L"/suite-pace-2* "$L"/suite-ca-aa-* "$L"/suite-controls-* "$L"/suite-independent-2* \
    "$L"/suite-independent-repeat-* "$L"/suite-independent-ca-* "$R"/ios-49092439102/ios-runs --out "$TMP/a" > /dev/null
  for f in RESULTS.md agreement.csv behaviour.csv crosscheck.csv repeat.csv sw-dependence.csv; do
    same "analysis $f" "$TMP/a/$f" "lab/v101/analysis/$f"
  done
  run "numbers quoted in the paper" lab/v101/analysis/NUMBERS.txt $PY -I lab/v101/analysis/v101_numbers.py "$TMP/a"
  run "passauf against its predictions" lab/v101/analysis/PASSAUF-HELDOUT.txt \
    $PY -I lab/v101/analysis/passauf_heldout_v101.py "$L" lab/v101/analysis/passauf-expectations.json
fi

# 5. With the archived mutation runs: Table 3 and the mutation counts of Section 5.1 and S6. The reachability of each
#    site (reach.json) is the probe run's own record and is read from this repository. per_arm.py imports score.py
#    from its folder, so these two run without -I.
if [ -n "$MUT" ]; then
  for m in "mutation/out:mut101d-main/runs" "mutation/sm-side/out:mut101d-sm/runs" "mutation/t62:t62/run1/runs" \
           "mutation/t62-e1:t62/e1/run/runs"; do
    ref=${m%%:*} runs=$MUT/${m#*:} o=$TMP/m-$(echo "$ref" | tr / -)
    mkdir -p "$o" && { [ ! -f "$ref/reach.json" ] || cp "$ref/reach.json" "$o/"; }
    if $PY mutation/score.py --runs "$runs" --out "$o" > /dev/null && $PY mutation/per_arm.py --runs "$runs" --out "$o" > /dev/null; then
      for f in PER-ARM.md RESULTS.md kills.csv only-cbo.json; do same "mutation $ref/$f" "$o/$f" "$ref/$f"; done
    else bad "mutation $ref (command failed)"; fi
  done
  run "mutation pairs by library" mutation/out/BY-LIBRARY.txt \
    $PY mutation/by_library.py mutation "$MUT/mut101d-main/runs" mutation/out/reach.json
fi

# 6. Counts added before submission (analysis/presub/): what surfaced errors name (Table S10), status signals (Table S11),
#    applicability (Table S12), WebAuthn per release (Table S13), mutation losses per operator (Table S6) and the
#    historical changes of Section 5.1. The scripts import score.py from mutation/, so the mutation one runs without -I.
P=analysis/presub
run "presub WebAuthn per release" $P/n6-webauthn-breakdown.txt $PY -I $P/n6_webauthn_breakdown.py webauthn/heldout
run "presub NFCPassportReader 2.3.3 and 3.0.0" $P/n10a-nfcpr-oracles.txt $PY -I $P/n10a_nfcpr_oracles.py mutation lab/ios-43924982064
run "presub JMRTD 0.8.9 and 0.8.10" $P/n10a-jmrtd-oracles.txt $PY -I $P/n10a_jmrtd_oracles.py mutation lab/jmrtd0810
n10b() { for r in n10b-50477191620 n10b-50479291954; do
  $PY -I $P/n10b_nfcpr_oracles.py mutation lab/$r c30b19b 35a2e4f && $PY -I $P/n10b_nfcpr_oracles.py mutation lab/$r ff771ca 9e02fab || return 1; done
  for p in "c30b19b 35a2e4f" "c526b42 4541285"; do $PY -I $P/n10b_nfcpr_oracles.py mutation lab/n10b-50497777170 $p || return 1; done; }
run "presub NFCPassportReader commit pairs" $P/n10b-nfcpr-oracles.txt n10b
if [ -n "$RECORD" ]; then
  R=$RECORD; L=$R/v101c-run/logs
  set -- "$L"/suite-pace-2* "$L"/suite-ca-aa-* "$L"/suite-controls-* "$L"/suite-independent-2* \
    "$L"/suite-independent-repeat-* "$L"/suite-independent-ca-* "$R"/ios-49092439102/ios-runs
  run "presub what surfaced errors name" $P/n1-surfaced-names-step.txt $PY -I $P/n1_surfaced_names_step.py . "$@"
  run "presub status signals" $P/n2-signal-mapping.txt $PY -I $P/n2_signal_mapping.py . "$@"
  run "presub applicability" $P/n4-applicability-flow.txt $PY -I $P/n4_applicability_flow.py . "$@"
fi
if [ -n "$MUT" ]; then
  run "presub mutation losses per operator" $P/n5-losses-by-library-operator.txt \
    $PY $P/n5_losses_by_library_operator.py mutation "$MUT/mut101d-main/runs"
fi

[ "$FAIL" -eq 0 ] && echo "ALL PASS" || echo "SOME CHECKS FAILED"
exit "$FAIL"
