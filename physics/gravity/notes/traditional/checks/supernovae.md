# Testing supernova distances and the length of the acoustic ruler

> **[Traditional physics and experiments](../README.md)** · The tests use
> supernova calibrations, a cosmological ruler and radio observations.

[Relative and absolute fits](../cosmology/two_distances.md) ·
[An upper bound](../cosmology/distance_bound.md) ·
[Planck and DESI](distances.md)

Start with the files and versions in [the distance calculation](distances.md).
Save this
[Markdown file](https://raw.githubusercontent.com/mkanat/axioms/main/physics/gravity/notes/traditional/checks/supernovae.md)
next to `distances.md`. Add the following files to `data`.

| File                          | Source                                                                                                                                                                                                                       |
| ----------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `Pantheon+SH0ES.dat`          | [Pantheon+ distances](https://raw.githubusercontent.com/PantheonPlusSH0ES/DataRelease/82af1443540fa9e046c317545c9b93cbbad573f8/Pantheon+_Data/4_DISTANCES_AND_COVAR/Pantheon+SH0ES.dat)                                      |
| `Pantheon+SH0ES_STAT+SYS.cov` | [Pantheon+ statistical and systematic covariance](https://raw.githubusercontent.com/PantheonPlusSH0ES/DataRelease/82af1443540fa9e046c317545c9b93cbbad573f8/Pantheon+_Data/4_DISTANCES_AND_COVAR/Pantheon+SH0ES_STAT+SYS.cov) |
| `lcparam_full.txt`            | [Union3 distance compression](https://raw.githubusercontent.com/CobayaSampler/sn_data/61d96434cafc2770928322c38e5a750e686368ae/Union3/lcparam_full.txt)                                                                      |
| `mag_covmat.txt`              | [Union3 covariance](https://raw.githubusercontent.com/CobayaSampler/sn_data/61d96434cafc2770928322c38e5a750e686368ae/Union3/mag_covmat.txt)                                                                                  |
| `DES-Dovekie_HD.csv`          | [DES-Dovekie distances](https://raw.githubusercontent.com/des-science/DES-SN5YR/c9a4fcafc4cbd19bd750dee47fc76194a45c181f/4_DISTANCES_COVMAT/DES-Dovekie_HD.csv)                                                              |
| `STAT+SYS.npz`                | [DES-Dovekie inverse covariance](https://raw.githubusercontent.com/des-science/DES-SN5YR/c9a4fcafc4cbd19bd750dee47fc76194a45c181f/4_DISTANCES_COVMAT/STAT+SYS.npz)                                                           |

````sh
{
  awk '/^```python$/ {inside=1; next} /^```$/ {inside=0} inside' distances.md
  awk '/^```python$/ {inside=1; next} /^```$/ {inside=0} inside' supernovae.md
} | OPENBLAS_NUM_THREADS=1 python3 -
````

## Three alternative samples

See [Brout et al.](https://arxiv.org/abs/2202.04077),
[Rubin et al.](https://arxiv.org/abs/2311.12098) and
[Popovic et al.](https://arxiv.org/abs/2511.07517). We use the
[relative Pantheon+ likelihood](https://raw.githubusercontent.com/PantheonPlusSH0ES/DataRelease/82af1443540fa9e046c317545c9b93cbbad573f8/Pantheon+_Data/5_COSMOLOGY/cosmosis_likelihoods/Pantheon+_only_cosmosis_likelihood.py)
selection on the corrected redshift. These are light curves, with some
supernovae represented more than once. The maximum difference between transposed
entries in the Pantheon+ covariance is just over $3\times10^{-8}$ in squared
magnitudes. We average the two triangles. The
[Union3 settings](https://raw.githubusercontent.com/CobayaSampler/sn_data/61d96434cafc2770928322c38e5a750e686368ae/Union3/full_long.dataset)
call for no extra scatter term. The
[DES-Dovekie likelihood](https://raw.githubusercontent.com/des-science/DES-SN5YR/c9a4fcafc4cbd19bd750dee47fc76194a45c181f/4_DISTANCES_COVMAT/DES-Dovekie-SN_Likelihood.py)
reads an upper triangle of the **inverse** covariance and reflects it. All rows
have positive redshift, so we use that matrix directly.

A matrix $U$ satisfying $U^{\mathsf T}U=C^{-1}$ converts the residuals to ones
with unit covariance. Remove the component along $U\mathbf 1$ to fit a free
magnitude offset. In flat space the distance used in magnitudes is proportional
to $(1+z_{\mathrm{hel}})\int_0^{z_{\mathrm{HD}}} dz/E(z)$. The heliocentric
factor and the expansion redshift play different roles.

```python
from scipy.linalg import cholesky, solve_triangular
from scipy.interpolate import CubicSpline


def getcov(n, path):
    x = np.loadtxt(path)
    assert len(x) == n * n + 1 and x[0] == n
    mat = x[1:].reshape(n, n)
    assert np.max(abs(mat - mat.T)) < 3.01e-8
    return (mat + mat.T) / 2


def recordings():
    p0 = checked(
        "Pantheon+SH0ES.dat",
        "1cb0fc379ef066afdc2ffd1857681cc478024570d8a3eba284fb645775198cf8",
    )
    p1 = checked(
        "Pantheon+SH0ES_STAT+SYS.cov",
        "abf806d966485e64afdb359c87bffc0ecc00d05eff0a31ced66f247385df0fdc",
    )
    red, hel, mag = np.loadtxt(p0, skiprows=1, usecols=(2, 6, 8), unpack=True)
    mask = red > 0.01
    C = getcov(len(red), p1)[np.ix_(mask, mask)]
    U = solve_triangular(cholesky(C, lower=True), np.eye(len(C)), lower=True)
    yield "Pantheon+", red[mask], hel[mask], mag[mask], U

    p0 = checked(
        "lcparam_full.txt",
        "a840fe71c606bda11b869dbfcacc21c0199a5dc393f3790d10a7b58de97deae7",
    )
    p1 = checked(
        "mag_covmat.txt",
        "64c79abd24bf5154bc1e38ad0c031e31dd6247cdcc5ca930829698169809a146",
    )
    red, hel, mag = np.loadtxt(p0, usecols=(1, 2, 4), unpack=True)
    C = getcov(len(red), p1)
    U = solve_triangular(cholesky(C, lower=True), np.eye(len(C)), lower=True)
    yield "Union3", red, hel, mag, U

    p0 = checked(
        "DES-Dovekie_HD.csv",
        "2f57019d783eaa976df80a41b0054171a2d994ee9808d715ce850c2df5720aaf",
    )
    p1 = checked(
        "STAT+SYS.npz",
        "ffd3124b32148b1372bd95fda9299269f0352a9f8eee02d416c610e38495463b",
    )
    red, hel, mag = np.loadtxt(p0, usecols=(3, 4, 5), skiprows=9, unpack=True)
    assert (red > 0).all()
    with np.load(p1) as release:
        count = release[release.files[0]][0]
        assert count == len(red)
        upper = np.zeros((count, count))
        upper[np.triu_indices(count)] = release[release.files[1]]
        precision = upper + np.triu(upper, 1).T
    yield "DES-Dovekie", red, hel, mag, cholesky(precision, lower=False)


def supernovae(name, red, hel, mag, U, n=24):
    grid, coeff = np.polynomial.legendre.leggauss(n)
    nodes = (grid[:, None] + 1) * red / 2
    nrow = len(red)
    offset = U @ np.ones(nrow)
    norm = offset @ offset

    def predictions(mass):
        x = nodes + 1
        rate = np.sqrt(mass * x**3 + 1 - mass)
        dl = (1 + hel) * red / 2 * (coeff @ (1 / rate))
        return 5 * np.log10(dl)

    def fn(mass):
        r = U @ (mag - predictions(mass))
        d = r - offset * ((r @ offset) / norm)
        return d @ d

    return fn


records = list(recordings())
sne = {r[0]: supernovae(*r) for r in records}
```

## Predict the shape without the absolute brightness

Each estimate of the matter fraction is separate. Reweight each microwave
background sample using the relative likelihood of a single supernova catalog.
In a second calculation start from the weights that already include DESI. The
interpolation of squared error on a one-dimensional grid speeds up this step.
Check its accuracy by direct evaluation and compare two quadrature orders.

For comparison with the DES-Dovekie results table, the released likelihood
integrates over the constant offset. Completing the square adds
$\ln(\|U\mathbf 1\|^2/(2\pi))$ to the minimized squared error. It adds 8.853 to
1631.421, giving 1640.3 to the precision in their table. This constant cancels
in all the differences within the sample.

```python
for r in records:
    name = r[0]
    fn = sne[name]
    direct = supernovae(*r, n=48)
    print(name, len(r[1]), min(r[1]), max(r[1]))
    assert abs(direct(0.3) - fn(0.3)) < 1.0e-6
    a = minimize_scalar(fn, bounds=(0, 1), method="bounded", options={"xatol": 1.0e-11})
    assert a.success
    lo, hi = [brentq(lambda t: fn(t) - a.fun - 1, a.x, b) for b in (0.01, 0.99)]
    print("Best", a.x, lo, hi, a.fun)
    if name == "DES-Dovekie":
        one = r[-1] @ np.ones(len(r[1]))
        total = a.fun + np.log((one @ one) / (2 * np.pi))
        print("With offset integrated out", total)
        assert round(total, 1) == 1640.3
    grid = np.linspace(0.16, 0.46, 61)
    approx = CubicSpline(grid, [fn(t) for t in grid])
    assert np.min(om) > 0.16 and np.max(om) < 0.46
    assert max(abs(approx(t) - fn(t)) for t in om[::1888]) < 1.0e-5
    print("Matter only excess", fn(1.0) - a.fun)
    for source, weight in [("Planck", wt), ("Planck with DESI", post)]:
        diff = approx(om) - a.fun
        v = weight * np.exp(-diff / 2)
        v /= v.sum()
        mean, c2 = stats(np.array([om, H0, scale]), v)
        print(
            source,
            "cost",
            fn(om @ weight) - a.fun,
            "combined",
            mean,
            np.sqrt(np.diag(c2)),
            1 / (v @ v),
        )
```

## Add Cepheid distances

Restart from the original Pantheon+ file and use
[the calibrated selection](https://raw.githubusercontent.com/PantheonPlusSH0ES/DataRelease/82af1443540fa9e046c317545c9b93cbbad573f8/Pantheon+_Data/5_COSMOLOGY/cosmosis_likelihoods/Pantheon+SH0ES_cosmosis_likelihood.py).
Follow its use of `m_b_corr`, `CEPH_DIST` and `IS_CALIBRATOR`. The column
`MU_SH0ES` would already contain a fitted normalization.

For any matter fraction solve for two parameters by generalized least squares.
The first is the common absolute magnitude. The second is $u=5\log_{10}(70/H_0)$
with the numerical value of $H_0$ in kilometers per second per megaparsec. The
design column for $u$ is one for distant objects and zero for calibrators. The
choice of 70 cancels in converting back. The conditional standard error of $u$
comes from the inverse normal matrix. Profiling the matter fraction gives the
final interval on $H_0$.

At each Planck sample use both its predicted $u$ and its matter fraction in the
comparison with the fitted $\widehat u$. Include the covariance of those two
predictions by taking the variance of their difference over the samples. These
weights contain no supernova measurements.

To allow a test with spatial curvature later, include an optional curvature
fraction. The flat case uses the same distance as above.

```python
def distance_shape(x, mass, curve, w, nodes):
    """Transverse distance in units c/H0, and radial distance in the same units."""

    def radial(t):
        return 1 / np.sqrt(1 + mass * ((1 + t) ** 3 - 1) + curve * ((1 + t) ** 2 - 1))

    d = x / 2 * (w @ radial(nodes))
    if curve > 0:
        d = np.sinh(np.sqrt(curve) * d) / np.sqrt(curve)
    if curve < 0:
        d = np.sin(np.sqrt(-curve) * d) / np.sqrt(-curve)
    return d, radial(x)


def anchors():
    p0 = checked(
        "Pantheon+SH0ES.dat",
        "1cb0fc379ef066afdc2ffd1857681cc478024570d8a3eba284fb645775198cf8",
    )
    p1 = checked(
        "Pantheon+SH0ES_STAT+SYS.cov",
        "abf806d966485e64afdb359c87bffc0ecc00d05eff0a31ced66f247385df0fdc",
    )
    a = np.loadtxt(p0, skiprows=1, usecols=(2, 6, 8, 12, 13))
    mask = (a[:, 0] > 0.01) | (a[:, 4] == 1)
    red, hel, mag, cep, cal = a[mask].T
    star = cal == 1
    assert np.all(cep[star] > 0) and (red[~star] > 0.01).all()
    print("Anchor sample", len(red), star.sum())
    C = getcov(len(a), p1)[np.ix_(mask, mask)]
    U = solve_triangular(cholesky(C, lower=True), np.eye(len(C)), lower=True)
    X = U @ np.column_stack([np.ones(len(red)), ~star])
    cov2 = np.linalg.inv(X.T @ X)
    beta = cov2 @ X.T
    su = np.sqrt(cov2[1, 1])
    grid, w = np.polynomial.legendre.leggauss(24)
    nodes = (grid[:, None] + 1) * red[~star] / 2
    pre = (1 + hel[~star]) * 299792.458 / 70

    def evaluate(mass, curve=0.0):
        d, _ = distance_shape(red[~star], mass, curve, w, nodes)
        subtract = cep.copy()
        subtract[~star] = 25 + 5 * np.log10(pre * d)
        y = U @ (mag - subtract)
        b = beta @ y
        delta = y - X @ b
        return np.r_[delta @ delta, b]

    return evaluate, su


calibrate, su = anchors()


def localH(u):
    return 70 * 10 ** (-u / 5)


a = minimize_scalar(lambda t: calibrate(t)[0], bounds=(0.2, 0.5), method="bounded")
b = calibrate(a.x)
print("best", a.x, b, localH(b[2]), su, localH(b[2] - su))
rgrid = np.linspace(0.16, 0.46, 61)
c = CubicSpline(rgrid, np.array([calibrate(t) for t in rgrid]))
assert np.allclose(
    c(om[::1789]), [calibrate(t) for t in om[::1789]], rtol=1e-7, atol=1e-8
)
print(
    "At trial matter",
    [(x, localH(calibrate(x)[2])) for x in [0.29746, 0.30, 0.3153, 0.334]],
)
dif = 5 * np.log10(70 / H0) - c(om)[:, 2]
for weight in [wt, post]:
    mt, cc = stats(dif, weight)
    print(
        "calibration pull",
        mt,
        np.sqrt(cc[0, 0]),
        su,
        mt / np.hypot(np.sqrt(cc[0, 0]), su),
        "H0 observed at mean mass",
        localH(calibrate(om @ weight)[2]),
        "cosmic",
        H0 @ weight,
    )
print("local error")
lo, hi = [brentq(lambda t: calibrate(t)[0] - a.fun - 1, a.x, bp) for bp in [0.22, 0.44]]
print(lo, hi)


def chiH(t, H):
    q, _, u = calibrate(t)
    return q + ((5 * np.log10(70 / H) - u) / su) ** 2


def findh(H):
    return (
        minimize_scalar(chiH, args=(H,), bounds=(0.22, 0.44), method="bounded").fun
        - a.fun
        - 1
    )


print([brentq(findh, H, localH(b[2])) for H in [65, 80]])
```

## Bound the ruler without fitting an expansion curve

Follow [the derivation](../cosmology/distance_bound.md). The first function
minimizes $w^{\mathsf T}Vw$ over nonnegative weights summing to one. For
$V=LL^{\mathsf T}$, the nonnegative least-squares problem
$\min_{b\ge 0}\lVert L^{\mathsf T}b-L^{-1}\mathbf 1\rVert^2$ minimizes
$b^{\mathsf T}Vb-2\sum b_i$ up to a constant. At a fixed normalized direction
$w$, minimize over the scale of $b$ to see that the best direction minimizes
$w^{\mathsf T}Vw$. We check the resulting optimality inequalities.

Use the joint covariance of the stellar calibration and the distant
observations. The matrix $R$ gives the coefficient of each survey point in a
lower bound on transverse distance. $A$ and $d$ convert that to a lower bound on
log distance. `uniform` uses equal weights, `errors` uses the supernova
covariance, and `near` adds a penalty for the expected gap under uniform
expansion speed. A numerical argument selects objects within that fractional
redshift above the lower survey point. The printed errors in megaparsecs use
linear error propagation. The last two lines of each block use the larger
denominator errors described in the derivation.

```python
from scipy.optimize import nnls


def nonnegative(v):
    L = cholesky(v, lower=True)
    b, _ = nnls(L.T, solve_triangular(L, np.ones(len(v)), lower=True))
    w = b / b.sum()
    # Necessary and sufficient for this convex problem.
    assert min(w) >= 0 and abs(w.sum() - 1) < 1.0e-9
    assert np.min(v @ w) >= w @ v @ w - 1.0e-8
    return w


def test_ruler(chords, method, equal_cal=False, threshold=6.0):
    knots = z[m]
    ref = np.log1p(knots)
    ref_length = 147.09
    ref_error = 0.26
    kappa = 5 / np.log(10)
    picked = obs[m]
    noise = cov[np.ix_(m, m)]
    st = np.sqrt(np.diag(noise))
    assert np.allclose(noise, np.diag(st**2))

    is_cal = allrows[:, 4] == 1
    keep = (~is_cal) & (allrows[:, 0] >= knots[0]) & (allrows[:, 0] <= knots[-1])
    red, hel, mag = allrows[keep, :3].T
    cal = allrows[is_cal, 2] - allrows[is_cal, 3]
    cal_cov = sncov[np.ix_(is_cal, is_cal)]
    P = sncov[np.ix_(keep, is_cal)]
    u = np.ones(len(cal)) / len(cal) if equal_cal else nonnegative(cal_cov)
    v = sncov[np.ix_(keep, keep)] + u @ cal_cov @ u
    v = v - P @ u - (P @ u)[:, None]

    i = np.searchsorted(knots, red, side="right") - 1
    assert np.all((i >= 0) & (i < len(knots) - 1))
    step = np.eye(len(knots))
    t = (red - knots[i]) / (knots[i + 1] - knots[i])
    R = (1 - t[:, None]) * step[i] + t[:, None] * step[i + 1] if chords else step[i]
    nr = R @ ref
    A = (R * ref) / nr[:, None]
    d = kappa * (np.log(nr) - A @ np.log(ref))
    assert np.all(A >= 0) and np.allclose(A.sum(axis=1), 1)

    if method == "near":
        g = kappa * np.log(np.log1p(red) / nr)
        w = nonnegative(v + np.outer(g, g))
    elif method == "uniform":
        w = np.ones(len(red)) / len(red)
    elif method == "errors":
        w = nonnegative(v)
    else:
        selected = red <= knots[i] * (1 + method)
        w = selected / selected.sum()

    y = w @ (mag - 25 - kappa * np.log1p(hel) - d) - u @ cal
    a = w @ A
    var = w @ v @ w
    assert np.isclose(
        var, w @ sncov[np.ix_(keep, keep)] @ w + u @ cal_cov @ u - 2 * w @ P @ u
    )
    limit = np.exp(y / kappa - a @ np.log(picked))
    diff = kappa * np.log(ref_length / limit)
    nominal = np.sqrt(var + kappa**2 * np.sum((a * st / picked) ** 2))
    lower = picked - threshold * st
    assert min(lower) > 0 and ref_length > threshold * ref_error
    bound_error = np.sqrt(var + kappa**2 * np.sum((a * st / lower) ** 2))
    compare = np.hypot(
        bound_error, kappa * ref_error / (ref_length - threshold * ref_error)
    )
    ztest = diff / compare
    print(
        "chord" if chords else "step",
        method,
        equal_cal,
        (w > 1.0e-10).sum(),
        "max weight",
        w.max(),
    )
    print(
        "calibration, weights, limit, error in Mpc",
        u @ cal,
        a.round(4),
        limit,
        limit * nominal / kappa,
    )
    print("three-error upper value", limit * np.exp(3 * bound_error / kappa))
    print("difference, conservative error and ratio", diff, compare, ztest)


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
for use_chord in (False, True):
    for method in ("uniform", "errors", "near"):
        test_ruler(use_chord, method)
    test_ruler(use_chord, "uniform", equal_cal=True)
for width in (0.005, 0.01, 0.015, 0.02, 0.03, 0.05, 0.1):
    test_ruler(False, width)
```

## Can the background set the strength?

For the
[reciprocal sum](../strength/source_strength.md#could-the-rest-of-the-universe-set-the-strength)
we need a lower bound on $H_0 R/c$ in a flat expanding model. Assume that the
same signal speed applies to the reachable radius $R$ and to the microwave
background. A distance to the material that released those photons, measured
**today**, is a lower bound on $R$.

### How far could the signal have come?

In the [Planck files](distances.md) the column `thetastar` gives $100\theta_*$,
the angular sound horizon, and `DAstar` gives the transverse comoving distance
$D_*$ in gigaparsecs. Check the latter against the sound distances at last
scattering and drag, $r_*,r_d$. Use all the samples with the original weights,
before any update with the galaxy data. We find

$$
100\theta_*=1.04110\pm0.00031,\quad r_d/r_*=1.01841\pm0.00033,\quad
X_*=\frac{D_*}{r_d}=\frac{1}{\theta_*(r_d/r_*)}=94.316\pm0.034.
$$

These estimates assume a model of the early universe and its later expansion.
Using that model to establish the expansion of a theory with a varying strength
could be circular. For two sensitivity checks, give up the Planck expansion
curve. Keep the interpretation of the acoustic scale but allow $100\theta_*$ up
to 1.10 and $r_d/r_*$ up to 1.10. This would still give $X_*>82$. These
allowances are assumptions for the test. New physics changing the formation of
the acoustic ruler might violate them.

We need an **upper** bound on $B=c/(H_0 r_d)$. Then $H_0R/c\ge X_*/B$. Neither
distance in meters is required.

### Two checks of the nearby scale

**Use one DESI volume.** Assume $H(z)\le H_0(1+z)^k$ up to $z_0=0.295$. Put
$L_k(z)=\int_0^z(1+t)^{-k}\,dt$. Then $D_M(z)/r_d\ge B L_k(z)$. From the
[definition of the volume distance](../cosmology/expansion.md#use-a-ruler-of-unknown-length),

$$
B\le\frac{D_V(z_0)/r_d}
{\left[z_0 L_k(z_0)^2/(1+z_0)^k\right]^{1/3}} .
$$

For $k=2$ we allow the recent expansion rate to rise as fast to the past as in a
flat radiation model. Use the measurement $7.9417\pm0.0761$ increased by three
standard errors. This gives $B<39.1$. At $k=3$ the bound weakens to 46.19. That
would still be enough for $X_*=94$ but fails to exclude cancellation for
$X_*=82$.

**Use supernovae and one transverse distance.** Allow $k=3$ out to $z=0.05$
only. Beyond that just use increasing $D_M$. Assume standardized luminosities
are comparable between the two groups, the usual conversion from flux to
distance holds and the corrected redshifts trace the expansion. Put

$$
Y=\frac{\log 10}{5}m-\log(1+z_{\mathrm{hel}}).
$$

This is $\log D_M$ plus a common constant. Average over a nearby set $A$ with
$0.023\le z\le0.05$ and a distant set $F$ with $0.9z_i\le z\le z_i$ for a survey
redshift $z_i$. Each nearby distance is at least $B L_3(z)r_d$. Each distant one
is at most $X_i r_d$ where $X_i=D_M(z_i)/r_d$. Thus

$$
\log B\le \log X_i+\Delta,\qquad
\Delta=\overline{Y-\log L_3(z)}_A-\overline{Y}_F .
$$

At $z_i=0.510$ we have 315 and 36 light curves, respectively. Use equal weights
in each group and propagate the full joint Pantheon+ covariance. This gives
$\Delta=0.88724\pm0.01677$, $X_i=13.588\pm0.168$. The central upper bound is
33.00. Increase both inputs by three errors separately to get 35.99. Repeating
with $z_i=0.706$ gives 35.98. These comparisons share data. We use them to check
sensitivity. They cannot serve as independent detections or a confidence
interval for a new cosmology. No absolute brightness calibration enters. A
change in the supernovae caused by changing gravity could spoil this test. The
volume check uses no supernovae.

### Change the contribution of a shell

Suppose each shell's contribution to the background sum is multiplied by a fixed
nonnegative function of its fractional radius $x=r/R$. Then
$S=4\pi\rho R^2\int_0^1 x f(x)\,dx$. For a finite positive integral this gives
the same fractional drift.

There is also a class of redshift weights that can only increase the predicted
drift. Write $\eta=\int dt/a(t)$ from the start so $R=ac\eta$. At fixed $x$ the
ratio of emission to reception scale factors is $y=a((1-x)\eta)/a(\eta)$ in this
variable. Define $u=d\log a/d\log\eta=HR/c$. Then

$$
\frac{d\log y}{d\log\eta}=u((1-x)\eta)-u(\eta).
$$

If the present $u$ is at least all its earlier values, $y$ cannot increase at
fixed $x$. Any weight $f(x,y)$ that decreases or stays fixed as the redshift
increases makes the integral decrease or stay fixed. This cannot offset an
already positive drift of $1/S$.

### Reproduce the comparisons

Use the same files and code above. We also vary the upper redshift of the nearby
group. The conversion to Julian years uses 365.25 days per year and $648000/\pi$
astronomical units per parsec.

```python
def check_microwave():
    columns = [keys.index(k) + 2 for k in ("thetastar", "rstar", "DAstar")]
    with ZipFile("data/planck.zip") as arc:
        parts = []
        for j in range(1, 5):
            with arc.open(root + f"_{j}.txt") as f:
                parts.append(np.loadtxt(f, usecols=columns))
    theta, rs, D = np.vstack(parts).T
    acoustic = 100 / theta * rs / rd
    assert np.max(abs(acoustic - 1000 * D / rd)) < 0.001
    u = acoustic * rd * H0 / 299792.458
    for name, d in [
        ("100 theta", theta),
        ("rdrag/rstar", rd / rs),
        ("Dstar/rdrag", acoustic),
        ("Dstar H0/c", u),
        ("1-2/u", 1 - 2 / u),
    ]:
        print(name, d @ wt, np.sqrt((d - d @ wt) ** 2 @ wt), d.min(), d.max())


def drift_bounds():
    unit = 31557600 * 1000 / (149597870700 * 648000e6 / np.pi)
    yr = unit * 67.36
    print(
        "H per year, allowed horizon",
        yr,
        2 / (1 + 2.9e-14 / yr),
        2 / (1 - 4.6e-14 / yr),
    )
    for k in (2, 3):
        d = (1 - (1 + z[0]) ** (1 - k)) / (k - 1)
        factor = (z[0] * d**2 / (1 + z[0]) ** k) ** (1 / 3)
        B = (obs[0] + 3 * sigma[0]) / factor
        print("volume", k, d, factor, B, 1 - 2 * B / 82, 1 - 2 * B / 94)
    print("max H0 for 82 and 39.1", 4.6e-14 / ((1 - 2 * 39.1 / 82) * unit))
    red, hel, mag = allrows[:, :3].T
    Y = mag * np.log(10) / 5 - np.log1p(hel)
    for zmax in (0.04, 0.05, 0.07, 0.10):
        low = (red >= 0.023) & (red <= zmax)
        low = low / low.sum()
        for i in m[:2]:
            high = (red >= 0.90 * z[i]) & (red <= z[i])
            high = high / high.sum()
            L = (1 - 1 / (1 + red) ** 2) / 2
            delta = (low - high) @ Y - low @ np.log(L)
            sd = np.sqrt((low - high) @ sncov @ (low - high)) * np.log(10) / 5
            central = obs[i] * np.exp(delta)
            upper = (obs[i] + 3 * sigma[i]) * np.exp(delta + 3 * sd)
            print(
                zmax,
                z[i],
                np.count_nonzero(low),
                np.count_nonzero(high),
                delta,
                sd,
                central,
                upper,
                82 / upper,
                1 - 2 * upper / 82,
            )
            assert upper < 36.3


check_microwave()
drift_bounds()
```

[Source and version checks](../verification.md)

## Run the electron relation backward

Use
[the proposed equality](../strength/source_strength.md#could-an-electron-and-the-expansion-rate-give-us-the-strength)
and the [CODATA values](https://arxiv.org/abs/2409.03787). In the Cepheid
analysis above, impose the expansion rate required by the laboratory result
$G=(6.67430\pm0.00015)\times10^{-11}$ in SI units and profile the matter
fraction again. This is $68.7505\pm0.0015$ km/s/Mpc. The error shown propagates
the laboratory $G$ uncertainty, which dominates the uncertainty on this side.
Calculate the other estimate from
[Dhawan et al.](https://arxiv.org/abs/2612.05932) with their three errors added
in quadrature. The last lines test the additional assumption of applying the
equality at **all** epochs, with constant electron properties.

```python
def compare_h1():
    speed = 299792458
    electron = 2.8179403205e-15
    lab = 6.67430e-11
    hbar = 6.62607015e-34 / (2 * np.pi)
    mpc = 1.495978707e11 * 648000e6 / np.pi
    per_h = np.pi / 2 * speed**2 * electron**3 / hbar * 1000 / mpc
    required = lab / per_h
    print("H1", required, required * 0.00015 / 6.67430)
    fit = minimize_scalar(chiH, args=(required,), bounds=(0.1, 0.6), method="bounded")
    best = minimize_scalar(
        lambda om: calibrate(om)[0], bounds=(0.1, 0.6), method="bounded"
    )
    h = localH(calibrate(best.x)[2])
    print(
        "Cepheids: trial matter, delta chi-square, H0, G",
        fit.x,
        fit.fun - best.fun,
        h,
        per_h * h,
    )
    print("red giants", per_h * 68.65, per_h * np.linalg.norm([0.98, 1.21, 1.2]))
    yr = 365.25 * 86400
    rate = required * 1000 * yr / mpc
    print("yearly drift for matter fraction 0.30", -1.5 * 0.30 * rate)
    print("largest allowed matter fraction for negative drift", 2.9e-14 / (1.5 * rate))
    return required, per_h


bridge = compare_h1()
```

## Can the fixed part of the expansion set the strength?

See [the three volumes](../strength/source_strength.md#three-volumes). With
$x=1+z$, write

$$
\frac{H(z)^2}{H_0^2}=p x^3+k x^2+L,\qquad
p+k+L=1,\qquad H_* = H_0\sqrt L.
$$

Use $p$ for the matter fraction, $k$ for curvature and $L$ for the constant
fraction at the reference epoch. The transverse distance uses the sine for $k<0$
and the hyperbolic sine for $k>0$. The flat derivation in the note uses $k=0$.
The curved calculation tests the substitution $H_0\to H_*$ directly.

For given fractions the best supernova fit is at $\widehat H_0$. Fixing the
constant rate to $T$ adds exactly
$[5\log_{10}(\widehat H_0\sqrt L/T)/\sigma_u]^2$ to its squared error after
refitting the magnitude. If adding the [13 survey entries](distances.md), treat
the two released covariance matrices as independent. Refit the acoustic ruler
for **every** shape. No microwave sample or prior on that ruler enters this
calculation. Minimize the total again for each $T$. Endpoints have squared error
one above the free minimum.

We searched $0.05\le p\le0.90$ and, for the curved check, $0.05\le L\le1.10$.
The optima are interior. The flat case gets a grid check and the curved case
gets a second starting point. Doubling both integration orders from 24 to 48
leaves the displayed intervals unchanged. These tests use the published
corrections to the data, including assumptions about peculiar motions,
standardization, bias and survey geometry. The results are conditional on those
corrections.

```python
from scipy.optimize import minimize


def compare_floor(required, per_h, order=24):
    g, w = np.polynomial.legendre.leggauss(order)
    nodes = (g[:, None] + 1) * z / 2

    def survey(p, k):
        d, r = distance_shape(z, p, k, w, nodes)
        shape = np.where(kind == "DM_over_rs", d, r)
        shape[0] = (d[0] ** 2 * r[0] * z[0]) ** (1 / 3)
        v = shape @ inv
        scale = (v @ obs) / (v @ shape)
        residual = scale * shape - obs
        return residual @ inv @ residual

    def survey_rate(p):
        return required / np.sqrt(1 - p)

    for p in [0.0, 0.3, 1.0]:
        assert abs(survey(p, 0.0) - fit("flat", p)[0]) < 1e-8
    result = minimize_scalar(lambda p: survey(p, 0.0), bounds=(0, 1), method="bounded")
    ends = [
        brentq(lambda p: survey(p, 0.0) - result.fun - 1, b, result.x) for b in [0, 1]
    ]
    print(
        "Needed H0 from galaxy shape alone",
        survey_rate(result.x),
        [survey_rate(t) for t in ends],
    )

    for free in [False, True]:
        for galaxies in [False, True]:

            def loss(x, target=None, report=False):
                p = x[0]
                L = x[1] if free else 1 - p
                k = 1 - p - L
                cost, _, u = calibrate(p, k)
                inferred = localH(u) * np.sqrt(L)
                if galaxies:
                    cost += survey(p, k)
                if target is not None:
                    cost += (5 * np.log10(inferred / target) / su) ** 2
                rate = localH(u) if target is None else target / np.sqrt(L)
                return (cost, p, k, rate, rate * np.sqrt(L)) if report else cost

            def solve(target=None, seed=(0.3, 0.7)):
                if free:
                    b = minimize(
                        loss,
                        seed,
                        args=(target,),
                        method="Nelder-Mead",
                        bounds=[(0.05, 0.9), (0.05, 1.1)],
                        options={"xatol": 5e-8},
                    )
                    x = b.x
                else:
                    b = minimize_scalar(
                        lambda p: loss([p], target),
                        bounds=(0.05, 0.90),
                        method="bounded",
                        options={"xatol": 5e-8},
                    )
                    x = [b.x]
                assert b.success
                return np.array(loss(x, target, True))

            best = solve()
            fixed = solve(required)
            for target, item in [(None, best), (required, fixed)]:
                if free:
                    assert np.max(abs(item - solve(target, (0.6, 0.95)))) < 1.0e-4
                else:
                    assert (
                        min(loss([p], target) for p in np.linspace(0.05, 0.90, 101))
                        >= item[0] - 1.0e-5
                    )
            low, high = [
                brentq(lambda t: solve(t)[0] - best[0] - 1, b, best[-1])
                for b in [best[-1] - 7, best[-1] + 7]
            ]
            print("curvature free", free, "add DESI", galaxies)
            print("cost, matter, curvature, H0, floor", best, fixed)
            print(
                "interval",
                low,
                high,
                "G",
                per_h * best[-1],
                "increase",
                fixed[0] - best[0],
            )


compare_floor(*bridge)
```

## How many electrons fit the radio data?

[When a count sets the strength](../strength/source_strength.md#count-electrons-instead-of-measuring-the-size-of-the-universe)
· [Fixed test](../../checks/burst_count.py) ·
[Reconstruction](../../checks/burst_sample.py) ·
[Lean check](../../checks/BurstCount.lean) ·
[Source checks](../verification.md#counting-electrons)

### Get a lower estimate of the ruler length

Use the same 77 Cepheid calibrators. Now take the 43 supernova light curves with
$0.95z_j\le z\le z_j$ for one of the six transverse DESI redshifts. Let $X_j$ be
the measured transverse distance in acoustic ruler units and $r_d$ the length of
one such ruler. In a flat drawing with monotone distance and the usual
conversion of brightness to distance,

$$
\frac{\exp[(m_{\mathrm{corr}}-M-25)/k]}
{(1+z_{\mathrm{hel}}) X_j}\le r_d,
\qquad k=5/\log_e 10.
$$

Here $M$ is the calibrated absolute magnitude and distances are numerical values
in megaparsecs. The inequality concerns the underlying values. Weights
minimizing the variance of the weighted log estimate are constrained to be
nonnegative. Reuse the covariance and programs above.

The central lower estimate is 133.02 Mpc with a propagated error of 2.70. Push
each $X_j$ up three errors, then subtract three errors from the weighted log
supernova distance. We get 121.47 Mpc, or 120.67 with equal weights on the 43.
Use **120 Mpc as an assumption**. The stress test doesn't give a joint
confidence level for the distance and radio data.

```python
def lower_ruler(equal=False):
    knots, sizes = z[m], obs[m]
    bao = cov[np.ix_(m, m)]
    k = 5 / np.log(10)
    red, hel, mag, cep, cal = allrows.T
    stars = np.flatnonzero(cal == 1)
    index = np.searchsorted(knots, red)
    chosen = np.flatnonzero(
        (cal == 0)
        & (index < len(knots))
        & (red >= 0.95 * knots[index.clip(max=len(knots) - 1)])
    )
    cols = index[chosen]
    design = np.zeros((len(chosen), len(red)))
    design[:, stars] = -nonnegative(sncov[np.ix_(stars, stars)])
    design[np.arange(len(cols)), chosen] = 1
    distances = design @ (mag - cal * cep) / k - 25 / k - np.log1p(hel[chosen])
    v = design @ sncov @ design.T / k**2
    total = v + (bao / np.outer(sizes, sizes))[np.ix_(cols, cols)]
    w = np.full(len(cols), 1 / len(cols)) if equal else nonnegative(total)
    estimate = np.exp(w @ (distances - np.log(sizes[cols])))
    high = sizes + 3 * np.sqrt(np.diag(bao))
    assert np.all(high < [14.1, 17.9, 22.1, 28.6, 32.9, 40.6])
    lower = np.exp(w @ (distances - np.log(high[cols])) - 3 * np.sqrt(w @ v @ w))
    print(
        "sample, central, error, stressed (Mpc)",
        len(cols),
        estimate,
        estimate * np.sqrt(w @ total @ w),
        lower,
    )


lower_ruler()
lower_ruler(equal=True)
```

### From a count to a radio prediction

Suppose there is room for a sphere with comoving radius $R\ge90r_d$ without
counting any region twice. This follows, for example, if the
[background ruler](#how-far-could-the-signal-have-come) has
$100\theta_*\le1.05$, $r_d/r_*\le1.055$ and the space out to the background is
flat with no repeated images of the same regions. Neither condition follows from
measurements of radio dispersion.

An upper count $N=5.5\times10^{78}$ permits mean density $n_0\le3N/(4\pi R^3)$,
at most 0.03548 electrons per cubic meter. Give all of them the chance to be
ionized. Use conservation in comoving volume, so that the past mean free density
is at most $n_0(1+z)^3$.

In units of parsecs per cubic centimeter,
[Macquart et al.](https://arxiv.org/abs/2005.13161) give the dispersion measure
as the integral of $n_e\,ds/(1+z)$ along physical length $ds$. A comoving
increment $dr$ contributes physical length $dr/(1+z)$. Consequently the mean
intervening column out to $z$, **multiplied by** $1+z$ to put it on the same
scale as a host column, is bounded by

$$
c_z=n_0(1+z)^2 r_d X^+_{j(z)}.
$$

Here $j(z)$ is the next DESI redshift at or above $z$. We use the upper numbers
in [the fixed program](../../checks/burst_count.py), rounded up after adding
three errors. A path of one Mpc through one electron per cubic meter gives one
unit of dispersion measure. The worst case scales as $1/r_d^2$, so use the
smallest admitted ruler. This is a bound on a **mean**. Extending that bound to
the selected far directions conditional on the redshifts, selection and earlier
pairs is an additional hypothesis. Matter can be clumped. A survey might also
select unusually dense paths.

### One pair

Write $D$ for observed dispersion, $G_d$ for the modeled Milky Way disk column,
and $H$ for the host column before redshift. Compare the most distant object
with the nearest, then the next two, proceeding inward. For a far and near pair
$h,l$ calculate

$$
\Delta=(1+z_h)(D_h-1.25 G_{d,h}-50)-(1+z_l)D_l.
$$

Allow up to the stated foreground at the far end and anything nonnegative at the
near end. Treat the tabulated values as adequate to this accuracy. If $C$ is the
far intervening column in host units, then $\Delta\le H_h-H_l+C$. The near
intervening column can only decrease the difference. For the first pair we
obtain

| Burst     |    $z$ |     $D$ | Modeled disk |
| --------- | -----: | ------: | -----------: |
| 20250316A | 0.0065 |  161.82 |         29.3 |
| 20220222C |  0.853 | 1071.20 |         53.2 |

$\Delta=1606.19$ and $c_{z_h}=323.05$. A single rich host or foreground cluster
could do this. Even the first pair increases the score only from 1 to 1.29.

### Why we can check the score after each pair

Assume the two host columns are exchangeable within each pair conditional on the
redshifts, selection and preceding pairs. The difference then has a symmetric
distribution. Let $L(x)=\min(1,\max(-1,x))$. For each of $u=1/64,2/64,\ldots,1$
start at one and multiply at each pair by

$$
\frac{1+L(u\Delta/c_{z_h})}{1+u}.
$$

The factor is nonnegative. The clipped host difference alone has mean zero
because $L$ is odd. Increasing its argument by $uC/c_{z_h}$ raises it by at most
that amount. The assumed conditional mean of $C$ is at most $c_{z_h}$, so the
conditional mean of the factor is at most one. No independence between the host
and the intervening column is needed.

Average the 64 products. Freeze all products on first reaching 20. Their average
still has expected value at most one, by repeating the preceding argument on the
unfrozen outcomes. On histories that ever crossed it is at least 20. Thus the
probability of a crossing is at most 0.05 under **all** these conditions. This
is the guarantee for the prespecified test. Changes of assumptions and sample
checks are descriptive.

[The Lean file](../../checks/BurstCount.lean) proves the clipping bound,
cancellation under a sign change, the conditional inequality for a finite
distribution and the induction on the probability of crossing given the
resulting one-step budget. Run from `space/lean/ReasonSpace`.

```sh
lake env lean ../../../physics/gravity/notes/checks/BurstCount.lean
```

### Reproduce the held-out comparison

Save
[the fixed test](https://raw.githubusercontent.com/mkanat/axioms/278c0d9efa291e258f701b12b66034f7d7cd44a4/physics/gravity/notes/checks/burst_count.py)
and
[burst_sample.py](https://raw.githubusercontent.com/mkanat/axioms/main/physics/gravity/notes/checks/burst_sample.py)
beside these four files. Use `python3 burst_sample.py`. The program checks file
digests. The scores use exact fractions. No Planck data or supernova files are
needed to reproduce the scores conditional on the distance bounds.

| File                       | Source                                                                                                                                        |
| -------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------- |
| `main.tex`                 | [Lei et al.](https://arxiv.org/src/2612.16024), Table 2                                                                                       |
| `SM_data.tex`              | [Wang et al.](https://arxiv.org/src/2611.25312), disk column                                                                                  |
| `frbsample_connor0924.csv` | [Connor et al.](https://raw.githubusercontent.com/liamconnor/frb_baryon_connor2024/main/data/frbsample_connor0924.csv), exploratory list only |
| `main_final.tex`           | [Zhuge et al.](https://arxiv.org/src/2508.05161), alternative disk columns                                                                    |

We chose the statistic using the 69-row Connor file. The
[commit](https://github.com/mkanat/axioms/commit/278c0d9efa291e258f701b12b66034f7d7cd44a4)
predates reading the December table. We made the following identification and
eligibility decisions **after** opening the table.

1. From 155 rows remove 66 exact name matches, 20180924B (the same sky position
   and dispersion as Connor's 20180924A) and
   [20240304B](https://arxiv.org/abs/2508.01648), seen earlier. Keep the
   distinct 20240304A and 20231123A. There are 87 candidates.
2. Use
   [the two later pulses with spectroscopy](https://arxiv.org/abs/2502.11217),
   20231204A and 20231128A, for the sources also named 20190303A and 20191106C.
   Drop [20190614D](https://arxiv.org/abs/2007.02155), whose redshift is
   photometric.
3. Set aside the eight rows citing
   [the software release](https://doi.org/10.5281/zenodo.16763432). We couldn't
   verify the spectroscopic associations. Keep the other reported spectroscopic
   identifications including two contested cases. This uses the catalogs'
   classifications and source checks, without remeasuring spectra. The remaining
   76 have $0.0065\le z\le0.853$.

The primary score crosses at pair 10, peaks at 174.58 at pair 16 and ends at
0.889 if allowed to continue. Even if we drop each first reference with multiple
entries in turn and re-pair, the lowest peak is 46.47. Replacing the disk
estimate on 43 directions by NE2001 or YMW16 gives 171.00 or 186.19. Allowing
twice the disk and 100 for the halo gives 53.70. A background radius of 82
rulers gives 84.52. Including the eight unverified redshifts gives 1558.26.
Using the earlier repeat pulses gives 174.52. These changes don't establish the
master assumptions.

For host evolution as $(1+z)^p$ multiply the near term by $[(1+z_h)/(1+z_l)]^p$
and assume symmetry after correcting the host columns for that growth. For the
check within references, pair extremes within each first citation separately.
Process those pairs in descending redshift difference, breaking ties by
descending far identifier. Neither the $p=2$ check nor the within-reference
check reaches 20.

There is a useful measure of sensitivity to selection. Multiply only the allowed
mean by $b$ and keep the original clipping scale. The proof works with $1+bu$ in
the denominator. At $b=1.7659$ the peak is 20.002. At $1.7660$ it is 19.997. A
mean intervening column 77% above our assumed bound would therefore erase this
rejection. That could indicate more electrons, preferential selection of dense
paths or a smaller volume.

### Optional check of every Galactic disk estimate

For 75 of the 87 candidates the numbers come from Wang's table. We calculated
the other 12 and checked all 75 to the displayed decimal. Use `mwprop` 2.0.5
([NE2025](https://arxiv.org/abs/2602.11838)) and Astropy 8.0.3. Add
[FRBs_base.csv](https://raw.githubusercontent.com/FRBs/FRB/95501a20e566fbeeb0638861e3ead16ddae9eeb9/frb/data/FRBs/FRBs_base.csv)
to the directory with `burst_sample.py`. Use the coordinates in the Wang table
where present, then the catalog and the individual coordinates from
[Keane](https://arxiv.org/abs/1602.07477),
[Hanmer](https://arxiv.org/abs/2502.10153) and
[Jia](https://arxiv.org/abs/2510.09463). Run this separate check in that
directory. The model can report intersections with voids or clumps.

```sh
python3 - <<'PY'
import csv
from astropy.coordinates import SkyCoord
from mwprop.nemod.NE2025 import ne2025
from burst_sample import lines, sample

raw, _ = sample()
with open("FRBs_base.csv") as f:
    pos = {r["Name"][3:]: (float(r["ra"]), float(r["dec"])) for r in csv.DictReader(f)}
pos["20150418A"] = (15 * (7 + 16 / 60 + 35 / 3600), -(19 + 40 / 3600))
pos["20230808F"] = (15 * (3 + 33 / 60 + 12.99 / 3600), -(51 + 56 / 60 + 7.02 / 3600))
pos["20231128A"] = (199.5782, 42.9927)
for line in lines("SM_data.tex"):
    if line.startswith("FRB20"):
        name, _, _, ra, dec, *_ = line.split("&")
        pos[name[3:].split("\\")[0].strip()] = (float(ra), float(dec))
for key, row in raw.items():
    ra, dec = pos[key]
    g = SkyCoord(ra=ra, dec=dec, unit="deg").galactic
    result = ne2025(
        ldeg=float(g.l.deg), bdeg=float(g.b.deg), dmd=50, ndir=-1, classic=False
    )
    assert round(float(result[1]["DM"]), 1) == float(row.disk), key
print("checked", len(raw))
PY
```
