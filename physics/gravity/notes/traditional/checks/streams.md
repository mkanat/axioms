# Motion records in exact arithmetic

> **[Traditional physics and experiments](../README.md)** · The exact arithmetic
> checks a chosen law of motion for streams.

[Same speed](../galaxies/same_speed.md) · [Local test](../galaxies/streams.md) ·
[Keeping motions](../galaxies/keeping_motion.md)

Use Python 3.13 with its standard library. Run both blocks together. From a
checkout of the repository, in the directory of this note, run

````sh
awk '/^```python$/ {inside=1; next} /^```$/ {inside=0} inside' streams.md | python3 -
````

## Find the motions

The elimination checks the signs of all pivots. A zero diagonal in a positive
semidefinite matrix forces the whole corresponding row to vanish, so we also
check that. Each removal checks the rank again, and we verify the recombined
matrix against the input. The examples include trace differences as small as
$10^{-15}$. Of 512 admissible inputs the counts by rank, starting at zero, were
40, 42, 50, 71 and 309. Four deliberately invalid cases must fail.

```python
from fractions import Fraction as Q
from itertools import combinations_with_replacement
from random import Random

axes = range(4)


def zero():
    return [[Q(0)] * 4 for _ in axes]


def dot(a, b):
    return sum(x * y for x, y in zip(a, b, strict=True))


def tensor(streams):
    c = zero()
    for e, v in streams:
        assert e > 0 and dot(v, v) < 1
        u = [Q(1), *v]
        for i in axes:
            for j in axes:
                c[i][j] += e * u[i] * u[j]
    return c


def trace_gap(c):
    return c[0][0] - sum(c[i][i] for i in range(1, 4))


def rank_if_psd(c):
    assert all(c[i][j] == c[j][i] for i in axes for j in axes)
    rank = 0
    for i in axes:
        if c[i][i] < 0 or (not c[i][i] and any(c[i])):
            raise ValueError("Failed positive semidefinite test")
        if c[i][i]:
            rank += 1
            c = [
                [c[j][k] - c[j][i] * c[i][k] / c[i][i] for k in axes]
                for j in axes
            ]
    return rank


def unpack(c):
    c = [list(map(Q, row)) for row in c]
    target = c
    r = rank_if_psd(c)
    if r and trace_gap(c) <= 0:
        raise ValueError("Not a sum of massive motions")
    out = []
    for remaining in range(r, 0, -1):
        rho, *j = c[0]
        if remaining == 1:
            e, v = rho, [x / rho for x in j]
        else:
            i = next(i for i in range(1, 4) if rho * c[i][i] > c[i][0] ** 2)
            w = [c[i][h] - c[i][0] * c[0][h] / rho for h in range(1, 4)]
            d = w[i - 1]

            def trial(t):
                p = [x + t * y for x, y in zip(j, w, strict=True)]
                return (rho**2 - dot(p, p)) / (rho + t**2 * d)

            lo, hi = Q(0), Q(1)
            while trial(hi) > 0:
                hi *= 2
            while True:
                t = (lo + hi) / 2
                val = trial(t)
                if val >= trace_gap(c):
                    lo = t
                elif val <= 0:
                    hi = t
                else:
                    break
            e = rho**2 / (rho + t**2 * d)
            v = [(x + t * y) / rho for x, y in zip(j, w, strict=True)]
        out.append((e, v))
        b = tensor([(e, v)])
        c = [[c[i][h] - b[i][h] for h in axes] for i in axes]
        assert rank_if_psd(c) == remaining - 1
        assert remaining == 1 or trace_gap(c) > 0
    assert len(out) == r and c == zero() and tensor(out) == target
    return out


def diag(*entries):
    c = zero()
    for i, x in enumerate(entries):
        c[i][i] = Q(x)
    return c


def projected(c):
    p = [row.copy() for row in c]
    for i in axes:
        p[i][i] += (-1 if i == 0 else 1) * trace_gap(c) / 4
    return p


def verify(c):
    out = unpack(c)
    assert rank_if_psd(projected(c)) == (4 if out else 0)
    return len(out)


print("Full rank", unpack(diag(4, 1, 1, 1)))
bad = diag(1, Q(1, 8), 0, 0)
bad[0][1] = bad[1][0] = Q(1, 2)
for c in (bad, diag(1, 1, 0, 0), diag(1, -1, 1, 1), diag(-1, 1, -1, -1)):
    try:
        unpack(c)
    except ValueError:
        continue
    raise AssertionError("Invalid source accepted")
counts = [0] * 5
for values in combinations_with_replacement(range(6), 3):
    for extra in (1, Q(1, 10**15)):
        counts[verify(diag(sum(values) + extra, *values))] += 1
rng = Random(841)
for n in range(10):
    for _ in range(40):
        sample = []
        for _ in range(n):
            v = [Q(rng.randrange(-9, 10), 16) for _ in range(3)]
            sample.append((Q(rng.randrange(1, 100), rng.randrange(1, 71)), v))
        counts[verify(tensor(sample))] += 1
print("Cases at ranks 0 to 4", counts)
```

