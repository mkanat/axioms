# The energy cost of a single turn

[Wave Rule and verdict](../waves/wave_power.md#can-a-whole-turn-take-one-tick) ·
[Source locations](../verification.md#the-cost-of-one-turn)

We test a particular extension of the weak wave equation. Take the entire change
of motion in one tick. Use a difference across one mark for the wave power even
for that abrupt a change. The verdict depends on both assumptions.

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
[overlap of two unit intervals](../propagation/one_moving_step.md#what-if-sending-and-receiving-use-the-same-comparison).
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
