#!/usr/bin/env bash
# Run after the initial writer and transfer replays.
set -euo pipefail
src=ai/training/initials/realign/signs
work=tmp/symbols/initial-realign/signs
module=ai.training.initials.realign.signs
mkdir -p "$work"
sha256sum -c --quiet "$src/before.sha256"
python3 -m unittest "$module.test_signs"
python3 -m "$module.compare" > "$work/train.log"
sha256sum -c --quiet "$src/choices.sha256"
for action in read write
do
    python3 -m "$module.score" "$action" > "$work/$action.txt"
    cmp "$src/$action.txt" "$work/$action.txt"
done
python3 -m "$module.explain" > "$work/explain.txt"
cmp "$src/explain.txt" "$work/explain.txt"
printf 'All sign comparisons matched\n'
