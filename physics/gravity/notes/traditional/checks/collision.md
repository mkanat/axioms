# Repeating the collision, cylinder and binding checks

> **[Traditional physics and experiments](../README.md)** · The source and
> binding checks assume physical laws for momentum, energy and stress.

[The example](../field/one_collision.md) ·
[Derivation](../field/what_the_tracks_require.md) ·
[Cylinder](../field/floating_source.md) ·
[Sources](../verification.md#one-collision)

## Algebra

[Collision.lean](../../checks/Collision.lean) verifies the separation into two
angular terms, the cubic test at four views, the two individual weights, the
opposite-view sums and proportionality of strengths in an elastic encounter. Run
from `space/lean/ReasonSpace` in the repository.

```sh
lake env lean ../../../physics/gravity/notes/checks/Collision.lean
```

The proof checks algebra under the stated hypotheses. The arguments about
limits, the physics of an instrument and which collisions are possible are in
the notes.

## Seven views

[Download this Markdown](https://raw.githubusercontent.com/mkanat/axioms/main/physics/gravity/notes/traditional/checks/collision.md)
and run its Python blocks with Python 3.13. No external modules or downloads are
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

## Keeping a Collection together

[Argument and example](../strength/bound_sources.md#what-holds-an-atom-together-between-marks)
· [Source checks](../verification.md#binding-in-a-collection)

[Bound.lean](../../checks/Bound.lean) works in an arbitrary projection. Run from
`space/lean/ReasonSpace`.

```sh
lake env lean ../../../physics/gravity/notes/checks/Bound.lean
```

Take the energy center at rest at the origin. A track of one tick carrying
energy $e$ across displacement $v$ carries momentum $e v$. Local energy balance,
and opposite impulses between points, then preserve the motion of the center.
The change in the first moment is the sum of the track momenta. Its change at
the next step is the sum of all impulses, zero.

Project the positions onto any fixed axis. The moment along that axis is
$I=\sum_i e_i x_i^2$. Expand every pair square and use $\sum_i e_i x_i=0$ to get
$2EI=\sum_{i,k} e_i e_k (x_i-x_k)^2$. The proof `size` uses ordered pairs. Add
the three axes to get the expression in the note.

- `branch` and `vertex` handle the previous and next lists for one point.
  Displacements in the code point **away** from the middle mark on both lists.
  Thus the first sum of displacements with weights is minus the incoming
  momentum. The second is the outgoing momentum.
- `pairs` and `layer` collect the impulses,
  $2\sum_i x_i\sum_k f_{ik}=\sum_{i,k}(x_i-x_k)f_{ik}$. The graph needn't
  connect every pair. Absent edges have zero weight. Changing how we split an
  impulse among the edges leaves the sum unchanged if the net impulse at every
  position stays the same. For central impulses the resulting stress array is
  symmetric. Projections determine the symmetric entries by expanding the square
  along a sum of axes.
- `window` and `source` give the residual when we retain only a finite part of
  the history. With $d_j=I_{j+1}-I_j$, $\sum_{j=1}^N S_j=(d_N-d_0)/2$. For a
  closed cycle this is zero. If $0\le I_j\le ER^2$, the absolute mean residual
  is at most $ER^2/N$. `return_zero` and `no_return_with_motion` show the
  conflict for any positive term when every stress sum is nonnegative.
- `across` and `duration` give a finite bound without a closed orbit. Write
  $D_j=I_j+I_{j+2}-2I_{j+1}$. Sum $D_{i+j}$ over $0\le i,j<N$. The result is
  $I_0+I_{2N}-2I_N$. If every $D$ in the sum is at least $2Es^2$, the left side
  is at least $2EN^2s^2$. If both endpoints are within radius $R$, the right
  side is at most $2ER^2$. Use the **sum of the three projected moments** for
  this test.

The code proves identities and inequalities for the indicated free inputs. It
does not construct the graph of past tracks. To compute the source sum at a
completed middle mark, it suffices to read the three sets of within-mark
distances with energies. A different number of internal Entities on the three
drawings is allowed in this calculation. We assume conserved total energy. Use
rational data for exact finite evaluation, or
[bracket the readings](../present/finite_pull.md) together. A small second
difference may be unresolved at a chosen precision.

### What if we call several pieces one thing?

Write $X_a,E_a$ for the energy center and weight of subgroup $a$. Expanding
$|x_i|^2=|X_a+(x_i-X_a)|^2$ gives the exact split

$$
I_j=\sum_a E_a |X_a|^2+
\sum_a\sum_{i\in a}e_i |x_i-X_a|^2.
$$

The cross term vanishes for each subgroup. Second differences add in the same
way. Replacing each subgroup by a single point leaves out precisely the second
difference of the **internal** moments, divided by two, in the stress reading.
Those internal terms also cancel over a cycle if their first differences return.
A changing internal shape can still affect a wave.

## Weigh the electronic stress

Keep only an imbalance in the electronic part of the coupling. For the
sensitivity calculation use the nonrelativistic Coulomb approximation for an
isolated atom. A potential energy $U$ proportional to inverse distance satisfies
$\sum x_i\cdot F_i=U$ by differentiating under common dilation. The
time-averaged kinetic term is twice the kinetic energy $K$. Consequently
$2K+U=0$ in a stationary atom and the positive binding energy is $B=-(K+U)=K$.
Use the usual quantum virial relation for the atomic states. This part adds a
model of atomic matter.

Relative to the measured mass let the response change by a fraction
$f=2B/(mc^2)$ when we keep only the kinetic part of the extra stress. More
generally if the kinetic and binding stresses enter with respective multipliers
$p$ and $q$, the fractional change is $(p-q)f$. We have kept the entire energy
contribution in $m$ in both cases. For $p-q=1$ the difference over the mean is
$2(f_1-f_2)/(2+f_1+f_2)$.

Sum the successive ionization energies tabulated for
[Be](https://physics.nist.gov/cgi-bin/ASD/ie.pl?at_num_out=1&biblio=1&e_out=0&el_name_out=1&ion_charge_out=1&spectra=beryllium&unc_out=1&units=1),
[Al](https://physics.nist.gov/cgi-bin/ASD/ie.pl?at_num_out=1&biblio=1&e_out=0&el_name_out=1&ion_charge_out=1&spectra=aluminum&unc_out=1&units=1)
and
[Ti](https://physics.nist.gov/cgi-bin/ASD/ie.pl?at_num_out=1&biblio=1&e_out=0&el_name_out=1&ion_charge_out=1&spectra=titanium&unc_out=1&units=1).
Some entries come from calculations or estimates. See the
[database conventions](https://physics.nist.gov/PhysRefData/ASD/Html/iehelp.html).
For atomic weights and the data on the balance see
[the verification record](../verification.md#binding-in-a-collection).

| Material | Removal energy in eV |          $B/(mc^2)$ |
| -------- | -------------------: | ------------------: |
| Be       |               399.15 | $4.75\times10^{-8}$ |
| Al       |                6,605 | $2.63\times10^{-7}$ |
| Ti       |               23,221 | $5.21\times10^{-7}$ |

Multiply the difference over the mean by the horizontal attraction
$0.0168\,\mathrm{m/s^2}$ used by the experimenters. Divide the magnitude of the
reported central value plus twice its quoted uncertainty by the magnitude of
this prediction. This gives sensitivity to $|p-q|$ of order $8\times10^{-7}$ for
Be–Al and $4\times10^{-7}$ for Be–Ti. These numbers are indicative for the model
with a single imbalance. We did not combine the two results. The last line of
the loop reduces the larger estimate by a quarter and increases the smaller one
by a quarter to test sensitivity at first order.

We used elemental compositions and omitted chemical and condensed-matter
corrections, the thin coating, finite nuclear mass and relativistic corrections
to the virial estimate. The experiment hasn't separated the kinetic and binding
components or tested this particular microscopic decomposition. Other
independent changes in the gravitational coupling could cancel the one tested
here.

```python
# Successive ionizations in eV, from the neutral atom to the bare nucleus.
from math import fsum

be = [9.322699, 18.21115, 153.896205, 217.71858459]
al = [
    5.985769,
    18.82855,
    28.447642,
    119.9924,
    153.8252,
    190.49,
    241.76,
    284.64,
    330.21,
    398.65,
    442.005,
    2085.97693,
    2304.140359,
]
ti = [
    6.82812,
    13.5755,
    27.49171,
    43.26717,
    99.299,
    119.533,
    140.68,
    170.5,
    192.1,
    215.92,
    265.07,
    291.5,
    787.67,
    864,
    944.5,
    1042.5,
    1130.2,
    1220.3,
    1346.3,
    1425.257,
    6249.0226,
    6625.81023,
]
unit = 931494103.72  # eV per atomic mass unit


def fraction(values, mass):
    print(len(values), fsum(values), fsum(values) / (mass * unit))
    return 2 * fsum(values) / (mass * unit)


fbe = fraction(be, 9.0121831)
fal = fraction(al, 26.9815385)
fti = fraction(ti, 47.867)
for other, observed, sigma in [(fal, -1.2, 2.2), (fti, 0.6, 3.1)]:
    # Predicted normalized difference if only kinetic stress is included.
    ratio = 2 * (fbe - other) / (2 + fbe + other)
    predicted = ratio * 0.0168
    print(ratio, predicted, (abs(observed) + 2 * sigma) * 1e-15 / abs(predicted))
    # Move the two estimates 25 percent toward each other.
    print("reduced magnitude", 0.0168 * (0.75 * other - 1.25 * fbe))
```
