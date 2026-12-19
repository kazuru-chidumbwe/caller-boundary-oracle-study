#!/usr/bin/env bash
# T64 on Testbed A: run t64.dart against dmrtd 3b6c091 (as measured) and PR #53 head 55c7d2f, each in its own
# worktree, through a copy of the harness Dart driver package (same stubs and overrides). Output out/t64.tsv.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"; V=~/cbo/_vendor; D=$V/dmrtd; out=$here/out; mkdir -p $out
source $V/dart.env
printf 'dmrtd\tcommit\tline\n' > $out/t64.tsv
for spec in "base 3b6c091" "pr53 55c7d2f"; do
  set -- $spec; wt=/tmp/t64-dmrtd-$1; pkg=/tmp/t64-pkg-$1
  rm -rf $wt $pkg; git -C $D worktree prune; git -C $D worktree add -q --detach $wt $2
  mkdir -p $pkg/bin && cp $here/t64.dart $pkg/bin/
  cp -a ~/cbo/r3/drivers/dart/stubs $pkg/stubs
  cat > $pkg/pubspec.yaml <<PS
name: t64
publish_to: none
environment:
  sdk: ^3.6.0
dependencies:
  dmrtd:
    path: $wt
  pointycastle: any
dependency_overrides:
  tripledes_nullsafety:
    path: $V/tripledes_nullsafety
  flutter_nfc_kit:
    path: stubs/flutter_nfc_kit
  expandable:
    path: stubs/expandable
  diffie_hellman:
    path: stubs/diffie_hellman
PS
  (cd $pkg && dart pub get > $out/pubget-$1.log 2>&1 && dart run bin/t64.dart > $out/t64-$1.log 2>&1) || echo "RUN_FAILED $1" >> $out/t64-$1.log
  while read -r line; do printf '%s\t%s\t%s\n' "$1" "$2" "$line" >> $out/t64.tsv; done < <(grep '^T64\|RUN_FAILED' $out/t64-$1.log)
  git -C $D worktree remove --force $wt
done
cat $out/t64.tsv
