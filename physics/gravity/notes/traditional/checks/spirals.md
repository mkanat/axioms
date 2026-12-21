# Checking motions and light in spherical models

> **[Traditional physics and experiments](../README.md)** · The motions and
> light paths assume spherical galaxy and lens models.

[The bending limit](../galaxies/bending_by_orbits.md) ·
[Two spiral lenses](../galaxies/spiral_lenses.md)

Run the three blocks together in Python 3.13 with NumPy 2.5.5, SciPy 1.18.1 and
mpmath 1.3.0. In the directory of this source file use

````sh
awk '/^```python$/ {inside=1; next} /^```$/ {inside=0} inside' spirals.md |
  OPENBLAS_NUM_THREADS=1 python3 -
````

## Read the slit

Use [Dutton et al.](https://arxiv.org/abs/1101.1622), Table 4. Use the reported
stellar disk length for a thin exponential sheet of emitting gas. Align the slit
with its projected major axis. In projected angular coordinates
$(r\cos\phi,qr\sin\phi)$ take $q$ to be the cosine of the inclination. The line
velocity is $V(r)\sqrt{1-q^2}\cos\phi$. The brightness weight is proportional to
$r\exp(-r/r_d)\,dr\,d\phi$ times the fraction of each element's light that
enters the rectangular bin. For circular Gaussian seeing that fraction is the
product of two differences of normal distribution functions. We approximate
velocities by flux means. We have no measured two-dimensional emission map.

Use midpoint quadrature in angle and radius out to 12 arcseconds for the gas.
For the bending calculation let the mass distribution extend beyond the emitting
gas. The ideal extended flat curve stands for a region whose edge is far beyond
the ray's impact parameter. For the second fit
$V(r)=V_\infty r/\sqrt{r^2+r_c^2}$. Substituting this in the weak bending
integral gives the extended flat bending times $\theta/\sqrt{\theta^2+r_c^2}$,
with $r_c$ now angular. A nonzero ring then has squared radius
$\theta_{\mathrm{flat}}^2-r_c^2$. The program prints zero when there is no such
ring.

Each fit prints the flat model's squared discrepancy, speed, formal speed
uncertainty and angle, followed by the second model's squared discrepancy,
asymptotic speed, core scale and ring angle. Varying the disk length by 0.08
arcseconds and the seeing by 0.1 tests sensitivity. Setting $q=0.31$ treats the
projected light axis ratio as an inclination, an intentionally different
assumption about the disk thickness. For the separate triangle check use Table
1, system VI of [Suyu et al.](https://arxiv.org/abs/1110.2536).

```python
import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq, minimize_scalar
from scipy.special import ndtr
from scipy.stats import chi2

# Dutton et al., Table 4. Distances in arcsec, velocities in km/s.
theta = np.array([0.000, 0.593, 1.185, 1.778, 2.370, 2.963, 3.555, 4.148, 4.740, 5.333])
obs = np.array([3.5, 114.1, 153.8, 212.7, 243.8, 259.8, 256.8, 254.9, 263.4, 265.9])
err = np.array([5.3, 5.8, 2.9, 2.6, 2.6, 2.3, 2.0, 7.5, 2.3, 3.5])
c = 299792.458
arc = 180 / np.pi * 3600


def dratio(omega):
    def xy(z):
        return quad(lambda u: (1 + omega * ((1 + u) ** 3 - 1)) ** -0.5, 0, z)[0]

    return 1 - xy(0.1380) / xy(0.7127)


dr = dratio(0.2975)
print("Distance ratios", dr, dratio(0.3153))


def ring(speed):
    return arc * dr * 2 * np.pi * (speed / c) ** 2


print(
    "Spherical v required by 0.81/0.89/0.94",
    np.sqrt(np.array([0.81, 0.89, 0.94]) / ring(1)),
)


def slit(n=200, q=0.2, length=1.51, fwhm=0.60, width=1.0, binning=0.593):
    sigma = fwhm / np.sqrt(8 * np.log(2))
    # Polar grid on a thin exponential emitting disk. Use midpoints.
    r = (np.arange(2 * n) + 0.5)[:, None] * 12 / (2 * n)
    phi = (np.arange(n) + 0.5) * np.pi / n
    x = r * np.cos(phi)
    y = r * q * np.sin(phi)

    def blur(z, half):
        if half == 0:
            return np.exp(-0.5 * (z / sigma) ** 2)
        return ndtr((z + half) / sigma) - ndtr((z - half) / sigma)

    flux = r * np.exp(-r / length) * blur(y, width / 2)
    proj = np.sqrt(1 - q * q) * np.cos(phi)
    rows = []
    for t in theta:
        w = flux * blur(x - t, binning / 2)
        rows.append((w * proj).sum(axis=1) / w.sum())
    return r[:, 0], np.array(rows)


def fit(r, L, start=4, report=False):
    def at(a):
        template = L @ (r / np.hypot(r, a))
        u, y = (y[start:] / err[start:] for y in (template, obs))
        V = u @ y / (u @ u)
        return np.sum((V * u - y) ** 2), V, (u @ u) ** -0.5, template * V

    opt = minimize_scalar(lambda a: at(a)[0], bounds=(0.0, 10.0), method="bounded")
    q0, v, dv, vf = at(0.0)
    a = opt.x if opt.fun < q0 else 0.0
    q, speed, _, vs = at(a)
    print(
        "Tail for flat speed, quoted independent errors",
        chi2.sf(q0, len(obs) - start - 1),
    )
    print(
        "start",
        start,
        np.round(
            [
                q0,
                v,
                dv,
                ring(v),
                q,
                speed,
                a,
                np.sqrt(max(0, ring(speed) ** 2 - a * a)),
            ],
            6,
        ),
    )
    if report:
        print("Profiles\n", np.stack((theta, obs, err, vf, vs), axis=1).round(4))
        hi = brentq(lambda t: at(t)[0] - q - 1, a, 10.0)

        def angle(t):
            return np.sqrt(max(0, ring(at(t)[1]) ** 2 - t * t))

        print("Core for ring .89", brentq(lambda x: angle(x) - 0.89, 0, 1.5))
        print("Upper radius at delta 1, ring", hi, angle(hi))
    return v, dv, vf, vs


r, L = slit()
v, dv, flat, core = fit(r, L, report=True)
for kwargs in [
    dict(n=400),
    dict(length=1.43),
    dict(length=1.59),
    dict(binning=0.0),
    dict(q=0.31),
    dict(fwhm=0.5),
    dict(fwhm=0.7),
]:
    print(kwargs)
    fit(*slit(**kwargs))
fit(r, L, 5)
fit(r, L, 0)
# Table 1 of Suyu et al., global VLBI system VI
images = np.array([[0.4459, 0.4945], [-0.3874, 0.1635], [-0.3959, -0.2985]])
u, w = images[1:] - images[0]
area2 = abs(u[0] * w[1] - u[1] * w[0])
largest = max(np.linalg.norm(a) for a in (u, w, u - w))
print(
    "Twice area, largest side, minimum displacement",
    area2,
    largest,
    area2 / (2 * largest),
)
```

## Bound a whole family of profiles

Use angular radii in arcseconds throughout here. Write $h$ for the proposed ring
radius, $D=D_{ls}/D_s$ and $C$ for arcseconds in a radian. The required bending
and its decomposition are

$$
\frac{h c^2}{4 C D}=\int_0^{\pi/2} V(h/\sin\psi)^2 d\psi
=\sum_{a,b} I_{ab} + V_{\mathrm{out}}^2 \arcsin(h/R).
$$

The sum partitions radii from $h$ to the last measured radius $R$. Split at the
measured radii from 1.778 through 5.333 arcseconds. $V_{\mathrm{out}}^2$ is the
angular mean of the squared speed over the remaining ray. Assume cold, weak
gravity so that $f(r)=\sqrt r V(r)$ is proportional to the square root of
enclosed mass. It is nonnegative and nondecreasing. Then

$$
I_{ab}=\int_a^b f(r)^2 dW(r),
\qquad W(r)=\sqrt{1-(h/r)^2}/h,\qquad r\ge h.
$$

Extend $W$ by zero below $h$. Represent $f$ by a nonnegative sum or integral of
unit steps starting at positions $s$. Include any initial constant as a step at
the origin. The size $\sqrt{I_{ab}}$ for one step is

$$
H_{ab}(s)=\sqrt{\max\{0,W(b)-\max[W(s),W(a)]\}}.
$$

The $i$th slit reading is linear in $f$. Write $g_i(s)$ for that reading when
$f$ is just this unit step. Choose a row of coefficients $\lambda$ with

$$
\sum_i \lambda_i g_i(s)\ge H_{ab}(s)\quad\text{for all }s.
$$

The triangle inequality for the weighted square norm, followed by addition of
the slit readings, gives

$$
\sqrt{I_{ab}}\le\sum_i\lambda_i y_i,
$$

where $y_i$ are the velocities the slit would report. Negative coefficients are
allowed when the inequality holds for every step, **even steps entirely outside
the interval**. With measured values $\hat y_i$ and errors $\sigma_i$, allow
$|y_i-\hat y_i|\le m\sigma_i$. Then the upper bound becomes
$\lambda\cdot\hat y+m\sum_i|\lambda_i|\sigma_i$. Square each bound and subtract
their sum from the required total. The positive part divided by $\arcsin(h/R)$
bounds $V_{\mathrm{out}}^2$ from below.

We chose short rows after exploring the step inequalities numerically. The
numbers in the rows are tools for bounding an integral. They are not put into
the motion or gravity law. For example the first row uses the four positive
radii starting at 0.593 arcseconds. It gives $241.397+14.354m$ for the first
square norm. The program checks all the inequalities directly and separately for
each quadrature. Between two radial samples $g$ is constant in this numerical
slit model, so test the earliest possible jump with that response. Only the slit
response is discretized here. The light integral for a step is exact.

The smallest ratio on the positive part of the test exceeds 1.001 at the four
default resolutions. For variations that lower the ratio, rescale the row. If
the sign fails on the tail, discard the bound for that variation. These are
checks for a specified response model. They give no interval enclosure for the
true gas distribution.

```python
def bound(n=400, th=0.89, **kwargs):
    r, L = slit(n=n, **kwargs)
    # Jump immediately after a sample: largest possible lensing cost
    # for the same finite list of slit readings.
    starts = np.r_[0, r]
    kernel = L[1:] / np.sqrt(r)
    g = np.c_[np.cumsum(kernel[:, ::-1], axis=1)[:, ::-1], np.zeros(9)]
    rs = np.r_[th, theta[3:]]

    def W(a):
        return np.sqrt(1 - (th / np.maximum(a, th)) ** 2) / th

    # Coefficients chosen by exploring linear upper bounds.
    co = np.zeros((7, 9))
    co[0, :4] = [-0.51, 2.8, -0.96, 0.30]
    for b, z in enumerate([0.502, 0.358, 0.277, 0.227, 0.192, 0.167], start=1):
        co[b, b + 2] = z
    margins = []
    for i, (a, b) in enumerate(zip(rs, rs[1:])):
        H = np.sqrt(np.maximum(0.0, W(b) - np.maximum(W(a), W(starts))))
        cost = co[i] @ g
        if np.min(cost[H == 0]) < 0:
            print("Signed estimate fails on tail", kwargs)
            return
        ratio = np.min(cost[H > 0] / H[H > 0])
        assert ratio > 0
        # With different seeing or ring size increase the row if needed.
        co[i] /= min(1.0, ratio)
        assert np.min(co[i] @ g - H) > -1e-12
        margins.append(ratio)
    est = co @ obs[1:]
    diff = abs(co) @ err[1:]
    required = th * c**2 / (4 * arc * dr)

    def outer(m):
        inner = (est + m * diff) @ (est + m * diff)
        return np.sqrt(max(0.0, (required - inner) / np.arcsin(th / rs[-1])))

    print(
        n,
        th,
        kwargs,
        "min ratio",
        round(min(margins), 6),
        "outer bound",
        np.array([outer(k) for k in (0, 1, 2, 3)]).round(3),
    )
    if n == 720:
        print("Estimates and changes", est, diff, "required", required)


for n in [240, 480, 720, 960]:
    bound(n)
for th in [0.81, 0.94]:
    bound(480, th)
for kwargs in [
    dict(length=1.43),
    dict(length=1.59),
    dict(binning=0.0),
    dict(q=0.31),
    dict(fwhm=0.5),
    dict(fwhm=0.7),
]:
    bound(480, **kwargs)
```

## Bend a ray two ways

For the truncated flat annulus compare the exterior radial integral to the
integral in local angle $\psi$ after solving for the radius at each quadrature
point. Use the same analytic interior contribution. The columns give $b/R$, the
weak coefficient, and $\alpha/\beta$ for $\beta=10^{-6}$ and $0.02$. Test the
small-speed limit separately.

```python
from mpmath import mp

mp.dps = 50


def bending(beta, x):
    # Match to Schwarzschild at R. Use R=1; x is b/R at infinity.
    mu = beta / (1 + 2 * beta)
    B = mp.sqrt(1 + 2 * beta)
    q = x / B
    assert 0 < beta < 1 and 0 < q < 1
    inner = B * mp.acos(q) / (1 - beta)
    outer = mp.quad(lambda z: x / mp.sqrt(1 - x * x * z * z * (1 - 2 * mu * z)), [0, 1])

    # Alternative calculation. Integrate using the local angle and
    # invert sin(angle) = x*z*sqrt(1-2*mu*z) in the exterior.
    def f(angle):
        t = mp.sin(angle) / x
        z = mp.findroot(lambda u: u * mp.sqrt(1 - 2 * mu * u) - t, t)
        return mp.sqrt(1 - 2 * mu * z) / (1 - 3 * mu * z) - 1

    other = 2 * (mp.quad(f, [0, mp.asin(q)]) + (B / (1 - beta) - 1) * mp.acos(q))
    total = 2 * (inner + outer) - mp.pi
    assert abs(other - total) < mp.mpf("1e-38")
    return total


for ratio in ["0.001", "0.1", "0.5", "0.9", "0.999"]:
    x = mp.mpf(ratio)
    weak = 4 * (mp.acos(x) + (1 - mp.sqrt(1 - x * x)) / x)

    def exact(b):
        return bending(b, x) / b

    assert abs(exact(mp.mpf("1e-14")) - weak) < mp.mpf("1e-10")
    print(
        ratio,
        *(mp.nstr(q, 11) for q in (weak, exact(mp.mpf("1e-6")), exact(mp.mpf("0.02")))),
    )
```
