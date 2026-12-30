#!/usr/bin/env bash
# Fit the same model independently to each new 767-Entity rank table.
set -euo pipefail
d=ai/inference/experiments/functional
out=tmp/fc-vector-held
mkdir -p "$out"
lib=$(realpath .venv/lib/python*/site-packages/numpy.libs/*blas*)
export LD_LIBRARY_PATH=$(dirname "$lib")
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
g++ -std=c++20 -O3 -march=native "$d/ordinal/fit.cpp" "$lib" -o "$out/fit"
g++ -std=c++20 -O3 -march=native "$d/multiple/ordinal/mix.cpp" -o "$out/ordinal"

fit_table() {
    set -euo pipefail
    local src=$1 name
    name=$(basename "$src" .bin)
    "$out/fit" "$src" "$out/$name." 32 100 > "$out/$name.log"
    "$out/ordinal" "$src" "$out/$name.100" 32 14 2 14 "$out/$name.bin" > "$out/$name.csv"
    "$out/ordinal" decode "$out/$name.bin" "$out/$name.rebuilt"
    cmp "$src" "$out/$name.rebuilt"
    echo "$name verified"
}
export out
export -f fit_table
files=(tmp/fc-holdout/*.bin)
[[ ${#files[@]} == 24 ]]
printf '%s\n' "${files[@]}" | xargs -P 4 -n 1 bash -c 'fit_table "$1"' _
