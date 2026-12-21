# Testing a constant momentum

> **[Traditional physics and experiments](../README.md)** · The test assumes a
> momentum law and compares its expansion history with measured distances.

[The question](../cosmology/lasting_pull.md) ·
[The light comparison](../cosmology/light_and_motion.md) ·
[Sources](../verification.md#galaxy-motions-and-light)

## Assumptions

Use linear, coherent, nonrelativistic motion on scales much smaller than the
expansion length. Ignore pressure, velocity bias and rotational flow. Assume a
fixed comoving shape of the fluctuations and a single growing or decaying
amplitude for the velocity divergence. Count a common change in the amplitude of
the whole pattern as one change, regardless of how many galaxies trace it.

Let $\theta=-\nabla\cdot u/(aH)$ with the derivative in comoving coordinates.
Use $B$ for its amplitude smoothed on the same comoving scale at every epoch.
With density contrast $\delta$, conservation gives $d\delta/d\ln a=\theta$. For
$\delta\propto D(a)$ this gives the usual $B=f\sigma_8$ with $f=d\ln D/d\ln a$.
Here $\sigma_8$ is the rms density contrast in spheres of comoving radius
$8h^{-1}$ Mpc, with $h$ the present expansion rate in units of 100 km/s/Mpc.

Coasting requires $au$ constant along a trajectory. The difference between a
derivative at the galaxy and one at a fixed comoving position is second order in
the perturbations. Thus $a^2 H\theta$ and the corresponding smoothed amplitude
must stay constant. The test concerns the flow, even if there is also a static
component in the density. The data reduction itself assumes a relation between
velocities and the tracer density.

The released quantities depend on the redshift-space clustering templates,
selection, bias and treatment of nonlinear scales. We take their small-scale
corrections and reported covariances as given. A different theory could require
a new fit of the original maps. The tests are conditional on using these
summaries as approximately Gaussian measurements with known covariance.

## Inputs

Use Python 3 with NumPy, SciPy and SymPy. Save the
[Markdown](https://raw.githubusercontent.com/mkanat/axioms/main/physics/gravity/notes/traditional/checks/coasting.md)
and make a subdirectory `data` containing these files with their original names.
They give [SDSS DR16](https://arxiv.org/abs/2007.08991) distances and growth
from the Cobaya distribution.

- [DR16 galaxies](https://raw.githubusercontent.com/CobayaSampler/bao_data/b7b8a36e9bccb063081f811f323cada21ab5fbdd/sdss_DR16_BAOplus_LRG_FSBAO_DMDHfs8.dat)
- [DR16 galaxy covariance](https://raw.githubusercontent.com/CobayaSampler/bao_data/b7b8a36e9bccb063081f811f323cada21ab5fbdd/sdss_DR16_BAOplus_LRG_FSBAO_DMDHfs8_covtot.txt)
- [DR16 quasars](https://raw.githubusercontent.com/CobayaSampler/bao_data/b7b8a36e9bccb063081f811f323cada21ab5fbdd/sdss_DR16_BAOplus_QSO_FSBAO_DMDHfs8.dat)
- [DR16 quasar covariance](https://raw.githubusercontent.com/CobayaSampler/bao_data/b7b8a36e9bccb063081f811f323cada21ab5fbdd/sdss_DR16_BAOplus_QSO_FSBAO_DMDHfs8_covtot.txt)

````sh
awk '/^```python$/ {inside=1; next} /^```$/ {inside=0} inside' coasting.md > coasting.py
python3 coasting.py
````

## Four epochs with SDSS

Write $y_i=D_H(z_i)/r_d$, $s_i=(1+z_i)^2$. At a proposed coefficient $p$ form
the vector

$$
d_i(p)=B_i-p s_i y_i,\quad
J(p)=[-p\,\mathrm{diag}(s_i), I],\quad
U(p)=J(p)C J(p)^\mathsf{T},
$$

where $C$ is the covariance of all the $y$'s followed by all the $B$'s. We
discard the transverse distance rows and columns. If $p$ is the true coasting
coefficient, $Q(p)=d^\mathsf{T} U^{-1}d$ has a chi-squared distribution with one
degree of freedom per bin. This holds for any true distances.

We use a conservative bound. If the **minimum** over $p$ exceeds 16.52, the
statistic at the true $p$ must exceed 16.52 too. With the supplied blocks and no
correlation between galaxies and quasars, four degrees of freedom give a tail of
0.002396 or less. No fitted-parameter subtraction is needed for this upper
bound.

The minimizer in the code gives a useful upper estimate of the minimum. To check
the lower bound $L$ exactly, the block determinant satisfies

$$
-\det\begin{pmatrix}U&d\\d^\mathsf{T}&L\end{pmatrix}
    =\det(U)(Q-L).
$$

The left side is a polynomial of degree at most eight. We read the data as exact
decimals, check its sign at zero and count its real roots. Since $J$ has full
row rank and $C$ is positive definite, $\det U>0$ at every real $p$. The
endpoint pair and the three galaxies alone are diagnostic subsets.

**Allow arbitrary correlations between epochs.** At the true value of $p$ each
individual $d_i^2/U_{ii}$ has one degree of freedom. The allowed sets
$d_i^2\le 7.86 U_{ii}$ are intervals. The first lies above 0.007624 and the last
below it. We check the leading coefficient, value and derivative of the
quadratics there. Thus for every $p$ at least one bin exceeds that threshold.
The union bound over all four bins gives $4\Pr(\chi^2_1>7.86)<0.0203$. This
allows the choice of which bins to use after seeing all four.

```python
from sympy import symbols, Matrix, Rational, Poly, diag, eye
from scipy.optimize import minimize_scalar
from scipy.stats import chi2
from pathlib import Path
import numpy as np


def read_text_sample(tag):
    name = Path("data") / f"sdss_DR16_BAOplus_{tag}_FSBAO_DMDHfs8"
    with name.with_suffix(".dat").open() as f:
        rows = [s.split() for s in f if s.strip() and not s.startswith("#")]
    v = Matrix([Rational(r[1]) for r in rows])
    t = [Rational(r[0]) for r in rows[::3]]
    with Path(str(name) + "_covtot.txt").open() as f:
        V = Matrix(
            [[Rational(item) for item in row.split()] for row in f if row.strip()]
        )
    assert V.is_symmetric() and V.is_positive_definite
    return t, v, V


g, a, A = read_text_sample("LRG")
h, b, B = read_text_sample("QSO")
all_z = g + h
measurements = a.col_join(b)
covar = diag(A, B)
p = symbols("p", real=True)


def data_projection(indices):
    selected = [3 * i + 1 for i in indices] + [3 * i + 2 for i in indices]
    y = measurements.extract(selected, [0])
    V = covar.extract(selected, selected)
    J = (-diag(*[p * (1 + all_z[i]) ** 2 for i in indices])).row_join(
        eye(len(indices))
    )
    return J @ y, J @ V @ J.T


for ids, bound in [([0, 1, 2, 3], "16.52"), ([0, 3], "15.39"), ([0, 1, 2], "3.38")]:
    d, U = data_projection(ids)
    M = U.row_join(d).col_join(d.T.row_join(Matrix([[Rational(bound)]])))
    poly = Poly(-M.det(method="berkowitz"), p)
    assert poly(0) > 0 and poly.count_roots() == 0

    def evaluate(x):
        r = np.array(d.subs(p, x), float).ravel()
        return r @ np.linalg.solve(np.array(U.subs(p, x), float), r)

    r = minimize_scalar(
        evaluate, method="bounded", bounds=(0, 0.05), options={"xatol": 1.0e-12}
    )
    print(
        "Bins",
        ids,
        "best near",
        r.x,
        "Q",
        r.fun,
        "tail bound",
        chi2.sf(float(bound), len(ids)),
    )

# Overlap-independent calculation. Both acceptance sets are intervals,
# since the leading coefficients are positive.
cut, separator = Rational("7.86"), Rational(".007624")
for i in (0, 3):
    d, U = data_projection([i])
    g = Poly(d[0] ** 2 - cut * U[0, 0], p)
    assert g.LC() > 0 and g(separator) > 0
    assert (g.diff()(separator) < 0) == (i == 0)
print("Four-bin upper bound for arbitrary dependence", 4 * chi2.sf(float(cut), 1))
```

## Six epochs with DESI

Use the first four numbers per sample in
[DESI 2024 V, Appendix A](https://arxiv.org/abs/2411.12021). The table below
contains $V=D_V/r_d$, $R=D_H/D_M$, $B=f\sigma_{s8}$, shape and the upper
triangle of their covariance times $10^4$. The first six rows use ShapeFit
alone. The last six include the acoustic measurements. The redshifts use the
effective values in Appendix C. We keep the native scaled smoothing convention.
In linear theory with scale-independent growth the scale and shape conversion is
common within a survey and can be absorbed in $p$. The two methods for analyzing
these six samples are alternatives.

Since $y=V(R^2/z)^{1/3}$, the coasting surface in the three retained quantities
is curved. The next check avoids assigning a Gaussian error to a ratio.

```python
from io import StringIO

# DESI 2024 V, Appendix A. V, R, B, m and 10^4 times upper covariance by row.
# First six are before reconstruction, next six add BAO.
table = np.loadtxt(
    StringIO("""
7.788174 3.053800 0.377174 -0.031370 1314.664401 -142.669742 109.427163 -217.509715 829.170940 -158.101737 -61.084426 88.510877 -2.272457 279.702360
12.514437 1.637266 0.513635 0.027840 541.309833 48.425593 -4.652853 -37.707751 97.249820 -34.923265 -14.418597 41.295470 15.405508 48.918910
15.675560 1.165867 0.483623 0.046650 762.457717 39.781004 -1.896006 -62.812849 36.344098 -17.341350 -8.333900 28.119682 8.865225 47.624520
19.676985 0.844996 0.422164 -0.024690 847.499793 26.038900 3.257324 -37.016091 16.251088 -10.044074 -3.698790 22.370314 6.467510 34.883220
23.861806 0.470709 0.376715 0.059960 2342.506886 26.159601 13.521001 -95.336060 10.309303 -6.654663 -5.183903 13.997473 9.109619 43.575710
25.708520 0.426508 0.434858 0.064550 3013.788566 -2.205101 36.332110 -98.167826 5.845806 -6.747133 -1.913326 19.785658 5.357546 26.266260
7.920703 3.014389 0.396326 -0.049030 239.901232 -61.419576 23.441205 -33.006574 726.794608 -145.787490 -17.577288 80.924891 8.802586 167.972620
12.621670 1.574992 0.547632 0.020350 185.794784 -2.289289 9.575015 -13.518142 30.722651 -14.614473 -2.167703 35.284297 13.024004 42.091060
15.924595 1.181734 0.479541 0.022320 310.004892 6.627447 9.878373 -28.045518 15.261852 -8.194175 -1.747683 23.061044 7.080468 45.717820
19.772506 0.825195 0.438454 -0.024940 300.214114 -2.141102 8.238180 -8.800301 5.531413 -4.054349 -0.329386 17.011310 4.097331 26.960240
24.247096 0.486334 0.372661 0.041720 1205.501318 -15.845487 29.543675 -41.167094 4.516231 -3.345970 -1.151721 11.811326 8.361394 38.465670
25.768648 0.425629 0.436849 0.061950 2601.484225 -2.427625 40.332929 -77.850995 5.679769 -7.100070 -2.754462 21.028703 6.989370 26.733090
""")
)


zs = np.array([0.295, 0.510, 0.706, 0.919, 1.317, 1.491])
fiducial = np.column_stack(
    [
        [8.0663, 12.8269, 16.4597, 19.7356, 24.4318, 26.0292],
        [3.1180, 1.6858, 1.1399, 0.8162, 0.5029, 0.4228],
        [0.4723, 0.4733, 0.4608, 0.4398, 0.3944, 0.3750],
        np.zeros(6),
    ]
)


def split_sf(row):
    c = np.zeros((4, 4))
    c[np.triu_indices(4)] = row[4:] * 1e-4
    c += np.triu(c, 1).T
    np.linalg.cholesky(c)
    return row[:4], c
```

### An exact check of disjoint intervals

Take the ellipsoid of squared Gaussian distance at most $L$ from a measured
triple $(V,R,B)$. Suppose $V$ and $R$ stay positive in it. Its image under the
continuous function

$$
p=\frac{B}{(1+z)^2 V(R^2/z)^{1/3}}
$$

is an interval. Pick a proposed separator $p_*$. At fixed true radial ratio
$R_*=z^2t^3$ with $t>0$, the conditions on the true values become two linear
equations,

$$
R=R_*,\qquad B-kV=0,\qquad k=p_*(1+z)^2zt^2.
$$

The squared distance to this line is the squared discrepancy of the two
residuals using their $2\times2$ covariance. This follows by minimizing the
quadratic form under the two linear constraints. It is sufficient to exclude
even the entire line, allowing negative $V$ there. Use the determinant argument
again, this time checking for positive roots in $t$.

At $L=10.89$ and $p_*=0.006968$ the ellipsoids at 0.510 and 1.317 with acoustic
measurements both miss the separator. Their centers are on opposite sides, so
the intervals cannot meet. Under coasting the **true** $p$ and **true** $R_*$ at
each redshift specify a line with two independent normal constraints after
whitening. Its squared distance is distributed as $\chi^2_2$. If the six
intervals have no common $p$, at least one such distance exceeds $L$. Thus the
probability is bounded by $6\exp(-10.89/2)=0.02591$, irrespective of cross-bin
correlations. We use the two constraints at the true parameter values only for
the probability bound. The computation excludes the separator for every possible
positive $R_*$. With ShapeFit alone we can certify only the weaker bound shown
in the code using $L=4.95$.

The separators are witnesses for empty intersections. Neither changes the
physical prediction. These are separate tests of the reported reductions. The
bounds allow a search over bins within each reduction.

```python
# The distance to an ellipsoid intersecting a hypothesized constant p.
# Write true R = z^2 t^3, so true B / V = p (1+z)^2 z t^2.
from sympy import symbols, Matrix, Rational, Poly


def exclusion(row, z, p, bound):
    R = lambda n: Rational(str(n))
    z, p, bound = map(R, [z, p, bound])
    t = symbols("t", real=True)
    v, r, b, _, vv, vr, vb, _, rr, rb, _, bb, _, _ = map(R, row)
    C = Matrix([[vv, vr, vb], [vr, rr, rb], [vb, rb, bb]]) / 10000
    assert C.is_positive_definite
    assert v > 0 and v**2 > bound * C[0, 0] and r > 0 and r**2 > bound * C[1, 1]
    k = p * (1 + z) ** 2 * z * t**2
    J = Matrix([[0, 1, 0], [-k, 0, 1]])
    residual = Matrix([r - z**2 * t**3, b - k * v])
    U = J @ C @ J.T
    M = U.row_join(residual).col_join(residual.T.row_join(Matrix([[bound]])))
    g = Poly(-M.det(), t)
    assert g(0) > 0 and g.count_roots(0, float("inf")) == 0
    return b**3 * z > p**3 * (1 + z) ** 6 * v**3 * r**2


for block, p, bound in ((table[6:], 0.006968, 10.89), (table[:6], 0.007052, 4.95)):
    assert exclusion(block[1], zs[1], p, bound)
    assert not exclusion(block[4], zs[4], p, bound)
    print("No shared coefficient at", bound, "six-bin bound", 6 * np.exp(-bound / 2))
```
