#!/usr/bin/env bash
# Run at the repository root after preparing the original initials study.
set -euo pipefail
src=ai/training/initials/realign
work=tmp/symbols/initial-realign
module=ai.training.initials.realign
mkdir -p "$work/witnesses"
sha256sum -c --quiet "$src"/{before,ratings,diagnostics}.sha256
python3 -m unittest "$module.test_realign" "$module.witnesses.test_witnesses" \
    "$module.marks.test_marks" "$module.transfer.test_transfer" \
    "$module.transfer.columns.test_columns"

printf 'Enumerating alignments and preparing position columns\n'
python3 -m "$module.paths" > "$work/paths.log"
python3 -m "$module.learn" | tee "$work/learn.log"
cmp "$src/results/learn.txt" "$work/learn.log"
python3 -m "$module.predict" prepare
for split in dev test
do
    python3 -m "$module.predict" "$split"
done

printf 'Rebuilding independent marks\n'
g++ -std=c++20 -O3 -Wall -Wextra -Werror "$src/witnesses/boundaries.cpp" -o "$work/witnesses/boundaries"
for split in train dev test
do
    "$work/witnesses/boundaries" < "tmp/symbols/articles/$split.txt" > "$work/witnesses/$split.marked"
done
python3 -m "$module.witnesses.labels" test > "$work/witnesses/test.summary"
python3 -m "$module.panel" packets > "$work/packets.log"
sha256sum -c --quiet "$src/displays.sha256"

printf 'Writing and checking saved decisions\n'
python3 -m "$module.inverse" train
for split in dev test
do
    python3 -m "$module.writing" "$split"
    python3 -m "$module.inverse" "$split"
done
sha256sum -c --quiet "$src"/{train,choices}.sha256
for split in dev test
do
    python3 -m "$module.writing" "$split" --score > "$work/$split.writes"
    cmp "$src/results/$split.writes.txt" "$work/$split.writes"
    python3 -m "$module.inverse" "$split" --score > "$work/$split.inverse.log"
    cmp "$src/results/$split.inverse.txt" "$work/$split.inverse.log"
done
python3 -m "$module.assess" dev > "$work/dev.assess"
python3 -m "$module.assess" test --blind > "$work/test.blind"
cmp "$src/results/dev.assess.txt" "$work/dev.assess"
cmp "$src/results/test.blind.txt" "$work/test.blind"

printf 'Checking the two fixed solutions and diagnostic comparisons\n'
python3 -m "$module.cycle" > "$work/cycle.log"
cmp "$src/results/cycle.txt" "$work/cycle.log"
python3 -m "$module.diagnose" > "$work/diagnose.log"
cmp "$src/results/diagnose.txt" "$work/diagnose.log"
printf 'All main and diagnostic results matched\n'
