# Checking the expansion against measured distances

[Expansion](../cosmology/expansion.md) ·
[Absolute distances](../cosmology/two_distances.md) ·
[Supernova calculation](supernovae.md)

Use Python 3 with NumPy and SciPy. We ran Python 3.13, NumPy 2.5.5 and SciPy
1.18.1. Save the
[Markdown](https://raw.githubusercontent.com/mkanat/axioms/main/physics/gravity/notes/checks/distances.md)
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
