# Checking the cloud and the two flashes

> **[Traditional physics and experiments](../README.md)** · The echo test starts
> with equations for the motion of light and the cloud.

[The predictions](../field/falling_cloud.md) ·
[The calculation](../field/cloud_calculation.md) ·
[Sources](../verification.md#the-falling-cloud)

These checks use constructed examples. There are no measured cloud data here.
The first two blocks use the Python standard library. Run them in order in the
same interpreter. The last block can run separately with SymPy 1.14. The
[Markdown source](https://raw.githubusercontent.com/mkanat/axioms/main/physics/gravity/notes/traditional/checks/cloud.md)
includes all three blocks.

[The Lean file](../../checks/FallingCloud.lean) checks the countdown,
composition, preservation of the quadratic constraint, recovery of the strength,
movement of the marker, arrival and escape inequalities, constant third
difference, echo inversion and uniqueness on the physical branch. It assumes the
equations given in the calculation. The field derivation, interpretation of a
rod, finite construction and field degree argument are separate.

```sh
cd space/lean/ReasonSpace
lake env lean ../../../physics/gravity/notes/checks/FallingCloud.lean
```

## Exact rational comparisons

The safety test assumes a continuous piecewise affine profile on contiguous
intervals. A failed test stops the step. This code checks the individual
operations separately, including 9,120 comparisons for one and two legs.

```python
from fractions import Fraction as F
from math import isqrt

c = F(9, 2)


def record(m, u):
    return c*m*u*u, 9*m*u


def step(m, XW, h=1):
    x, w = XW
    return x - w*h + c*m*h*h, w-9*m*h


def strength(previous, current):
    assert previous > current > 0
    # On this branch the product must have a rational square root.
    z = previous*current
    root = F(isqrt(z.numerator), isqrt(z.denominator))
    assert root**2 == z
    return (previous + current - 2*root)/c


def safe(pieces, n):
    for left, right, t0, slope in pieces:
        for m in [left, right]:
            u = t0 + slope*m - n
            if min(u, u+2*m*slope) <= 0:
                return False
    return True


for i in range(1, 30):
    m = F(i, 7)
    for j in range(1, 50):
        u = 4 + F(j, 13)
        xw = record(m, u)
        after = step(m, xw)
        assert step(m, after, 2) == step(m, xw, 3) == record(m, u-3)
        assert strength(xw[0], after[0]) == m
        assert after[1]**2 == 18*m*after[0]
        assert after[0] == xw[0]*((u-1)/u)**2
        assert step(m, after)[0] - 2*after[0] + xw[0] == 9*m
bad = [(0, 2, F(19, 2), -1)]
assert safe(bad, 3) and not safe(bad, F(7, 2)) and not safe(bad, 4)
print("Checked 1421 steps including recovery. First unsafe complete tick ends at 4.")


def reached(emission, now, mass, legs=1):
    # Both time arguments count DOWN to the focus.
    d = F(mass, 6)*legs**3
    return (emission-now-d)**3 >= 27*emission*now*d


def first(mass, T, sent, legs):
    return next((n for n in range(sent, T)
                 if reached(T-sent, T-n, mass, legs)), None)


assert [first(6, 64, j, k) for j, k in [(0, 1), (0, 2), (37, 1)]] == [37, 56, 56]
assert first(6, 64, 63, 1) is None
for i in range(1, 20):
    for j in range(1, 16):
        for k in range(1, 17):
            a, b, t = F(i, 2), F(j, 3), F(k, 5)
            mass = 6*t**3
            for legs in [1, 2]:
                assert reached(a**3, b**3, mass, legs) == (a >= b+legs*t)
            assert ((a-t)**3 > 4*mass/3) == (a**3 > c*mass)
print("Checked 9120 light contacts and 4560 escape comparisons.")
assert record(6, 63)[0] == 107163
assert 47**3 < 107163 < 48**3
print("The first few surface volumes without the factor 4π/3")
print([int(record(6, u)[0]) for u in range(64, 60, -1)])
```

## Two echoes

Use the smaller of the two roots in a form avoiding subtraction of nearly equal
numbers. The table prints the first two contact times, strength, third return,
focus and boundary between escaping and trapped emissions. The corner
calculations use 36 decimal digits. The checks at the end use rational
arithmetic.

```python
from fractions import Fraction as F
from decimal import Decimal, getcontext

getcontext().prec = 36


def infer(first, second):
    a, b = Decimal(first), Decimal(second)
    D = 2*a-b
    assert 0 < D < 3*b/4
    k = D**2/(3*(b+(b**2-4*D**2/3).sqrt()))
    x = 1+D/(6*k)
    assert x > 3
    return 3*k/4, 3*(b-a)+6*k, k*x**3, k*(x**3-Decimal(27)/8)


for a in [487, 488]:
    for b in [783, 784]:
        print(a, b, *(format(v, ".6f") for v in infer(a, b)))
assert infer(488, 784) == (6, 936, 1000, 973)
assert infer(488, 783)[1] > 933 and infer(487, 784)[1] < 938
assert [first(6, 1000, 0, 2*j) for j in range(1, 6)] == [488, 784, 936, 992, None]

for i in range(1, 25):
    k = F(i, 3)
    for j in range(1, 75):
        x = 4 + F(j, 11)
        a, b, c3, c4 = [k*(x**3-(x-h)**3) for h in range(1, 5)]
        D = 2*a-b
        assert 2*k**2 - b*k + D**2/6 == 0
        assert 4*k < b and D == 6*k*(x-1)
        assert c3 - 3*b + 3*a == c4 - 3*c3 + 3*b - a == 6*k
print("Inversion and fourth return checked for 1776 rational clouds.")
```

## All the field equations

Compute the connection, Ricci tensor and Einstein tensor by their definitions
for a general inward speed $v(n,R)$. Express them in the local falling frame.
Check the proposed expressions by subtraction. This checks curvature away from
the coordinate singularities, with $v\ne0$. The final identities concern the
more general release and the massive shell.

```python
from sympy import Matrix, Function, symbols, diff, factor, sin, zeros, simplify, sqrt

n, r, a, b = xyz = symbols("n r theta phi", positive=True)
v = Function("v")(n, r)
g = Matrix([[v**2-1, v, 0, 0], [v, 1, 0, 0],
            [0, 0, r**2, 0], [0, 0, 0, r**2*sin(a)**2]])
gi = g.inv()
I = range(4)


def d(term, j):
    return diff(term, xyz[j])


def connection(i, j, k):
    return factor(sum(gi[i, l]*(d(g[l, k], j) + d(g[j, l], k)
                                - d(g[j, k], l))/2 for l in I))


C = {(i, j, k): connection(i, j, k) for i in I for j in I for k in I}


def ricci(i, j):
    return simplify(sum(d(C[k, i, j], k)-d(C[k, i, k], j)
                        + sum(C[k, i, j]*C[l, k, l] - C[k, i, l]*C[l, j, k]
                              for l in I) for k in I))


Ric = Matrix(4, 4, ricci)
G = Ric - g*(gi*Ric).trace()/2
basis = Matrix([[1, 0, 0, 0], [-v, 1, 0, 0],
                [0, 0, 1/r, 0], [0, 0, 0, 1/(r*sin(a))]])
assert (basis.T*g*basis).applyfunc(simplify) == Matrix.diag(-1, 1, 1, 1)
m = r*v**2/2
P = 2*(diff(m, n) - v*diff(m, r))/(r**2*v)
Q = P + r*diff(P, r)/2
want = Matrix.diag(2*diff(m, r)/r**2, P, Q, Q)
assert (basis.T*G*basis-want).applyfunc(simplify) == zeros(4)
u = basis[:, 0]
for i in I:
    assert simplify(sum(u[j]*(d(u[i], j) + sum(C[i, j, k]*u[k] for k in I))
                        for j in I)) == 0
print("All 16 components and the freely falling velocity checked")

m0, M, q, q1, q2, B, E, L = symbols("m M q q1 q2 B E Lambda", positive=True)


def Xdd(speed2):
    return factor(6*r*speed2+3*r**2*diff(speed2, r)/2)


z = 2*m0/r + E + L*r**2/3
assert simplify(Xdd(z) - (9*m0 + 6*E*r + 3*L*r**3)) == 0
Y = r*sqrt(r)
assert simplify(diff(Y, r, 2)*z + diff(Y, r)*diff(z, r)/2
                - (3*L*Y/4 + 3*E/(4*sqrt(r)))) == 0


def add(mass, root, amount):
    return mass+amount*root-amount**2/(2*r), root-amount/r


out, root = add(m0, B, q)
assert simplify(root**2-B**2 - 2*(m0-out)/r) == 0
m1, b1 = add(m0, B, q1)
assert all(simplify(x-y) == 0 for x, y in
           zip(add(m1, b1, q2), add(m0, B, q1+q2)))
e = (M-m0)/q
D = m0+M
speed2 = (e+q/(2*r))**2-1+2*m0/r
assert simplify(Xdd(speed2) - (9*D/2+3*q**2/(4*r)+6*r*(e**2-1))) == 0
z = sqrt(D*r+q**2/4)
s = 2*(z**3-3*q**2*z/4+2*(q/2)**3)/(3*D**2)
assert simplify(diff(s, r) - r/z) == s.subs(r, 0) == 0
print("Energy, background term, shell identities and antiderivative checked")
```
