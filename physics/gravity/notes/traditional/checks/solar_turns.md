# The energy cost of a single turn

> **[Traditional physics and experiments](../README.md)** · The energy budget
> uses solar physics and a law for radiation from a turn.

[Wave Rule and verdict](../waves/wave_power.md#can-a-whole-turn-take-one-tick) ·
[Source locations](../verification.md#the-cost-of-one-turn)

First take the entire change of motion in one tick. Use a difference across one
mark for the wave power even for that abrupt a change. The verdict depends on
both assumptions. Then
[let the pair pay for each emission](#allow-only-emissions-the-pair-can-pay-for).
To run all the checks, save the [four solar files](#numerical-calculation) in
one directory. Run the Python blocks in order there with NumPy.

## One sum over the tracks

Take a balanced join. Use the same $B$, $V_i=(1,v_i)$ and signed incoming and
outgoing energies as in
[the two-wave calculation](../waves/wave_power.md#recover-the-four-ends). For a
pair $V,W$ put $s=V\cdot V$, $c_0=W\cdot W$, $q=V\cdot W$, using the time
product minus the spatial product. Write $\lambda=q/\sqrt{s c_0}$. First take
both speeds less than one. Both off-diagonal entries count when squaring a
transverse array.

As before the projection can be replaced by contraction minus half the product
of the traces **after summing over the balanced join**. That leaves
$q^2-s c_0/2$ for the numerator of the pair. The angular average of the
remaining denominators is

$$
\begin{aligned}
J&=\frac{1}{4\pi}\int\frac{d\Omega}{(1-n\cdot v)(1-n\cdot w)}
=\int_0^1\frac{du}{u^2 s+2u(1-u)q+(1-u)^2 c_0}\\
&=\frac{1}{\sqrt{s c_0}}\int_0^\infty\frac{dy}{y^2+2\lambda y+1}
=\frac{1}{\sqrt{s c_0}}\frac{\eta}{\sinh\eta},
\qquad \cosh\eta=\lambda .
\end{aligned}
$$

Combine the two factors as in the two-wave calculation. The average of
$(1-n\cdot a)^{-2}$ is $1/(1-|a|^2)$ by integrating along the axis $a$. Then
substitute $y=u\sqrt{s/c_0}/(1-u)$ and factor the quadratic using $e^{\pm\eta}$.
For identical velocities the ratio at the end is one.

Multiply by $2\chi e_i e_j(q^2-s c_0/2)$. With $b_i=e_i\sqrt s$ and
$b_j=e_j\sqrt{c_0}$ this gives

$$
\chi b_i b_j(2\lambda^2-1)\frac{\eta}{\sinh\eta}
=\Phi_{ij}(1).
$$

For the equality use $\sqrt{(\lambda-1)/(\lambda+1)}=\tanh(\eta/2)$ in the
[phase of a pair of ends](../field/empty_at_every_mark.md#one-phase-gives-both-changes).
Sum with the two signs. A diagonal term enters once and two different tracks
enter in both orders. The integral of a square fixes the sign of the total. The
phase sum allows the same
[finite evaluation](../propagation/twice_the_track.md#finish-in-finitely-many-decisions)
to a requested accuracy for massive tracks. The numerical integrations here are
independent checks.

For energies given in joules, first multiply by $\tau/\hbar$ to obtain the
numbers in phase units, then undo that conversion on the result. This leaves one
factor $\chi\tau/\hbar=1/E_*$. If we have already calibrated ordinary gravity,
$1/E_*=G/(c^5\tau)$. Thus at fixed $G$ a **shorter** one-mark pulse costs more.

## Two different turns

Give the two steps dates separated by $T$ and positions separated by $X$. A
unit-width difference replaces $\delta(T-n\cdot X)$ by $\max(0,1-|T-n\cdot X|)$
after integrating over radius at a fixed, late mark. Along each ray the two
changes lie in strips one gap thick. This also gives the average over one gap of
offsets of a distant receiving sphere. On just one fixed sphere the two jumps
can land on the same receiving mark or on different marks. The radial integral
gives the
[overlap of two unit intervals](../../rules/one_moving_step.md#what-if-sending-and-receiving-use-the-same-comparison).
Equivalently we average the earlier sharp-front answer over shifts $h$ of $T$
with weight $1-|h|$ from $-1$ to $1$. This statement concerns the outgoing wave
energy only. Applying the same average to a receiving body would involve a
separate question about what has reached it by the present.

Use [two copies of the same collision](track.md#two-collisions) turning from $x$
to $y$ with separation $r$ along the third axis and $T=0.3r$. Here are the
shared energies multiplied by $r/(\chi b^2)$ where $b$ is the smaller rest
energy.

| Separation | Sharp fronts | One-tick differences |
| ---------: | -----------: | -------------------: |
|         10 |   0.47552623 |           0.47900254 |
|        100 |   0.47552623 |           0.47556102 |
|      1,000 |   0.47552623 |           0.47552657 |

The weight is even and has unit area. For a smooth function of $T/r$ away from
an arrival boundary the first correction is therefore of order $1/r^2$ in these
columns. For just one copy, integrating over all viewing directions gives
$0.95886348764\,\chi b^2$ for the one-tick loss. The pair sum differs by less
than $10^{-13}\chi b^2$.

## Two photons at right angles

Approximate the two incident particles as moving at the speed of light. Each of
the four tracks carries half the center-of-momentum energy $E$, with opposite
directions in each pair. Let $\mu$ be the cosine of the angle from one incoming
track to one outgoing track.

Bring all speeds to one together. For two distinct directions the term before
its signs is asymptotic to $2E_iE_j q \log(2q/\sqrt{s c_0})/E_*$. Corrections
vanish in the limit. The terms with a logarithm of one track's mass cancel by
$\sum_j\sigma_j E_j (V_i\cdot V_j)=0$. Parallel terms vanish by continuity. We
obtain

$$
\frac{E_{\mathrm{wave}} E_*}{E^2}
=4\log 2-2[(1-\mu)\log(1-\mu)+(1+\mu)\log(1+\mu)] .
$$

At right angles the coefficient is $4\log 2$. The 200 GeV example gives
$9.08\times 10^{-6}$ eV. We use the
[OPAL detector description](https://arxiv.org/abs/hep-ex/0210016) for a scale of
precision. Its event selection also allowed unobserved longitudinal momentum. We
haven't obtained a bound from the distribution of missing energy.

Run the Python blocks in order. The two angular checks use NumPy (tested with
2.5.5). The solar sum between them also runs independently with the Python
standard library. In `circle` the real and imaginary parts are the difference of
the two transverse diagonal entries and twice the off-diagonal entry. Their
squared sum is twice the squared transverse norm.

```python
import numpy as np
from numpy.polynomial.legendre import leggauss


# Each row has a signed energy and a three-velocity.
def pair_sum(rows):
    e = rows[:, 0]
    v = rows[:, 1:]
    assert abs(e.sum()) + np.linalg.norm(e @ v) < 1e-12
    s = 1 - np.sum(v * v, axis=1)
    assert np.min(s) > 0
    b = np.sqrt(s) * e
    lam = (1 - v @ v.T) / np.sqrt(np.outer(s, s))
    t = np.arccosh(np.maximum(1, lam))
    factor = np.ones_like(t)
    np.divide(t, np.sinh(t), out=factor, where=t > 0)
    return b @ ((2 * lam**2 - 1) * factor) @ b


def circle(rows, z):
    a = (np.arange(96) + 0.5) * (2 * np.pi / 96)
    ct, st = np.cos(a), np.sin(a)
    r = np.sqrt(1 - z**2)
    n = np.column_stack((r * ct, r * st, 0 * ct + z))
    first = np.column_stack((-st, ct, 0 * ct))
    second = np.cross(n, first)
    shear = np.zeros_like(a, dtype=complex)
    for e, *v in rows:
        shear += e * ((first + 1j * second) @ v) ** 2 / (1 - n @ v)
    return np.mean(abs(shear) ** 2)


def group():
    return np.array(
        [
            [1.25, 0, 3 / 5, 0],
            [1.95, 0, -5 / 13, 0],
            [-1.25, 3 / 5, 0, 0],
            [-1.95, -5 / 13, 0, 0],
        ]
    )


# Opposite incoming and outgoing momenta in this frame.
bodies = group()
z, w = leggauss(28)
full = w @ np.array([circle(bodies, h) for h in z]) / 2
print("two calculations", full, pair_sum(bodies))
assert abs(full - pair_sum(bodies)) < 1e-12


def overlap(r):
    # Multiply both results by the separation r.
    sharp = circle(bodies, 0.3)
    strip = sum(
        weight * (1 - h) * sum(circle(bodies, 0.3 + sign * h / r) for sign in (-1, 1))
        for h, weight in zip((1 + z) / 2, w / 2)
    )
    return sharp, strip


for r in [10, 100, 1000]:
    print(r, *overlap(r))

# Momentarily keep all four speeds just below one.
for mu in [0.0, 0.5, 0.95]:
    rows = np.array(
        [
            [-0.5, 0, 0, 1],
            [-0.5, 0, 0, -1],
            [0.5, np.sqrt(1 - mu**2), 0, mu],
            [0.5, -np.sqrt(1 - mu**2), 0, -mu],
        ]
    )
    rows[:, 1:] *= 1 - 1e-13
    exact = 4 * np.log(2) - 2 * sum(y * np.log(y) for y in (1 - mu, 1 + mu))
    assert abs(pair_sum(rows) - exact) < 1e-10
    print(mu, pair_sum(rows), exact)
```

## The energy of one slow turn

In the frame of zero total momentum let $m$ be the reduced mass, $v$ the
relative speed in ordinary units and $K=mv^2/2$. Write $a,b$ for the unit
directions before and after. To lowest order in $v/c$, the spatial array that
changes in a single elastic collision, expressed in joules, is

$$
A=2K(bb^{\mathsf T}-aa^{\mathsf T}).
$$

It has zero trace and squared norm $8K^2\sin^2\theta$. The
[mean squared transverse part](../waves/wave_power.md#from-a-source-to-those-two-changes)
is two fifths of this. The angular integral divided by $2\pi$ is twice the mean.
Hence the loss is $(32/5)K^2\sin^2\theta/E_*$.

There is a check on the normalization. Replace a jump by a linear rise lasting
$\tau$ in the receiving frame. Its rate has a rectangular profile. With positive
angular frequencies, its squared transform relative to the zero-frequency value
integrates to

$$
\int_0^\infty\left(\frac{\sin(\omega\tau/2)}{\omega\tau/2}\right)^2 d\omega
=\frac{\pi}{\tau}.
$$

Dividing the energy by this width gives $32G K^2\sin^2\theta/(5\pi c^5)$ at zero
frequency. Multiply by the relative speed and the differential scattering rate
per unit incident flux. This gives
[Steane's Eq. (8)](https://doi.org/10.1103/PhysRevD.109.063032) per unit angular
frequency, including **one** factor of $\sin^2\theta$. That formula requires
$\hbar\omega$ small compared with collision energies. The rectangular profile is
our extension for this test. At the Planck tick nearly all its integrated weight
lies outside the range justified by this check.

## How many such turns?

Use an ionized mixture with mass density $\rho$, temperature $T$ and hydrogen
mass fraction $X$. Approximate the mass per hydrogen nucleus by the atomic mass
unit $u$ and the number of free electrons per mass unit of everything else by
one half. This gives $n_p=X\rho/u$ and $n_e=(1+X)\rho/(2u)$.

Count only $0\le r/R_\odot\le 0.2$, $4\le K/(kT)\le6$ and $1/4\le z\le3/4$ where
$z=\sin^2(\theta/2)$. We use the new $z$ only for scattering angles. With the
Rutherford cross section and $d\Omega=4\pi dz$,

$$
\begin{aligned}
\frac{d\sigma}{d\Omega}&=\left(\frac{\alpha\hbar c}{4Kz}\right)^2,\\
\int E_{\mathrm{wave}}\,d\sigma
&=\frac{32\pi(\alpha\hbar c)^2}{5E_*}
\int_{1/4}^{3/4}\frac{1-z}{z}\,dz
=\frac{32\pi(\alpha\hbar c)^2}{5E_*}(\log 3-1/2).
\end{aligned}
$$

The cancellation of $K^2$ simplifies the thermal sum. For Maxwell relative
velocities the probability density of $x=K/(kT)$ is $2\sqrt{x/\pi}\,e^{-x}$.
Multiply by speed and integrate over the selected range. The contribution per
volume per second is

$$
n_e n_p\sqrt{\frac{8 kT}{\pi m}}
\left(5e^{-4}-7e^{-6}\right)\int E_{\mathrm{wave}}\,d\sigma.
$$

No factor of a half enters for two different species. Multiply by shell volume
and add. The entries below are powers divided by the nominal solar luminosity.
The second column is the one used for the duration estimate. The last two
columns have separate assumptions described below.

| Profile      | Selected electron and proton turns | Reduced rate | Photon turns |
| ------------ | ---------------------------------: | -----------: | -----------: |
| B16 AGSS09   |                             10,229 |        4,941 |        0.240 |
| B16 GS98     |                              9,956 |        4,759 |        0.249 |
| BS05 AGS, OP |                             10,473 |        5,063 |        0.243 |
| BS05 OP      |                             10,136 |        4,837 |        0.255 |

We use the [tabulated profiles](../verification.md#the-cost-of-one-turn) as
descriptions of a Sun resembling the observed one. They share physical inputs.
Their spread is a check of sensitivity to the profile. It gives no confidence
interval for this calculation.

The [neutrino comparison](https://arxiv.org/abs/2311.16226) gives
$1.038^{+0.069}_{-0.060}[{}^{+0.17}_{-0.15}]$ for the available luminosity in
the same units, releasing the luminosity constraint. Use the higher bracket
minus one as a generous allowance for further losses. From the smallest entry in
the second column, independent contributions would need to be multiplied by at
most $0.208/9956\simeq 2.1\times 10^{-5}$. This is a test of the combined
assumptions, including negligible net storage of energy. The fit's interval
doesn't carry over to a confidence level on the tick duration.

### Reduce the rate

Use the screened Coulomb example of
[García-Cely and Ringwald](https://arxiv.org/abs/2407.18297), with squared
screening momentum in energy units $S=8\pi\alpha(\hbar c)^3n_e/(kT)$ in their
neutral-plasma convention. The squared transferred momentum in the same units is
$Q=8mc^2 Kz$. In the leading Born calculation the square of the screened
amplitude multiplies the cross section by $(1+S/Q)^{-2}$. Across the selected
table rows even the smallest transfers give $S/Q<0.0121$ and $\alpha c/v<0.066$.
This is why we excluded grazing encounters.

Try three reductions **together** to see how much they matter.

- Count only as many electrons as there are protons from hydrogen.
- Multiply the whole rate by 0.8 for unavailable final electron states.
  [Hoof and colleagues](https://arxiv.org/abs/2101.08789) discuss occupation
  numbers reaching about 0.2 in the core, particularly relevant at small
  momenta.
- Use ten times $S$ at the smallest $Q$ allowed in each shell, even though the
  majority of the selected events transfer more momentum.

These are sensitivity choices, with no fitted parameters and no claim that all
plasma effects are bounded by them. Relativistic corrections at the selected
speeds, deviations from the thermal distribution and the detailed composition
are omitted. The most important open physical assumptions concern the emission
itself, in particular coherence, the spectrum and escape.

### Photon turns

For comparison try an incident photon of energy $E$ scattering through the same
angle $\theta$ on a free electron at rest. Take $E\ll m_e c^2$. The recoiling
electron carries the required momentum. Its spatial contribution is of higher
order in $E/(m_e c^2)$. Keep the two photon terms, project them directly and
average.

Write $x=n\cdot a$, $y=n\cdot b$, $\mu=a\cdot b$. Each individual transverse
norm squared in units of $E^2$ has average $\langle(1+x)^2/2\rangle=2/3$. Their
inner product has average

$$
\left\langle\frac{(\mu-xy)^2}{(1-x)(1-y)}
-\frac12(1+x)(1+y)\right\rangle .
$$

Expand $(\mu-xy)^2$ as $[(\mu-x)+x(1-y)]^2$. At fixed $x$ the azimuth average of
$1/(1-y)$ is $1/|x-\mu|$ away from equality. The factor $(\mu-x)^2$ removes the
singularity. Integrating the two pieces on either side of $\mu$ gives

$$
\frac{E_{\mathrm{wave}} E_*}{E^2}
=\frac43 z-8z\log z,\qquad z=(1-\mu)/2 .
$$

Average from zero to one with the unpolarized Thomson density $3(1-2z+2z^2)/2$
to get $5/2$. For a blackbody with energy per volume $a_R T^4$, summing squared
photon energies gives $a_R T^4 kT\,4\zeta(5)/\zeta(4)$. Multiply by
$5n_e\sigma_T c/(2E_*)$ and integrate through the available profiles. The BS05
files end near 0.98 solar radii. The high power of temperature puts most of the
weight deep inside.

This estimate omits plasma dispersion, motion of the electrons, stimulated
scattering, partial degeneracy and correlations. A change of about one fifth
could matter to the comparison with 0.208. We draw no separate rejection from
the photon estimate.

## Numerical calculation

Save the following four profiles in the working directory. The hashes in the
code check the exact inputs. This block uses the
[NIST values](https://physics.nist.gov/cuu/Constants/Table/allascii.txt) and
[IAU units](https://arxiv.org/pdf/1510.07674#page=3). Each shell integral uses
trapezoids, zero integrand at the center and a linear interpolation of the
integrand at the cutoff.

- [SolarModel_B16-AGSS09.dat](https://raw.githubusercontent.com/sebhoof/SolarAxionFlux/bea5b9c199fc907fa016b0aedc04b2cbabf99978/data/solar_models/SolarModel_B16-AGSS09.dat)
- [SolarModel_B16-GS98.dat](https://raw.githubusercontent.com/sebhoof/SolarAxionFlux/bea5b9c199fc907fa016b0aedc04b2cbabf99978/data/solar_models/SolarModel_B16-GS98.dat)
- [SolarModel_BS05-AGSOP.dat](https://raw.githubusercontent.com/sebhoof/SolarAxionFlux/bea5b9c199fc907fa016b0aedc04b2cbabf99978/data/solar_models/SolarModel_BS05-AGSOP.dat)
- [SolarModel_BS05-OP.dat](https://raw.githubusercontent.com/sebhoof/SolarAxionFlux/bea5b9c199fc907fa016b0aedc04b2cbabf99978/data/solar_models/SolarModel_BS05-OP.dat)

```python
from hashlib import sha256
from math import exp, fsum, log, pi, sqrt
from pathlib import Path

# SI throughout. The tick is a conditional input.
c = 299792458
hbar = 6.62607015e-34 / (2 * pi)
ev = 1.602176634e-19
k = 1.380649e-23
alpha = 7.2973525643e-3
u = 1.66053906892e-27
me, mp = 9.1093837139e-31, 1.67262192595e-27
mass = me * mp / (me + mp)
sigma_t = 6.6524587051e-29
radius, luminosity = 6.957e8, 3.828e26
tick = 5.391247e-44
scale = hbar / tick
coupling = alpha * hbar * c
heat = pi**2 * k**4 / (15 * (hbar * c) ** 3)
moment = 4 * fsum(1 / i**5 for i in range(1, 10001)) / (pi**4 / 90)
area_energy = 32 * pi / 5 * (log(3) - 0.5) * coupling**2 / scale
fraction = 5 * exp(-4) - 7 * exp(-6)
print("beam loss in eV", 4 * log(2) * (2e11 * ev) ** 2 / (scale * ev))
print("J, square metres times J, fraction", scale, area_energy, fraction)

digests = {
    "B16-AGSS09": "3fb042300c4a1686cc88fa85c5396b78d48b70d950d5e74841b46194fc595b48",
    "B16-GS98": "ac9a1bdfd72699bd3d702d90b95ad853618b563475e072c9748a9e7e375f3f33",
    "BS05-AGSOP": "c1cd0d7b344fe9279e2bc12342921c8507a7b9d8479c5eda820350a0d5db1449",
    "BS05-OP": "6c5c10eba38c99aeb500dcdf839fede6bdbb06512e7909a04999c3bc399a2439",
}


def integrate(samples, limit):
    total, left, prev = 0.0, 0.0, 0.0
    for right, y in samples:
        if right >= limit:
            edge = prev + (y - prev) * (limit - left) / (right - left)
            return total + (prev + edge) * (limit - left) / 2
        total += (prev + y) * (right - left) / 2
        left, prev = right, y
    return total


for name, digest in digests.items():
    data = Path(f"SolarModel_{name}.dat").read_bytes()
    assert sha256(data).hexdigest() == digest
    ep, photo, stress = [], [], []
    ratios, eta = [], []
    for row in data.decode().splitlines():
        fields = row.partition("#")[0].split()
        if not fields:
            continue
        r, temp, rho, _, _, x = map(float, fields[1:7])
        ne = (1 + x) * 1000 * rho / (2 * u)
        protons = x * 1000 * rho / u
        shell = 4 * pi * radius**3 * r**2 / luminosity
        mean = sqrt(8 * k * temp / (pi * mass))
        power = shell * ne * protons * area_energy * mean * fraction
        ep.append((r, power))
        screening = 8 * pi * alpha * (hbar * c) ** 3 * ne / (k * temp)
        transfer = 8 * mass * c**2 * (4 * k * temp) * 0.25
        stress.append(
            (r, power * 0.8 * (protons / ne) / (1 + 10 * screening / transfer) ** 2)
        )
        if r <= 0.2:
            ratios.append(screening / transfer)
            eta.append(alpha * c / sqrt(8 * k * temp / mass))
        phot = (
            shell
            * 2.5
            * ne
            * sigma_t
            * c
            * heat
            * temp**4
            * (moment * k * temp)
            / scale
        )
        photo.append((r, phot))
    core = integrate(ep, 0.2)
    print(
        name, core, integrate(stress, 0.2), integrate(photo, 1.0), max(ratios), max(eta)
    )
    print("marks at equal increments", core / 0.208)
```

## Integrate the angles and speeds directly

As a separate numerical check use four polar nodes and eleven azimuths to
project the transverse tensor for each of 19 scattering angles. Integrate in
$\theta$ and $K/(kT)$ using 19 Gauss points each. Interpolate the thermodynamic
quantities to 2,000 midpoints with spacing $10^{-4}R_\odot$. This calculation
uses neither the analytic angular integral nor the analytic mean speed in the
selected range.

With no screening the largest relative change in the selected loss from the
first calculation is below $10^{-5}$. With the stated screening scale the range
is 9,839 to 10,346. With ten times the squared screening momentum it is 8,882 to
9,308. These two checks keep the full number of electrons and make no correction
for the availability of final states.

```python
# Continue both preceding blocks. The roots integrate over -1..1.
a, w = leggauss(19)
theta = np.pi / 2 + np.pi / 6 * a
z = np.sin(theta / 2) ** 2
d = np.stack([np.sin(theta), np.zeros_like(theta), np.cos(theta)], axis=1)
A = 2 * (d[:, :, None] * d[:, None, :] - np.diag([0, 0, 1]))
mu, wt = leggauss(4)
phi = np.arange(11) * 2 * np.pi / 11
st = np.sqrt(1 - mu * mu)
n = np.stack(
    [np.outer(st, np.cos(phi)), np.outer(st, np.sin(phi)), np.outer(mu, np.ones(11))],
    axis=2,
)
P = np.eye(3) - n[:, :, :, None] * n[:, :, None, :]
B = P[:, :, None] @ A @ P[:, :, None]
B -= 0.5 * np.trace(B, axis1=-1, axis2=-2)[:, :, :, None, None] * P[:, :, None]
coeff = np.einsum("i,ijmkl,ijmkl->m", wt, B, B) / 11
assert np.max(abs(coeff - 6.4 * np.sin(theta) ** 2)) < 1e-13
solid_angle = (np.pi / 6) * w * 2 * np.pi * np.sin(theta)


def collision(x, screen, temp):
    energy = k * temp * x
    den = z + screen / (8 * mass * c * c * energy)
    section = (coupling / (4 * energy * den)) ** 2
    loss = coeff * energy**2 / scale
    speed = np.sqrt(2 * energy / mass)[:, 0]
    return (
        (2 / np.sqrt(np.pi))
        * np.sqrt(x)
        * np.exp(-x)
        * speed
        * ((section * loss) @ solid_angle)
    )


for name in digests:
    r, T, rho, X = np.loadtxt(f"SolarModel_{name}.dat", usecols=(1, 2, 3, 6)).T
    R = (np.arange(2000) + 0.5) * 1e-4
    t, dens, x = [np.interp(R, r, f) for f in (T, rho, X)]
    ne = (1 + x) * dens * 500 / u
    proton = dens * 1e3 * x / u
    screen = 8 * np.pi * alpha * (hbar * c) ** 3 * ne / (k * t)
    for s in [0, 1, 10]:
        rate = sum(
            ww * collision(5 + xx, s * screen[:, None], t[:, None])
            for xx, ww in zip(a, w)
        )
        total = (
            4
            * np.pi
            * radius**3
            * (R**2 * rate * ne * proton).sum()
            * 1e-4
            / luminosity
        )
        print(name, s, total)
```

## Allow only emissions the pair can pay for

[Physical proposal](../waves/wave_power.md#let-the-pair-pay-for-each-emission) ·
[Checks in Lean](../../checks/Transfer.lean) ·
[Sources](../verification.md#a-transition-between-two-momenta)

We now change the emission Rule. Use quantum mechanics for the matter and for
the two transverse wave modes. Use the same coupling to a change of squared
lengths that gave the
[work in the wave](../waves/wave_power.md#the-work-done-by-changing-the-comparison).
The approximations below require slow relative motion and weak scattering. Keep
the leading contribution in the electrical interaction and in gravity. Let $G$
denote the measured combination $\chi c^5\tau^2/\hbar$.

### How much does one mode carry?

Use SI units. Call the spatially integrated stress $S$. For a plane wave nearly
constant across the encounter, the interaction energy is $-h:S/2$. Use a box of
volume $V$ and polarization matrices $e$ with $e:e=1$. The wave energy density
is $c^2\langle\dot h:\dot h\rangle/(32\pi G)$. Write a real traveling wave as
$e A\exp(i\phi)$ plus its conjugate. Equating the energy in the box to
$\hbar\omega$ gives the squared one-quantum amplitude

$$
|A|^2=\frac{16\pi G\hbar}{Vc^2\omega}.
$$

For a matter transition from state $i$ to state $f$, apply the usual golden
rule. Before summing the matter states, multiply

- $2\pi/\hbar$ and the energy constraint $\delta(K-K'-\hbar\omega)$,
- the squared interaction $|A|^2 |e:S_{fi}|^2/4$,
- the energy $\hbar\omega$ and
- $V\omega^2 d\omega\,d\Omega/[(2\pi)^3 c^3]$ for the wave modes per
  polarization.

Summing polarizations and integrating over the direction of the wave replaces
$|e:S_{fi}|^2$ by $8\pi |S_{fi}^{\mathrm{TF}}|^2/5$. Here TF removes the
three-dimensional trace and the norm uses complex conjugates. This is the
[two-fifths average](../waves/wave_power.md#from-a-source-to-those-two-changes).
The box cancels. The emitted power per angular frequency for this transition is

$$
\frac{8G\hbar\omega^2}{5c^5}|S_{fi}^{\mathrm{TF}}|^2
\delta(K-K'-\hbar\omega).
$$

This use of a density of states and a long observation interval is a continuum
approximation. The existence of ticks does not supply a probability law.

### Check on a bound pair

For an isolated pair let $Q$ be the trace-free mass quadrupole. The relation
$S^{\mathrm{TF}}=\ddot Q/2$ gives $S_{fi}^{\mathrm{TF}}=-\omega^2 Q_{fi}/2$,
since the transition phase changes by $\omega$ per second. Integrate over
positive frequency and divide by the energy of one emission. The rate is

$$
\Gamma=\frac{2G\omega^5}{5\hbar c^5}|Q_{fi}|^2.
$$

Take hydrogen with a fixed nucleus and the $3d$ state with magnetic number two.
For Bohr radius $a$, electron position $r=(r_1,r_2,r_3)$ of length $R$, the
spatial wave functions are proportional to $(r_1+i r_2)^2 e^{-R/(3a)}$ and
$e^{-R/a}$. Use the normalizations of
[Boughn and Rothman](https://arxiv.org/abs/gr-qc/0605052). The nonzero
quadrupole entries are $Q_{11}=-Q_{22}=-i Q_{12}=-i Q_{21}=81m_e a^2/256$. For
example, the angular integral for entry 11 is $8\pi/15$, and the radial one is
$6!(3a/4)^7$. Hence $|Q_{fi}|^2=3^8 m_e^2 a^4/2^{14}$. With
$\omega=4\hbar/(9m_e a^2)$ this gives their rate $\alpha^6Gm_e^3c/(360\hbar^2)$,
about $5.70\times10^{-40}$ per second.

We can see the interaction contribution directly. Keep the trace-free part of
$p_i p_j/m_e-r_i \partial_j(-\alpha\hbar c/R)$. Apply the two momentum
derivatives to the final $1s$ state. In units of $-(\hbar/m_e a^2)^2 Q_{fi}$ the
kinetic part gives

$$
\frac{(4/3)^2}{6\cdot5}+\frac{(4/3)^3}{6\cdot5\cdot4}=\frac{32}{405}.
$$

The electrical part gives another $(4/3)^3/(6\cdot5\cdot4)=8/405$. These are the
same radial integral with two or three fewer powers of $R$. The sum gives
$\omega^2/2$ in the required units. Holding the source potential fixed while
varying the kinetic energy would miss a fifth of this amplitude.

### Let both particles escape

Use relative momentum $p a$ before and $p x b$ after the encounter, with unit
vectors $a,b$, reduced mass $m$, $K=p^2/(2m)$ and $K'=K x^2$. Here $a$ is now a
direction. Neglect the radiated momentum in the relative kinematics to leading
order in speed divided by $c$. Define

$$
q=a-xb,\quad t=q\cdot q,\quad u=a\cdot b,\quad W=1-x^2,\quad
D=t+y,\quad y=\kappa^2/p^2.
$$

The screening momentum $\kappa$ is in momentum units. For one screened Coulomb
interaction the momentum-space matrix element $U$ is proportional to $1/(p^2D)$.
In the first Born approximation the incoming state gains a component of the
outgoing momentum state with coefficient $U/(K-K')$. The outgoing bra gets the
opposite denominator. Since the kinetic stress is diagonal in momentum, together
these give

$$
\frac{U}{K-K'}\,\frac{p^2}{m}
\left(x^2bb^{\mathsf T}-aa^{\mathsf T}\right).
$$

Vary the squared-distance matrix by $h$. At fixed canonical momentum the inverse
matrix changes by $-h$ to first order. The squared transfer changes by
$-p^2 q^{\mathsf T} h q$. Hold the screening scale fixed. The change of $U$ is
therefore $U q^{\mathsf T} h q/D$. This is another contribution to
$-h:S_{fi}/2$. A change in the volume normalization contributes only to the
trace. Add the two stresses **before** squaring. For $K-K'=\hbar\omega$,

$$
\frac{\hbar\omega}{U} S_{fi}^{\mathrm{TF}}=2K B^{\mathrm{TF}},\qquad
B=x^2bb^{\mathsf T}-aa^{\mathsf T}-\frac{W}{D}qq^{\mathsf T}.
$$

This calculation is for positive energy transfer. Take the soft limit after
forming the product.

The final momentum shell contributes $m p x$ per unit solid angle after using
the energy constraint. The elastic one contributes $m p$. Divide by the elastic
golden-rule factor $(2\pi/\hbar)|U|^2$ at the **same transfer**, then restore
the associated Born area $(\alpha\hbar c/(K D))^2$. This is just a way to fix
the incident flux normalization. Let $d\Sigma$ be the emitted energy times
differential cross section. Integrate over the azimuth of the outgoing relative
momentum.

$$
\begin{aligned}
\frac{d^2\Sigma}{d\omega\,du}
&=\frac{32G(\alpha\hbar c)^2}{5c^5}\ x\,N(x,u,y),\\
N&=\frac{|B^{\mathrm{TF}}|^2}{D^2}
=\frac{2x^2(1-u^2)}{D^2}
+\frac{2 W^2}{3}\left(\frac{1}{D}+\frac{t}{D^2}\right)^2 .
\end{aligned}
$$

At $x=1$ this is the [soft result](#the-energy-of-one-slow-turn) with the
screened cross section. At $x=0$ the final momentum shell vanishes. There is no
extra free normalization at the high-frequency end.

### Check all angles against the screened calculation

For $x>0$ put $P=(1+x)^2$, $M=(1-x)^2$, $R=1+x^2+y$, $D_+=P+y$ and $D_-=M+y$.
Change variables from $u$ to $D$. The quantity $3x\int_{-1}^1 N\,du$ is the
following primitive evaluated at $D_+$ minus its value at $D_-$,

$$
-\frac{3D}{4}+\frac{3R}{2}\log D-
\frac{3x^2-3R^2/4+4W^2}{D}+\frac{2W^2 y}{D^2}
-\frac{W^2 y^2}{3D^3}.
$$

Use $W^2=PM$ and $3x^2-3R^2/4=-3D_+D_-/4$. We get

$$
\begin{aligned}
3x\int_{-1}^1 N\,du
&=\frac{3R}{2}\log\frac{D_+}{D_-}+10x+J(P,M)-J(M,P),\\
J(P,M)&=\frac{yM(18P^2+29Py+12y^2)}{3(P+y)^3}.
\end{aligned}
$$

This is exactly the bracket in the
[García-Cely and Ringwald supplement](https://arxiv.org/pdf/2407.18297) for
distinguishable particles with unit charge magnitudes. To compare their
differential cross section times speed, divide the emitted energy by
$\hbar\omega$ and multiply by $p/m$. We kept the full screening dependence.
[Lean](../../checks/Transfer.lean) checks the two squares, the powers of $D$ in
the integrand and the algebra of the endpoints.

### How much can screening matter?

Take any nonnegative weighted average of these potentials with weights adding to
one. The stress amplitude is linear in the potential at this order. Replace
$1/D$ and $1/D^2$ in the last expression for $N$ by their respective averages
$f,g$ **inside** the squares. For $t>0$ we have $0\le tf\le1$ and
$0\le t^2g\le1$. Thus neither square can exceed the unscreened one. This also
covers a single static screening scale. We haven't included a dynamical response
of the surroundings to the wave.

For no screening, integrate $x\int N\,du$ over the fractional energy carried
away, $1-x^2$. The result is

$$
\int_0^1 2x\left[(1+x^2)\log\frac{1+x}{1-x}+\frac{10x}{3}\right] dx
=\frac{50}{9}.
$$

The two log moments with weights $x$ and $x^3$ are $1$ and $2/3$, respectively.
Integrate by parts using primitives vanishing at $x=1$. The unscreened spectrum
has an integrable singularity at the soft end. The total is
$\Sigma=(320/9)G(\alpha\hbar c)^2 K/(\hbar c^5)$, as in
[Steane's Born calculation](https://arxiv.org/abs/2309.06972) for an external
potential with the appropriate reduced mass.

Omit just the interaction part of the stress. The decrease in $N$ is $2W^2/t^2$
for $y=0$. Since $\int_{-1}^1 du/t^2=2/W^2$ for $x<1$, this removes
$\int_0^1 8x^2\,dx=8/3$ from $50/9$, leaving $26/9$.

### Solar powers with the energy constraint

Use the profiles, thermal velocities, angular selection and temperature cuts
from [the one-tick test](#how-many-such-turns). In the integrals $K/(kT)$ now
has weight proportional to its square times its negative exponential, because
$\Sigma$ is proportional to $K$ at fixed $y$. The code integrates the energy
fraction with $2x\,dx$ and the scattering cosine over $[-1/2,1/2]$. All entries
below are in units of $10^{-21}$ times the nominal solar luminosity. Each column
changes only the stated choice relative to the first.

| Profile      | Screened | Omit interaction stress | Require $x\ge 1/2$ | No screening |
| ------------ | -------: | ----------------------: | -----------------: | -----------: |
| B16 AGSS09   |    1.334 |                   0.876 |              0.997 |        1.360 |
| B16 GS98     |    1.311 |                   0.861 |              0.980 |        1.337 |
| BS05 AGS, OP |    1.368 |                   0.898 |              1.023 |        1.395 |
| BS05 OP      |    1.340 |                   0.879 |              1.001 |        1.365 |

The Born approximation can fail for small final speeds. In the third column of
numbers we retain only final speeds at least half the incoming one, so the
Coulomb parameter $\alpha c/v$ stays below 0.132 at both ends. About three
quarters of the estimate survives this cut. This tests sensitivity to one
assumption, without assigning an error bar.

The last number printed for each model uses all angles, the whole Sun and all
thermal energies in the unscreened model. It uses
$\langle vK\rangle=2kT\langle v\rangle$ and ranges from $8.36$ to $8.71$ times
$10^{-20}$ solar luminosities. The bound on screening applies **within this
approximation**. The slowest collisions, very soft waves with multiple
scatterings, ionization in the outer layers, electron occupation effects,
transitions into bound states and other emission channels would require separate
treatment. None of these calculations measures an individual tick.

Continue the [numerical calculation](#numerical-calculation) with NumPy. The
code compares the full matrix, its two squares and the integrated spectrum at 19
momentum and screening pairs. The solar result is checked at two orders of
quadrature.

```python
import numpy as np
from numpy.polynomial.legendre import leggauss

# Reuse the constants and shell integration in the first solar calculation.
gravity = 6.67430e-11
prefactor = (32 / 5) * gravity * coupling**2 / (hbar * c**5)


def angular(x, z, y, weight=1):
    t = (1 - x) ** 2 + 2 * x * (1 - z)
    d = t + y
    n = 2 * x * x * (1 - z * z) + (2 / 3) * (1 - x * x) ** 2 * (1 + weight * t / d) ** 2
    return n / d**2


def check_spectrum():
    v, wt = leggauss(48)
    for x in [0.1, 0.5, 0.8, 0.95, 1.0]:
        for y in [0, 0.01, 0.1, 2.0]:
            if x == 1 and y == 0:
                continue
            p, m = (1 + x) ** 2, (1 - x) ** 2

            def correction(a, b):
                return (
                    y * b * (18 * a * a + 29 * a * y + 12 * y * y) / (3 * (a + y) ** 3)
                )

            L = log((p + y) / (m + y)) / 2
            predicted = (
                3 * (1 + x * x + y) * L + 10 * x + correction(p, m) - correction(m, p)
            )
            # Use log(D) for a sharp peak near forward scattering.
            delta = (m + y) * np.expm1((1 + v) * L)
            z = 1 - delta / (2 * x)
            w = wt * (m + y + delta) * L / (2 * x)
            answer = 3 * x * (angular(x, z, y) @ w)
            assert abs(answer - predicted) < 1e-10
            # Compute the whole matrix independently at all 48 angles.
            b = x * np.column_stack((np.sqrt(1 - z * z), 0 * z, z))
            a = np.array([0, 0, 1])
            q = a - b
            D = np.sum(q**2, axis=1) + y

            def outer(v):
                return v[:, :, None] * v[:, None, :]

            A = outer(b) - np.outer(a, a) - (1 - x * x) * outer(q) / D[:, None, None]
            trace = np.trace(A, axis1=1, axis2=2)
            B = A - trace[:, None, None] * np.eye(3) / 3
            assert np.allclose(
                np.sum(B**2, axis=(1, 2)) / D**2,
                angular(x, z, y),
                rtol=1e-11,
                atol=1e-13,
            )
    # Absolute rate from the separate bound-state calculation.
    print("3d to 1s per second", alpha**6 * gravity * me**3 * c / (360 * hbar**2))


check_spectrum()


def average(order, y, weight=1, low=0):
    nodes, weights = leggauss(order)
    z = nodes / 2
    total = np.zeros_like(y)
    for x, w in zip(low + (1 - low) * (nodes + 1) / 2, weights):
        total += (
            x
            * x
            * (1 - low)
            * w
            * (angular(x, z, y[..., None], weight) @ (weights / 2))
        )
    return total


def power(name, order=16):
    r, T, rho, X = np.loadtxt(f"SolarModel_{name}.dat", usecols=(1, 2, 3, 6)).T
    keep = np.searchsorted(r, 0.2) + 1
    ne = (1 + X) * 500 * rho / u
    nh = X * 1000 * rho / u
    rate = (
        4
        * pi
        * radius**3
        * r**2
        * ne
        * nh
        * np.sqrt(8 * k * T / (pi * mass))
        * prefactor
        * k
        * T
        / luminosity
    )
    # All kinetic energies and angles, no screening
    all_angles = integrate(zip(r, rate * 100 / 9), 1.0)

    def add(w):
        return integrate(zip(r[:keep], rate[:keep] * w), 0.2)

    nodes, weights = leggauss(order)
    screen = 8 * pi * alpha * (hbar * c) ** 3 * ne[:keep] / (k * T[:keep])
    y = screen / (2 * mass * c * c * k * T[:keep])
    predicted = []
    for weight, low in [(1, 0), (0, 0), (1, 0.5)]:
        window = sum(
            w * energy**2 * np.exp(-energy) * average(order, y / energy, weight, low)
            for energy, w in zip(nodes + 5, weights)
        )
        predicted.append(add(window))
    noscreen = add((26 * exp(-4) - 50 * exp(-6)) * average(order, np.array(0.0)))
    return np.array([*predicted, noscreen, all_angles])


for name in digests:
    values = power(name, 16)
    check = power(name, 10)
    assert np.max(abs(check / values - 1)) < 1e-8
    print(name, values)
```
