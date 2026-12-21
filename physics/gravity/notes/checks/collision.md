# Repeating the collision and cylinder checks

[The example](../field/one_collision.md) ·
[Derivation](../field/what_the_tracks_require.md) ·
[Cylinder](../field/floating_source.md) ·
[Sources](../verification.md#one-collision)

## Algebra

[Collision.lean](Collision.lean) verifies the separation into two angular terms,
the cubic test at four views, the two individual weights, the opposite-view sums
and proportionality of strengths in an elastic encounter. Run from
`space/lean/ReasonSpace` in the repository.

```sh
lake env lean ../../../physics/gravity/notes/checks/Collision.lean
```

The proof checks algebra under the stated hypotheses. The arguments about
limits, the physics of an instrument and which collisions are possible are in
the notes.

## Seven views

[Download this Markdown](https://raw.githubusercontent.com/mkanat/axioms/main/physics/gravity/notes/checks/collision.md)
and run its two blocks with Python 3.13. No external modules or downloads are
needed.

````sh
awk '/^```python$/ {p=1; next} /^```$/ {p=0} p' collision.md | python3 -
````

Use the [six readings](../propagation/six_readings.md) on a straight line
through the collision. Extrapolate the incoming lines to evaluate their
one-sided limits. Put the collision at $A$ and take $P$ on its front. The
distance to the line is $p/\sqrt c$. For a spatial trial the rival square is
$(1+\lambda)q^2/c-\lambda s$. Multiply the reduction per $2M$ by $\sqrt c$ to
get it per $2e$. Add the three spatial readings and subtract the one along the
line of sight. That gives the transverse sum.

For each view we now have a linear equation on eight unknowns. In order, they
are $e$ and $e\lambda$ on each incoming track and then each outgoing track.
Compute both columns by evaluating the linear function at zero and one. Reduce
the seven equations by rational row operations. There should be exactly one free
column. Normalize the last entry to 39 for display. The four pairs are
$(25,25),(39,39),(25,25),(39,39)$. A final division by four in the strengths
gives the units of the worked example.

Check the resulting response for 441 pairs of scattering and viewing directions.
These are identities in the model, independent of experimental observations.

```python
from fractions import Fraction as Q
from itertools import product

X, Y, Z = [tuple(Q(i == j) for i in range(3)) for j in range(3)]


def scale(a, x):
    return tuple(a * v for v in x)


def add(x, y):
    return tuple(a + b for a, b in zip(x, y, strict=True))


def dot(x, y):
    return sum(a * b for a, b in zip(x, y, strict=True))


def bracket(A, B):
    v = add(A[1], scale(-1, B[1]))
    return (A[0] - B[0]) ** 2 - dot(v, v)


def response(v, n, w, l):
    # Source segment starts at the collision. Radius and endpoint gap are one.
    A, B, P, H = (0, scale(0, n)), (1, v), (1, n), (1, add(n, w))
    a, b, c, m, o, s = [
        bracket(j, k) for j, k in [(P, A), (P, B), (A, B), (H, A), (H, B), (P, H)]
    ]
    p = (a - b + c) / 2
    q = (m - o - a + b) / 2
    assert a == 0 and c > 0 and p > 0
    # Multiply the change per 2M by sqrt(c) to give it per 2e.
    return ((1 + l) * q * q - l * c * s) / p


def trace(v, n, l):
    r = sum(response(v, n, w, l) for w in (X, Y, Z)) - response(v, n, n, l)
    x = dot(n, v)
    assert r == (1 + l) * (1 + x) + (l - 1) * (1 - dot(v, v)) / (1 - x)
    return r


def tracks(d):
    return [scale(Q(3, 5), d), scale(Q(-5, 13), d)]


def constraint(n, out):
    assert dot(n, n) == 1
    row = []
    for sign, pair in [(1, tracks(X)), (-1, tracks(out))]:
        for v in pair:
            a, b = trace(v, n, 0), trace(v, n, 1)
            row.extend([sign * a, sign * (b - a)])
    return row


def reduce_rows(rows):
    basis = {}
    for row in rows:
        for i, b in basis.items():
            row = add(row, scale(-row[i], b))
        i = next((j for j, x in enumerate(row) if x), None)
        if i is not None:
            row = scale(1 / row[i], row)
            for j, b in basis.items():
                basis[j] = add(b, scale(-b[i], row))
            basis[i] = row
    return basis


views = [
    Z,
    X,
    scale(-1, X),
    add(scale(Q(3, 5), X), scale(Q(4, 5), Z)),
    Y,
    scale(-1, Y),
    add(scale(Q(3, 5), Y), scale(Q(4, 5), Z)),
]
rows = [constraint(n, Y) for n in views]
rref = reduce_rows(rows)
assert list(sorted(rref)) == list(range(7))
answer = [-rref[i][-1] for i in range(7)] + [Q(1)]
assert all(dot(row, answer) == 0 for row in rows)
fit = scale(39, answer)
assert fit == (25, 25, 39, 39, 25, 25, 39, 39)
print("e and e*lambda up to scale", *fit)
factors = (Q(4, 5), Q(12, 13)) * 2
rest = tuple(g * t / 4 for g, t in zip(factors, fit[::2], strict=True))
assert rest == (5, 9, 5, 9)
print("strengths", *rest)
assert sum(
    e * dot(v, v) / 4 for e, v in zip(fit[::2][:2], tracks(X), strict=True)
) == Q(48, 13)
count = 0


def unit(a, b):
    d = 1 + a * a + b * b
    return tuple(Q(t, d) for t in (2 * a, 2 * b, 2 - d))


for k in range(-4, 5):
    # Scattering at different angles in the xy plane.
    out = unit(k, 0)
    out = (out[2], out[0], Q(0))
    for i, j in product(range(-3, 4), repeat=2):
        row = constraint(unit(i, j), out)
        assert dot(row, answer) == 0
        count += 1
print("further checks", count)
```

## The cylinder and the Moon

Use the NIST relative masses for
[hydrogen](https://physics.nist.gov/cgi-bin/Compositions/stand_alone.pl?ascii=ascii&ele=H),
[carbon](https://physics.nist.gov/cgi-bin/Compositions/stand_alone.pl?ascii=ascii&ele=C),
[fluorine](https://physics.nist.gov/cgi-bin/Compositions/stand_alone.pl?ascii=ascii&ele=F),
[chlorine](https://physics.nist.gov/cgi-bin/Compositions/stand_alone.pl?ascii=ascii&ele=Cl),
[bromine](https://physics.nist.gov/cgi-bin/Compositions/stand_alone.pl?ascii=ascii&ele=Br),
[aluminum](https://physics.nist.gov/cgi-bin/Compositions/stand_alone.pl?ascii=ascii&ele=Al)
and
[iron](https://physics.nist.gov/cgi-bin/Compositions/stand_alone.pl?ascii=ascii&ele=Fe).
Take the listed central values. Each rounds to its isotope's mass number.
Enumerate the isotopes at **each** atomic position. Treating the polymer as a
mixture of half repeats gives the same extrema as full repeats.

The least fractional cylinder difference is $0.0004822513$ with the liquid as
denominator. It is at least $10.68$ quoted uncertainties from the reported
central value even taking the favorable sign. This is a comparison to a
published uncertainty, with no assumption about its distant tails. The least
iron minus aluminum difference is $0.0004353782$ in counts per atomic mass unit.
Normalizing instead by aluminum gives $0.0004350805$.

```python
from fractions import Fraction as Q
from itertools import product

masses = {
    "Al": "26.98153853",
    "Fe": "53.93960899 55.93493633 56.93539284 57.93327443",
    "H": "1.00782503223 2.01410177812",
    "C": "12 13.00335483507",
    "F": "18.99840316273",
    "Br": "78.9183376 80.9162897",
    "Cl": "34.968852682 36.965902602",
}


def bounds(formula):
    atoms = [tuple(map(Q, masses[s].split())) for s in formula.split()]
    ratios = [sum(map(round, choice)) / sum(choice) for choice in product(*atoms)]
    print(formula, float(min(ratios)), float(max(ratios)))
    return min(ratios), max(ratios)


al = bounds("Al")[1]
fe = bounds("Fe")[0]
solid = bounds("C F F")[1]
fluid = min(bounds("C H H Br Br")[0], bounds("C C H Cl Cl Cl")[0])
assert fluid > solid
lower = 1 - solid / fluid
print("minimum contrast", float(lower))
print(
    "nearest separation, in quoted uncertainties",
    float((lower - Q("1.2e-5")) / Q("4.4e-5")),
)
print("Fe - Al", float(fe - al), "Fe/Al - 1", float(fe / al - 1))
```
