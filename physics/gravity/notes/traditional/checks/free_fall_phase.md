# Checking the falling atom

> **[Traditional physics and experiments](../README.md)** · The comparison
> requires a phase law, pulse geometry and a force model.

[Experiment](../paths/free_fall_phase.md) ·
[Step composition](../paths/composing_a_step.md) ·
[Finite phases](../paths/finite_phases.md)

Place these files in `data/ff/`. The two individual figures are in the
[arXiv source archive](https://arxiv.org/src/2502.14535). Keep their original
filenames. Use the
[journal supplement from PMC](https://pmc-oa-opendata.s3.amazonaws.com/PMC13537235.1/sciadv.aec8045_sm.pdf)
as `suppl.pdf`.

| File                                                                            | SHA-256                                                            |
| ------------------------------------------------------------------------------- | ------------------------------------------------------------------ |
| `data_analysis_summary.pdf`                                                     | `ab93e74a5de65830c0cefb1fabe4a3fc884d8c23933a96012ce4cd6311af85d9` |
| `QJ_SGI_Figure_3_phi_vs_t_V11_with_prefactor_deviation_and_subplot_c_wider.pdf` | `e6c02d830915c7fc9a559a1ddadc9b24434434dc4c0a9d601c84b261c3d4c199` |
| `suppl.pdf`                                                                     | `1566342295348e4aa87bb44c7452ad8624da71a0261613b48c77bc81d90d72ed` |

Using Python 3.13, NumPy 2.5.5 and SciPy 1.18.1, run the blocks together in the
directory containing `data/`.

````sh
awk '/^```python$/ {inside=1; next} /^```$/ {inside=0} inside' free_fall_phase.md |
  OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -u -
````

The isolated block that compares a rational turn to a probability threshold uses
only the Python standard library. The
[Lean proof](https://github.com/mkanat/axioms/blob/main/physics/gravity/notes/checks/UniformForce.lean)
can be checked independently from the repository root.

```sh
cd space/lean/ReasonSpace
lake env lean ../../../physics/gravity/notes/checks/UniformForce.lean
```

## Recover the observed populations

Accumulate the successive PDF coordinate changes separately for the individual
readings and for the plotted means. Convert the horizontal coordinates using the
quarter-millisecond tick marks and the vertical coordinates using the 25%, 50%
and 75% ticks. We check the inferred integer microseconds and the identity of
the two copies of the panel. Three durations have a single reading. We don't use
the individual standard errors of the means as regression weights.

```python
from pathlib import Path
import re, zlib
import numpy as np
from scipy.optimize import least_squares


def stream(name, n=9):
    blob = next(Path("data/ff").glob(name + "*.pdf")).read_bytes()
    m = re.search(rb"\b" + str(n).encode() + rb" 0 obj\b[\s\S]*?stream\r?\n", blob)
    return zlib.decompress(blob[m.end() :]).decode("ascii")


def points(s, m):
    return np.cumsum(
        np.array(re.findall(r"1 0 0 1 ([-\d.]+) ([-\d.]+) cm +/" + m + " Do", s), float),
        axis=0,
    ).T


data = stream("data_analysis")
assert data == stream("suppl", 166)


def unpack(m):
    x, y = points(data.split("Q q 47.3 280.8")[0], m)
    us = np.rint(250 + 250 * (x - 67.30646) / 41.819524).astype(int)
    assert np.max(abs(x - 67.30646 - (us - 250) * 41.819524 / 250)) < 0.00001
    return us / 1000, 0.5 + (y - 447.128997) / (4 * 26.437034)


Hold, Y = unpack("M0")
hm, ym = unpack("M3")
hh, idx, count = np.unique(Hold, return_inverse=True, return_counts=True)
means = np.bincount(idx, Y) / count
sem = np.sqrt(
    np.bincount(idx, (Y - means[idx]) ** 2)
    / (np.where(count > 1, count * (count - 1), np.nan))
)
print(
    "points",
    len(Hold),
    len(hh),
    len(hm),
    np.unique(count, return_counts=True),
    np.max(abs(hm - hh)),
    np.max(abs(means - ym)),
)
print("duration ms", hh[:7], hh[-7:])
print("mean errors", np.nanpercentile(sem, [0, 10, 50, 90, 100]))
```

## Fit the observations directly

For each trial phase, solve the linear least squares problem with columns
$L_j(H-1.25)$ and $L_k(H-1.25)\cos\Phi$, where $L$ are Legendre polynomials.
This eliminates the baseline and contrast from the nonlinear search. We don't
constrain either polynomial outside the measured interval. Check the fitted
values for negative amplitudes or implausible baselines. The scatter estimate
uses the residuals about the individual duration means.

```python
# ms and radians
s = 4.59135925890e-9 / (2 * np.pi)
force = 9.91
delay = 0.077
kick = 0.080


def phase(x, g=force, d=delay, k=kick):
    t = x / 2 + d
    return (
        g
        * g
        * 1e-9
        / (3 * s)
        * (t**3 + t * t * k + t * (k * k + d * k) - d * (d + k) ** 2)
    )


coefficient = force**2 * 1e-9 / (24 * s)
print("phase scale and late value", coefficient, phase(hh[-1]))
spread = np.sqrt(np.mean((Y - means[idx]) ** 2) * len(Y) / (len(Y) - len(hh)))
print("spread", spread)


def design(x, base=2, vis=5):
    v = np.polynomial.legendre.legvander(x - 1.25, max(base, vis))
    return v[:, : base + 1], v[:, : vis + 1]


def profile(x, y, offset, base=2, vis=5, w=None):
    b, e = design(x, base, vis)
    a = np.hstack((b, np.cos(offset)[:, None] * e))
    c = (
        np.linalg.lstsq(a * w[:, None], y * w, rcond=None)[0]
        if w is not None
        else np.linalg.lstsq(a, y, rcond=None)[0]
    )
    r = a @ c - y
    return r if w is None else r * w, c, (e @ c[b.shape[1] :]).min()


def fit(x, y, deg, base=2, vis=5, start=None, w=None, template=phase):
    p = len(x)
    v = np.vander(x, N=max(0, deg + 1), increasing=True)
    if start is None:
        start = np.zeros(deg + 1)

    def resid(u):
        return profile(x, y, template(x) + v @ u, base, vis, w)[0]

    if deg >= 0:
        f = least_squares(resid, start, xtol=1e-11)
        param = f.x
    else:
        param = np.empty(0)
    r, c, bottom = profile(x, y, template(x) + v @ param, base, vis, w)
    Q = r @ r
    mse = Q / (p - len(c) - len(param))
    if deg >= 0:
        jac = f.jac
        cov = np.linalg.inv(jac.T @ jac) * mse
    else:
        cov = np.empty((0, 0))
    return param, cov, c, bottom, Q, mse, r
```

Initialize the lower-order corrections from the first ten crossings of half
population. The larger fits start at this solution with zero extra cubic term.
For an error estimate allowing repeated measurements at the same duration to be
correlated, evaluate the Jacobian of the full model, apply its pseudoinverse to
the residuals, sum the resulting vectors separately for each duration and add
their outer products.

```python
def crossing_seed():
    j = np.flatnonzero(((means[1:] - 0.5) * (means[:-1] - 0.5) < 0) & (hh[1:] < 1.52))[
        :10
    ]
    roots = hh[j] + (hh[j + 1] - hh[j]) * (0.5 - means[j]) / (means[j + 1] - means[j])
    nphase = (np.arange(len(j)) + 0.5) * np.pi
    return np.polynomial.polynomial.polyfit(roots, nphase - phase(roots), 2)


seed = crossing_seed()
print("seed", seed)


def dofit(x, y, deg=3, base=2, vis=5, start=seed, template=phase):
    init = np.zeros(deg + 1)
    init[: min(deg + 1, len(start))] = start[: deg + 1]
    A, C, bb, bot, Q, mse, r = fit(x, y, deg, base, vis, start=init, template=template)
    b, e = design(x, base, vis)
    h1 = b @ bb[: base + 1]
    v = e @ bb[base + 1 :]
    t = np.vander(x, N=deg + 1, increasing=True)
    u = template(x) + t @ A
    D = np.column_stack((b, e * np.cos(u)[:, None], -t * (v * np.sin(u))[:, None]))
    I = np.linalg.pinv(D)
    w = np.unique(x, return_inverse=True)[1]
    f = np.vstack([np.bincount(w, r * a) for a in I])
    cov = f @ f.T * len(x) / (len(x) - D.shape[1])
    return (
        A,
        np.sqrt(np.diag(cov))[-len(A) :],
        np.sqrt(np.diag(C)),
        Q,
        bot,
        h1,
        v,
        r,
        bb,
    )
```

## Set aside the later durations

The initial crossings are all before 1.52 ms. Try six, eight and ten crossings,
selecting by the sum of squares in the training segment only. A ratio of zero
permits an arbitrary quadratic phase. A ratio of one fixes the predicted cubic
coefficient. The last two columns of each held sample give the number of correct
signs and the number of individual readings, after the comparison using duration
means. These are local fits on the branch selected by the early crossings.

```python
def cubic_fit(ratio, x=Hold, y=Y, base=2, vis=5):
    t = lambda u: phase(u) + (ratio - 1) * coefficient * u**3

    def initial(n):
        j = np.flatnonzero(
            ((means[1:] - 0.5) * (means[:-1] - 0.5) < 0) & (hh[1:] < 1.52)
        )[:n]
        roots = hh[j] + (hh[j + 1] - hh[j]) * (0.5 - means[j]) / (
            means[j + 1] - means[j]
        )
        return np.polynomial.polynomial.polyfit(
            roots, (np.arange(len(j)) + 0.5) * np.pi - t(roots), 2
        )

    solutions = [
        dofit(x, y, 2, base, vis, start=initial(n), template=t) for n in (6, 8, 10)
    ]
    return min(solutions, key=lambda res: res[3]), t


for q in [0.0, 0.5, 0.90, 0.95, 1.0, 1.05, 1.10, 1.5]:
    (p, _, __, cost, bot, l, v, r, bb), t = cubic_fit(q)
    print("full", q, round(cost, 5), round(bot, 3), p.round(4))
for cut in [1.52, 1.55, 1.60, 1.68]:
    keep = Hold < cut
    sel = hh >= cut
    for q in [0.0, 0.9, 0.95, 1.0, 1.05, 1.10]:
        (p, _, __, cost, bot, l, v, r, bb), t = cubic_fit(q, Hold[keep], Y[keep])

        def predict(x):
            return np.cos(t(x) + np.polynomial.polynomial.polyval(x, p))

        score = sum((predict(hh[sel]) > 0) == (means[sel] > 0.5))
        corr = np.corrcoef(predict(hh[sel]), means[sel])[0, 1]
        sraw = sum((predict(Hold[~keep]) > 0) == (Y[~keep] > 0.5))
        print(
            "held",
            cut,
            q,
            round(cost, 4),
            round(bot, 3),
            score,
            sel.sum(),
            round(corr, 3),
            sraw,
            (~keep).sum(),
        )
```

## Change the pulse and the treatment of errors

The following checks vary the baseline, the loss of visibility and the part of
the scan included. A second fit uses the scatter of the repeats pooled in
equal-sized groups of adjacent durations. Finally, resample the 252 groups of
repeated readings with replacement. Each resample starts at the full fit, so the
bootstrap describes the chosen phase branch.

```python
# A closure check at the late end of the scan and the pulse correction.
def rounded(H, g=force, k=kick, r=0.012):
    return (
        g
        * g
        * 1e-9
        / s
        * (
            H * k * (5 * H - 8 * k) / (32 * np.pi**2)
            - r**3 * (np.pi**2 - 9) / (24 * np.pi**2)
        )
    )


p0 = cubic_fit(1.0)[0][0]
print("corrections", p0, "quadratic tick", np.sqrt(-p0[2] * 2 * kick / coefficient))
for H in [0.232, 1.0, 1.6, 2.264]:
    print(H, phase(H), rounded(H), np.polynomial.polynomial.polyval(H, p0))


def raw_q(p):
    r, c, bot = profile(Hold, Y, p)
    return r @ r, bot


print("raw", raw_q(phase(Hold)), raw_q(phase(Hold) + rounded(Hold)))
print(
    "reference uniform acceleration",
    np.sqrt((coefficient + dofit(Hold, Y)[0][3]) * 24 * s * 1e9),
)


for base, vis in [
    (0, 3),
    (0, 5),
    (1, 5),
    (2, 4),
    (2, 5),
    (2, 6),
    (2, 7),
    (3, 7),
    (4, 7),
    (7, 7),
    (2, 9),
]:
    A, err, naive, Q, bot, b, v, r, bb = dofit(Hold, Y, base=base, vis=vis)
    print(
        "shape",
        base,
        vis,
        "C",
        round(A[-1] + coefficient, 4),
        round(err[-1], 4),
        round(naive[-1], 4),
        "sum",
        round(Q, 4),
        "base",
        round(min(b), 3),
        round(max(b), 3),
        "minvis",
        round(bot, 3),
    )
for low, high in [
    (0.232, 2.27),
    (0.23, 1.85),
    (0.60, 2.2),
    (0.62, 2.264),
    (0.4, 2.2),
    (0.232, 2.10),
]:
    sel = (Hold >= low) & (Hold < high)
    A, err, naive, Q, bot, b, v, r, bb = dofit(Hold[sel], Y[sel])
    print("test", low, high, A.round(4), err.round(4), bot.round(4))


# Separate within-duration scatter and variation across nearby hold durations
A, err, naive, Q, bot, b, v, r, bb = dofit(Hold, Y)
sq = (Y - means[idx]) ** 2
for low, high in zip([0, 0.8, 1.2, 1.6, 1.9, 2.1], [0.8, 1.2, 1.6, 1.9, 2.1, 2.3]):
    mask = (Hold >= low) & (Hold < high)
    n = mask.sum()
    groups = len(np.unique(Hold[mask]))
    print(
        "range",
        low,
        high,
        n,
        groups,
        np.sqrt(sq[mask].sum() / (n - groups)),
        np.sqrt(np.mean(r[mask] ** 2)),
    )
for splits in (3, 5, 10, 15, 20):
    w1 = np.ones_like(Hold)
    for mask in np.array_split(np.arange(len(hh)), splits):
        ids = np.isin(idx, mask)
        w1[ids] = np.sqrt((ids.sum() - len(mask)) / sq[ids].sum())
    p, C, bb, bot, S, _, rr = fit(Hold, Y, 3, start=A, w=w1)
    print(
        "weighted",
        splits,
        round(p[-1] + coefficient, 4),
        round(np.sqrt(C[-1, -1]), 4),
        round(S, 3),
    )


def bootstrap(n=400):
    rng = np.random.default_rng(49067)
    values = []
    z = np.arange(len(hh))
    for i in range(n):
        w1 = np.sqrt(np.bincount(rng.choice(z, size=len(hh)), minlength=len(hh)))[idx]
        p, C, bb, bot, S, _, rr = fit(Hold, Y, 3, start=A, w=w1)
        values.append(p[-1] + coefficient)
    return np.quantile(values, [0.025, 0.5, 0.975]), np.std(values)


print("bootstrap", bootstrap(1000))
```

## Check against the published prediction curves

Use the paper's **source** vector figure. The final journal printing of Figure 3
uses a raster image. On the time axis, ticks at 0.5 and 1.0 ms lie at 129.169794
and 293.183721 points. Match the 252 positions of the residuals to Figure S5.
This gives the horizontal offset, 0.144 ms, which we verify point by point.

Read the red curve on Figure 3A as the authors' fitted cubic. Subtract the green
and blue residual points in B and C to obtain the main simulation and analytical
predictions. For the adjusted simulation subtract the interpolated blue dashed
trace in B. Also interpolate the 62 green points in A to check the main
simulation independently. The two readings agree within 0.12 radians. The fit to
the red line reconstructs its plotted vertices to better than 0.000001 radians.

The two edges of the measured band correspond to a half-percent change in the
kick current each way. As a diagnostic, linearly interpolate the phase change
from the central curve to either edge with a single fraction shared by all
durations, then fit the population baseline and amplitude as before. The
interpolated shift is subtracted from the model phase to refer it to nominal
settings. This isn't a new simulation of a changed current.

```python
from scipy.interpolate import CubicSpline


def trace(src, clip, end="\nS\n"):
    raw = re.findall(r"([\d.]+) ([\d.]+) [ml]\n", src.split(clip)[1].split(end)[0])
    return np.array(raw, float).T


ffpdf = next(Path("data/ff").glob("QJ_*.pdf")).read_bytes()


def read_ff(j):
    m = re.search(rb"\b" + str(j).encode() + rb" 0 obj\b[\s\S]*?stream\r?\n", ffpdf)
    return zlib.decompress(ffpdf[m.end() :]).decode("latin1")


paper = "".join(read_ff(j) for j in [64, 78, 79, 80, 81, 82, 89, 90])


def plot_H(x):
    return 0.5 + (x - 129.169794) / 328.027854 - 0.144


xp, yp = trace(
    paper, "48.278125 315.5495094231 740.4244735695 333.6500105769 re W n /A2 gs 2 J"
)
pc = np.polynomial.polynomial.polyfit(plot_H(xp), (yp - 330.069195) / 3.06889225, 3)
fit_p = np.polynomial.polynomial.polyval(hh, pc)
mx, my = points(paper, "M3")
rx, ry = points(paper, "M6")
assert np.max(abs(plot_H(mx) - hh)) < 1e-6
assert np.max(abs(plot_H(rx) - hh)) < 1e-6
numerical = fit_p - (my - 265.269584) / 13.5931485
analytical = fit_p - (ry - 99.041044) / 13.5931485
clip = "48.278125 183.7106922115 740.4244735695 122.3383372115 re W n /A2 gs 1\nj 1 w [ 3.7 1.6 ] 0 d 0 0 1 RG"
ax, ay = trace(paper, clip)
adj = fit_p - CubicSpline(plot_H(ax[:-1]), (ay[:-1] - 265.269584) / 13.5931485)(hh)
cx, cy = points(paper, "M0")
green = CubicSpline(plot_H(cx), (cy - 330.069195) / 3.06889225)(hh)
print(
    "red",
    pc,
    "line error",
    np.max(
        abs(
            np.polynomial.polynomial.polyval(plot_H(xp), pc)
            - (yp - 330.069195) / 3.06889225
        )
    ),
)
print(
    "green",
    np.max(abs(green - numerical)),
    green[:3],
    numerical[:3],
    green[-3:],
    numerical[-3:],
)
for label, ph in [
    ("red", fit_p),
    ("analytical", analytical),
    ("numerical", numerical),
    ("adjusted", adj),
    ("green", green),
    ("theory", phase(hh)),
    ("rounded", phase(hh) + rounded(hh)),
]:
    out = raw_q(ph[idx])
    alpha = np.polynomial.polynomial.polyfit(hh, ph - phase(hh), 3)
    print(
        label,
        "start/end",
        ph[[0, -1]].round(4),
        "error",
        np.max(abs(ph - phase(hh))).round(5),
        "loss",
        np.round(out, 4),
        "delta",
        alpha.round(6),
    )


for d0 in [0.071, 0.072, 0.077]:
    print("analytical residual", d0, np.max(abs(analytical - phase(hh, d=d0))))
print("offset", np.ptp(plot_H(mx) - hh), np.mean(plot_H(mx) - hh) + 0.144)


xband, yband = trace(
    paper,
    "48.278125 315.5495094231 740.4244735695 333.6500105769 re W n /A3 gs 1",
    "\nh\n",
)
xb = np.round(plot_H(xband), 3)
assert np.array_equal(np.unique(xb),hh)
phivals = (yband - 330.069195) / 3.06889225
low, high = np.array([[min(phivals[xb == u]), max(phivals[xb == u])] for u in hh]).T
print("systematic", low[-1], fit_p[-1], high[-1])
for name, m in [
    ("baseline", numerical),
    ("adjusted", adj),
    ("curve", analytical),
    ("text", phase(hh)),
    ("smoothed", phase(hh) + rounded(hh)),
]:
    cf = (m - fit_p) / np.where(m >= fit_p, high - fit_p, fit_p - low)
    print("envelope", name, (abs(cf) <= 1).sum(), cf.min(), cf.max())

    def hit(delta):
        a = delta[0]
        cor = (high - fit_p) * a if a > 0 else (fit_p - low) * a
        return profile(Hold, Y, (m - cor)[idx])[0]

    f = min(
        [
            least_squares(hit, [ss], bounds=(-1, 1))
            for ss in [-0.99, -0.5, 0, 0.5, 0.99]
        ],
        key=lambda res: res.cost,
    )
    print("current-shift diagnostic", name, f.x, 2 * f.cost)
```

## Integrate the rounded edges

This check uses milliseconds, with the factor $10^{-9}$ converting the cube of
the time unit. The two kicks have equal effects on the integral of squared speed
by reflection in time, as do the two edges of the hold. The factor of two
cancels the half in the action.

```python
from scipy.integrate import quad


def integrate_shapes(H, g=force, k=kick, d=delay, r=0.012):
    pi = np.pi

    def pulse(x):
        v = g * (k + d - x + H * x / (2 * k))
        smooth = v - g * H / (4 * pi) * np.sin(2 * pi * x / k)
        return smooth**2 - v**2

    def edge(x):
        v = -g * min(0, x)
        w = v + g * ((x + r / 2) / 2 - r * np.cos(pi * x / r) / (2 * pi) - max(x, 0))
        return w**2 - v**2

    z = quad(pulse, 0, k)[0] - quad(edge, -r / 2, r / 2, points=[0])[0]
    return z * 1e-9 / s


for H1 in [0.232, 1.0, 1.6, 2.264]:
    assert abs(integrate_shapes(H1) - rounded(H1)) < 1e-12
    sq = force**2 * 1e-9 * H1 * kick * (2 * H1 - 3 * kick) / (96 * s)
    print("middle half minus full kick", H1, sq)
print("without magnetic correction", coefficient * (9.81 / force) ** 2)
```

## Compare a probability exactly

Take rational initial records and a rational number of turns. Test exact
equality in the five cases proved in
[the note](../paths/finite_phases.md#will-the-comparison-always-end). For the
other cases reflect into the first quarter and bound $\pi$ by the alternating
arctangent series using

$$
\pi=16\arctan(1/5)-4\arctan(1/239).
$$

To check the identity, doubling the first angle twice gives a tangent of
$120/119$. Subtracting the second angle gives a tangent of one in the first
quadrant. Cosine decreases on the reduced interval. Use Taylor's bound on its
remainder at each of the two rational endpoints. The comparison returns −1, 0
or 1. The display returns an integer count of millionths by default.

```python
from fractions import Fraction as R
from functools import lru_cache


def step(p, a, t):
    x, v, S = p
    return (
        x + v * t + a * t * t / 2,
        v + a * t,
        S + (v * v / 2 + a * x) * t + a * v * t * t + a * a * t**3 / 3,
    )


def wave(seq, number=1):
    state = (R(1, 10**6), R(2, 1000), R(0))
    for a, duration in seq:
        for _ in range(number):
            state = step(state, a, duration / number)
    return state


def experiment(microseconds, number=1):
    g = R(991, 100)
    k, d, H = [R(t, 10**6) for t in (80, 77, int(microseconds))]
    accel = g * H / (2 * k) - g
    top = wave([(accel, k), (-g, H + 2 * d), (accel, k)], number)
    ref = wave([(-g, k + d), (R(0), H), (-g, k + d)], number)
    assert top[:2] == ref[:2]
    action = ref[2] - top[2]
    assert (
        action
        == g
        * g
        * H
        * (H * H + (6 * d + 2 * k) * H + 12 * d**2 + 12 * d * k + 4 * k * k)
        / 24
    )
    return action / R("4.59135925890e-9")


def atan_bounds(x, n):
    s = sum((-1) ** j * x ** (2 * j + 1) / (2 * j + 1) for j in range(n))
    edge = s + (-1) ** n * x ** (2 * n + 1) / (2 * n + 1)
    return min(s, edge), max(s, edge)


@lru_cache(None)
def pi_bounds(n):
    a, b = atan_bounds(R(1, 5), n)
    c, d = atan_bounds(R(1, 239), n)
    return 16 * a - 4 * d, 16 * b - 4 * c


def cos_bounds(x, n):
    from math import factorial

    s = sum((-1) ** j * x ** (2 * j) / factorial(2 * j) for j in range(n))
    rem = x ** (2 * n) / factorial(2 * n)
    return s - rem, s + rem


def probs(q, n):
    # Bound the probability in a balanced two-path recombiner.
    a = q % 1
    if a > R(1, 2):
        a = 1 - a
    special = {
        R(0): R(1),
        R(1, 6): R(3, 4),
        R(1, 4): R(1, 2),
        R(1, 3): R(1, 4),
        R(1, 2): R(0),
    }
    if a in special:
        return special[a], special[a]
    reflect = a > R(1, 4)
    if reflect:
        a = R(1, 2) - a
    lo, hi = pi_bounds(n)
    L = (1 + cos_bounds(2 * a * hi, n)[0]) / 2
    U = (1 + cos_bounds(2 * a * lo, n)[1]) / 2
    return (1 - U, 1 - L) if reflect else (L, U)


def compare(q, b):
    n = 2
    while True:
        L, U = probs(q, n)
        if b < L:
            return 1
        if b > U:
            return -1
        if L == U:
            return 0
        n *= 2


def display(q, places=6):
    n = 2
    while True:
        L, U = probs(q, n)
        if L == U or (int(L * 10**places) == int(U * 10**places) and L >= 0):
            return int(L * 10**places)
        n *= 2


for p in [R(0), R(1, 6), R(1, 4), R(1, 3), R(1, 2)]:
    assert compare(p, probs(p, 2)[0]) == 0
for h0 in [232, 1000, 1600, 2264]:
    q0 = experiment(h0)
    assert experiment(h0, 11) == q0
    assert experiment(h0, 101) == q0
    print(h0, q0, display(q0), compare(q0, R(1, 2)))
```

## Cross-check the decisions

These floating-point checks cover small denominators, then the ideal phase for
each of the 252 observed durations. The exact decisions above don't use
floating-point trigonometry.

```python
from math import pi, cos

for b in range(1, 80):
    for a in range(-b, b + 1):
        frac = R(a, b)
        p = (1 + cos(2 * pi * a / b)) / 2
        L, U = probs(frac, 4)
        assert L <= U and float(L) - 1e-14 <= p <= float(U) + 1e-14
        if abs(p - 0.55) > 1e-10:
            assert compare(frac, R(55, 100)) == (1 if p > 0.55 else -1)
for h0 in np.rint(1000 * hh).astype(int):
    q0 = experiment(h0)
    val = (1 + cos(phase(h0 / 1000))) / 2
    assert abs(display(q0) * 1e-6 - val) < 1.0001e-6
    assert compare(q0, R(1, 2)) == (1 if val > 0.5 else -1)
print("all holds verified")
```
