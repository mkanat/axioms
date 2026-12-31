#!/usr/bin/env bash
# Run from repository root. This stage forms columns, without issuing completions.
set -euo pipefail
source_dir=ai/training/initials/realign/transfer/columns
work=tmp/symbols/initial-realign/transfer/columns
g++ -std=c++20 -O3 -Wall -Wextra -Werror "$source_dir/emit.cpp" -o "$work/emit"
g++ -std=c++20 -O3 -Wall -Wextra -Werror "$source_dir/../../marks/recount.cpp" -o "$work/reduce"
"$work/emit" "$work/ends" "$work/01.marks" "$work/23.marks" "$work/prompts.tsv" <tmp/symbols/initials/train.windows |
    LC_ALL=C sort --parallel=1 --buffer-size=512M --temporary-directory="$work" |
    "$work/reduce" >"$work/counts.tsv"
