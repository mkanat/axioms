# Check the moving step

[Two drawings](../propagation/one_moving_step.md) ·
[Spatial calculation](../propagation/twice_the_track.md) ·
[Empty space](../field/empty_at_every_mark.md) ·
[Measurements](../field/fast_source.md) ·
[Source details](../verification.md#one-moving-step)

## Algebra

Run the [Lean proofs](Track.lean) from `space/lean/ReasonSpace`.

```sh
lake env lean ../../../physics/gravity/notes/checks/Track.lean
```

They cover the four updates in the enlarged drawing, the split of the total,
uniqueness at each positive order, the first moment, the layer denominator,
strict nesting along a line, the two refinement identities, propagation of the
end terms, the weights of the spatial comparison and the calculation with one
body at rest. They don't prove the assumptions about propagation, apparatus or
scattering.

[Download this Markdown](https://raw.githubusercontent.com/mkanat/axioms/main/physics/gravity/notes/checks/track.md)
and run the Python blocks in order. They use Python 3.13 with the standard
library.

````sh
awk '/^```python$/ {p=1; next} /^```$/ {p=0} p' track.md | python3 -
````

## Carry a segment

Use the coefficients of $\exp(t\boldsymbol b\cdot\boldsymbol x)$ through degree
12 in $t$. Start only from the totals. Solve for one new coefficient at a time,
then compare the answers with the sum of powers. Advance each launched segment
by the original three-mark rule. Compare the resulting three-square sum with the
two end terms.

Reproduce [the collision](../field/one_collision.md) at ages 1, 2, 3, 7 and 11.
Compare the outgoing tracks with the straight continuations of the incoming
ones. In each case subtract the contributions of the actual bodies at the
observation mark. This removes everything except the signal from the join.

Two deliberate errors check the signs. Increasing just the first departing
weight by one must give total $-1$. Reversing just its velocity keeps the total
zero but gives first moment $105/2$ along the outgoing axis at age seven. The
last checks at signal speed use the polynomial formula at a removable zero. They
say nothing about defining a rest frame at that speed.

```python
from fractions import Fraction as R
from functools import cache
from math import factorial

degree = 12


def series(fn):
    return tuple(R(fn(j)) for j in range(degree + 1))


def scale(x, s):
    return tuple(x * t for t in s)


def add(*args):
    return tuple(map(sum, zip(*args, strict=True)))


def sub(x, y):
    return add(x, scale(-1, y))


def mul(x, y):
    return series(lambda j: sum(x[i] * y[j - i] for i in range(j + 1)))


def dot(x, y):
    return sum(a * b for a, b in zip(x, y, strict=True))


zero = series(lambda j: 0)


def shift(x, n):
    return (zero[:n] + x)[: degree + 1]


@cache
def launch(b, v):
    a, q2 = dot(b, v), dot(b, b)
    z = series(lambda j: R(a**j, factorial(j)))
    w = series(lambda j: R((-a) ** j, factorial(j)))
    c = series(lambda j: R(q2 ** (j // 2), factorial(j)) if j % 2 == 0 else 0)
    f = back = series(lambda j: R(j == 0, 2))
    # Solve one new coefficient at a time with all higher coefficients zero.
    for j in range(1, degree + 1):
        d = 4 * 2**j - 3
        start = add(scale(2, mul(c, f)), mul(z, add(f, back)))[j]
        end = add(scale(2, mul(c, back)), mul(w, add(f, back)))[j]
        f = f[:j] + ((d * start + end) / (d * d - 1),) + f[j + 1 :]
        back = back[:j] + ((start + d * end) / (d * d - 1),) + back[j + 1 :]
    exact = series(
        lambda j: R(
            sum(a ** (j - 2 * i) * q2**i for i in range(j // 2 + 1)), factorial(j + 2)
        )
    )
    assert f == exact
    assert back == tuple((-1) ** j * x for j, x in enumerate(f))
    return z, w, c, f, back


@cache
def track(b, v, age):
    a, q2 = dot(b, v), dot(b, b)
    z, w, c, f, back = launch(b, v)
    old, now = zero, f
    for k in range(1, age):
        nxt = sub(scale(2, mul(c, now)), old)
        if k == 1:
            nxt = add(nxt, mul(z, back))
        old, now = now, nxt
    # Twice the three-square sum divided by 16πe for this track.
    footprint = scale(a * a - q2, shift(now, 2))

    def tip(m):
        return series(
            lambda j: R(q2 ** (j // 2) * (a if j % 2 else 1) * m**j, factorial(j))
        )

    assert footprint == sub(mul(z, tip(age - 1)), tip(age))
    return footprint


def view(b, pair, m):
    # Subtract the uninterrupted moving-source result on the incoming line.
    # One term at the observed mark is the actual body. Subtract that too.
    readings = []
    for weight, v in pair:
        z = launch(b, v)[0]
        factor = series(lambda j: j == 0)
        total = zero
        for age in range(m, 0, -1):
            total = add(total, mul(factor, track(b, v, age)))
            factor = mul(factor, z)
        readings.append(scale(weight, sub(total, factor)))
    return add(*readings)


x, y, z = (tuple(R(i == j) for i in range(3)) for j in range(3))


def pair(d):
    return [(R(25, 4), scale(R(3, 5), d)), (R(39, 4), scale(R(-5, 13), d))]


for b in (x, y, z, (2, -3, 4), (1, 1, -1)):
    for m in (1, 2, 3, 7, 11):
        base = view(b, pair(x), m)
        assert sub(view(b, pair(y), m), base) == zero
        # Add one unit of energy to the first departing track.
        extra = pair(y)
        extra[0] = (extra[0][0] + 1, extra[0][1])
        bad = sub(view(b, extra, m), base)
        assert bad[:2] == (-1, -m * b[1] * R(3, 5))
        # Reverse one velocity without changing the energy.
        flip = pair(y)
        flip[0] = (flip[0][0], scale(-1, flip[0][1]))
        bad = sub(view(b, flip, m), base)
        assert bad[:2] == (0, m * b[1] * R(15, 2))
        if b == y and m == 7:
            print("reversed at seven", *bad[:2])

# Even the tangent case has finite coefficients.
for v in (x, y, z):
    for b in (v, (2, 1, 3)):
        track(b, v, 5)
print("degree", degree, "segments", track.cache_info().currsize, "all checks passed")
```

## The photographs

Let $M$ be the weight at rest and $e$ the moving weight before the collision.
Write $e_1,e_2$ for the outgoing weights and use $\boldsymbol p=e\boldsymbol v$
for each momentum. The speed law gives $|\boldsymbol p|^2=e^2-M^2$. Let
$p=|\boldsymbol p|$ for the incoming moving body. From
$|\boldsymbol p-\boldsymbol p_1|^2=e_2^2-M^2$ and $e_1+e_2=e+M$,

$$
p_{1\parallel}=\frac{(e+M)(e_1-M)}{p},\qquad
p_{2\parallel}=\frac{(e+M)(e_2-M)}{p}.
$$

Subtract the first squared parallel component from $e_1^2-M^2$ to get the common
transverse magnitude squared,

$$
p_\perp^2=\frac{2M(e_1-M)(e_2-M)}{e-M}.
$$

Divide by the product of the parallel components. This gives
$\tan\theta\tan\phi=2M/(e+M)$ for a nondegenerate two-body turn. The check uses
the three measured columns of [Champion](https://doi.org/10.1098/rspa.1932.0108)
with angles in degrees. We take the first 14 events together and also give
all 15. We don't use the author's calculated angles. His incoming speeds are
rounded and carry one or two percent errors. The observed opening has quoted
uncertainty $0.5^\circ$ for tracks 9, 11, 12 and 14 and $1^\circ$ for the rest.
No independent Gaussian error model is assumed.

## Timings and beam

Use the two settings of [Bertozzi](https://doi.org/10.1119/1.1970770) with a
direct calorimeter measurement. The ratio of deflections for equal charge
cancels the conversion from deflection to heat. Treat the first run's speed as
the entry speed for the second, and use the paper's $0.3$ meters per nanosecond
for light in reproducing its timing convention.

For the absolute estimate in the
[beam proposal](https://arxiv.org/abs/2504.10942) use the conventional
laboratory value of $G$ from [CODATA](https://arxiv.org/abs/2409.03787), the SI
value of the speed of light and the stated average circulating power. The
impulse check integrates the transverse acceleration per unit $e$ after the
coordinate substitution $vt=r\sqrt{1-v^2}\tan\theta$.

```python
from math import atan, degrees, radians, sqrt, tan
from statistics import mean


def angle(v, theta):
    g = 1 / sqrt(1 - v * v)
    return theta + degrees(atan(2 / (1 + g) / tan(radians(theta))))


# Champion, Table I, p.634. The last event is separated in the table.
data = [
    (0.85, 20.0, 83.6),
    (0.83, 26.6, 81.2),
    (0.83, 31.4, 81.0),
    (0.82, 22.0, 84.1),
    (0.85, 22.2, 82.2),
    (0.83, 22.4, 82.1),
    (0.84, 23.4, 82.7),
    (0.90, 24.5, 79.6),
    (0.88, 35.4, 76.8),
    (0.85, 21.1, 82.7),
    (0.91, 36.9, 75.2),
    (0.93, 29.6, 72.5),
    (0.85, 21.8, 82.4),
    (0.82, 36.9, 80.6),
    (0.87, 24.7, 83.6),
]


def rms(y):
    return sqrt(mean(x * x for x in y))


for n in [14, 15]:
    error = [angle(v, t) - h for v, t, h in data[:n]]
    print(
        "Table I",
        n,
        round(rms(error), 4),
        round(max(map(abs, error)), 4),
        round(rms(90 - h for v, t, h in data[:n]), 4),
    )
print("fork 11", angle(*data[10][:2]))
print("fork 15", angle(*data[14][:2]))

# Bertozzi. Units match the article's c≈3×10^8 m/s.
low, high = 0.960, 0.987
ratio = 36.5 / 12.5
g = 1 / sqrt(1 - low**2)
g2 = 1 + ratio * (g - 1)
pred = sqrt(1 - 1 / g2**2)
tc = 8.4 / 0.3
print("speeds", pred, low * sqrt(ratio))
print("high flight, ns", tc / high, tc / pred, (1 / low + 7.4 / pred) / 0.3)
print("maximum for speed squared", (1 / low + 7.4 / (low * sqrt(ratio))) / 0.3)
print("illustrative beam", 4 * 6.67430e-11 * 3.8e12 / 299792458**3 / 0.001)


# Test the impulse by a bounded change of variable. Write
# u=v*t/(r*sqrt(1-v*v)), then u=tan(theta).
from math import cos, pi


def impulse(v, r, N):
    c = 1 - v * v
    value = 0.0
    for j in range(N):
        theta = pi * ((j + 0.5) / N - 0.5)
        t = tan(theta) * sqrt(c) * r / v
        jacobian = pi * r * sqrt(c) / (v * N * cos(theta) ** 2)
        value -= jacobian * (1 + v * v) * c * r / (v**2 * t**2 + c * r * r) ** 1.5
    return value / (-2 * (1 + v * v) / (v * r))


worst = max(
    abs(1 - impulse(v, r, 10000))
    for v in (0.01, 0.6, 0.99, 0.99999999)
    for r in (0.001, 1, 150)
)
print("impulse fractional error", worst)
assert worst < 5e-9
```
