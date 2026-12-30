#!/usr/bin/env bash
# Measure one complete default encode, including verification, then one decode.
set -euo pipefail
d=$(dirname "$0")
bin=$1
work=$(mktemp -d)
echo input,repeat,operation,elapsed_seconds,peak_kib
for repeat in 1 2 3; do
    for src in tmp/fc-holdout/h123.bin tmp/fc-holdout/h119.bin tmp/fc-panel/mixed.bin; do
        for op in encode decode; do
            paths=("$src" "$work/archive")
            if [[ $op == decode ]]; then
                paths=("$work/archive" "$work/restored")
            fi
            /usr/bin/time -o "$work/time" -f "$src,$repeat,$op,%e,%M" \
                .venv/bin/python "$d/archive.py" "$op" "${paths[@]}" --bin-dir "$bin" > /dev/null
            cat "$work/time"
        done
        cmp "$src" "$work/restored"
        cmp "$work/archive" "$bin/full/$(basename "$src" .bin)"
    done
done
