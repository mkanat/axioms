# Checking the finite wave Rule

> **[Traditional physics and experiments](../README.md)** · The identities
> presuppose the proposed pulse and light equations.

[The physical proposal](../waves/wave_at_a_mark.md) ·
[Light and curvature](../waves/pulse_calculation.md)

[WaveAtAMark.lean](../../checks/WaveAtAMark.lean) proves the perpendicular-arm
identity, the square of the impulse, the residual step after the reverse
impulse, the sign of the change of each principal expansion and the product of
flight durations under the stated arrival equations. It doesn't prove the light
equations or realize the construction in the Space formalization.

Run from the repository root.

```sh
cd space/lean/ReasonSpace
lake env lean ../../../physics/gravity/notes/checks/WaveAtAMark.lean
```

## Can two fronts reverse the sign?

Take an arm length of 1,000 and two fronts, 100 and 600 ticks after the lamps
flash. Set $b=0$ and take $a=1/10000$ in the first. Even just bracketing the
arrivals between consecutive marks suffices.

| Second $a$   |     First arm |  Second arm | Bound on product |
| ------------ | ------------: | ----------: | ---------------: |
| $35/100000$  | $(1073,1074]$ | $(936,937]$ |  Above 1,004,328 |
| $-35/100000$ | $(1009,1010]$ | $(984,985]$ |  At most 994,850 |

The single-front prediction would have been 1,000,000. The example uses the same
curvature and optical equations as the twelve-tick experiment.

## Reproduction

The following program requires only Python 3.10 or newer. It checks the exact
arrival ticks and the two bounds. It also simulates 100 trains of 12
two-component changes, reconstructs every change from three squared boundary
locations per mark, splits each interval in two and injects a known violation of
the empty-space equation at the fifth front. These tests use rational arithmetic
throughout. They check consistency on constructed data. They give no estimate of
the precision needed in the laboratory.

```python
from fractions import Fraction as F
from random import Random


# Store row major. No floating-point operations in the propagation or tests.
def matrix(a, b, c, d):
    return tuple(map(F, (a, b, c, d)))


I = matrix(1, 0, 0, 1)
Z = matrix(0, 0, 0, 0)


def wave(a, b=0):
    return matrix(a, b, b, -a)


def add(A, B, t=1):
    return tuple(x + t*y for x, y in zip(A, B, strict=True))


def mul(A, B):
    a, b, c, d = A
    e, f, g, h = B
    return matrix(a*e + b*g, a*f + b*h, c*e + d*g, c*f + d*h)


def transpose(A):
    a, b, c, d = A
    return (a, c, b, d)


def inv(A):
    a, b, c, d = A
    det = a*d - b*c
    return (d/det, -b/det, -c/det, a/det)


def quadratic(A, x, y):
    a, b, c, d = A
    return a*x*x + (b+c)*x*y + d*y*y


def step(P, D, K, dt=1):
    # D is the slope on the incoming side.
    new_D = add(D, mul(K, P))
    new_P = add(P, new_D, dt)
    C = mul(transpose(P), new_P)
    a, b, c, d = C
    if b != c or a <= 0 or a*d <= b*c:
        raise ValueError("twist or focus")
    return new_P, new_D, add(Z, inv(C), dt)


def run(pulses, stop, dt=1):
    P, D, J = I, Z, Z
    for j in range(stop):
        P, D, inc = step(P, D, pulses.get(j, Z), dt)
        J = add(J, inc)
        yield J


def margins(pulses, L, stop):
    for t, J in enumerate(run(pulses, stop), start=1):
        B = inv(J)
        yield t, t-L**2*B[0], t-L**2*B[3]


def first(pulses, L, stop):
    rows = list(margins(pulses, L, stop))
    return [next((t, m == 0) for t, *r in rows if (m := r[i]) >= 0)
            for i in range(2)]


directions = ((1, 0), (0, 1), (1, 1))


def observe(pulses, stop):
    # Squared amplitude r^2 of the boundary x = r e in each direction.
    for t, J in enumerate(run(pulses, stop), start=1):
        B = inv(J)
        yield tuple(t/quadratic(B, *e) for e in directions)


def recover(data):
    previous, P, D = Z, I, Z
    for t, row in enumerate(data, start=1):
        a, d, s = (t/r2 for r2 in row)
        b = (s-a-d)/2
        J = inv(matrix(a, b, b, d))
        C = inv(add(J, previous, -1))
        p, q, r, u = C
        assert p > 0 and p*u > q*r and q == r
        new_P = mul(transpose(inv(P)), C)
        new_D = add(new_P, P, -1)
        K = mul(add(new_D, D, -1), inv(P))
        assert K == transpose(K)
        yield K
        previous, P, D = J, new_P, new_D


# Two histories with the same first contacts.
for d, a in [(0, F(7, 144)), (1, F(7, 120))]:
    assert first({d: wave(a)}, 12, 16) == [(16, True), (9, True)]

# Rotating the impulse, keeping its projection on x unchanged.
assert first({0: wave(F(7, 144), F(1, 50))}, 12, 16) == [
    (16, True), (9, True)
]
# Try to run past the first focus. Even a simultaneous double
# zero must be caught, despite the positive final determinant.
try:
    step(I, Z, add(Z, I, -2))
except ValueError:
    pass
else:
    raise AssertionError("missed a focus")


def bracket(pulses, L, stop):
    # A rational grid of 1/1000 of a light trip. Only two
    # impulses. Use the same kernel with whole affine segments.
    lower, upper = 1, 1
    for i in [0, 3]:
        lo, hi = max(pulses), stop
        def margin(t):
            P, D, J = I, Z, Z
            times = sorted({0, *pulses, t})
            for j, h in zip(times, times[1:]):
                P, D, inc = step(P, D, pulses.get(j, Z), h-j)
                J = add(J, inc)
            return t-L*L*inv(J)[i]
        assert margin(lo) < 0 < margin(hi)
        while hi-lo > 1:
            mid = (hi+lo)//2
            if margin(mid) >= 0:
                hi = mid
            else:
                lo = mid
        lower *= lo
        upper *= hi
        print((lo, hi), end=" ")
    print(lower, upper)
    return lower, upper


for sign in (1, -1):
    low, high = bracket({100: wave(F(1, 10000)), 600: wave(F(35*sign, 100000))},
                        1000, 1200)
    assert (low > 10**6 if sign == 1 else high < 10**6)

# Opposite impulses leave a residual slope. Test the inverse
# with many noncommuting pulses. Independently check subdivision.
rng = Random(170817)
for trial in range(100):
    def small():
        return F(rng.randrange(-5, 6), 1000)
    seq = {j: wave(small(), small()) for j in range(12)}
    K = seq[0]
    P, D, _ = step(I, Z, K, 7)
    _, post, _ = step(P, D, add(Z, K, -1))
    assert post == add(Z, I, -7*(K[0]**2 + K[1]**2))
    row = list(observe(seq, 12))
    assert list(recover(row)) == list(seq.values())
    doubled = {2*j: K for j, K in seq.items()}
    assert list(run(doubled, 24, F(1, 2)))[1::2] == list(run(seq, 12))
    seq[4] = add(seq[4], I, F(-1, 200))
    inferred = list(recover(observe(seq, 12)))
    assert [-(K[0] + K[3]) for K in inferred] == [
        F(1, 100) if j == 4 else 0 for j in range(12)
    ]

print("All exact pulse checks passed.")
```
