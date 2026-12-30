#!/usr/bin/env bash
# Run from the repository root. Arguments are GM01 and MS01 archives.
set -euo pipefail
d=ai/inference/experiments/functional/multiple
out=$(mktemp -d)
for method in graph ordinal selector; do
  g++ -std=c++20 -O3 -march=native "$d/$method/mix.cpp" -o "$out/$method-reader" -lzstd
done
"$out/graph-reader" decode "$1" "$out/left"
"$out/ordinal-reader" decode "$2" "$out/right"
cmp tmp/word-ranks/ranks.bin "$out/left"
cmp tmp/semantic-ranks/ranks.bin "$out/right"
.venv/bin/python -m ai.inference.experiments.functional.multiple.selector.words \
  "$HOME/projects/space-ai/space/words.csv" "$out/generation"
"$out/selector-reader" "$out" "$1" "$2" > "$out/results.csv"
cat "$out/results.csv"
# Recreate the two expansions and selector in a fresh directory using just
# one complete archive. Check the result against an independent target.
mkdir "$out/check"
.venv/bin/python - "$out" <<'PY'
import sys
from pathlib import Path
p = Path(sys.argv[1])
b = (p / "mix0").read_bytes()
assert b[:4] == b"MX01"
i = 5
for name in ["graph","ordinal"]:
    size = int.from_bytes(b[i:i+4],"little")
    (p/"check"/name).write_bytes(b[i+4:i+4+size])
    i += size+4
PY
"$out/graph-reader" decode "$out/check/graph" "$out/check/left"
"$out/ordinal-reader" decode "$out/check/ordinal" "$out/check/right"
"$out/selector-reader" decode "$out/check" "$out/mix0" "$out/rebuilt"
.venv/bin/python - "$out" <<'PY'
import sys
from pathlib import Path
import numpy as np
from ai.inference.experiments.algorithms import cases
from ai.inference.experiments.algorithms.compiler.functions.generate import levels
p = Path(sys.argv[1])
names = Path("tmp/word-ranks/words.txt").read_text(encoding="utf-8").splitlines()
labels = np.array([len(w) <= 6 for w in names])
def read(path):
    packed = np.fromfile(path, np.uint8, offset=10)
    return np.column_stack((packed & 15,packed >> 4)).ravel()[:-1]
g = read("tmp/word-ranks/ranks.bin")
v = read("tmp/semantic-ranks/ranks.bin")
target = g.copy()
i = 0
for j in range(len(labels)):
    mask = labels[j+1:] != labels[j]
    end = i + len(mask)
    target[i:end][mask] = v[i:end][mask]
    i = end
for a,b in levels(cases.words(Path.home()/"projects/space-ai/space/words.csv")):
    idx = a*(2*len(names)-a-1)//2+b-a-1
    target[idx] = g[idx]
assert np.array_equal(target,read(p/"rebuilt"))
PY
