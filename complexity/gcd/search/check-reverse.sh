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
# Each inverse family attains one of the sharp growth rates.
python3 - <<'PY'
import subprocess
for i in (2, 3, 4):
    x = y = 1
    for k in range(1, 129):
        x, y = x+y, (1 << i)*(x+y)+x
        if k not in (1, 2, 5, 32, 128):
            continue
        got = subprocess.check_output(
            ['./build/reverse', '--run', str(x), str(y)], text=True
        ).splitlines()
        for cap, line in zip((4, 5), got, strict=True):
            r = 1 + k*(2*i+2)
            f = k*(4*i+2) + (2*(k-1) if cap == 4 else 0)
            c = 4 if k == 1 else cap
            assert line == f'bisect{cap} answer 1 W={r+f+c} R,F,C={r},{f},{c}', line
print('Matched 30 repeated-phase executions with the exact cost formulas')
PY
# The two alternating families have their own price intervals.
python3 - <<'PY'
import subprocess
from rates import PATTERNS, arms
for pattern, prices in zip(PATTERNS, ("0 1", "1 10", "1 1", "10 1", "1 0"), strict=True):
    report = subprocess.check_output(
        ['python3', 'rates.py', '--prices', *prices.split(), '--cycles', '2'], text=True
    ).splitlines()
    assert report[-2].endswith('repeat ' + ','.join(map(str, pattern)))
    assert report[-1].split() == ['arms', *map(str, arms(pattern, 2))]
    if len(pattern) != 2:
        continue
    for cycles in (1, 2, 5, 32, 128):
        x, y = arms(pattern, cycles)
        lines = subprocess.check_output(
            ['./build/reverse', '--run', str(x), str(y)], text=True
        ).splitlines()
        for cap, line in zip((4, 5), lines, strict=True):
            r = 1 + cycles*sum(2*i+2 for i in pattern)
            f = cycles*sum(4*i+2 for i in pattern) + (2*(2*cycles-1) if cap == 4 else 0)
            assert line == f'bisect{cap} answer 1 W={r+f+cap} R,F,C={r},{f},{cap}', line
print('Matched five price regimes and 20 alternating executions')
PY
