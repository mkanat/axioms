#!/usr/bin/env bash
# Rebuild and check every sampled instance of the two-helper compiler.
set -euo pipefail
work=$(mktemp -d build/dyadic.XXXXXXXX)
trap 'rm -rf -- "$work"' EXIT
echo 'N,W,R,F,C,tree_sha256'
for n in 2 3 4 5 6 7 8 10 12 16 20 22 24 28 32 48 64 96 128; do
    row=$(./build/gcd-search "$n" --dyadic --quiet --save "$work/plan" |
        sed -nE 's/^verified dyadic upper bound ([0-9]+)  maxima \(R,F,C\) = \(([0-9,]+)\)  .*/\1,\2/p')
    [[ -n $row ]]
    printf '%s,%s,%s\n' "$n" "$row" "$(sha256sum "$work/plan" | cut -d ' ' -f 1)"
done
