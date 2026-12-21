# Testing supernova distances and the length of the acoustic ruler

[Relative and absolute fits](../cosmology/two_distances.md) ·
[An upper bound](../cosmology/distance_bound.md) ·
[Planck and DESI](distances.md)

Start with the files and versions in [the distance calculation](distances.md).
Save this
[Markdown file](https://raw.githubusercontent.com/mkanat/axioms/main/physics/gravity/notes/checks/supernovae.md)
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

```python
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
    pre = (1 + hel[~star]) * red[~star] / 2 * 299792.458 / 70

    def evaluate(mass):
        x = 1 + nodes
        rate = np.sqrt(mass * x**3 + 1 - mass)
        subtract = cep.copy()
        subtract[~star] = 25 + 5 * np.log10(pre * (w @ (1 / rate)))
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


compare_h1()
```
