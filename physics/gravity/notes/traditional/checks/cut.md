# Check the halfway test and the cylinder averages

> **[Traditional physics and experiments](../README.md)** · The rational
> comparison proof concerns finite questions. The cutoff and cylinder averages
> use a chosen field response.

[Halfway](../present/halfway.md) ·
[The proof](../../axioms/rational_questions.md) ·
[The finite approximation](../present/finite_pull.md)

Run [Cut.lean](../../checks/Cut.lean) from `space/lean/ReasonSpace`. The result
on programs uses terminating runs, with arbitrary state and no uniform upper
bound on the number of questions. The reduction from a geometric construction is
in
[the bracket argument](../../axioms/rational_questions.md#keep-two-histories).

```sh
lake env lean ../../../physics/gravity/notes/checks/Cut.lean
```

[Download this Markdown](https://raw.githubusercontent.com/mkanat/axioms/main/physics/gravity/notes/traditional/checks/cut.md)
and run all three blocks in order with Python 3.13 and NumPy 2.5.5.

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

## How small an error will do?

For
[simultaneous probes](../present/finite_pull.md#put-all-three-probes-in-one-drawing)
the aim is a finite update. We give a sufficient test that protects far more
comparisons than any one laboratory experiment makes. The experimental bound at
the end uses only the parts the apparatus can see.

Let $S$ be the set of distinct positive radii. Use one signal gap as unit.
Bracket all radii, halving the mesh on each round. The two ends for $x$ are
$l_x,u_x$. Let $d_{xy}$ be the distance between the two closed brackets for
$x,y$. We can compare their lengths to dyadic multiples of the signal gap with
[actual Collections](../../rules/the_last_two.md#what-if-the-source-is-falling).
For each $x$ keep the **first** $f(x)=1/u_x^3$ for which either

- $l_x=u_x$, or
- every $d_{xy}>0$ for $y\ne x$ and

$$
\boxed{\left(1-\left(\frac{l_x}{u_x}\right)^3\right)
\prod_{y\in S,\ y\ne x}\max\left(1,\frac{u_y}{d_{xy}}\right)
\le\frac{1}{1+u_x}.}
$$

Continue narrowing all brackets for the tests that remain. We choose the right
side by asking how much $1/u_x$ would change relative to itself if we went one
gap farther. This is an accuracy choice in the proposed Rule. The finite answers
that set the fractions may be obtained from the present distances each time they
are needed.

For any particular $x$, the product stays bounded once the brackets separate, as
the list is finite. The possible error tends to zero. Thus a passing round
exists. When the displacement is written using a rational strength, only
ordinary rational multiples of existing differences enter that Change.

## What the test protects

Write $g(x)=x f(x)$, with target $g_0(x)=1/x^2$. For a nonempty subset $T$ of
$S$, put

$$
W_x(T)=\prod_{y\in T,\ y\ne x}\frac{y}{y-x},\qquad
A_T(g)=\sum_{x\in T}W_x(T)\,xg(x).
$$

For two radii $a<b$, this equals $ab(g(a)-g(b))/(b-a)$. In general it is the
divided difference of order $|T|-1$ multiplied by the product of the radii and
the alternating sign $(-1)^{|T|-1}$. For equally spaced radii taking the next
difference means subtracting successive readings again and dividing by the total
span of the radii involved.

For the inverse square,

$$
A_T(g_0)=\sum_{x\in T}1/x .
$$

One radius gives the identity directly. For any two distinct $a,b\in T$, expand
the products to check

$$
(a-b)A_T(g)=a A_{T\setminus\{a\}}(g)-b A_{T\setminus\{b\}}(g).
$$

The sum of reciprocals satisfies exactly the same recursion.

Now $|W_x(T)|$ is at most the product in the test. Each factor included is
bounded by the corresponding one in that product, and each omitted factor is
replaced by at least one. For $m=\min T$,

$$
\begin{aligned}
|A_T(g)-A_T(g_0)|
&\le \sum_{x\in T}\frac{|W_x(T)|}{x}|x^3f(x)-1|\\
&\le \frac{1}{1+m}\sum_{x\in T}\frac1x.
\end{aligned}
$$

Hence every one of these differences has the right sign, however close the
distinct radii are. The test doesn't ask for a measurement of any derivative at
a point.

For two probes use their unit directions $u,v$ toward the source. The squared
difference of two pulls of lengths $p,q$ is

$$
|pu-qv|^2=(p-q)^2+pq|u-v|^2.
$$

Apply the equation to the two errors. The first term uses the two-radius
estimate. The second uses the two individual estimates. If the radii agree, the
first term is zero for both the exact and approximate calculations. The vector
error is at most $1/(1+m)$ times the exact vector difference in magnitude. For
several sources one should add the absolute error bounds before allowing for
cancellations.

[ProbeList.lean](../../checks/ProbeList.lean) checks the subset identity, the
error test and sign, the vector inequality and the cancellation of each pair's
contributions to the changes of total linear and angular momentum. The physical
interpretation, bracketing procedure and termination argument are in the notes.

```sh
cd space/lean/ReasonSpace
lake env lean ../../../physics/gravity/notes/checks/ProbeList.lean
```

## Check the releases and the return trip

The release examples include radii $2^{1/4}(1+jh)$ for $j=0,1,2$ and
$h=10^{-1},10^{-6},10^{-24},10^{-100}$. The test program can generate exact
answers to all the bracket questions by using fourth powers. The Rule does not
receive those powers. In the last example 666, 667 and 666 halvings suffice. We
check the signs and bounds before printing any rounded ratios. The ratio for the
second difference with $h=10^{-6}$ is about 0.904. Protecting a sign still
allows a noticeable size error at these short distances.

For the return trip we use four bodies in three directions. Treat each position
as the decoded reading of a body. Test balance and turning about each axis with
exact fractions on every tick. This is a check of the update, independent of
whether the example's chosen strengths describe any actual body.

For the earlier cylinder calculation use the same minimum separation $R=49.95$
mm and now write $h$ for the signal gap in millimeters. The error in the
vertical contribution of a source element per unit strength is at most
$R^{-2}h/(R+h)$. This holds for **any** list containing that separation. It
carries through the positive normalized mass and flight averages. Use
$\epsilon=8h/[R^2(R+h)]$ in the quotient bound above. At $h=10^{-6}$ mm we get
$1.734\times10^{-6}$ for the absolute change of the ratio. The calculation
compares the two Rules on the same geometry. It doesn't bound errors in that
geometry, the discretization of the cylinders, or changes in the flight paths
themselves.

```python
from fractions import Fraction as Fr
from itertools import combinations
from math import isqrt


# Supply a comparison oracle using fourth powers for the test data.
# The Rule itself asks only about actual lengths and multiples of one gap.
def brackets(r4, j):
    den = 1 << j
    value = r4 * den**4
    k = isqrt(isqrt(value.numerator // value.denominator))
    return Fr(k, den), Fr(k + (k**4 != value), den)


def radial_table(powers):
    table = {}
    keys = sorted(set(powers))
    assert keys and all(x > 0 for x in keys)
    stage = 0
    while len(table) < len(keys):
        bounds = {x: brackets(x, stage) for x in keys}
        for x in keys:
            if x in table:
                continue
            l, u = bounds[x]
            if l == u:
                table[x] = (1 / u**3, stage)
                continue
            error = 1 - (l / u) ** 3
            for y in keys:
                if x == y:
                    continue
                a, b = bounds[y]
                gap = max(l - b, a - u)
                if gap <= 0:
                    break
                error *= max(1, b / gap)
            else:
                if (1 + u) * error <= 1:
                    table[x] = (1 / u**3, stage)
        stage += 1
    return [table[x] for x in powers]


def differences(seq):
    row = list(seq)
    while row:
        yield row
        row = [a - b for a, b in zip(row, row[1:])]


def compare_radial(scale, h, n, radical=2):
    # Each radius is a rational times the positive fourth root of "radical".
    radii = [scale + j * h for j in range(n)]
    table = radial_table([radical * r**4 for r in radii])
    model = [r * w for r, (w, j) in zip(radii, table, strict=True)]
    target = [1 / r**2 for r in radii]
    ratios = []
    for x, y in zip(differences(model), differences(target), strict=True):
        for a, b in zip(x, y, strict=True):
            assert a > 0
            if len(x) == n:
                assert a**4 * radical**3 <= b**4
            # Absolute error in a difference must be at most the fraction
            # 1/(1+scale), a rational upper bound on 1/(1+minimum radius).
            e = 1 / (1 + scale)
            assert (1 - e) ** 4 <= (a / b) ** 4 * radical**3 <= (1 + e) ** 4
        ratios.append(float(x[0] / y[0]) * radical**0.75)
    print("radii", n, "levels", [j for _, j in table], "ratios", ratios)
    return model


sample = [Fr(80 + i, 60) for i in range(3)]
together = radial_table([r**4 for r in sample])
alone = [radial_table([r**4])[0] for r in sample]
for choices in (alone, together):
    steps = [r * t[0] for r, t in zip(sample, choices)]
    print(
        "sixtieths",
        [j for _, j in choices],
        list(map(float, steps)),
        float(steps[0] - 2 * steps[1] + steps[2]),
    )
compare_radial(Fr(4, 3), Fr(1, 60), 3, 1)

for digits in (1, 6, 24, 100):
    a = compare_radial(Fr(1), Fr(1, 10**digits), 3)
compare_radial(Fr(1), Fr(1, 10**6), 6)
compare_radial(Fr(10**30), Fr(1, 1000), 3)
compare_radial(Fr(1, 3), Fr(1, 3), 4, 1)
print(
    "same point alone and with two neighbors",
    radial_table([Fr(2)]),
    radial_table([Fr(2), Fr(2) * Fr(11, 10) ** 4, Fr(2) * Fr(12, 10) ** 4])[0],
)


# Two readings per body. Check the complete reversible update with no
# rounded coordinates. Common positive strength per unit weight is fixed
# only for this arithmetic test.
def plus(x, y, s=1):
    return tuple(a + s * b for a, b in zip(x, y, strict=True))


def step(old, here, masses):
    pairs = list(combinations(range(len(here)), 2))
    dx = [plus(here[j], here[i], -1) for i, j in pairs]
    table = radial_table([sum(z * z for z in x) ** 2 for x in dx])
    new = [plus(plus(x, x), y, -1) for x, y in zip(here, old, strict=True)]
    for (i, j), x, (w, _) in zip(pairs, dx, table, strict=True):
        new[i] = plus(new[i], x, w * masses[j])
        new[j] = plus(new[j], x, -w * masses[i])
    return new


def conserved(x, y, masses):
    P = [
        sum(m * (v[i] - u[i]) for m, u, v in zip(masses, x, y, strict=True))
        for i in range(3)
    ]
    J = [
        sum(
            m * (u[i] * v[j] - u[j] * v[i])
            for m, u, v in zip(masses, x, y, strict=True)
        )
        for i, j in combinations(range(3), 2)
    ]
    return P, J


pos = [(0, 0, 0), (1, 1, 0), (1, 0, 1), (2, 0, 1)]
prev = [plus(v, (i, -1, i * i), Fr(1, 30)) for i, v in enumerate(pos)]
masses = [Fr(i, 10000) for i in (13, 1, 5, 8)]
initial = prev, pos
start = conserved(prev, pos, masses)
for _ in range(18):
    prev, pos = pos, step(prev, pos, masses)
    assert conserved(prev, pos, masses) == start
for _ in range(18):
    prev, pos = step(pos, prev, masses), prev
assert (prev, pos) == initial
print("eighteen steps reversed")

# Original cylinder geometry. The gap is an estimate to stress the
# approximation. No conversion from counts to kilogram enters the ratio.
for gap in (1e-4, 1e-6, 1e-9):
    eps = 8 / R**2 * gap / (R + gap)
    print("gap in mm, bound on change of ratio", gap, eps * (1 + ratio) / (first - eps))
```
