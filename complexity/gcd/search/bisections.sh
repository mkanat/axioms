#!/usr/bin/env bash
set -euo pipefail
work=$(mktemp -d build/bisect.XXXXXXXX)
trap 'rm -rf -- "$work"' EXIT
echo 'N,cap,W,R,F,C,tree_sha256'
for n in 2 3 4 5 6 7 8 10 12 16 20 24 28 32 48 64 96 128; do
    for c in 4 5; do
        row=$(./build/gcd-search "$n" --bisect --creations "$c" --quiet --save "$work/plan" |
            sed -nE 's/^verified bisect upper bound ([0-9]+)  maxima \(R,F,C\) = \(([0-9,]+)\)  .*/\1,\2/p')
        [[ -n $row ]]
        printf '%s,%s,%s,%s\n' "$n" "$c" "$row" "$(sha256sum "$work/plan" | cut -d ' ' -f 1)"
    done
done
