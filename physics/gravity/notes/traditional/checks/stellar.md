# Measuring the source with S0-2

> **[Traditional physics and experiments](../README.md)** · A stellar orbit and
> measured astrometry set the inferred strength.

[Results](../stars/orbit_to_shadow.md) · [Derivation](../stars/stellar_rays.md)
· [Sources](../verification.md#the-star-and-the-shadow)

Download these files from
[Caltech](https://authors.library.caltech.edu/records/sgk8r-c8d85) into a
subdirectory named `data`. Keep their original names.

- [Spectra S1](https://authors.library.caltech.edu/api/records/sgk8r-c8d85/files/aav8137_Data_S1.txt/content).
  Take the corrected velocity and the uncertainty. The 41 VLT rows omit the
  uncorrected velocity. Some instrument names have two words.
- [Positions S2](https://authors.library.caltech.edu/api/records/sgk8r-c8d85/files/aav8137_Data_S2.txt/content).
  Exclude September 3, 2018 as in the paper.
- [Reference frames S4](https://authors.library.caltech.edu/api/records/sgk8r-c8d85/files/aav8137_Data_S4.txt/content).
  Each block contains the 45 positions used. Use the first, with all seven
  masers, as the main series. The other seven each leave one out.

The two versions of the positions differ by up to 0.18 and 0.35 milliarcseconds
in the two coordinates, more than rounding alone would explain. Use both in
separate fits. The change in the shadow prediction with the 2018 positions
included is from 50.85 to 50.71 microarcseconds.

Use the
[Markdown source](https://raw.githubusercontent.com/mkanat/axioms/main/physics/gravity/notes/traditional/checks/stellar.md)
and Python 3 with NumPy and SciPy. We used 3.13, 2.5.5 and 1.18.1. Run the
following in the parent of `data`. The final simulation takes most of the time.

````sh
awk '/^```python$/ {p=1; next} /^```$/ {p=0} p' stellar.md |
  OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -
````

## Read the measurements

```python
from hashlib import sha256
from pathlib import Path
import numpy as np
from scipy.linalg import solve_triangular
from scipy.optimize import least_squares
from scipy.spatial.distance import cdist
from scipy.stats import chi2

pi = np.pi
c = 299792.458  # km/s
day = 86400
year = 365.25


def rows(i, digest):
    blob = Path(f"data/aav8137_Data_S{i}.txt").read_bytes()
    assert sha256(blob).hexdigest() == digest
    return [s.split() for s in blob.decode().splitlines() if s.strip()]


spectra = rows(1, "67f6143200fc3f4fb4156c34582ca6ef3029ec6567814fe6ffa61787d145a796")
source = rows(2, "f32799402ceaef6ff2065a318b731730686de0139e2d8deab55ab1a0d4b82e66")
frames = rows(4, "a4e621b270b06983feace5e33aa4b82c8da422fcaac4cc5bc89b9409bba0b1fe")
coords = np.array([s[1:] for s in source], float)
assert len(spectra) == 115 and len(source) == 46 and source[-1][0] == "2018-09-03"
assert len(frames) == 8 * 46
frames = np.array(
    [[row[1:] for row in frames[46 * k + 1 : 46 * (k + 1)]] for k in range(8)], float
)
assert np.max(abs(frames[:, :, 0] - coords[:-1, 0])) < 0.0001
epochs = frames[0, :, 0]
lsr = np.array(
    [
        [row[2], *row[-3:-1]] if row[-1] == "VLT" else [row[2], row[4], row[5]]
        for row in spectra
    ],
    float,
)
t, err, rv = lsr.T
nirc = np.array(["NIRC2" in s for s in spectra])
assert (err > 0).all() and (err < 250).all()
table = 1000 * coords[:-1, 1:][:, [0, 2, 1, 3]]
print("tables, mas", np.max(abs(table - 1000 * frames[0, :, 1:]), axis=0))
dates = np.r_[epochs, t]
print("counts", len(epochs), len(t), sum(t >= 58119), nirc.sum())
```

## Orbit and received light

Distances are in light days. The track returns angular positions in
milliarcseconds, shifts in km/s, the fitted angular and speed scales, the
angular source strength in microarcseconds, the advance in radians and the
source strength in light seconds. Use 32-point Gaussian quadrature for the time
integral and for the small extra azimuthal advance. In the ellipse control the
rates reduce to $q$ and $g/q$. Only the leading spectral correction is kept in
that control.

```python
# Position and time from a dimensionless bound orbit.
nodes, weights = np.polynomial.legendre.leggauss(32)


def track(par, obs, *, geodesic=True, optical=True, leading=False):
    P, t0, e, inc, omega, node, alpha, vel = par[:8]
    P *= year
    inclination, omega, node = np.deg2rad([inc, omega, node])
    beta = vel / c
    g = np.sqrt(1 - e * e)
    b = beta**2 if geodesic else 0.0
    invp = b / g**2
    num = 1 - 4 * invp + 4 * g**2 * invp**2
    energy = np.sqrt(num / (1 - (3 + e**2) * invp))

    def rates(x):
        q = 1 - e * np.cos(x)
        k = 1 / np.sqrt(1 - 4 * invp - 2 * b / q)
        return q * np.sqrt(num) * k / (1 - 2 * b / q), g * k / q

    def integrate(E, angle):
        # The leading azimuth is evaluated by the closed ellipse formula.
        a = E[..., None] / 2
        x = a * (1 + nodes)
        time_rate, angle_rate = rates(x)
        if angle:
            nu = np.arctan2(g * np.sin(E), np.cos(E) - e)
            return nu + (angle_rate - g / (1 - e * np.cos(x))) @ weights * E / 2
        return (time_rate @ weights) * E / 2

    half = integrate(np.array(pi), False)
    one = P / (2 * half)
    lightdays = beta * one
    advance = 2 * (integrate(np.array(pi), True) - pi)
    M = lightdays * beta**2
    ci, si = np.cos(inclination), np.sin(inclination)
    cn, sn = np.cos(node), np.sin(node)
    # Coordinates are observed east, north, away.
    A = np.array([-sn, cn, 0.0])
    B = np.array([-cn * ci, -sn * ci, si])
    angular = alpha * pi / (180 * 3600 * 1000)
    turns = np.floor((obs - t0) / P + 0.5)
    target = (obs - t0 - turns * P) / one
    E = target + 0.85 * e * np.sign(np.sin(target))

    for _ in range(14):
        q = 1 - e * np.cos(E)
        v = e * np.sin(E)
        a = omega + turns * advance + integrate(E, True)
        u = np.cos(a)
        w = np.sin(a)
        ft, fa = rates(E)
        r = q - b
        z = r * si * w
        dz = si * (v * w + r * fa * u)
        delay = beta * z
        ddelay = beta * dz
        if optical:
            delay += beta * (angular * (r * r - z * z) / 2 - 2 * b * np.log(r - z))
            ddelay += beta * (angular * (r * v - z * dz) - 2 * b * (v - dz) / (r - z))
        correction = (integrate(E, False) + delay - target) / (ft + ddelay)
        if np.max(abs(correction)) < 1.0e-12:
            break
        E -= correction
    else:
        raise ValueError("emission solve")
    # The azimuth can be unwrapped through ±pi with the exact periodic advance.
    sky = alpha * r * (A[:2, None] * u + B[:2, None] * w)
    if optical:
        sky *= 1 - angular * z + 2 * b / (r - z)
    doppler = c * beta * dz / ft
    full = c * ((1 + ddelay / ft) * energy / (1 - 2 * b / q) - 1)
    leading_term = c * beta**2 * (2 / q - 0.5)
    extra = leading_term if leading or not geodesic else full - doppler
    return sky, doppler, extra, [alpha, vel, alpha * beta**2 * 1000, advance, M * day]
```

## Fit and forecast

`strength` is the diagnostic multiplier of the correction in the spectrum. It is
distinct from the strength of the central source. Use the fit parameters in the
[order given here](../stars/stellar_rays.md#what-was-estimated) with the orbital
parameters in the first eight slots as named in `track`. Array `scale` is a
change of numerical variables for the fit. The sky zero point is at modified
Julian date 51544.5. Use years of 365.25 days for drift and period, degrees for
orientation and milliarcseconds per year for the sky drift. The correlation
length is also in milliarcseconds.

The two outer variables minimize the training discrepancy plus the log
determinant term. Holding the fitted orbit fixed in the derivative of this
minimum works because its derivatives with respect to the orbital fit variables
already vanish. The final covariance of the orbital variables is conditional on
the two outer estimates.

```python
guess = np.array(
    [
        16.04,
        58256.0,
        0.8858,
        133.8,
        66.0,
        227.5,
        126.0,
        1860.0,
        1.0,
        -1.0,
        -0.08,
        0.22,
        -5.0,
        -80.0,
    ]
)
scale = np.array(
    [0.005, 0.5, 0.001, 0.2, 0.4, 0.4, 0.4, 10.0, 0.5, 0.5, 0.02, 0.02, 4.0, 20.0, 0.2]
)
late = t >= 58119
C = 1000 * frames[0, :, 1:]


def fit(
    star=C,
    keep=~late,
    strength=1.0,
    start=guess,
    mix=0.0,
    length=28.0,
    ast_keep=None,
    readings=rv,
    **kwargs,
):
    if ast_keep is None:
        ast_keep = np.ones(len(star), bool)
    chosen = star[ast_keep]
    cov = (1 - mix) * np.eye(len(chosen)) + mix * np.exp(
        -cdist(chosen[:, :2], chosen[:, :2]) / length
    )
    L = np.linalg.cholesky(cov)
    ea = (epochs[ast_keep, None] - 51544.5) / year
    seed = np.r_[start[:14], 1.0] if strength is None else start[:14]
    sizes = scale[: len(seed)]

    def model(p):
        coef = p[14] if strength is None else strength
        xy, d, z, info = track(p, dates, **kwargs)
        astro = xy[:, : len(star)].T[ast_keep] + p[8:10] + p[10:12] * ea
        vel = d[len(star) :] + coef * z[len(star) :] + p[12] + p[13] * nirc
        return astro, vel, info

    def residual(u):
        a, v, _ = model(seed + sizes * u)
        diff = solve_triangular(L, (a - chosen[:, :2]) / chosen[:, 2:], lower=True)
        return np.r_[diff.ravel(), ((v - readings) / err)[keep]]

    def jac(u):
        step = np.eye(len(u)) * 0.0002
        f = residual(u)
        return np.array([(residual(u + hi) - f) / 0.0002 for hi in step]).T

    opt = least_squares(
        residual, np.zeros(len(seed)), jac=jac, gtol=1e-7, ftol=1e-11, xtol=1e-10
    )
    if not opt.success:
        raise ArithmeticError(opt)
    p = seed + opt.x * sizes
    chi = 2 * opt.cost
    dof = len(opt.fun) - len(seed)
    V = np.linalg.inv(opt.jac.T @ opt.jac) * sizes[:, None] * sizes
    a, v, info = model(p)
    th = info[2]
    grad = th * np.array([1 / p[6], 2 / p[7]])
    std = np.sqrt(grad @ V[6:8, 6:8] @ grad)
    return p, V, v, chi, dof, np.r_[info, std]


from scipy.optimize import minimize


def newspec(p, strength, opt):
    xy, d, z, info = track(p, t[late], **opt)
    return d + strength * z + p[12] + p[13] * nirc[late]


def forecast(base, strength=1.0, **opt):
    p, V, v, chi, dof, info = base
    mean = newspec(p, strength, opt)
    assert np.allclose(mean, v[late], atol=1e-6)
    step = scale[: len(p)] * 0.0005
    J = np.array(
        [
            (newspec(p + q, strength, opt) - newspec(p - q, strength, opt)) / (2 * h)
            for q, h in zip(np.diag(step), step)
        ]
    ).T
    C = np.diag(err[late] ** 2) + J @ V @ J.T
    delta = mean - rv[late]
    Q = delta @ np.linalg.solve(C, delta)
    logdet = np.linalg.slogdet(C)[1]
    score = -0.5 * (Q + logdet + sum(late) * np.log(2 * pi))
    return (
        Q,
        chi2.sf(Q, len(delta)),
        score,
        mean,
        np.sqrt(np.diag(C)),
        delta / np.sqrt(np.diag(C)),
        C,
    )


def profile(
    star=C,
    take=~late,
    strength=1.0,
    start=guess,
    init=(0.4, 20.0),
    ast_keep=None,
    **opts,
):
    selected = np.ones(len(star), dtype=bool) if ast_keep is None else ast_keep
    xy = star[selected, :2]
    distance = cdist(xy, xy)

    def obj(x):
        mix, loglength = x
        u = distance / np.exp(loglength)
        K = np.exp(-u)
        R = (1.0 - mix) * np.eye(len(u)) + mix * K
        p, _, _, chi, _, _ = fit(
            star,
            take,
            strength,
            start,
            mix,
            np.exp(loglength),
            ast_keep=selected,
            **opts,
        )
        sky = track(p, epochs, **opts)[0]
        net = sky.T + p[8:10] + (epochs[:, None] - 51544.5) / year * p[10:12]
        r = (net - star[:, :2]) / star[:, 2:]
        v = np.linalg.solve(R, r[selected])
        M = 2 * np.linalg.inv(R) - v @ v.T
        grad = np.array([(M * (K - np.eye(len(u)))).sum(), (M * mix * K * u).sum()])
        return chi + 2 * np.linalg.slogdet(R)[1], grad

    res = minimize(
        obj,
        [init[0], np.log(init[1])],
        jac=True,
        method="L-BFGS-B",
        bounds=[(0.0, 1.0), (None, None)],
        options={"gtol": 1e-5, "ftol": 1e-11, "maxls": 25},
    )
    assert res.success
    return res.x[0], np.exp(res.x[1])
```

## Forecasts and variations

The cutoff is modified Julian date 58119. `past=True` omits all 2018
measurements. `past=False` allows the 2018 positions but still omits those
spectra. The program also prints the fitted coefficients from all dates. As in
the orbit paper the reference frame error is $\sqrt{(n-1)/n}$ times the root sum
of squared deviations from the mean of the $n=7$ omission fits. We hold the
correlation settings fixed for these variations.

```python
np.set_printoptions(precision=5, suppress=True, linewidth=200)


def report(k, past=False):
    m, l = profile(strength=k, ast_keep=epochs < 58119 if past else None)
    args = dict(strength=k, mix=m, length=l)
    base = fit(**args, ast_keep=epochs < 58119 if past else None)
    joined = fit(keep=t > 0, **args)
    p, V, v, Q, n, info = base
    pred = forecast(base, k)
    mult = np.sqrt(108)
    print(
        "past",
        past,
        "strength",
        k,
        "corr",
        m,
        l,
        "train",
        Q,
        n,
        "parameters",
        p,
        "fit SE",
        np.sqrt(V.diagonal()),
    )
    print(
        "shadow",
        mult * info[2],
        mult * info[-1],
        "turn",
        np.rad2deg(info[3]) * 60,
        "add",
        joined[3] - Q,
        "N",
        joined[4] - n,
    )
    print(
        "RV only",
        pred[0],
        pred[1],
        pred[2],
        "largest standardized offset",
        abs(pred[5]).max(),
    )
    if k == 1 and not past:
        print("date, speed, error, predicted speed and error, residual in error units")
        print(np.c_[t[late], rv[late], err[late], pred[3], pred[4], pred[5]])
        print("largest full correction", max(track(p, t[late])[2]))
    return base, pred, (m, l)


def jackknife(k, base, corr):
    alt = []
    for star in [table, *[d[:, 1:] * 1000 for d in frames[1:]]]:
        p, V, v, Q, n, info = fit(
            star, ~late if k is not None else t > 0, k, base[0], *corr
        )
        val = p[-1] if k is None else forecast((p, V, v, Q, n, info), k)[0]
        alt.append([info[2] * np.sqrt(108), val])
    print(
        "second position table",
        alt[0],
        "frame range",
        np.min(alt[1:], axis=0),
        np.max(alt[1:], axis=0),
        "jackknife",
        np.std(alt[1:], axis=0) * np.sqrt(6),
    )


for k in [1.0, 0.5, 0.0]:
    for past in [True, False]:
        base, pred, corr = report(k, past)
        if k == 1 and not past:
            reference = base
            jackknife(k, base, corr)
            for opts in (
                dict(leading=True, optical=False),
                dict(geodesic=False, optical=False),
            ):
                variant = fit(mix=corr[0], length=corr[1], **opts)
                print(
                    "variant",
                    opts,
                    "shadow",
                    variant[5][2] * np.sqrt(108),
                    "Q",
                    forecast(variant, **opts)[0],
                )
        if not past:
            print("uncorrelated Q", forecast(fit(strength=k), k)[0])

corr = profile(take=t > 0, strength=None)
free = fit(keep=t > 0, strength=None, mix=corr[0], length=corr[1])
print("joint coefficient", free[0][-1], np.sqrt(free[1][-1, -1]))
jackknife(None, free, corr)
small = fit(
    keep=t > 0, strength=None, mix=corr[0], length=corr[1], leading=True, optical=False
)
print("leading coefficient", small[0][-1], np.sqrt(small[1][-1, -1]))
```

## Checking the orbit and light

Integrate the bound orbit again using $u=M/r$, azimuth $\phi$ and $\ell=J/M$.
The independent equation is $u''+u=1/\ell^2+3u^2$. For the photons propagate
$u''+u=3u^2$ back from the receiver at $u=M/D$ using the angle in each ray
plane. Vary $h=M/b$ until the inverse radius at the angular position of the star
equals its value on the first orbit. Here $b$ is the photon impact parameter.
The two extra variables in the solver differentiate the ray with respect to $h$.

Let $\psi$ be the angle from the receiver direction at the center. The outward
radial component of the future-directed photon momentum divided by its conserved
energy is $u'(\psi)/h$. Its signed angular momentum per energy is $-b$.
Contracting this momentum with the emitter and receiver motions gives the
frequency ratio below. The observer is stationary. The comparison uses the same
emission events, so it tests the angle and the rate rather than the absolute
travel duration. The maximum differences in 181 trials were below 0.000026
milliarcseconds and 0.0034 km/s.

```python
from scipy.integrate import solve_ivp


# Independent check in inverse radius, using angle as the variable.
def check_geodesic(x, ind):
    P, t0, e, i, w, node, alpha, vel = x[:8]
    P *= year
    beta = vel / c
    m = ind[4] / day
    p = (1 - e**2) / beta**2
    ell = p / np.sqrt(p - 3 - e**2)
    energy = np.sqrt(1 - 2 * (1 + e) / p) * np.sqrt(1 + (ell * (1 + e) / p) ** 2)

    def ode(phi, y):
        u, v, t = y
        return (v, 3 * u * u - u + 1 / ell**2, m * energy / (ell * u**2 * (1 - 2 * u)))

    span = 2 * pi + ind[3]
    path = solve_ivp(
        ode,
        (0, span),
        [(1 + e) / p, 0.0, 0.0],
        atol=[1.0e-17, 1.0e-17, 1.0e-9],
        rtol=1.0e-12,
        method="DOP853",
        dense_output=True,
    )
    assert path.success
    assert abs(path.y[2, -1] - P) < 1e-6
    assert abs(path.y[1, -1]) < 1e-13
    phi = np.linspace(0.1, span - 0.1, 181)
    u, v, tg = path.sol(phi)
    los = np.sin(np.deg2rad(i)) * np.sin(phi + np.deg2rad(w))
    dlos = np.sin(np.deg2rad(i)) * np.cos(phi + np.deg2rad(w))
    r = m / u
    R = r - m
    angular = alpha * pi / (180 * 3600 * 1000)
    distance = m / beta**2 / angular
    z = los * R
    obs = (
        t0
        + tg
        + z
        + (R**2 - z**2) / (2 * distance)
        - 2 * m * np.log((R - z) * beta**2 / m)
    )
    model_xy, dop, extra, info = track(x, obs)
    psi = np.arccos(-los)
    dphi = ell * u**2 / m
    dr = -v * ell
    # Direct photon ray, propagated backwards from the observer.
    # Work in the plane through source, observer and center.
    um = m / distance
    b = R * np.sin(psi) * (1 + 2 * m / (R - z) - z / distance)
    h = m / b

    def rays(_, a):
        a1, a2, s1, s2 = a.reshape(4, -1)
        return (psi * np.array([a2, 3 * a1 * a1 - a1, s2, (6 * a1 - 1) * s1])).ravel()

    for j in range(3):
        slope = np.sqrt(h**2 - um**2 * (1 - 2 * um))
        y0 = np.array([um + np.zeros(len(h)), slope, np.zeros(len(h)), h / slope])
        end = solve_ivp(
            rays, (0, 1), y0.ravel(), method="DOP853", rtol=1.0e-12, atol=1.0e-17
        )
        assert end.success
        a1, a2, s1, s2 = end.y[:, -1].reshape(4, -1)
        if j < 2:
            h -= (a1 - u) / s1
    assert max(abs(a1 - u)) < 1.0e-14
    # Energy measured at the emitter relative to a stationary receiver.
    zeta = np.sqrt(1 - 2 * um) * (
        energy / (1 - 2 * u)
        - dr * (a2 / h) / (1 - 2 * u)
        + m / h * dphi * dlos / np.sin(psi)
    )
    shift_error = np.max(abs((zeta - 1) * c - dop - extra))
    angle_error = np.max(
        abs(
            np.linalg.norm(model_xy, axis=0)
            - np.arcsin(um / h * np.sqrt(1 - 2 * um)) * (180 * 3600 * 1000 / pi)
        )
    )
    print("photon check", angle_error, shift_error)
    assert shift_error < 0.07 and angle_error < 0.001


check_geodesic(reference[0], reference[-1])
```

## The nine late spectra

Partition the forecast covariance into blocks $A,B^{\mathsf T},B,F$.
Conditioning on the first ten residuals moves the last nine predictions by
$BA^{-1}r_{\mathrm{early}}$ and changes their covariance to
$F-BA^{-1}B^{\mathsf T}$. Compare the result with refitting the orbit. The
division at July was chosen after viewing the data.

```python
def run_check(b):
    q, p, log, mean, sigma, offset, W = forecast(b)
    r = rv[late] - mean
    m = t[late] < 58300
    A, B, F = W[np.ix_(m, m)], W[np.ix_(~m, m)], W[np.ix_(~m, ~m)]
    shift = B @ np.linalg.solve(A, r[m])
    cov = F - B @ np.linalg.solve(A, B.T)
    rng = np.random.default_rng(58257)
    print("late offsets", np.round(r[~m], 1), "shift", np.round(shift, 1))
    for key, v, Q in [
        ("before", r[m], A),
        ("late", r[~m], F),
        ("conditional", r[~m] - shift, cov),
    ]:
        u = np.linalg.solve(Q, v)
        w = np.linalg.solve(Q, np.ones(len(v)))
        Z = u.sum() / np.sqrt(w.sum())
        samples = np.linalg.cholesky(Q) @ rng.standard_normal((len(v), 100000))
        print(
            key,
            "chi2",
            v @ u,
            "n",
            len(v),
            "offset",
            u.sum() / w.sum(),
            "Z",
            Z,
            "all negative",
            np.mean(np.max(samples, axis=0) < 0.0),
        )
    refit = fit(keep=t < 58300, mix=0.72182469, length=10.935089)
    print("refit", np.round(rv[t >= 58300] - refit[2][t >= 58300], 2))
    allfit = fit(keep=t > 0, mix=0.72182469, length=10.935089)
    print("nonlinear", allfit[3] - refit[3])


run_check(reference)
```

## Simulated repeats

Generate Gaussian errors on the fitted pre-2018 orbit, with the correlation
parameters frozen. Draw the sky errors with correlations at the original
positions. Each refit evaluates the correlations at the simulated positions.
Keep measurement dates, marginal errors, instruments and training split the
same. These are conditional simulations. They cannot discover an omitted
instrument systematic.

```python
# Repeated prediction experiment in the fitted Gaussian noise model.
early = epochs < 58119
m, l = profile(ast_keep=early)
base = fit(keep=~late, ast_keep=early, mix=m, length=l)
full = fit(keep=t > 0, mix=m, length=l)
delta_obs = full[3] - base[3]
p = base[0]
positions = (
    track(p, epochs)[0].T + p[8:10] + (epochs[:, None] - 51544.5) / year * p[10:12]
)
R = (1 - m) * np.eye(len(C)) + m * np.exp(-cdist(C[:, :2], C[:, :2]) / l)
ch = np.linalg.cholesky(R)
rng = np.random.default_rng(190710731)
sim = []
for j in range(256):
    data = C.copy()
    data[:, :2] = positions + (ch @ rng.standard_normal((len(data), 2))) * C[:, 2:]
    measured = base[2] + err * rng.standard_normal(len(err))
    old = fit(data, ~late, 1.0, p, m, l, early, readings=measured)
    together = fit(data, t > 0, 1.0, p, m, l, readings=measured)
    sim.append([together[3] - old[3], old[5][2] * np.sqrt(108)])
    if (j + 1) % 64 == 0:
        print(
            "sim",
            j + 1,
            np.mean(sim, axis=0),
            np.std(sim, axis=0),
            sum(a >= delta_obs for a, b in sim),
        )
print("boot", delta_obs, np.percentile(sim, [5, 50, 95], axis=0))
```
