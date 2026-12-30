#!/usr/bin/env bash
# Run from the repository root with the compiled executable as argument.
set -euo pipefail
d=ai/inference/experiments/functional/multiple/adaptive
tmpdir=$(mktemp -d)
while IFS=, read -r path packed single hard local all baseline final; do
    if [[ $path == path ]]; then continue; fi
    "$1" --encode "$path" "$tmpdir/archive" > "$tmpdir/size"
    test "$(wc -c < "$tmpdir/archive")" -eq "$final"
    "$1" --decode "$tmpdir/archive" "$tmpdir/decoded"
    cmp "$path" "$tmpdir/decoded"
    echo "$path $final"
done < "$d/results.csv"
