# Refit the cesium fringes

[The source as a probe](../paths/a_fresh_copy.md) ·
[Where the readings come from](../verification.md#two-sources)

Get the two versions of Figure 2 from
[the original release](https://doi.org/10.5281/zenodo.7187202) and
[the update](https://doi.org/10.5281/zenodo.15227841). Put the tables beside the
extracted code as follows. We used Python 3.13 with NumPy 2.5.5 and SciPy
1.18.1.

```sh
mkdir -p data
curl -fLsS 'https://zenodo.org/records/7187202/files/Fig2.csv?download=1' -o data/minuteFig2.csv
curl -fLsS 'https://zenodo.org/records/15227841/files/Fig2%20-%20new.csv?download=1' -o data/minute2.csv
sha256sum data/minuteFig2.csv data/minute2.csv
```

```text
af48be5a03b26d1ad8d692e709c0f83474096e84d212d1a5209f2b8e70a71618
f06f54948731eacb340a340454461b31abb011c96c297aa80b5da1192f952a07
```

## Contrast in an exit population

Each row contains a table and a fitted expression. Read only the table. The
first seven scans in the two versions agree to rounding within
$1.4\times10^{-17}$. The update includes twenty points at about 70 seconds. The
asymmetry is the difference of the two output populations divided by their sum.
The authors removed offsets in plotting it. A constant subtraction does not
affect the slopes below.

The [paper](https://arxiv.org/pdf/2210.07289) gives the lattice wavelength 943
nm, a gap of about 1.9 micrometers and the cesium recoil energy in frequency
units for 852 nm light. The gap corresponds to four half-wavelengths. From the
recoil of a photon with momentum $h/\lambda$,

$$
f_r=\frac{h}{2m\lambda^2},\qquad
s=\frac{\hbar}{m}=\frac{f_r\lambda^2}{\pi}.
$$

Here $h$ is Planck's constant. We use these rounded values as inputs, including
in the atom's inertia below. We don't need an atomic mass unit.

Fit an intercept and coefficients $a,b$ on the sine and cosine at fixed angular
frequency $\omega$. Contrast is the length of the vector $(a,b)$. Report its
local standard error by projecting the fitted covariance along the vector. Near
zero that approximation is unreliable. Test the null of both coefficients zero
together by the reduction of residual sum of squares relative to fitting just
the intercept. Use 2 and 17 degrees of freedom.

We give each point in a scan the same weight. Within a scan the error model
assumes independent normal errors of common unknown variance. Subtracting a
common offset from all points still gives the same test. Different scans can
have different noise. The last part also asks which frequency fits each group
best within 20,000 to 60,000 radians per second by minimizing the sum of log
residual sums of squares. The scans have equal sizes. This is a local frequency
check over a range picked using the expected rate. Discrete sampling permits
other aliases.

```python
import csv
import json
from pathlib import Path
from math import pi, hypot, log, log1p, sqrt, expm1
import numpy as np
from scipy.optimize import minimize_scalar
from scipy.stats import f as fdist, chi2


def readscan(name):
    with open(Path("data") / name, newline="") as f:
        rows = csv.reader(f)
        next(rows)
        return [
            np.array(json.loads(a.replace("{", "[").replace("}", "]"))) for a, b in rows
        ]


scans = readscan("minute2.csv")
early = readscan("minuteFig2.csv")
print(
    "scans",
    len(scans),
    [len(s) for s in scans],
    "max difference in shared entries",
    max(abs(a - b).max() for a, b in zip(early, scans)),
)
s = 2066.3 * (852e-9) ** 2 / pi
hbar = 6.62607015e-34 / (2 * pi)
g = 9.81
d = 4 * 943e-9 / 2
omega = g * d / s
print("s, m, rate", s, hbar / s, omega)


def design(data, rate, offset=True):
    t, y, err = data.T
    angle = rate * (t - t.mean())
    X = np.column_stack([np.sin(angle), np.cos(angle), np.ones_like(t)])
    return X[:, : 3 if offset else 2], y


def armfit(data, rate, offset=True):
    X, y = design(data, rate, offset)
    a = np.linalg.lstsq(X, y, rcond=None)[0]
    C = hypot(a[0], a[1])
    rss = np.sum((X @ a - y) ** 2)
    df = len(y) - len(a)
    cov = rss / df * np.linalg.inv(X.T @ X)
    Cerror = sqrt(a[:2] @ cov[:2, :2] @ a[:2]) / C
    Fstat = (np.sum((y - y.mean()) ** 2) / rss - 1) * df / 2
    prob = fdist.sf(Fstat, 2, df)
    maxerr = sqrt(2 * fdist.isf(0.05, 2, df) * np.linalg.eigvalsh(cov[:2, :2])[-1])
    return C, Cerror, rss, prob, C - maxerr, a, cov


for q in scans:
    C, e, rss, p, low, a, cov = armfit(q, omega)
    c0 = armfit(q, 38700)[0]
    print(
        f"{q[:, 0].mean():>8.4f} {C:.5f} {e:.5f} {p:.4g} {low:.5f} {c0:.5f} {armfit(q, 38700, False)[0]:.5f} {a[2]:+.5f}"
    )
ps = [armfit(q, omega)[3] for q in scans]
for j in (2, 3, 8):
    print(j, chi2.sf(-2 * sum(map(log, ps[-j:])), 2 * j))


def ratescan(rate, rows):
    return sum(log(armfit(s, rate)[2]) for s in rows)


for q in [scans[:2], scans[:5], scans, scans[5:]]:
    opt = minimize_scalar(ratescan, bounds=(20000, 60000), args=(q,), method="bounded")
    print(opt.x, opt.fun, ratescan(omega, q), ratescan(38700, q))
```

At 30, 60 and 70 seconds we find individual null probabilities of 0.0086, 0.017
and 0.048. Combining the last two by Fisher's method, assuming independence of
the scans, gives 0.0068. Those checks use the expected frequency. They are for
the plotted means, without the original exposures or a model for slow drift. The
first five all have individual probabilities below $2\times10^{-10}$ on the same
assumptions.

Our late contrasts differ slightly from the authors' 4.36, 4.21 and 2.86 percent
in Extended Data Table 1. The supplied plot expressions have amplitudes 4.37,
4.21 and 2.71 percent. Even using their nominal 38.7 radians per millisecond and
either fixing the offset at zero or fitting it doesn't recover all those values.
The largest difference from the table is less than half a percentage point. We
haven't reconstructed their full reduction from exposures. The 70 second data
were acquired after an apparatus change.

## The most we can lose

For each scan take the $2\times2$ covariance $S$ of the sine and cosine
coefficients. The usual joint confidence ellipse for the two coefficients has
longest radius $\sqrt{2F_{2,17}(1-\alpha)\lambda_{\max}(S)}$, with $F$ denoting
a quantile. Subtract that radius from the fitted length for a conservative lower
bound. Use $\alpha=0.05/8$ for each ellipse. The union bound then allows us to
use any of the eight scans with at least 95 percent simultaneous coverage under
the stated model. This does not account for an error in frequency, apparatus
systematics or assembly of the plotted points. Use the shortest hold in each
scan and treat contrast as constant over the additional 380 microseconds.

For initial contrast at most one this gives the tightest loss rate at 15.05
seconds. With the apparatus maximum of one half, 10.01 seconds gives about 0.112
per second. The code uses $N=T/\tau$ marks. Taking an integer part would have no
effect at the displayed precision for the tick durations considered.

The last two columns of the first block below give the small-amplitude tick
threshold $(t_m^2/\Gamma)^{1/3}$ for the single-copy trial with variable tick,
and the lower estimate $M^2/(\tau\Gamma)$ for the number of independent
contributors with a Planck tick. Here $t_m=Gm/c^3$. The exact count bound is
$M^2/(\exp(\tau\Gamma)-1)$. Use `expm1` for that denominator. Across these
positive bounds the approximation is accurate to the displayed precision.

The second block repeats the estimates with alternative weighting, dropping one
point at a time, and changing the expected frequency by half a percent in either
direction. The column `HC3max` uses the largest standard error along any
direction in the coefficient plane under the HC3 estimate of unequal variances.
The results are sensitivity checks.

```python
G = 6.67430e-11
light = 299792458
tau = sqrt(hbar * G / light**5)
time_m = G * (hbar / s) / light**3
M = time_m / tau
print("Cs + hypothetical tick", tau, time_m, M, tau / log1p(M * M))
for j, q in enumerate(scans):
    C, e, rss, p, low, a, cov = armfit(q, omega)
    lower = C - sqrt(
        2
        * fdist.isf(0.05 / len(scans), 2, len(q) - 3)
        * np.linalg.eigvalsh(cov[:2, :2])[-1]
    )
    if lower <= 0:
        continue
    T = q[:, 0].min()
    rate = -log(lower) / T
    print(
        j,
        lower,
        rate,
        -expm1(-rate * tau),
        (time_m**2 / rate) ** (1 / 3),
        M**2 / (tau * rate),
    )
```

```python
for q in scans:
    X, y = design(q, omega)
    a = np.linalg.lstsq(X, y, rcond=None)[0]
    r = y - X @ a
    H = X @ np.linalg.inv(X.T @ X) @ X.T
    stat = np.linalg.solve(X.T @ X, X.T)
    V = stat * (r / (1 - H.diagonal()))[None, :]
    D = np.sqrt(np.linalg.eigvalsh((V @ V.T)[:2, :2])[-1])
    p = q[:, 2] ** -1
    b = np.linalg.lstsq(X * p[:, None], y * p, rcond=None)[0]
    print(
        "t,HC3max,weighted, range when dropping one",
        q[:, 0].mean(),
        D,
        np.linalg.norm(b[:2]),
        np.min(np.linalg.norm(a[:, None][:2] - V[:2], axis=0)),
        np.max(np.linalg.norm(a[:, None][:2] - V[:2], axis=0)),
    )
for b in (1, 0.5):
    for q in [scans[3], scans[4]]:
        print("initial", b, "T", q[0, 0])
        for omega2 in [omega * 0.995, omega, omega * 1.005]:
            C, e, rss, p, low, a, cov = armfit(q, omega2)
            lower = C - sqrt(
                2
                * fdist.isf(0.05 / len(scans), 2, len(q) - 3)
                * np.linalg.eigvalsh(cov[:2, :2])[-1]
            )
            rate = -log(lower / b) / q[:, 0].min()
            print("contrast,decay,max lost per mark", lower, rate, rate * tau)
```
