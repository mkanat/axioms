# Repeating the amplitude comparison

> **[Traditional physics and experiments](../README.md)** · This compares signal
> amplitudes under a source and propagation model.

[Results](../waves/strength_of_a_wave.md) · [Derivation](../waves/wave_power.md)
· [Paper and data checks](../verification.md#the-whole-step)

Use the six public GW170817 recordings, dependencies, placement of files and
source Markdown of [the three-detector test](polarization.md). The commands
below reuse the readers, noise estimation, time transform, geometry and phase
routines. Add
[this Markdown](https://raw.githubusercontent.com/mkanat/axioms/main/physics/gravity/notes/traditional/checks/strength_of_a_wave.md)
to the same directory. The second release of each strain record is in the
working directory. The first is under `data`. All six checksums are verified.

````sh
{
  awk '/^## Measuring the two intervals$/ {exit} /^```python$/ {p=1; next} /^```$/ {p=0} p' GW170817.md
  awk '/^## Geometry$/ {exit} /^```python$/ {p=1; next} /^```$/ {p=0} p' polarization.md
  awk '/^## Fit inside a band$/ {exit} /^```python$/ {p=1; next} /^```$/ {p=0} p' tides.md
  awk '/^## What we measure$/ {exit} /^## Geometry$/ {s=1} /^```python$/ {p=s; next} /^```$/ {p=0} p' polarization.md
  awk '/^```python$/ {p=1; next} /^```$/ {p=0} p' strength_of_a_wave.md
} | OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -
````

## What counts as a unit wave?

The time series in the common reader are in $10^{-22}$ strain units. The
positive-frequency transform includes the sample interval. Use $1/256$ Hz
spacing and one-sided spectra. The complex inner product is
$(m,d)=4\Delta f\sum m^*d/S$ over sites and bins. For a template at one
megaparsec define $Z=(m,d)$ and $N=(m,m)$. A free phase and a positive amplitude
give the distance $N/|Z|$ in megaparsecs. The signal in noise units is
$|Z|/\sqrt N$. The noise scale of the distance to first order is the distance
divided by that number.

Use the same detailed phase parameters and time origin as
[the polarization test](polarization.md#what-we-measure). In `gain` the last
output is the extra squared residual compared with allowing a different complex
multiplier at each site. The two responses are evaluated at the known sky
position. The sign choice for the direction of rotation is made with these data.
`raw` is a leading Fourier amplitude. `fac2` and `fac6` are the successive
corrections through $v^2$ and $v^6$ from
[Damour, Nagar and Trias, Equation 42](https://arxiv.org/abs/1009.5998). Apply
the modulus, keeping the same phase.

```python
Aphase, eta0, tide0 = 2661.787054, 0.248283, 669.790817
phi = f2(Aphase, eta0, tide0) @ basis(F)[:-1] - 2 * pi * F * 0.001
Tchirp = (3 / (128 * Aphase)) ** 0.6 / (pi * 50)
Mpc = 1e6 * lal.PC_SI / lal.C_SI
Q0 = np.sqrt(5 / 24) * pi ** (-2 / 3) * Tchirp ** (5 / 6) / Mpc
raw = 1e22 * Q0 * F ** (-7 / 6)
align = np.exp(1j * (phi + 2 * pi * tau[:, None] * F))
pn = responses[0]
Fplus, Fcross = pn.T


def moments(lo, hi, D=D, Sn=Sn, correction=1):
    sel = (F >= lo) & (F < hi)
    model = raw * correction
    w = (4 / 256) * sel / Sn
    norm = w @ model**2
    Z = (w * D * align) @ model
    return Z, norm


def gain(z, w, r):
    x = r.conj() @ z
    n = np.sum(w * abs(r) ** 2)
    amp = x / n
    return (
        1 / abs(amp),
        1 / abs(amp) ** 2 / np.sqrt(n),
        np.angle(amp),
        abs(x) / np.sqrt(n),
        np.sum(abs(z) ** 2 / w) - abs(x) ** 2 / n,
    )


def antenna(c, psi=0):
    x = (1 + c * c) / 2
    return (x * np.cos(2 * psi) - 1j * c * np.sin(2 * psi)) * Fplus + (
        x * np.sin(2 * psi) + 1j * c * np.cos(2 * psi)
    ) * Fcross


nu = eta0
vel = (pi * Tchirp * nu ** (-3 / 5) * F) ** (1 / 3)
fac2 = 1 + (451 * nu / 168 - 323 / 224) * vel**2
fac6 = abs(
    fac2
    + (105271 * nu**2 / 24192 - 1975055 * nu / 338688 - 27312085 / 8128512) * vel**4
    + (85 * pi * (4 * nu - 1) / 64 - 24j * nu) * vel**5
    + (
        34473079 * nu**3 / 6386688
        - 3248849057 * nu**2 / 178827264
        + 545384828789 * nu / 5007163392
        - 205 * pi**2 * nu / 48
        - 177520268561 / 8583708672
        + 428j * pi / 105
    )
    * vel**6
)


def vector(theta=19.3, psi=0, sign=-1):
    return antenna(sign * np.cos(np.deg2rad(theta)), psi)


fmt = lambda a: np.array(a).round(5)
ref = 40.7
nom = vector()
bands = [
    (25, 400),
    (25, 95),
    (95, 400),
    (20, 800),
    (35, 250),
    (25, 60),
    (60, 140),
    (140, 400),
]
for lo, hi in bands:
    z, w = moments(lo, hi)
    print(
        "band",
        lo,
        hi,
        fmt(gain(z, w, nom)),
        fmt([gain(*moments(lo, hi, correction=fac), nom)[0] for fac in (fac2, fac6)]),
    )
print("Nominal", nom)
for side in [1, -1]:
    z, w = moments(25, 400)
    print("side", side, fmt(gain(z, w, vector(sign=side))))
print("sites")
for i in range(3):
    print("HLV"[i], fmt(gain(z[i : i + 1], w[i : i + 1], nom[i : i + 1])))
for deg in (0, 17.8, 18.3, 19.3, 20.3, 22, 25, 30):
    vals = np.array([gain(z, w, vector(deg, x)) for x in np.linspace(0, pi, 361)])
    print(
        "angle",
        deg,
        fmt([vals[:, 0].min(), vals[:, 0].max(), vals[:, 4].min(), vals[:, 4].max()]),
    )
distance, sd, phase, snr, extra = gain(z, w, nom)
print(
    "amp ratio",
    ref / distance,
    "snr",
    snr,
    "error",
    ref / distance / snr,
    "growth",
    distance / ref,
)
print("phase devs", np.angle(z / nom * np.exp(-1j * phase)) * 180 / pi)
print(
    "source factor per site 1e-22",
    1e22 * Q0 * np.abs(nom) / ref,
    "data",
    abs(z) / w * 1e22 * Q0,
)


def compare_scales():
    spread = np.hypot(1.4, 1.9)
    for fac in [1, fac6]:
        z, w = moments(25, 400, correction=fac)
        d, sig, *_ = gain(z, w, nom)
        print(
            "distance scale", fmt([d, sig, spread, (d - ref) / np.hypot(spread, sig)])
        )
        for t in [ref - spread, ref, ref + spread]:
            for angle in [19.3, 19.3 * ref / t]:
                D0 = gain(z, w, vector(angle))[0]
                print("distance tilt calibration", fmt([t, angle, t / D0, D0 / t - 1]))
    print("strain at pole", 5 * 1.30049018 / (24 * pi**2 * ref * Mpc * 50**3))


compare_scales()
```

The last loop also shows the effect of increasing just the host distance or
changing the angle inversely with the distance. This second prescription is a
sensitivity test, not a fit to the jet data.

## Use the measured pitch

The simpler phase shape has coefficients taken from
[the fit over two doublings](GW170817.md). With $q=f/50$ it is

$$
\Phi=(a-0.45 b)q^{-5/3}+b/q+2\pi f\,\delta t .
$$

The expression for seconds per hertz is $\Phi''/(2\pi)$. The linear term has no
effect on it. Only the common time offset is adjusted here in a 6 ms interval.
The last loop checks the same amplitude curves with the more detailed phase used
above.

```python
def without_pn():
    from scipy.optimize import minimize_scalar

    # Phase shape only, fit in the two LIGO sites at 25--100 Hz.
    aa, bb = 2717.66123, 51.0803614
    q = F / 50
    shape = (aa - 0.45 * bb) * q ** (-5 / 3) + bb / q
    seconds_per_Hz = (
        (40 / 9)
        * (aa + 0.45 * bb * (q ** (2 / 3) - 1))
        * q ** (-11 / 3)
        / (2 * pi * 50**2)
    )
    amp = 1e22 * 5 / (48 * pi**2 * Mpc) / (F**3 * np.sqrt(seconds_per_Hz))
    print("slope", 1 / seconds_per_Hz[F == 50], amp[F == 50], amp[F == 100])
    ix = (F >= 25) & (F < 100)
    w = 4 / 256 / Sn[:, ix]
    response = amp[ix] * nom[:, None]
    nr = np.sum(w * abs(response) ** 2)
    kernel = (
        w * response.conj() * np.exp(1j * (shape[ix] + 2 * pi * F[ix] * tau[:, None]))
    )
    keep = kernel * D[:, ix]

    def peak(dt):
        return abs(np.sum(keep * np.exp(2j * pi * dt * F[ix])))

    opt = minimize_scalar(lambda dt: -peak(dt), bounds=(0.04, 0.046), method="bounded")
    for dt in (0.042, 0.043, 0.044, opt.x):
        print(
            "from sweep", dt, nr / peak(dt), peak(dt) / np.sqrt(nr), ref * peak(dt) / nr
        )
    for sign in [-1, 1]:
        trial = vector(sign=sign)
        for model in (amp, raw, raw * fac6):
            print(
                "at 25/100", fmt(gain(*moments(25, 100, correction=model / raw), trial))
            )


without_pn()
```

## Noise controls and instrument response

The 19 blocks of 256 seconds start 68 seconds apart. Form 68 integer time shifts
within each. These 1,292 trials share data and keep the phase model fixed. In
particular, these counts don't measure how often a phase search could find a
spurious signal. Compare the two complex band amplitudes before and after
changing the predicted amplitude curve. The two subbands have different
sensitivities. In `net` the returned normalization is $\sqrt N$.

```python
def net(lo=25, hi=400, fac=1, ang=19.3, Sn=Sn, dt=0):
    amp = vector(ang)[:, None] * raw * fac
    w = 4 / 256 * ((F >= lo) & (F < hi)) / Sn
    norm = (w * abs(amp) ** 2).sum()
    return amp.conj() * w * align * np.exp(2j * pi * dt * F) / np.sqrt(norm), np.sqrt(
        norm
    )


def controls(blocks):
    # The input holds the weights of each linear statistic.
    for sta in range(0, 19 * 68, 68):
        d = transform(
            data[:, sta * rate : (sta + 256) * rate],
            span=256,
            begin=sta,
            band=which,
            f=F,
            taper=5,
        )
        v = np.einsum("ijf,jf->if", blocks, d).reshape(len(blocks), -1, 256).sum(1)
        yield 256 * ifft(v, axis=1)[:, -72:-4]


def assess():
    params = [(), (25, 400, fac6), (25, 95), (95, 400), (25, 95, fac6), (95, 400, fac6)]
    filters, ns = zip(*(net(*arg) for arg in params))
    ns = np.array(ns)
    kernels = np.stack(filters)
    test = np.einsum("ijf,jf->i", kernels, D)
    ctrl = np.hstack(list(controls(kernels)))
    for i, c in enumerate(ctrl):
        t = test[i]
        r = abs(t) * ref / ns[i]
        s = c * np.exp(-1j * np.angle(t))
        measured = np.quantile(s.real, [0.025, 0.5, 0.975])
        lo, hi = np.quantile(abs(t + c), [0.025, 0.975])
        distance = ns[i] / abs(t)
        print(
            "noise",
            i,
            fmt(
                [
                    distance,
                    r,
                    ref / ns[i],
                    r - 1,
                    (r - 1) / (ref / ns[i]),
                    s.real.std(ddof=1),
                    s.imag.std(ddof=1),
                ]
            ),
            fmt(measured),
            fmt([ns[i] / hi, ns[i] / lo]),
            np.sum(abs(s.real) >= abs(abs(t) - ns[i] / ref)),
        )
        if i == 1:
            print(
                "ratios shift",
                fmt(
                    np.quantile((s.real * ref / ns[i]), [0.025, 0.16, 0.5, 0.84, 0.975])
                ),
            )
    for a, b in [(2, 3), (4, 5)]:
        diff = test[a] / ns[a] - test[b] / ns[b]
        ctr = ctrl[a] / ns[a] - ctrl[b] / ns[b]
        print("band mismatch", a, b, abs(diff), np.sum(abs(ctr) >= abs(diff)))
    # Phase offset chosen from 25--95 Hz. Forecast the in-phase projection in the other band.
    for a, b in [(2, 3), (4, 5)]:
        q = np.exp(-1j * np.angle(test[a]))
        ea = ns[a] / ref
        eb = ns[b] / ref
        residual = test[b] * q - eb
        simA = ea + ctrl[a]
        simB = eb + ctrl[b]
        simRes = simB * np.exp(-1j * np.angle(simA)) - eb
        print(
            "late",
            a,
            b,
            fmt([eb, *(np.array([residual + eb, residual]).view(float))]),
            np.sum(abs(simRes) >= abs(residual)),
            fmt(np.quantile(abs(simRes), [0.68, 0.95, 0.99])),
        )
        eps = abs(test[a]) / ns[a]
        same = test[b] * q - eps * ns[b]
        A = eps * ns[a] + ctrl[a]
        B = eps * ns[b] + ctrl[b]
        sim = B * np.exp(-1j * np.angle(A)) - abs(A) * ns[b] / ns[a]
        print(
            "early trained",
            a,
            b,
            fmt([eps * ns[b], same.real, same.imag]),
            np.sum(abs(sim) >= abs(same)),
        )


assess()
```

We also change the timing, noise estimation interval, antenna orientation during
the signal and the response of the arms. The latter follows
[the earlier differential light-travel calculation](polarization.md#motion-and-arm-travel).
The calibration sensitivities are the triangle bound and the root of the sum of
squares of the weighted site contributions with the noise weights fixed.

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

    return ant[:, :2], phase


def maxcheck(lo=25, hi=400):
    for fac in (1, fac6):
        h, N = net(lo, hi, fac)
        zs = (h * D).sum(1)
        z = zs.sum()
        cal = np.array([0.07, 0.07, 0.10])
        print(
            "error sensitivity",
            fmt(
                [
                    N / abs(z),
                    ref * abs(z) / N,
                    (ref * np.abs(zs) @ cal / N),
                    np.linalg.norm(ref * np.abs(zs) * cal / N),
                    np.hypot(1.4, 1.9) / ref,
                    1 / abs(z),
                ]
            ),
        )
        for shift in [-0.00015, -0.0001, 0, 0.0001, 0.00015]:
            q = np.exp(2j * pi * shift * F)
            print("clock", shift, N / abs((q * h * D).sum()))
        for use in [(False, False), (True, False), (True, True)]:
            ant, phase = moving(*use)
            c = -np.cos(np.deg2rad(19.3))
            resp = ant[:, 0] * (1 + c * c) / 2 + 1j * c * ant[:, 1]
            w = (4 / 256) * ((F >= lo) & (F < hi)) / Sn
            m = (resp * raw * fac / phase) * np.exp(-1j * phi)
            z0 = (m.conj() * w * D).sum()
            N0 = (abs(m) ** 2 * w).sum()
            print("response", use, N0 / abs(z0), abs(z0) / np.sqrt(N0))
        for seconds in (16, 64):
            ss = spectrum(data[:, 64 * rate : 1536 * rate], seconds=seconds, selected=F)
            K, F0 = net(lo, hi, fac, Sn=ss)
            print("welch", seconds, F0 / abs((K * D).sum()))


maxcheck()
```

## Test the change in angular momentum

There is no need to divide by a noisy strain sample. Put $q=f/f_0$ with $f_0=50$
Hz. Let $t'(f)$ be seconds per hertz from the fitted phase and let $D_0$ be 40.7
Mpc converted to seconds. Define

$$
h_*=\frac{5}{24\pi^2 D_0 f_0^3 t'(f_0)},\qquad
u(q)=\frac13\int_1^q y^3\frac{t'(f_0 y)}{t'(f_0)}\,dy .
$$

Integrate the
[angular momentum relation](../waves/wave_power.md#what-can-we-test-without-choosing-a-radial-pull).
It gives $h(q)=h_*q/(C+d\,u)$ where $d=D/D_0$. $C$ is free. We used the
inverse-square value only to choose **units** for the vertical axis. Predictions
are unchanged if we rescale $h_*$ and adjust $C$ and the normalization of $u$
accordingly. For the shorter band we also check $u$ against its exact primitive.

Make a complex template $T$ with amplitude $h_*q\sqrt{t'}/2$ and the measured
phase, detector responses and known high-pass filter. The predicted data are
$e^{i\phi}T/(C+d\,u)$. Choose a reference filter $H=T/q^{1/3}$ for sensitivity.
In each band put

$$
A=\frac{(H,\mathrm{data}/q^{1/3})}{(H,H)},\qquad
B=\frac{(H,u\,\mathrm{data}/q^{1/3})}{(H,H)}.
$$

The predicted value of $CA+dB$ is exactly $e^{i\phi}$. In the low band solve
$|CA+dB|=1$ at the specified $d$ using the root with a positive denominator
throughout the band. Rotate the late-band combination by the negative of the
early phase. The `target & measured` row gives the target 1 and the real and
imaginary parts of the result, all divided by the nominal noise of this
combination at fixed $C,d$. To assess uncertainty we put each trial signal into
the earlier noise projections and solve again for $C$ and phase each time. A
direct check recovers unity for both bands without noise.

For a rough distance estimate let $d$ vary as well. Fit $d/C$ by minimizing the
squared complex difference between $A+(d/C)B$ in the two bands. Set the modulus
of their mean to $1/C$. Vary the projections with the same noise records to see
how much leverage this estimate has. This unbounded estimate can even give
negative trial slopes in a short band.

```python
def duration_slope(coefs):
    # Second derivative of phase divided by 2 pi.
    q = F / 50
    powers = np.array([-5, -3, -2, -1, 0, 1, 1, 2, 5, 7]) / 3
    out = np.zeros_like(q)
    for j, (a, k) in enumerate(zip(coefs, powers)):
        b = k * (k - 1)
        if j in (4, 6):
            b = b * np.log(q) + (2 * k - 1)
        out += a * q ** (k - 2) * b
    return out / (2 * pi * 50**2)


def instrumental():
    hp = signal.butter(6, 15, fs=rate, btype="highpass", output="sos")
    _, h = signal.freqz_sos(hp, worN=F, fs=rate)
    return abs(h) ** 2


def phase_and_slope(simple):
    if simple:
        a, b = 2717.66123, 51.0803614
        p = np.zeros(10)
        p[:2] = [a - 0.45 * b, b]
        phase = p @ basis(F)[:-1] + 2 * pi * F * 0.042434185
    else:
        p = f2(Aphase, eta0, tide0)
        phase = phi
    return phase, duration_slope(p)


def integrated(deriv):
    q = F / 50
    base = deriv[F == 50].item()
    u = cumulative_simpson(q**3 * deriv / (3 * base), x=q, initial=0)
    u -= u[F == 50].item()
    h = 5 / (24 * pi**2 * ref * Mpc * 50**3 * base)
    return u, 1e22 * h * q * np.sqrt(deriv) / 2


def channels(simple):
    phase, deriv = phase_and_slope(simple)
    u, T = integrated(deriv)
    q = F / 50
    if simple:
        eps = 0.45 * 51.0803614 / 2717.66123
        assert np.max(abs(u - (1 - eps) * (np.cbrt(q) - 1) - eps * (q - 1) / 3)) < 2e-11
    template = (
        nom[:, None]
        * instrumental()
        * T
        * np.exp(-1j * (phase + 2 * pi * tau[:, None] * F))
    )
    return u, template


def blocks_of_balance(phase_only, edges, noise=Sn):
    u, T = channels(phase_only)
    s = np.cbrt(F / 50)
    blocks = []
    scales = []
    for lo, hi in zip(edges, edges[1:]):
        w = (4 / 256) * ((F >= lo) & (F < hi)) / noise
        H = T / s
        den = np.sum(w * abs(H) ** 2)
        A = w * H.conj() / s / den
        blocks.extend((A, A * u))
        scales.append(
            np.array([(w * abs(H / s) ** 2 * u**k).sum() for k in range(3)]) / den**2
        )
    return np.stack(blocks), np.array(scales).T


def calibrate(a, b, d):
    rx = (b / a) * d
    c = np.sqrt(abs(1 / a) ** 2 - rx.imag**2) - rx.real
    return c, c * a + d * b


def recover(x, y):
    a, b = x
    k, l = y
    r = -np.real((a - k) * (b - l).conj()) / abs(b - l) ** 2
    c = 2 / abs(a + k + r * (b + l))
    return c, c * r


def report_balance(short=True, edges=(25, 50, 100), trial=(0, 0.5, 1, 2)):
    filters, var = blocks_of_balance(short, edges)
    x, y = np.einsum("ijf,jf->i", filters, D).reshape(2, 2)
    sim = np.hstack(list(controls(filters))).reshape(2, 2, -1)
    c, d = recover(x, y)
    print("integral", edges, "C,D/Dref,D", fmt([c, d, ref * d]))
    y0, X = sim
    vals = recover(x[:, None] + y0, y[:, None] + X)
    print("perturb", fmt(np.quantile(vals[1] * ref, [0.025, 0.16, 0.5, 0.84, 0.975])))
    for r in trial:
        cc, e = calibrate(*x, r)
        actual = (cc * y[0] + r * y[1]) * e.conjugate()
        s = np.sqrt(var[0] * cc**2 + var[1] * 2 * r * cc + var[2] * r * r)
        # Simulate the two weighted averages for the proposed true signal.
        u, T = channels(short)
        assert np.min((cc + r * u)[(F >= edges[0]) & (F < edges[-1])]) > 0
        z = np.einsum("ijf,jf->i", filters, T / (cc + r * u)).reshape(2, 2)
        assert np.allclose(z @ np.array([cc, r]), 1)
        sims = sim + z[:, :, None] * e
        cs, es = calibrate(*sims[0], r)
        test = (cs * sims[1, 0] + r * sims[1, 1]) * es.conjugate() - 1
        print(
            "d",
            r,
            "c & angle",
            fmt([cc, np.angle(e)]),
            "target & measured",
            fmt([1 / s[1], actual.real / s[1], actual.imag / s[1]]),
            "noise",
            fmt(np.quantile(abs(test) / s[1], [0.50, 0.95, 0.99])),
            np.sum(abs(test) >= abs(actual - 1)),
        )


report_balance()
report_balance(False, (25, 95, 400))
```

## Before and after noise subtraction

Use the short-band template with its fitted offset frozen. The `cut` option
removes the late time interval containing the Livingston glitch in both
releases. Compare site distances, move the upper frequency cutoff and check the
response of the 15 Hz high-pass filter in the data reader. The short-band
template here includes that response. The earlier broad-band estimates neglect
it.

```python
def release_check():
    from scipy.optimize import minimize_scalar

    phase, deriv = phase_and_slope(True)
    model = (
        nom[:, None]
        * 1e22
        * 5
        / (48 * pi**2 * Mpc)
        / (F**3 * np.sqrt(deriv))
        * instrumental()
    )
    model *= np.exp(-1j * (phase + 2 * pi * tau[:, None] * F))
    masks = [(data, Sn, "none"), (data, Sn, "cut"), (c00, s0, "cut")]
    w0 = (4 / 256) * ((F >= 25) & (F < 100))
    for series, noise, gate in masks:
        x = transform_block(series, gate=gate)
        w = w0 / noise
        z = (model.conj() * w * x).sum(axis=1)
        n = (abs(model) ** 2 * w).sum(axis=1)
        print(
            "releases",
            gate,
            fmt([n.sum() / abs(z.sum()), abs(z.sum()) / np.sqrt(n.sum())]),
            fmt(n / abs(z)),
            fmt(n**1.5 / abs(z) ** 2),
        )
        if gate == "none":
            ctrl = np.hstack(
                list(controls((model.conj() * w / np.sqrt(n.sum()))[None]))
            )[0]
            R = ref * abs(z.sum()) / n.sum()
            dif = abs(z.sum()) / np.sqrt(n.sum()) - np.sqrt(n.sum()) / ref
            cr = ctrl * np.exp(-1j * np.angle(z.sum()))
            print(
                "sweep controls",
                fmt([R, dif, cr.real.std(ddof=1)]),
                np.sum(abs(cr.real) >= abs(dif)),
            )
            interval = np.quantile(
                np.sqrt(n.sum()) / abs(z.sum() / np.sqrt(n.sum()) + ctrl),
                [0.025, 0.975],
            )
            print("sweep perturbation", fmt(interval))
    for limit in (80, 90, 100, 110, 120):
        w = 4 / 256 * ((F >= 25) & (F < limit)) / Sn
        x = (model.conj() * w * D).sum(axis=0)
        nr = (abs(model) ** 2 * w).sum()
        opt = minimize_scalar(
            lambda t: -abs(np.sum(x * np.exp(2j * pi * t * F))),
            bounds=(-0.002, 0.002),
            method="bounded",
        )
        print("limit", limit, fmt([nr / abs(x.sum()), nr / (-opt.fun), opt.x]))


release_check()
```

## Independent check of the Fourier normalization

Construct real time samples at each site. Get frequency as a function of arrival
time from the first derivative of the simple phase and evaluate the time-domain
strain there. Turn the oscillation on and off smoothly outside the comparison
band. Pass the result through the same filters and transform as the data. Test
the recovered distance at each station and the weighted norm of the complex
difference from the Fourier template for both directions of rotation.

```python
def inject():
    # Make real time samples. Use no Fourier amplitudes in the injection.
    from scipy.interpolate import PchipInterpolator

    a, b = 2717.66123, 51.0803614
    t0 = 0.042434185
    grid = np.linspace(22, 125, 32000)
    ticks = np.arange(256 * rate) / rate + 1594 - reference
    q = grid / 50
    times = (-(5 / 3) * (a - 0.45 * b) * q ** (-8 / 3) - b * q**-2) / (2 * pi * 50) + t0
    invert = PchipInterpolator(times, grid, extrapolate=False)
    high = signal.butter(6, 15, fs=rate, btype="highpass", output="sos")
    fphase, tslope = phase_and_slope(True)
    p = instrumental() * 1e22 * 5 / (48 * pi**2 * Mpc * F**3 * np.sqrt(tslope))
    band = (F >= 25) & (F < 100)
    for sign in [-1, 1]:
        pattern = vector(sign=sign)
        samples = np.zeros((3, len(ticks)))
        for j, delay in enumerate(tau):
            x = ticks - delay
            ok = (x >= times[0]) & (x <= times[-1])
            u = invert(x[ok])
            q = u / 50
            rate_of_rise = (
                2
                * pi
                * 50**2
                * q ** (11 / 3)
                / ((40 / 9) * (a - 0.45 * b) + 2 * b * q ** (2 / 3))
            )
            phase = (
                2 * pi * u * (x[ok] - t0)
                - (a - 0.45 * b) * q ** (-5 / 3)
                - b / q
                - pi / 4
            )
            fade = (
                np.sin(pi / 2 * np.clip(np.minimum((u - 22) / 2, (125 - u) / 20), 0, 1))
                ** 2
            )
            h = 5 * rate_of_rise / (24 * pi**2 * ref * Mpc * u**3)
            samples[j, ok] = fade * 1e22 * h * (pattern[j] * np.exp(1j * phase)).real
        x = transform(
            signal.sosfiltfilt(high, samples),
            span=256,
            begin=1594,
            band=which,
            f=F,
            taper=5,
        )
        w = (4 / 256) * band / Sn
        m = p * pattern[:, None] * np.exp(-1j * (fphase + 2 * pi * tau[:, None] * F))
        dist = np.sum(abs(m) ** 2 * w, axis=1) / np.abs((m.conj() * x * w).sum(1))
        power = np.sum(abs(m / ref) ** 2 * w)
        error = np.sqrt(np.sum(abs(x - m / ref) ** 2 * w) / power)
        print("injected", sign, "recovered", dist, "relative residual", error)

        assert error < 0.0001 and np.max(abs(dist / ref - 1)) < 1e-5


inject()
```
