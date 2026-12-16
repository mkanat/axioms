#!/usr/bin/env bash
set -euo pipefail
work=$(mktemp -d build/cli.XXXXXXXX)
trap 'rm -rf -- "$work"' EXIT
solver=./build/gcd-search

run() {
    local status=$1 actual=0
    shift
    "$solver" "$@" --jobs 2 --quiet > "$work/log" 2>&1 || actual=$?
    if [[ $actual != "$status" ]]; then
        cat "$work/log" >&2
        exit 1
    fi
}
run 0 4 --minimize R --max-work 5 --save "$work/plan"
grep -q '^optimum R=3 ' "$work/log"
run 0 4 --load "$work/plan" --run 6 18
grep -q 'answer 6 ' "$work/log"
run 1 4 --load "$work/plan" --reads 2
run 1 5 --load "$work/plan"
run 1 5 --minimize R
run 3 2 --max-work 0
run 3 4 --creations 0
run 3 5 --decisions 1
run 0 7 --mediant --save "$work/mediant"
run 0 7 --load "$work/mediant" --run 10 25
grep -q 'answer 5 ' "$work/log"
run 2 7 --mediant --creations 1
run 1 33 --mediant
run 3 7 --creations 1
run 0 6 --minimize C
grep -q '^optimum C=1 ' "$work/log"
run 0 7 --minimize C
grep -q '^optimum C=2 ' "$work/log"
run 0 19 --minimize C
grep -q '^optimum C=2 ' "$work/log"
run 3 6 --creations 1 --decisions 2
run 0 6 --minimize F --creations 1 --max-work 8
grep -q '^optimum F=3 ' "$work/log"
run 0 6 --feasible --max-work 8 --creations 1
grep -q '^feasible  work 8 ' "$work/log"
run 0 5 --feasible --reads 4 --decisions 2 --creations 1
grep -q '^feasible ' "$work/log"
run 0 5 --minimize R --decisions 2 --creations 1 --max-work 7
grep -q '^optimum R=4 ' "$work/log"
# Force enumeration. Reuse a failed level and ignore an incomplete last record.
run 3 3 --exhaustive --max-work 1 --checkpoint "$work/cp"
printf 'partial' >> "$work"/cp/*.done
run 0 3 --exhaustive --max-work 2 --checkpoint "$work/cp"
grep -q '^resuming ' "$work/log"
grep -q '^optimum W=2 ' "$work/log"
for n in 4 5 6; do
    reads=3
    if [[ $n == 4 ]]; then reads=2; fi
    run 0 "$n" --reads "$reads" --max-work 15 --feasible --save "$work/low"
    cmp "$work/low" "results/n$n-r$reads.tree"
done
run 0 12 --line --reads 6 --decisions 6 --creations 2 --save "$work/twelve"
grep -q '^verified line upper bound 14 ' "$work/log"
run 2 12 --line --max-work 12
run 0 12 --feasible --reads 6 --decisions 6 --creations 2
run 1 33 --line
bash catalog.sh > "$work/replay.csv"
cmp results/catalog.csv "$work/replay.csv"
run 0 7 --dyadic --save "$work/dyadic"
grep -q '^verified dyadic upper bound 120 ' "$work/log"
run 0 7 --load "$work/dyadic" --run 27 36
grep -q 'answer 9 ' "$work/log"
run 2 7 --dyadic --decisions 111
run 1 7 --dyadic --mediant
run 1 129 --dyadic
run 0 5 --median --save "$work/median"
grep -q '^verified median upper bound 110 .* = (4,104,2)' "$work/log"
run 0 5 --load "$work/median" --run 10 15
grep -q 'answer 5 ' "$work/log"
run 0 5 --load "$work/median" --run 43 59
grep -q 'answer 1 .*used handoff' "$work/log"
run 2 5 --median --reads 3
run 1 5 --median --dyadic
run 0 5 --guided --save "$work/guide"
grep -q '^verified guided upper bound 72 .* = (4,66,2)' "$work/log"
run 0 5 --load "$work/guide" --run 12 18
grep -q 'answer 6 ' "$work/log"
run 2 5 --guided --reads 3
run 0 12 --guided --reads 8
run 1 5 --guided --median
run 0 32 --bisect --save "$work/bisect"
grep -q '^verified bisect upper bound 35 .* = (12,18,5)' "$work/log"
run 0 32 --load "$work/bisect" --run 54 132
grep -q 'answer 6 ' "$work/log"
run 0 32 --bisect --creations 4
grep -q '^verified bisect upper bound 36 .* = (12,20,4)' "$work/log"
run 2 32 --bisect --creations 3
run 1 32 --bisect --guided
echo "command-line tests passed"
