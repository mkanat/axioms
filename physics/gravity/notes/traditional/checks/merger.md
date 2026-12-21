# Comparing an equal pair with GW150914

> **[Traditional physics and experiments](../README.md)** · The calculation
> tests a model of a binary merger against a recorded signal.

[Results](../waves/merger_and_speed.md) · [Source record](../verification.md)

This is a frequency-domain comparison of a numerical solution with two measured
strains. The public files below total about 405 MB. Put these in a subdirectory
called `data`, keeping the indicated names.

| Name                                       | Data                                                                                                                                  |
| ------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------- |
| `H-H1_LOSC_4_V2-1126257414-4096.hdf5`      | [Hanford](https://gwosc.org/GW150914data/H-H1_LOSC_4_V2-1126257414-4096.hdf5)                                                         |
| `L-L1_LOSC_4_V2-1126257414-4096.hdf5`      | [Livingston](https://gwosc.org/GW150914data/L-L1_LOSC_4_V2-1126257414-4096.hdf5)                                                      |
| `rhOverM_Asymptotic_GeometricUnits_CoM.h5` | [SXS:BBH:0001, Lev5](https://zenodo.org/api/records/3312723/files/SXS:BBH:0001/Lev5/rhOverM_Asymptotic_GeometricUnits_CoM.h5/content) |

The two strain files come from the
[Gravitational Wave Open Science Center](https://gwosc.org/events/GW150914/),
with data provided by LIGO. We used the
[SXS catalog](https://data.black-holes.org/waveforms/) simulation evolved with
SpEC and published by Lovelace and colleagues in
[Zenodo record 3312723](https://doi.org/10.5281/zenodo.3312723). The
[metadata](https://zenodo.org/api/records/3312723/files/SXS:BBH:0001/Lev5/metadata.json/content)
identify the initial pair and the reference time. See
[Mroué et al.](https://arxiv.org/abs/1304.6077) and
[Boyle et al.](https://arxiv.org/abs/1904.04831).

Download
[the Markdown](https://raw.githubusercontent.com/mkanat/axioms/main/physics/gravity/notes/traditional/checks/merger.md)
and run in the directory containing `data`. We used Python 3.13 with NumPy
2.5.5, SciPy 1.18.1 and h5py 3.16.0. The last section is the slowest and uses
several CPU cores. To skip it, put `/^## Trials/ {exit}` at the start of the
`awk` program.

````sh
awk '/^```python$/ {inside=1; next} /^```$/ {inside=0} inside' merger.md |
  OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -
````

## Prepare the recordings and the numerical solution

Use the dominant complex $(2,2)$ mode. Conjugate it for the positive-frequency
branch of a Fourier transform with a negative exponent. Shift the peak of its
magnitude to zero. For a duration scale $T$ seconds the frequency argument is
$Tf$. The amplitude factor $T$ from changing variables in the Fourier integral
is absorbed into each detector's fitted response. The fit predicts relative
amplitudes across frequency. It makes no prediction of the distance to the
source.

The numerical solution starts before the observed band. Drop times before the
reference of 320 simulation units and taper the ends. To estimate noise, omit
the 64 seconds around the event and 32 seconds at each file boundary. We take
the median Welch spectrum on the concatenation. The event calculation uses an
eight-second window with a half-second taper at each end.

```python
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path

import h5py
import numpy as np
from scipy import signal
from scipy.fft import rfftfreq, rfft, fft, ifft
from scipy.interpolate import CubicSpline
from scipy.optimize import minimize

root = Path("data")


def checked(name, digest):
    source = root / name
    assert sha256(source.read_bytes()).hexdigest() == digest, source
    return source


path = checked(
    "rhOverM_Asymptotic_GeometricUnits_CoM.h5",
    "d760add0693e458781f8db9958b4669971e816d7c026cdbe5f09b7d8fd6bd21f",
)


def waveform(order=2, power=19, dt=0.25):
    with h5py.File(path) as source:
        t, real, imag = source[f"Extrapolated_N{order}.dir/Y_l2_m2.dat"][:].T
    h = real - 1j * imag
    peak = t[np.argmax(abs(h))]
    keep = t >= 320
    u = np.arange(np.ceil((320 - peak) / dt), np.floor((t[-1] - peak) / dt))
    time = dt * u + peak
    early = (time - 320) / 1000
    late = (t[-1] - time) / 100
    taper = np.sin(np.pi / 2 * np.clip(np.minimum(early, late), 0, 1)) ** 2
    values = np.zeros(2**power, dtype=complex)
    values[u.astype(int)] = CubicSpline(t[keep], h[keep])(time) * taper
    y = fft(values) * dt
    grid = np.arange(len(y) // 2) / (dt * len(y))
    return CubicSpline(grid, y[: len(grid)])


sample = 4096
span = 8
reference = 2048.4  # GPS 1126259462.4
freq = rfftfreq(sample * span, 1 / sample)
mask = (freq >= 35) & (freq < 350)
f = freq[mask]
df = 1 / span


def open_pair():
    hashes = [
        "535e16540491972a1dcd2267f7cf8e7298bb25f2b16eb287f8f4310daacd7800",
        "bbd490e1e0de1e360e1eac1e2a82735a4bbe9837edf5b1eabb091ad4201eddb4",
    ]
    out = []
    highpass = signal.butter(6, 15, fs=sample, btype="highpass", output="sos")
    for d, digest in zip(("H", "L"), hashes):
        name = f"{d}-{d}1_LOSC_4_V2-1126257414-4096.hdf5"
        with h5py.File(checked(name, digest)) as file:
            assert file["meta/GPSstart"][()] == 1126257414
            assert np.all(file["quality/simple/DQmask"][:] == 127)
            x = file["strain/Strain"][:] * 1e21
        assert x.size == sample * 4096 and np.isfinite(x).all()
        out.append(signal.sosfiltfilt(highpass, x))
    return np.stack(out)


def spectrum(samples, seconds=16):
    bins, p = signal.welch(
        samples,
        fs=sample,
        window="hann",
        nperseg=seconds * sample,
        noverlap=seconds * sample // 2,
        average="median",
    )
    return np.stack([np.interp(f, bins, row) for row in p])


def extract(x):
    window = signal.windows.tukey(span * sample, alpha=1 / span)
    return (
        rfft(x * window, axis=-1)[..., mask]
        * np.exp(2j * np.pi * f * (reference - 2044))
        / sample
    )


data = open_pair()
event = extract(data[:, 2044 * sample : 2052 * sample])
noise = spectrum(
    np.hstack(
        [data[:, 32 * sample : 2016 * sample], data[:, 2080 * sample : 4064 * sample]]
    )
)
wave = waveform()
```

## Find the scale and the responses

Use half-open frequency intervals. First search from 200 to 600 microseconds in
steps of two. For each detector independently search offsets within about 100 ms
by inverse Fourier transformation. Removing the first frequency bin offset of a
band rotates the complex match by a time-dependent phase. Since we use its
absolute value for the time search, the maximizing time is unchanged. Refine all
three parameters with the actual frequencies, including normalization
derivatives, and recompute the complex responses.

For detector $i$ put $w_i(f)=4\Delta f/S_i(f)$. If $u_i$ is the forecast shape
including the time shift and divided by its noise-weighted norm in the fitting
band, the best complex response there is $z_i=\sum_f w_i u_i^*d_i$. The score is
$\rho=(\sum_i|z_i|^2)^{1/2}$. The forecast in a new band is $z_i u_i$ with both
the response and the normalization still from the fitting band.

For a fixed predicted waveform $h$, let $a^2=\sum_{i,f}w_i|h_i|^2$ and
$Z=\sum_{i,f}w_i h_i^* d_i/a$ in the new band. Expected strength is $a$. The
gain over predicting zero is $a\operatorname{Re}Z-a^2/2$ under a Gaussian noise
approximation. We also compare the best separate fits to the best shared fit,
using the difference of summed squared scores.

```python
def bank(cut, psd, shape, step=2):
    scale = np.arange(200, 600.01, step)
    freq = f[cut]
    height = shape(1e-6 * scale[:, None] * freq)
    wt = (4 * df) / psd[:, cut]
    norm = np.sqrt(wt @ (abs(height) ** 2).T)
    templates = height.conj()[None, :, :] * wt[:, None, :] / norm[:, :, None]
    n = span * 1024
    offset = np.arange(-102, 103)

    def search(rec):
        q = ifft(templates * rec[:, None, cut], n=n, axis=-1) * n
        power = abs(q[:, :, offset]) ** 2
        k = np.argmax(power.max(axis=2).sum(axis=0))
        times = offset[power[:, k].argmax(axis=1)] / 1024
        return np.r_[scale[k], 1e3 * times]

    return search


def refine(rec, psd, shape, cut, start):
    freq = f[cut]
    wt = 4 * df / psd[:, cut]
    obs = rec[:, cut]

    def evaluate(p, return_signal=False):
        mass = p[0] * 1e-6
        x = mass * freq
        h = shape(x)
        normal = np.sqrt(wt @ abs(h) ** 2)[:, None]
        unit = h * np.exp(-2j * np.pi * freq * p[1:, None] * 1e-3) / normal
        wh = (unit.conj() * obs) * wt
        z = wh.sum(1)
        if return_signal:
            scale = z[:, None] / normal
            return z, shape(mass * f) * np.exp(
                -2j * np.pi * f * p[1:, None] * 1e-3
            ) * scale
        d = 1e-6 * freq * shape(x, 1)
        grad_m = (
            wh @ (d / h).conj() - z * (wt @ (h.conj() * d).real) / normal[:, 0] ** 2
        )
        grad_t = wh @ (2j * np.pi * freq * 1e-3)
        grad = -np.r_[np.vdot(z, grad_m).real, (z.conj() * grad_t).real]
        return -0.5 * np.vdot(z, z).real, grad

    opt = minimize(
        evaluate,
        start,
        jac=True,
        method="L-BFGS-B",
        bounds=[(200, 600), (-100, 100), (-100, 100)],
        options={"gtol": 1e-8, "ftol": 1e-14, "maxls": 50},
    )
    p = opt.x
    bounds = np.array([[200, 600], [-100, 100], [-100, 100]])
    projected = p - np.clip(p - opt.jac, bounds[:, 0], bounds[:, 1])
    if np.linalg.norm(projected, ord=np.inf) > 1e-4:
        raise ArithmeticError(opt)
    z, h = evaluate(p, True)
    return p, z, h


def out_of_band(rec, psd, signal, cut):
    h = signal[:, cut]
    wt = 4 * df / psd[:, cut]
    norm = np.sqrt(np.sum(abs(h) ** 2 * wt, axis=1))
    total = np.linalg.norm(norm)
    score = np.sum(h.conj() * rec[:, cut] * wt, axis=1)
    z = score.sum() / total
    ll = score.sum().real - total**2 / 2
    return np.array([total, z.real, z.imag, ll]), score / norm, norm


def experiment(psd, shape, split=100, step=2):
    cuts = [f < split, f >= split, f > 0]
    seeds = [bank(c, psd, shape, step) for c in cuts]

    def fit(rec, verbose=False):
        fits = [refine(rec, psd, shape, c, seed(rec)) for c, seed in zip(cuts, seeds)]
        early, late, both = fits
        a, b, c = np.array([np.linalg.norm(z) for _, z, _ in fits])
        tension = a**2 + b**2 - c**2
        results, components, amplitudes = out_of_band(rec, psd, early[2], cuts[1])
        combined = a**2 + 2 * results[-1]
        if verbose:
            for p, z, h in fits:
                print("scale (us), delays (ms), scores", p, abs(z), np.linalg.norm(z))
            print(
                "Expected and measured components per detector", amplitudes, components
            )
            print("Combined norm, aligned, quadrature, log gain", results)
            print(
                "Separately fitted vs shared, predictive vs fitted",
                tension,
                c**2 - combined,
            )
        return np.r_[
            results,
            tension,
            c**2 - combined,
            early[0][0],
            late[0][0],
            both[0][0],
            components[1].imag,
            early[0][2] - both[0][2],
        ], both[2]

    return fit


np.set_printoptions(precision=5)
primary = experiment(noise, wave)
observed, template = primary(event, True)
```

For the primary split the first two fits are below and above 100 Hz. The third
is the joint fit. A positive offset is after GPS 1126259462.4. The last two
numbers are twice the improvements in log likelihood from letting the two bands
fit separately instead of together, and from fitting jointly instead of freezing
the low-frequency parameters.

```text
scale (us), delays (ms), scores [352.69628  23.71576  15.73374] [13.15949  9.05925] 15.976304562285936
scale (us), delays (ms), scores [338.78934  24.08276  17.16783] [13.70961  9.9463 ] 16.937596070054795
scale (us), delays (ms), scores [347.58787  23.79955  16.79794] [18.99002 13.4113 ] 23.248310115190698
Expected and measured components per detector [13.62208 10.49471] [13.55579+1.59647j  8.25536-4.88997j]
Combined norm, aligned, quadrature, log gain [ 17.19593  15.77674  -1.71968 123.44572]
Separately fitted vs shared, predictive vs fitted 1.6405448871759063 38.350183148770554
```

## Sensitivity and settling

Move the split. Also try extrapolation orders 3 and 4, halve the sampling
interval with twice the transform size, and use different stretches and
intervals to estimate the noise. The alternative checks halve the search spacing
as well. The last calculation fits the phase and log amplitude of the
**simulation** after the peak. The fitted low-frequency scale sets the
conversion to hertz and milliseconds. The terminal simulated waveform becomes
very small, so we show the change in results with the fit interval.

```python
def split_checks():
    for split in [80, 90, 100, 110, 120, 150, 180, 200, 220, 250]:
        p, z, h = refine(
            event, noise, wave, f < split, bank(f < split, noise, wave)(event)
        )
        out, _, _ = out_of_band(event, noise, h, f >= split)
        print("split", split, p.round(3), np.linalg.norm(z).round(3), out.round(2))
    for shape, ns in [
        (waveform(order=3), noise),
        (waveform(order=4), noise),
        (waveform(power=20, dt=0.125), noise),
        (wave, spectrum(data[:, : 2016 * sample], 8)),
        (wave, spectrum(data[:, 2080 * sample :], 32)),
    ]:
        r, _ = experiment(ns, shape, step=1)(event)
        print("alternate", r.round(3))


split_checks()


def settle():
    with h5py.File(path) as source:
        t, a, b = source["Extrapolated_N2.dir/Y_l2_m2.dat"][:].T
    t -= t[np.argmax(a * a + b * b)]
    h = a - 1j * b
    for low in [10, 20, 30, 40]:
        use = (t >= low) & (t < low + 40)
        w = np.polyfit(t[use], np.unwrap(np.angle(h[use])), 1)[0]
        decay = -np.polyfit(t[use], np.log(abs(h[use])), 1)[0]
        T = observed[6] * 1e-6
        print(
            "ring interval",
            low,
            "to",
            low + 40,
            "frequency, decay time ms",
            w / (2 * np.pi * T),
            T * 1000 / decay,
        )


settle()
```

## Trials in other records

Add the joint fit to 496 nonoverlapping eight-second stretches. The noise
spectrum is shared and estimated using these same stretches. Each injected
signal has the phase and amplitude fitted to the event. Search all three bands
again on each trial. We use the same records at all three splits. These are
sensitivity checks using real detector noise. Their counts are not independent
probabilities for three different events.

The eleven columns are the expected strength, measured in-phase and quadrature
components, log gain, two differences in squared scores, lower-band, upper-band
and joint scales, Livingston's separate quadrature component, and the change in
its fitted time from joint to lower band. The output also gives counts for three
absolute differences and for negative gains.

```python
earlier = data[:, 32 * sample : 2016 * sample]
later = data[:, 2080 * sample : 4064 * sample]
records = extract(np.hstack((earlier, later)).reshape(2, -1, span * sample)).transpose(
    1, 0, 2
)


def inject(split):
    joint = experiment(noise, wave, split)
    target, full = joint(event)

    def fit_trial(record):
        r, _ = joint(record + full)
        return r

    with ThreadPoolExecutor(max_workers=4) as pool:
        controls = np.stack(list(pool.map(fit_trial, records)))
    print("Split", split, "Hz.", len(controls), "trials")
    print("Observed", target)
    print("Quantiles", np.percentile(controls, [5, 50, 95], axis=0))
    print("At least as large as observed", np.sum(controls >= target, axis=0))
    print(
        "Differences as large in scale, L quadrature and L timing",
        np.sum(abs(controls[:, 6] - controls[:, 7]) >= abs(target[6] - target[7])),
        np.sum(abs(controls[:, 9:]) >= abs(target[9:]), axis=0),
    )
    print("Minimum tension", np.min(controls[:, 4:6], axis=0))
    print("Negative log gains", np.sum(controls[:, 3] < 0))


for split in (100, 80, 200):
    inject(split)
```

| Split in Hz | Scale differences as large as observed | Livingston quadratures as large in magnitude | Negative gains |
| ----------: | -------------------------------------: | -------------------------------------------: | -------------: |
|          80 |                                    148 |                                          139 |            313 |
|         100 |                                    247 |                                          271 |             98 |
|         200 |                                    303 |                                          158 |              1 |
