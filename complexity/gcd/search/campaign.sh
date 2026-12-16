#!/usr/bin/env bash
# Run from the search directory. Reuse a directory only to resume the same campaign.
set -euo pipefail
dir=${1:?usage: bash campaign.sh directory [seconds]}
duration=${2:-3600}
[[ $duration =~ ^[1-9][0-9]*$ ]] || exit 1
mkdir -p "$dir"
exec 9>"$dir/lock"
flock -n 9 || exit 1
bin=$dir/solver
if [[ -e $bin ]]; then
    cmp build/gcd-search "$bin"
else
    cp build/gcd-search "$bin"
fi
export OMP_WAIT_POLICY=PASSIVE
deadline=$(( $(date +%s) + duration ))
stamp() { date -u +%FT%TZ; }
printf '%s start %ss\n' "$(stamp)" "$duration" >> "$dir/events"

solve() {
    local name=$1 n=$2 jobs=$3 seconds=$4
    shift 4
    local base=$dir/$name left rc result
    [[ ! -f $base.result ]] || return 0
    left=$((deadline - $(date +%s)))
    if ((left <= 0)); then return 0; fi
    if ((seconds > left)); then seconds=$left; fi
    local options=(--checkpoint "$base.cp")
    if [[ ${1:-} == --construct ]]; then options=(); fi
    printf '%s start %s %ss %s\n' "$(stamp)" "$name" "$seconds" "$*" >> "$dir/events"
    rc=0
    timeout -k 5 "$((seconds+3))" "$bin" "$n" --quiet --jobs "$jobs" --seconds "$seconds" \
        --save "$base.tree" "${options[@]}" "$@" >> "$base.log" 2>&1 || rc=$?
    result=$(tail -n 4 "$base.log" | grep -E '^(optimum |constructive |feasible|infeasible|unresolved)' | tail -1 || true)
    case $rc in
        0|3) [[ -n $result ]] || return 1
             printf '%s\n' "$result" > "$base.tmp"
             mv "$base.tmp" "$base.result" ;;
        2|124|137) result="unfinished (exit $rc) $(tail -1 "$base.log")" ;;
        *) echo "$name failed ($rc), see $base.log" >&2; return 1 ;;
    esac
    printf '%s %s %s\n' "$(stamp)" "$name" "$result" >> "$dir/events"
}
total() {
    local n=2
    while (($(date +%s) < deadline)); do
        solve "w$n" "$n" 14 "$duration"
        [[ -f $dir/w$n.result ]] || break
        ((++n))
    done
}
profiles() {
    local n metric
    local w=(0 0 1 2 5)
    for n in 2 3 4; do
        for metric in F C R; do
            solve "$metric$n" "$n" 6 90 --minimize "$metric" --max-work "${w[n]}"
        done
    done
    solve w5c1 5 6 90 --creations 1
    solve R5f2c1 5 6 90 --minimize R --decisions 2 --creations 1 --max-work 7
    for metric in F C; do
        solve "$metric"5 5 6 90 --minimize "$metric" --max-work 7
    done
    solve w4r2 4 6 300 --reads 2 --max-work 6
    solve w5r3c1 5 6 600 --reads 3 --creations 1 --max-work 7
    solve R5 5 6 "$duration" --minimize R --max-work 7
    solve R6 6 6 "$duration" --minimize R --max-work 10
}
larger() {
    local n
    for n in {5..12}; do
        solve "upper$n" "$n" 4 45 --construct --verify
    done
    for n in {6..12}; do
        solve "w${n}c1" "$n" 4 480 --creations 1 --max-work 8
    done
    solve w6f3 6 4 "$duration" --decisions 3 --max-work 9
}
total & main=$!
profiles & secondary=$!
larger & extra=$!
status=0
for worker in "$main" "$secondary" "$extra"; do wait "$worker" || status=1; done
printf '%s end status=%d\n' "$(stamp)" "$status" >> "$dir/events"
exit "$status"
