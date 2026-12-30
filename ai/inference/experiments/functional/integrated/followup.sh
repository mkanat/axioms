#!/usr/bin/env bash
# Compare separately fitted models with the frozen general encoders.
set -euo pipefail
d=$(dirname "$0")
bin=$1
mkdir -p "$bin/expanded"
echo input,packed,tree,adaptive,graph,ordinal,method,bytes
for src in tmp/fc-holdout/*.bin; do
    name=$(basename "$src" .bin)
    graph=()
    if grep -q "^$src,[0-9]*,[0-9]*,[0-9]\+," "$bin/graph.csv"; then
        graph=(--graph "tmp/fc-graph-held/$name.bin")
    fi
    archive="$bin/expanded/$name"
    .venv/bin/python "$d/archive.py" encode "$src" "$archive" --bin-dir "$bin" \
        --tree "$bin/trees/$name" --adaptive "$bin/adapt/$name.bin" \
        --ordinal "tmp/fc-vector-held/$name.bin" "${graph[@]}" --no-header
    .venv/bin/python "$d/archive.py" decode "$archive" "$archive.rebuilt" --bin-dir "$bin"
    cmp "$src" "$archive.rebuilt"
done
