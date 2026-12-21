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

[Source and version checks](../verification.md)
