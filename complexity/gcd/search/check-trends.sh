#!/usr/bin/env bash
set -euo pipefail
work=$(mktemp -d build/trends.XXXXXXXX)
trap 'rm -rf -- "$work"' EXIT
export OMP_NUM_THREADS=2
./build/check-counts
./build/trends "$work" 4 7 64 256
./build/trends --trace 64 > "$work/trace"
python3 - "$work" <<'PY'
import csv
import sys
from math import gcd
from fractions import Fraction
from pathlib import Path
from choose import load, ranked, switches
sys.path.insert(0, '..')
from check_compact import check
work = Path(sys.argv[1])
with (work / 'trace').open() as samples:
    for row in samples:
        p,q,t,r,f,c=map(int,row.strip().split(','))
        assert tuple(check(p,q,None if t==-1 else t))==(r,f,c),row
for filename in ['paths.csv','totals.csv']:
    with (Path('results/trends') / filename).open() as reference:
        rows = [row for row in reference if row.split(',')[0] in ('N','4','7','64','256')]
    assert rows == (work / filename).read_text().splitlines(True)
caps = (None,)*3
with (work/'totals.csv').open() as data:
    for row in csv.DictReader(data):
        n=int(row['N'])
        assert int(row['count'])==sum(gcd(p,q)==1 for q in range(2,n+1) for p in range(1,q))
        costs = load(work,n,caps,mean=False)[row['algorithm']]
        for key,prices in zip('RFCW',[(1,0,0),(0,1,0),(0,0,1),(1,1,1)]):
            assert ranked({'test':costs},prices)[0][0]==int(row[key])
options=load(work,256,caps,mean=True)
subset={k:options[k] for k in ['fixed','switch1','switch2','switch3','subtract']}
assert [p for p,_,_ in switches(subset,[1,1,1],2)] == [0,Fraction(79278,16240),Fraction(367570,1076)]
print('Matched Python executions, counts, extrema, and price boundaries')
PY
python3 - <<'PY'
import csv
# Independent Euler sieve for the population counts used by the bounds.
n=16384
phi=list(range(n+1))
for p in range(2,n+1):
    if phi[p]==p:
        for m in range(p,n+1,p):
            phi[m]-=phi[m]//p
assert sum(phi[12289:])==35700300
with open('results/trends/totals.csv') as rows:
    for row in csv.DictReader(rows):
        assert sum(phi[2:int(row['N'])+1])==int(row['count'])
PY
