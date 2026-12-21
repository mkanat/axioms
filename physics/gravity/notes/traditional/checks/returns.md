# Fitting a comparison with past turns

> **[Traditional physics and experiments](../README.md)** · Earlier turns are
> weighted under a particular model of delayed orbital loss.

[Derivation](../early_orbits/return_calculation.md) ·
[What we found](../early_orbits/predicting_the_signal.md) ·
[Data and sources](../verification.md#comparing-earlier-turns)

This calculation uses the
[shared routines and data reader](GW170817.md#shared-fitting-routines) from the
first analysis. Put the following in one directory.

- [GW170817.md](https://raw.githubusercontent.com/mkanat/axioms/main/physics/gravity/notes/traditional/checks/GW170817.md)
  and
  [returns.md](https://raw.githubusercontent.com/mkanat/axioms/main/physics/gravity/notes/traditional/checks/returns.md)
- The
  [two cleaned GW170817 files](../early_orbits/chirp_calculation.md#reproducing-the-calculation)
- For the last section only, the
  [Livingston file for GW190425](https://gwosc.org/eventapi/json/GWTC-2.1-confident/GW190425/v3/L-L1_GWOSC_4KHZ_R1-1240213455-4096.hdf5)

Run the command from that directory. We used Python 3.13 with NumPy 2.5.5, SciPy
1.18.1 and h5py 3.16.0. The program prints more digits than warranted by the
physical precision so we can compare runs. Small numerical differences are
possible.

````sh
{
  awk '/^## Measuring the two intervals$/ {exit} /^```python$/ {inside=1; next} /^```$/ {inside=0} inside' GW170817.md
  awk '/^```python$/ {inside=1; next} /^```$/ {inside=0} inside' returns.md
} | OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -
````

## Fit the middle band and predict the outer two

The columns of the phase basis correspond to the three terms in the multiplier
of the leading time, plus the time shifts. The supplied starting values
reproduce the local optima of an earlier search. They are numerical guesses for
the fit. The data determine the two parameters and the detector offsets. We
check the gradient at the solution and the count bound. Each prediction table
lists the expected component, measured component and component a quarter cycle
away. The first row is 20 to 25 Hz and the second is 400 to 800 Hz.

```python
from scipy.interpolate import CubicSpline
from scipy.optimize import minimize_scalar

all_f = rfftfreq(256 * rate, 1 / rate)
which = (all_f >= 20) & (all_f < 800)
F = all_f[which]
window = data[:, 1594 * rate : 1850 * rate]
D = transform(window, span=256, begin=1594, band=which, f=F, taper=5)
Sn = spectrum(data[:, 64 * rate : 1536 * rate], selected=F)
pivot = 50


def base(freq, p):
    q = freq / pivot
    n = p - 5 / 3
    return (40 / 9) / (n * (n - 1)) * q**n


def three_basis(F, count=2):
    Z = np.zeros((count, count + 3, len(F)))
    Z[:, :3] = np.stack([base(F, p) for p in (0, 2 / 3, 1)])
    Z[np.arange(count), 3 + np.arange(count)] = 2 * pi * F
    return Z


def series_coeff(par):
    A, Y = par[:2]
    return np.r_[A, 3 * A * Y, -4 * pi * A * Y**1.5, par[2:]]


def derivative(par):
    A, Y = par[:2]
    mat = np.zeros((len(par) + 1, len(par)))
    mat[:3, :2] = [[1, 0], [3 * Y, 3 * A], [-4 * pi * Y**1.5, -6 * pi * A * Y**0.5]]
    mat[3:, 2:] = np.eye(len(par) - 2)
    return mat


def fit_series(freq, X, noise, seed):
    basis = three_basis(freq, len(X))
    C, w = weights(freq, X, noise)
    centered = basis - (basis * w[:, None, :]).sum(2, keepdims=True)
    gram = np.einsum("ijk,ilk,ik->jl", centered, centered, w)
    J = derivative(seed)
    step = np.linalg.inv(np.linalg.cholesky(J.T @ gram @ J)).T
    origin = C * np.exp(1j * np.einsum("ijk,j->ik", basis, series_coeff(seed)))
    m2 = np.linalg.norm(origin.sum(1)) ** 2

    def objective(dx):
        par = seed + step @ dx
        shifts = series_coeff(par) - series_coeff(seed)
        z = origin * np.exp(1j * np.einsum("ijk,j->ik", centered, shifts))
        match = z.sum(1)
        jac = 1j * np.einsum("ijk,ik->ij", centered, z) @ derivative(par) @ step
        return -0.5 * np.vdot(match, match).real / m2, -(match.conj() @ jac).real / m2

    opt = minimize(
        objective,
        np.zeros(len(seed)),
        jac=True,
        method="L-BFGS-B",
        options={"gtol": 1e-8, "ftol": 1e-15, "maxls": 50},
    )
    if np.linalg.norm(opt.jac, ord=np.inf) > 1e-5:
        raise ArithmeticError(opt)
    par = seed + step @ opt.x
    if not 0 < 3 / (128 * par[0] * par[1] ** 2.5) <= 0.25:
        raise ArithmeticError(par)
    match = (C * np.exp(1j * np.einsum("ijk,j->ik", basis, series_coeff(par)))).sum(1)
    return par, match


train = (F >= 25) & (F < 400)
outer = [(F >= 20) & (F < 25), (F >= 400) & (F < 800)]


def measured(par, match, noise):
    ph = np.einsum("ijk,j->ik", three_basis(F), series_coeff(par))
    h = F ** (-7 / 6) * np.exp(-1j * ph)
    norm = np.sqrt(4 / 256 * np.sum(abs(h[:, train]) ** 2 / noise[:, train], axis=1))
    return h * (match / norm)[:, None]


def readout(pred, rec, noise):
    out = []
    for take in outer:
        h, x, S = pred[:, take], rec[:, take], noise[:, take]
        a = np.sqrt(4 / 256 * np.sum(abs(h) ** 2 / S))
        z = 4 / 256 * np.sum(h.conj() * x / S) / a
        out.append([a, z.real, z.imag])
    return np.array(out)


def train_check(rec, noise, seed):
    par, z = fit_series(F[train], rec[:, train], noise[:, train], seed)
    h = measured(par, z, noise)
    return par, z, h, readout(h, rec, noise)


seed0 = np.array([2655.0, 0.0185, 0.0182, 0.01485])
actual, z0, model, reading = train_check(D, Sn, seed0)
print("event", actual, abs(z0), reading)


def free_fit(freq, data, noise, par):
    C, w = weights(freq, data, noise)
    return refine(C, w, three_basis(freq, len(data)), series_coeff(par))


def compare(freq, data, noise, par, z):
    free, scores = free_fit(freq, data, noise, par)
    A, Y = par[:2]
    eta = 3 / (128 * A * Y**2.5)
    print(
        "Scale, count fraction and turnover in Hz", Y, eta, 50 / (4 * pi**2 * Y) ** 1.5
    )
    print("Constrained and free scores", np.linalg.norm(z), np.linalg.norm(scores))
    print("Free coefficients", free[:3])
    return free, scores


free, scores = compare(F[train], D[:, train], Sn[:, train], actual, z0)
other = F ** (-7 / 6) * np.exp(-1j * np.einsum("ijk,j->ik", three_basis(F), free))
norm = np.sqrt(4 / 256 * np.sum(abs(other[:, train]) ** 2 / Sn[:, train], axis=1))
print("Free prediction", readout(other * (scores / norm)[:, None], D, Sn))
```

```text
Number of frequencies 9600 with spacing in Hz 0.0078125
event [2.65497702e+03 1.85001305e-02 1.81971688e-02 1.48469143e-02] [18.98592419 27.34280286] [[ 3.80325424  2.85562743 -4.30220805]
 [ 4.86209021  3.12164521  3.72154312]]
Scale, count fraction and turnover in Hz 0.018500130455330444 0.18963283662364525 80.1065840941435
Constrained and free scores 33.28804869276824 33.309789759741804
Free coefficients [2658.43334378  139.37375265  -79.44902395]
Free prediction [[ 3.80522694  4.46926212 -3.07821059]
 [ 4.86564025  1.28474855  4.15588743]]
```

## Recovery trials

Fit only 25 to 400 Hz, using each of six consecutive earlier stretches with the
fitted signal added. Use the other half of the six records to estimate the
noise. First change the starting phase in quarter cycles. Then slide the signal
earlier in steps of five seconds through 75 seconds. Moving the noise later by
the same amount in Fourier phase gives the same test. The two sets of trials
share the first placement. For each band the error is the square of the
difference in the first two columns plus the square of the last.

```python
before6 = data[:, 32 * rate : 1568 * rate].reshape(2, 6, -1)
space = transform(before6, span=256, begin=1594, band=which, f=F, taper=5)
spectra = [
    spectrum(before6[:, 3 * i : 3 * (i + 1)].reshape(2, -1), selected=F)
    for i in range(2)
]


def errors(rows):
    return (rows[..., 0] - rows[..., 1]) ** 2 + rows[..., 2] ** 2


def attempt(job):
    i, k, shift = job
    noise = spectra[1 - i // 3]
    if shift:
        obs = space[:, i] * np.exp(-2j * pi * F * 5 * k) + model
    else:
        obs = space[:, i] + (1j**k) * model
    _, _, _, result = train_check(obs, noise, actual)
    return errors(result)


ref = errors(reading)
print("Event discrepancies", ref, ref.sum())
with ThreadPoolExecutor(max_workers=3) as pool:
    for shift, reps in [(False, 4), (True, 16)]:
        tasks = [(i, k, shift) for i in range(6) for k in range(reps)]
        trials = np.array(list(pool.map(attempt, tasks)))
        combined = trials.sum(1)
        print(
            len(trials), "trials. Largest discrepancies", trials.max(0), combined.max()
        )
        print(
            "At least as large as the event",
            np.sum(trials >= ref, axis=0),
            np.sum(combined >= ref.sum()),
        )
```

```text
Event discrepancies [19.40699064 16.87903195] 36.28602259576596
24 trials. Largest discrepancies [10.47650744  8.80529081] 14.05388289287351
At least as large as the event [0 0] 0
96 trials. Largest discrepancies [18.40754018 36.39806626] 36.58714576783326
At least as large as the event [0 4] 1
```

## Variations

Repeat with different noise estimates, later starts and another cut around the
Livingston disturbance. The six values for each variation are the scale, count
fraction, score, two components a quarter cycle away from the prediction and
total error. Finally fit the whole range from 20 to 800 Hz.

```python
def quality(par, z, measurement):
    rr = measurement
    score = np.linalg.norm(z)
    eta = 3 / (128 * par[0] * par[1] ** 2.5)
    dif = (rr[:, 1] - rr[:, 0]) ** 2 + rr[:, 2] ** 2
    return np.r_[par[1], eta, score, rr[:, 2], dif.sum()].round(5)


def variants():
    for dur in (16, 64):
        ns = spectrum(data[:, 64 * rate : 1536 * rate], seconds=dur, selected=F)
        par, z, _, r = train_check(D, ns, actual)
        print("PSD", dur, quality(par, z, r))
    for back in [5, 10, 16, 25]:
        x = transform(
            data[:, (1594 + back) * rate : (1850 + back) * rate],
            span=256,
            begin=1594 + back,
            band=which,
            f=F,
            taper=5,
        )
        par, z, _, r = train_check(x, Sn, actual)
        print("time", back, quality(par, z, r))
    x = window.copy()
    t = np.arange(256 * rate) / rate + 1594 - reference
    x[1] *= np.clip((abs(t + 1.1) - 0.35) / 0.1, 0, 1)
    par, z, _, r = train_check(
        transform(x, span=256, begin=1594, band=which, f=F, taper=5), Sn, actual
    )
    print("L cut", quality(par, z, r))


variants()
all_params, all_z = fit_series(F, D, Sn, actual)
compare(F, D, Sn, all_params, all_z)
```

```text
PSD 16 [ 1.850000e-02  1.896600e-01  3.316723e+01 -4.314080e+00  3.594290e+00
  3.647221e+01]
PSD 64 [ 1.847000e-02  1.903900e-01  3.377863e+01 -4.473870e+00  3.941170e+00
  4.185106e+01]
time 5 [ 1.850000e-02  1.897300e-01  3.321143e+01 -4.308390e+00  3.666310e+00
  3.630430e+01]
time 10 [ 1.849000e-02  1.897900e-01  3.320993e+01 -4.317490e+00  3.663540e+00
  3.685010e+01]
time 16 [ 1.849000e-02  1.897800e-01  3.320087e+01 -4.326020e+00  3.689660e+00
  3.704552e+01]
time 25 [ 1.850000e-02  1.897600e-01  3.320658e+01 -4.317260e+00  3.659400e+00
  3.666237e+01]
L cut [ 1.849000e-02  1.899300e-01  3.160145e+01 -4.306280e+00  2.919360e+00
  2.923736e+01]
Scale, count fraction and turnover in Hz 0.018752676479370598 0.18331289597259895 78.49382764570318
Constrained and free scores 33.953708389694775 33.985158572312876
Free coefficients [2657.13126205  144.41938285  -82.93872906]
```

## Use the full circular proposal

Integrate its phase curvature twice numerically. Choose the two constants of
integration to set both phase and slope to zero at 50 Hz. The fitted times
therefore have a different origin. First reproduce a local optimum without the
count bound. Then solve for the nearby point on the fitted curve where the
counts are equal. Neither search proves global optimality. The
[bound on the three ratios](../early_orbits/return_calculation.md#what-if-the-counts-are-different)
uses a separate argument.

```python
def full(y):
    u = y
    for i in range(6):
        u = u - (u**3 + (3 * u - 1) * y**3) / (3 * u**2 + 3 * y**3)
    return (1 - 6 * u) / ((1 - 2 * u) * (1 - 3 * u) ** (7 / 3) * (1 + 4 * pi * y**1.5))


def full_phase(freq, Y):
    x = np.geomspace(0.375, 16, 4097)
    h = full(Y * x ** (2 / 3))
    w = (40 / 9) * x ** (-11 / 3) * h
    for i in range(2):
        w = cumulative_simpson(w, x=x, initial=0)
        w -= CubicSpline(x, w)(1.0)
    return CubicSpline(x, w)(freq / pivot)


freq = F[train]
event_C, event_w = weights(freq, D[:, train], Sn[:, train])


def fixed_y(Y):
    columns = np.zeros((2, 3, len(freq)))
    columns[:, 0] = full_phase(freq, Y)
    columns[[0, 1], [1, 2]] = 2 * pi * freq
    seed = np.array([2664.0, -14.394, -14.399])
    par, score = refine(event_C, event_w, columns, seed)
    return np.linalg.norm(score), 3 / (128 * par[0] * Y**2.5), par


opt = minimize_scalar(
    lambda Y: -fixed_y(Y)[0],
    bounds=(0.0147, 0.0152),
    method="bounded",
    options={"xatol": 1e-10},
)
edge = brentq(lambda Y: fixed_y(Y)[1] - 0.25, 0.0164, 0.0167)
for Y in [opt.x, edge]:
    strength, eta, par = fixed_y(Y)
    print("Scale, count fraction, score and phase parameters", Y, eta, strength, par)
```

```text
Scale, count fraction, score and phase parameters 0.01494237809463207 0.3223241585495854 33.28320261956811 [2664.21410985  -14.39537814  -14.3987826 ]
Scale, count fraction, score and phase parameters 0.016542130050389712 0.2500000000126899 28.81292931817692 [2663.74531763  -14.39357604  -14.39820252]
```

## Second recording

Use the
[same Livingston file and time origin](GW190425.md#read-the-livingston-recording)
as in the two separate searches. The second fit removes four seconds around the
disturbance. The starting point is from a separate search of this event. The
numbers from GW170817 are not used as parameters.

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
    par, z = fit_series(fv, x, ns, np.array([1851.66, 0.02131, 0.01864]))
    print("Cut disturbance", gate)
    compare(fv, x, ns, par, z)
```

```text
Seconds with different flags near the event [1949 1950]
Time of the highest filtered peak from −70 to −50 seconds -61.0126953125
Cut disturbance False
Scale, count fraction and turnover in Hz 0.02131112714709568 0.19091261399438167 64.79190795340604
Constrained and free scores 11.85227637680183 11.854637648174158
Free coefficients [1850.13209728  121.97965643  -74.43763263]
Cut disturbance True
Scale, count fraction and turnover in Hz 0.02131393253141131 0.19084988811175388 64.77911630497316
Constrained and free scores 11.67276157604736 11.675339654826331
Free coefficients [1849.73701275  122.75146933  -74.84079714]
```

## How many legs fit

Use the three free coefficients to
[estimate the lag](../early_orbits/how_far_back.md) in units of the outward
journey. The calculation for GW190425 below uses the data with the disturbance
removed. The free coefficients for the uncut recording are printed in the
preceding section. Also try adding a fourth power to the curvature, then repeat
the three-power fits with the 96 shifted signals. They all use the same six
noise records as above.

```python
def infer_lag(coeff):
    a, b, c = coeff[:3]
    if a <= 0 or b <= 0:
        raise ArithmeticError(coeff)
    return -3 * np.sqrt(3) * c * np.sqrt(a) / (2 * pi * b**1.5)


def compare_lag(freq, x, s, coeff):
    c, w = weights(freq, x, s)
    basis = three_basis(freq, len(x))
    values, score = refine(c, w, basis, coeff)
    # Check sensitivity to one more term in the phase curvature
    plus = np.insert(basis, 3, base(freq, 4 / 3)[None, :], axis=1)
    longer, score2 = refine(c, w, plus, np.insert(values, 3, 0.0))
    print("Inferred lag and score", infer_lag(values), np.linalg.norm(score))
    print("Allow another power", longer[:4], np.linalg.norm(score2))
    if longer[1] > 0:
        print("Inferred lag with extra power", infer_lag(longer))


print("GW170817")
compare_lag(F[train], D[:, train], Sn[:, train], series_coeff(actual))
print("GW190425, after cutting the disturbance")
compare_lag(fv, x, ns, series_coeff(par))
print("GW170817 with outer bands")
compare_lag(F, D, Sn, series_coeff(all_params))


def lag_trial(job):
    i, k = job
    noise = spectra[1 - i // 3][:, train]
    x = space[:, i, train] * np.exp(-2j * pi * F[train] * 5 * k) + model[:, train]
    c, w = weights(F[train], x, noise)
    basis = three_basis(F[train], 2)
    fit, z = refine(c, w, basis, series_coeff(actual))
    return infer_lag(fit)


with ThreadPoolExecutor(max_workers=3) as pool:
    estimates = np.array(
        list(pool.map(lag_trial, [(i, k) for i in range(6) for k in range(16)]))
    )
print("When the true lag is 2", estimates.min(), np.median(estimates), estimates.max())
```

```text
GW170817
Inferred lag and score 2.0588844674571547 33.309789759741804
Allow another power [2627.25436797  280.16653796 -237.68891894   49.01192311] 33.37023691824444
Inferred lag with extra power 2.148511166380023
GW190425, after cutting the disturbance
Inferred lag and score 1.957290835760617 11.675339654826331
Allow another power [1848.44397595  128.61162116  -81.43508115    2.04356781] 11.675373682506256
Inferred lag with extra power 1.985163924681263
GW170817 with outer bands
Inferred lag and score 2.0371718533844088 33.985158572312876
Allow another power [2674.6097483    66.08403548    3.61733583  -26.0824613 ] 34.10542743920728
Inferred lag with extra power -0.2879892136594409
When the true lag is 2 1.9090167934876003 2.006098625236402 2.1141528582627895
```

## Allow the earlier turns to be slower

The [bound on the effect of earlier turns](../early_orbits/earlier_turns.md)
does not need the fitted frequency law. Here is a numerical example using the
first two-power fit anyway. Each row gives the present frequency, the
dimensionless rate of increase, the frequency 1,000 signal cycles earlier, the
fraction of the constant-frequency integral from those cycles, and an upper
bound on the remaining fraction from all older records. The last three lines
check the arithmetic in the bound. This section can also run by itself with
NumPy as `np`, `pi` from `math` and `brentq` from `scipy.optimize`.

```python
def check_history(current, order, cycles=1000):
    # z = log(current frequency / earlier frequency).
    # times integrates dt and turns integrates frequency times dt.
    q = current / 50
    A, B = 2717.66123, 51.0803614
    powers = np.array([8 / 3, 2])
    coeff = (
        np.array([(A - 0.45 * B) * q ** (-8 / 3), 0.45 * B * q**-2])
        * (40 / 9)
        / (100 * pi)
    )

    def primitive(z, offset):
        return sum(
            c * np.expm1(z * (p - offset)) / (p - offset) for p, c in zip(powers, coeff)
        )

    def turns(z):
        return current * primitive(z, 1)

    end = brentq(lambda z: turns(z) - cycles, 0, 3)
    nodes, weights_1d = np.polynomial.legendre.leggauss(order)
    count = np.arange(cycles)[:, None] + (nodes[None, :] + 1) / 2
    z = count / (current * coeff.sum())
    for _ in range(9):
        slope = current * sum(c * np.exp(z * (p - 1)) for p, c in zip(powers, coeff))
        z -= (turns(z) - count) / slope
    assert np.max(abs(turns(z) - count)) < 1e-9
    delay = 2 * pi * current * primitive(z, 0)
    # For delay in units of the current angular period divided by 2 pi,
    # d(delay)/d(phase) = current frequency / earlier frequency.
    ratio = 2 * np.sum(
        weights_1d * (2 * np.sin(pi * count) ** 2) * np.exp(z) / delay**2
    )
    older = 4 / (pi * 2 * pi * current * primitive(end, 0))
    epsilon = 1 / (pi * current * coeff.sum())
    return np.array([epsilon, current * np.exp(-end), ratio, older])


for current in [25, 50, 75, 100]:
    fine = check_history(current, 16)
    assert np.max(abs(fine - check_history(current, 8))) < 1e-10
    print(current, fine)

a = 1e-6
V = 0.5 + 1 / pi + 2 / pi**2
error = 0.001 / pi + 4 / (pi * (2 * pi * 1000 - 2 * a)) + 4 * a * V / pi
print("Bound on relative change", error)
for top, cap in [(0.020, 1.00286), (0.0525, 1.0007)]:
    weight = 4 * pi * (top * 2 ** (2 / 3)) ** 1.5
    limit = 0.00053 * weight / (1 + weight)
    print(
        "Upper Y, fractional bound, ratio ceiling",
        top,
        limit,
        cap * (1 + limit) / (1 - limit),
    )
```

```text
25 [5.23193007e-05 2.16189878e+01 9.99897809e-01 1.87727458e-04]
50 [1.65583552e-04 3.43680330e+01 9.99891721e-01 1.63851911e-04]
75 [3.24611602e-04 4.12961587e+01 9.99877695e-01 1.41282568e-04]
100 [5.23096123e-04 4.52554351e+01 9.99855548e-01 1.22398044e-04]
Bound on relative change 0.0005222521703153719
Upper Y, fractional bound, ratio ceiling 0.02 3.517518000231965e-05 1.0029305540437856
Upper Y, fractional bound, ratio ceiling 0.0525 0.00012303656660105325 1.00094627568531
```
