# Can a deformation inferred at one detector improve the forecast at the other?

> **[Traditional physics and experiments](../README.md)** · The comparison uses
> a tidal correction to a binary signal and detector recordings.

[Results and assumptions](../waves/deforming_stars.md) ·
[Earlier comparison on these recordings](returns.md) ·
[Source checks](../verification.md)

Put the following in the same directory.

- [GW170817.md](https://raw.githubusercontent.com/mkanat/axioms/main/physics/gravity/notes/traditional/checks/GW170817.md)
  and
  [this note](https://raw.githubusercontent.com/mkanat/axioms/main/physics/gravity/notes/traditional/checks/tides.md)
- The
  [two cleaned GW170817 files](../early_orbits/chirp_calculation.md#reproducing-the-calculation)
- For the second event, the
  [GW190425 strain file](https://gwosc.org/eventapi/json/GWTC-2.1-confident/GW190425/v3/L-L1_GWOSC_4KHZ_R1-1240213455-4096.hdf5)

Use Python 3 with NumPy, SciPy and h5py. The first command reuses the shared
routines and the data reader from the previous study. To run just the first
event, add `/^## Second recording$/ {exit}` to the start of the second `awk`
program. The optional check against LALSuite at the end uses the fence `py`. Add
`|py` to the second pattern as indicated below to include it.

````sh
{
  awk '/^## Measuring the two intervals$/ {exit} /^```python$/ {inside=1; next} /^```$/ {inside=0} inside' GW170817.md
  awk '/^```(python)$/ {inside=1; next} /^```$/ {inside=0} inside' tides.md
} | OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -
````

We used Python 3.13, NumPy 2.5.5, SciPy 1.18.1 and h5py 3.16.0. Small
differences in optimization and plotting precision are possible.

## Phase

Write $v=(\pi\mathcal T f)^{1/3}$. The fit parameters are
$A=3/(128\eta v_{50}^5)$, $\eta$, the symmetric tidal parameter, and one time
offset per detector. Here $v_{50}$ is $v$ at 50 Hz. The phase uses
[Buonanno et al.](https://arxiv.org/abs/0907.0700) through power seven and the
two symmetric terms of [Wade et al.](https://arxiv.org/abs/1402.5156) at powers
ten and twelve. We drop a frequency-independent phase, which each complex
response absorbs.

```python
all_f = rfftfreq(256 * rate, 1 / rate)
which = (all_f >= 20) & (all_f < 800)
F = all_f[which]
window = data[:, 1594 * rate : 1850 * rate]
D = transform(window, span=256, begin=1594, band=which, f=F, taper=5)
Sn = spectrum(data[:, 64 * rate : 1536 * rate], selected=F)


def f2(A, eta, tide):
    v = (3 / (128 * A * eta)) ** 0.2
    a2 = 3715 / 756 + 55 * eta / 9
    a3 = -16 * pi
    a4 = 15293365 / 508032 + 27145 / 504 * eta + 3085 / 72 * eta**2
    a5 = pi * (38645 / 756 - 65 * eta / 9)
    b6 = -6848 / 21
    a6 = (
        11583231236531 / 4694215680
        - 640 / 3 * pi**2
        + b6 * (np.euler_gamma + np.log(4 * v))
        + (-15737765635 / 3048192 + 2255 / 12 * pi**2) * eta
        + 76055 / 1728 * eta**2
        - 127825 / 1296 * eta**3
    )
    a7 = pi * (77096675 / 254016 + 378515 / 1512 * eta - 74045 / 756 * eta**2)
    return A * np.array(
        [
            1,
            a2 * v**2,
            a3 * v**3,
            a4 * v**4,
            a5 * v**5,
            a6 * v**6,
            b6 / 3 * v**6,
            a7 * v**7,
            -39 / 2 * tide * v**10,
            -3115 / 64 * tide * v**12,
        ]
    )


def basis(freq):
    q = freq / 50
    u = np.cbrt(q)
    return np.array(
        [
            u**-5,
            u**-3,
            u**-2,
            u**-1,
            np.log(q),
            u,
            u * np.log(q),
            u**2,
            u**5,
            u**7,
            2 * pi * freq,
        ]
    )


def jac(A, e, T):
    h = 1e-20
    return (
        np.array(
            [
                f2(A + 1j * h, e, T).imag,
                f2(A, e + 1j * h, T).imag,
                f2(A, e, T + 1j * h).imag,
            ]
        )
        / h
    )
```

## Fit inside a band

The complex match and weights are as in the
[shared code](GW170817.md#shared-fitting-routines). We center the phase basis
for optimization only. The matrix from the weighted phase gradients rescales the
search. The number 500 is a search step in the tidal coordinate. The optimizer
can go above or below it. The numerical search allows $0.01\leq\eta\leq 0.25$
and a nonnegative deformability. Setting `free=False` holds deformability at its
starting value. The starting points are near local fits. No global search or
posterior sampling is claimed.

```python
def fit(freq, x, noise, start, *, free=True):
    C, w = weights(freq, x, noise)
    V = basis(freq)
    mean = w @ V.T
    B = V[None, :, :] - mean[:, :, None]
    p0 = np.array(start)
    n = len(p0)
    mat = np.zeros((n, len(x), len(V)))
    mat[:3, :, :-1] = jac(*p0[:3])[:, None, :]
    mat[3:, :, -1] = np.eye(n - 3)
    J = np.einsum("and,ndf->anf", mat, B, optimize=True)
    gram = (J * w).reshape(n, -1) @ J.reshape(n, -1).T
    order = [1, 2, 0, *range(3, n)]
    gram = gram[np.ix_(order, order)]
    L = np.linalg.cholesky(np.linalg.inv(gram))
    L[1, 0] = 0
    L[1, 1] = 500
    L[2:, :2] = -np.linalg.solve(gram[2:, 2:], gram[2:, :2]) @ L[:2, :2]
    scale = L[np.argsort(order), :]
    lower = (0.01 - p0[1]) / L[0, 0]
    upper = (0.25 - p0[1]) / L[0, 0]

    def columns(p):
        return np.column_stack((np.broadcast_to(f2(*p[:3]), (len(x), 10)), p[3:]))

    base = columns(p0)
    origin = C * np.exp(1j * (base @ V))
    m2 = max(1, np.linalg.norm(origin.sum(1)) ** 2)

    def objective(dx):
        p = p0 + scale @ dx
        shift = columns(p) - base
        z = origin * np.exp(1j * np.einsum("nd,ndf->nf", shift, B))
        a = z.sum(1)
        slope = np.einsum("ndf,nf->nd", B, (-1j * a.conj()[:, None] * z)).real
        g = np.r_[jac(*p[:3]) @ slope[:, :-1].sum(0), slope[:, -1]]
        return -0.5 * np.vdot(a, a).real / m2, g @ scale / m2

    tidebounds = (-p0[2] / 500, None) if free else (0.0, 0.0)
    opt = minimize(
        objective,
        np.zeros(n),
        jac=True,
        method="L-BFGS-B",
        options={"gtol": 1e-8, "ftol": 1e-15, "maxls": 50},
        bounds=[(lower, upper), tidebounds] + [(None, None)] * (n - 2),
    )
    check = opt.jac.copy()
    if np.isclose(opt.x[0], upper) and check[0] < 0:
        check[0] = 0
    if not free or (np.isclose(opt.x[1], tidebounds[0]) and check[1] > 0):
        check[1] = 0
    if np.linalg.norm(check, ord=np.inf) > 1e-5:
        raise ArithmeticError(opt)
    p = p0 + scale @ opt.x
    z = (C * np.exp(1j * (columns(p) @ V))).sum(1)
    return p, z


def as_signal(freq, p, z, noise, train):
    phase = f2(*p[:3]) @ basis(freq)[:-1] + p[3:, None] * 2 * pi * freq
    h = freq ** (-7 / 6) * np.exp(-1j * phase)
    df = freq[1] - freq[0]
    norm = np.sqrt(4 * df * np.sum(abs(h[:, train]) ** 2 / noise[:, train], axis=1))
    return h * (z / norm)[:, None]


def summarize(p, z):
    v = (3 / (128 * p[0] * p[1])) ** 0.2
    T = v**3 / (50 * pi)
    print("Fit", p, "total microseconds", T * 1e6, "scores", abs(z), np.linalg.norm(z))


train = (F >= 25) & (F < 400)
outer = [F < 25, F >= 400]


def readout(pred, rec, noise):
    out = []
    for take in outer:
        h, x, s = pred[:, take], rec[:, take], noise[:, take]
        a = np.sqrt(4 / 256 * np.sum(abs(h) ** 2 / s))
        z = 4 / 256 * np.sum(h.conj() * x / s) / a
        out.append([a, z.real, z.imag])
    return np.array(out)
```

## Hold two bands out

The first test predicts both omitted bands from one joint middle fit. The second
takes a deformation from one detector's whole signal, then fits the other
parameters to the middle of the other detector. Compare with the identical
procedure for zero deformation. The arrays called `r` give the expected
component along the predicted signal, the observed component along it and the
component a quarter cycle away.

For a fixed forecast $h$, data $d$, one-sided noise spectrum $S$ and frequency
spacing $\Delta f$, the loss used for comparing two forecasts in the **same
data** is

$$
4\Delta f\sum_{i,f}\frac{|h_i|^2/2-\operatorname{Re}(h_i^*d_i)}{S_i}.
$$

A positive gain means a smaller loss with the transferred value. It is important
to compare the two forecasts on the original frequency bins. A mismatch measured
along a single template projects the noise differently for each choice of
template.

```python
np.set_printoptions(linewidth=160, precision=6, suppress=True)
seed0 = np.array([2661.55, 0.2491, 0.0, 0.01736, 0.01399])


def error(r):
    return (r[..., 0] - r[..., 1]) ** 2 + r[..., 2] ** 2


def loss(rec, noise, signal, mask):
    h = signal[:, mask]
    return (4 / 256) * np.sum(
        (abs(h) ** 2 / 2 - np.real(h.conj() * rec[:, mask])) / noise[:, mask]
    )


def cross(rec, noise, seed, disp=False):
    total = np.zeros(2)
    out = []
    est = []
    for i in range(2):
        a, b = [i], [1 - i]

        def part_seed(which):
            return np.r_[seed[:3], seed[3:][which]]

        donor, z = fit(F, rec[a], noise[a], part_seed(a))
        est.append(donor[2])
        if disp:
            print("Donor", a, donor, abs(z))
        values = []
        for j, tide in enumerate([0, donor[2]]):
            start = part_seed(b)
            start[2] = tide
            p, s = fit(
                F[train], rec[b][:, train], noise[b][:, train], start, free=False
            )
            h = as_signal(F, p, s, noise[b], train)
            r = readout(h, rec[b], noise[b])
            total[j] += error(r).sum()
            values.append([loss(rec[b], noise[b], h, m) for m in outer])
            if disp:
                print(
                    "Test",
                    b,
                    p[:3],
                    abs(s),
                    r.round(3).flatten(),
                    "E",
                    round(error(r).sum(), 3),
                )
        out.append(np.subtract(*values))
    if disp:
        print("Log gains, rows H to L, L to H. Columns low, high.", np.array(out))
    return np.r_[est, total, np.sum(out)]


def together(rec, noise, seed):
    p, z = fit(F[train], rec[:, train], noise[:, train], seed, free=False)
    h = as_signal(F, p, z, noise, train)
    return p, z, h, readout(h, rec, noise)


mid, z, h, measured = together(D, Sn, seed0)
summarize(mid, z)
print("Middle fit extrapolation", measured, "discrepancy", error(measured).sum())
for region in (train, F >= 20):
    for free in (False, True):
        p, z = fit(F[region], D[:, region], Sn[:, region], seed0, free=free)
        print("First and last frequencies", F[region][[0, -1]], "Free", free)
        summarize(p, z)
target = cross(D, Sn, seed0, True)
print("Both", target)
```

The middle fit gives a joint score of 33.29046 and discrepancy 31.47473. The
fitted and transferred results should include the following lines, up to
roundoff. Indices 0 and 1 are Hanford and Livingston respectively. The final row
gives the two inferred deformations, two sums of projected discrepancies and the
total gain.

```text
Log gains, rows H to L, L to H. Columns low, high. [[ 0.127285  7.269788]
 [-0.112704  3.561746]]
Both [583.439584 707.514405  36.40262   19.769425  10.846116]
```

## Refit simulated signals in the earlier records

Use six disjoint 256-second earlier stretches, each circularly shifted 16 ways
in five-second steps. Estimate the noise spectra for each group of three from
the other three. The first test injects the middle fit. The two transfer tests
inject full-band fits of point bodies or deformable stars. Each trial refits
both detectors. The six records and the shared spectra limit the statistical
interpretation.

```python
before6 = data[:, 32 * rate : 1568 * rate].reshape(2, 6, -1)
space = transform(before6, span=256, begin=1594, band=which, f=F, taper=5)
spectra = [
    spectrum(before6[:, 3 * i : 3 * (i + 1)].reshape(2, -1), selected=F)
    for i in range(2)
]


def repeats(trial):
    with ThreadPoolExecutor(max_workers=4) as pool:
        return np.stack(
            list(pool.map(trial, [(i, k) for i in range(6) for k in range(16)]))
        )


def shifted(task, signal):
    i, k = task
    return (space[:, i] * np.exp(-2j * pi * F * 5 * k) + signal, spectra[1 - i // 3])


def baseline(task):
    return error(together(*shifted(task, h), mid)[-1]).sum()


print("Point source, middle fit", np.sum(repeats(baseline) >= error(measured).sum()))


def replay(null):
    origin = seed0.copy()
    all_bins = np.ones(len(F), dtype=bool)
    p, z = fit(F, D, Sn, origin, free=not null)
    h = as_signal(F, p, z, Sn, all_bins)
    print("Injected", p, abs(z), np.linalg.norm(z))

    def job(task):
        return cross(*shifted(task, h), seed0)

    trials = repeats(job)
    print("At least as large as target", np.sum(trials >= target, 0))
    print("Quantiles", np.percentile(trials, [5, 50, 95, 100], axis=0))
    print(
        "Records contributing",
        np.sum(np.max(trials.reshape(6, -1, 5), axis=1) >= target, axis=0),
    )


replay(True)
replay(False)
```

The joint middle-fit discrepancy was reached in 0 of 96 trials. For each
injected source the output below counts trials reaching each entry in the final
row of the previous section. The second line in each pair counts distinct noise
records contributing at least one such trial.

```text
At least as large as target [16 10  3 28  1]
Records contributing [6 5 3 6 1]
At least as large as target [42 42  8 18  9]
Records contributing [6 6 4 6 5]
```

## Change the band, window and noise estimate

The last column is the same gain as before. The frequency cut changes the number
of bins being evaluated. Values from different cuts cannot be compared as scores
on the same observations.

```python
def try_configs():
    global train, outer
    for lo, hi in [
        (25, 300),
        (25, 350),
        (25, 450),
        (25, 500),
        (30, 400),
        (22, 400),
        (25, 400),
    ]:
        train = (F >= lo) & (F < hi)
        outer = [F < lo, F >= hi]
        ans = cross(D, Sn, seed0)
        print("train Hz", lo, hi, ans.round(3))
    for dur in (16, 64):
        N = spectrum(data[:, 64 * rate : 1536 * rate], seconds=dur, selected=F)
        print("Welch", dur, cross(D, N, seed0).round(3))
    for offset in (5, 10, 16, 25):
        new = data[:, (1594 + offset) * rate : (1850 + offset) * rate]
        rec = transform(new, span=256, begin=1594 + offset, band=which, f=F, taper=5)
        print("offset", offset, cross(rec, Sn, seed0).round(3))
    cut = window.copy()
    t = np.arange(256 * rate) / rate + 1594 - reference
    cut[1] *= np.clip((abs(t + 1.1) - 0.35) / 0.1, 0, 1)
    rec = transform(cut, span=256, begin=1594, band=which, f=F, taper=5)
    print("glitch cut", cross(rec, Sn, seed0).round(3))


try_configs()
```

## Second recording

Use the same data and optional disturbance cut as in the
[GW190425 check](returns.md#second-recording). The single useful detector here
cannot do the reciprocal test. The fit is only the middle band without tides.
The scores with and without removing the disturbance are 11.66850 and 11.84640.

```python
source = Path("L-L1_GWOSC_4KHZ_R1-1240213455-4096.hdf5")
digest = "16b14c10965eeb4e06d51ef5b60c010e876d47f0415e5c4990a1e93c0f13c929"
assert sha256(source.read_bytes()).hexdigest() == digest
with h5py.File(source) as raw:
    assert raw["meta/GPSstart"][()] == 1240213455
    samples = raw["strain/Strain"][:] * 1e22
    flags = raw["quality/simple/DQmask"][:]
assert len(samples) == rate * 4096 and np.isfinite(samples).all()
high_pass = signal.butter(6, 15, fs=rate, btype="highpass", output="sos")
record = signal.sosfiltfilt(high_pass, samples)[None, :]
del samples
print(
    "Seconds with different flags near the event",
    np.flatnonzero(flags[1928:2056] != 127) + 1928,
)
print(
    "Time of the highest filtered peak from −70 to −50 seconds",
    np.abs(record[0, 1978 * rate : 1998 * rate]).argmax() / rate - 70,
)


freq_all = rfftfreq(128 * rate, 1 / rate)
ix = (freq_all >= 25) & (freq_all < 400)
fv = freq_all[ix]
ns = spectrum(record[:, 64 * rate : 1620 * rate], selected=fv)
for gate in (False, True):
    raw = record[:, 1928 * rate : 2056 * rate].copy()
    if gate:
        t = np.arange(raw.shape[1]) / rate + 1928
        raw *= np.clip((abs(t - 1988) - 2) / 0.5, 0, 1)
    x = transform(raw, span=128, begin=1928, reference=2048, band=ix, f=fv)
    seed = np.array([1856.14, 0.25, 0.0, 0.01758])
    print("GW190425, gate", gate)
    par, z = fit(fv, x, ns, seed, free=False)
    summarize(par, z)
```

## Optional check against another implementation

With LALSuite 8.0.2 also installed, replace `(python)` by `(python|py)` in the
second `awk` expression. Compare over 1,000 frequencies from 20 to 800 Hz. Pass
only the mass fractions to
[LALSimulation's phase coefficient routine](https://lscsoft.docs.ligo.org/lalsuite/dev/lalsimulation/_l_a_l_sim_inspiral_taylor_f2_8c_source.html).
Only their ratio enters the coefficients. Equal individual deformations test the
symmetric terms at equal masses. The unequal-mass cases have zero deformation.
The largest variation of the difference over frequency was below
$2\times10^{-11}$ radians. This checks implementation of the truncated phase,
independent of its accuracy as physics.

```py
import lal
import lalsimulation as ls


def from_lal(A, e, tide, freq):
    d = lal.CreateDict()
    ls.SimInspiralWaveformParamsInsertTidalLambda1(d, tide)
    ls.SimInspiralWaveformParamsInsertTidalLambda2(d, tide)
    m1 = 0.5 * (1 + np.sqrt(1 - 4 * e))
    coeff = ls.SimInspiralTaylorF2AlignedPhasing(m1, 1 - m1, 0.0, 0.0, d)
    v = (3 / (128 * A * e)) ** 0.2 * np.cbrt(freq / 50)
    return sum(
        (coeff.v[k] + coeff.vlogv[k] * np.log(v)) * v ** (k - 5) for k in range(13)
    )


for A in [1800, 2660]:
    for e, tide in [(0.25, 0.0), (0.249, 0.0), (0.15, 0.0), (0.25, 800.0)]:
        testf = np.geomspace(20, 800, 1000)
        err = f2(A, e, tide) @ basis(testf)[:-1] - from_lal(A, e, tide, testf)
        print(A, e, tide, np.ptp(err))
        assert np.ptp(err) < 1e-9
```
