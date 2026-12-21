# Checking the power of distance with pulsar arrivals

> **[Traditional physics and experiments](../README.md)** · The distance
> exponent is fitted under timing and noise assumptions.

[What shape should the delay have?](../stars/pulse_shape.md) ·
[Source locations](../verification.md#pulse-shape)

[Ray.lean](../../checks/Ray.lean) checks the triangle product, the bounds for a
short trip, the algebra for a far receiver and the comparison of repeated
delays. From `space/lean/ReasonSpace` run

```sh
lake env lean ../../../physics/gravity/notes/checks/Ray.lean
```

## Vary the power

Use the binary separation as unit, the projected distance from emitter toward
companion $z=s\cos\theta$, and the distance $u$ traveled along the outgoing ray.
The squared distance to the companion is $Q(u,z)=1+u^2-2uz$. We compare pulses
to the one with $z=0$. For a response proportional to $r^{-k}$ this gives the
shape

$$
f_k(z)=\int_0^\infty
\left[ Q(u,z)^{-k/2}-Q(u,0)^{-k/2} \right]\,du .
$$

The difference converges for $k>0$ and $|z|<1$, including when the two terms
separately diverge. The orbit is circular, the observer distant and the
companion treated as stationary during the close passage. We vary the travel law
for light and leave the measured orbit free. The overall strength and the factor
from using the separation as unit go into one fitted amplitude per star.

At $k=1$ use $-\log(1-z)$. To evaluate the other powers subtract the $z=0$
version of the following identity and integrate.

$$
\frac{d}{du}\big[(u-z)Q^{-k/2}\big]
=(1-k)Q^{-k/2}+k(1-z^2)Q^{-1-k/2}.
$$

The difference of the boundary terms is $z$. Put $p=(k-1)/2$ and substitute
$v=(u-z)/\sqrt{Q}$ in the last integral to get

$$
f_k(z)=\frac{k\big[(1-z^2)^{-p}\int_{-z}^1 (1-v^2)^p\,dv
-\int_0^1(1-v^2)^p\,dv\big]-z}{k-1}.
$$

The code uses incomplete beta functions and checks 49 cases against direct
quadrature. These integrals compare smooth models with data. To compare repeated
delays for the proposed $k=1$ law we can instead use
[the triangle](../stars/pulse_shape.md#one-triangle).

## Inputs

Use Python 3.13, `pint-pulsar==1.1.8`, `astropy==8.0.3`, `numpy==2.5.5` and
`scipy==1.18.1`. The five input pairs are as follows.

| Label               | Timing and parameter files                                                                                         |
| ------------------- | ------------------------------------------------------------------------------------------------------------------ |
| 1614                | PINT example `J1614-2230_NANOGrav_12yv3.wb.tim` with `.wb.gls.par`                                                 |
| 0740                | PINT examples `J0740+6620.FCP+21.wb.tim` and `J0740+6620.FCP+21.wb.DMX3.0.par`                                     |
| n1614, n0740, n1909 | [NANOGrav 15-year timing archive v1.0.1](https://zenodo.org/records/8104459) with the three paired filenames below |

Place the six files from the archive in `nanotime/`. This shell block runs from
the directory containing the downloaded archive. The second loop assumes the
three short [JPL ephemerides](https://ssd.jpl.nasa.gov/ftp/eph/planets/bsp/) are
in `data/` and the two Python blocks below are saved with the indicated names.
PINT loads the
[observatory clock files](https://github.com/ipta/pulsar-clock-corrections) into
the Astropy cache. These can change.

```sh
set -eu
archive=NANOGrav15yr_PulsarTiming_v1.0.1.tar.gz
echo "15c029824cea837ae1da19fb5b553274cf9e745e90a9af166b2f44c22cd5f77a  $archive" | sha256sum -c -
mkdir -p nanotime
tar -xzf "$archive" -C nanotime --strip-components=3 --wildcards \
    'NANOGrav_15yr_v1.0.1/wideband/*/J1614-2230_PINT_20230131.wb.*' \
    'NANOGrav_15yr_v1.0.1/wideband/*/J0740+6620_PINT_20230131.wb.*' \
    'NANOGrav_15yr_v1.0.1/wideband/*/J1909-3744_PINT_20230131.wb.*'
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONHASHSEED=0
for label in 1614 0740 n1614 n0740 n1909
do
    python3 readpulses.py "$label"
done
python3 psrfit.py
```

Our `de436s.bsp`, `de438s.bsp` and `de440s.bsp` file SHA-256 prefixes are
`e6401ee8caac0795`, `b8e8ecfccdb180a7` and `c1c7feeab882263f`. Our clock file
prefixes are `6521e6d8b94c94b2` for GPS, `1bc8964f23b769ea` for Green Bank,
`81494172917d043e` for the VLA and `d01a3359b2745e1a`, `3d1e27041f0c7a6c` and
`f99dc4c467568d0f` for BIPM 2017, 2019 and 2023 respectively.

## Remove the companion term

Save this as `readpulses.py`. Freeze the two companion parameters at zero. Use
the full timing and dispersion covariance, including the red noise present for
J1614 and J1909 in the 15-year files. As a check, subtract the residuals with
the supplied delay restored and compare with the analytical formula up to a
constant. The range of the difference was below 0.063 ns in each file.

Version 1.1.8 warns about correlated errors on the three inputs without
correlated timing noise. In the installed `fitter.py`, lines 2049–2052, that
warning is conditional on `not self.model.has_correlated_errors`. We use the
matrices directly and perform the fit ourselves. Check the arrival block against
the sum of white and correlated terms before use.

```python
import sys
from pathlib import Path
from copy import deepcopy
import numpy as np
import pint
import pint.logging
from pint.models import get_model
from pint.toa import get_TOAs
from pint.solar_system_ephemerides import load_kernel
from pint.fitter import WidebandTOAFitter
from astropy.utils import iers
import astropy.units as u

iers.conf.auto_download = False
pint.logging.setup(level="WARNING")
kind = sys.argv[1]
if kind.startswith("n"):
    label = {"n1614": "J1614-2230", "n0740": "J0740+6620", "n1909": "J1909-3744"}[kind]
    root = Path("nanotime")
    (par,) = root.glob(label + "_PINT_*.par")
    (tim,) = root.glob(label + "_PINT_*.tim")
else:
    root = Path(pint.__file__).parent / "data" / "examples"
    (par,) = root.glob("J" + kind + "*.par")
    (tim,) = root.glob("J" + kind + "*.tim")
model = get_model(par)
e = model.EPHEM.value.lower()
load_kernel(e, path="data/" + e + "s.bsp")
toas = get_TOAs(tim, model=model)
m = deepcopy(model)
for name in ["M2", "SINI"]:
    parameter = getattr(m, name)
    parameter.frozen = True
    parameter.value = 0
f = WidebandTOAFitter(toas, m)
res = f.resids._combined_resids
C = f.get_noise_covariancematrix().matrix
n = len(toas)
check = np.diag(m.scaled_toa_uncertainty(toas).to_value(u.s) ** 2)
U = m.noise_model_designmatrix(toas)
if U is not None:
    w = m.noise_model_basis_weight(toas)
    check += ((U * w) if w.ndim == 1 else (U @ w)) @ U.T
assert (U is not None) == (kind in ("n1614", "n1909"))
np.testing.assert_allclose(C[:n, :n], check, rtol=1.e-10, atol=1.e-26)
assert not np.any(C[n:, :n])
np.testing.assert_allclose(C[n:, n:], m.dm_covariance_matrix(toas), atol=0)
A = f.get_designmatrix().matrix
f.model.delay(toas)
orbit = f.model.components["BinaryELL1"].binary_instance
angle = np.angle(np.exp(1j * orbit.Phi().to_value(u.rad)) / 1j)
assert orbit.TM2().value == orbit.SINI.value == 0
assert len(res) == 2 * len(toas)

# Cross-check against PINT's switch. Neither the amplitude nor the
# orientation in this check enters the saved data or the fits below.
model.delay(toas)
a = model.components["BinaryELL1"].binary_instance.TM2().to_value(u.s) * 2
test = WidebandTOAFitter(toas, model).resids._combined_resids
d = res - test
offset = d[: len(toas)] + a * np.log1p(-model.SINI.value * np.cos(angle))
print(kind, len(toas), e, "change error ns", float(np.ptp(offset) * 1.0e9))
assert np.ptp(offset) < 1.0e-9 and np.max(abs(d[len(toas) :])) < 1.0e-12
out = dict(y=res, C=C, A=A, angle=angle, mjd=toas.get_mjds().value)
np.savez("press" + kind + ".npz", **{k: np.asarray(v, float) for k, v in out.items()})
```

## Estimate the exponent

The residual vector stacks one timing and one dispersion reading per
observation. Divide the data, the trial delay and every nuisance column by the
same Cholesky factor. Remove their projections on the nuisance columns,
including orbital parameters, spin, astrometry and dispersion offsets. This is
the linear refit for each trial. The remaining template is $z'$ and the
remaining data are $b$. At each inclination the best nonnegative strength is
$\max(0,b\cdot z'/|z'|^2)$.

We search over $\log(1-s)$ separately for each binary. Add the three minimized
sums for the 15-year files and vary their common exponent. The interval uses a
rise of 3.841 in that sum for one fitted parameter. It is a local likelihood
approximation with fixed noise models and does not cover systematic errors in
the timing model or correlations between pulsars. We use the published
[PINT](https://arxiv.org/abs/2012.00074) model and files for other delays, units
and derivatives. They encode prior physics. This is a test of the additional
travel term.

| File  | Timing rows | Without companion | At $k=1$ | Degrees of freedom at $k=1$ | $A$ in microseconds |       $s$ |
| ----- | ----------: | ----------------: | -------: | --------------------------: | ------------------: | --------: |
| n1614 |         367 |          80399.63 |   545.18 |                         564 |             4.87213 | 0.9999011 |
| n0740 |         360 |           6820.59 |   601.35 |                         592 |             2.41402 | 0.9992202 |
| n1909 |         833 |          68580.00 |  1332.90 |                        1317 |             2.05718 | 0.9980195 |
| 1614  |         275 |          92080.04 |   433.17 |                         419 |             4.84993 | 0.9999037 |
| 0740  |         626 |           7139.16 |  1075.07 |                        1049 |             2.49009 | 0.9990777 |

The first three lines give 2479.43 for 2473 degrees of freedom. Giving each star
another 30 free pairs of slowly varying sines and cosines changes the 95%
interval on $k$ to 0.975–1.025. Deleting the timing measurements within 0.025
radians of alignment, retaining their dispersion readings, gives 0.952–1.033.
For the 91 later dates we use both kinds of data only on those dates. The rank
of the remaining nuisance matrix is 54. With $A,s$ fixed by the earlier 1614
file, the count is $182-54=128$.

## A check on the position of the peak

[The moving-source comparison](../propagation/six_readings.md) suggests using
the direction of light in the companion's coasting frame. We checked the first
correction separately. Its leading shift near alignment is also in
[Rafikov and Lai](https://arxiv.org/abs/astro-ph/0512417).

Use seconds for lengths, $x$ for the projected orbital radius of the pulsar,
$\omega$ for orbital angular frequency, $D$ for the separation, and
$h=\omega x$. For a circular orbit, balance about the center and the
inverse-square approximation give $x=sM_c/(\omega^2 D^2)$ with companion
strength $M_c=A/2$ in seconds. Its projected speed is

$$
K=\omega(sD-x)=\sqrt{s^3 M_c/x}-h .
$$

Let $\theta$ increase with the orbit. At emission the companion velocity along
the outgoing ray is $-K\sin\theta$. To first order, transforming the ray to its
frame changes $s\cos\theta$ to $s\cos\theta(1-K\sin\theta)$ because the velocity
is transverse to the star separation. Boosting the weak delay supplies the
factor $1+K\sin\theta$.

In
[PINT's ELL1 model](https://nanograv-pint.readthedocs.io/en/latest/_modules/pint/models/stand_alone_psr_binaries/ELL1_model.html)
the phase supplied to `delayS` uses arrival at the binary barycenter. The
emission angle is earlier by $h\cos\theta$ to this order. Inverting the
geometrical delivery time $t+x\cos\theta(t)$ adds a factor $1+h\sin\theta$. Thus
for the software's angle we try

$$
-A[1+(K+h)\sin\theta]\log[1-s\cos\theta(1-d\sin\theta)],
\qquad d=K-h .
$$

We keep the shifted argument inside the logarithm. The formula is only justified
through first order in velocity. Terms at the fundamental frequency can be
absorbed by the orbital fit. This omits detailed bending, pulse beam geometry
and eccentric contributions to the companion term. We compare with a free $d$
using curvature errors from the local least squares fit. Positive $d$ means an
earlier peak in the logarithm.

| File  | Predicted $d$ in milliradians | Fitted $d$ in milliradians |
| ----- | ----------------------------: | -------------------------: |
| n1614 |                         0.275 |           $-0.045\pm0.185$ |
| n0740 |                         0.429 |           $-0.388\pm1.515$ |
| n1909 |                         0.554 |            $0.120\pm0.620$ |
| 1614  |                         0.274 |           $-0.037\pm0.137$ |

The two J1614 reductions overlap. The largest discrepancy above is a reason to
check the correction with further data and more complete timing models. It is
unsafe to treat the two results as independent.

## Fit code

Save as `psrfit.py`. The two numbers in each pair in `periods` are the period in
days and projected radius in light seconds from the parameter file. They enter
only the peak check.

```python
from functools import lru_cache

import numpy as np
from scipy.integrate import quad
from scipy.linalg import cholesky, solve_triangular, svd
from scipy.optimize import minimize_scalar, brentq, least_squares
from scipy.special import beta, betainc
from scipy.stats import chi2


def radial(z, k):
    if k == 1:
        return -np.log1p(-z)
    p = (k - 1) / 2
    C = beta(0.5, 1 + p) / 2
    B = np.sign(z) * betainc(0.5, 1 + p, z * z)
    return (k * C * (B + (1 + B) * np.expm1(-p * np.log1p(-z * z))) - z) / (k - 1)


def audit_integral():
    for k in (0.6, 0.9, 0.999, 1.0, 1.001, 1.1, 1.5):
        for z in (-0.9999999, -0.625, -0.1, 0.0, 0.2, 0.8, 0.9999):

            def direct(u):
                r = u * u + 1
                return r ** (-k / 2) * np.expm1((-k / 2) * np.log1p(-2 * u * z / r))

            num = sum(
                quad(direct, l, r, epsabs=1.0e-11, epsrel=1.0e-11)[0]
                for l, r in [(0, 1), (1, np.inf)]
            )
            assert abs(num - radial(z, k)) < 1.0e-8


class Data:
    def __init__(self, tag, mode="all"):
        with np.load("press" + tag + ".npz") as f:
            phi, t, y, A, C = (f[k] for k in ("angle", "mjd", "y", "A", "C"))
        self.name = tag
        n = len(t)
        keep = np.ones(2 * n, bool)
        if mode == "later":
            with np.load("press1614.npz") as f:
                keep = np.tile(t > f["mjd"].max() + 1, 2)
        if mode == "wings":
            # Keep all DM data even if a TOA is removed.
            keep[:n] = abs(phi) > 0.025
        if mode == "slow":
            phase = 2 * np.pi * (t - min(t))[:, None] * np.arange(1, 31) / np.ptp(t)
            H = np.hstack((np.sin(phase), np.cos(phase)))
            A = np.hstack((A, np.vstack((H, np.zeros_like(H)))))
        self.phi = phi[keep[:n]]
        self.cos = np.cos(self.phi)
        self.n = len(self.phi)
        L = cholesky(C[np.ix_(keep, keep)], lower=True)
        X = solve_triangular(L, A[keep], lower=True)
        scale = np.linalg.norm(X, axis=0)
        U, d, _ = svd(X / np.where(scale, scale, 1), full_matrices=False)
        U = U[:, d > 1.0e-10]
        self.dof = sum(keep) - U.shape[1] - 2

        def cleaned(v):
            v = solve_triangular(L, v, lower=True)
            return v - U @ (U.T @ v)

        self.b = cleaned(y[keep])
        self.raw = self.b @ self.b
        self.T = cleaned(np.eye(sum(keep), self.n) * 1.0e-6)

    def score(self, a, s, k):
        r = self.b - a * (self.T @ radial(s * self.cos, k))
        return r @ r

    @lru_cache(None)
    def fit(self, k):
        def trial(t, full=False):
            s = 1 - np.exp(t)
            z = self.T @ radial(self.cos * s, k)
            a = max(0.0, z @ self.b / (z @ z))
            r = self.b - a * z
            return (r @ r, a, s) if full else r @ r

        grid = np.linspace(-19.0, -0.001, 63)
        i = np.argmin([trial(t) for t in grid])
        l, r = grid[max(0, i - 2)], grid[min(i + 2, len(grid) - 1)]
        t = minimize_scalar(
            trial, bounds=(l, r), method="bounded", options={"xatol": 1.0e-10}
        ).x
        return trial(t, True)


def profile(stars):
    def total(k):
        return sum(g.fit(k)[0] for g in stars)

    opt = minimize_scalar(
        total, method="bounded", bounds=(0.72, 1.32), options={"xatol": 1.0e-7}
    )

    def edge(k):
        return total(k) - opt.fun - chi2.ppf(0.95, 1)

    lo, hi = brentq(edge, 0.6, opt.x), brentq(edge, opt.x, 1.5)
    print(
        "power",
        opt.x,
        lo,
        hi,
        "penalties",
        [round(float(total(k) - opt.fun), 4) for k in (0.9, 1.0, 1.1)],
    )


def phase(g, PB, x, free):
    h = 2 * np.pi * x / (86400 * PB)
    _, a0, s0 = g.fit(1)

    def formula(v):
        a, t = v[:2]
        s = 1 - np.exp(t)
        K = np.sqrt(0.5e-6 * a * s**3 / x) - h
        d = v[2] if free else K - h
        f = np.sin(g.phi)
        return a * (1 + (K + h) * f) * radial(s * g.cos * (1 - d * f), 1), K - h

    def r(v):
        return g.b - g.T @ formula(v)[0]

    start = [a0, np.log1p(-s0)] + ([0.0] if free else [])
    out = least_squares(r, start, x_scale="jac", ftol=1.0e-11, xtol=1.0e-11)
    if free:
        err = np.sqrt(np.linalg.inv(out.jac.T @ out.jac)[2, 2])
        return out.x[2], err
    return formula(out.x)[1], 2 * out.cost


if __name__ == "__main__":
    audit_integral()
    names = ("n1614", "n0740", "n1909")
    periods = ((8.6866194, 11.291197), (4.7669446, 3.977556), (1.53344945, 1.897991))
    stars = [Data(k) for k in names]
    for g, (P, x) in zip(stars, periods):
        print(g.name, g.n, g.raw, g.dof, *g.fit(1))
        profile([g])
        print("lead", *phase(g, P, x, False), *phase(g, P, x, True))
    profile(stars)
    for mode in ("wings", "slow"):
        print(mode)
        profile([Data(k, mode) for k in names])
    early = Data("1614")
    late = Data("n1614", "later")
    second = Data("0740")
    for g in (early, late, second):
        print(g.name, g.n, g.raw, g.dof, *g.fit(1))
    for k in (0.9, 1.0, 1.1):
        _, a, s = early.fit(k)
        print("later, fixed", k, late.score(a, s, k))
    print(
        "older lead",
        *phase(early, *periods[0], False),
        *phase(early, *periods[0], True),
    )
```
