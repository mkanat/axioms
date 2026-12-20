#!/usr/bin/env bash
# Check the motion and counting notes using the time paper's pinned Lean setup.
set -euo pipefail
src=$(cd "$(dirname "$0")" && pwd)
cd "$src/../../../../time/lean"
lake build RelationalTime.Models.Clock ReasonSpace.Consequences.Geometry.Cross
out=$(mktemp -d)
trap 'rm -rf -- "$out"' EXIT
export LEAN_PATH="$out${LEAN_PATH:+:$LEAN_PATH}"
for name in ReadingIntervals AtThePresent PairMotion SharedSteps CountingGaps OneRelease TwoTickBand OlderRecord; do
    printf 'Checking %s.lean\n' "$name"
    lake env lean -DwarningAsError=true --root="$src" -o "$out/$name.olean" "$src/$name.lean"
done
