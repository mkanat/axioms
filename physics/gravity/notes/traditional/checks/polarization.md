# Repeating the three-detector comparison

> **[Traditional physics and experiments](../README.md)** · The detector data
> constrain polarization through the assumed response and delays.

[Results](../waves/three_receivers.md) · [Earlier phase fit](tides.md) ·
[Source checks](../verification.md#three-recordings-of-gw170817)

Get both sets of [data for GW170817](https://gwosc.org/events/GW170817/). Use
Hanford, Livingston and Virgo, HDF5, 4,096 samples per second. Keep the three
files **after** subtraction in the working directory. Put the three files
**before** subtraction in a subdirectory `data`. The readers below check all six
digests. The input names begin with `H-H1`, `L-L1` and `V-V1`.

Save the source Markdown of
[the first experiment](https://raw.githubusercontent.com/mkanat/axioms/main/physics/gravity/notes/traditional/checks/GW170817.md),
[the phase fit](https://raw.githubusercontent.com/mkanat/axioms/main/physics/gravity/notes/traditional/checks/tides.md)
and
[this calculation](https://raw.githubusercontent.com/mkanat/axioms/main/physics/gravity/notes/traditional/checks/polarization.md).
Use Python 3 with NumPy, SciPy, h5py and LALSuite. We used 3.13, 2.5.5, 1.18.1,
3.16.0 and 8.0.2 respectively. The command reads the first two detectors, adds
Virgo and applies the same phase routines to all three.

````sh
{
  awk '/^## Measuring the two intervals$/ {exit} /^```python$/ {p=1; next} /^```$/ {p=0} p' GW170817.md
  awk '/^## Geometry$/ {exit} /^```python$/ {p=1; next} /^```$/ {p=0} p' polarization.md
  awk '/^## Fit inside a band$/ {exit} /^```python$/ {p=1; next} /^```$/ {p=0} p' tides.md
  awk '/^## Geometry$/ {s=1} /^```python$/ {p=s; next} /^```$/ {p=0} p' polarization.md
} | OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -
````

```python
v1 = strain("V", "31626b9ea4b63cf35a163b95dc8c315162585d9e48d3c5a82332ffa069c1877d")
data = np.vstack((data, v1))
del v1
```

## Geometry

Take the [discovery position](https://arxiv.org/abs/1710.05452) and the
locations and arm tensors from LALSuite. Compute the columns explicitly. Check
time offsets and responses against
[LAL](https://lscsoft.docs.ligo.org/lalsuite/dev/lal/group___det_response__h.html).
Signs depend on the handedness of the transverse basis. Rotating the basis
leaves the two-column subspace unchanged.

```python
import lal
import numpy as np

ra = np.deg2rad((13 + 9 / 60 + 48.085 / 3600) * 15)
dec = -np.deg2rad(23 + 22 / 60 + 53.343 / 3600)
detectors = [
    lal.CachedDetectors[i]
    for i in [lal.LHO_4K_DETECTOR, lal.LLO_4K_DETECTOR, lal.VIRGO_DETECTOR]
]
R = np.array([d.response for d in detectors], dtype=float)
sites = np.array([d.location for d in detectors])
gps = lal.LIGOTimeGPS(1187008882.43)
gst = lal.GreenwichMeanSiderealTime(gps)


def response(sidereal):
    h = ra - sidereal
    c, s = np.cos(h), np.sin(h)
    C, S = np.cos(dec), np.sin(dec)
    n = np.array([C * c, C * s, S])
    p = np.array([-s, c, 0])
    q = np.array([-S * c, -S * s, C])
    tau = -sites @ n / lal.C_SI
    tensor = np.array([p @ R @ p - q @ R @ q, 2 * p @ R @ q]).T
    vector = np.array([2 * p @ R @ n, 2 * q @ R @ n]).T
    scalar = (p @ R @ p + q @ R @ q)[:, None]
    return tau, [tensor, vector, scalar]


tau, responses = response(gst)
for i, d in enumerate(detectors):
    assert abs(tau[i] - lal.TimeDelayFromEarthCenter(d.location, ra, dec, gps)) < 1e-11
    actual = np.array(lal.ComputeDetAMResponseExtraModes(d.response, ra, dec, 0.0, gst))
    print(d.frDetector.prefix, actual)
    for predicted, expected in zip(responses, [actual[:2], actual[4:6], actual[2:3]]):
        assert np.isclose(np.linalg.norm(predicted[i]), np.linalg.norm(expected))
print("tau", tau, "responses", responses)
```

## The first release

Crop both releases to the same GPS start. In `cut` the common taper ends 1.75 s
before the reference, well ahead of the glitch. In `same` apply the inverse
Tukey window specified by the [data release](https://gwosc.org/events/GW170817/)
at all three sites, centered on the Livingston glitch in GPS time. The common
window precedes the small time shifts to the geocenter. It therefore covers
slightly different parts of the signal at each site. The 256 s transform stops
before the affected last 150 s at Hanford.

```python
def before_cleaning(d, digest):
    path = Path(f"data/{d}-{d}1_LOSC_C00_4_V1-1187006834-4096.hdf5")
    assert sha256(path.read_bytes()).hexdigest() == digest
    with h5py.File(path) as h:
        assert h["meta/GPSstart"][()] == 1187006834
        x = h["strain/Strain"][206 * rate : (206 + 2048) * rate] * 1e22
    assert np.isfinite(x).all()
    high = signal.butter(6, 15, fs=rate, btype="highpass", output="sos")
    return signal.sosfiltfilt(high, x)


c00 = np.stack(
    [
        before_cleaning(
            "H", "9e3f8a3adb966f6d70eeade0bc44bea2344f85b2af5233a3cba34a723984c9e2"
        ),
        before_cleaning(
            "L", "48eedcf12e5c6d5fea68c8c66facae657b72ad65c5d405d543dd87fcdaef5e0b"
        ),
        before_cleaning(
            "V", "ed723e67105551a051b2758484b5b80a127f6b57f28174b460b17d3ee601b4cf"
        ),
    ]
)
s0 = spectrum(c00[:, 64 * rate : 1536 * rate], selected=F)


def transform_block(dataset, begin=1594, gate="none"):
    samples = dataset[:, begin * rate : (begin + 256) * rate].copy()
    t = np.arange(256 * rate) / rate
    if gate == "cut":
        samples *= np.clip((246.68 - t) / 0.5, 0.0, 1.0)
    if gate == "same" or gate == "L":
        dt = np.abs(t - (1187008881.389 - 1187007040 - 1594))
        mask = np.sin(0.5 * pi * np.clip((dt - 0.1) / 0.5, 0, 1)) ** 2
        samples[slice(None) if gate == "same" else 1] *= mask
    return transform(samples, span=256, begin=1594, band=which, f=F, taper=5)
```

## What we measure

Let $n$ be a unit vector perpendicular to the two response columns. For a scalar
we add a column allowing arbitrary strain at Virgo. In the frequency domain
first align the three data streams at Earth center. For the resulting data $x$
and the estimated one-sided noise spectra $S_i$, set

$$
y=n^{\mathsf T}x,\qquad
S=\sum_i n_i^2 S_i,\qquad
Z=\frac{4\Delta f\sum_f y(f)h(f)^*/S(f)}
{\sqrt{4\Delta f\sum_f |h(f)|^2/S(f)}}.
$$

The score is $|Z|$. Noise in the sites is treated as independent. For
independent stationary Gaussian noise and fixed exact spectra and filter, each
part of $Z$ has variance one. The earlier time shifts below check the scale in
the recordings. The signal cancels from $y$ frequency by frequency even for two
different incident shapes. A single filter $h$ can still miss other shapes in
the residual.

For $h$ we use $f^{-7/6}$ and the earlier phase fit with its two time offsets
replaced by a common geocentric shift of $-1$ millisecond. The two fitted
offsets corrected for the site delays were about $-0.92$ and $-1.03$ ms. We
rounded before taking projections. The amplitude estimate in a single instrument
divides its correlation by the **squared** norm of $h$ there. Band ends are
excluded.

For a fixed filter write $Z=\sum z_i$. Multiplying each strain by a constant
complex gain $g_i$ with $|g_i-1|\le r$ can move $Z$ by at most $r\sum|z_i|$.
Independent gains can attain the bound along any direction, so the radius needed
to reach zero is exactly $|Z|/\sum|z_i|$. We get 0.068 for tensor and 0.394 for
vector. For the further sensitivity test allow 7% in amplitude and 3 degrees in
phase at each LIGO site, 10% and 10 degrees for Virgo. Use the enclosing complex
disks. Sum the bounds per frequency group before subtracting from $|Z|$. This
can overestimate the effect. The discovery uncertainties are scales for this
exercise.

```python
np.set_printoptions(linewidth=120, precision=5, suppress=True)
dfreq = 1 / 256
# Use the earlier phase fit to the two LIGO recordings, through 800 Hz.
# One common offset relative to the 1842.43 s reference.
model = (2661.787054, 0.248283, 669.790817)
phi = f2(*model) @ basis(F)[:-1] - 2 * pi * F * 0.001
filt = F ** (-7 / 6) * np.exp(1j * phi)
align = np.exp(2j * pi * tau[:, None] * F)
assert np.allclose(D, transform_block(data))


def bandpass(lo, hi):
    return (F >= lo) & (F < hi)


all_bands = bandpass(20, 800)
middle = bandpass(25, 400)
early = bandpass(25, 95)
common = bandpass(51, 115)
selected = np.array(
    [
        bandpass(85, 121) | bandpass(128, 145),
        bandpass(51, 57) | bandpass(71, 80) | bandpass(95, 115),
        bandpass(73, 85) | bandpass(89, 122) | bandpass(130, 145),
    ]
)


def combined(response, band, noise):
    n = np.cross(*response.T)
    n /= np.linalg.norm(n)
    assert np.linalg.norm(n @ response) < 1e-12
    w = (4 * dfreq) * band / (n**2 @ noise)
    h = n[:, None] * w * filt * align
    return h / np.sqrt(w @ np.abs(filt) ** 2)


def amplitude_kernel(band, noise):
    w = (4 * dfreq) * band / noise
    return w * align * filt / (w @ np.abs(filt) ** 2)[:, None]


def amplitudes(x, noise, band):
    return (amplitude_kernel(band, noise) * x).sum(1)


def components(h, x):
    return (h * x).sum(1)


def statistics(x, noise, band):
    H, L, V = amplitudes(x, noise, band)
    out = [abs(H / L), abs(V / L)]
    if band.ndim == 1:
        for response in responses[:2]:
            z = components(combined(response, band, noise), x)
            out.append(abs(z.sum()))
    return np.array(out)


for desc, series, noise, gate, bands in [
    ("clean", data, Sn, "none", [all_bands, middle, common, selected]),
    ("clean", data, Sn, "cut", [early]),
    ("first", c00, s0, "cut", [early]),
    ("clean", data, Sn, "same", [middle, common, selected]),
    ("first", c00, s0, "same", [middle, common, selected]),
]:
    x = transform_block(series, gate=gate)
    for band in bands:
        print(desc, gate, band.sum(), statistics(x, noise, band))


# Calibration. For independent gains in |g-1| <= r, this is the smallest
# common r that could cancel the sum. The noise weights are kept fixed.
for response in responses[:2]:
    h = combined(response, all_bands, Sn)
    z = components(h, D)
    print("contributions", z, "gain radius", abs(z.sum()) / np.abs(z).sum())
    bound = np.array([0.07, 0.07, 0.10])
    angles = np.deg2rad([3.0, 3.0, 10.0])
    radius = np.abs((1 + bound) * np.exp(1j * angles) - 1)
    for edges in [[20, 800], [20, 40, 80, 160, 320, 640, 800]]:
        total = sum(
            np.abs(components(h * bandpass(a, b), D)) for a, b in zip(edges, edges[1:])
        )
        print("minimum", max(0.0, abs(z.sum()) - total @ radius))


# Data before and after cleaning at L. Use the same weights for both.
chosen = selected[1]
not_chosen = common & ~chosen
gate_on = transform_block(data, gate="same")
gate_off = transform_block(c00, gate="same")
for band in [middle, common, chosen, not_chosen]:
    A, B = [amplitudes(x, s0, band)[1] for x in (gate_on, gate_off)]
    print("Livingston", band.sum(), abs(A), abs(B), abs(A - B), abs(A - B) / abs(B))
```

## Earlier times

The first analysis used 256 s starting at second 1594 relative to
GPS 1187007040. Translate exactly the same filter in 19 earlier blocks of the
same length. Each block gives 68 reference times, seconds 176.43 through 243.43
of the block. This keeps the bulk of the 20–800 Hz signal template away from the
edges. The blocks overlap and share data with the noise estimate. The FFT
evaluates integer-second shifts by summing bins a whole number of Hz apart
first. Check one shift directly and inject two arbitrary complex functions as a
test of the cancellation.

```python
# The filter is the same at all candidate arrival times. For an integer
# offset the phase is identical in bins whose frequencies differ by 1 Hz.
def shifts(arr):
    assert arr.shape[-1] == len(F) and F[0] == 20 and F[-1] + dfreq == 800
    summed = arr.reshape(*arr.shape[:-1], -1, 256).sum(axis=-2)
    return (256 * ifft(summed, axis=-1))[..., -72:-4]


def control_filters():
    # pick one exact null combination for each hypothesis
    hs = [combined(r, all_bands, Sn) for r in responses[:2]]
    # scalar breathing response. H and L alone already constrain it.
    scalar = responses[2][:, 0]
    with_V_free = np.column_stack((scalar, [0.0, 0.0, 1.0]))
    hs.append(combined(with_V_free, all_bands, Sn))
    return np.array(hs)


hs = control_filters()
test = (hs * D).sum(axis=(1, 2))
print("nulls", test, abs(test))
diff = amplitude_kernel(chosen, Sn)[1] - amplitude_kernel(not_chosen, Sn)[1]
nominal = diff @ D[1]
print("Livingston contrast", nominal, abs(nominal))
scores = []
slices = []
contrasts = []
for start in range(0, 19 * 68, 68):
    x = transform_block(data, begin=start)
    scores.append(shifts((hs * x).sum(axis=1)))
    contrasts.append(shifts(diff * x[1]))
    sub = (4 * dfreq) * align[1] * filt * x[1] / Sn[1]
    slices.append((256 * ifft(sub[common].reshape(64, 256), axis=-1))[:, -72:-4])
    if start == 0:
        direct = (hs * x * np.exp(-2j * pi * F * 72)).sum(axis=(1, 2))
        assert np.allclose(scores[0][:, 0], direct)
assert 0.88 < abs(test[0]) < 0.92 and abs(test[1]) > 9 and abs(test[2]) > 10
for row, z in zip([*np.hstack(scores), np.hstack(contrasts)], [*test, nominal]):
    print(
        "N, >=, median, 95%, max",
        len(row),
        (abs(row) >= abs(z)).sum(),
        np.quantile(abs(row), [0.5, 0.95, 1.0]),
    )


# Check the projection itself. Any pair of shapes can be sent through
# the response, including waves with different phases and spectra.
rng = np.random.default_rng(170817)
for i, response in enumerate(responses[:2]):
    shapes = rng.standard_normal((2, len(F))) + 1j * rng.standard_normal((2, len(F)))
    injected = (response @ shapes) / align
    residues = (hs * injected).sum(axis=1)
    assert np.max(abs(residues[i])) < 1.0e-11
    print("other projection maximum", np.max(abs(residues[1 - i])))
```

## Selection of intervals

The [three sets of intervals](https://arxiv.org/abs/1804.03520) were used for
amplitude comparisons. They cannot be used directly to cancel arbitrary waves
since the instruments would be reporting different parts of the signal. In this
scan use the Livingston intervals. Keep the order, widths and enclosing band
fixed. Allow intervals to touch. Distribute 29 unused whole Hz among four gaps.
There are $\binom{32}{3}=4960$ placements.

Write $A,B$ for the sums of $4\Delta f|h|^2/S_i$ inside and outside a placement
within 51–115 Hz. Divide the difference in fitted complex amplitudes by
$\sqrt{1/A+1/B}$. Adding any fixed multiple of $h$ has zero effect. We test this
identity against each set of weights.

```python
def split_event(x, i):
    v = (4 * dfreq) * align[i] * filt * x[i] / Sn[i]
    return v[common].reshape(64, 256).sum(axis=1)


# At one-Hz resolution, vary the locations of the three intervals
# in their published order, preserving their lengths and search region.
intervals = []
for a in range(51, 81):
    for b in range(a + 6, 87):
        for c in range(b + 9, 96):
            intervals.append((a, b, c))
picks = np.array(intervals) - 51
fixed = intervals.index((51, 71, 95))
print("placements", len(intervals))
mask = np.zeros((len(picks), 64))
for n, (a, b, c) in enumerate(picks):
    mask[n, a : a + 6] = mask[n, b : b + 9] = mask[n, c : c + 20] = 1
assert np.all(mask.sum(1) == 35)
assert (mask[fixed].repeat(256) == chosen[common]).all()


def selection_kernel(i):
    w = (4 * dfreq) * abs(filt) ** 2 / Sn[i]
    bins = w[common].reshape(64, 256).sum(1)
    A = mask @ bins
    B = bins.sum() - A
    sigma = np.sqrt(1 / A + 1 / B)
    M = (mask / A[:, None] - (1 - mask) / B[:, None]) / sigma[:, None]
    assert np.max(abs(M @ bins)) < 1.0e-12
    return M, sigma


for i in range(3):
    M, sigma = selection_kernel(i)
    a = M @ split_event(D, i)
    print(
        "detector",
        i,
        "fixed",
        abs(a[fixed]),
        "max",
        abs(a).max(),
        "sigma",
        sigma[fixed],
    )
    if i == 1:
        assert abs(a[fixed] * sigma[fixed] - nominal) < 1e-10
        control = np.hstack(slices)
        peaks = np.abs(M @ control).max(axis=0)
        assert len(peaks) == 1292
        print(
            "selection",
            (peaks >= abs(a[fixed])).sum(),
            (peaks >= abs(a).max()).sum(),
            np.quantile(peaks, [0.5, 0.95, 1.0]),
        )
```

## Motion and arm travel

As a sensitivity check, estimate the time corresponding to each frequency from
the phase derivative divided by $2\pi$. Recalculate the orientation and
propagation delay at this time using uniform sidereal rotation. This uses a
slowly changing response approximation.

We can also integrate the linearized [light Rule](../waves/pulse_calculation.md)
along an outward and a return ray. Use the undisturbed path at this order since
its travel time is already stationary. Take a unit arm, $\mu$ its projection
along the propagation direction, $T$ its one-way light duration, $t$ the return
time and $s$ the duration along each leg. The wave is sampled at $t-2T+(1-\mu)s$
going out and $t-(1+\mu)T+(1+\mu)s$ coming back. For a harmonic, averaging over
$0\le s\le T$ gives the two sinc factors below. Divide by the response at normal
incidence to remove the common round-trip delay and averaging. The
normal-incidence magnitude alone at 800 Hz for 4 km would be 0.99925.

For complex columns the cross product is bilinear. Use it directly on the data
and its absolute square for noise power. This ideal light-trip correction tests
sensitivity to direction. The public strains already incorporate the actual
detector calibration. We haven't modeled the optical cavities or control system
separately.

```python
def arms(d):
    site = d.frDetector
    lon, lat = site.vertexLongitudeRadians, site.vertexLatitudeRadians
    east = np.array([-np.sin(lon), np.cos(lon), 0.0])
    up = np.array([np.cos(lon) * np.cos(lat), np.sin(lon) * np.cos(lat), np.sin(lat)])
    north = np.cross(up, east)

    def arm(az, alt):
        return np.cos(alt) * (np.cos(az) * north + np.sin(az) * east) + np.sin(alt) * up

    a = arm(site.xArmAzimuthRadians, site.xArmAltitudeRadians)
    b = arm(site.yArmAzimuthRadians, site.yArmAltitudeRadians)
    assert np.max(abs((np.outer(a, a) - np.outer(b, b)) / 2 - d.response)) < 1e-6
    return (a, b), (site.xArmMidpoint + site.yArmMidpoint) / lal.C_SI


def moving(rotate, finite):
    ts = np.gradient(phi, F) / (2 * pi)
    speed = (lal.GreenwichMeanSiderealTime(gps + 100) - gst) / 100
    theta = ra - gst - rotate * speed * ts
    c, s = np.cos(theta), np.sin(theta)
    C, S = np.cos(dec), np.sin(dec)
    n = np.array([C * c, C * s, S * np.ones(len(F))])
    p = np.array([-s, c, np.zeros(len(F))])
    q = np.array([-S * c, -S * s, C * np.ones(len(F))])
    phase = np.exp(-2j * pi * (sites @ n) * F / lal.C_SI)
    ant = np.zeros((3, 4, len(F)), complex)
    for i, d in enumerate(detectors):
        axes, T = arms(d)
        for sign, axis in zip([1, -1], axes):
            x, y, z = axis @ p, axis @ q, axis @ n
            mu = -z
            t = F * T
            # Divide out the common response at normal incidence.
            transfer = (
                (
                    np.exp(-1j * pi * t * (1 + mu)) * np.sinc(t * (1 - mu))
                    + np.exp(1j * pi * t * (1 - mu)) * np.sinc(t * (1 + mu))
                )
                / (2 * np.sinc(2 * t))
                if finite
                else 1.0
            )
            ant[i] += (
                (sign / 2)
                * transfer
                * np.array([x * x - y * y, 2 * x * y, 2 * x * z, 2 * y * z])
            )

    for j in [0, 1]:
        aa, bb = ant[:, 2 * j], ant[:, 2 * j + 1]
        null = np.cross(aa, bb, axis=0)
        assert np.max(abs((null * aa).sum(0))) < 1e-12
        assert np.max(abs((null * bb).sum(0))) < 1e-12
        null /= np.linalg.norm(null, axis=0)
        w = 4 * dfreq / (abs(null) ** 2 * Sn).sum(axis=0)
        z = ((null * phase * D).sum(axis=0) * w) @ filt / np.sqrt(w @ abs(filt) ** 2)
        print("moving", rotate, finite, j, abs(z))
        if not rotate and not finite:
            assert abs(z - test[j]) < 0.0001


for r, f in [(False, False), (True, False), (True, True)]:
    moving(r, f)
```
