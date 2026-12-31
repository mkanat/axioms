#!/usr/bin/env bash
# Run at the repository root after ../replay.sh has built alignments and marks.
set -euo pipefail
src=ai/training/initials/realign/transfer
work=tmp/symbols/initial-realign/transfer
module=ai.training.initials.realign.transfer
mkdir -p "$work"
sha256sum -c --quiet "$src/before.sha256"
printf 'Building source-specific literal and projected writers\n'
python3 -m "$module.columns.prepare"
bash "$src/columns/collect.sh"
python3 -m "$module.columns.write"
printf 'Reversing names at visible openings\n'
python3 -m "$module.build" > "$work/train.log"
cmp "$src/train.txt" "$work/train.log"
python3 -m "$module.predict" prepare
python3 -m "$module.predict" write
sha256sum -c --quiet "$src/choices.sha256"
printf 'Scoring the two directions and rechecking original paragraphs\n'
python3 -m "$module.score" > "$work/clusters.txt"
cmp "$src/clusters.txt" "$work/clusters.txt"
cmp "$src/counts.tsv" "$work/counts.tsv"
python3 -m "$module.check" > "$work/check.log"
cmp "$src/check.txt" "$work/check.log"
printf 'All extension comparisons matched\n'
