#!/usr/bin/env bash
set -euo pipefail
if (( $# == 0 )); then set -- results/native/*.csv; fi
python3 - "$@" <<'PY'
import csv
from collections import defaultdict
from statistics import median
import sys
kernels=['remainder','binary','difference','hybrid','adaptive','std_gcd']
observations = defaultdict(lambda: defaultdict(list))
inputs={}
for path in sys.argv[1:]:
    trials=set()
    with open(path) as data:
        for row in csv.DictReader(data):
            name,fn=row['distribution'],row['kernel']
            key=name,fn,int(row['trial'])
            if key in trials or fn not in kernels:
                raise ValueError(key)
            trials.add(key)
            size=int(row['count'])
            if inputs.setdefault(name,(size,row['checksum']))!=(size,row['checksum']):
                raise ValueError('sample mismatch')
            observations[name][fn].append(int(row['total_ns'])/size)
    if trials!={(name,fn,t) for name in inputs for fn in kernels for t in range(12)}:
        raise ValueError('incomplete benchmark')
print('sample,'+','.join(kernels))
for name,row in observations.items():
    if not all(len(row[fn])==12*(len(sys.argv)-1) for fn in kernels):
        raise ValueError('different suites')
    print(name+','+','.join(f'{median(row[fn]):.2f}' for fn in kernels))
PY
