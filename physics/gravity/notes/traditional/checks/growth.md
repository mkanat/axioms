# Reproducing the growth and light comparisons

> **[Traditional physics and experiments](../README.md)** · The inferred growth
> of structure uses a gravitational model and astronomical observations.

[Coasting](../cosmology/lasting_pull.md) ·
[Light and motion](../cosmology/light_and_motion.md) ·
[Growth](../cosmology/growing_structure.md) ·
[Sources](../verification.md#galaxy-motions-and-light)

Use the Markdown sources of
[coasting.md](https://raw.githubusercontent.com/mkanat/axioms/main/physics/gravity/notes/traditional/checks/coasting.md)
and
[growth.md](https://raw.githubusercontent.com/mkanat/axioms/main/physics/gravity/notes/traditional/checks/growth.md)
together, in that order. Start with the files in the
[coasting check](coasting.md#inputs) plus `desi_mean.txt`, `desi_cov.txt` and
`planck.zip` from the [distance calculation](distances.md). Add these to `data`
with their original names.

- [DR12 consensus](https://raw.githubusercontent.com/CobayaSampler/bao_data/b7b8a36e9bccb063081f811f323cada21ab5fbdd/sdss_DR12Consensus_final.dat)
- [DR12 covariance](https://raw.githubusercontent.com/CobayaSampler/bao_data/b7b8a36e9bccb063081f811f323cada21ab5fbdd/final_consensus_covtot_dM_Hz_fsig.txt)
- [DESI and weak lensing](https://zenodo.org/records/15726063/files/desieg_data_in_figures.tgz?download=1)
  as `egfig.tgz`

The amplitude comparison also needs these
[DES Y6](https://des.ncsa.illinois.edu/releases/y6a2/Y6key-products) files with
their original names. Together they take about 604 MB.

- [DES Y6 linear galaxy bias](https://desdr-server.ncsa.illinois.edu/despublic/y6a2_files/y6_key/chains_release/32pt_wolensbin2_lin_lcdm_DV0723_R0723.txt)
- [DES Y6 fixed neutrino mass](https://desdr-server.ncsa.illinois.edu/despublic/y6a2_files/y6_key/chains_release/fixmnu_32pt_wolensbin2_lin_lcdm_DV0728_R0909.txt)
- [Combined primary radiation](https://desdr-server.ncsa.illinois.edu/despublic/y6a2_files/y6_key/chains_release/fiducial_cmb_tp_external_R1006.txt)
- [DES Y6 nonlinear galaxy bias](https://desdr-server.ncsa.illinois.edu/despublic/y6a2_files/y6_key/chains_release/fiducial32pt_wolensbin2_nonlin_lcdm_DV0728_R0820.txt)

Use Python 3.13, NumPy, SciPy and SymPy. For the last part we used
[CAMB](https://camb.readthedocs.io/en/latest/) 2.0.5 on Linux. The first command
stops before the transfer calculation. To include that calculation remove the
line containing `{exit}`. This runs eight processes and writes a local cache in
`gravity-transfers`. A new cache takes considerably longer than the other
checks. Use a fresh directory if you change the physics settings.

````sh
awk '
  /^## Transfer calculation/ {exit}
  /^```python$/ {inside=1; next}
  /^```$/ {inside=0}
  inside
' coasting.md growth.md > growth.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 growth.py
````

## Use the early radiation data

We keep the original weights and also compute weights updated with the 13 DESI
DR2 acoustic distances from the [earlier calculation](distances.md). Do not
multiply the updated weights by the DR1 distance likelihood. The sky samples
overlap. The calculations below use the original weights unless a comparison
explicitly mentions the update.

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
    "desi_mean.txt",
    "9ac154ab583ce759c0f7eef3c978c7c70a6ead2d18774caceadf1a350a640585",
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

from zipfile import ZipFile

with ZipFile(
    checked(
        "planck.zip",
        "c822935edcea50afc52b1616c94a84889ab8a9e5b87431b0aa2b9160e96f03c8",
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
    use = [
        "H0",
        "omegam",
        "rdrag",
        "omegabh2",
        "omegach2",
        "omeganuh2",
        "sigma8",
        "S8",
        "ns",
        "A",
        "tau",
        "yheused",
        "fsigma8z015",
        "fsigma8z038",
        "fsigma8z051",
        "fsigma8z061",
        "fsigma8z233",
    ]
    cols = [0] + [keys.index(k) + 2 for k in use]

    def load_chain(index):
        with arc.open(root + f"_{index}.txt") as f:
            return np.loadtxt(f, usecols=cols)

    chains = [load_chain(i) for i in range(1, 5)]
wt, H0, om, rd, wb, wc, wn, s8, S8, ns, As9, tau, yhe, *fs = np.vstack(chains).T
wt = wt / wt.sum()
scale = 299792.458 / (rd * H0)


def stats(table, weight=wt):
    table = np.atleast_2d(table)
    mu = table @ weight
    res = table - mu[:, None]
    return mu, (res * weight) @ res.T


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


res = predict(om, scale) - obs[:, None]
post = wt * np.exp(-0.5 * (res * (inv @ res)).sum(0))
post /= post.sum()
for tag, w in [("Planck", wt), ("Planck + DESI DR2", post)]:
    center, C = stats([om, scale, s8, S8, *fs], w)
    print(tag, len(w), center.round(6), np.sqrt(C.diagonal()).round(6))
```

## One smooth growth equation

For pressureless matter in flat space with a constant background term, use

$$
\frac{d^2D}{d(\ln a)^2}+
\left(2+\frac{d\ln H}{d\ln a}\right)\frac{dD}{d\ln a}
=\frac{3\Omega_m}{2a^3 E^2}D,\qquad
E^2=\Omega_m/a^3+1-\Omega_m.
$$

This follows from the [flow equation](../cosmology/light_and_motion.md) with
$\theta=d\delta/d\ln a$ and the linear gravitational constraint
$\nabla^2\Psi=3H_0^2\Omega_m\delta/(2a)$ on the stated scales. The decaying
solution is proportional to $E$. Reduction of order gives the growing one,

$$
D(a)\propto E(a)\int_0^a\frac{dx}{[x E(x)]^3}.
$$

Normalize to $D(1)=1$. Then $B=\sigma_8(1)D f$ with $f=d\ln D/d\ln a$. We use
both the integral and its hypergeometric expression. The approximation ignores
radiation and scale-dependent growth. Compare with five growth columns supplied
by Planck before using the approximation at two further redshifts.

```python
from scipy.special import hyp2f1


def growth(z, om):
    a = 1 / (1 + z)
    t = (1 - 1 / om) * a**3
    u = hyp2f1(1 / 3, 1, 11 / 6, t)
    f = 1 + 6 * t / 11 * hyp2f1(4 / 3, 2, 17 / 6, t) / u
    D = a * u / hyp2f1(1 / 3, 1, 11 / 6, 1 - 1 / om)
    return D, f


def dh(z, om):
    return 1 / np.sqrt(1 + om * ((1 + z) ** 3 - 1))


def gf(z, om):
    D, f = growth(z, om)
    return D * f


anchors = np.array([0.15, 0.38, 0.51, 0.61, 2.33])
extra = np.array([0.698, 1.48])
gr0 = s8 * gf(anchors[:, None], om)
print("Max absolute differences vs Planck columns", np.max(abs(gr0 - fs), axis=1))
print("Weighted offsets vs Planck", (gr0 - fs) @ wt)
print("Simple approximation for high z", (s8 * gf(extra[:, None], om)) @ wt)
for o in [0.2, 0.315, 0.5, 1.0]:
    for red in [0, 0.38, 0.698, 2.33]:
        a = 1 / (1 + red)

        def kernel(u):
            return (u / (o + (1 - o) * u**3)) ** 1.5

        J = quad(kernel, 0, a, epsabs=1e-12, epsrel=1e-12)[0]
        J0 = quad(kernel, 0, 1, epsabs=1e-12, epsrel=1e-12)[0]
        D, f = growth(red, o)
        assert abs(D - J / J0 / dh(red, o)) < 2e-10
        assert abs(f - (a * kernel(a) / J - 1.5 * o / (o + (1 - o) * a**3))) < 2e-10
```

## Test motions given the measured distances

Use DR12 as one test and the overlapping DR16 compilation as another. DR12
reports transverse distance times $r_{d,\mathrm{fid}}/r_d$ and a radial
expansion rate times $r_d/r_{d,\mathrm{fid}}$ with $r_{d,\mathrm{fid}}=147.78$
Mpc. DR16 uses both distances divided by $r_d$. We use the released LRG
covariance including its $0.0443$ standard error for growth at 0.698. The
[paper](https://arxiv.org/abs/2007.08991) rounds the central value to 0.473 and
gives 0.041 for the uncertainty. The separate quasar file supplies the last
three entries and a separate covariance. The combined table neglects any
correlation across those two files.

For each prediction let $d$ be the distances, $b$ the motions, $C$ the
measurement covariance. Given the observed distances, a Gaussian observation of
$b$ has mean and covariance

$$
b+C_{bd}C_{dd}^{-1}(d_{\mathrm{obs}}-d),\qquad
C_{bb}-C_{bd}C_{dd}^{-1}C_{db}.
$$

There are two calculations here. First use the Gaussian with the total
predictive covariance, adding the Planck covariance to $C$. Then weight each
early prediction by the likelihood of the observed distances and combine its
conditional Gaussian with the others. Simulate 200,000 draws from that mixture
and compare squared discrepancies using the mixture mean and covariance. Neither
calculation adjusts the model to match the observed motions.

```python
from scipy.linalg import block_diag


def read_motion(name, covariance, fid=1.0):
    f = Path("data") / name
    t, d = np.loadtxt(f, usecols=(0, 1), unpack=True)
    assert np.allclose(t[::3], t[1::3]) and np.allclose(t[::3], t[2::3])
    assert np.all(np.loadtxt(f, usecols=(2,), dtype=str)[2::3] == "f_sigma8")
    C = np.loadtxt(Path("data") / covariance)
    assert np.allclose(C, C.T)
    np.linalg.cholesky(C)
    return t[::3], d, C, fid


r12 = read_motion(
    "sdss_DR12Consensus_final.dat", "final_consensus_covtot_dM_Hz_fsig.txt", 147.78
)


def read16(tag):
    f = f"sdss_DR16_BAOplus_{tag}_FSBAO_DMDHfs8"
    return read_motion(f + ".dat", f + "_covtot.txt")


g16, q16 = read16("LRG"), read16("QSO")
r16 = (np.r_[g16[0], q16[0]], np.r_[g16[1], q16[1]], block_diag(g16[2], q16[2]), 1.0)
B = dict(zip(anchors, fs))
for red, row in zip(extra, gf(extra[:, None], om) * s8):
    B[red] = row


def motion_prediction(sample):
    zs, y, C, fid = sample
    cols = []
    x, w = np.polynomial.legendre.leggauss(20)
    for u in zs:
        angular = scale * u / 2 * (w @ dh((u * (1 + x) / 2)[:, None], om))
        radial = dh(u, om) * scale
        cols += [
            angular * fid,
            radial if fid == 1 else 299792.458 / (fid * radial),
            B[u],
        ]
    return np.array(cols)


def test_motion(sample, solver=motion_prediction):
    zs, y, C, fid = sample
    prediction = solver(sample)
    m, P = stats(prediction)
    V = P + C
    delta = y - m
    print("z, measurement, uncertainty, forecast, predictive marginal deviation")
    print(
        np.array(
            [
                np.repeat(zs, 3),
                y,
                np.sqrt(C.diagonal()),
                m,
                delta / np.sqrt(V.diagonal()),
            ]
        ).T.round(5)
    )
    v = np.arange(2, len(y), 3)
    d = np.delete(np.arange(len(y)), v)

    def Q(ix):
        return delta[ix] @ np.linalg.solve(V[np.ix_(ix, ix)], delta[ix])

    A = V[np.ix_(v, d)] @ np.linalg.inv(V[np.ix_(d, d)])
    cond = delta[v] - A @ delta[d]
    U = V[np.ix_(v, v)] - A @ V[np.ix_(d, v)]
    qu = cond @ np.linalg.solve(U, cond)
    assert abs(qu + Q(d) - Q(np.arange(len(y)))) < 1e-10
    for spec, q, df in (
        ("distances", Q(d), len(d)),
        ("velocities", Q(v), len(v)),
        ("given distances", qu, len(v)),
        ("all", qu + Q(d), len(y)),
    ):
        print(spec, df, q, chi2.sf(q, df))
    print("Conditional forecasts", y[v] - cond, np.sqrt(U.diagonal()))
    # Exact mixture. Condition individual predictions on the measured distances.
    covd = np.linalg.inv(C[np.ix_(d, d)])
    A0 = C[np.ix_(v, d)] @ covd
    U0 = C[np.ix_(v, v)] - A0 @ C[np.ix_(d, v)]
    diff = y[d, None] - prediction[d]
    pc = prediction[v] + A0 @ diff
    weight = wt * np.exp(-0.5 * (diff * (covd @ diff)).sum(0))
    weight /= weight.sum()
    mc, Vc = stats(pc, weight)
    print("Mixture forecasts", mc, np.sqrt((Vc + U0).diagonal()))
    rng = np.random.default_rng(712)
    checker = np.linalg.inv(Vc + U0)
    qdata = (y[v] - mc) @ checker @ (y[v] - mc)
    count = 0
    for _ in range(10):
        idx = rng.choice(len(wt), 20000, p=weight)
        trial = (
            pc[:, idx]
            - mc[:, None]
            + np.linalg.cholesky(U0) @ rng.standard_normal((len(v), len(idx)))
        )
        count += np.count_nonzero((trial * (checker @ trial)).sum(0) >= qdata)
    print("Mixture Q and tail", qdata, count / 200000)


test_motion(r12)
test_motion(r16)
```

## Alternate analyses of the quasars

Use the two DESI tables in [coasting.md](coasting.md#six-epochs-with-desi). The
comparison is at the DESI team's stated template, including their growth
normalization. We use the original scaled growth $f\sigma_{s8}$ and keep
correlations with the distances. The second conditional comparison also uses the
shape parameter. The sum of squared residuals here is a diagnostic with a block
diagonal covariance. The appendix gives a separate matrix per sample. We do not
add scores from the two reductions.

The next calculation uses the eBOSS configuration-space values and the combined
measurement in its two reported bases. The second basis uses $H r_d$ in km/s in
place of $D_H/r_d$. We use the published alternative measurement and covariance
together. These are not independent observations.

```python
def condition(estimate, covariance, model, ix, j=2):
    cross = covariance[j, ix] @ np.linalg.inv(covariance[np.ix_(ix, ix)])
    d = cross @ (estimate[ix] - model[ix])
    sig = np.sqrt(covariance[j, j] - cross @ covariance[ix, j])
    mu = model[j] + d
    return mu, sig, (estimate[j] - mu) / sig


for data in (table[:6], table[6:]):
    print(
        "z, B, forecast, shift in errors, then conditional results for distances and also shape"
    )
    out = []
    for zi, row, model in zip(zs, data, fiducial):
        mean, C = split_sf(row)
        a = condition(mean, C, model, [0, 1])
        c = condition(mean, C, model, [0, 1, 3])
        line = [
            zi,
            mean[2],
            model[2],
            (mean[2] - model[2]) / np.sqrt(C[2, 2]),
            *a,
            *c,
        ]
        print(np.round(line, 4))
        out.append(line)
    test = np.array(out)[:, [3, 6, 9]]
    T = (test**2).sum(0)
    print("Block diagonal Q", T, chi2.sf(T, 6))


# The same DR16 quasars analyzed and parameterized several ways.
def quasar(name, measurement, noise, predictions, weight=wt):
    center, C = stats(predictions, weight)
    V = C + noise
    s = np.sqrt(V.diagonal())
    q = measurement - center
    base = q[:2] @ np.linalg.solve(V[:2, :2], q[:2])
    all_q = q @ np.linalg.solve(V, q)
    mu, sig, offset = condition(measurement, V, center, [0, 1])
    assert abs(all_q - base - offset**2) < 1e-9
    print(
        name,
        np.round(
            [
                center[2],
                s[2],
                q[2] / s[2],
                mu,
                sig,
                offset,
                base,
                all_q,
                chi2.sf(all_q, 3),
            ],
            6,
        ),
    )


raw = motion_prediction(q16)
y, C = q16[1:3]
config = np.array([30.66, 13.11, 0.439])
config_cov = np.array(
    [
        [0.7709, -0.05656, 0.01750],
        [-0.05656, 0.2640, -0.006204],
        [0.01750, -0.006204, 0.002308],
    ]
)
alt = np.array([30.21, 22550, 0.459])
alt_cov = np.array(
    [[0.6222, -43.74, 0.02223], [-43.74, 621600.0, 11.91], [0.02223, 11.91, 0.002010]]
)
other_basis = raw.copy()
other_basis[1] = 299792.458 / raw[1]
quasar("Configuration", config, config_cov, raw)
quasar("Combined", y, C, raw)
quasar("H times ruler basis", alt, alt_cov, other_basis)
quasar("Combined after DESI", y, C, raw, post)
print("Quasar correlations", C[2, :2] / np.sqrt(C.diagonal()[:2] * C[2, 2]))
```

## Motions and bending

Take maximum-likelihood and direct measurements from Figure 7, keeping the three
groups of background galaxies separate. Use the
[quasar comparison](https://arxiv.org/abs/2007.12607) at 1.5 for the last point.
For the motion ratio, the gradient of $\ln p_l-\ln p_h$ contains the signed
inverse measured values. We use the whole covariance including the distance and
motion correlations.

Integrate each piecewise linear basis function to get the weights on the lensing
measurements. Multiplying those weights by the reported standard errors and
adding absolute values gives an upper bound on the first-order standard error by
the triangle inequality. It needs no cross-bin covariance model. We compare the
integral of the actual smooth prediction with the analytic change in the motion
ratio as a check on the signs.

Finally keep the same free overall amplitude as in the coasting comparison but
replace its horizontal line by a predicted shape. The last three calculations
per expansion curve use the central lensing estimates as if fixed. They serve to
check consistency of the numbers. A significance for that comparison would need
a joint error model.

```python
import tarfile
import io


with tarfile.open(
    checked(
        "egfig.tgz",
        "0dd8670bc11bdfaf57ffbe653aaa88932212cab1a6914fa342d23bd403eef51c",
    )
) as f:
    egfile = np.loadtxt(io.BytesIO(f.extractfile("Fig7.dat").read()))
cat = egfile[egfile[:, 0] == 1].reshape(3, 6, 8)
ze = cat[0, :, 2]
eg, egerr = cat[:, :, 3], cat[:, :, 4]
assert np.allclose(cat[:, :, 2], ze)
assert np.all(egerr > 0)


def expected(z, mass):
    return mass / growth(z, mass)[1]


for w in [wt, post]:
    mean, P = stats(expected(np.r_[ze, 0.316, 0.555][:, None], om), w)
    print("Predicted E_G", mean.round(5), np.sqrt(P.diagonal()).round(5))
    pulls = (eg - mean[:6]) / np.sqrt(egerr**2 + P.diagonal()[:6])
    print("Departures", pulls.round(3), "largest", np.max(np.abs(pulls)))
print("Fiducial files and direct f", cat[0, :, -1], expected(ze, 0.3153))


def measured_log(data, i, j):
    t, y, cov, fid = data
    # DR16 has D_H / r_d at each z. Old DR12 has a scaled H instead.
    sign = -1 if fid == 1 else 1
    A = np.zeros(len(y))
    A[3 * i + 1 : 3 * i + 3] = sign, 1
    A[3 * j + 1 : 3 * j + 3] = -sign, -1
    val = A @ np.log(y) + 2 * np.log((1 + t[j]) / (1 + t[i]))
    err = np.sqrt((A / y) @ cov @ (A / y))
    rng = np.random.default_rng(200701)
    draws = rng.multivariate_normal(y, cov, 100000)
    assert np.min(draws) > 0
    test = val + np.log(draws / y) @ A
    return val, err, np.quantile(test, [0.16, 0.5, 0.84])


def weights(zlo, zhi, o, grid=ze):
    assert grid[0] <= zlo < zhi <= grid[-1]
    cuts = grid[(grid > zlo) & (grid < zhi)]

    def one(values):
        return quad(
            lambda t: 1.5 * ((1 + t) * dh(t, o)) ** 2 * np.interp(t, grid, values),
            zlo,
            zhi,
            points=cuts,
            epsabs=1e-12,
        )[0]

    value = quad(
        lambda t: 1.5 * ((1 + t) * dh(t, o)) ** 2 * expected(t, o),
        zlo,
        zhi,
        epsabs=1e-12,
    )[0]

    def rate(red):
        return gf(red, o) / (dh(red, o) * (1 + red) ** 2)

    assert abs(value - np.log(rate(zlo) / rate(zhi))) < 1e-9
    return np.array([one(e) for e in np.eye(len(grid))]), value


for data in [r16, r12]:
    for j in (2, 1):
        lo, hi = data[0][[0, j]]
        x, sx, qs = measured_log(data, 0, j)
        print("From velocities", lo, hi, x, sx, qs)
        for o in (0.3153, 0.2975):
            a, exact = weights(lo, hi, o)
            ey = egerr * a
            print(
                "Weights",
                a.round(5),
                "predicted",
                exact,
                "linear error",
                a @ expected(ze, o) - exact,
            )
            print(
                "From lensing, diagonal error, largest linear error",
                np.column_stack(
                    (eg @ a, np.linalg.norm(ey, axis=1), ey.sum(axis=1))
                ).round(5),
            )
            print("Direct estimates", cat[:, :, 5] @ a)
        if j == 2:
            print(
                "RSD only with imposed E",
                np.log(
                    data[1][2]
                    / data[1][3 * j + 2]
                    * dh(hi, 0.3153)
                    / dh(lo, 0.3153)
                    * ((1 + hi) / (1 + lo)) ** 2
                ),
            )


print("High redshift and long baseline")
hi_grid = np.r_[ze, 1.5]
for i in [0, 1, 2]:
    lo, hi = r16[0][[i, 3]]
    v, sv, interval = measured_log(r16, i, 3)
    for o in [0.3153, 0.2975]:
        a, theory = weights(lo, hi, o, hi_grid)
        integral = eg @ a[:-1] + 0.295 * a[-1]
        halfwidth = egerr @ a[:-1] + 0.054 * a[-1]
        jack = integral + (0.253 - 0.295) * a[-1]
        print(
            lo,
            o,
            "T",
            v,
            sv,
            "T predicted",
            theory,
            "linear error",
            a @ expected(hi_grid, o) - theory,
        )
        print(
            "I, linear upper error, jackknife",
            np.column_stack([integral, halfwidth, jack]).round(5),
        )
        print("Weights", a.round(4))
        print("Ratio T/I", (v / integral).round(4))


# Change the redshift dependence alone, keeping a free amplitude in each survey.
def ratio_fit(data, shape):
    t, y, C, _ = data
    i = np.arange(len(t))
    shape = shape / shape[0]

    def fn(coeff):
        J = np.zeros((len(t), len(y)))
        J[i, 3 * i + 1] = -coeff * (1 + t) ** 2 * shape
        J[i, 3 * i + 2] = 1.0
        d = J @ y
        return d @ np.linalg.solve(J @ C @ J.T, d)

    fit = minimize_scalar(
        fn, method="bounded", bounds=(0, 0.04), options={"xatol": 1e-11}
    )
    return np.array([fit.x, fit.fun])


for o in [0.3153, 0.2975]:
    t = r16[0]
    shape = gf(t, o) / dh(t, o) / (1 + t) ** 2
    print("Galaxy + quasar shape", o, ratio_fit(r16, shape))
    p_lens = np.r_[0.0 * eg[:, 0]].reshape(-1, 1)
    for last in t[1:]:
        a, value = weights(t[0], last, o, hi_grid)
        p_lens = np.column_stack([p_lens, eg @ a[:-1] + 0.295 * a[-1]])
    print("Lens-based shapes (holding estimates fixed)")
    for row in p_lens:
        print(np.round(row, 5), ratio_fit(r16, np.exp(-row)))
```

## The amplitude of structure

Use log weights from the released DES chains. The primary radiation file has no
value for the DES two-point chi square. We check the physical columns of every
row with finite log weight. For the one-dimensional comparison form the weighted
probability of all independent pairs for which the radiation prediction is
lower. Its upper normal quantile gives an equivalent separation. The last two
numbers of each comparison give a Gaussian check in $(\Omega_m,S_8)$ and the
corresponding two-dimensional tail. These comparisons inherit priors. They are
not repeated-experiment significances. The effective weight count measures the
concentration of weights only.

```python
from scipy.stats import norm

chains_des = [
    "32pt_wolensbin2_lin_lcdm_DV0723_R0723.txt",
    "fixmnu_32pt_wolensbin2_lin_lcdm_DV0728_R0909.txt",
    "fiducial_cmb_tp_external_R1006.txt",
    "fiducial32pt_wolensbin2_nonlin_lcdm_DV0728_R0820.txt",
]


def two_sides(x, wx, y, wy):
    # Probability that a draw from the first sample is at most a draw from the second
    order = x.argsort()
    ix = np.searchsorted(x[order], y, side="right")
    p = wy @ np.r_[0, wx[order].cumsum()][ix]
    return p, norm.isf(p)


def load_des(file):
    path = Path("data") / file
    with path.open() as stream:
        keys = [k.lower().split("--")[-1] for k in stream.readline()[1:].split()]
        stream.seek(0)
        dat = np.loadtxt(stream)
    assert path.read_bytes().rstrip().endswith(b"#complete=1")
    assert len(keys) == dat.shape[1]
    # The primary CMB file has no DES two-point chi square.
    # Keep every row with finite log weight and check the physical columns.
    logw = dat[:, keys.index("log_weight")]
    assert np.all(np.isfinite(logw) | np.isneginf(logw))
    dat = dat[np.isfinite(logw)]
    mass, amp, S, lw = dat[
        :, [keys.index(k) for k in ("omega_m", "sigma_8", "s_8", "log_weight")]
    ].T
    assert np.all(np.isfinite([mass, amp, S]))
    w = np.exp(lw - lw.max())
    w /= w.sum()
    assert np.max(abs(S - amp * np.sqrt(mass / 0.3))) < 2e-6
    return np.array([mass, amp, S]), w


def compare(x, w1, y, w2):
    a, A = stats(x, w1)
    b, B = stats(y, w2)
    P, Z = two_sides(x[-1], w1, y[-1], w2)
    d, V = (a - b)[[0, -1]], (A + B)[::2, ::2]
    Q = d @ np.linalg.solve(V, d)
    return np.round([d[1], np.sqrt(V[-1, -1]), P, Z, Q, chi2.sf(Q, 2)], 6)


def summarize(d):
    x, w = d
    m, C = stats(x, w)
    print(
        len(w), "ESS", round(1 / (w @ w)), m.round(6), np.sqrt(C.diagonal()).round(6)
    )


des_all = [load_des(name) for name in chains_des]
pl = np.array([om, s8, S8])
for i, d in enumerate(des_all):
    summarize(d)
    if i != 2:
        for tag, c in (
            ("Planck", (pl, wt)),
            ("plus BAO", (pl, post)),
            ("primary", des_all[2]),
        ):
            print(tag, compare(*c, *d))
```

## Transfer calculation

The [CAMB calculation](https://doi.org/10.1086/309179) uses the matter,
radiation and primordial spectrum inputs of the Planck samples. We assume one
massive neutrino, total mass 0.06 eV, effective species count 3.046 and spatial
flatness. This is an additional check under the same underlying cosmology. We do
not evaluate the sky likelihood again.

Use the
[transfer definitions](https://camb.readthedocs.io/en/latest/transfer_variables.html)
for the Weyl potential and for the velocities in Newtonian gauge. The common
normalization cancels in the ratio. We combine baryons and cold matter by their
background densities. CAMB computes
[the velocity-density value of growth](https://camb.readthedocs.io/en/latest/results.html#camb.results.CAMBdata.get_fsigma8).
The distances use the drag scale given in each Planck sample. We also repeat the
central calculation at higher resolution.

Check the integrated relation mode by mode using the mean inputs first. Compare
the natural logarithm of the momentum ratio to quadrature of the
Weyl-to-velocity ratio on 8 and 16 nodes. Use the actual sample wave numbers
immediately above the three target values, and separately print the smoothed
value. These comparisons are internal checks of the calculation.

```python
import camb

# The parameter table is in the same order as the Planck chains.
inputs = np.array([H0, wb, wc, ns, As9, tau, yhe, rd]).T
red = np.unique(
    np.r_[0.0, anchors, extra, 0.25, 0.35, 0.50, 0.70, 0.95, 0.316, 0.555, 1.5]
)
modes = [0.01, 0.05, 0.10]


def transfer(row, kmax=5.0, boost=1.0):
    h0, b, c, index, amp, optical, helium, ruler = row
    par = camb.CAMBparams()
    par.set_cosmology(
        H0=h0, ombh2=b, omch2=c, mnu=0.06, nnu=3.046, YHe=helium, tau=optical
    )
    par.InitPower.set_params(ns=index, As=amp * 1.0e-9)
    par.WantCls = False
    par.set_accuracy(AccuracyBoost=boost)
    par.set_matter_power(redshifts=red[::-1], kmax=kmax, silent=True)
    model = camb.get_results(par)
    v = model.get_matter_transfer_data().transfer_data.astype(float)[:, :, ::-1]
    assert camb.model.transfer_names[9:12] == [
        "Weyl",
        "v_newtonian_cdm",
        "v_newtonian_baryon",
    ]
    # Density-weighted bulk motion of cold matter and baryons.
    speed = (b * v[11] + c * v[10]) / (b + c)
    ratio = -2 * v[9] / (3 * (h0 / 299792.458) ** 2 * (1 + red) * speed)
    eg = np.array(
        [np.interp(np.log(modes), np.log(k), r) for k, r in zip(v[0].T, ratio.T)]
    ).T
    angular = model.comoving_radial_distance(red) / ruler
    radial = 299792.458 / model.hubble_parameter(red) / ruler
    return np.array(
        [angular, radial, model.get_fsigma8()[::-1], model.get_sigma8()[::-1], *eg]
    )


print("CAMB version and redshifts", camb.__version__, red)
base = transfer(wt @ inputs)
print(base.round(6))
print(
    "Resolution change", np.max(abs(transfer(wt @ inputs, 12.0, 1.5) - base), axis=1)
)


def interval_test(row, lo, hi, n=16):
    h0, b, c, index, amp, optical, helium, ruler = row
    par = camb.CAMBparams()
    par.set_cosmology(
        H0=h0, ombh2=b, omch2=c, mnu=0.06, nnu=3.046, YHe=helium, tau=optical
    )
    par.InitPower.set_params(ns=index, As=amp * 1e-9)
    par.WantCls = False
    x, w = np.polynomial.legendre.leggauss(n)
    zz = np.r_[lo, (lo + hi) / 2 + (hi - lo) * x / 2, hi]
    par.set_matter_power(redshifts=zz[::-1], kmax=5.0, silent=True)
    model = camb.get_results(par)
    tr = model.get_matter_transfer_data().transfer_data.astype(float)[:, :, ::-1]
    E = model.hubble_parameter(zz) / h0
    s = (c * tr[10] + b * tr[11]) / (b + c)
    eg = -2 * tr[9] / (3 * (h0 / 299792.458) ** 2 * (1 + zz) * s)

    def T(v):
        u = v * E / (1 + zz) ** 2
        return np.log(u[..., 0] / u[..., -1])

    integrand = eg * 1.5 * ((1 + zz) / E) ** 2
    I = (hi - lo) / 2 * (integrand[:, 1:-1] @ w)
    use = np.searchsorted(tr[0, :, 0], modes)
    print(
        "k/h",
        tr[0, use, 0],
        "T(k)",
        T(s)[use],
        "I(k)",
        I[use],
        "T-I",
        (T(s) - I)[use],
        "T from 8 Mpc/h",
        T(model.get_fsigma8()[::-1]),
    )


for last in [0.698, 1.48]:
    for degree in [8, 16]:
        interval_test(wt @ inputs, 0.38, last, degree)
```

### All the Planck samples

Repeat the motion and distance predictions with full linear transfer
calculations at every Planck sample. Now use the actual distances and growth
rates calculated with the radiation and neutrino components. Use the same two
conditional checks as before. The separate runs by Planck chain check whether
the quasar comparison is driven by one chain.

```python
from multiprocessing import get_context

# Run as a script on Linux. Optional cache checks the exact input table.
cache = Path("gravity-transfers")
cache.mkdir(exist_ok=True)
block_size = 256
pieces = []
with get_context("fork").Pool(8) as pool:
    for start in range(0, len(inputs), block_size):
        path = cache / f"camb-{camb.__version__}-{start}.npz"
        rows = inputs[start : start + block_size]
        if not path.exists():
            values = np.array(pool.map(transfer, rows, chunksize=2))
            assert np.isfinite(values).all()
            np.savez(path, values=values, inputs=rows, z=red, k=modes)
        with np.load(path) as saved:
            for key, value in [("inputs", rows), ("z", red), ("k", modes)]:
                assert np.array_equal(saved[key], value)
            pieces.append(saved["values"])
        if start % 2048 == 0:
            print("Computed", start + len(rows), "of", len(inputs), flush=True)
full = np.concatenate(pieces).transpose(1, 2, 0)
assert full.shape == (7, len(red), len(wt))
assert np.isfinite(full).all()
print("Direct Boltzmann transfer values")
for weight in [wt, post]:
    print("z, fs8, error, and lensing ratio at three wave numbers")
    print(
        np.column_stack(
            [
                red,
                full[2] @ weight,
                np.sqrt(stats(full[2], weight)[1].diagonal()),
                (full[4:] @ weight).T,
            ]
        ).round(6)
    )
print(
    "Max deviations at five Planck redshifts",
    np.max(abs(full[2, np.searchsorted(red, anchors)] - fs), axis=1),
)
print(
    "Max late approximation error",
    np.max(abs(full[2] - s8 * gf(red[:, None], om)), axis=1),
)


def boltzmann_prediction(sample):
    zvals, data, noise, fid = sample
    v = []
    for u in zvals:
        ind = np.searchsorted(red, u)
        assert red[ind] == u
        angle, radial, speed = full[0:3, ind]
        v.extend(
            [angle * fid, radial if fid == 1 else 299792.458 / (fid * radial), speed]
        )
    return np.array(v)


print("Full transfer comparison")
for sample in (r12, r16):
    test_motion(sample, boltzmann_prediction)
qpred = boltzmann_prediction(q16)
quasar("Configuration", config, config_cov, qpred)
quasar("Combined", q16[1], q16[2], qpred)
qalt = qpred.copy()
qalt[1] = 299792.458 / qpred[1]
quasar("H times ruler basis", alt, alt_cov, qalt)
quasar("Combined after distances", q16[1], q16[2], qpred, post)
print("Full Boltzmann between-scale spread", np.max(abs(full[4] - full[-1])))
for i in range(4):
    counts = np.array([len(c) for c in chains])
    start = int(counts[:i].sum())
    w = np.zeros_like(wt)
    sl = slice(start, start + counts[i])
    w[sl] = wt[sl]
    quasar("One chain", q16[1], q16[2], qpred, w / w.sum())
```
