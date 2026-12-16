#!/usr/bin/env bash
set -euo pipefail
work=$(mktemp -d build/reverse.XXXXXXXX)
trap 'rm -rf -- "$work"' EXIT
./build/reverse "$work/back.csv" 2^{5..16} 96 192 384 768 1536 3072 6144 12288 > "$work/log"
python3 - "$work/back.csv" <<'PY'
import sys,csv
from math import gcd
def rows(path):
    groups={}
    with open(path) as data:
        for row in csv.DictReader(data):
            key=(int(row['N']),row['algorithm'])
            if not key[1].startswith('bisect'):
                continue
            x,y=map(int,[row['left'],row['right']])
            assert gcd(x,y)==1 and x+y<=key[0]
            groups.setdefault(key,set()).add(tuple(int(row[k]) for k in 'RFC'))
    return groups
expected=rows('results/trends/paths.csv')
saved=rows('results/reverse.csv')
computed=rows(sys.argv[1])
common={key for key in expected if key[0]>=32 and key[0]!=48}
assert common <= computed.keys()
assert all(expected[key]==computed[key] for key in common)
assert all(saved[key]==value for key,value in computed.items())
print('Matched',len(common),'exhaustive bisection profiles with reverse search')
PY
# At 48 the five-creation upper combination is unattained. Do not
# report it as an exact result.
if ./build/reverse "$work/unreached.csv" 48 >"$work/log" 2>&1; then exit 1; fi
grep -q 'unattained envelope' "$work/log"
./build/reverse --run 1485 12043 > "$work/run"
grep -q 'bisect5 answer 1 W=97 R,F,C=34,58,5' "$work/run"
python3 choose.py 2^128 --reverse > "$work/price"
grep -q '^bisect5 885 ' "$work/price"
