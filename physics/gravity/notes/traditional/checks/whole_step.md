# Checking the two squares

> **[Traditional physics and experiments](../README.md)** · The field coupling,
> light law and energy relations are assumed in the algebra.

[The source and the step](../field/two_squares.md) ·
[Moving material](../field/the_whole_step.md) ·
[The continuation](../field/small_squares.md) · [Power](../waves/wave_power.md)

The [Lean file](../../checks/WholeStep.lean) checks the algebra of echo labels,
source motion, trace cancellation, relabeling of spatial derivatives and the
conversion of the wave power to a relation between pitch and amplitude. In
`shift` the variables are commuting derivative symbols. In `pitch` and
`inverseSquare`, the dotted quantities are separate variables subject to the
stated equations. These are conditional identities. The file doesn't prove the
physical hypotheses, the geometric expansions or the differential equations.

Run the following command from `space/lean/ReasonSpace` in the repository.

```sh
lake env lean ../../../physics/gravity/notes/checks/WholeStep.lean
```

## Orbit and diagonal

These checks use mpmath 1.3.0 and SymPy 1.14.0 with Python 3.13.
[Download this Markdown](https://raw.githubusercontent.com/mkanat/axioms/main/physics/gravity/notes/traditional/checks/whole_step.md)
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

## A satellite on an ellipse

[Four radii](../field/small_squares.md#four-radii-and-one-source) ·
[The Galileo observations](../stars/solar_and_laboratory.md#a-satellite-on-an-ellipse)
· [Lean](../../checks/Shell.lean) · [Python](../../checks/galileo.py)

The first part of the Lean file checks the two ways of comparing a pair of
radii, the strength cancellation for three readings, the completion of the
square and the limiting radial steps. This comparison was suggested by
[Hutchison, Paper IV](https://github.com/lukehutch/gr-qc/blob/8e9958439c13f6d27b6e35a90c4f3454bb8612cd/04_planck_to_hubble/planck_to_hubble_full.tex#L188-L217).
The second part checks the finite identities below. From
`space/lean/ReasonSpace` run

```sh
lake env lean ../../../physics/gravity/notes/checks/Shell.lean
```

### The two ends of a run

This time use length units for time and set $c=1$. Let $h$ be the length light
travels per mark in reference conditions, $x_i$ the position at mark $i$, and
$S_i=|x_i|^2$. Write $D_i=(S_{i+1}-2S_i+S_{i-1})/h^2$. Use the
[finite pull](../present/finite_pull.md#write-the-next-positions) from a
stationary source at the origin. At radius $R_i$ let $U_i=M/R_i$, let $P_i$ be
the inward acceleration times $R_i$, and let $K_i$ be the mean of half the
squared speeds on the two adjoining steps.

Expand the two neighboring squared positions, one component at a time. Since
$x_i$ dotted with the acceleration is $-P_i$, we get

$$
D_i=4K_i-2P_i,\qquad E_i=K_i-U_i,
$$

$$
U_i=D_i/2-2E_i-(U_i-P_i),\qquad
U_i+K_i=D_i-3E_i-2(U_i-P_i).
$$

The first term in each expression adds up particularly simply,

$$
h\sum_{i=1}^N D_i
=\frac{S_{N+1}-S_N}{h}-\frac{S_1-S_0}{h}.
$$

For a physical mechanism take the negative of the accumulated cost. This is why
we can make the comparison from the changes of squared distance at the two ends,
to the accuracy with which $E_i$ is constant and $P_i$ agrees with $U_i$. The
identity concerns consecutive marks. In the observations the individual marks
are unresolved. We estimate the end slopes from published positions at much
longer intervals.

### What could rounding the pull change?

Assume $R\ge L$ along every straight step, speed at most $V$ in units of light
speed and $A=M/L^2$. For a bracket $[l,u]$ accepted by the finite Rule, use
$M/u$ for the height term. The ratio of the implemented pull to the ideal one is
$(R/u)^3\ge 1/(1+h/R)$. Thus both $U-P$ and $U-M/u$ lie between zero and $Ah$.
The acceleration error is at most $Ah/L$.

Write $v_i=(x_{i+1}-x_i)/h$ and $e_i=|v_i|^2/2-(U_{i+1}+U_i)/2$. The update
gives

$$
e_i-e_{i-1}=
\frac12\left[
a_i\cdot(x_{i+1}-x_{i-1})-(U_{i+1}-U_{i-1})
\right].
$$

Replacing $a_i$ by the exact gradient of $U$ costs at most $Ah^2V/L$. The norm
of the second derivative of $U$ is bounded by $2A/L$. Expand about $x_i$ in both
directions. The two remainders together, after division by two, cost at most
$Ah^2V^2/L$.

$E_i$ differs from the mean of the neighboring $e$ values by
$(U_{i+1}+U_{i-1}-2U_i)/4$, of size at most $AhV/2$. Thus over length $T$ an
upper bound on $|E_i-e_0|$ including two extra steps is

$$
B=(T+2h)Ah(V+V^2)/L+AhV/2.
$$

Remove the linear drift from the constant $e_0$. The fractional error bounds are
$2B+2Ah$ for height and $3B+3Ah$ for the combination. For two days, $M\le0.005$
m, $L=22$ million meters, $V=0.000016$, and **if** $h\le1$ mm, the accumulated
discrepancies are at most 0.14 and 0.21 picoseconds respectively. The millimeter
is a trial upper bound. Nothing fixes it as a structural length. This bounds the
conversion from the finite orbit to the accumulated leading terms on **that
orbit**. Orbit prediction errors, the interpolation, clock noise, higher orders
and perturbations by other sources are separate.

### Reproduce the comparison with the graph

Use Python 3.13 and the standard library. Save
[galileo.py](https://raw.githubusercontent.com/mkanat/axioms/main/physics/gravity/notes/checks/galileo.py)
next to these files and run `python3 galileo.py`. The program checks the four
SHA-256 digests.

| Input                            | Source                                                                                                                                                             |
| -------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `fig3.pdf`                       | The figure file for **Figure 4** on [page 4](https://arxiv.org/pdf/1812.03711#page=4) of Delva et al., in the [source archive](https://arxiv.org/src/1812.03711v1) |
| `galileo201_cpf_160329_5901.esa` | [ESA prediction issued March 30](https://edc.dgfi.tum.de/pub/slr/cpf_predicts/2016/galileo201/galileo201_cpf_160329_5901.esa)                                      |
| `galileo201_cpf_160330_5911.esa` | [Next prediction for the same satellite](https://edc.dgfi.tum.de/pub/slr/cpf_predicts/2016/galileo201/galileo201_cpf_160330_5911.esa)                              |
| `galileo202_cpf_160330_5911.esa` | [The other satellite](https://edc.dgfi.tum.de/pub/slr/cpf_predicts/2016/galileo202/galileo202_cpf_160330_5911.esa)                                                 |

Read the first text block of the PDF. It gives the positions of the 288 gold
dots. The blue prediction curve is a separate path. Use the centers of the dots,
the 400 ns span between grid lines at $-200$ and $+200$, and the nearest
five-minute sample in the horizontal direction. The resulting times are 300,
900, …, 172500 seconds. A common error in the vertical origin cancels in the
fit.

Read the [CPF](https://ilrs.gsfc.nasa.gov/data_and_products/formats/cpf.html)
position records as multiples of a millimeter. Convert UTC to GPS by adding 17
seconds for these dates, using
[TAI minus UTC](https://datacenter.iers.org/data/html/bulletinc-049.html) and
[TAI minus GPS](https://gssc.esa.int/navipedia/index.php/Time_References_in_GNSS).
The first file contains both days inside the supplied range. The norm squared is
unchanged by the rotation of the terrestrial axes. Differentiate the
interpolating polynomial through nine consecutive samples of $S$ at 15-minute
spacing. Use rational weights and convert the final answer with $-10^9/(2c^2)$
for nanoseconds when the input is in square meters per second. Changing to seven
or eleven samples moves the primary prediction by less than 0.00008 ns.

After fitting a separate offset and slope for each day, the fixed height curve
has an RMS discrepancy of 0.0896 ns. Multiplying it by 2 gives 126 ns. A free
amplitude gives 0.99979 and 0.0857 ns. The next forecast also gives 0.0896 ns
for the fixed prediction. Substituting GSAT0202 gives 251 ns. The sign and phase
would be wrong. Table I identifies GSAT0201 as the satellite using one of the
selected masers on these dates.

This is an amplitude check on a **processed plot** with correlated errors. A
daily drift is unobservable here. We have no independent uncertainty estimate
from those 288 dots. Use the published multi-year fits for the experimental
precision.
