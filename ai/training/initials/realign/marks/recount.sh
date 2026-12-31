#!/usr/bin/env bash
# Run from the repository root after the assignment step.
set -euo pipefail
work=tmp/symbols/initial-realign/marks
exe="$work/recount"
g++ -std=c++20 -O3 -Wall -Wextra -Werror ai/training/initials/realign/marks/recount.cpp -o "$exe"
"$exe" "$work/signs.tsv" <tmp/symbols/initials/train.windows |
    LC_ALL=C sort --parallel=1 --buffer-size=512M --temporary-directory="$work" |
    "$exe" >"$work/background.tsv"
