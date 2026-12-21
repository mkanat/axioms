# Checking the expansion against measured distances

> **[Traditional physics and experiments](../README.md)** · The distance
> comparison uses expansion histories and astronomical measurements.

[Expansion](../cosmology/expansion.md) ·
[Absolute distances](../cosmology/two_distances.md) ·
[Supernova calculation](supernovae.md)

Use Python 3 with NumPy and SciPy. We ran Python 3.13, NumPy 2.5.5 and SciPy
1.18.1. Save the
[Markdown](https://raw.githubusercontent.com/mkanat/axioms/main/physics/gravity/notes/traditional/checks/distances.md)
next to a directory `data` containing the following files.

| File in `data`  | Source                                                                                                                                                                       |
| --------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `desi_mean.txt` | [DESI DR2 mean vector](https://raw.githubusercontent.com/CobayaSampler/bao_data/b7b8a36e9bccb063081f811f323cada21ab5fbdd/desi_bao_dr2/desi_gaussian_bao_ALL_GCcomb_mean.txt) |
| `desi_cov.txt`  | [DESI DR2 covariance](https://raw.githubusercontent.com/CobayaSampler/bao_data/b7b8a36e9bccb063081f811f323cada21ab5fbdd/desi_bao_dr2/desi_gaussian_bao_ALL_GCcomb_cov.txt)   |
| `planck.zip`    | [Planck 2018 parameter samples, base-plikHM R3.01](https://irsa.ipac.caltech.edu/data/Planck/release_3/ancillary-data/cosmoparams/COM_CosmoParams_base-plikHM_R3.01.zip)     |

The third file is about 471 MiB. For just the expansion comparison omit it and
add `/^## Planck/ {exit}` at the start of the `awk` program.

````sh
awk '/^```python$/ {inside=1; next} /^```$/ {inside=0} inside' distances.md |
  OPENBLAS_NUM_THREADS=1 python3 -
````

## Read the DESI measurements

We use the Gaussian likelihood from the repository specified by
[DESI DR2](https://arxiv.org/abs/2503.14738), with LRG3 and ELG1 combined. At
the last redshift the radial entry comes first. Use the column labels to pair
the entries. The covariance in the public likelihood differs slightly from a
reconstruction from the rounded table. For example, at $z=0.934$ the radial
error here is 0.2010, compared with 0.193 in the paper.

A linear combination of the observations is represented by a row vector. The
output of `comparison` gives the mean, standard error and ratio.

```python
from hashlib import sha256
from pathlib import Path

import numpy as np
from scipy.integrate import quad
from scipy.optimize import minimize_scalar, brentq
from scipy.stats import chi2


def checked(file, digest):
    p = Path("data") / file
    assert sha256(p.read_bytes()).hexdigest() == digest
    return p


measure = checked(
    "desi_mean.txt", "9ac154ab583ce759c0f7eef3c978c7c70a6ead2d18774caceadf1a350a640585"
)
covfile = checked(
    "desi_cov.txt", "252a143274c8a07c78694c119617d36594f6d7965d00319ca611c6ffb886e509"
)
z, obs = np.loadtxt(measure, usecols=(0, 1), unpack=True)
kind = np.loadtxt(measure, usecols=2, dtype=str)
cov = np.loadtxt(covfile)
assert cov.shape == (13, 13) and np.allclose(cov, cov.T)
np.linalg.cholesky(cov)
inv = np.linalg.inv(cov)
I = np.eye(len(z))
m = np.where(kind == "DM_over_rs")[0]
h = np.where(kind == "DH_over_rs")[0]
assert len(m) == len(h) == 6 and np.array_equal(z[m], z[h])
assert kind[0] == "DV_over_rs"
sigma = np.sqrt(np.diag(cov))
corr = cov / np.outer(sigma, sigma)


def value(c):
    return c @ obs, np.sqrt(c @ cov @ c)


def comparison(c):
    a, b = value(c)
    return np.round([a, b, a / b], 5)


B = (1 + z[h, None]) * I[h]
M = I[m]
l = np.log1p(z[h])
z0 = z[0]
l0 = np.log1p(z0)
S = I[0] / (z0 / (1 + z0) * l0**2) ** (1 / 3)
D = M / l[:, None]
print(z[m], z[h])
print("Errors", sigma.round(6))
print("Correlations", corr[m, h].round(5))
print("First", value(S))
```

## Comparing one volume with six radial distances

Under coasting, the true means of all six $B_i$ and $S$ are the same. Under no
acceleration in flat space, all six true differences $B_i-S$ are nonpositive.
The coasting case maximizes the probability that any difference will exceed a
positive threshold, holding the covariance fixed.

Only $S$ is shared. Conditional on a fluctuation of $t$ standard deviations in
this first measurement, the six radial measurements are independent under the
Gaussian model. Compute the probability of at least one exceedance by
subtracting the product of the six no-exceedance probabilities from one.
Integrate over $t$. The omitted normal tails beyond ten standard deviations
total less than $2\times10^{-23}$. The single-comparison probability and six
times that probability bound the result. See
[Sutherland](https://arxiv.org/abs/1105.3838) and
[Herold et al.](https://arxiv.org/abs/2610.40785).

For a separate check, use the paper's rounded marginal errors for just the pair
giving the largest effect. The last calculation asks what lower bound on the
speed ratio follows from that pair considered alone.

```python
from scipy.special import ndtr, ndtri
from scipy.stats import norm

# Under constant expansion each mean B equals the mean S.
assert np.allclose(B @ cov @ S, 0)
assert np.allclose(B @ cov @ B.T, np.diag(np.diag(B @ cov @ B.T)))
s0 = value(S)[1]
sh = np.sqrt(np.diag(B @ cov @ B.T))
total = np.hypot(sh, s0)
zscore = ((B - S) @ obs) / total
q = np.max(zscore)
print("All differences", ((B - S) @ obs).round(4), total.round(5), zscore.round(4))


def tail(t):
    # Conditional on the same first value being t standard errors high.
    a = (q * total + t * s0) / sh
    return -np.expm1(np.log1p(-ndtr(-a)).sum()) * norm.pdf(t)


prob, err = quad(tail, -10, 10, epsabs=1.0e-14)
print("family", prob, err, -ndtri(prob))
print("bounds", norm.sf(q), len(B) * norm.sf(q))
A0, e0 = (
    7.942 / (z0 / (1 + z0) * l0 * l0) ** (1 / 3),
    0.075 / (z0 / (1 + z0) * l0 * l0) ** (1 / 3),
)
print("table", (17.641 * 1.934 - A0) / np.hypot(0.193 * 1.934, e0))


for j in range(len(B)):
    print(z[h[j]], "speed", comparison(B[j]), "difference", comparison(B[j] - S))

# Equation for closed models with nonnegative pressure
j = 2
assert z[h[j]] == 0.934
print("closed", comparison(S - np.sqrt((1 + z[h[j]]) / (1 + z0)) * B[j]))


# For a flat or open universe, an expansion increase by at most f anywhere
# on the relevant intervals implies B <= f*S in the flat case, also open.
def excess(f):
    a, u = value(B[j] - f * S)
    return a / u


print(
    "Ratio and one-sided 3-error value",
    B[j] @ obs / (S @ obs),
    brentq(lambda f: excess(f) - 3, 1, 2),
)
```

## The pull over three marks

Consider the
[proposal about changing mechanisms](../cosmology/expansion.md#could-the-atoms-be-changing).
An orbit spans many ticks. A Rule for changing the rate may also alter how
momentum carries over between ticks. We can include that effect explicitly.

Let the recorded rates on three marks be positive $f_-,f,f_+$. Let the relative
position of two slow bodies on the drawing be $x$, in material units $X=f x$.
Put $r=|x|$, $R=|X|$. For a step between rates $p,q$ take two means,

$$
d(p,q)=\frac{p+q}{2},\qquad m(p,q)=\frac{pq}{d(p,q)}.
$$

The first counts the cycles of the material clock in reference units. The second
is the inertia multiplier for that step. Why the harmonic mean? At a fixed
momentum the speeds at the ends are proportional to $1/p,1/q$. Take their
average for the displacement. Its multiplier is $1/m$. Both uses of averaging
are proposed Rules. They take a particularly simple form on rational rate
records.

Write $d_-=d(f_-,f)$ and $d_+=d(f,f_+)$ and likewise for $m$. Divide the momenta
by the reduced inertia at unit rate. Use the impulse given by the slope of the
pair phase at the middle mark, with $b=b_A+b_B$,

$$
L=m_-(x-x_-),\qquad U=m_+(x_+-x),\qquad
U-L=-k b f^2\frac{x}{r^3}.
$$

Use the two differences of material positions divided by the respective clock
advances as velocities $V_-,V_+$. For example,

$$
V_+=\frac{f_+x_+-f x}{d_+}
=\frac{U+h_+X}{f},\qquad h_+=\frac{f_+-f}{d_+}.
$$

Expanding the previous edge about the same middle position gives
$V_-=(L+h_-X)/f$, where $h_-=(f-f_-)/d_-$. Give the impulse at the middle mark
one tick of weight $f$. Subtract and divide by that weight.

$$
\boxed{\frac{V_+-V_-}{f}=-k f^2 b\,\frac{X}{R^3}
+\frac{h_+-h_-}{f^2}X.}
$$

The velocity terms cancel. The first coefficient agrees with the held pair. The
second term is present even without the pair interaction. Its sign is the sign
of $f_- f_+-f^2$. We can ask whether the two ratios $f_+/f$ and $f/f_-$ are
increasing by using three records. No change of the spacing of the time marks is
involved.

In the smooth limit the second coefficient is $\dot H+H^2$, where a dot is per
unit clock reading and $H=\dot f/f$. At a scale of order $H^2$ with $H=70$
km/s/Mpc it adds only about $8\times10^{-25}$ meters per second squared at one
astronomical unit. A fast oscillation or other local forces would need a
different orbital comparison.

This is an identity in a proposed slow-motion model. To use the right side as an
instruction one needs rate records including the new rate before the new
positions are written. If we use a rational approximation to $1/r^3$, the same
algebra applies to the approximated force, with its own error.
[ExpansionRate.lean](../../checks/ExpansionRate.lean) checks the conversion, the
held phase and the comparison of ratios. From `space/lean/ReasonSpace` run

```sh
lake env lean ../../../physics/gravity/notes/checks/ExpansionRate.lean
```

## Test for a slower interval

In the same flat drawing let the light advance one unit per mark and let $r_d$
be in those units. With $n$ the mark number, $1+z=1/f$ and
$D_M=n_{\mathrm{now}}-n_{\mathrm{emission}}$. Thus for the smooth curve

$$
B=\frac{1}{r_d}\frac{dD_M}{d\ln(1+z)}
=\frac{1}{r_d\,d\ln f/dn}.
$$

The recent comparison $S$ lies between the smallest and largest $B$ on its
interval. The earliest radial comparison $B_6$ is at $z=2.33$. For $t\ge1$, test
the null hypothesis that **no** interior reading $B_i$ has true mean larger than
both $t$ times the mean of $S$ and $t$ times the mean of $B_6$. For each of the
five indices at least one of the contrasts $B_i-tS$, $B_i-t B_6$ then has
nonpositive expectation.

Divide each by its standard error from the supplied covariance. Take the smaller
standardized value for each $i$, then the largest of those five values. Under
the null, the probability of reaching $u$ or higher is at most five times the
upper standard normal tail at $u$. For each index the event requires at least
its nonpositive-mean contrast to reach that value. This union bound allows the
choice of the middle epoch and the shared endpoints. It assumes the released
Gaussian approximation for this particular test.

At $t=1$, the two values for $z=0.934$ are 4.19 and 10.45 and its smaller one
wins. The tail bound is $7.03\times10^{-5}$. The test statistic decreases as $t$
increases for the observed positive entries and uncorrelated endpoints and
interior radial measurements. Inverting the test at 0.05 gives 1.02839. We bound
a feature of the **resolved** history, with no sensitivity to the individual
steps of a clock.

For comparison fit only the six transverse entries to $D_M/r_d=A\ln(1+z)$. Use
their marginal covariance. The estimate of $A$ is 32.70. The last lines convert
the present rate used for illustration to inverse years and divide the
[planetary interval](../verification.md#a-changing-strength) by twice that rate.

```python
# Clock hypothesis. Here B is in units of one fixed acoustic ruler.
def scores(t):
    def one(row):
        a, b = value(row)
        return a / b

    return np.array([[one(row - t * c) for c in [S, B[-1]]] for row in B[:-1]])


def level(t):
    return scores(t).min(axis=1).max()


print("Against both ends", scores(1).round(5))
print("bound", 5 * norm.sf(level(1)))
print("central ratios", (B[:-1] @ obs) / (B[-1] @ obs), (B[:-1] @ obs) / (S @ obs))
print("95% factor", brentq(lambda t: level(t) - norm.isf(0.05 / 5), 1, 1.1))
print("3 error factor", brentq(lambda t: level(t) - norm.isf(norm.sf(3) / 5), 1, 1.1))

# Transverse distances alone. Constant fractional increase per mark.
table = M @ cov @ M.T
slope = np.linalg.solve(table, l)
A = slope @ (M @ obs) / (slope @ l)
res = M @ obs - A * l
err = res @ np.linalg.solve(table, res)
print("Angles", A, err, chi2.sf(err, len(M) - 1))

# Rate taken for the comparison, inverse years.
H = 70 * 1000 / (3.08567758149e22) * (365.25 * 86400)
print("Drift", 2 * H, np.array([-2.9, 4.6]) * 1e-14 / (2 * H))
```

## Test specific expansion histories

For matter alone, with $p=\Omega_m$ in the code, set $t=\sqrt{1+pz}$. The
transverse distance in units $c/H_0$ is

$$
\frac{2z(t+1+z)}{(1+z)(t+1)^2}.
$$

This expression also works for $p=0$. We check it by integrating the radial
distance and applying the sine or hyperbolic sine for curvature. The fit
searches the flat and open matter-only cases. The
[pressure test](../cosmology/expansion.md) covers the closed case.

For every shape, solve for the best common length scale analytically. Then
search the one-dimensional parameter interval where indicated. Endpoints of the
reported ranges have squared error one above the minimum. These ranges describe
the local precision of a fit even when the fit itself is poor. The grid check is
a separate guard against picking a local minimum.

```python
def matter_only(u, z):
    t = np.sqrt(1 + u * z)
    m = 2 * z * (t + 1 + z) / ((1 + z) * (t + 1) ** 2)
    return m, 1 / ((1 + z) * t)


def fields(i, par):
    if i == "coast":
        return np.log1p(z), 1 / (1 + z)
    if i == "dust":
        return matter_only(par, z)
    if i == "flat":

        def dh(t):
            return 1 / np.sqrt(1 + par * ((1 + t) ** 3 - 1))

        return np.array([quad(dh, 0, q, epsabs=1e-14)[0] for q in z]), dh(z)
    raise ValueError(i)


def fit(i, par):
    x, y = fields(i, par)
    shape = np.where(kind == "DM_over_rs", x, y)
    shape[0] = (x[0] ** 2 * y[0] * z[0]) ** (1 / 3)
    denom = shape @ inv @ shape
    K = (shape @ inv @ obs) / denom
    res = K * shape - obs
    return res @ inv @ res, K, 1 / np.sqrt(denom), res / sigma


for which, p in (
    ("coast", 0),
    ("dust", 1.0),
    ("flat", 0.3153),
    ("flat", 0.02237 / 0.6736**2),
):
    q, k, err, res = fit(which, p)
    print(which, p, q, k, err, chi2.sf(q, 12), max(abs(res)))

for which in ("dust", "flat"):
    fn = lambda p: fit(which, p)[0]
    opt = minimize_scalar(
        fn, bounds=(0.0, 1.0), method="bounded", options={"xatol": 1.0e-12}
    )
    assert opt.success
    best = opt.x
    lo, hi = [brentq(lambda p: fn(p) - opt.fun - 1, b, best) for b in (0, 1)]
    a, k, _, _ = fit(which, best)
    print(which, best, lo, hi, a, k, chi2.sf(a, 11))
    trial = np.linspace(0, 1, 1001)
    assert min(map(fn, trial)) >= a - 1.0e-6

# Check the analytical pressureless solution against the curved distance integral.
for p in (0, 0.2, 1.0, 1.8, 10):
    x, y = matter_only(p, z)
    chi = np.array(
        [quad(lambda a: 1 / ((1 + a) * np.sqrt(1 + p * a)), 0, q)[0] for q in z]
    )
    c = np.sqrt(abs(1 - p))
    direct = chi if p == 1 else (np.sinh if p < 1 else np.sin)(c * chi) / c
    assert np.allclose(x, direct, rtol=1e-11, atol=1e-12)
```

## Compare two finite boxes

We want to test
[strength proportional to expansion rate](../cosmology/expansion.md#could-the-expansion-set-the-strength-at-each-present).
For the flat case we can get the change in rate without a derivative.

Take two records of a box, with expansion rates $a<b$. Use $G=BH$. If the rate
changed, which strength should go in the difference of squared rates? Try
$B W(a,b)$ with $a\le W\le b$. Write $\mu=8\pi B/(3c^2)$ and propose

$$
D(a,b)=\frac{b^2-a^2}{W(a,b)}=\mu(u_b-u_a).
$$

Assume the same calculation works on any subdivision and a change of units just
rescales $W$. These are additions to the axioms. They imply

$$
D(a,c)=D(a,b)+D(b,c),\qquad D(ka,kb)=kD(a,b).
$$

Split the comparison from $a$ to $2b$ first at $b$ and then at $2a$. For
$J=D(1,2)$ the two answers give

$$
D(a,b)+bJ=aJ+2D(a,b),\qquad D(a,b)=(b-a)J.
$$

The bounds on $W$ require $aJ\le a+b\le bJ$ for every positive pair $a<b$. If
$J>2$ use the pair $(1,J/2)$. If $0<J<2$ use $(J/2,1)$. Each violates one of the
bounds. We must use $J=2$, or $W=(a+b)/2$. This fixes the factor of two with
finitely many comparisons. It works in either direction by reversing the two
records. Now $b-a=\mu(u_b-u_a)/2$.

Measure volumes in units of the box today. Take two volumes $1/x_i>1/x_j$. If
the smaller box contains extra energy equal to the work of compression, the mean
pressure $P$ between them obeys

$$
\frac{u_j}{x_j}-\frac{u_i}{x_i}
=P\left(\frac{1}{x_i}-\frac{1}{x_j}\right),\qquad
\frac{u_j-u_i}{x_j-x_i}
=\frac{u_i+P}{x_i}=\frac{u_j+P}{x_j}.
$$

For adjacent intervals use their common endpoint. An increase in mean pressure
can only increase the slope of density and hence of the rate. The same slope
argument works for increases by successively larger nonnegative factors per unit
density if density is nondecreasing.

[ExpansionRate.lean](../../checks/ExpansionRate.lean) checks the finite
identities, including the two comparisons for $J$. It also checks the algebra
for the curvature comparison below. It assumes the equations and leaves the
calculus, observations and numerical bounds to the separate arguments here.

```sh
cd space/lean/ReasonSpace
lake env lean ../../../physics/gravity/notes/checks/ExpansionRate.lean
```

## Test a strength that follows the expansion

In the smooth model, using a varying strength in a field equation with a
**fixed** constant term and conserved matter would
[force the strength to be constant](../cosmology/distance_bound.md#why-not-just-turn-up-the-strength-early).
Use only
[launch differences](../cosmology/expansion.md#what-if-the-observer-compares-two-launches).
For a homogeneous fluid the remaining multiple of the metric can adjust. For
example, writing $\mathcal G_{\mu\nu}+\lambda g_{\mu\nu}=(8\pi G/c^4)T_{\mu\nu}$
with $\mathcal G$ the Einstein tensor gives $\dot\lambda=-(8\pi/c^4)u\dot G$ by
conservation. The integration constant is free.

That freedom is limited. For example, take pressureless matter at rest in
synchronous coordinates on a connected region. In these coordinates conservation
also requires $\partial_i\lambda=(8\pi/c^4)T^\mu{}_i\partial_\mu G=0$. If $G$ is
the same function of the present everywhere, the equation for $\dot\lambda$ must
now give the same answer at two locations with different densities. This forces
$\dot G=0$ whenever the densities differ. A changing common strength needs more
physics to cover even this clumped example.

The [three readings](../cosmology/expansion.md#three-readings) need only the
previously loaded DESI files. The lower bound on the volume distance is weakest
with that measurement shifted down. For the upper bound shift the middle radial
reading up and the last down. These choices also maximize the upper bound on the
ratio of the two means of $G/H$. The last lines prepare a separate four-reading
check. We round those intervals outward.

```python
i, j, k = 0, h[2], h[-1]
assert (z[i], z[j], z[k]) == (0.295, 0.934, 2.33)
X = (1 + z) ** 3
r = (X[j] - 1) / (X[k] - X[j])
for nerr in [0, 1, 2, 3, 4]:
    a, b, c = obs[[i, j, k]] + sigma[[i, j, k]] * [-nerr, nerr, -nerr]
    today = (1 + r) / b - r / c
    ratio = r * (1 / c - 1 / b) / (1 / b - z[i] / a)
    assert today > z[i] / a and 1 / b > z[i] / a
    print(
        nerr,
        "volume, limit, scale required, allowed, slope ratio",
        np.round([a, z[i] / today, a / z[i], 1 / today, ratio], 6),
    )

# The separate test allowing spatial curvature needs four measurements.
test = np.array([m[0], j, k, m[-1]])
assert np.all(z[test] == [0.51, 0.934, 2.33, 2.33])
low = (obs - 4 * sigma)[test]
high = (obs + 4 * sigma)[test]
print("four bounds", low, high)
assert low[0] > 12.914 and low[1] > 16.837 and high[1] < 18.446
assert low[2] > 8.227 and high[3] < 41.116
```

## Allow either sign of curvature

Write $t=1+z$, $x=t^3$, $C=-K r_d^2$, $F=H r_d/c$ and $d=1/F$. Positive $C$
means open space. With spatial curvature $K$, the difference of launches gives
$\dot H-Kc^2/a^2=-4\pi G(u+p)/c^2$. Using $\dot x=-3Hx$ gives

$$
F'=L(x)+\frac{C}{3t F},\qquad
L(x)=\frac{4\pi r_d}{3c^3}\frac{G}{H}u'(x).
$$

Primes differentiate in $x$. We need only $F>0$ and $L$ nonnegative and
nondecreasing. This covers $G=BH$ with the assumptions about pressure. Let
$y(z)=\int_0^z d(s)\,ds$. The transverse measurement $M=D_M/r_d$ is $S_C(y)$,
where

$$
S_C(y)=
\begin{cases}
\sinh(\sqrt C\,y)/\sqrt C & C>0,\\
y & C=0,\\
|\sin(\sqrt{-C}\,y)|/\sqrt{-C} & C<0.
\end{cases}
$$

### Compare a whole interval of curvatures at once

Choose $C_+\ge\max(C,0)$ and a positive comparison curve $R$ satisfying
$R'=\ell+C_+/(3tR)$ with constant $\ell\ge0$. We use the following fact.

**If $d$ is above $1/R$ at two redshifts it stays above it in between.**

To see this, put $\delta=F-R$. Subtract the two equations.

$$
\delta'+\frac{C}{3tFR}\delta
=L-\ell+\frac{C-C_+}{3tR}.
$$

The right side is nondecreasing because $tR$ increases. Multiply by the positive
integrating factor for the left side. The weighted difference can only go down
and then up, including the cases of going in just one direction. If it is
negative at both ends it must be negative throughout. This proves the claim.

Use the following intervals from the four-error calculation above.

| Redshift | Required radial $d$ | Required transverse $M$ |
| -------: | ------------------: | ----------------------: |
|    0.510 |                     |         at least 12.914 |
|    0.934 |    16.837 to 18.446 |                         |
|    2.330 |      at least 8.227 |          at most 41.116 |

For each comparison write $Y(z)=\int_0^z 1/R(s)\,ds$ using redshift as the
integration variable. We choose $R$ to give $S_{C_+}(Y(0.510))<12.914$ and
$1/R(2.330)<8.227$. Because $S_C(y)\le S_{C_+}(y)$ and $S_{C_+}$ is increasing,
the first condition requires $y(0.510)>Y(0.510)$. Somewhere below 0.510 the true
$d$ must exceed $1/R$. It does so again at 2.330. Thus from 0.510 to 2.330 both
$d>1/R$ and $y>Y$.

There are three ways to finish.

1. For **all $C\le0.000172$** the first comparison has $1/R(0.934)>18.449$, too
   high.
2. For each remaining range $0<C_-\le C\le C_+$ up to $0.0013$ we choose the
   curve so that $S_{C_-}(Y(2.330))>41.120$. The transverse distance must be
   even larger, since $S_C$ increases in both arguments here.
3. For **$C\ge0.0013$** the equation itself gives $F^2\ge C(t^2-1)$ by
   integrating $2FF'$ from today. At 0.934 this requires $d<16.837$.

We found the comparison curves by looking for gaps in these particular data. The
result concerns membership in a box of measurement errors. No sampling
probability is assigned to the search.

### Check the numerical inequalities

Each row in `cases` specifies $C_+$, $R(0)$ and $\ell$. The first range has no
lower limit. Later ranges start at the previous upper limit. These numbers
choose test curves and are absent from the proposed Rule.

Across a step in redshift let $A=\ell\Delta x$ and $B=C_+\Delta(t^2)/2$. The
increase in $R$ is bounded by $A+B/R_{\mathrm{end}}$ from below and
$A+B/R_{\mathrm{start}}$ from above. We can use the upper bound on the next
value immediately in the lower bound. Similarly use the two ends for $1/R$ to
bound $Y$. Round outward with integers after every operation. For $C\ge0$ write
$S_C(y)=y\sum_{i\ge0}(Cy^2)^i/(2i+1)!$. After nine terms the remainder is less
than twice the first omitted term for $Cy^2<4$. Floats are used only to display
the bounds in this block.

```python
from fractions import Fraction as Q
from math import factorial

# A row lists the upper curvature in units of 10^-7, R(0)
# in 10^-8, and the constant part of its slope in 10^-9.
cases = [
    (1720, 3635839, 2007581),
    (1737, 3634684, 2003997),
    (1763, 3633629, 1998981),
    (1804, 3631926, 1991054),
    (1867, 3629358, 1978927),
    (1965, 3625322, 1960088),
    (2117, 3619066, 1930995),
    (2352, 3609395, 1886309),
    (2717, 3594274, 1817516),
    (3282, 3570819, 1712563),
    (4158, 3534189, 1553185),
    (5516, 3476985, 1313522),
    (7621, 3387627, 957644),
    (10884, 3248300, 437240),
    (13000, 3233576, 182089),
]


def transverse(y, C, upper):
    # For C>=0 the power series is positive.
    u = C * y * y
    assert 0 <= u < 4
    total = sum(u**i / factorial(2 * i + 1) for i in range(9))
    return y * (total + (2 * u**9 / factorial(19) if upper else 0))


def bound(N):
    assert N % 1000 == 0
    scale = 10**16
    k = N // 1000

    def up(a, b):
        return (a + b - 1) // b

    prev = None
    results = []
    for cap, start, slope in cases:
        C = Q(cap, 10**7)
        # Lower and upper bounds for R and for the integral of 1/R.
        lo = hi = start * 10**8
        p = q = 0
        for i in range(N, N + 2330 * k):
            A = scale * slope * (3 * i * i + 3 * i + 1)
            a = 10**9 * N**3
            B = scale**2 * cap * (2 * i + 1)
            b = 2 * 10**7 * N * N
            new_hi = hi + up(A, a) + up(B, b * lo)
            new_lo = lo + A // a + B // (b * new_hi)
            p += scale**2 // (N * new_hi)
            q += up(scale**2, N * lo)
            lo, hi = new_lo, new_hi
            if i + 1 == N + 510 * k:
                near = transverse(Q(q, scale), C, True)
            if i + 1 == N + 934 * k:
                mid = Q(scale, hi)
        far = Q(scale, lo)
        assert near < Q("12.914") and far < Q("8.227")
        if prev is None:
            assert mid > Q("18.446")
        else:
            mid = transverse(Q(p, scale), prev, False)
            assert mid > Q("41.116")
        results.append([float(v) for v in [near, mid, far]])
        prev = C
    assert prev * (Q("1.934") ** 2 - 1) * Q("16.837") ** 2 > 1
    print("steps per unit, first range", N, np.round(results[0], 6))
    a, b, c = np.array(results[1:]).T
    print("positive ranges", np.round([max(a), min(b), max(c)], 6))


for N in (10000, 20000):
    bound(N)
```

## Planck samples

Use the four base [Planck](https://arxiv.org/abs/1807.06209) chains containing
the temperature, polarization and lensing likelihoods. The file names have no
suffix indicating a later update with galaxy distances or supernovae. Check the
archive flag for prior removal of the initial samples. Use the first column as a
frequency weight and skip the second, which contains the negative log
likelihood. Treat the derived Hubble rate and drag scale as a pair within every
sample.

The last entry is $c/(H_0r_d)$ in the units of the archive. The other entries
include physical density parameters, the fluctuation amplitude $\sigma_8$ and
$S_8$. All of these are inferences conditional on the Planck base model.

```python
from zipfile import ZipFile

with ZipFile(
    checked(
        "planck.zip", "c822935edcea50afc52b1616c94a84889ab8a9e5b87431b0aa2b9160e96f03c8"
    )
) as arc:
    subset = "plikHM_TTTEEE_lowl_lowE_lensing"
    root = f"base/{subset}/base_{subset}"
    assert b"burn_removed=T" in arc.read(root + ".properties.ini")
    keys = [
        r.split()[0].rstrip("*")
        for r in arc.read(root + ".paramnames").decode().splitlines()
        if r.strip()
    ]
    use = ["H0", "omegam", "rdrag", "omegabh2", "omegach2", "omeganuh2", "sigma8", "S8"]
    cols = [0] + [keys.index(k) + 2 for k in use]

    def load_chain(index):
        with arc.open(root + f"_{index}.txt") as f:
            return np.loadtxt(f, usecols=cols)

    chains = [load_chain(i) for i in range(1, 5)]
wt, H0, om, rd, wb, wc, wn, s8, S8 = np.vstack(chains).T
wt = wt / wt.sum()
scale = 299792.458 / (rd * H0)


def stats(table, weight=wt):
    table = np.atleast_2d(table)
    mu = table @ weight
    res = table - mu[:, None]
    return mu, (res * weight) @ res.T


values = np.array([H0, om, rd, wb, wc, wn, s8, S8, scale])
mean_pl, cov_pl = stats(values)
print([len(c) for c in chains], len(wt))
for name, x, sig in zip(use + ["scale"], mean_pl, np.sqrt(np.diag(cov_pl))):
    print(name, round(x, 7), round(sig, 7))
print("r_m_scale", cov_pl[1, -1] / np.sqrt(cov_pl[1, 1] * cov_pl[-1, -1]))
```

## Predict the distances and update the weights

Use 16-point Gauss–Legendre quadrature for each redshift and check against 32
points. We use the flat matter plus constant formula at $z\le 2.33$. We treat
the massive neutrino contribution as matter at these redshifts. Adding a
radiation fraction of 0.00008 at fixed present matter fraction is a sensitivity
check on the late distance integral. The sound ruler comes from the chains in
either case. We are not omitting radiation in a calculation of the early plasma.

For the predictive comparison use the mean and covariance of the 13 distances
under the original weights. Simulate from the actual weighted sample
distribution with added Gaussian observational noise. A draw reuses one common
parameter sample across the entire vector. Reweight by the DESI likelihood only
**after** making this comparison. The reciprocal sum of squared normalized
weights describes concentration of the new weights. It does not correct for
chain autocorrelation.

```python
def predict(mass, k, radiation=0, n=16):
    # All samples for one redshift at a time
    grid, coeff = np.polynomial.legendre.leggauss(n)

    def dh(t):
        return 1 / np.sqrt(
            1 + mass * ((1 + t) ** 3 - 1) + radiation * ((1 + t) ** 4 - 1)
        )

    pred = [None] * len(z)
    for j in [0, *m]:
        red = z[j]
        d = red / 2 * sum(c * dh(red / 2 * (1 + x)) for x, c in zip(grid, coeff))
        hval = dh(red)
        if j == 0:
            pred[j] = k * (red * d**2 * hval) ** (1 / 3)
        else:
            pred[j] = k * d
            other = h[z[h] == red][0]
            pred[other] = k * hval
    return np.array(pred)


def discrepancy(pred, weight):
    mu, c = stats(pred, weight)
    diff = mu - obs
    total = cov + c
    return diff @ np.linalg.solve(total, diff), mu, c


pred = predict(om, scale)
assert np.allclose(pred, predict(om, scale, n=32), rtol=1.0e-11, atol=1.0e-12)
q0, mu, c = discrepancy(pred, wt)
print(
    "Predictive Q, Gaussian tail and Q at fixed means",
    q0,
    chi2.sf(q0, 13),
    (mu - obs) @ inv @ (mu - obs),
)
print("Predicted values, errors and residuals")
print(
    np.stack([mu, np.sqrt(np.diag(c)), (mu - obs) / np.sqrt(np.diag(c + cov))]).T.round(
        4
    )
)
for part in chains:
    ww, hh, mass, r = part[:, :4].T
    print(
        "single chain",
        discrepancy(predict(mass, 299792.458 / (hh * r)), ww / ww.sum())[0],
    )
print("with radiation fraction 0.00008", discrepancy(predict(om, scale, 8e-5), wt)[0])


# Compare the Gaussian tail with simulated observations from the weighted mixture.
rng = np.random.default_rng(20261220)
chol = np.linalg.cholesky(cov)
factor = np.linalg.inv(cov + c)
count = 0
for j in range(25):
    indexes = rng.choice(len(wt), 10000, p=wt)
    x = pred[:, indexes] + chol @ rng.normal(size=(13, len(indexes))) - mu[:, None]
    count += np.sum((x * (factor @ x)).sum(0) >= q0)
print("Predictive draws as far", count, "of", 250000)


def with_distances(pred, w):
    d = pred - obs[:, None]
    power = (d * (inv @ d)).sum(axis=0)
    p = w * np.exp(-power / 2)
    return p / p.sum()


post = with_distances(pred, wt)
update, variance = stats(values, post)
print("Effective weight count", 1 / (post @ post), "largest weight", post.max())
for name, x, u in zip(use + ["scale"], update, np.sqrt(np.diag(variance))):
    print("Updated", name, x, u)
```

[Testing the distance calibration](supernovae.md) ·
[Source record](../verification.md)
