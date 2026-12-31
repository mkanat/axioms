#!/usr/bin/env bash
# Separate reproduction only. No audit artifact is consumed by the disjoint writer.
set -euo pipefail
module=ai.training.initials.realign.transfer.columns.audit
work=tmp/symbols/initial-realign/transfer/columns
python3 -m "$module" --prepare
"$work/emit" "$work/audit.ends" "$work/audit.marks" "$work/audit.marks" /dev/null <tmp/symbols/initials/train.windows |
    LC_ALL=C sort --parallel=1 --buffer-size=512M --temporary-directory="$work" |
    "$work/reduce" >"$work/audit.tsv"
python3 -um "$module"
