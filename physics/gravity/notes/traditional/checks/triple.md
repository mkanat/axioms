# Recomputing the pulse arrivals

> **[Traditional physics and experiments](../README.md)** · The calculation
> translates orbital motion into pulse arrival times.

[The experiment](../stars/three_falling_stars.md) ·
[Two frequencies](../stars/triple_frequencies.md) ·
[Data and references](../verification.md#binding-and-three-falling-stars)

The measurements, published residuals, parameters and chains come from
[Voisin et al.](https://doi.org/10.1051/0004-6361/202452100). Use the
[Nançay release](https://doi.org/10.5281/zenodo.13899771). This calculation
starts with arrivals referred to the solar system barycenter. It uses the
authors' astrometry, radio dispersion correction and selection of pulses. It
includes its own calculation of motion and arrival delays in the triple.

## Reproduction

Make a subdirectory `data`. Save
[Data](https://zenodo.org/records/13899771/files/Data.tar.bz2?download=1) as
`triData.tar.bz2` and
[Analysis](https://zenodo.org/records/13899771/files/Analysis.tar.bz2?download=1)
as `triAnal.tar.bz2` inside it. We read the specified records directly from the
archives. The second download is about 247 MB.

Use [three_bodies.cpp](../../checks/three_bodies.cpp) with the
[Markdown source of this page](https://raw.githubusercontent.com/mkanat/axioms/main/physics/gravity/notes/traditional/checks/triple.md).
We ran on x86-64 Linux with extended precision `long double`, Python 3.13, NumPy
2.5.5, SciPy 1.18.1 and pyerfa 2.0.1.5.

````sh
g++ -std=c++17 -O3 -fPIC -shared three_bodies.cpp -o bodies.so
awk '/^```python$/ {p=1; next} /^```$/ {p=0} p' triple.md |
  OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -
````

## Observations and initial conditions

The arrival errors in the clipped `.tim` file agree with the archived
uncertainties in row order. We check them before using the receiver frequencies
and observing dates. The fitted model called PL3GR is the power-law fit with
equal fall imposed. Only the final comparison with published uncertainty limits
uses the separate chains that allow unequal fall.

To reproduce the supplied initial values, load `parfile-PL3GR-max-bestfit` with
the 2024
[Nutimo](https://zenodo.org/records/13899771/files/nutimo.tar.bz2?download=1)
class `Parametres`. Call `Compute_state_vectors` as in `src/integrate.cpp` lines
170–194. Read `true_spinfreq`, `true_spinfreq1`, `f` and `f1` in days and the
returned states in the solar system axes. The Doppler factor in this file is
one. Each row below is $Gm/c^3$, three positions divided by $c$, and three
velocities divided by $c$. The conversion from solar mass units uses the
release's `GMsol`. The timing calculation therefore starts with **gravitational
lengths**, given as light travel times. These are fitted inputs. No absolute
strength is being predicted.

```python
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal as D, localcontext
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import ctypes
import tarfile
import erfa
import numpy as np
import scipy.linalg as la
from scipy.optimize import brentq

ld = np.longdouble
assert np.finfo(ld).nmant >= 63
day = ld(86400)


def records(name, digest, wanted):
    path = Path("data", name)
    with path.open("rb") as f:
        h = sha256()
        for block in iter(lambda: f.read(2**20), b""):
            h.update(block)
        assert h.hexdigest() == digest
    out = {}
    with tarfile.open(path, "r|bz2") as a:
        for member in a:
            if member.isfile() and member.name.endswith(wanted):
                out[Path(member.name).name] = a.extractfile(member).read()
    return out


raw = records(
    "triData.tar.bz2",
    "7d223daff5b1f8c1a36007ab97f02354dddf48b5838306818370d116119ce161",
    "_clipped.tim",
)
freq, obs, sig = np.loadtxt(
    BytesIO(next(iter(raw.values()))), usecols=(1, 2, 3), skiprows=1
).T
files = records(
    "triAnal.tar.bz2",
    "4739767d646d2e8f6d424241a467e35769b949ab1ae44a267b91ed857f24edb7",
    (
        "parfile-PL3GR-max-bestfit",
        "residuals-PL3GR-max-bestfit.npz",
        "MCMC-PL3SEP.npz",
        "MCMC-planetSEP.npz",
    ),
)
par = {
    s[0]: ld(s[1])
    for line in files["parfile-PL3GR-max-bestfit"].decode().splitlines()
    if len(s := line.split()) >= 2
    and s[0] != "tempo2parfile"
    and s[1][0] in "+-.0123456789"
}
rr = np.load(BytesIO(files["residuals-PL3GR-max-bestfit.npz"]))
T = rr["toas"].astype(ld) * day
err = rr["errs"]
res = rr["res"]
assert len(T) == 12474 and np.max(abs(sig - err)) < 1e-6
print("released chi squared", np.sum((res / err) ** 2))
for name in ("PL3", "planet"):
    d = np.load(BytesIO(files["MCMC-" + name + "SEP.npz"]))["SEP_D"] * 1e6
    print(
        name, len(d), np.quantile(d, [0.025, 0.5, 0.975]), np.quantile(abs(d), 0.95)
    )

# Rows give the pulsar, inner companion and outer companion at the epoch.
epoch = par["treference"]
ft0 = ld("31618370.5617341255656")
ft1 = ld("-1.71045488007868626775e-05")
f0 = ld("31618368.3947539317833")
f1 = ld("-1.75898144535646405077e-05")
ic = np.array(
    [
        [
            "7.08473034641648884262e-06",
            "-72.1892650610496855249",
            "-70.3524998053313073004",
            "70.4242198980120016616",
            "9.66978418621657386609e-05",
            "1.40857426144483774449e-05",
            "-2.02549458147986415469e-05",
        ],
        [
            "9.73260851396332973953e-07",
            "-79.4296490673448762343",
            "-59.6603220936469935722",
            "61.0843393957825737256",
            "-0.000535273048596193585356",
            "-0.000200235451233103047933",
            "0.000225118000310588531032",
        ],
        [
            "2.02047847758898679482e-06",
            "291.389995453751839777",
            "275.426601489523318556",
            "-276.364031661931442097",
            "-8.12272088169822231923e-05",
            "4.70619350757604798416e-05",
            "-3.74157402257862582485e-05",
        ],
    ],
    dtype=ld,
)
mu = np.ascontiguousarray(ic[:, 0])
y0 = np.r_[ic[:, 1:4].flatten(), ic[:, 4:].flatten(), ld(0)]
```

## Integrate the equations of motion

We use the first post-Newtonian equations of
[Voisin et al. (2020), Appendix A](https://arxiv.org/abs/2005.01388), with the
additional pair parameters in that paper set to zero. The C++ file implements
the equations using the sum of the lowest order accelerations inside the
correction. The last variable accumulates $U+v^2/2$ for the pulsar, where $U$ is
the positive sum of the two external mass lengths divided by their distances and
$v$ is in units of $c$. This is the change in a mechanism compared with the
reference rate.

Use eight Gauss points per interval. Integrate the interpolating polynomials to
get the weights. At each step iterate the equations for the rates at all eight
points until they agree, then advance the state with compensated summation. End
an interval at each observation. Shorten the maximum step from 8,000 to 5,200
seconds to check convergence.

Each number carries its derivative with respect to one trial change. The first
twelve trials change two relative position and velocity vectors, the next three
change the masses. Remove the common displacement and velocity of the center at
leading order. The coordinate scales of 10 light seconds and 0.001 in speed just
condition the columns. Only their span is used. The final five are changes to a
law, specified below.

```python
def matrix(s=8):
    with localcontext() as c:
        c.prec = 48
        nodes = []
        for g in np.polynomial.legendre.leggauss(s)[0]:
            x = D(float(g))
            for _ in range(4):
                a, b = D(1), x
                for j in range(2, s + 1):
                    a, b = b, ((2 * j - 1) * x * b - (j - 1) * a) / j
                x -= b * (1 - x * x) / (s * (a - x * b))
            nodes.append((1 + x) / 2)
        cols = []
        for i in range(s):
            p = [D(1)]
            for j, z in enumerate(nodes):
                if i != j:
                    p = [
                        (b - z * a) / (nodes[i] - z)
                        for a, b in zip(p + [0], [0] + p, strict=True)
                    ]
            cols.append(
                [
                    str(sum((v * t**k / k) for k, v in enumerate(p, 1)))
                    for t in nodes + [D(1)]
                ]
            )
        return np.ascontiguousarray(np.array(cols, dtype=np.longdouble).T)


ary = np.ctypeslib.ndpointer(ld, flags="C_CONTIGUOUS")
coef = matrix()
var = ctypes.CDLL("./bodies.so")
var.advance.argtypes = [
    ary,
    ary,
    ary,
    ctypes.c_int,
    ary,
    ary,
    ctypes.c_longdouble,
    ctypes.c_int,
    ctypes.c_longdouble,
]
var.advance.restype = ctypes.c_int


def parameter(key):
    p = np.zeros((3, 2), ld)
    p[:, 0] = mu
    yy = np.zeros((19, 2), ld)
    yy[:, 0] = y0
    mode = 0
    if key < 12:
        outer = key // 6
        vel = (key % 6) // 3
        k = key % 3
        factor = ld("0.001") if vel else ld(10)
        if outer:
            w = mu[2] / mu.sum()
            vec = np.array([w, w, w - 1])
        else:
            w = mu[1] / mu[:2].sum()
            vec = np.array([w, w - 1, 0])
        yy[9 * vel + k : 9 * vel + 9 : 3, 1] = factor * vec
    elif key < 15:
        i = key - 12
        p[i, 1] = mu[i]
        for off, col in ((0, 1), (9, 4)):
            a = ic[:, col : col + 3]
            avg = mu @ a / mu.sum()
            yy[off : off + 9, 1] = np.tile(-(a[i] - avg) * mu[i] / mu.sum(), 3)
    else:
        mode = key - 14
    return p, yy, mode


def response(key, limit, pivot):
    o = np.argsort(T)
    ts = np.ascontiguousarray(T[o], dtype=ld)
    y = np.empty((len(T), 19, 2), ld)
    p, yy, mode = parameter(key)
    ret = var.advance(p, yy, coef, len(ts), ts, y, limit, mode, pivot)
    if ret:
        raise ValueError(key, ret)
    return y[np.argsort(o)]
```

## From arrival to rotation number

Project on the two sky axes and the line of sight. Reconstruct the emission
position over the short light-travel correction using velocity, acceleration and
its derivative. Iterate the geometric and propagation delay five times. Include
transverse motion, changing path length, the two logarithmic propagation terms
and an aberration correction for aligned spin. We use ERFA's Earth position for
the orbital parallax term and neglect the offset of the observatory from the
center of Earth in that small term.

Subtract the accumulated change in the pulsar mechanism at emission, then count
turns using the spin and its derivative. The code also allows the published slow
variation in the received pulses. For the PL3 parameter file there are three
free phases and a **fourth term at fixed phase zero** in the released C++
routine. The comparison with and without it is below.

```python
mas = ld(np.pi) / (180 * 3600000)
yr = ld("365.25") * day
dt = T + (epoch - par["posepoch"]) * day
dist = par["distance"] * yr
motion = mas * np.array([par["right_ascension1"], par["declination1"]]) / yr
ra, de = par["right_ascension"], par["declination"]
c, s, cd, sd = np.cos(ra), np.sin(ra), np.cos(de), np.sin(de)
axes = np.array([[-s, c, 0], [-c * sd, -s * sd, cd], [c * cd, s * cd, sd]]).T
earth = (
    (erfa.epv00(2400000.5, np.asarray(T / day + epoch, float))[1]["p"] @ axes)[
        :, :2
    ]
    * ld(149597870700)
    / ld(299792458)
)


def comparison(Y, init=y0, masses=mu, parts=False):
    r = Y[:, :9].reshape(-1, 3, 3) @ axes
    v = Y[:, 9:18].reshape(-1, 3, 3) @ axes
    vec = r[:, 1:] - r[:, :1]
    dv = v[:, 1:] - v[:, :1]
    d = np.sqrt((vec**2).sum(2))
    non = masses[1:]
    az = (vec * (non / d**3)[:, :, None]).sum(1)
    rz = (vec * dv).sum(2)
    jerk = (dv * (non / d**3)[:, :, None]).sum(1) - (
        vec * (3 * non * rz / d**5)[:, :, None]
    ).sum(1)
    clock = (v[:, 0] ** 2).sum(1) / 2 + (non / d).sum(1)
    dclock = (v[:, 0] * az).sum(1) - (non * rz / d**3).sum(1)
    shk = (
        (motion**2).sum()
        * dt**2
        * dist
        / 2
        * (1 - dt * mas * par["distance1"] / yr)
    )
    L = (
        np.cross(init[:9].reshape(3, 3), init[9:18].reshape(3, 3)) * masses[:, None]
    ).sum(0) @ axes
    h = np.cross(L / np.sqrt(L @ L), [0, 0, 1])
    delay = r[:, 0, 2]
    for _ in range(5):
        u = delay[:, None]
        rp = r[:, 0] + u * (-v[:, 0] + u * (az / 2 - u * jerk / 6))
        sky = rp[:, :2]
        ve = v[:, 0] - az * u
        rr = vec - u[:, None, :] * dv
        sh = -2 * (np.log(np.sqrt((rr**2).sum(2)) + rr[:, :, 2]) * non).sum(1)
        ab = ve @ h / (h @ h) / (2 * np.pi * f0 / day)
        pm = (sky * motion).sum(1) * dt
        px = ((sky / 2 - earth) * sky).sum(1) / dist
        delay = rp[:, 2] + sh + pm + px + ab + shk
    age = Y[:, 18] - clock * delay + dclock * delay**2 / 2
    q = [None] + [par["quadrupole" + str(i)] for i in range(1, 9)]
    red = (
        sum(
            q[2] * j ** (-q[8]) * np.sin(j * q[1] * T / day + q[2 * j + 1])
            for j in (1, 2, 3)
        )
        * 1.0e-6
    )
    # The distributed PL3 timing routine includes one fixed phase.
    red += q[2] * 4 ** (-q[8]) * np.sin(4 * q[1] * T / day) * 1.0e-6
    tick = (T - delay - age - red) / day
    phase = tick * (ft0 + ft1 * tick / 2)
    if parts:
        return np.column_stack((rp[:, 2], age, sh, pm, px, ab, shk, red))
    return phase - phase[0]
```

For a timing derivative, pass a small imaginary component containing the
computed derivative through the remaining analytic operations and divide out its
scale. The archive's `res` array is withheld from the calculation of the
individual rotations. Compare the result with it afterwards.

```python
def columns(limit):
    pivot = np.sqrt(np.sum((ic[0, 1:4] - ic[1, 1:4]) ** 2))
    yy = response(0, limit, pivot)[:, :, 0]

    def evaluate(key, scale=pivot):
        p, initial, mode = parameter(key)
        y = response(key, limit, scale)
        # The imaginary component transports the linear response
        # through the arithmetic for the arrival and pulse phases.
        h = np.clongdouble("1e-24j")
        pert = yy + h * y[:, :, 1]
        d = comparison(pert, y0 + h * initial[:, 1], mu + h * p[:, 1])
        return np.array(d.imag / h.imag * 1e6 * day / ft0, float)

    with ThreadPoolExecutor(max_workers=6) as pool:
        jac = np.array(list(pool.map(evaluate, range(20)))).T
    return yy, jac, evaluate(16, 1)


Y, J, alt_pivot = columns(8000)
span = comparison(Y)
nturn = np.rint(span).astype(np.int64)
calc = np.array((span - nturn) * 1.0e6 * day / ft0, float)
calc -= np.average(calc, weights=err**-2)
parts = comparison(Y, parts=True)
print(
    "final count, max fraction from nearest integer",
    nturn[-1],
    max(abs(span - nturn)),
)
print("recomputed chi squared", np.sum((calc / err) ** 2))
```

## Recover the two timing signals

For this fit discard all but the integer labels from the integration. Solve the
quadratic spin law for an approximate emission coordinate. Use that coordinate
to fit two fundamental phases and a set of sines and cosines at their integer
combinations. Each fundamental is chosen to have zero cosine coefficient and
zero first-order drift in that coefficient. Leave the two coefficients at each
frequency of interest free. The second fit increases the number of columns from
171 to 232.

The script gives the sine and cosine coefficients in microseconds and their
statistical errors grouped by observing date. For the plot subtract all other
columns of the first fit, keep the sine and cosine at the frequency shown and
average the resulting values in sixteen bins of phase with inverse variance
weights. Plot the weighted mean phase in each bin. The bars use sums of weighted
residuals within each date and add the dates in quadrature. They omit
uncertainty in the subtracted components. The table uses the full simultaneous
regression.

```python
# Use only the integer labels after phase connection.
# Start the pulse ruler at the first barycentric arrival.
tau = T[0] + 2 * day * nturn / (f0 + np.sqrt(f0 * f0 + 2 * f1 * nturn))
dobs = np.array(T - tau, float)
tim = np.array((tau / day + epoch), float)
mid = tim.mean()
t = tim - mid
u = t / 1500
f = np.array([1 / par["period_i"], 1 / par["period_o"]], float)
angle = 2 * np.pi * f * (mid - np.array([par["tasc_p"], par["tasc_b"]], float))
angle %= 2 * np.pi


def expansion(f, angle, level=0):
    ph = angle[:, None] + 2 * np.pi * f[:, None] * t
    cols = []
    names = []

    def add(j, k, h):
        a = j * ph[0] + k * ph[1]
        for l in range(h + 1):
            for b, g in enumerate((np.sin(a), np.cos(a))):
                cols.append(g * u**l)
                names.append((j, k, l, b))

    for l in range(7 + level):
        cols.append(u**l)
        names.append((0, 0, l, 1))
    for k in range(1, 7 + level):
        add(0, k, min(7 - k, 3) + level)
    for j in range(1, 6 + level):
        for k in range(-4 - level, 5 + level):
            if k == 0:
                h = 4 if j < 3 else 1
            elif j == 1 and abs(k) <= 2:
                h = 1
            elif j == 2 and k == -1:
                h = 1
            else:
                h = 0
            add(j, k, h)
    return names, np.column_stack(cols)


def solve(f, angle, level, report=False):
    names, x = expansion(f, angle, level)
    xw = x / err[:, None]
    yw = dobs / err
    fit, r, rank, s = la.lstsq(xw, yw, lapack_driver="gelsd")
    assert rank == len(names)
    hh = (dobs - x @ fit) / err
    wres = hh

    def pair(j, k, l=0):
        i = names.index((j, k, l, 0))
        return fit[i : i + 2]

    newf = f.copy()
    newa = angle.copy()
    for z, (j, k) in enumerate([(1, 0), (0, 1)]):
        v, w = pair(j, k)
        dx, dy = pair(j, k, 1)
        newa[z] += np.arctan2(w, v)
        newf[z] += (v * dy - w * dx) / ((v * v + w * w) * 2 * np.pi * 1500)
    if report:
        print(
            "rms",
            np.mean(wres**2) ** 0.5 * 1e6,
            "columns",
            len(names),
            s[0] / s[-1],
            "periods",
            1 / newf,
            "zero phase",
            newa / (2 * np.pi) % 1,
        )
        # weighted regression, errors clustered by observing date
        p = np.linalg.pinv(xw, rcond=1e-11)
        day_groups = np.unique(np.floor(obs), return_inverse=True)[1]

        def errors(score):
            y = np.bincount(day_groups, weights=score * wres)
            return np.linalg.norm(y)

        for j, k in ((1, 0), (0, 1), (1, -2), (1, 2), (2, -1), (3, -2), (2, -3)):
            i = names.index((j, k, 0, 0))
            a, b = pair(j, k) * 1e6
            print(
                j,
                k,
                "%.5f %.5f +- %.4f %.4f"
                % (a, b, errors(p[i]) * 1.0e6, errors(p[i + 1]) * 1.0e6),
            )
    return newf, newa, pair, hh, fit, names, x


for _ in range(3):
    f, angle, *_ = solve(f, angle, 0)
f, angle, get, r, fit, names, xmat = solve(f, angle, 0, True)
solve(f, angle, 1, True)

diff = la.lstsq(xmat / err[:, None], calc / err)[0]
for j, k in ((1, -2), (2, -1), (3, -2)):
    i = names.index((j, k, 0, 0))
    print("remainder in us", j, k, diff[i : i + 2])


def compare(z, xi, xo, q):
    eta = q / (1 + q)
    lam = brentq(lambda w: w**3 - (1 - w) * (xo / xi * eta) ** 3 * z**2, 0, 1)
    ratio = np.cbrt((1 - lam) * z * z)
    fac = eta * xo * z * z

    def tones(k, F, G):
        w = k * (1 - z)
        X = fac * (F - 2 * G / w) / (1 - w * w)
        Y = -fac * G / w**2 - 2 * X / w
        return np.array([(X + Y) / 2, (X - Y) / 2])

    b = (2 * eta - 1) * ratio**2 / 8
    print("q, outer fraction, spacing ratio", q, lam, ratio)
    print("ns per ppm", 1e3 * tones(1, -1, 1)[0])
    print(
        "tidal pairs in us",
        1e6 * tones(2, 1.5 * ratio, -1.5 * ratio),
        1e6 * tones(1, -9 * b, 3 * b),
        1e6 * tones(3, -15 * b, 15 * b),
    )


compare(1.6293932 / 327.25685, 1.2175252, 74.672629, 0.1364)
for q in (0.1349, 0.1364, 0.1379):
    compare(f[1] / f[0], get(1, 0)[0], get(0, 1)[0], q)
print("hours", 24 / (2 * f[0] - f[1]))
```

## Test the gravity Rule locally

Take the change of each predicted arrival and remove what can be fitted by the
ordinary parameters. Divide rows by the reported error before forming the
projection. For the background include the orbit and mass columns, quadratic
spin polynomial, two columns proportional to inverse radio frequency squared,
projected Earth positions with and without linear drift, parallax, cubic drift
and the derivatives of the slow signal. These are approximations to the original
timing fit. Normalize columns, retain singular values greater than $10^{-12}$
times the largest and project twice to reduce roundoff.

| Code        | Small change tested                                                                                |
| ----------- | -------------------------------------------------------------------------------------------------- |
| `D`         | Fractional extra attraction for either pair including the pulsar, in parts per million             |
| `exp`       | Increase of the exponent in $r^{-2}$ to $2+\epsilon$, in parts per million of one unit of exponent |
| `orbit`     | Fractional change in the first correction to the orbital accelerations                             |
| `U` and `v` | Fractional changes in the potential and kinetic contributions to the pulsar mechanism              |
| `sh`        | Fractional change in the logarithmic radio delay, evaluated on the reference trajectory            |
| `H`         | Additional sine at three inner frequencies less twice the outer frequency, in nanoseconds          |

The first two perturb only the leading pull. For the exponent, differentiate
$(r/r_0)^{-\epsilon}$ at zero. We check two choices of $r_0$, the initial inner
separation and one light second. They give the same single-parameter estimate to
$10^{-10}$ in exponent. These are sensitivity calculations, without a full field
theory for the perturbations.

For each parameter the three numbers printed are the fitted departure, the error
assuming independent measurements with a common scale estimated from residuals,
and the error allowing arbitrary correlations within a date. We quote the last.
A different integration step gives changes of less than 0.001 parts per million
in the single-parameter fall test. Joint fits can be poorly determined,
especially the two coefficients describing motion and the kinetic term. Large
excursions in such directions are outside the range of the linear calculation.

The check called `pl3` removes the fourth sine and its derivatives. The
five-frequency check permits independent sine and cosine coefficients. It fits
adjustments to the original residual, which is sufficient since the original
slow signal is in that span. The annual check permits more frequency-dependent
radio delay. The two time subsets divide at 1,500 days after the reference
epoch.

```python
tn = np.array((T / day - 1500) / 1500, float)
phi = angle[:, None] + 2 * np.pi * f[:, None] * t
H = np.sin(3 * phi[0] - 2 * phi[1])
q = [None] + [float(par["quadrupole" + str(i)]) for i in range(1, 9)]
theta = q[1] * np.array(T / day, float)
k4 = q[2] * 4 ** -q[8] * np.sin(4 * theta)


def background(J, red="pl", site="plain"):
    cols = [np.ones_like(tn), tn, tn * tn]
    cols += list(J[:, :15].T)
    cols += [freq**-2, tn * freq**-2]
    x, y = earth.T
    cols += [x, y, x * tn, y * tn, x * x + y * y, tn**3]
    if site == "annual":
        yrs = (obs - obs.min()) / 365.25
        cols += [1.0 * ((yrs >= j) & (yrs < j + 1)) / freq**2 for j in range(8)]
    if red == "pl" or red == "pl3":
        powers = [1, 2, 3, 4] if red == "pl" else [1, 2, 3]
        phases = [None, q[3], q[5], q[7], 0]
        y = lambda j: j ** -q[8] * np.sin(j * theta + phases[j])
        x = lambda j: j ** -q[8] * np.cos(j * theta + phases[j])
        cols += [
            sum(y(j) for j in powers),
            sum(np.log(j) * y(j) for j in powers),
            sum(theta * j * x(j) for j in powers),
        ] + [x(j) for j in powers[:3]]
    elif type(red) == int:
        for j in range(1, red + 1):
            cols += [np.cos(j * theta), np.sin(j * theta)]
    else:
        assert red is None
    return np.array(cols, float).T


def measure(N, X, a, keep=None, group=1, details=False):
    if keep is None:
        keep = np.ones_like(tn, dtype=bool)
    r = a[keep] / err[keep]
    n = N[keep] / err[keep, None]
    scale = np.linalg.norm(n, axis=0)
    n = n[:, scale > 0] / scale[scale > 0]
    U, s, _ = la.svd(n, full_matrices=False)
    Q = U[:, s > s[0] * 1e-12]
    Z = X[keep] / err[keep, None]
    V = Z - Q @ (Q.T @ Z)
    V -= Q @ (Q.T @ V)
    weight = la.pinv(V)
    b = weight @ r
    resid = r - Q @ (Q.T @ r) - V @ b
    df = len(r) - Q.shape[1] - len(b)
    naive = np.sqrt((weight**2).sum(1) * np.sum(resid**2) / df)
    cls = np.unique(np.floor(obs[keep] / group), return_inverse=True)[1]
    score = np.array([np.bincount(cls, weights=z * resid) for z in weight])
    se = np.sqrt((score**2).sum(1))
    gain = np.linalg.norm(V @ b) ** 2
    if details:
        print(
            "rank",
            Q.shape[1],
            len(s),
            "sv %.1g" % s[-1],
            "p2p",
            np.ptp(V * err[keep, None], axis=0).round(3),
            "sensitivity",
            np.linalg.norm(V, axis=0).round(3),
            "corr",
            np.round(np.corrcoef(weight), 3),
        )
    return np.c_[b, naive, se], gain, weight / err[keep], V * err[keep, None]


def signals(J):
    return {
        "D": -J[:, 15] * 1.0e-6,
        "exp": -J[:, 16] * 1.0e-6,
        "orbit": -J[:, 17],
        "U": -J[:, 18],
        "v": -J[:, 19],
        "sh": np.array(parts[:, 2], float) * 1.0e6,
        "H": H * 0.001,
    }


def run(J, a, keys=("D",), red="pl", site="plain", **kw):
    cols = signals(J)
    X = np.array([cols[i] for i in keys]).T
    return measure(background(J, red, site), X, a, **kw)


print(
    "residual discrepancy, ns",
    np.std(calc - res) * 1e3,
    np.std(calc + k4 - res) * 1e3,
)


def estimates(jac, source, tags, **kw):
    v, gain, W, V = run(jac, source, tags.split(), **kw)
    print(
        tags,
        v.round(5).tolist(),
        "change in weighted sum of squares",
        round(gain, 3),
    )
    return v


for source in (res, calc):
    for tags in [
        "D",
        "exp",
        "orbit",
        "v",
        "U",
        "sh",
        "H",
        "D exp orbit",
        "D exp orbit U v sh",
    ]:
        estimates(J, source, tags)
estimates(J, calc + k4, "D", red="pl3")
estimates(J, calc, "D", red=5)
estimates(J, calc, "D", site="annual")
for b in (7, 30, 100):
    estimates(J, calc, "D exp", group=b)
for mask in (tn < 0, tn >= 0):
    print("subsample", mask.sum())
    for key in ["D", "H", "exp"]:
        estimates(J, calc, key, keep=mask)
for key in ["D", "exp"]:
    _, _, W, A = run(J, calc, [key])
    print(
        key,
        "response range",
        np.ptp(A[:, 0]),
        "recovery for injected unit",
        float((W @ A)[0, 0]),
    )
print("change in exponent with reference length")
Jalt = J.copy()
Jalt[:, 16] = alt_pivot
estimates(Jalt, calc, "exp")
estimates(Jalt, calc, "D exp orbit U v sh")
```

## How much scatter do the simultaneous readings show?

Group arrivals less than a second apart. The largest gap within these groups is
0.025 seconds and the shortest gap between groups is over 890 seconds. The
within-group sum compares simultaneous measurements after removing a separate
weighted mean from each group. A change common to all bands drops out. The
second sum retains those means. We give the number of groups before deducting
any fitted parameters.

```python
# Compare measurements in distinct radio bands from the same exposure.
visit = np.cumsum(np.r_[0, abs(np.diff(T)) > 1])
wt = 1 / err**2
m = np.bincount(visit, weights=wt * calc) / np.bincount(visit, weights=wt)
wss = np.sum(wt * (calc - m[visit]) ** 2)
bss = np.sum(wt * m[visit] ** 2)
print("exposures", len(m), "multiplicities", np.bincount(np.bincount(visit)))
print("within", wss, len(T) - len(m), wss / (len(T) - len(m)))
print("common", bss, len(m), bss / len(m))
print(
    "gap check",
    np.max(abs(np.diff(T))[np.diff(visit) == 0]),
    np.min(abs(np.diff(T))[np.diff(visit) != 0]),
)
```
