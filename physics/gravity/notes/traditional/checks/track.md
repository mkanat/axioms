# Check the moving step

> **[Traditional physics and experiments](../README.md)** · The checks assume a
> moving-source response and a law for what reaches a receiver.

[Two drawings](../../rules/one_moving_step.md) ·
[Spatial calculation](../propagation/twice_the_track.md) ·
[Empty space](../field/empty_at_every_mark.md) ·
[Measurements](../field/fast_source.md) ·
[Source details](../verification.md#one-moving-step)

[Run the checks](#algebra) · [Move the receiver](#move-the-receiver) ·
[Light as a source](#light-as-a-source) · [Both bodies move](#both-bodies-move)
· [Four pairs of ends](#four-pairs-of-ends) · [Two collisions](#two-collisions)

## Algebra

Run the [moving step](../../checks/Track.lean),
[arrival](../../checks/Arrival.lean), [receiver](../../checks/Receive.lean),
[flash](../../checks/Flash.lean), [pair](../../checks/Balance.lean) and
[endpoints](../../checks/Ends.lean) proofs from `space/lean/ReasonSpace`.

```sh
lake env lean ../../../physics/gravity/notes/checks/Track.lean
lake env lean ../../../physics/gravity/notes/checks/Arrival.lean
lake env lean ../../../physics/gravity/notes/checks/Receive.lean
lake env lean ../../../physics/gravity/notes/checks/Flash.lean
lake env lean ../../../physics/gravity/notes/checks/Balance.lean
lake env lean ../../../physics/gravity/notes/checks/Ends.lean
```

They cover the four updates in the enlarged drawing, the split of the total,
uniqueness at each positive order, the first moment, the layer denominator,
strict nesting along a line, the two refinement identities, propagation of the
end terms, the weights of the spatial comparison and the calculation with one
body at rest. They don't prove the assumptions about propagation, apparatus or
scattering. The arrival proofs cover the share at each lag, the quadratic under
the square root, joining the pieces of the receiver's trip and two examples.

[Download this Markdown](https://raw.githubusercontent.com/mkanat/axioms/main/physics/gravity/notes/traditional/checks/track.md),
[receiver.py](../../checks/receiver.py), [balance.py](../../checks/balance.py)
and [four_ends.py](../../checks/four_ends.py) into the same directory. From that
directory run the Python blocks in order. They use Python 3.13 with the standard
library.

````sh
awk '/^```python$/ {p=1; next} /^```$/ {p=0} p' track.md | python3 -
````

In a checkout, run the same command from
`physics/gravity/notes/traditional/checks` with `PYTHONPATH=../../checks`
exported so Python can import the three helpers.

## Compare four rows

For
[the same comparison at both ends](../../rules/one_moving_step.md#what-if-sending-and-receiving-use-the-same-comparison),
write $v_x$ for a pattern at offset $x$, with $\langle v_x,v_y\rangle=g(x-y)$.
Then $g$ is even, $g(0)=1$, and for $0\le a\le1$ the share passed to the next
step is $p(a)=1-g(a)=g(1-a)$. Since the squared length of $v_a-v_0$ is $2p(a)$,
the share is nonnegative. The same holds for its complement. We didn't have to
require either sign.

Lay down $N$ consecutive copies, starting at $x$. Add them to make a row
$B_x=\sum_{i=0}^{N-1}v_{x+i}$. If $0\le k<N$ is a whole number and $0\le a\le1$,

$$
\langle B_x,B_{x+k+a}\rangle
=(N-k)g(a)+(N-k-1)g(1-a)=N-k-p(a).
$$

Only the two nearest copies can contribute. The **change** of a row on shifting
it is $D_x(a)=B_{x+a}-B_x$. It has squared length $2p(a)$, independent of $N$.

Compare two changes, with $0\le a\le b\le1$. For $1\le k<N$, the four offsets in
the product are $k+b-a$, $k-a$, $k+b$ and $k$. Substitution gives

$$
\langle D_0(a),D_k(b)\rangle
=p(b)-p(a)-p(b-a)=d.
$$

With both shifts equal this is zero. So the $N-1$ later changes $D_k(b)$ are
mutually perpendicular. Their sum has squared length $(N-1)2p(b)$. Its product
with the first change is $(N-1)d$. Cauchy–Schwarz gives

$$
\boxed{(N-1)d^2\le4p(a)p(b).}
$$

In the drawing $N=4$, $a=1/4$, $b=1/2$. Squaring the lengths and normalizing
would give $p(a)=1/10$, $p(b)=1/2$, $d=3/10$. The left side would be $27/100$
and the right side $20/100$.

Any nonzero $d$ fails at some finite $N$. Thus $p$ adds on this interval. It
agrees with the identity on rationals since $p(1)=1$, and nonnegative increments
keep it between the values on any two bounding rationals. This proves $p(a)=a$.
[Gates.lean](../../checks/Gates.lean) does the last part by doubling a proposed
discrepancy until it is too large. The calculation checks the new comparison
hypothesis independently of the
[scaling argument](../propagation/twice_the_track.md#how-a-receiver-adds-the-changes).

```sh
lake env lean ../../../physics/gravity/notes/checks/Gates.lean
```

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

## Test both ends of the receiving step

For [two moving steps](../propagation/twice_the_track.md#two-moving-steps)
compare two calculations of $\delta\phi/(\chi e_A e_P)$. One uses the six
squares, a quadratic and the triangle. The other follows each signal directly in
the original drawing, bisects to find when it catches the receiver and adds the
responses with Simpson's rule. Test the example, the two stationary shares and
1,575 pairs of steps in three dimensions. Of these, 324 have positive overlap,
including 49 coasting together and 79 with a light receiver. The largest
absolute discrepancy in phase factor was below $1.5\times10^{-11}$ in this run.
These are numerical checks away from contact with the source.

```python
from fractions import Fraction as Fr
from math import log1p, sqrt
from itertools import product


def dot3(x, y):
    return sum(a * b for a, b in zip(x, y, strict=True))


def shift(x, y, u=1):
    return tuple(a + u * b for a, b in zip(x, y, strict=True))


def square(t, x):
    return t * t - dot3(x, x)


def readings(x, v, h, d):
    # A at the origin, B at v, P at x and Z at x + h.
    z = shift(x, h)
    a, b, c = square(d, x), square(d - 1, shift(x, v, -1)), square(1, v)
    m, n, s = square(d + 1, z), square(d, shift(z, v, -1)), square(1, h)
    assert c > 0 and s >= 0 and d >= 0
    p, q = Fr(a - b + c, 2), Fr(m - n - a + b, 2)

    def clip(start, f, finish):
        if start < 0:
            return 1.0
        if f >= 0:
            return 0.0
        if finish <= 0:
            return 1.0
        slope = finish - f - s
        return float(-2 * f) / (sqrt(slope**2 - 4 * s * f) + float(slope))

    u, t = clip(d, a, m), clip(d - 1, b, n)
    assert u <= t
    if u == t:
        return u, t, 0.0

    def root(y):
        return sqrt((p + q * y) ** 2 - c * (a + (m - a - s) * y + s * y * y))

    w = sqrt(q * q - c * s)
    if w == 0:
        value = (t - u) / root(u)
    else:
        length = w * (t - u)
        value = log1p(2 * length / (root(u) + root(t) - length)) / w
    return u, t, float(2 * q * q - c * s) * value


def direct(x, v, h, d):
    x, v, h = (tuple(map(float, y)) for y in (x, v, h))

    def arrival(j):
        def reached(y):
            return d + y - j >= sqrt(
                sum((a + y * b - j * g) ** 2 for a, b, g in zip(x, h, v))
            )

        if reached(0.0):
            return 0.0
        if not reached(1.0):
            return 1.0
        lo, hi = 0.0, 1.0
        for _ in range(60):
            mid = (lo + hi) / 2
            if reached(mid):
                hi = mid
            else:
                lo = mid
        return hi

    u, t = arrival(0), arrival(1)
    if t == u:
        return u, t, 0.0
    c = 1 - dot3(v, v)
    # Transform the trial duration and spatial travel into the drawing
    # in which the source stays at the origin.
    dt = (1 - dot3(v, h)) / sqrt(c)
    dx2 = dt * dt - 1 + dot3(h, h)

    def integrand(y):
        r = shift(shift(x, h, y), v, -(d + y))
        radius = sqrt(dot3(r, r) + dot3(r, v) ** 2 / c)
        return sqrt(c) * (dt * dt + dx2) / radius

    N = 160
    value = sum(
        (1 if j in (0, N) else 4 if j % 2 else 2) * integrand(u + (t - u) * j / N)
        for j in range(N + 1)
    )
    return u, t, value * (t - u) / (3 * N)


zero = (0, 0, 0)
run = (Fr(3, 5), 0, 0)
example = readings((Fr(11, 5), 0, 0), zero, run, 2)
print("away", example)
assert (
    max(abs(a - b) for a, b in zip(example, (0.5, 1.0, 34 / 15 * log1p(3 / 25))))
    < 1e-14
)
for d in range(8):
    share = readings((Fr(13, 4), 0, 0), zero, zero, d)[2] * 13 / 4
    assert abs(share - max(0, 1 - abs(d - 3.25))) < 1e-14

velocities = [
    zero,
    run,
    (-Fr(4, 5), 0, 0),
    (0, Fr(2, 5), Fr(2, 5)),
    (Fr(1, 3), Fr(2, 3), -Fr(1, 3)),
]
receivers = velocities + [(1, 0, 0), (0, -Fr(3, 5), Fr(4, 5))]
positions = [
    (Fr(i, 5), Fr(j, 5), Fr(k, 5))
    for i, j, k in [(11, 1, 6), (-7, 12, 3), (2, -4, 12), (0, 0, 17), (7, 7, 7)]
]
active = same = flash = 0
errors = [0.0, 0.0, 0.0]
for args in product(positions, velocities, receivers, range(9)):
    x, v, h, d = args
    trial = readings(*args)
    if trial[2]:
        active += 1
        same += v == h
        flash += dot3(h, h) == 1
    errors = [max(err, abs(f - g)) for err, f, g in zip(errors, trial, direct(*args))]
print("active, coasting together, light", active, same, flash)
print("worst errors at start, end, in phase", errors)
assert active > 0 and same > 0 and flash > 0 and max(errors) < 1e-9
```

## Move the receiver

[Receiver calculation](../propagation/twice_the_track.md#move-the-receiver) ·
[Finite Rule](../../checks/receiver.py) ·
[What the telescopes could resolve](moving_pull.md#compare-the-radio-phases)

[Receive.lean](../../checks/Receive.lean) checks the finite series identity,
radial coefficient, combination of endpoint weights, front substitution,
longitudinal cancellation, numbers for the turn and the error bound on a ray. It
assumes the field and the interval bounds. It doesn't verify the Python.

Here $x$ starts at $A$ and ends at $P$. The program receives a comparison
function and the age of the source step. The test supplies an independent
numerical integration with 256 subintervals of the smooth acceleration and a
separate term at each crossing. It uses the radial unit vector directly. For the
phase we use the logarithm in the preceding check. `minimum_bits=64` requests a
finer result for testing only.

For 1,400 combinations with $1\le d\le8$, 324 had positive overlap and five more
had a first arrival at the last mark. The latter have zero change of position.
The ordinary Rule finished 326 of these 329 trials at 16 places and three at 32.
The largest Euclidean discrepancies between the **finer** calculation and
integration were $8.7\times10^{-12}$ for the step and $2.6\times10^{-11}$ for
the displacement, rounded up. The difference from the ordinary Rule was less
than 0.112 times its error allowance in every case. These are numerical checks.

```python
from receiver import update


def oracle(x, v, w):
    xx, vv, ww = dot3(x, x), dot3(v, v), dot3(w, w)
    xv, xw, vw = dot3(x, v), dot3(x, w), dot3(v, w)
    assert vv <= 1 and ww <= 1

    def ask(j, y, r):
        a = (
            vv
            if j == 2
            else ww
            if j == 3
            else xx + 2 * y * xw + y * y * ww + j * (vv - 2 * xv - 2 * y * vw)
        )
        r = r * r
        return int(a > r) - int(a < r)

    return ask


def advance(x, v, w, d, minimum=1):
    *result, delay, _, n = update(d, oracle(x, v, w), minimum_bits=minimum)
    X, u = shift(x, v, -d), shift(w, v, -1)

    def vector(a, b):
        return tuple(a * p + b * q for p, q in zip(X, u, strict=True))

    return vector(*result[:2]), vector(*result[2:]), delay, n


def smooth_test(x, v, w, d):
    # Independent direct integration of the acceleration away from the two fronts.
    # Test positions are kept away from a trajectory through a source.
    def at(j, y):
        return shift(shift(x, v, -j), w, y)

    def arrived(j, y):
        return (d - j + y) ** 2 >= dot3(at(j, y), at(j, y))

    def when(j):
        if arrived(j, 0):
            return 0.0
        if not arrived(j, 1):
            return 1.0
        lo, hi = 0.0, 1.0
        for _ in range(55):
            y = (lo + hi) / 2
            if arrived(j, y):
                hi = y
            else:
                lo = y
        return hi

    if not arrived(0, 1) or arrived(1, 0):
        return (0.0,) * 6
    a, b = when(0), when(1)
    turns = [not arrived(0, 0), arrived(1, 1)]
    x, v, w = [tuple(map(float, l)) for l in (x, v, w)]
    c, q = 1 - dot3(v, v), 1 - dot3(w, v)
    u = shift(w, v, -1)
    S = 2 * q * q / c - (1 - dot3(w, w))
    h = 4 * q / c

    def length(z):
        return sqrt(dot3(z, z))

    def local(y):
        r = shift(shift(x, w, y), v, -(d + y))
        k = dot3(r, v) / c
        H = shift(r, v, k)
        R = sqrt(dot3(r, H))
        return R, H, k

    def bulk(y):
        R, H, k = local(y)
        h1 = dot3(H, u)
        return [
            (h * h1 * e - S * (g - k * f)) / R**3
            for e, f, g in zip(u, w, H, strict=True)
        ]

    def pair(F, y):
        return [*F, *((1 - y) * f for f in F)]

    total = [0.0] * 6
    for j, y in enumerate([a, b]):
        if turns[j]:
            r = at(j, y)
            N = tuple(e / length(r) for e in r)
            amp = S / (1 - dot3(N, w))
            change = [
                (1 - 2 * j) * (amp * (e - f) - h * g) / local(y)[0]
                for e, f, g in zip(w, N, u, strict=True)
            ]
            total = shift(total, pair(change, y))
    n = 256
    for i in range(n + 1):
        y = a + (b - a) * i / n
        coef = 1 if i == 0 or i == n else 4 if i % 2 else 2
        total = shift(total, pair(bulk(y), y), coef * (b - a) / (3 * n))
    return total


# Split a stationary line at arrival. The two front terms must cancel
# within the combined error of the two finite operations.
r0 = (3, 0, 0)
a, b, t, _ = advance(r0, zero, zero, 3, 64)
c, e, f, _ = advance(r0, zero, zero, 2, 64)
assert abs(a[0] - Fr(2, 9)) < Fr(1, 10**15)
assert abs(c[0] + Fr(1, 3)) < Fr(1, 10**15) and e == zero and f == 0
assert abs(b[0] + Fr(1, 18)) < Fr(1, 10**15)
# No response after departure or before arrival.
for age in [1, 4, 5]:
    assert advance(r0, zero, zero, age) == (zero, zero, 0, 0)

tested = 0
errors = [0.0] * 6
bits = {}
boundaries = 0
for x, v, h, d in product(positions, velocities, receivers, range(1, 9)):
    K, L, T, n = advance(x, v, h, d)
    if n == 0:
        continue
    tested += 1
    bits[n] = bits.get(n, 0) + 1
    if dot3(shift(x, h), shift(x, h)) == (d + 1) ** 2:
        boundaries += 1
        assert L == (0, 0, 0)
    k, fine_l, t, _ = advance(x, v, h, d, 64)
    truth = smooth_test(x, v, h, d)

    def norm(j):
        return sqrt(sum(float(i) ** 2 for i in j))

    e = [norm(shift(j, a, -1)) for j, a in [(truth[:3], k), (truth[3:], fine_l)]]
    f = [norm(shift(j, a, -1)) * (d + 1) ** 3 for j, a in [(K, k), (L, fine_l)]]
    e.append(abs(readings(x, v, h, d)[2] / sqrt(1 - dot3(v, v)) - float(t)))
    f.append(float(abs(t - T) * (d + 1) ** 3))
    errors = [max(g, b) for g, b in zip(errors, e + f, strict=True)]
print("trials", tested, "at endpoint", boundaries, "precision", bits, "errors", errors)
assert (
    tested == 329 and boundaries == 5 and max(errors[:3]) < 1e-9 and max(errors[3:]) < 1
)


# Check both longitudinal identities for a light trial.
def verify_light(x, v, w, d):
    c = 1 - dot3(v, v)
    q = 1 - dot3(v, w)

    def field(y):
        pos = shift(x, w, y)
        if square(d + y, pos) < 0 or square(d + y - 1, shift(pos, v, -1)) >= 0:
            return 0.0
        r = shift(pos, v, -d - y)
        return float(2 * q * q / c) / sqrt(dot3(r, r) + dot3(v, r) ** 2 / c)

    K, L, average, _ = advance(x, v, w, d, 64)
    return max(
        abs(float(dot3(K, w)) - field(0) + field(1)),
        abs(float(dot3(L, w)) - field(0) + average),
    )


light_err = max(
    verify_light(x, v, h, d)
    for x, v, h, d in product(positions, velocities, receivers, range(1, 9))
    if dot3(h, h) == 1
)
print("light", light_err)
assert light_err < 1e-12


```

### The first arrival after the turn

Compare just the two outgoing tracks with straight continuation. Use the
[example in the drawing](../propagation/moving_pull.md#now-let-the-source-turn).
The prior history is identical. There are four terms of age $r-1$ with sum of
absolute strengths $28/5$. The total absolute error is at most $28/(5r^3)$. At
$r=6$ the computed change for the stationary probe is already slightly different
from zero. At $r=10^9$ the $x$ and $z$ components for light along $x$ both give
1.47692308 after multiplication by $r$.

```python
# Collision at the origin at time 0. Compare turning to continuing
# straight. Only the outgoing tracks can differ at the first arrival.
def crossed(r, w):
    d = r - 1
    P = shift((0, 0, r), w, -1)
    value = zero
    for f, mass in [(Fr(3, 5), 1), (-Fr(5, 13), Fr(9, 5))]:
        for v, sign in [((0, f, 0), 1), ((f, 0, 0), -1)]:
            K, L, delay, _ = advance(P, v, w, d)
            assert L == zero and delay == 0
            value = shift(value, K, sign * mass)
    return value


for r in [6, 100, 10**9]:
    for w, sign in [(zero, 0), ((1, 0, 0), 1), ((0, 1, 0), -1)]:
        k = crossed(r, w)
        goal = shift(w, (0, 0, 1)) if sign else zero
        diff = shift(k, goal, -sign * Fr(96, 65 * r))
        assert dot3(diff, diff) <= (Fr(28, 5 * r**3)) ** 2
        print("arrives", r, w, [float(r * a) for a in k])


```

### An input with an irrational squared distance

Let the closest distance be $h=k\sqrt[4]{2}$ gaps. At the start of a light step
the position relative to the stationary source is $(-1/2,h,0)$. It ends at
$(1/2,h,0)$ before applying the correction. The length test below works by
squaring twice with the signs checked first. Only comparison answers reach the
Rule.

The two coasting pieces should give transverse change $-2/[h\sqrt{h^2+1/4}]$ per
unit strength and half that for displacement. The net longitudinal change of the
step should vanish. The checks use rational bounds for these answers. The four
trials finished at 16, 32, 128 and 1,024 binary places. The last decimal
printout is just for reading.

```python
# A stationary source. X=(-1/2,h,0), w=(1,0,0).
# h=k times the positive fourth root of 2. Its square is irrational.
def crossing(k):
    def ask(j, y, r):
        if j in (2, 3):
            speed = j - 2
            return (speed > r) - (speed < r)
        z = r * r - (y - Fr(1, 2)) ** 2
        return 1 if z < 0 else (2 * k**4 > z * z) - (2 * k**4 < z * z)

    # Find the active pieces by actual endpoint comparisons.
    d = 1
    while ask(0, 0, d) > 0:
        d *= 2
    lo = 0
    while d > lo + 1:
        mid = (d + lo) // 2
        if ask(0, 0, mid) > 0:
            lo = mid
        else:
            d = mid
    parts = [update(i, ask) for i in (d - 1, d)]
    kx, ku, lx, lu = (sum(p[j] for p in parts) for j in range(4))
    tol = Fr(1, d**3) + Fr(1, (d + 1) ** 3)
    # Verify zero longitudinal kick, and the symmetry of the displacement.
    assert abs(ku - kx / 2) <= tol
    # Compare the transverse kick and displacement with their analytic
    # results using rational enclosures even at very large distances.
    from math import isqrt

    t = 2 ** (10 * k.bit_length() + 40)
    a = isqrt(2 * t * t)

    def product_bound(q):
        rsq = Fr(q * k * k, t)
        rad = isqrt(int((rsq + Fr(1, 4)) * t * t))
        return rsq * Fr(rad, t), rsq * Fr(rad + 1, t)

    target = [-2 / product_bound(a)[0], -2 / product_bound(a + 1)[1]]
    for val in target:
        assert abs(kx - val) * 2 * k <= tol
        assert abs(lx - val / 2) * 2 * k <= tol
    print(
        "flyby",
        k,
        "bits",
        [p.bits for p in parts],
        "kick scaled by h squared",
        float(kx * k**3) * 2**0.75,
    )


for k in [1, 11, 10**9, 10**44]:
    crossing(k)
```

### Carry a light step through a whole flight

Keep the
[unperturbed trial](../propagation/twice_the_track.md#repeat-the-calculation-for-a-light-ray)
and accumulate its two corrections. At each end of a receiving step find the
youngest source record whose front has arrived. If these records have ages $a$
and $b$ **at their respective ends**, use the segments of ages $b-1$ through $a$
at the start. They include a new arrival at the last mark.

Compare with applying the triangle formula once to the whole flight,
initializing with the local speed correction in both cases. This check uses
ordinary floating arithmetic for the whole flight. Separately, at each step
compare the accumulated loss of longitudinal distance and the accumulated phase
delay in exact rational arithmetic. Use `err` to include the initial speed error
and the step allowances through this mark. After $N$ steps the disagreement
should be at most $(N+1)$ times `err`.

We used four source velocities, three distances of closest approach and 12, 60
or 120 steps. In the 12 trials the greatest fraction of this allowance used at
any mark was under 0.004. The duration here counts signal gaps. These are tests
of the formulas, with the supplied source line covering the whole flight.

```python
from math import atanh


def whole(X, v, w, n):
    # No fronts on the complete coasting line. Here the receiver step
    # has length n instead of one. Use this only for numerical checking.
    X, v, w = [tuple(map(float, t)) for t in (X, v, w)]
    c = 1 - dot3(v, v)
    q = 1 - dot3(w, v)
    u = shift(w, v, -1)
    last = shift(X, u, n)

    def radius(z):
        return sqrt(dot3(z, z) + dot3(v, z) ** 2 / c)

    r, s = radius(X), radius(last)
    t = n / (r + s)
    z = (t * q) ** 2 / c
    f = atanh(sqrt(z)) / sqrt(z)
    g = (1 / (1 - z) - f) / (2 * z)
    a = 2 * t / ((r + s) * (1 - z))
    b = 4 * t**3 * q * g / c
    E = 2 * q * q / c
    h = 4 * q / c

    def edge(x):
        return shift(zero, shift(x, u, -dot3(v, x) / c), -E * a / radius(x))

    k = shift(shift(edge(X), edge(last)), u, h * (1 / r - 1 / s))
    d = shift(shift(zero, edge(X), n), u, h * (n / r - 2 * t * f) - E * b)
    return shift(k, w, -E / r), shift(d, w, -n * E / r), E * 2 * t * f


def first_age(x, v):
    # x is measured from the source at this date in the coasting drawing.
    def arrived(d):
        r = shift(x, v, d)
        return dot3(r, r) <= d * d

    a, b = 0, 1
    while not arrived(b):
        b *= 2
    while b > a + 1:
        mid = (a + b) // 2
        if arrived(mid):
            b = mid
        else:
            a = mid
    return b


def flight(X, v, w, n):
    assert dot3(w, w) == 1
    r = X
    u = shift(w, v, -1)
    velocity = movement = zero
    total = err = Fr(0)
    bits = 0
    worst = Fr(0)
    last = first_age(r, v)
    for j in range(n):
        dx = dv = zero
        end = first_age(shift(r, u), v)
        assert 1 <= end - 1 <= last
        for d in range(end - 1, last + 1):
            x = shift(r, v, d)
            value = update(d, oracle(x, v, w))
            assert value.bits > 0
            bits = max(bits, value.bits)
            step_error = Fr(1, (1 + d) ** 3)
            if j == 0 and d == last:
                velocity = shift(zero, w, -value.start)
                err += step_error
            err += step_error
            dv = shift(shift(dv, r, value.speed_x), u, value.speed_u)
            dx = shift(shift(dx, r, value.move_x), u, value.move_u)
            total += value.delay
        movement = shift(shift(movement, velocity), dx)
        velocity = shift(velocity, dv)
        disagreement = abs(dot3(movement, w) + total)
        assert disagreement <= (j + 2) * err
        worst = max(worst, disagreement / ((j + 2) * err))
        r = shift(r, u)
        last = end
    k, l, t = whole(X, v, w, n)

    def size(x, y):
        return sqrt(sum((float(a) - b) ** 2 for a, b in zip(x, y)))

    assert size(velocity, k) < float(err) + 1e-11
    assert size(movement, l) < n * float(err) + 1e-10
    assert abs(float(total) - t) < float(err) + 1e-11
    return bits, float(worst), float(abs(dot3(movement, w) + total)), float(total)


w = (1, 0, 0)
for v in (zero, run, (Fr(-4, 5), 0, 0), (0, Fr(3, 5), 0)):
    for h, n in ((3, 12), (17, 60), (1000, 120)):
        # Move closest passage to the middle in the direction of u.
        X = shift((0, 0, h), shift(w, v, -1), -Fr(n, 2))
        print("flight", v, h, n, flight(X, v, w, n))
```

## Light as a source

[Two ends](../propagation/twice_the_track.md#light-as-a-source) ·
[The star left behind](../propagation/moving_pull.md#what-if-the-source-sends-out-light)
· [Rule](../../checks/receiver.py) · [Proof](../../checks/Flash.lean)

Continue from [the receiver tests](#move-the-receiver). Use four directions of a
unit-speed source with the same positions, receivers and ages. Integrate the
interior acceleration separately with Simpson's rule, adding the switch of the
full field at each actual crossing. The numerical integral doesn't use the
endpoint reduction.

- 252 of 1,120 combinations reach the receiver during the step. Of these, 234
  give a positive delay. There are 64 with a light receiver, including 15 with
  matching velocities. Four first arrivals fall on the last mark. The categories
  overlap.
- At a minimum of 64 binary places the largest discrepancies in step,
  displacement and delay are $4.1\times10^{-11}$, $3.0\times10^{-11}$ and
  $1.7\times10^{-12}$, rounded up. The ordinary calculation differs from this
  finer answer by less than 0.035 of its allowance. For light receivers both
  projections along the trial have residuals below $5\times10^{-19}$.

```python
# Repeat the numerical integration using a unit-speed source directly.
def integrate_ray(x, v, w, d):
    def arrived(j, y):
        return square(d - j + y, shift(shift(x, v, -j), w, y)) >= 0

    def cut(j):
        if arrived(j, 0):
            return 0.0
        if not arrived(j, 1):
            return 1.0
        lo, hi = 0.0, 1.0
        for _ in range(57):
            y = (lo + hi) / 2
            if arrived(j, y):
                hi = y
            else:
                lo = y
        return hi

    x, v, w = [tuple(map(float, l)) for l in (x, v, w)]
    a, b = cut(0), cut(1)
    q = 1 - dot3(v, w)
    u = shift(w, v, -1)

    def gap(y):
        return d + y - dot3(v, shift(x, w, y))

    def pair(F, y):
        return [*F, *[(1 - y) * t for t in F]]

    value = [0.0] * 7
    for j, y, front in [(0, a, not arrived(0, 0)), (1, b, arrived(1, 1))]:
        if front:
            pos = shift(shift(x, v, -j), w, y)
            N = [z / sqrt(dot3(pos, pos)) for z in pos]
            k = 2 * q * q / (1 - dot3(N, w))
            dv = [
                (1 - 2 * j) * (k * (wi - ni) - 4 * q * ui) / gap(y)
                for wi, ni, ui in zip(w, N, u, strict=True)
            ]
            value = shift(value, [*pair(dv, y), 0.0])
    # Differentiate the interior field. Use Simpson's rule on successive
    # intervals where the denominator grows by at most a factor of two.
    n = 512
    while a < b:
        stop = min(b, a + gap(a) / q) if q else b
        for i in range(n + 1):
            y = a + (stop - a) * i / n
            weight = (1 if i in (0, n) else 4 if i % 2 else 2) * (stop - a) / (3 * n)
            h = gap(y)
            change = [
                (2 * q * q * (vi - wi) + 4 * q * q * ui) / h**2
                for vi, wi, ui in zip(v, w, u, strict=True)
            ]
            value = shift(value, [*pair(change, y), 2 * q * q / h], weight)
        a = stop
    return value


def ray_tests():
    rays = [*receivers[-2:], (-Fr(3, 5), 0, Fr(4, 5)), (Fr(1, 3), Fr(2, 3), -Fr(2, 3))]
    counts = [0] * 5
    errors = [0.0] * 5
    for x, v, w, d in product(positions, rays, receivers, range(1, 9)):
        K, L, T, bits = advance(x, v, w, d)
        if not bits:
            continue
        k, l, t, _ = advance(x, v, w, d, 64)
        ref = integrate_ray(x, v, w, d)
        counts[0] += 1
        counts[1] += t > 0
        counts[2] += v == w
        counts[3] += dot3(w, w) == 1
        counts[4] += square(d + 1, shift(x, w)) == 0

        def size(z):
            return sqrt(sum(float(i) ** 2 for i in z))

        diffs = [
            size(shift(vec, num, -1)) for vec, num in ((k, ref[:3]), (l, ref[3:6]))
        ]
        diffs.append(abs(t - ref[-1]))
        diffs.append(
            max(size(shift(K, k, -1)), size(shift(L, l, -1)), abs(T - t)) * (d + 1) ** 3
        )

        def field(y):
            pos = shift(x, w, y)
            if square(d + y, pos) < 0 or square(d + y - 1, shift(pos, v, -1)) >= 0:
                return 0
            return 2 * (1 - dot3(v, w)) ** 2 / (d + y - dot3(v, pos))

        if v == w:
            assert (k, l, t) == (zero, zero, 0)
        if dot3(w, w) == 1:
            diffs.append(
                max(
                    abs(dot3(w, k) - field(0) + field(1)),
                    abs(dot3(w, l) - field(0) + t),
                )
            )
        else:
            diffs.append(0)
        errors = [max(e, float(a)) for a, e in zip(diffs, errors, strict=True)]
    print("light source", counts, errors)
    assert counts == [252, 234, 15, 64, 4]
    assert max(errors[:3]) < 1e-10 and errors[3] < 1 and errors[4] < 1e-15


ray_tests()
```

### A flash passing seven gaps away

Divide by the strength of the flash. Add two opposite rays of weight one half
and subtract a stationary source of weight one. Switch to the remnant's labels
at the crossing. With $u$ the tangent of half the angle to the first ray, try
$u=2^{-k}$ for $k=0,1,8,32,80,128$. The radial answer stays within
$6\times10^{-13}$ of $-1/7$. The transverse coefficient can be enormous. These
are derivatives at zero strength. Holding the strength fixed as the angle goes
to zero could take us outside the weak regime.

Next follow three flashes for four more marks each. Sum the contributions of the
individual source steps. In remnant labels we should coast with the initial
change of step and add just the difference in pull, $N/r^2$ outward per unit
lost. With $j$ marks elapsed that adds $jN/r^2$ to velocity and $j^2N/(2r^2)$ to
displacement. The largest component discrepancy was below $10^{-15}$.

Finally pass the end of one source step at lateral distance $h$. The two
arrivals occur at $\sqrt{1+h^2}-1$ and $h$ along the trial, giving a direct test
of the logarithm for ratios up to about $2^{129}$. The calculation needed up to
1,024 binary places.

[Flash.lean](../../checks/Flash.lean) checks the fixed-energy substitution, the
front direction, the weights from integrating by parts, cancellation at a split,
the change of labels and the sum of the radial changes for any finite list with
no ray aimed directly at the receiver. It assumes the interior field and
crossing Rule. It doesn't verify the program or the numerical quadrature.

```python
def flash(r, v):
    # Two opposite rays, equal energies adding to one in strength units.
    x = (r, 0, 0)
    rays = [v, tuple(-z for z in v)]

    def H(t, a):
        return Fr(t) - dot3(x, a)

    def local(t):
        return tuple(sum(a[i] / H(t, a) for a in rays) for i in range(3))

    def trial(t):
        h = [advance(x, a, zero, t, 64) for a in rays]
        removed = advance(x, zero, zero, t, 64)
        assert all(l == zero and not delay for _, l, delay, _ in h + [removed])
        k = shift(shift(zero, removed[0], -1), shift(h[0][0], h[1][0]), Fr(1, 2))
        return shift(k, local(r), -1), max(step[-1] for step in h)

    jump, n = trial(r - 1)
    # The two transverse components need not vanish.
    expect = shift(
        (Fr(1, r), 0, 0),
        tuple(sum((a[i] - int(i == 0)) / H(r, a) for a in rays) for i in range(3)),
    )
    diff = max(abs(j - y) for j, y in zip(jump, expect, strict=True))
    assert diff < Fr(1, 10**12) and expect[0] == -Fr(1, r)
    return jump, n, diff


def ray_repeated(r, v, count):
    from math import log

    x = (r, 0, 0)
    rays = [v, tuple(-z for z in v)]
    jump, _, _ = flash(r, v)
    step = jump
    loc = zero
    biggest = 0.0

    def H(t, a):
        return Fr(t) - dot3(x, a)

    def extra(t):
        return tuple(sum(a[i] / H(t, a) for a in rays) for i in range(3))

    step = shift(step, extra(r))
    for t in range(r, r + count):
        loc = shift(loc, step)
        for a, weight in [(rays[0], Fr(1, 2)), (rays[1], Fr(1, 2)), (zero, -1)]:
            # The source at time t is still too far to need an unfinished record.
            assert dot3(shift(x, a, -t), shift(x, a, -t)) > 1
            for j in range(t):
                k, l, _, _ = advance(shift(x, a, -j), a, zero, t - j, 64)
                step = shift(step, k, weight)
                loc = shift(loc, l, weight)
        q = t + 1 - r
        displacement = tuple(
            sum(a[i] * log(H(t + 1, a) / H(r, a)) for a in rays) for i in range(3)
        )
        for actual, pred in [
            (shift(step, extra(t + 1), -1), shift(jump, x, Fr(q, r**3))),
            (
                shift(loc, displacement, -1),
                shift(shift(zero, jump, q), x, Fr(q * q, 2 * r**3)),
            ),
        ]:
            biggest = max(
                biggest,
                max(float(abs(i - j)) for i, j in zip(actual, pred, strict=True)),
            )
    return biggest


for k in (0, 1, 8, 32, 80, 128):
    u = Fr(1, 1 << k)
    v = ((1 - u * u) / (1 + u * u), 2 * u / (1 + u * u), 0)
    j, bits, e = flash(7, v)
    print(
        "half-angle tangent exponent",
        k,
        "bits",
        bits,
        "jump",
        tuple(map(float, j)),
        float(e),
    )
worst = max(
    ray_repeated(7, v, 4)
    for v in [(0, 1, 0), (Fr(3, 5), Fr(4, 5), 0), (Fr(12, 13), 0, -Fr(5, 13))]
)
print("over 4 marks", worst)
assert worst < 1e-13

# At age 1 put the receiver a lateral distance h from the end B.
from math import log

for k in [1, 8, 32, 80, 128]:
    h = Fr(1, 1 << k)
    _, _, delay, n = advance((1, h, 0), (1, 0, 0), zero, 1, 64)
    err = abs(float(delay) - 2 * log((sqrt(1 + h * h) + 1) / h))
    print("miss exponent", k, "places", n, "delay", float(delay), "error", err)
    assert err < 1e-10
```

## Both bodies move

[Unequal pushes](../propagation/moving_pull.md#what-if-both-bodies-are-falling)
· [Derivation](../propagation/twice_the_track.md#both-bodies-move) ·
[Finite procedure](../../checks/balance.py) ·
[Algebra](../../checks/Balance.lean)

Use $X,v_1,v_2$ from the setup as a basis for the calculations. They may be
linearly dependent. Put body two at the origin at setup. The rates, transfer,
momentum shares and the vectors $Q_i$ are given per unit $\chi b_1 b_2$. The
motion corrections are per unit $\chi b_j$ with $j$ the other body.

[Balance.lean](../../checks/Balance.lean) checks the conversion of the
acceleration to momentum, the projection and symmetry identities, the
cancellation of terms in the four balances, the rational transfers and the
example at closest approach. It assumes the differential identities given in the
text. It doesn't certify the interval code.

For a second check, infer the momentum from the change in velocity alone. After
dividing through by the pair weight, its correction for body $i$ is

$$
k_i=\frac1{\sqrt{s_i}}\left(\boldsymbol K_i+
v_i\frac{v_i\cdot\boldsymbol K_i}{s_i}\right).
$$

At mark $t$ put $y_i=x_i(0)+t v_i$, $z_i=\boldsymbol L_i/\sqrt{s_i}$,
$p_i^*=k_i+S_i$ and $e_i^*=v_i\cdot p_i^*-A_i/2$. The corresponding
contributions to the four totals are

$$
\begin{aligned}
p_i^*,\qquad e_i^*,\qquad
&y_i\times p_i^*+z_i\times v_i-v_i\times Q_i,\\
&y_i e_i^*+z_i+Q_i-v_i(v_i\cdot Q_i)-t p_i^* .
\end{aligned}
$$

The errors in $k_i,z_i,Q_i,S_i,A_i$ are each at most $\eta_t$. For the sums of
the first two quantities multiply this by 4 and 5 respectively. For the last two
multiply by $2\sum_i |y_i|+4$ and $\tfrac52\sum_i|y_i|+4+4t$. We used unit
bounds on the speeds and on $I-v_i v_i^{\mathsf T}$. The first moment includes
the change in position.

We tried 144 encounters including bodies going together, a stationary body,
head-on motion and transverse passes. Check exchange of labels, split the trip
and verify exact cancellation of the signed momentum records. Check all ten
components again using the velocity and displacement. For 36 encounters compare
both bodies with the earlier receiver program, following 1,970 separate
contributions through their arrivals and departures.

- The ordinary calculation used at most 512 binary places. We compared with a
  second calculation dividing the error allowance by $2^{64}$. The largest
  discrepancy in the listed rates and vectors was under 0.029 times the ordinary
  allowance $\eta_t$. That is an absolute comparison.
- Using the finer calculation, the largest change among the ten components was
  below $6\times10^{-26}$ in the units above. The separate receiver used at
  least 128 binary places and its discrepancies in speed and position were below
  $10^{-16}$. The series can converge slowly even on a fine mesh.
- One more example uses an irrational squared distance. Four examples outside
  the stated domain check that the calculation stops and reports the problem.

Continue the [program above](#algebra).

```python
from math import isqrt, log
from random import Random
from balance import encounter


def norm3(v):
    return sqrt(dot3(v, v))


def neg(v):
    return tuple(-t for t in v)


def cross3(a, b):
    return tuple(a[j - 2] * b[j - 1] - a[j - 1] * b[j - 2] for j in range(3))


def combination(coefficients, base):
    return tuple(sum(a * b for a, b in zip(coefficients, col)) for col in zip(*base))


def compare_pair(base):
    def ask(i, j, k, r):
        a = combination((i, j, k), base)
        return int(dot3(a, a) > r * r) - int(dot3(a, a) < r * r)

    return ask


def measured(row, base):
    return (row.rate,) + tuple(
        combination(v, base) for v in (row.speed, row.move, row.share, row.arm)
    )


def totals(t, answer, base):
    # P, E, angular momentum and first moment of energy minus t P.
    total = turn = boost = zero
    energy = 0
    x, v, w = base
    for row, y, a in (
        (answer.first, shift(x, v, t), v),
        (answer.second, shift(zero, w, t), w),
    ):
        r, dv, dx, share, arm = measured(row, base)
        # Keep a rational bracket for the square root too. This is a
        # numerical check. The lower endpoint is used throughout.
        free2 = Fr(1) / (1 - dot3(a, a))
        free = Fr(isqrt((2**320 * free2.numerator) // free2.denominator), 2**160)
        dp = shift(dv, a, dot3(a, dv) * free2)
        p = shift(share, dp, free)
        e = dot3(a, p) - r / 2
        total = shift(total, p)
        energy += e
        turn = shift(
            shift(shift(turn, cross3(y, p)), cross3(dx, a), free), cross3(a, arm), -1
        )
        boost = shift(shift(shift(boost, y, e), dx, free), shift(arm, a, -dot3(a, arm)))
    return total + (energy,) + turn + shift(boost, total, -t)


def records(x, v, w, n):
    # Body v receives a continuous line of steps sent by w.
    u = shift(v, w, -1)
    dv = dx = zero
    count = 0
    last = first_age(x, w)
    for _ in range(n):
        end = first_age(shift(x, u), w)
        dx = shift(dx, dv)
        for d in range(end - 1, last + 1):
            k, l, delay, bits = advance(shift(x, w, d), w, v, d, 128)
            assert bits
            dv, dx = shift(dv, k), shift(dx, l)
            count += 1
        x = shift(x, u)
        last = end
    return dv, dx, count


def compare_encounter(base, n, with_records):
    x, v, w = base
    flip = (neg(x), w, v)
    ask = compare_pair(base)
    coarse = encounter(n, ask)
    other = encounter(n, compare_pair(flip))
    assert measured(coarse.first, base) == measured(other.second, flip)
    assert measured(coarse.second, base) == measured(other.first, flip)
    assert combination(coarse.transfer, base) == neg(combination(other.transfer, flip))
    begin = encounter(0, ask)
    mid = encounter(n // 2, ask)
    a, b = coarse.reactions(begin)
    for both, start, end in zip((a, b), mid.reactions(begin), coarse.reactions(mid)):
        assert both == shift(start, end)
    for row, old in ((coarse.first, begin.first), (coarse.second, begin.second)):
        a = shift(a, shift(row.share, old.share, -1))
    assert shift(a, b) == zero
    worst = 0
    fine = encounter(n, ask, extra_bits=64)
    for x1, x2 in ((coarse.first, fine.first), (coarse.second, fine.second)):
        tests = zip(measured(x1, base)[1:], measured(x2, base)[1:])
        worst = max(
            worst,
            float(abs(x1.rate - x2.rate) / coarse.error),
            *(norm3(shift(j, k, -1)) / float(coarse.error) for j, k in tests),
        )
    worst = max(
        worst,
        norm3(combination(shift(coarse.transfer, fine.transfer, -1), base))
        / float(coarse.error),
    )
    assert worst < 1
    count = 0
    if with_records:
        for row, (r, h, j) in ((fine.first, base), (fine.second, flip)):
            k, l, nn = records(r, h, j, n)
            count += nn
            for goal, actual in zip((k, l), measured(row, base)[1:3]):
                assert norm3(shift(goal, actual, -1)) < 1e-16
    initial = encounter(0, ask, extra_bits=64)
    residual = max(
        abs(i - j) for i, j in zip(totals(n, fine, base), totals(0, initial, base))
    )
    # A separate direct test of the error from using the rounded K.
    now, before = totals(n, coarse, base), totals(0, begin, base)
    for j, measure in enumerate((4, 4, 4, 5, 2, 2, 2, Fr(5, 2), Fr(5, 2), Fr(5, 2))):
        bound = measure * (coarse.error + begin.error)
        if j >= 4:
            radius = sum(norm3(y) for y in (shift(x, v, n), shift(zero, w, n)))
            extra = 4 * n if j >= 7 else 0
            bound = (measure * radius + 4 + extra) * coarse.error + (
                measure * norm3(x) + 4
            ) * begin.error
        assert abs(now[j] - before[j]) <= bound
    return coarse.bits, worst, float(residual), count


def pair_trials():
    rng = Random(8233)

    def speed():
        while True:
            a = tuple(Fr(rng.randrange(-16, 17), 16) for _ in range(3))
            if dot3(a, a) < 1:
                return a

    for j in range(144):
        n = 1 + j % 12
        v, w = speed(), speed()
        x = tuple(Fr(rng.randrange(-80, 81), 8) for _ in range(3))
        if j % 6 == 0:
            w = v
        if j % 6 == 1:
            w = zero
        if j % 6 == 2:
            v, w = (Fr(3, 5), 0, 0), (-Fr(5, 13), 0, 0)
            x = (-n - 4, 0, 0)
        if j % 6 == 3:
            w = neg(v)
        if j % 6 == 4:
            v, w = (0, Fr(3, 5), 0), (0, -Fr(5, 13), 0)
            x = (3, -Fr(n, 2), 0)
        while any(compare_pair((x, v, w))(1, t, -t, Fr(2)) <= 0 for t in range(n + 1)):
            x = shift(x, (4, 0, 0))
        yield compare_encounter((x, v, w), n, j < 36)


trials = list(pair_trials())
print(
    "encounters, bits, fraction, residual, contributing steps",
    len(trials),
    *map(max, list(zip(*trials))[:3]),
    sum(t[3] for t in trials),
)
assert max(t[2] for t in trials) < 1e-18


def irrational_pair(i, j, k, r):
    # X=(0,0,sqrt(9+sqrt(2))), v=(3/5,0,0), w=(0,-5/13,0).
    b = r * r - 9 * i * i - Fr(3 * j, 5) ** 2 - Fr(5 * k, 13) ** 2
    if b < 0:
        return 1
    return int(2 * i**4 > b * b) - int(2 * i**4 < b * b)


a = encounter(7, irrational_pair)
b = encounter(7, irrational_pair, extra_bits=64)
for row, other in zip((a.first, a.second), (b.first, b.second)):
    for vector, ref in zip((row.speed, row.move), (other.speed, other.move)):
        x, v, w = map(abs, shift(vector, ref, -1))
        assert 4 * x + v + w < a.error + b.error
print("irrational", a.bits, b.bits)

for x, v, w, n in [
    ((2, 0, 0), zero, zero, 0),
    ((7, 0, 0), (-Fr(3, 5), 0, 0), (Fr(3, 5), 0, 0), 5),
    ((3, 0, 0), (1, 0, 0), zero, 1),
    ((3, 0, 0), zero, zero, -1),
]:
    try:
        encounter(n, compare_pair((x, v, w)))
    except ValueError:
        continue
    raise AssertionError("outside the domain")
```

### Compare the published calculations

Use the two ordered contributions in
[Blanchet and Fokas](https://arxiv.org/abs/1806.08347). Their separate
denominators vanish for purely radial relative motion. The earlier checks
include that case directly. In 48 other geometries the largest Euclidean
discrepancy in the four components of energy and momentum together was below
$10^{-15}$ in floating arithmetic.

For the center of energy use the
[example](../propagation/twice_the_track.md#turning-and-the-center-of-energy)
with speeds $3/5$ and $5/13$, $b_2/b_1=9/5$. In
[Gralla and Lobo](https://arxiv.org/abs/2110.08681) the relative speed is $4/5$
and its Lorentz factor is $5/3$. The ratio inside their logarithm is
$(b_2+5b_1/3)/(b_1+5b_2/3)=13/15$. The bodies' outgoing longitudinal moment per
unit pair weight is $-(115/48)\log(13/15)$ and their incoming one is its
negative. Evaluate just the pair terms at large finite separation on the two
sides of the pass. There is no need to follow $10^8$ steps. At each end use the
current free positions as the setup and subtract the date times the pair
momentum in the original drawing.

[Locations, assumptions and limitations](../verification.md#balance-of-two-moving-bodies)

```python
def ordered(x, v, w):
    # One ordered pair in the two conservation formulas by Blanchet & Fokas.
    d = norm3(x)
    n = shift(zero, x, 1 / d)
    u = shift(v, w, -1)
    a = 1 / sqrt(1 - dot3(v, v))
    b = 1 / sqrt(1 - dot3(w, w))
    e = (1 - dot3(v, w)) * a * b
    dr, wn, wu = dot3(u, n), dot3(w, n), dot3(w, u)
    y = 1 + (b * wn) ** 2
    delta = dr * wn - wu
    den = (dot3(u, u) - dr**2) * y + (b * delta) ** 2
    z = shift(shift(zero, n, dr + b * b * wn * wu), u, -y)
    r = shift(z, w, b * b * dot3(z, w))
    first = (2 * e * e + 1) * a
    second = -4 * e * b
    third = (2 * e * e - 1) / (a * den)
    p = shift(shift(shift(zero, v, first), w, second), r, third)
    return tuple(
        k / (d * sqrt(y)) for k in (*p, first + second + third * b * b * delta)
    )


def published():
    rng = Random(7117)
    largest = 0
    for _ in range(48):
        x = (5, 2, 9)
        v, w = [tuple(Fr(rng.randrange(-8, 9), 16) for _ in range(3)) for j in range(2)]
        base = x, v, w
        goal = shift(ordered(x, v, w), ordered(neg(x), w, v))
        got = totals(0, encounter(0, compare_pair(base), extra_bits=64), base)[:4]
        largest = max(largest, norm3(shift(goal, got, -1)))
    assert largest < 1e-12
    print("energy and momentum", largest)
    # Longitudinal contribution to the boost at the ends of a flyby.
    v, w = (0, 0, Fr(3, 5)), (0, 0, -Fr(5, 13))
    for t in (-(10**8), 10**8):
        y1 = shift((3, 0, 0), v, t)
        y2 = shift(zero, w, t)
        base = (shift(y1, y2, -1), v, w)
        both = encounter(0, compare_pair(base), extra_bits=64)
        value = 0
        for y, a, row in ((y1, v, both.first), (y2, w, both.second)):
            f, _, _, p, arm = measured(row, base)
            value += (
                y[2] * (dot3(a, p) - f / 2) - t * p[2] + arm[2] - a[2] * dot3(a, arm)
            )
        # Add the contribution from the bodies in Gralla & Lobo.
        expected = -(t / abs(t)) * 115 / 48 * log(13 / 15)
        assert abs(value + expected) < 1e-13
        print(t, float(value), expected)


published()
```

## Four pairs of ends

[Derivation](../field/empty_at_every_mark.md#four-pairs-of-ends) ·
[Finite procedure](../../checks/four_ends.py) ·
[Algebra](../../checks/Ends.lean)

Repeat the check of [the moving receiver](#move-the-receiver), now with no
questions about intermediate positions. Use the notation of
[one pair of ends](../field/empty_at_every_mark.md#one-pair-of-ends). Here $v$
is the receiving step and $w$ the source step, so we swap them when calling the
earlier program. Let $i,j$ be the receiver and source endpoint indices, $d$ the
age of the first source end and $X_0=P-A$. Then

$$
T=d+i-j,\qquad X=X_0+i v-jw,\qquad
p=X-vT=X_0+(j-d)v-jw,\qquad u=v-w .
$$

In particular $p$ and $r$ are constant if we change $i$ alone. Per unit pair
weight, set $m=\sqrt s C=(2q^2-sc)/\sqrt c$. Use $f=1/(qY+ab+rh)$ and $g=1/h$
for $Y>0$. Set $f=g=0$ on the other side, including the boundary.

### Calculate the three outputs

For each corner form

$$
k=m\left[uYgf-p(a/r+bg)f\right]-\frac{4q}{\sqrt c}u g .
$$

This is the projected negative momentum including the velocity derivative of the
phase rate. In the receiver notation $\boldsymbol K=[k]$ per unit source
strength. For a massive receiver also compute $[R]$ per unit pair weight,
independently of rounding $\boldsymbol K$.

Write $\Delta$ for finish minus start on the **receiving** step, at either
source end. Use $F$ as in the
[phase](../field/empty_at_every_mark.md#one-phase-gives-both-changes).
Differentiate that expression with respect to $\lambda$ at fixed $z$, still
using unit pair weight. Define

$$
H=\frac{u}{\sqrt c}\Phi_\lambda-p\,mY f/r .
$$

It is $\sqrt s(I_3-vv^{\mathsf T})\partial_v\Phi$ at fixed ends. The two
remaining outputs are obtained by taking the value at $j=1$ minus that at $j=0$
of

$$
\text{delay}=\sqrt s\,\Delta\Phi,\qquad
\text{displacement}=-\Delta H-k_0.
$$

Here $k_0$ uses the first receiving end. The gradient of the phase at the second
receiving end cancels from the displacement.

### The light limit

Use the difference along a receiving step **before** taking the limit $s\to0$. A
finite change of trial velocity per unit source strength doesn't require a value
for the rest energy of light.

Now $a$ is constant on that side and $r=|a|$. In $\Delta k$, $a/r$ only
multiplies a difference of $f$ values. Use the sign of $a$. If it is uncertain
keep the whole interval $[-1,1]$. At exact zero $Y$ and $f$ are constant and the
product converges to zero. We exclude a trial riding the front throughout.

For delay, if $Y_0\le0$ use zero for both outputs. Otherwise let $l=1$ if
$Y_1>0$, and $l=Y_0/(2a)$ if the front arrives during this step. On the latter
branch $a>0$. Integrating $m/h$ over this much of the trial with the
[triangle formula](../propagation/twice_the_track.md#use-the-same-triangle)
gives the limit

$$
D=2m j_* F(q^2j_*^2),\qquad j_*=\frac{l}{h_0+h(l)} .
$$

For $Y>0$ put $B=(ah+rb)f$. For the reached side put $B=1$. Let $J=1/a$ if the
front arrives during this step and zero otherwise. The limiting displacement for
this source end is

$$
\begin{aligned}
u\left[\frac{2(B_0-B_1)+4q g_0}{\sqrt c}-D/q-mY_0g_0f_0\right]\\
{}-p\left[\frac m q
(J+\Delta(hf)+b_1\mathrm{sgn}(a)\Delta f)-m b_0g_0f_0\right].
\end{aligned}
$$

Subscripts on $b$ here denote its two endpoint projections. To check the first
line use $L=2\,\mathrm{artanh}(z\sqrt{(\lambda-1)/(\lambda+1)})$. Then
$\Phi=(2\lambda^2-1)L/\sqrt{\lambda^2-1}$ and at fixed $z$,
$\partial_\lambda L=\sinh L/(\lambda^2-1)$. For $Y>0$ we have
$\sinh L/\sqrt{\lambda^2-1}=B$. Thus $\Delta\Phi_\lambda/\sqrt c$ tends to
$D/q+2\Delta B/\sqrt c$. For the second line use $qYf/r=1/r-(h+ab/r)f$ on the
unreached side and $b_1=b_0+q$. The uncertain sign again multiplies $\Delta f$.

### Precision and results

Use the same [comparison input](#move-the-receiver) and allowance $1/(1+d)^3$ as
before. In an active case $|X_0|\le d+3$. For each coefficient triple with
widths $l_1,l_2,l_3$ test the midpoint error $[(d+3)l_1+l_2+l_3]/2$ against the
allowance. For the scalar outputs use half the interval width. These are per
contributing piece, in the units of that output. As before we need positive
denominators on the selected branches and converging series. Exact front ties
use integer gap comparisons.

[Ends.lean](../../checks/Ends.lean) checks the denominator, the projections, the
uniqueness argument given the scalar product bounds, the smooth derivative
projections, front limit coefficients, velocity conversion, phase identity,
light cancellation, splitting and the transverse contraction. It doesn't prove
convergence or verify Python.

Of the same 1,400 combinations 329 were active. For a finer comparison divide
the allowance by $2^{72}$ and use the earlier program with at least 128 binary
places. The largest discrepancy in velocity, displacement or delay was below
$10^{-29}$ in those units. The ordinary calculation needed at most 64 places.
Its discrepancies from the finer one, including the pair entry, were below 0.038
of the allowance. Also check the body contribution from $[R]$ in floating
arithmetic, the stationary pair of fronts and two light trials with $a=0$ at one
source end.

```python
from four_ends import change


def compare_ends(x, w, v, d):
    ask = oracle(x, w, v)
    base = (x, v, w)
    raw = change(d, ask)
    if raw.bits == 0:
        assert advance(x, w, v, d) == (zero, zero, 0, 0)
        return None
    trial = change(d, ask, extra_bits=72)
    full = combination(trial.speed, base)
    coarse = norm3(shift(combination(raw.speed, base), full, -1)) * (1 + d) ** 3
    k, move, delay, _ = advance(x, w, v, d, 128)
    err = norm3(shift(k, full, -1))
    err = max(
        err,
        norm3(shift(move, combination(trial.path.move, base), -1)),
        float(abs(trial.path.delay - delay)),
    )
    coarse = max(
        coarse,
        (1 + d) ** 3
        * norm3(combination(shift(trial.path.move, raw.path.move, -1), base)),
        float(abs(trial.path.delay - raw.path.delay)) * (1 + d) ** 3,
    )
    matter = trial.pair
    s, c = 1 - dot3(v, v), 1 - dot3(w, w)
    if matter is None:
        assert s == 0
        return raw.bits, err, coarse, 0
    # Independently correct the canonical momentum at the two ends.
    q = 1 - dot3(v, w)
    weight = (2 * q * q - s * c) / sqrt(s * c)
    p = combination(matter.momentum, base)
    assert raw.pair is not None
    coarse = max(
        coarse,
        (1 + d) ** 3 * norm3(shift(p, combination(raw.pair.momentum, base), -1)),
        float(abs(raw.pair.energy - matter.energy)) * (1 + d) ** 3,
    )

    def inverse(i):
        if ask(0, i, d + i) > 0 or ask(1, i, d + i - 1) <= 0:
            return 0
        z = shift(shift(x, v, i), w, -d - i)
        return 1 / sqrt(c * dot3(z, z) + dot3(w, z) ** 2)

    g = inverse(1) - inverse(0)
    h = shift(shift(zero, v, weight / s + 2 * c / sqrt(s * c)), w, -4 * q / sqrt(s * c))
    total = shift(p, h, g)
    dv = shift(shift(zero, total, -sqrt(s)), v, sqrt(s) * dot3(v, total))
    residual = abs(matter.energy - dot3(v, p) - weight * g)
    return raw.bits, err, coarse, max(float(residual), norm3(shift(dv, full, -1)))


corners = [
    y
    for args in product(positions, velocities, receivers, range(1, 9))
    if (y := compare_ends(*args)) is not None
]
print("ends", len(corners), *map(max, zip(*corners)))
assert len(corners) == 329
assert all(
    err < 1e-29 and coarse < 1 and check < 1e-13 for _, err, coarse, check in corners
)
for case in [
    (r0, zero, zero, 2),
    (r0, zero, zero, 3),
    ((1, 1, 0), zero, (1, 0, 0), 2),
    ((1, Fr(1, 2), 0), zero, (1, 0, 0), 2),
]:
    bits, err, coarse, check = compare_ends(*case)
    assert max(err, check) < 1e-14 and coarse < 1
```

## Two collisions

[Example and graph](../field/one_collision.md#what-happens-between-two-collisions)
·
[Energy and the other nine components](../field/empty_at_every_mark.md#what-about-turning)

Calculate the part requiring **both** turns. At each collision include the two
new tracks with positive signs and subtract the two continuations of the
incoming tracks. Form all 16 products across the groups. In each product advance
the two bodies using [receiver.py](../../checks/receiver.py), one arriving step
at a time. Separately use just the four ends of the two tracks so far for the
interaction term. The cache avoids repeating earlier arithmetic in the check.

The two groups are still receiving the old tracks when the turns occur. The
mixed difference therefore has zero initial change. This check needs no
assumption about the small corrections to a local collision due to a
**previous** arrival. The position corrections enter the angular and first
moments, as in the [coasting test](#both-bodies-move).

The graph connects the computed energy components at integer marks 7 to 22. The
test covers marks 3 through 28 inclusive. In floating arithmetic the maximum
discrepancy from zero in any of the ten sums was below $3\times10^{-14}$ per
unit $\chi b^2$ with times and distances measured in ticks and gaps.

```python
from math import pi, sin, cos, atanh
from functools import cache


def times(factor, a):
    return tuple(factor * b for b in a)


def turn_moment(t, x, v, d, dx, arm, E, p):
    # Physical body: d=energy, dx=position change and arm=0.
    # Endpoint contribution: d=0 and arm=partial_v Phi.
    angular = shift(shift(cross3(x, p), cross3(dx, v), d), cross3(v, arm), -1)
    boost = shift(
        shift(times(E, x), p, -t), shift(times(d, dx), shift(arm, v, -dot3(v, arm)))
    )
    return (E,) + p + angular + boost


def scalars(v, w):
    s, c, q = 1 - dot3(v, v), 1 - dot3(w, w), 1 - dot3(v, w)
    g = 1 / sqrt(s * c)
    e = q * g
    return s, c, q, g, e, (2 * e * e - 1) / g


def one_end(t, x, v, l, y, w):
    s, c, q, g, e, m = scalars(v, w)
    T = t - l
    X = shift(x, y, -1)
    Y = dot3(X, X) - T * T
    a, b = T - dot3(v, X), T - dot3(w, X)
    if Y <= 0:
        assert T
        E, p = 0, zero
        z = 1 if T > 0 else -1
        angle = zero
    else:
        r, h = sqrt(s * Y + a * a), sqrt(c * Y + b * b)
        D = q * Y + a * b + r * h
        z = (a * sqrt(c) + b * sqrt(s)) / (r * sqrt(c) + h * sqrt(s))
        E = m * (Y * (1 / r + 1 / h) + T * (a / r + b / h)) / D
        p = times(
            m / D, shift(times(a / r + b / h, X), shift(times(1 / r, v), w, 1 / h), Y)
        )
        angle = times(m * Y / (r * D), shift(neg(X), v, a / s))
    k = (e - 1) / (e + 1) * z * z
    F = atanh(sqrt(k)) / sqrt(k) if k > 1e-9 else 1 + k / 3
    Fp = (1 / (1 - k) - F) / (2 * k) if k > 1e-9 else 1 / 3 + 2 * k / 5
    factor = 2 * e * e - 1
    dl = (
        2
        * z
        / (e + 1)
        * ((4 * e - factor / (e + 1)) * F + factor * 2 * z * z / (e + 1) ** 2 * Fp)
    )
    arm = shift(angle, shift(times(e / s, v), w, -g), dl)
    return turn_moment(t, x, v, 0, zero, arm, E, p)


def position(t, line):
    start, x, v = line
    return shift(x, v, t - start)


def rectangle(t, first, second):
    i, x, v = first
    j, y, w = second
    z, a = position(t, first), position(t, second)
    return shift(
        shift(one_end(t, z, v, t, a, w), one_end(t, z, v, j, y, w), -1),
        shift(one_end(i, x, v, j, y, w), one_end(i, x, v, t, a, w), -1),
    )


@cache
def response(t, first, second):
    # Read only the other group's change, zero before the signal arrives.
    i, x, v = first
    j, y, w = second
    if t == max(i, j):
        return zero, zero
    k, h = response(t - 1, first, second)
    h = shift(h, k)
    X = shift(position(t - 1, first), position(t - 1, second), -1)
    Y = shift(position(t, first), position(t, second), -1)
    low = first_age(Y, w) - 1
    high = min(t - 1 - j, first_age(X, w))
    for d in range(low, high + 1):
        u, m, _, _ = advance(shift(X, w, d), w, v, d, 64)
        k, h = shift(k, u), shift(h, m)
    return k, h


def kinetic(t, first, second):
    i, x, v = first
    j, y, w = second
    pos = position(t, first)
    s, c, q, g, e, m = scalars(v, w)
    k, h = response(t, first, second)
    X = shift(pos, position(t, second), -1)
    dist = shift(pos, y, -1)
    active = dot3(dist, dist) <= (t - j) ** 2
    f = 1 / sqrt(c * dot3(X, X) + dot3(w, X) ** 2) if active else 0
    free = 1 / sqrt(s)
    p = times(free, shift(k, v, dot3(v, k) / s))
    derivative = shift(times(m / s + 2 * c * g, v), w, -4 * q * g)
    p = shift(p, derivative, f)
    return turn_moment(t, pos, v, free, h, zero, dot3(v, p) - m * f, p)


def vertex(i, x, incoming, outgoing):
    return [
        (sign * b, (i, x, times(speed, direction)))
        for sign, direction in ((-1, incoming), (1, outgoing))
        for b, speed in ((1, Fr(3, 5)), (Fr(9, 5), -Fr(5, 13)))
    ]


def combine(t, A, B):
    first = second = field = (0,) * 10
    for m, a in A:
        for n, b in B:
            first = shift(first, kinetic(t, a, b), m * n)
            second = shift(second, kinetic(t, b, a), m * n)
            field = shift(field, rectangle(t, a, b), m * n)
    return first, second, field


east, north, up = (1, 0, 0), (0, 1, 0), (0, 0, 1)
A = vertex(3, (0, 0, 10), east, north)
B = vertex(0, zero, east, north)
errors = []
for mark in range(3, 29):
    body, partner, field = combine(mark, A, B)
    errors.append(max(map(abs, shift(shift(body, partner), field))))
    assert (body == (0,) * 10) == (mark < 11)
    assert (partner == (0,) * 10) == (mark < 15)
    if mark in (3, 10, 11, 14, 15, 18, 20, 28):
        print(
            mark,
            "%.9f %.9f %.9f" % (body[0], partner[0], field[0]),
            "%.1e" % errors[-1],
        )
print("largest imbalance", max(errors))
assert max(errors) < 1e-12
```

### The part sent out in two waves

[Wave calculation](../waves/wave_power.md#when-two-turns-send-out-waves)

Use three turn orientations and four delays. Compute the energy and momentum
from the two starts in the rectangular sum, then independently project the two
waves onto transverse axes. Average twice, at 64 and 256 directions on the
circle. In each case the norm of the difference in the four entries was below
$10^{-13}$ in units of $\chi b^2$. Multiply by the separation 10 for the printed
values in units of $\chi b^2/|X|$. This checks only the product of different
pulses. Even after the waves leave, two tracks with equal velocities can have a
continuing interaction.

```python
def shear(turn, n):
    # Project onto two transverse axes, then take the two components
    # xx-yy and 2xy. A common change of transverse axes drops out.
    p = times(1 / norm3(cross3(n, east)), cross3(n, east))
    q = cross3(n, p)
    result = (0, 0)
    for weight, (_, _, v) in turn:
        x, y = dot3(v, p), dot3(v, q)
        e = weight / sqrt(1 - dot3(v, v))
        result = shift(result, (x * x - y * y, 2 * x * y), e / (1 - dot3(v, n)))
    return result


def waves(first, second, count):
    # The centers are separated by 10 along z. Where on a distant
    # sphere do the two pulses arrive at the same instant?
    z = (first[0][1][0] - second[0][1][0]) / 10
    radius = sqrt(1 - z * z)
    wave = (0,) * 4
    for i in range(count):
        t = 2 * pi * (i + 0.5) / count
        n = (radius * cos(t), radius * sin(t), z)
        overlap = dot3(shear(first, n), shear(second, n))
        wave = shift(wave, (1,) + n, overlap / (10 * count))
    return wave


def left_over(first, second):
    # Two starts in the rectangle. Use only the energy and momentum.
    ans = (0,) * 4
    for a, p in first:
        for b, q in second:
            ans = shift(ans, one_end(*p, *q)[:4], a * b)
    return ans


for time in (0, 3, 5, 9):
    for i, j in ((east, north), (north, east), (north, up)):
        first = vertex(time, (0, 0, 10), i, j)
        value = left_over(first, B)
        for count in (64, 256):
            assert norm3(shift(value, waves(first, B, count), -1)) < 1e-13
        print(time, i, j, tuple(round(10 * u, 9) for u in value))
```
