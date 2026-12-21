# Checking expansion with arbitrary speeds

> **[Traditional physics and experiments](../README.md)** · The kinematics of an
> expanding population and a model for the light signal supply the distance law.

[Which speeds are possible?](../cosmology/hidden_speeds.md) ·
[Nearby supernovae](../cosmology/nearby_ruler.md)

Use the two DESI files from [the distance calculation](distances.md) and the two
Pantheon+ files from [the supernova calculation](supernovae.md). No
early-universe chain is needed. We used Python 3.13, NumPy 2.5.5 and SciPy
1.18.1. From this directory with the files under `data`, run

````sh
awk '/^```python$/ {inside=1; next} /^```$/ {inside=0} inside' free_expansion.md |
  OPENBLAS_NUM_THREADS=1 python3 -
````

[ExpansionShape.lean](https://github.com/mkanat/axioms/blob/main/physics/gravity/notes/checks/ExpansionShape.lean)
checks the algebraic signs after differentiation and clearing denominators, the
initial inequality, the comparison with a line, and the convexity inequality for
the reciprocal square root. The continuum assumptions, calculus, data and
statistics are separate. From the repository root use

```sh
cd space/lean/ReasonSpace
lake env lean ../../../physics/gravity/notes/checks/ExpansionShape.lean
```

## Survey inputs

Use the DESI measurement labels to pair transverse and radial distances. For
minimum variance nonnegative normalized weights solve the nonnegative least
squares problem using the Cholesky factor, then check the optimality conditions.

```python
from hashlib import sha256
from pathlib import Path

import numpy as np
from scipy.optimize import minimize_scalar, brentq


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


from scipy.linalg import cholesky, solve_triangular
from scipy.optimize import nnls


def nonnegative(v):
    L = cholesky(v, lower=True)
    b, _ = nnls(L.T, solve_triangular(L, np.ones(len(v)), lower=True))
    w = b / b.sum()
    # Necessary and sufficient for this convex problem.
    assert min(w) >= 0 and abs(w.sum() - 1) < 1.0e-9
    assert np.min(v @ w) >= w @ v @ w - 1.0e-8
    return w
```

## Testing the middle

For a fixed split, form one measurement in each region using positive linear
combinations of radial readings, transverse increments over the region, and the
volume distance in the low group. First scale each by a fixed reference with
$s=0$, matter fraction 0.3 and overall distance scale one. These factors and the
weights depend on the survey design and covariance. Keep the same coefficients
for every comparison.

Call either outer measurement $A$ and the middle $M$. For a given comparison
curve write $r=A_*/M_*>0$. The
[shape inequality](../cosmology/hidden_speeds.md#convert-the-first-result-to-observed-distances)
requires at least one outer true ratio $r_0=A/M$ to be at most its corresponding
$r$. Use the observed statistic

$$
Z(r)=\frac{\widehat A-r\widehat M}
{\sqrt{V_A-2rC+r^2 V_M}},
$$

where $C$ is the covariance. At the **true** ratio this is standard normal for a
fixed split and Gaussian errors, whatever the true normalization. The numerator
of the derivative after clearing the positive denominator is

$$
\widehat A C-\widehat M V_A
-r(\widehat A V_M-\widehat M C).
$$

Require this to be nonpositive for every $r\ge0$, verified separately for both
ends. If the check fails, do not reject using this test. When it passes, for any
comparison curve giving both discrepancies at least $z_*$, one of the two fixed
statistics $Z(r_0)$ must be at least $z_*$. This bounds the chance of finding
**any** such comparison by twice the one-sided Gaussian tail. It requires no
independence between the two ends. Summing over ten choices of boundaries gives
the factor 20 in the program. Each speed threshold is a separate hypothesis. The
equal-weight check is an alternative comparison.

We use a root search for the slope where the two observed scores are equal.
Finding one such slope suffices for the test. Check quadrature by doubling the
order. The last calculation fits the two-component family by ordinary
generalized least squares. Its numerical score is separate from the inequality
test.

```python
from scipy.optimize import nnls
from scipy.special import roots_legendre
from scipy.stats import norm


def integrals(t, f, n=48):
    u, w = roots_legendre(n)
    return (t / 2) * (f(t[:, None] * (u + 1) / 2) @ w)


def distance(s, omega, n=48):
    def y(t):
        return (1 + omega * ((1 + t) ** 3 * (1 + s * t) - 1)) ** -0.5

    pred = y(z)
    x = integrals(z, y, n)
    pred[m] = x[m]
    pred[0] = (z[0] * x[0] ** 2 * pred[0]) ** (1 / 3)
    return pred


ref = distance(0, 0.3)


def rows(i, j, unit=False):
    blocks = [
        np.array([I[0], I[m[i]]]),
        np.array([*I[h[i : j + 1]], I[m[j]] - I[m[i]]]),
        np.array([*I[h[j + 1 :]], I[m[-1]] - I[m[j]]]),
    ]
    P = []
    for a in blocks:
        scale = a @ ref
        # Weight estimators with a common fiducial response of one
        mat = a / scale[:, None]
        if unit:
            weights = np.ones(len(mat)) / len(mat)
        else:
            weights = nonnegative(mat @ cov @ mat.T)
        P.append(weights @ mat)
    return np.array(P)


def survey(s, ij=(0, 3), n=48, unit=False, details=False):
    P = rows(*ij, unit)
    a = P @ obs
    predcov = P @ cov @ P.T
    b = a[1]
    end = np.array([0, 2])
    var = predcov.diagonal()
    cross = predcov[end, 1]
    # Z(r) decreases throughout r>=0 for these observed values
    assert np.all(a[end] * cross < b * var[end])
    assert np.all(a[end] * var[1] > b * cross)

    def trial(omega, display=False):
        values = P @ distance(s, omega, n)
        r = values[end] / values[1]
        d = P[end] - r[:, None] * P[1]
        S = np.sqrt(np.diag(d @ cov @ d.T))
        Z = (d @ obs) / S
        if display:
            print("split, mean, omega", ij, s, omega)
            print("low, middle, high", a)
            print("scale ratios, residuals, errors, Z", r, d @ obs, S, Z)
            print("coefficients", P.round(7))
        return Z

    omega = brentq(lambda t: np.diff(trial(t))[0], 0.0, 1e3)
    Z = trial(omega, details)
    assert abs(Z[0] - Z[1]) < 1e-8
    return Z.min()


splits = [(i, j) for i in range(4) for j in range(i + 1, 5)]


def trialset(s, unit=False):
    a = np.array([survey(s, ij, unit=unit) for ij in splits])
    print("s", s, "Z", a.round(4), "tail bound", min(1, 20 * norm.sf(a.max())))
    return a


print("Redshifts", z[h], "pairs", splits)
for s in [0, 0.02, 0.05, 0.1, 0.15, 0.25, 0.50, 1.0]:
    vals = trialset(s)
    for ij, score in zip(splits, vals):
        assert abs(survey(s, ij, n=96) - score) < 2e-9
survey(0.15, details=True)
survey(1.0, details=True)
print("Equal weights within each group")
for s in [0.0, 0.15, 0.25, 1.0]:
    trialset(s, True)


# Conditional fits in the limiting family only.
def score(s):
    def trial(omega):
        v = distance(s, omega)
        common = v @ inv @ obs / (v @ inv @ v)
        diff = obs - common * v
        return diff @ inv @ diff, common

    om = minimize_scalar(lambda t: trial(t)[0], bounds=(0, 1.5), method="bounded").x
    print("fit", s, round(om, 6), np.round(trial(om), 6))


for s in [0, 0.01, 0.02, 0.05, 0.10, 0.15, 0.25, 0.5, 1.0]:
    score(s)
```

## Lower bound for each redshift

Rows act directly on the ordered data vector. For a check, generate 160 positive
mixtures including speeds at both endpoints and compare their actual distances
to the bounds. Check the three-region relation on the same examples.

```python
# Use a reference shape to compare positive mixtures of any speeds.
# b is a test choice, fixed across the observations in each comparison.
def distance_rows(red, b=1 / 6, only="both", n=48):
    def w(z):
        return (1 + b * ((1 + z) ** 4 - 1)) ** -0.5

    def u(z):
        return ((1 + z) ** 4 - 1) * w(z) ** 2

    def A(z):
        return integrals(z, w, n)

    def mean(z):
        return integrals(z, lambda t: w(t) * u(t), n) / A(z)

    # Use the closer two radial measurements.
    lm = mean(red)
    first = z[:2]
    length = A(first)
    loc = mean(first)
    loc[0] = (2 * loc[0] + u(first[0])) / 3
    length[0] = (first[0] * length[0] ** 2 * w(first[0])) ** (1 / 3)
    out = np.zeros((len(red), len(z)))
    count = np.zeros(len(red))
    for i in [0, 1]:
        for j in h[:2]:
            if only == "angular" and i == 0:
                continue
            if only == "same" and (i == 0 or j != h[0]):
                continue
            if only == "next" and (i == 0 or j != h[1]):
                continue
            choose = red <= z[i]
            r = (loc[i] - lm[choose]) / (u(z[j]) - loc[i])
            out[choose, i] += (1 + r) / length[i]
            out[choose, j] -= r / w(z[j])
            count[choose] += 1
    chosen = count > 0
    out[chosen] *= (A(red[chosen]) / count[chosen])[:, None]
    use = red > z[m[0]]
    assert np.all(use != chosen)
    j = np.searchsorted(z[m], red[use])
    t = (red[use] - z[m[j - 1]]) / (z[m[j]] - z[m[j - 1]])
    out[use] = (1 - t[:, None]) * I[m[j - 1]] + t[:, None] * I[m[j]]
    return out


def test_shapes():
    # Sample positive populations, including speeds at both endpoints.
    rng = np.random.default_rng(725)
    red = np.array([0.01, 0.12, 0.295, 0.301, 0.51, 0.56, 0.8, 1.18, 2.22])
    A = distance_rows(red)
    B = distance_rows(red, n=96)
    assert np.max(abs(A - B)) < 1e-11
    for k in range(160):
        v = np.r_[0.0, rng.uniform(size=6), 1.0]
        coef = rng.uniform(size=len(v)) ** 4
        coef /= coef.sum()
        omega = 10 ** rng.uniform(-2, 0.3)
        s = coef @ v

        def y(t):
            t = 1 + t
            return (
                1
                + omega * (t**3 * (np.sqrt(1 + (t[..., None] ** 2 - 1) * v) @ coef) - 1)
            ) ** -0.5

        radial = y(z)
        x = integrals(z, y)
        vals = radial.copy()
        vals[m] = x[m]
        vals[0] = (z[0] * x[0] ** 2 * radial[0]) ** (1 / 3)
        assert np.all(A @ vals <= integrals(red, y) + 1e-11)
        P = rows(*splits[k % len(splits)])
        ratio = (P @ vals) / (P @ distance(s, 10 ** rng.uniform(-2, 0.3)))
        assert ratio[1] >= min(ratio[0], ratio[2]) - 1e-10


test_shapes()

for b in [0, 1 / 6]:
    v = distance_rows(np.array([0.1]), b, only="next" if b == 0 else "both")[0]
    print("Near 0.1", v, v @ obs, np.sqrt(v @ cov @ v))
```

## Uncertainty of the ruler bound

Let $y_i$ be the calibrated natural logarithm of transverse distance in Mpc. Use
$z_{\mathrm{HD}}$ for the expansion estimate and the heliocentric redshift in
the photon flux factor. Let $B_i$ be the linear lower bound on transverse
distance in acoustic ruler lengths. All measured values carry hats. We estimate
the log upper bound by

$$
L=\sum_i w_i(\widehat y_i-\ln\widehat B_i),\qquad
w_i\ge0,\quad \sum_i w_i=1.
$$

The weights use no observed distance residuals. Under the stated physical
assumptions, if $B_i>0$, concavity of the logarithm gives

$$
\ln r_d-L\le
\sum_i w_i\left[\frac{\widehat B_i-B_i}{B_i}
-(\widehat y_i-y_i)\right].
$$

The right side is Gaussian under the assumed noise model. It has fixed but
unknown denominators. Let $C$ be the covariance of the measured bounds and $V$
that of the calibrated $y_i$. Construct $B_i^\pm=\widehat B_i\pm6\sqrt{C_{ii}}$.
With $n$ light curves the chance of any true value falling outside its interval
is at most $\epsilon=2n\,\Phi(-6)$. We require positive lower endpoints and make
no rejection if the check fails.

For an upper bound on the survey variance $S$, sum $w_iw_j C_{ij}/(B_i^-B_j^-)$
for nonnegative entries of $C$ and $w_iw_j C_{ij}/(B_i^+B_j^+)$ for negative
entries. Use $\sigma=\sqrt{S+w^{\mathsf T}Vw}$ under independence, or
$\sqrt S+\sqrt{w^{\mathsf T}Vw}$ to allow any cross covariance. With
$\alpha=\Phi(-3)$ the reported upper endpoint is

$$
\exp\big[L+\sigma\,\Phi^{-1}(1-\alpha+\epsilon)\big].
$$

On the simultaneous coverage event, exceeding this endpoint requires a Gaussian
excursion of at least that quantile using the true standard deviation. Add
$\epsilon$ for failure of coverage. This gives a one-sided bound without
treating noisy logarithms of the survey measurements as Gaussian. The code also
prints linearized standard errors for orientation and the fixed-comparison tail
bound at 147.09. No uncertainty on the early ruler has been included in those
tails.

The optional weights labelled `fid` use a scale of 30 and a matter fraction of
0.3 solely to estimate the covariance of the comparison. The `cov` option uses
only the supernova covariance to choose the distant weights. The `equal` option
uses all selected light curves equally. All three choices retain shared
calibration errors.

```python
def getcov(n, path):
    x = np.loadtxt(path)
    assert len(x) == n * n + 1 and x[0] == n
    mat = x[1:].reshape(n, n)
    assert np.max(abs(mat - mat.T)) < 3.01e-8
    return (mat + mat.T) / 2


tab = checked(
    "Pantheon+SH0ES.dat",
    "1cb0fc379ef066afdc2ffd1857681cc478024570d8a3eba284fb645775198cf8",
)
cp = checked(
    "Pantheon+SH0ES_STAT+SYS.cov",
    "abf806d966485e64afdb359c87bffc0ecc00d05eff0a31ced66f247385df0fdc",
)
allrows = np.loadtxt(tab, skiprows=1, usecols=(2, 6, 8, 12, 13))
sncov = getcov(len(allrows), cp)


def sample(lo=0.023, top=2.33, calw="cov", filtering="all"):
    cal = allrows[:, 4] == 1
    keep = (~cal) & (allrows[:, 0] >= lo) & (allrows[:, 0] <= top)
    flag = np.loadtxt(tab, skiprows=1, usecols=14).astype(int)
    if filtering == "sh0es":
        keep = (flag == 1) & (~cal)
    red, hel, mag = allrows[keep, :3].T
    stars = allrows[cal, 2] - allrows[cal, 3]
    U = sncov[np.ix_(cal, cal)]
    A = nonnegative(U) if calw == "cov" else np.full(cal.sum(), 1 / cal.sum())
    B = sncov[np.ix_(keep, cal)] @ A
    V = sncov[np.ix_(keep, keep)] + A @ U @ A - B - B[:, None]
    k = np.log(10) / 5
    y = k * (mag - A @ stars - 25) - np.log1p(hel)
    return red, y, V * k * k, A @ stars, keep


def limit(
    lo=0.023,
    top=2.33,
    b=1 / 6,
    method="equal",
    calw="cov",
    case="both",
    cut=6,
    ruler=147.09,
    filtering="all",
    prt=True,
):
    red, y, V, star, keep = sample(lo, top, calw, filtering)
    A = distance_rows(red, b, case)
    C = A @ cov @ A.T
    B = A @ obs
    s = np.sqrt(C.diagonal())
    scale = B - cut * s
    assert scale.min() > 0
    delta = y - np.log(B)
    if method == "fid":
        # Use a fixed reference solely for the statistical weights.
        pred = 30 * integrals(red, lambda t: (1 + 0.3 * ((1 + t) ** 3 - 1)) ** -0.5)
        W = nonnegative(V + C / (pred[:, None] * pred))
    elif method == "cov":
        W = nonnegative(V)
    else:
        W = np.full(len(red), 1 / len(red))
    rhat = np.exp(W @ delta)
    sd = W @ V @ W
    base = W / B
    BA = base @ C @ base
    lowers = W / scale
    uppers = W / (B + cut * s)
    L = lowers @ np.maximum(0, C) @ lowers + uppers @ np.minimum(C, 0) @ uppers
    stat = np.sqrt(L + sd)
    stat2 = np.sqrt(L) + np.sqrt(sd)
    pval = norm.sf(np.log(ruler / rhat) / stat) + 2 * len(red) * norm.sf(cut)
    top3 = rhat * np.exp(norm.isf(norm.sf(3) - 2 * len(red) * norm.sf(cut)) * stat)
    if prt:
        print(
            "rows",
            lo,
            top,
            b,
            case,
            method,
            calw,
            len(red),
            (W > 1e-9).sum(),
            "cal",
            round(star, 6),
        )
        print("limit error upper p", rhat, rhat * np.sqrt(sd + BA), top3, pval)
        print(
            "log errors",
            np.sqrt(sd),
            np.sqrt(BA),
            np.sqrt(L),
            "worst correlation upper",
            rhat * np.exp(norm.isf(norm.sf(3) - 2 * len(red) * norm.sf(cut)) * stat2),
        )
    return rhat, top3, pval, W, A, V


for method in ["equal", "cov", "fid"]:
    for lo, hi in [(0.023, 0.15), (0.023, 0.51), (0.51, 2.33), (0.023, 2.33)]:
        limit(lo, hi, method=method)
limit(calw="equal")
limit(0.023, 0.15, method="cov", filtering="sh0es")
for case in ["angular", "same", "next"]:
    limit(case=case)
for b in [0.0, 0.1, 0.15, 0.20, 0.25, 0.3, 1.0]:
    limit(b=b)
```
