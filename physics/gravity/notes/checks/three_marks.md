# Checking three marks

[The starting experiment](../propagation/three_marks.md) ·
[Proof](../propagation/how_the_change_spreads.md) ·
[Finite cases](../propagation/carrying_a_change.md)

From the root of the repository, check
[ThreeMarks.lean](https://github.com/mkanat/axioms/blob/main/physics/gravity/notes/checks/ThreeMarks.lean)
with

```sh
cd space/lean/ReasonSpace
lake env lean ../../../physics/gravity/notes/checks/ThreeMarks.lean
```

The Lean file proves the two composition identities in a commutative ring. It
checks the implications of the expanded fourth moments, the dimension bound, the
vanishing of the spread for a finite weighted set, positivity of the coefficient
in the moment recursion above degree two, the obstruction at an exposed point of
any finite list, and some algebra of the held response, layer volumes and finite
slopes. The choice of a physical Rule, the averaging and convergence arguments
and its realization with Similarity comparisons are argued in prose.

The following checks use only the Python 3 standard library. Run the blocks
together.

````sh
awk '/^```python$/ {inside=1; next} /^```$/ {inside=0} inside' three_marks.md |
  python3 -
````

## Recover the moments

Let $U_j$ be the $j$-th moment of one projection. Build the moments of a sum of
independent draws with the binomial theorem. At each new order the equation is
linear in just one unknown. Evaluate its left side minus its right side at zero
and one to get the constant and slope.

For a free change we set the mean square to $1/3$ in units of the one-tick
radius. For the held response use $1/6$, the value fixed by the same propagation
operator and the doubling test. The program checks both constructions against
the known moments only **after** solving for the unknowns.

```python
from fractions import Fraction as F
from math import comb, factorial
from itertools import product


# Each list holds moments of one component, not divided by factorials.
def combined(U, V, a, b, n):
    return sum(comb(n, j) * a**j * b ** (n - j) * U[j] * V[n - j] for j in range(n + 1))


def free(U, n):
    return (
        3 * combined(U, U, 3, 1, n)
        + combined(U, U, 1, 1, n)
        - 4 * combined(U, U, 2, 2, n)
    )


def forced(U, n):
    return (
        9 * combined(U, U, 3, 1, n)
        - 16 * combined(U, U, 2, 2, n)
        + 8 * combined(U, U, 2, 1, n)
        - combined(U, U, 1, 1, n)
    )


def solve(test, variance, N=32):
    U = [F(1), F(0), variance]
    assert all(test(U, n) == 0 for n in range(3))
    for n in range(3, N + 1):
        y0 = test(U + [F(0)], n)
        y1 = test(U + [F(1)], n)
        U.append(-y0 / (y1 - y0))
        assert test(U, n) == 0
    return U


sphere = solve(free, F(1, 3))
ball = solve(forced, F(1, 6))
for k, (a, b) in enumerate(zip(sphere, ball)):
    assert a == F(0 if k % 2 else 1, k + 1)
    assert b == F(0 if k % 2 else 2, (k + 1) * (k + 2))
    assert b == combined(sphere, sphere, F(1, 2), F(1, 2), k)
print("free", sphere[:7])
print("held", ball[:7])
print("degrees checked", len(sphere) - 1)
```

The even moments through order six are $1,1/3,1/5,1/7$ for a free change and
$1,1/6,1/15,1/28$ for the held response. The two-copy midpoint identity agrees
through order 32.

## An exact calculation on finitely many coefficients

The functions below implement $K_n,C_n,H_n$ from
[the polynomial construction](../propagation/carrying_a_change.md#a-finite-list-of-readings-that-describes-the-whole-pattern).
Coefficients are exact fractions. The argument $1/2$ in `half` just scales the
displacements. No intermediate mark is added.

```python
# A spatial polynomial has keys (x degree, y degree, z degree).
def add(*terms):
    out = {}
    for c, p in terms:
        for k, v in p.items():
            out[k] = out.get(k, F(0)) + c * v
    return {k: v for k, v in out.items() if v}


def lap(p):
    out = {}
    for k, v in p.items():
        for i, n in enumerate(k):
            if n >= 2:
                j = list(k)
                j[i] -= 2
                j = tuple(j)
                out[j] = out.get(j, F(0)) + n * (n - 1) * v
    return out


def signal(p, t, order):
    # 0 = C, 1 = K, 2 = H for a unit held source.
    out = {}
    while p:
        out = add((1, out), (F(t**order, factorial(order)), p))
        p = lap(p)
        order += 2
    return out


def half(p):
    return add((2, signal(p, F(1, 2), 1)))


def carried(p):
    return add((2, signal(p, 1, 0)))


def test(p):
    J = half(half(p))
    assert J == add((2, signal(p, 1, 2)))
    for h in (1, 2, 3, 7):
        for d in (1, 2):
            a, b, c = [signal(p, k, d) for k in (h - 1, h, h + 1)]
            assert add((1, a), (1, c)) == add((1, carried(b)), (d - 1, J))
        v = signal(p, F(h, 2), 1)
        assert signal(p, h, 2) == add((2, signal(v, F(h, 2), 1)))
    a, b, c = [signal(p, k, 1) for k in (1, 2, 3)]
    assert add((1, signal(c, 1, 1)), (1, signal(a, 1, 1))) == signal(b, 2, 1)


basis = [e for e in product(range(9), repeat=3) if sum(e) <= 8]
for e in basis:
    test({e: F(1)})
print("exact polynomial trials", len(basis))
```

All 165 monomials through total degree eight pass. By linearity the same checks
apply to any combination of those monomials. The tests use selected whole
durations. The power series argument gives the general case.

## Reading the archive

The comparisons below use a strength history of alternating increments at one
fixed source. The slope calculation separately puts a fixed strength at each of
two radii. The last block repeats the
[gold-sphere estimate](../strength/ruler_limit.md#how-much-did-the-sphere-pull)
with the proposed unit input and the conditional Planck tick.

```python
def delay(r):
    assert r > 0
    return -(-r.numerator // r.denominator)


def record(history, n, r):
    i = n - delay(r)
    return (history[i] if i >= 0 else F(0)) / r


def changes(history, n, r):
    return sum(
        (history[i] - (history[i - 1] if i > 0 else 0)) / r
        for i in range(n + 1)
        if r <= n - i
    )


def slope(B, r, m):
    a, b = r / m, r * m
    return (B / a - B / b) / (b - a)


for n in range(15):
    history = [F(2 + (-1) ** j * (j + 1), j + 3) for j in range(n + 1)]
    for d in range(1, 13):
        for j in range(1, 2 * d * d + 1):
            r = F(j, d)
            assert record(history, n, r) == changes(history, n, r)
            assert slope(history[n], r, F(d + 1, d)) == history[n] / r**2

# With the speed of the spread used for the laboratory conversion.
from math import pi

coefficient = 3.68e-26 / (2 * 2.5e-6 * 1.26e-6)
tick = 5.39e-44
count = 0.0866 / 197 * 6.02214076e23
need = count * (299792458**3) * tick / (4 * pi)
print("gold", coefficient, need, need / coefficient)
print("tick ceiling", 4 * pi * coefficient / (count * 299792458**3))
```

The checks include both exact ties and separations between consecutive
wavefronts. The gold calculation gives $5.84\times10^{-15}$ against $30.59$ in
cubic meters per second squared. The quotient is about $5.2\times10^{15}$. The
[reference for the conventional tick](https://arxiv.org/abs/2409.03787) uses a
measured strength of gravity. It enters the rejection of a joint hypothesis. It
supplies no independent calibration.
