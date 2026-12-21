# Checking the two squares

[The source and the step](../field/two_squares.md) ·
[Moving material](../field/the_whole_step.md) ·
[The continuation](../field/small_squares.md) · [Power](../waves/wave_power.md)

The [Lean file](WholeStep.lean) checks the algebra of echo labels, source
motion, trace cancellation, relabeling of spatial derivatives and the conversion
of the wave power to a relation between pitch and amplitude. In `shift` the
variables are commuting derivative symbols. In `pitch` and `inverseSquare`, the
dotted quantities are separate variables subject to the stated equations. These
are conditional identities. The file doesn't prove the physical hypotheses, the
geometric expansions or the differential equations.

Run the following command from `space/lean/ReasonSpace` in the repository.

```sh
lake env lean ../../../physics/gravity/notes/checks/WholeStep.lean
```

## Orbit and diagonal

These checks use mpmath 1.3.0 and SymPy 1.14.0 with Python 3.13.
[Download this Markdown](https://raw.githubusercontent.com/mkanat/axioms/main/physics/gravity/notes/checks/whole_step.md)
and run the blocks in order.

````sh
awk '/^```python$/ {run=1; next} /^```$/ {run=0} run' whole_step.md | python3 -
````

Use the
[orbital elements](../stars/solar_and_laboratory.md#get-the-strength-from-mercurys-orbit)
as approximate isotropic turning radii. Work in semimajor axes. The energy and
angular momentum are determined separately for each proposal by requiring both
turning points. Instead of expanding the orbit equation, integrate the azimuth
from one turning point to the other and back. The cosine change of variable
removes the endpoint singularities. The small difference between the expansion
and integral is a check on the computation, well below the accuracy of using the
same elements in different coordinates.

Then check the diagonal definition with the exact cosine laws on the unit sphere
and unit hyperbolic plane. The discrepancy should tend to $+1$ and $-1$,
respectively.

```python
from mpmath import mp

mp.dps = 55
P = mp.mpf("0.2408467")
e = mp.mpf("0.20563593")
a = mp.mpf("0.38709927") * 149597870700
m = (2 * mp.pi * a / (P * mp.mpf("365.25") * 86400 * 299792458)) ** 2
lo, hi = 1 / (1 + e), 1 / (1 - e)


def orbit(profile, n):
    f0, h0 = profile(m * lo)
    f1, h1 = profile(m * hi)
    j2 = (f0 - f1) / (hi**2 * f1 / h1 - lo**2 * f0 / h0)
    en2 = f0 * (1 + j2 * lo**2 / h0)

    def integrand(phi):
        u = (hi + lo + (hi - lo) * mp.cos(phi)) / 2
        f, h = profile(m * u)
        return (hi - lo) * mp.sin(phi) / (2 * mp.sqrt(h * (en2 / f - 1) / j2 - u**2))

    x, w = mp.gauss_quadrature(n, "legendre")
    total = mp.pi * mp.fsum(b * integrand((1 + y) * mp.pi / 2) for y, b in zip(x, w))
    return (total / (2 * mp.pi) - 1) * 360 * 3600 * 100 / P


profiles = [
    lambda w: (1 - 2 * w, 1 + 2 * w),
    lambda w: (mp.exp(-2 * w), mp.exp(2 * w)),
    lambda w: (((1 - w / 2) / (1 + w / 2)) ** 2, (1 + w / 2) ** 4),
]
for i, law in enumerate(profiles):
    v = orbit(law, 32)
    assert abs(v - orbit(law, 20)) < mp.mpf("1e-23")
    leading = (4 if i == 0 else 3) * m / (1 - e**2) * 360 * 3600 * 100 / P
    print(i, mp.nstr(leading, 11), mp.nstr(v, 11))

for cs, inv in [(mp.cos, mp.acos), (mp.cosh, mp.acosh)]:
    for l in [mp.mpf(".1"), mp.mpf(".01"), mp.mpf(".001")]:
        # Right triangle in geometry of curvature +1 or -1.
        side = inv(cs(l) ** 2)
        print("diagonal", l, mp.nstr(3 * (2 * l**2 - side**2) / l**4, 10))
```

The three integrals give 57.307716, 42.980786 and 42.980785 arcseconds per
century, in table order. The discrepancies at side length 0.001 are 1.000000133
and $-0.999999867$.

## All entries of the static equation

Build the connection and Ricci tensor directly for a diagonal static comparison
in spherical coordinates. Check the sum seen by the static laboratory, the
equation for $A$, all sixteen vacuum entries for the proposed exterior and the
nonzero sum for the exponential continuation.

```python
import sympy as sp
from functools import cache

t, r, a, b, m = sp.symbols("t r a b m", positive=True)
coords = (t, r, a, b)
A = sp.Function("A", positive=True)(r)
p = sp.Function("p", positive=True)(r)
g = (-(A**2), p**4, p**4 * r**2, p**4 * r**2 * sp.sin(a) ** 2)
indices = range(4)


def d(i, j, k):
    return sp.diff(g[j], coords[i]) if j == k else sp.S.Zero


@cache
def connection(i, j, k):
    return sp.cancel((d(j, i, k) + d(k, i, j) - d(i, j, k)) / (2 * g[i]))


def ricci(j, k):
    c = connection
    return sp.simplify(
        sum(
            sp.diff(c(i, j, k), coords[i])
            - sp.diff(c(i, j, i), coords[k])
            + sum(c(i, i, l) * c(l, j, k) - c(i, k, l) * c(l, j, i) for l in indices)
            for i in indices
        )
    )


R = sp.Matrix(4, 4, ricci)
G00 = R[0, 0] / A**2 + sum(R[i, i] / g[i] for i in indices) / 2
assert sp.simplify(G00 + 4 * (p.diff(r, 2) + 2 * p.diff(r) / r) / p**5) == 0
assert sp.simplify(R[0, 0] - A * (r**2 * p**2 * A.diff(r)).diff(r) / (r**2 * p**6)) == 0
z = m / (2 * r)
vacuum = {p: 1 + z, A: (1 - z) / (1 + z)}
for entry in R:
    assert sp.factor(entry.subs(vacuum).doit()) == 0
expansion = G00.subs({p: sp.exp(z), A: sp.exp(-2 * z)}).doit()
assert sp.simplify(expansion + sp.exp(-4 * z) * m**2 / r**4) == 0
print("Vacuum, sum and exponential checked")
```
