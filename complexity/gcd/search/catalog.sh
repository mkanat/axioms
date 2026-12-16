#!/usr/bin/env bash
# Recheck each tree before listing its worst-case charges.
set -euo pipefail
export LC_ALL=C
echo 'N,file,W,R,F,C,rounds,path_R,path_F,path_C'
for tree in results/*.tree; do
    read -r format n < "$tree"
    [[ $format == gcd-tree-1 && $n =~ ^[0-9]+$ ]]
    row=$(./build/gcd-search "$n" --jobs 3 --load "$tree" --quiet |
        sed -nE 's/^replayed work ([0-9]+)  maxima \(R,F,C\) = \(([0-9,]+)\)  max instruction rounds ([0-9]+)  worst-work path \(R,F,C\) = \(([0-9,]+)\)$/\1,\2,\3,\4/p')
    [[ -n $row ]]
    printf '%s,%s,%s\n' "$n" "${tree#results/}" "$row"
done | sort -t, -k1,1n -k3,3n -k2,2
