# Checking the neutron comparisons

> **[Traditional physics and experiments](../README.md)** · The neutron counts
> use a quantum transition and detector model.

[The two mirrors](../laboratory/two_neutron_mirrors.md) ·
[The fit](../laboratory/neutron_scans.md) ·
[The level bounds](../laboratory/ordered_levels.md)

Use Python 3.13 on Linux with NumPy 2.5.5 and SciPy 1.18.1. Place these four
files under `data/` in a clean working directory.

| File                             | Where to get it                                                                                                                                                               | SHA-256                                                            |
| -------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------ |
| `aw16sweep4.pdf`                 | [Micko et al. source](https://arxiv.org/src/2301.08583), `pictures/`                                                                                                          | `b1d34c4fabc59bcdc791c83333c69d34ede888a932a1fb38b30cecc6b36eb556` |
| `combinedfsweepsmallpoints2.pdf` | [Same archive](https://arxiv.org/src/2301.08583), `pictures/`                                                                                                                 | `b32f1d78501b98e9d83e2f0f84a45872945f5a8596daf680336e465f0cb3ec59` |
| `micko-direct.pdf`               | [TU Wien](https://repositum.tuwien.at/bitstream/20.500.12708/187335/1/Micko%20Jakob%20-%202023%20-%20qBounce%20Ramsey%20Spectroscopy%20Using%20Gravitationally%20Bound...pdf) | `c80c66e38c200d2aca09dddcad6864a952a79e9b02a1531b87b2697bd101ad87` |
| `lachaume-direct.pdf`            | [TU Wien](https://repositum.tuwien.at/bitstream/20.500.12708/228705/1/Lachaume%20Florian%20-%202026%20-%20Gravitational%20Ramsey%20spectroscopy%20applied%20to%20ultra...pdf) | `85a05d00cbb2259e5fafe7e08ae8d7efe449f3fa50d5d22db4f9904a1be71304` |

From that directory with a copy of this note, run

````sh
awk '/^```python$/ {inside=1; next} /^```$/ {inside=0} inside' neutron_scans.md |
  OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -u -
````

The first three blocks run in seconds. The full calculation uses six workers,
writes numerical grids in the working directory and takes considerably longer.
Use only the listed PDFs. The extraction depends on the object numbers, colors
and axis placements of those editions.

The
[Lean file](https://github.com/mkanat/axioms/blob/main/physics/gravity/notes/checks/OrderedLevels.lean)
can be checked independently from the repository root.

```sh
cd space/lean/ReasonSpace
lake env lean ../../../physics/gravity/notes/checks/OrderedLevels.lean
```

## Read the error bars and the profile

Use the two vertical segments of each error bar. The small circles in Figure 4.4
of Lachaume supply the profile points. The three scans use different coordinate
systems. The number `h` below is $h_*$ in the text.

```python
import numpy as np
import re
import zlib
from pathlib import Path
from scipy.special import ai_zeros
from scipy.optimize import least_squares
from scipy.stats import chi2
from numpy.polynomial.legendre import leggauss


def extract(name, xb, xs, yb, ys):
    pdf = Path("data/" + name + ".pdf").read_bytes()
    pic = zlib.decompress(pdf[re.search(rb"stream\r?\n", pdf).end() :]).decode("latin1")
    blocks = pic.split("0.368408 0.506775 0.709793 RG")[1].split(
        "0.880707 0.611038 0.142044 RG"
    )
    data = []
    for phase, block in enumerate(blocks):
        segments = re.findall(r"([\d.]+) ([\d.]+) m \1 ([\d.]+) l S", block)
        for (x, lo, y), (x1, y1, hi) in zip(segments[::2], segments[1::2], strict=True):
            assert (x, y) == (x1, y1)
            assert abs(float(lo) + float(hi) - 2 * float(y)) < 0.01
            data.append(
                [
                    xb + (float(x) - 23.375) * xs,
                    phase,
                    (yb - float(y)) / ys,
                    (float(lo) - float(hi)) / (2 * ys),
                ]
            )
    return np.array(data).T


f, phase, R, err = extract(
    "combinedfsweepsmallpoints2", 850, 150 / 295.230, 71.644, 3.1602
)
a, pamp, ramp, eamp = extract("aw16sweep4", 0, 1 / 88.8544, 72.308, 2.7818)
assert len(f) == 28 and len(a) == 16
g0 = 9.80492469
h = 2060.267004 * 192015.5702e-15 / (2 * np.pi)
ell = (h**2 / (2 * g0)) ** (1 / 3)
z = -ai_zeros(40)[0]
gaps = z[5:7] - z[:2]
nu = gaps * g0 * ell / (h * 2 * np.pi)
print("Airy", ell, nu, nu[0] / nu[1])
band = (f < 920).astype(int)
drive = np.choose(band, [2.5, 2.2])


def beam(number=64, v0=3.347, d=1.704, b=3.977, low=4.5, high=11):
    t, weights = leggauss(number)
    v = (high + low) / 2 + t * (high - low) / 2
    weights *= (v - v0) ** d * np.exp(-0.5 * ((v - v0) / b) ** 2)
    return v, weights / weights.sum()


def loss(freq, phase, drive, centers, mode, vw, offset=0):
    v, w = vw
    t = 0.152 / v
    T = 0.34 / v
    delta = (2 * np.pi * (freq - centers[mode]))[:, None]
    omega = (drive * 1e-3 / (ell * gaps[mode]))[:, None]
    strength = np.hypot(delta, omega)
    s = np.sin(strength * t / 2) / strength
    spin = (delta * T + (phase[:, None] * np.pi + offset)) / 2
    return (
        2
        * omega
        * s
        * (np.cos(strength * t / 2) * np.cos(spin) - delta * s * np.sin(spin))
    ) ** 2 @ w


def panorama():
    pdf = Path("data/micko-direct.pdf").read_bytes()
    pos = re.search(rb"\b2076 0 obj\b.*?stream\r?\n", pdf, re.S)
    chart = zlib.decompress(pdf[pos.end() :]).decode("latin1")
    data = []
    for phase, block in zip(
        (0.0, np.pi, 1.713, -1.428),
        re.split(r"[\d.]+ [\d.]+ [\d.]+ RG", chart)[2:6],
        strict=True,
    ):
        lines = re.findall(r"([\d.]+) ([\d.]+) m\s+\1 ([\d.]+) l\s+S", block)
        for (x, lo, y), (x1, y1, hi) in zip(lines[::2], lines[1::2], strict=True):
            assert x == x1 and abs(float(y) - float(y1)) < 0.02
            data.append(
                (
                    920 + (float(x) - 97.915237) * 110 / 438.61998,
                    phase,
                    ((float(y) + float(y1)) / 2 - 223.969) / 3.56995,
                    (float(hi) - float(lo)) / (2 * 3.56995),
                )
            )
    return np.array(data).T


f2, phase2, r2, e2 = panorama()

from scipy.interpolate import PchipInterpolator


def high_chart(number):
    pdf = Path("data/lachaume-direct.pdf").read_bytes()
    match = re.search(
        rb"\b" + str(number).encode() + rb" 0 obj\b.*?stream\r?\n", pdf, re.S
    )
    return zlib.decompress(pdf[match.end() :]).decode("latin1")


def projected():
    chart = high_chart(2230).split(".36 .5 .7 rg")[1].split(".36 .5 .7 RG")[0]
    xy = np.array(
        [
            (float(x) - 1.31, float(y))
            for x, y in re.findall(r"([\d.]+) ([\d.]+) m\s+", chart)
        ]
    )
    x, y = xy.T
    delta = (x - 401.742188) * 0.020 / (401.742188 - 228.301559)
    Q = 58.0 + (y - 414.195801) * 14.0 / (532.499939 - 414.195801)
    pr = PchipInterpolator(delta, Q)
    print(
        "profile",
        len(Q),
        delta.min(),
        delta.max(),
        Q.min(),
        delta[Q.argmin()],
        pr(0.0),
        pr(0.0) - Q.min(),
    )
    for diff in [1.0, 3.53]:
        print("profile bounds", diff, pr.solve(Q.min() + diff, extrapolate=False))
    return delta, Q


def high_data():
    lines = re.split(r"[\d.]+ [\d.]+ [\d.]+ RG", high_chart(2106))[3:5]
    points = []
    for phase, block in enumerate(lines):
        coords = re.findall(r"([\d.]+) ([\d.]+) m\s+\1 ([\d.]+) l\s+S", block)
        for (x, lo, y), (x1, y1, hi) in zip(coords[::2], coords[1::2], strict=True):
            assert x == x1 and abs(float(y) - float(y1)) < 0.02
            points.append(
                (
                    1100 + (float(x) - 205.480362) * 60 / (497.08786 - 205.480362),
                    phase,
                    ((float(y) + float(y1)) / 2 - 276.252045) / 31.765,
                    (float(hi) - float(lo)) / (2 * 31.765),
                )
            )
    return np.array(points).T


fh, ph, rh, eh = high_data()
delta, Qh = projected()

assert len(f2) == 50 and len(fh) == 28
assert np.allclose(nu, [972.33973, 865.81601], atol=0.00001, rtol=0)
```

## Fit the first two lines and compare phases

The first Boolean in the output indicates whether to include the amplitude scan.
A free fit reports the shift in hertz of each line. A scale fit gives the shift
of the stronger one.

```python
def fit(tie="free", vw=beam(), amps=False, drive=drive, offset=0.0, verbose=True):
    count = {"free": 2, "scale": 1, "fixed": 0}[tie]

    def residual(theta):
        base, c1, c2 = theta[:3]
        if tie == "free":
            centers = nu + theta[3:5]
        elif tie == "scale":
            centers = nu * (1 + theta[3] / nu[0])
        else:
            centers = nu
        c = np.choose(band, [c1, c2])
        L = loss(f, phase, drive, centers, band, vw, offset)
        r = (base - c * L - R) / err
        if amps:
            L2 = loss(
                np.full_like(a, 972.345),
                pamp,
                a,
                centers,
                np.zeros_like(a, int),
                vw,
                offset,
            )
            r = np.r_[r, (base - c1 * L2 - ramp) / eamp]
        return r

    fit = least_squares(residual, [17, 9, 3] + count * [0.0])
    x = fit.x
    cov = np.linalg.inv(fit.jac.T @ fit.jac)
    Q = 2 * fit.cost
    if verbose:
        print(
            tie,
            amps,
            "Q",
            round(Q, 3),
            len(fit.fun) - len(x),
            "p",
            round(chi2.sf(Q, len(fit.fun) - len(x)), 5),
            x.round(5),
            np.sqrt(np.diag(cov)).round(5),
        )
    if tie == "free":
        k = nu[1] / nu[0]
        c = np.array([-k, 1])
        if verbose:
            print("split", c @ x[-2:], np.sqrt(c @ cov[-2:, -2:] @ c))
    return x, cov, Q, fit.fun


for amps in [False, True]:
    for tie in ["free", "scale", "fixed"]:
        fit(tie, amps=amps)

for b in [
    beam(128),
    beam(64, 2.79, 2.0, 4.131),
    beam(64, low=5, high=10.5),
    beam(1, low=7.5, high=8.5),
]:
    fit(vw=b)
for alpha in [0.96, 1.04]:
    fit(drive=alpha * drive)
for deg in [-1, 1]:
    fit(offset=np.deg2rad(deg))


def differences(freq, phase, y, e):
    out = []
    for value in np.unique(freq):
        ids = [np.flatnonzero((freq == value) & (phase == p)) for p in [0, 1]]
        if not all(len(t) == 1 for t in ids):
            continue
        i, j = ids[0][0], ids[1][0]
        out.append([value, y[j] - y[i], np.hypot(e[j], e[i])])
    a, b, c = np.array(out).T
    q = np.sum((b / c) ** 2)
    print("pairs", len(a), q, chi2.sf(q, len(a)), np.max(abs(b / c)))
    return a, b, c


fx, dy, de = differences(f, phase, R, err)
differences(a, pamp, ramp, eamp)
differences(f2, phase2 / np.pi, r2, e2)
differences(fh, ph, rh, eh)


def held(phase_train):
    train = phase == phase_train

    def residual(x):
        return (
            x[0]
            - np.choose(band, x[1:3])
            * loss(f, phase, drive, nu + x[3] * nu / nu[0], band, beam())
            - R
        ) / err

    pred = least_squares(lambda x: residual(x)[train], [16.5, 9.0, 3.0, 0.4])
    print(
        "trained",
        phase_train,
        pred.x,
        np.sqrt(np.diag(np.linalg.inv(pred.jac.T @ pred.jac))),
        "test sum",
        sum(residual(pred.x)[~train] ** 2),
    )


held(0.0)
held(1.0)
```

## Check the bounds for the undriven system

The grid is a numerical illustration of the ordering. The argument for every
height and level is in the [proof](../laboratory/ordered_levels.md).

```python
def remainder(i, lower, upper):
    a = z[i - 1]
    var = 4 * a * a * max(abs(lower), abs(upper)) ** 2 / 45
    rayhi = a * (1 + 2 * upper / 3)
    raylo = a * (1 + 2 * lower / 3)
    distup = z[i] * (1 + lower) ** (2 / 3) - rayhi
    distdown = raylo - z[i - 2] * (1 + upper) ** (2 / 3) if i > 1 else np.inf
    assert min(distup, distdown) > 0
    F = g0 * ell / (2 * np.pi * h)
    return F * var / distup, F * var / distdown


def lower_shift(i, j, L, c, sgn):
    # c fractional slope of the reference increment.
    ref = 1 + c
    base = (z[j - 1] - z[i - 1]) * g0 * ell / (2 * np.pi * h)
    low = (min(0, sgn * L) - c) / ref
    high = (max(0, sgn * L) - c) / ref
    linear = base * (ref ** (2 / 3) * (1 - 2 * c / (3 * ref)) - 1)
    if sgn > 0:
        return linear - ref ** (2 / 3) * (
            remainder(j, low, high)[0] + remainder(i, low, high)[1]
        )
    return linear + ref ** (2 / 3) * (
        remainder(j, low, high)[1] + remainder(i, low, high)[0]
    )


for L in [0.005, 0.01, 0.02, 0.05]:
    print(
        "bounded",
        L,
        lower_shift(1, 7, L, 0.5 * L, 1),
        lower_shift(1, 6, L, -0.5 * L, -1),
    )

from scipy.special import airy

x = np.linspace(0.05, 35.0, 2000)
arg = x[:, None] - z[:20]
A, B, *_ = airy(arg)
tail = (B * B - arg * A * A) / airy(-z[:20])[1] ** 2
print("smallest adjacent increment on grid", np.diff(tail, axis=1).min())
assert (np.diff(tail, axis=1) > 0.0).all()
assert lower_shift(1, 7, 0.01, 0.005, 1) > -0.033
assert lower_shift(1, 6, 0.01, -0.005, -1) < 0.030
```

## Propagate the states

Frequencies are in hertz, drive speeds in millimetres per second, additional
accelerations in metres per second squared, slopes in radians and curvatures in
inverse metres. The `mono` switch suppresses the entrance and exit changes of
frame for the deliberately incomplete curvature estimate. The matrix entry
indexed by final state and initial state is a probability after averaging over
speed and drive phase.

```python
from numpy.polynomial.chebyshev import chebgauss
from scipy.linalg import eigh


def slide(roots, x):
    """Signed shift in units of ell. The slope of each normalized mode at zero is +1."""
    den = roots[:, None] - roots[None, :] + abs(x)
    y = airy(abs(x) - roots)[0] / airy(-roots)[1]
    with np.errstate(divide="ignore", invalid="ignore"):
        S = y / den
    S[np.abs(den) < 1e-8] = np.broadcast_to(
        airy(-roots)[1][:, None] / airy(-roots)[1], S.shape
    )[np.abs(den) < 1e-8]
    return S.T if x < 0 else S


def sliding(z, shift):
    x = np.abs(shift[:, None])
    den = z[None, :, None] - z[None, None, :] + x[:, :, None]
    y = airy(x - z)[0] / airy(-z)[1]
    assert (x < np.min(np.diff(z))).all()
    np.copyto(den, 1.0, where=abs(den) < 1e-13)
    S = y[:, None, :] / den
    S[abs(shift) < 1.0e-12] = np.eye(len(z))
    return np.where((shift < 0)[:, None, None], S.transpose(0, 2, 1), S)


def height_matrix(roots, L):
    D = roots[:, None] - roots[None, :]
    np.fill_diagonal(D, np.inf)
    Y = -2 * L / D**2
    np.fill_diagonal(Y, (2.0 / 3) * L * roots)
    return Y


def pulse_spectrum(freq, amplitude, roots, L, K, levels, extra):
    N = len(roots)
    ks = np.arange(-K, K + 1)
    D = roots[:, None] - roots[None, :]
    np.fill_diagonal(D, np.inf)
    D = amplitude / (2 * L * D)
    # Rotate harmonic k by i**k to make the extended matrix real symmetric.
    H = np.diag((levels + 2 * np.pi * freq * ks[:, None]).ravel())
    for j in range(len(ks)):
        m = j * N
        H[m : m + N, m : m + N] += extra
        if j:
            H[m : m + N, m - N : m] = D
            H[m - N : m, m : m + N] = D.T
    return eigh(H, driver="evd")


def sample(a, q, order):
    if np.ptp(a) == 0:
        return [q(a[0])], np.ones((len(a), 1))
    nodes = chebgauss(order)[0]
    center = (a.min() + a.max()) / 2
    side = np.ptp(a) / 2
    coeff = np.ones((len(a), order))
    for j in range(order):
        for i in range(order):
            if i != j:
                coeff[:, j] *= ((a - center) / side - nodes[i]) / (nodes[j] - nodes[i])
    return [q(center + side * u) for u in nodes], coeff


def curved(
    freq,
    amp,
    N=20,
    K=4,
    nphi=12,
    vw=beam(128),
    steps=True,
    rot=0.0,
    inputs=3,
    interfaces=(0.0, 0.0, 0.0, 0.0),
    curve=(0.0, 0.0, 0.0),
    tilt=(0.0, 0.0, 0.0),
    static=0.0,
    rotation=False,
    order=6,
    mono=False,
    offsets=(),
):
    v, w = vw
    roots = -ai_zeros(N)[0]
    levels = g0 * ell / h * roots
    for level, offset in offsets:
        levels[level - 1] += 2 * np.pi * offset
    Y = height_matrix(roots, ell) / h
    eig, vec = eigh(Y)
    omega = 2 * np.pi * freq
    amplitude = amp * 0.001
    ks = np.arange(-K, K + 1)

    # u is the vertical speed due to the local slope.
    def boost(u):
        return (vec * np.exp(1j * u[:, None, None] * eig)) @ vec.T

    acc = static + np.zeros_like(v)
    if rotation:
        acc += (
            2
            * (2 * np.pi / 86400)
            * np.sin(np.deg2rad(45 + 1 / 6))
            * np.sin(np.deg2rad(17.62))
            * v
        )

    def spec(kappa):
        return sample(
            acc + kappa * v * v,
            lambda dt: pulse_spectrum(freq, amplitude, roots, ell, K, levels, Y * dt),
            order,
        )

    p1 = spec(curve[0])
    p2 = p1 if curve[0] == curve[2] else spec(curve[2])
    positions = np.arange(nphi) * (2 * np.pi / nphi)
    a = amplitude / (omega * ell) if steps else 0.0
    dz = np.asarray(interfaces) / ell
    total = np.zeros((2, inputs, inputs))
    for start in range(0, len(v), 16):
        b = slice(start, start + 16)
        tau = 0.152 / v[b]
        T = 0.34 / v[b]
        phase = positions + tau[:, None] * omega

        def slopes(j):
            delta = curve[j] * (0.17 if j == 1 else 0.076)
            return (tilt[j] - delta) * v[b], (tilt[j] + delta) * v[b]

        # Recombine the Fourier components at the actual exit phase.
        def evaluate(j, p):
            spectra, coeff = p
            A = 0
            for ind, (d, V) in enumerate(spectra):
                F = (V[None, :, :] * np.exp(-1j * tau[:, None] * d)[:, None, :]) @ V[
                    K * N : (K + 1) * N
                ].T
                A = A + F * coeff[b, ind, None, None]
            left, right = slopes(j)
            if mono:
                left *= 0
                right *= 0
            A = (
                boost(right)[:, None]
                @ A.reshape(len(tau), len(ks), N, N)
                @ boost(-left)[:, None]
            )
            F = A.reshape(len(tau), len(ks), N * N)

            def U(x):
                return (np.exp(1j * (x + np.pi / 2)[:, :, None] * ks) @ F).reshape(
                    len(tau) * nphi, N, N
                )

            return U

        U = evaluate(0, p1)
        start0 = sliding(roots, a * np.sin(positions) + dz[0])[:, :, :inputs]
        exit0 = sliding(roots, -a * np.sin(phase.ravel()) + dz[1])
        mid = exit0 @ (U(phase) @ np.tile(start0, (len(tau), 1, 1)))
        # The free plate has two changes of frame even for a level chord.
        left, right = slopes(1)
        if mono:
            left *= 0
            right *= 0
        d, V = np.linalg.eigh(
            np.diag(levels) + (acc[b] + curve[1] * v[b] ** 2)[:, None, None] * Y
        )
        gap = (
            boost(right)
            @ ((V * np.exp(-1j * T[:, None] * d)[:, None, :]) @ V.transpose(0, 2, 1))
            @ boost(-left)
        )
        mid = (gap[:, None] @ mid.reshape(len(tau), nphi, N, inputs)).reshape(
            -1, N, inputs
        )
        if p1 is not p2 or tilt[0] != tilt[2]:
            U = evaluate(2, p2)
        for i in range(2):
            begin = phase + omega * T[:, None] + i * np.pi + rot
            end = begin + tau[:, None] * omega
            into = sliding(roots, a * np.sin(begin.ravel()) + dz[2])
            out = sliding(roots, -a * np.sin(end.ravel()) + dz[3])[:, :inputs, :]
            result = (out @ U(end)) @ (into @ mid)
            p = (abs(result) ** 2).reshape(len(tau), nphi, inputs, inputs).mean(axis=1)
            total[i] += np.einsum("b,bij->ij", w[b], p)
    return total
```

## Check against direct integration and change the mirror shapes

For the two points at offsets of 4.1 Hz on either side, project the change in
the left-minus-right probabilities onto the response to a small acceleration
change. This gives a local equivalent shift. The full fits below use the entire
transmission pattern.

```python
from scipy.integrate import solve_ivp


def direct(freq, amp, v=8.0, ph=6, N=12, steps=True):
    kz = z[:N]
    levels = g0 * ell / h * kz
    omega = 2 * np.pi * freq
    av = amp * 0.001
    F = av / (ell * omega) if steps else 0.0
    tau = 0.152 / v
    gap = 0.34 / v
    D = kz[:, None] - kz[None, :]
    np.fill_diagonal(D, np.inf)
    D = av / (ell * D)

    def push(angle, Y):
        Y = slide(kz, F * np.sin(angle)) @ Y
        O = -1j * np.diag(levels)

        def step(t, v):
            return ((O + np.cos(angle + omega * t) * D) @ v.reshape(N, 3)).ravel()

        moved = solve_ivp(
            step,
            (0, tau),
            Y.astype(complex).ravel(),
            method="DOP853",
            rtol=2e-11,
            atol=2e-13,
        ).y[:, -1]
        return slide(kz, -F * np.sin(angle + omega * tau)) @ moved.reshape(N, 3)

    result = np.zeros((2, 3, 3))
    for theta in np.arange(ph) * 2 * np.pi / ph:
        middle = np.exp(-1j * levels * gap)[:, None] * push(theta, np.eye(N, 3))
        for phase in range(2):
            result[phase] += (
                abs(push(theta + (tau + gap) * omega + phase * np.pi, middle)[:3]) ** 2
                / ph
            )
    return result


vtest = (np.array([8.0]), np.array([1.0]))
num = direct(nu[0] + 4.1, 2.5)
for K in (2, 4, 6, 8):
    pred = curved(nu[0] + 4.1, 2.5, N=12, K=K, nphi=6, vw=vtest)
    print("ODE discrepancy", K, abs(num - pred).max())

assert abs(num - pred).max() < 1.0e-8
shape = dict(N=20, K=4, vw=beam(192), nphi=10)


def asym(options):
    q = np.array([curved(nu[0] + x, 2.5, **shape, **options) for x in [-4.1, 4.1]])
    return q[0, :, 0, 0] - q[1, :, 0, 0]


ref = asym({})
resp = (asym(dict(static=0.005)) - asym(dict(static=-0.005))) / 0.01
print("baseline", ref, "scale", resp)
k = 0.0001
for cfg in [
    dict(curve=(0, k, 0), mono=True),
    dict(curve=(0, k, 0)),
    dict(curve=(k, 0, k)),
    dict(curve=(k, k, k)),
    dict(curve=(k, k, k), tilt=(-0.246 * k, 0, 0.246 * k)),
    dict(tilt=(0, 0.00001, 0)),
    dict(rotation=True),
]:
    odd = asym(cfg)
    print(
        cfg,
        odd,
        "equivalent g",
        np.dot(resp, odd - ref) / np.dot(resp, resp),
        flush=True,
    )
```

## Calculate the grids

The two intermediate phases in the second 2021 scan are treated as 1.713 and
$1.713+\pi$ modulo $2\pi$. The figure labels the latter as $-1.428$. The two
angles differ from an exact reversal by less than 0.001 radian. The rotation
correction uses the measured westward beam component and the laboratory day
rounded to 86,400 s.

```python
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context


def curve_one(args):
    freq, amp, b, extra, tilt, n, k, r, l, include_rotation, second = args
    options = dict(
        vw=beam(l, high=14 if second else 11),
        N=n,
        K=k,
        nphi=r,
        order=2,
        static=extra,
        rotation=include_rotation,
        tilt=(-tilt / 2, 0, tilt / 2),
    )
    return curved(freq, amp, rot=1.713 if b else 0.0, **options)


def all_points(second):
    if second:
        samples = np.column_stack((phase2 % np.pi != 0, f2))
        unique, inv = np.unique(samples, axis=0, return_inverse=True)
        p = np.isin(phase2, [np.pi, -1.428]).astype(int)
        fr = unique[:, 1]
        return fr, np.ones_like(fr) * 3.6, inv, p, unique[:, 0].astype(bool)
    fr, i, inv = np.unique(f, return_index=True, return_inverse=True)
    return fr, drive[i], inv, phase.astype(int), np.zeros_like(fr, dtype=bool)


def sparse_models(
    n=18,
    k=4,
    r=10,
    l=160,
    include_rotation=True,
    workers=5,
    controls=(0, 0.006, 0.012, 0.018),
    angles=(0, 30, 60, 90),
):

    with ProcessPoolExecutor(workers, mp_context=get_context("fork")) as pool:
        for second in (False, True):
            fr, avg, inv, p, idx = all_points(second)
            base = [(u, 0) for u in controls] + [(0, t * 1.0e-6) for t in angles[1:]]
            scales = [1.0] if not second else [0.72, 0.86, 1.0, 1.14]
            tasks = [
                (freq, amp * factor, b, dx, t, n, k, r, l, include_rotation, second)
                for factor in scales
                for dx, t in base
                for freq, amp, b in zip(fr, avg, idx)
            ]
            results = np.array(list(pool.map(curve_one, tasks))).reshape(
                len(scales), len(base), len(fr), 2, 3, 3
            )
            mat = results[:, :, inv, p]
            np.savez(
                f"sweep{n}-{int(second)}.npz",
                mat=mat,
                controls=controls,
                angles=angles,
                scales=scales,
            )
            print(n, second, len(tasks), mat.shape, flush=True)


def high_one(task):
    freq, shift, n, k, r, l, steps, lo, hi = task
    return curved(
        freq,
        3.6,
        static=shift + 9.80491647 - g0,
        N=n,
        K=k,
        vw=beam(l, 2.5, 2.0, 4.420, lo, hi),
        nphi=r,
        steps=steps,
    )


def high_grid(n, k, r, l, steps=True, lo=4.5, hi=14.0, workers=3):

    shifts = np.arange(-0.032, 0.0161, 0.004)
    unique, inv = np.unique(fh, return_inverse=True)
    tasks = [
        (freq, shift, n, k, r, l, steps, lo, hi) for shift in shifts for freq in unique
    ]
    with ProcessPoolExecutor(workers, mp_context=get_context("fork")) as pool:
        ans = np.array(list(pool.map(high_one, tasks))).reshape(
            len(shifts), len(unique), 2, 3, 3
        )
    mat = ans[:, inv, ph.astype(int)]
    np.savez(f"high{n}-{int(steps)}-{lo}-{hi}.npz", shifts=shifts, mat=mat)
    print(n, k, r, l, steps, lo, hi, flush=True)


def tilt_one(task):
    freq, delta, n, k, r, l = task
    return curved(
        freq,
        3.6,
        static=9.80491647 - g0,
        N=n,
        K=k,
        vw=beam(l, 2.5, 2.0, 4.42, 4.5, 14),
        nphi=r,
        rotation=True,
        order=2,
        tilt=(-delta / 2, 0, delta / 2),
    )


def high_angle(n, k, r, l, workers=4):

    angles = np.arange(-180.0, 90.1, 30.0)
    uniq, inv = np.unique(fh, return_inverse=True)
    tasks = [(freq, t * 1e-6, n, k, r, l) for t in angles for freq in uniq]
    with ProcessPoolExecutor(workers, mp_context=get_context("fork")) as pool:
        arr = np.array(list(pool.map(tilt_one, tasks))).reshape(
            len(angles), len(uniq), 2, 3, 3
        )
    np.savez(f"htilt{n}.npz", shifts=angles, mat=arr[:, inv, ph.astype(int)])


def pair_line(task):
    freq, d7, d9, n, k, r, l, upper = task
    return curved(
        freq,
        3.6,
        static=9.80491647 - g0,
        N=n,
        K=k,
        vw=beam(l, 2.5, 2.0, 4.42, 4.5, upper),
        nphi=r,
        offsets=((7, d7), (9, d9)),
    )


def pair_grid(n, k, r, l, upper=14.0, workers=4):

    s7 = np.linspace(-2.4, 0.8, 5)
    s9 = np.arange(-2.4, 3.61, 1.2)
    uniq, inv = np.unique(fh, return_inverse=True)
    tasks = [
        (freq, d7, d9, n, k, r, l, upper) for d7 in s7 for d9 in s9 for freq in uniq
    ]
    with ProcessPoolExecutor(workers, mp_context=get_context("fork")) as pool:
        results = np.array(list(pool.map(pair_line, tasks))).reshape(
            len(s7), len(s9), len(uniq), 2, 3, 3
        )
    mat = results[:, :, inv, ph.astype(int)]
    np.savez(f"split{n}-{int(upper)}.npz", s7=s7, s9=s9, mat=mat)
    print(n, k, r, l, upper, flush=True)
```

## Compare the hypotheses

In the 2021 output the flags specify a tilt fit, the second run, and withholding
the intermediate phases. The numbers give the shift, its local error, the fit
cost, the drive factor and the withheld cost. `Q0` and `Q1` use zero and the
first scan's preferred shift. The 2024 acceleration output gives the two rate
contributions, shift and error in millimetres per second squared, cost and
increases at 0 and +9. The independent upper-level fit prints level 9 first,
then level 7, in hertz.

```python
from scipy.interpolate import CubicSpline


def single_grid(
    n,
    second,
    angle=False,
    value=None,
    fixscale=False,
    holdphase=False,
    allow3=False,
    pred=False,
):
    grid = np.load(f"sweep{n}-{int(second)}.npz")
    par = grid["angles"] if angle else grid["controls"]
    scal = grid["scales"]
    ix = [0, 4, 5, 6] if angle else [0, 1, 2, 3]
    fn = CubicSpline(par, grid["mat"][:, ix], axis=1)
    y, e = (r2, e2) if second else (R, err)
    mask = np.ones_like(y, dtype=bool)
    if holdphase and second:
        mask = phase2 % np.pi == 0

    def residual(theta, unmasked=False):
        shift, s, base, u, v, b3 = theta
        mat = fn(shift)
        P = CubicSpline(scal, mat, axis=0)(s) if second else mat[0]
        lit = np.sqrt([u, v, b3])
        model = base + np.einsum("i,j,bij->b", lit, lit, P - np.eye(3))
        r = (model - y) / e
        return r if unmasked else r[mask]

    x0 = np.array(
        [
            par[-1] / 2 if value is None else value,
            0.875 if second else 1.0,
            27 if second else 17,
            19 if second else 10,
            7 if second else 3,
            0.08 if second else 0.62,
        ],
        float,
    )
    if fixscale:
        x0[1] = 1.0
    low = np.array([min(par), min(scal), 1.0, 0.01, 0.01, 0.0000001])
    high = np.array([max(par), max(scal), 50, 50, 50, 20])
    free = np.array([value is None, second and not fixscale, True, True, True, allow3])

    def vector(p):
        y = x0.copy()
        y[free] = p
        return y

    run = least_squares(
        lambda p: residual(vector(p)), x0[free], bounds=(low[free], high[free])
    )
    parfit = vector(run.x)
    cov = np.linalg.inv(run.jac.T @ run.jac)
    if pred:
        return parfit, cov, residual(parfit, True)

    return (
        parfit[0],
        np.sqrt(cov[0, 0]) if free[0] else 0.0,
        2 * run.cost,
        parfit[1],
        np.sum(residual(parfit, True)[~mask] ** 2),
    )


def shows(n):
    for angle in (False, True):
        for second in (False, True):
            if not Path(f"sweep{n}-{int(second)}.npz").exists():
                continue
            for h in [False, True] if second else [False]:
                fit = single_grid(n, second, angle, holdphase=h)
                q = single_grid(n, second, angle, 0.0, holdphase=h)[2]
                x = single_grid(n, False, angle)[0]
                cp = single_grid(n, second, angle, x, holdphase=h)[2]
                print(
                    n,
                    angle,
                    second,
                    h,
                    np.round(fit, 6),
                    "Q0",
                    round(q, 2),
                    "Q1",
                    round(cp, 2),
                )


def high_fit(grid, background=0, static=None, details=False):
    arr = np.load(grid)
    shifts = arr["shifts"]
    vals = CubicSpline(shifts, arr["mat"][:, :, :2, :2])

    def residual(theta):
        lit = np.sqrt(theta[:2])
        if static is not None:
            M = vals(static)
        else:
            M = vals(theta[2])

        y = background + np.einsum("i,j,bij->b", lit, lit, M)
        return (y - rh) / eh

    n = 0 if static is not None else 1
    fit = least_squares(
        residual,
        [4.7, 2.7] + [(-90.0 if shifts.min() < -1 else -0.014)] * n,
        bounds=([0.01, 0.01] + [shifts.min()] * n, [20, 20] + [shifts.max()] * n),
    )
    cov = np.linalg.inv(fit.jac.T @ fit.jac)
    if details:
        print(fit.x, np.sqrt(np.diag(cov)), fit.fun.round(2))
    return fit.x, cov, fit.fun @ fit.fun


def splitfit(path, fixed=None, bg=0.0, universal=False):
    grid = np.load(path)
    u = grid["s7"]
    v = grid["s9"]
    first = CubicSpline(u, grid["mat"][:, :, :, :2, :2])
    ratio = (z[8] - z[1]) / (z[6] - z[0])

    def model(theta):
        weights = np.sqrt(theta[:2])
        o7 = fixed if fixed is not None else theta[-1]
        o9 = ratio * o7 if universal else theta[2]
        mat = CubicSpline(v, first(o7))(o9)
        return np.einsum("i,j,bij->b", weights, weights, mat) + bg

    def residual(theta):
        return (model(theta) - rh) / eh

    p = [4.75, 2.73]
    lo = [0.001, 0.001]
    hi = [20, 20]
    if not universal:
        p.append(0.5)
        lo.append(min(v))
        hi.append(max(v))
    if fixed is None:
        p.append(-1.14)
        lo.append(min(u))
        hi.append(max(u))
    r = least_squares(residual, p, bounds=(lo, hi))
    return r.x, np.sqrt(np.diag(np.linalg.inv(r.jac.T @ r.jac))), 2 * r.cost


def report(path):
    x, s, Q = splitfit(path)
    print(
        path,
        "shifts",
        x[2:].round(4),
        s[2:].round(4),
        "Q",
        round(Q, 3),
        "fixed",
        np.round([splitfit(path, k)[2] - Q for k in [-0.033, 0.0, 0.46]], 2),
        "upper levels tied",
        np.round(
            [
                splitfit(path, universal=True)[0][-1],
                splitfit(path, universal=True)[2] - Q,
            ],
            3,
        ),
        "BG",
        splitfit(path, bg=0.60)[0][2:].round(3),
    )


def high_results(n):
    for path in sorted(Path().glob(f"high{n}-*.npz")):
        x, C, Q = high_fit(path)
        print(
            path,
            np.round(
                [
                    *x[:2],
                    1.0e3 * x[2],
                    1.0e3 * np.sqrt(C[2, 2]),
                    Q,
                    high_fit(path, static=0)[2] - Q,
                    high_fit(path, static=0.009)[2] - Q,
                ],
                3,
            ),
            "background",
            round(1e3 * high_fit(path, background=0.6)[0][2], 3),
        )
    for path in sorted(Path().glob(f"split{n}-??.npz")):
        report(path)
    path = f"htilt{n}.npz"
    # Start from a negative tilt for the high-frequency scan.
    x, C, Q = high_fit(path)
    print(
        "tilt",
        n,
        x[2],
        np.sqrt(C[2, 2]),
        Q,
        high_fit(path, static=0)[2],
        high_fit(path, static=67.68)[2],
    )
```

## Run the comparisons and vary the calibration

```python
def check_2021():
    for n, k, r, l in [(18, 4, 10, 160), (24, 4, 12, 320), (32, 5, 14, 512)]:
        sparse_models(n, k, r, l, workers=6)
        shows(n)


def check_2024():
    for n, k, r, l in [(22, 4, 10, 160), (32, 5, 12, 384)]:
        for flag in [True, False]:
            high_grid(n, k, r, l, flag, workers=6)
        if n == 22:
            for bounds in [(4.0, 14.0), (4.5, 16.0), (4.5, 12.0)]:
                high_grid(n, k, r, l, True, *bounds, workers=6)
        for upper in (14.0, 12.0, 16.0) if n == 22 else (14.0,):
            pair_grid(n, k, r, 192 if n == 22 else l, upper, workers=6)
        high_angle(n, k, r, l, workers=6)
        high_results(n)


check_2021()
check_2024()


from scipy.optimize import minimize_scalar

for angle in (False, True):

    def total(x):
        return single_grid(32, False, angle, x)[2] + single_grid(32, True, angle, x)[2]

    fitjoint = minimize_scalar(
        total,
        bounds=(0, 90 if angle else 0.018),
        method="bounded",
        options=dict(xatol=1e-10),
    )
    print("joint", fitjoint.x, fitjoint.fun)
    if angle:
        for val in [0, 20, 4e-6 / 0.076 * 1e6, 70]:
            print(
                "tilt",
                val,
                total(val),
                [single_grid(32, t, True, val)[2] for t in (False, True)],
            )
for v, amp in [(8.0, 2.5), (9.0, 3.6 * 0.867), (6.0, 1.875), (10.0, 3.125)]:
    Om = amp * 1.0e-3 / (ell * gaps[0])
    Te = 0.34 / v + 2 * np.tan(Om * 0.152 / (2 * v)) / Om
    print(
        "tilt approximation",
        v,
        amp,
        Te,
        v * 0.00007 / Te,
        2 * nu[0] * v * 0.00007 / (3 * g0 * Te),
    )
for second in (False, True):
    for angle in (False, True):
        for fixed, three in [(False, False), (False, True), (True, False)]:
            if fixed and not second:
                continue
            v, c, rerr = single_grid(
                32, second, angle, fixscale=fixed, allow3=three, pred=True
            )
            print(
                "angle",
                angle,
                "2nd",
                second,
                "fix",
                fixed,
                "3rd",
                three,
                v.round(5),
                round(rerr @ rerr, 4),
                "bk",
                round(v[2] - sum(v[3:]), 4),
            )
```

## Check interpolation at the seven minima

Keep the fitted parameters fixed and evaluate the evolution separately at each
measured frequency. The final two columns give the interpolated and direct sums
of squared standardized residuals. At 32 levels the largest change is below
0.002. At 42 levels, also increasing the Fourier cutoff and the phase and
velocity sampling, it is below 0.27. This checks the calculated costs locally.
It cannot bound the errors from an inaccurate model of the apparatus.

```python
# Check the interpolation at the estimated minima, with denser velocity grids.
def recompute(task):
    second, freq, amp, b, n, k, r, l, which, value = task
    if second == 2:
        kw = {
            "N": n,
            "K": k,
            "nphi": r,
            "vw": beam(l, 2.5, 2.0, 4.420, 4.5, 14.0),
            "static": 9.80491647 - g0,
        }
        if which == "scale":
            kw["static"] += value
        if which == "pair":
            kw["offsets"] = ((7, value[0]), (9, value[1]))
        if which == "tilt":
            kw["rotation"] = True
            kw["order"] = 3
            kw["tilt"] = (-value / 2, 0, value / 2)
        return curved(freq, amp, **kw)
    return curved(
        freq,
        amp,
        N=n,
        K=k,
        nphi=r,
        vw=beam(l, high=14 if second else 11),
        order=3,
        rotation=True,
        rot=1.713 if b else 0.0,
        static=value if which == "scale" else 0.0,
        tilt=(-value / 2, 0, value / 2) if which == "tilt" else (0, 0, 0),
    )


def verify_minima(n, k, r, l):
    with ProcessPoolExecutor(4, mp_context=get_context("fork")) as pool:
        for second in range(3):
            if second == 2:
                fr, inv = np.unique(fh, return_inverse=True)
                idx = np.zeros_like(fr, dtype=bool)
                p = ph.astype(int)
                avg = np.ones_like(fr) * 3.6
                y, e = rh, eh
            else:
                fr, avg, inv, p, idx = all_points(second)
                y, e = (r2, e2) if second else (R, err)
            for which in (
                ["scale", "tilt", "pair"] if second == 2 else ["scale", "tilt"]
            ):
                if second == 2:
                    factor = 1.0
                    if which == "scale":
                        x, _, Q = high_fit("high32-1-4.5-14.0.npz")
                    elif which == "tilt":
                        x, _, Q = high_fit("htilt32.npz")
                    else:
                        x, _, Q = splitfit("split32-14.npz")
                    value = x[2] if which != "pair" else (x[3], x[2])
                    lit = np.sqrt([*x[:2], 0.0])
                    base = 0.0
                else:
                    x, _, res = single_grid(
                        32, bool(second), angle=which == "tilt", pred=True
                    )
                    Q = res @ res
                    value, factor = x[:2]
                    lit = np.sqrt(x[3:])
                    base = x[2] - np.sum(x[3:])
                if which == "tilt":
                    value *= 1e-6
                tasks = [
                    (second, freq, amp * factor, b, n, k, r, l, which, value)
                    for freq, amp, b in zip(fr, avg, idx)
                ]
                M = np.array(list(pool.map(recompute, tasks)))[inv, p]
                model = base + np.einsum("i,j,bij->b", lit, lit, M)
                cost = np.sum(((model - y) / e) ** 2)
                print(
                    "direct", n, second, which, round(Q, 4), round(cost, 4), flush=True
                )

if __name__ == "__main__":
    verify_minima(32, 5, 14, 512)
    verify_minima(42, 6, 16, 640)
```
