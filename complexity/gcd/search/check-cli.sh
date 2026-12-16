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
echo "command-line tests passed"
