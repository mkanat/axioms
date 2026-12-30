#!/usr/bin/env bash
# Run from the repository root with a directory of compiled readers.
set -euo pipefail
d=$(dirname "$0")
out=$1
graph=$2
ordinal=$3
mkdir -p "$out"/{trees,full,adapt,recovered,measure}
export d out graph ordinal

measure_rank_list() {
    set -euo pipefail
    local src=$1 name
    local -a extra=()
    name=$(basename "$src" .bin)
    case "$src" in
        tmp/word-ranks/ranks.bin) name=graph; extra=(--graph "$graph") ;;
        tmp/semantic-ranks/ranks.bin) name=vectors; extra=(--ordinal "$ordinal") ;;
    esac
    local tree="$out/trees/$name" adapt="$out/adapt/$name.bin" full="$out/full/$name"
    "$out/search" encode "$src" "$tree" > "$out/measure/$name.tree"
    if [[ ! -f $adapt ]]; then
        "$out/adaptive" --encode "$src" "$adapt" > /dev/null
    fi
    .venv/bin/python "$d/archive.py" encode "$src" "$full" --bin-dir "$out" \
        --tree "$tree" --adaptive "$adapt" "${extra[@]}" --no-header > "$out/measure/$name.result"
    .venv/bin/python "$d/archive.py" decode "$full" "$out/recovered/$name" --bin-dir "$out"
    cmp "$src" "$out/recovered/$name"
    echo "$name verified"
}
export -f measure_rank_list
files=(tmp/word-ranks/ranks.bin tmp/semantic-ranks/ranks.bin tmp/fc-panel/*.bin
       tmp/fc-multi/blind/*.bin tmp/fc-holdout/*.bin)
[[ ${#files[@]} == 65 ]]
printf '%s\n' "${files[@]}" | xargs -P 4 -n 1 bash -c 'measure_rank_list "$1"' _
echo input,packed,single,residual,original_tree,labels_unsplit,tree_without_refinement,full,numbering,leaves,split_bytes,extra_leaves > "$out/tree.csv"
echo input,packed,tree,adaptive,graph,ordinal,method,bytes > "$out/results.csv"
LC_ALL=C
cat "$out"/measure/*.tree >> "$out/tree.csv"
cat "$out"/measure/*.result >> "$out/results.csv"
