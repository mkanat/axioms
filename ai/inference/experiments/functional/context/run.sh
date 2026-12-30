#!/usr/bin/env bash
# Run from the repository root. Pin this script itself with taskset.
set -eu
d=ai/inference/experiments/functional/context
out=$1
mkdir -p "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
g++ -Wall -Wextra -O3 -std=c++20 "$d/code.cpp" -l:libopenblaso.so.0 -o "$out/code"
# Shuffle only the ranks. The header and unused high nibble stay in place.
.venv/bin/python - "$out" <<'PY'
from pathlib import Path
import sys
import numpy as np

data = Path('tmp/semantic-ranks/ranks.bin').read_bytes()
packed = np.frombuffer(data, dtype=np.uint8, offset=10)
ranks = np.empty(2 * len(packed), dtype=np.uint8)
ranks[::2], ranks[1::2] = packed & 15, packed >> 4
np.random.default_rng(8271).shuffle(ranks[:-1])
Path(sys.argv[1], 'shuffled.bin').write_bytes(
    data[:10] + (ranks[::2] | (ranks[1::2] << 4)).tobytes())
PY
echo 'source,mode,trial,bytes,encode_s,encode_kib,decode_s,decode_kib'
measure() {
    src=$1 mode=$2 trial=$3
    p=tmp/$src-ranks/ranks.bin
    if [ "$src" = shuffled ]; then p=$out/shuffled.bin; fi
    /usr/bin/time -f '%e,%M' -o "$out/encode" "$out/code" "$mode" "$p" "$out/model"
    /usr/bin/time -f '%e,%M' -o "$out/decode" "$out/code" decode "$out/model" "$out/rebuilt"
    cmp "$p" "$out/rebuilt"
    echo "$src,$mode,$trial,$(stat -c %s "$out/model"),$(cat "$out/encode"),$(cat "$out/decode")"
}
for src in word semantic shuffled; do
    for mode in 0 1 2 3; do measure "$src" "$mode" 1; done
done
for trial in 2 3 4 5; do
    for src in word semantic; do measure "$src" 3 "$trial"; done
done