## Construct indistinguishable histories

For the two expanding boxes the first three entries of each output must agree.
The fourth moments are $4125168/21125$ and $27648/125$. Only the displayed
doubling estimates use floating point.

Use integer powers as dictionary keys for the terms of the determinants. Build
the minors by adding one row at a time. Check equality of the inventory at every
velocity and of every specified moment at every occupied place and tick by
transporting the resulting counts directly. For three ticks and powers zero
through two, ten velocities suffice. The signed difference occupies 33,600
position and velocity pairs at tick zero and gives 33,600 different energy
readings at tick one. These are examples for the proof. There is no claim that
these counts are minimal.

```python
from collections import defaultdict
from math import lcm, sqrt


def homogeneous(example):
    n = sum(w for w, v, E in example)
    for w, v, E in example:
        assert (1 - v * v) * E**2 == 1

    def moment(k):
        return sum(w * E * v**k for w, v, E in example)

    later = sum(w * E * sqrt(1 - 3 * v**2 / 4) for w, v, E in example)
    return n, moment(0), moment(2), moment(4), later / moment(0)


a = homogeneous([(448, Q(3, 5), Q(5, 4)), (65, Q(12, 13), Q(13, 5))])
b = homogeneous([(189, Q(0), Q(1)), (324, Q(4, 5), Q(5, 3))])
print("Two boxes", a, b)
assert a[:3] == b[:3] == (513, 729, Q(1728, 5))
assert a[3] != b[3] and a[4] > b[4]


def example(k, m):
    # Keep a dictionary of powers for each minor of the growing matrix.
    ncols = k * (m + 1) + 1
    cols = range(ncols)
    t = [Q(1, d) for d in reversed(range(2, ncols + 2))]
    v = [2 * q / (1 + q**2) for q in t]
    E = [(1 + q**2) / (1 - q**2) for q in t]
    assert all(E[i] ** 2 * (1 - v[i] ** 2) == 1 for i in cols)
    scale = lcm(*(s.denominator for s in v))
    d = [int(scale * s) for s in v]
    ticks = range(1 - k, 1)
    powers = range(m + 1)
    minors = {(): {0: Q(1)}}
    for n in ticks:
        for ell in powers:
            new = defaultdict(lambda: defaultdict(Q))
            for ids, poly in minors.items():
                for i in cols:
                    if i in ids:
                        continue
                    a = v[i] ** ell * (-1) ** sum(j > i for j in ids)
                    obj = new[tuple(sorted((*ids, i)))]
                    for b, q in poly.items():
                        obj[b + n * d[i]] += a * q
            minors = new

    difference = defaultdict(Q)
    for i in cols:
        ids = tuple(j for j in cols if j != i)
        for b, val in minors[ids].items():
            x = (-1) ** i * val / E[i]
            difference[b, i] += x
            difference[b + 1, i] -= x
    multiplier = lcm(*(x.denominator for x in difference.values()))
    counts = [(b, i, x * multiplier) for (b, i), x in difference.items() if x]
    assert all(c.denominator == 1 for _, _, c in counts)
    for i in cols:
        assert sum(c for b, j, c in counts if j == i) == 0

    def compare(n, ell):
        residual = defaultdict(Q)
        for b, i, c in counts:
            residual[b + n * d[i]] += c * E[i] * v[i] ** ell
        return sum(x != 0 for x in residual.values())

    assert all(compare(n, ell) == 0 for n in ticks for ell in powers)
    assert compare(1, 0) > 0
    print(k, m, ncols, len(counts), compare(1, 0))


print("Past ticks, highest power, velocities, occupied signed entries, differences next")
for k, m in [(1, 2), (2, 2), (3, 1), (3, 2), (4, 1), (5, 0)]:
    example(k, m)
```
