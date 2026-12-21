# Check the halfway test and the cylinder averages

[Halfway](../present/halfway.md) · [The proof](../present/rational_questions.md)
· [The finite approximation](../present/finite_pull.md)

Run [Cut.lean](Cut.lean) from `space/lean/ReasonSpace`. The result on programs
uses terminating runs, with arbitrary state and no uniform upper bound on the
number of questions. The reduction from a geometric construction is in
[the bracket argument](../present/rational_questions.md#keep-two-histories).

```sh
lake env lean ../../../physics/gravity/notes/checks/Cut.lean
```

[Download this Markdown](https://raw.githubusercontent.com/mkanat/axioms/main/physics/gravity/notes/checks/cut.md)
and run both blocks with Python 3.13 and NumPy 2.5.5.

````sh
awk '/^```python$/ {p=1; next} /^```$/ {p=0} p' cut.md | python3 -
````

## How close is the chord?

For $n\le r\le n+1$ with $n\ge1$, join the two end values of $1/(r+d)$ linearly
in $x=r^2$. The result is

$$
Y_d(x)=\frac1{n+d}-\frac{x-n^2}{(n+d)(n+1+d)(2n+1)} .
$$

For $d\ge0$, subtraction gives

$$
0\le (r+d)Y_d(r^2)-1=
\frac{(r-n)(n+1-r)(r+2n+1+d)}{(n+d)(n+1+d)(2n+1)}
\le\frac{3}{8n^2}.
$$

Use $(r-n)(n+1-r)\le1/4$ and $r\le n+1$ in the numerator. The last inequality
then follows by multiplication. The Lean file checks these bounds and the
opposite ordering of the two pulls inside an interval.

For the halfway test the threshold in squared speed is $1-2d/(r+d)$. Thus the
approximation $1-2dY_d$ lowers the threshold by at most $3d/(4n^2(r+d))$. The
new comparison can turn a yes into a no, never the reverse. For any fixed
nonzero margin a fine enough subdivision resolves it. Finer subdivisions needn't
settle an exact tie.

For $n=2$ in the
[cutoff family](../present/halfway.md#where-does-halfway-stop-fitting) the test
strength parameter is $d=15/34$. That index is independent of the chord interval
index. Try the 10,000 squared separations $1+3i/10001$ for $1\le i\le10000$. At
spacings $1,1/2,1/4,1/16,1/256$ we find 1,073, 124, 39, 4 and 0 differences.
These are tests on rational data. Every arithmetic comparison used to select the
chord and evaluate the new threshold reduces to a comparison of $x$ with a
rational number.

```python
from fractions import Fraction as Q


def trial_sign(x, d):
    b = x * (4 - x) ** 2 - d * d * (4 + x) ** 2
    return (b > 0) - (b < 0)


def chord_sign(x, d, j):
    # r in [1,2). With spacing 1/2**j compare in units of that spacing.
    scale = 2**j
    low, high = scale, 2 * scale
    while high > low + 1:
        middle = (low + high) // 2
        if x * scale**2 >= middle * middle:
            low = middle
        else:
            high = middle
    D = d * scale
    a = low + D
    offset = x * scale**2 - low**2
    upper = scale * (1 / a - offset / (a * (a + 1) * (2 * low + 1)))
    y = 1 - 2 * d * upper - x / 4
    return (y > 0) - (y < 0)


d = Q(15, 34)
for j in [0, 1, 2, 4, 8]:
    counts = [0, 0]
    for i in range(1, 10001):
        value = Q(10001 + 3 * i, 10001)
        s = trial_sign(value, d)
        ans = chord_sign(value, d, j)
        assert ans <= s
        counts[int(ans == s)] += 1
    print(j, counts[0], "out of", sum(counts), "differ")
```

## What the cylinders average

For $d=0$ above, choose a physical gap $h$ in millimeters. Every element in the
two
[rings of cylinders](../laboratory/atom_experiments.md#reproducing-the-estimate)
is at least $R=49.95$ millimeters from the axis. For actual radius $s\ge R$ and
$h<R$, $\lfloor s/h\rfloor\ge(R-h)/h$. The absolute error in the approximation
to $1/s$ is therefore bounded by

$$
E=\frac3{8R}\left(\frac{h}{R-h}\right)^2.
$$

The axial pull integrated over one vertical line is a difference of two
potentials. After dividing by height $H$ and taking positive normalized averages
over the disks and flights the error is at most $2E/H$ per platform per flight.
In 2014 the subtraction combines two flights, two platforms and two settings. In
2015 it combines weights $1,-2,1$ on two platforms. Both have sum of absolute
weights eight. Each final error is at most $\epsilon=16E/H$.

Let $S>0$ be the smooth 2014 denominator and $q$ the smooth ratio of magnitudes.
If $\epsilon<S$, subtract the two quotients to get

$$
|\Delta q|\le\frac{(1+q)\epsilon}{S-\epsilon}.
$$

The bound on each cylinder contribution is analytic. We use numerical estimates
$S\simeq7.47426\times10^{-5}$ per square millimeter in the stated normalization
and $q\simeq1.018456$ in this last expression. We use the
[inferred heights](../laboratory/reading_the_cylinders.md) rounded to whole
millimeters and the flight model of the earlier calculation. The
[experimental sources](../verification.md#where-to-find-the-measurements) are
unchanged. The quadrature orders 28, 48 and 64 test convergence of the coarser
spacing examples. The 30 mm result varies by about $0.00002$ across these
orders. For the smaller spacings we give the bound without trying to resolve
each interval on the quadrature grid.

```python
from math import sqrt

import numpy as np
from numpy.polynomial.legendre import leggauss

R, H, d = 49.95, 150.11, 309.8


def height_potential(r, gap):
    if not gap:
        return 1 / r
    n = np.floor(r / gap)
    assert n.min() >= 1
    return (1 / n - ((r / gap) ** 2 - n**2) / (n * (n + 1) * (2 * n + 1))) / gap


def responses(order, drop, gap):
    x, w = leggauss(order)
    radius = R * (1 + x) / 2
    angle = np.pi * (1 + x) / 2
    rings = R * np.array([2, 2 * sqrt(3)])[:, None, None]
    lateral2 = (
        rings**2 + radius[:, None] ** 2 + 2 * rings * radius[:, None] * np.cos(angle)
    ).ravel()
    disk = (w * radius / R)[:, None] * w[None, :] / 2
    area = np.tile(disk.ravel() / 2, 2)
    u = np.r_[x - 1, x + 1] / 2
    weights = np.tile(w, 2) * (1 - abs(u)) / 2

    def plane(z, apex):
        path = drop * (u - apex) ** 2
        results = []
        for part in np.array_split(z, len(z)):
            height = part[:, None, None] + path[None, :, None]
            bottom = height_potential(np.sqrt(lateral2 + (height - H / 2) ** 2), gap)
            top = height_potential(np.sqrt(lateral2 + (height + H / 2) ** 2), gap)
            average = ((bottom - top) * area).sum(axis=2) / H
            results.extend((average * weights).sum(axis=1))
        return np.array(results)

    z = np.array([40, 261, -74, 377])
    change = plane(z, 6 / 160) - plane(z - 328, 6 / 160)
    first = abs(change @ np.array([1, 1, -1, -1]))

    def relative(z):
        apex = -5 / 160
        return (plane(z - d, apex) - 2 * plane(z, apex) + plane(z + d, apex)) / first

    return first, abs(relative(np.array([35.0, 221.0])).sum())


first, ratio = responses(32, 125, 0)
print("reference", first, ratio)
for gap in [30, 10, 4, 1, 0.1, 0.01]:
    error = 3 / (8 * R) * (gap / (R - gap)) ** 2
    E = 16 * error / H
    bound = E * (1 + ratio) / (first - E) if E < first else float("inf")
    # Switch to the analytic bound for the smallest spacings.
    if gap >= 1:
        values = [responses(n, 125, gap)[1] for n in (28, 48, 64)]
        print(gap, bound, values)
    else:
        print(gap, bound)
```
