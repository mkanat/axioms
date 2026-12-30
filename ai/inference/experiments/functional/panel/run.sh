#!/usr/bin/env bash
# Run from the repository root after preparing the panel inputs.
set -euo pipefail
d=ai/inference/experiments/functional
out=tmp/fc-panel
export LC_ALL=C
files=("$out"/*.bin tmp/word-ranks/ranks.bin tmp/semantic-ranks/ranks.bin)
for entry in evolution/evolve beam/search; do
    g++ -std=c++20 -march=native -O3 "$d/$entry.cpp" -o "$out/${entry#*/}"
done
"$out/search" --files "${files[@]}" > "$out/beam.csv" &
beam=$!
for file in "${files[@]}"; do
    "$out/evolve" "$file" | sed "s|^external,|$file,|"
done | awk 'NR==1 || !/^input,/' > "$out/evolution.csv"
wait "$beam"
g++ -std=c++20 -march=native -O3 "$d/panel/newton.cpp" -o "$out/newton" -lzstd
"$out/newton" "${files[@]}" > "$out/newton.csv"
