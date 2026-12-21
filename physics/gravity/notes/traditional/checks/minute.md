# Refit the cesium fringes

> **[Traditional physics and experiments](../README.md)** · This fit uses the
> measured cesium fringes and a model of contrast.

[The source as a probe](../paths/a_fresh_copy.md) ·
[Where the readings come from](../verification.md#two-sources)

Get the two versions of Figure 2 from
[the original release](https://doi.org/10.5281/zenodo.7187202) and
[the update](https://doi.org/10.5281/zenodo.15227841). Put the tables beside the
extracted code as follows. We used Python 3.13 with NumPy 2.5.5 and SciPy
1.18.1.

```sh
mkdir -p data
curl -fLsS 'https://zenodo.org/records/7187202/files/Fig2.csv?download=1' -o data/minuteFig2.csv
curl -fLsS 'https://zenodo.org/records/15227841/files/Fig2%20-%20new.csv?download=1' -o data/minute2.csv
sha256sum data/minuteFig2.csv data/minute2.csv
```

```text
af48be5a03b26d1ad8d692e709c0f83474096e84d212d1a5209f2b8e70a71618
f06f54948731eacb340a340454461b31abb011c96c297aa80b5da1192f952a07
```

## Contrast in an exit population

Each row contains a table and a fitted expression. Read only the table. The
first seven scans in the two versions agree to rounding within
$1.4\times10^{-17}$. The update includes twenty points at about 70 seconds. The
asymmetry is the difference of the two output populations divided by their sum.
The authors removed offsets in plotting it. A constant subtraction does not
affect the slopes below.

The [paper](https://arxiv.org/pdf/2210.07289) gives the lattice wavelength 943
nm, a gap of about 1.9 micrometers and the cesium recoil energy in frequency
units for 852 nm light. The gap corresponds to four half-wavelengths. From the
recoil of a photon with momentum $h/\lambda$,

$$
f_r=\frac{h}{2m\lambda^2},\qquad
s=\frac{\hbar}{m}=\frac{f_r\lambda^2}{\pi}.
$$

Here $h$ is Planck's constant. We use these rounded values as inputs, including
in the atom's inertia below. We don't need an atomic mass unit.

Fit an intercept and coefficients $a,b$ on the sine and cosine at fixed angular
frequency $\omega$. Contrast is the length of the vector $(a,b)$. Report its
local standard error by projecting the fitted covariance along the vector. Near
zero that approximation is unreliable. Test the null of both coefficients zero
together by the reduction of residual sum of squares relative to fitting just
the intercept. Use 2 and 17 degrees of freedom.

We give each point in a scan the same weight. Within a scan the error model
assumes independent normal errors of common unknown variance. Subtracting a
common offset from all points still gives the same test. Different scans can
have different noise. The last part also asks which frequency fits each group
best within 20,000 to 60,000 radians per second by minimizing the sum of log
residual sums of squares. The scans have equal sizes. This is a local frequency
check over a range picked using the expected rate. Discrete sampling permits
other aliases.

```python
import csv
import json
from pathlib import Path
from math import pi, hypot, log, log1p, sqrt, expm1
import numpy as np
from scipy.optimize import minimize_scalar
from scipy.stats import f as fdist, chi2


def readscan(name):
    with open(Path("data") / name, newline="") as f:
        rows = csv.reader(f)
        next(rows)
        return [
            np.array(json.loads(a.replace("{", "[").replace("}", "]"))) for a, b in rows
        ]


scans = readscan("minute2.csv")
early = readscan("minuteFig2.csv")
print(
    "scans",
    len(scans),
    [len(s) for s in scans],
    "max difference in shared entries",
    max(abs(a - b).max() for a, b in zip(early, scans)),
)
s = 2066.3 * (852e-9) ** 2 / pi
hbar = 6.62607015e-34 / (2 * pi)
g = 9.81
d = 4 * 943e-9 / 2
omega = g * d / s
print("s, m, rate", s, hbar / s, omega)


def design(data, rate, offset=True):
    t, y, err = data.T
    angle = rate * (t - t.mean())
    X = np.column_stack([np.sin(angle), np.cos(angle), np.ones_like(t)])
    return X[:, : 3 if offset else 2], y


def armfit(data, rate, offset=True):
    X, y = design(data, rate, offset)
    a = np.linalg.lstsq(X, y, rcond=None)[0]
    C = hypot(a[0], a[1])
    rss = np.sum((X @ a - y) ** 2)
    df = len(y) - len(a)
    cov = rss / df * np.linalg.inv(X.T @ X)
    Cerror = sqrt(a[:2] @ cov[:2, :2] @ a[:2]) / C
    Fstat = (np.sum((y - y.mean()) ** 2) / rss - 1) * df / 2
    prob = fdist.sf(Fstat, 2, df)
    maxerr = sqrt(2 * fdist.isf(0.05, 2, df) * np.linalg.eigvalsh(cov[:2, :2])[-1])
    return C, Cerror, rss, prob, C - maxerr, a, cov


for q in scans:
    C, e, rss, p, low, a, cov = armfit(q, omega)
    c0 = armfit(q, 38700)[0]
    print(
        f"{q[:, 0].mean():>8.4f} {C:.5f} {e:.5f} {p:.4g} {low:.5f} {c0:.5f} {armfit(q, 38700, False)[0]:.5f} {a[2]:+.5f}"
    )
ps = [armfit(q, omega)[3] for q in scans]
for j in (2, 3, 8):
    print(j, chi2.sf(-2 * sum(map(log, ps[-j:])), 2 * j))


def ratescan(rate, rows):
    return sum(log(armfit(s, rate)[2]) for s in rows)


for q in [scans[:2], scans[:5], scans, scans[5:]]:
    opt = minimize_scalar(ratescan, bounds=(20000, 60000), args=(q,), method="bounded")
    print(opt.x, opt.fun, ratescan(omega, q), ratescan(38700, q))
```

At 30, 60 and 70 seconds we find individual null probabilities of 0.0086, 0.017
and 0.048. Combining the last two by Fisher's method, assuming independence of
the scans, gives 0.0068. Those checks use the expected frequency. They are for
the plotted means, without the original exposures or a model for slow drift. The
first five all have individual probabilities below $2\times10^{-10}$ on the same
assumptions.

Our late contrasts differ slightly from the authors' 4.36, 4.21 and 2.86 percent
in Extended Data Table 1. The supplied plot expressions have amplitudes 4.37,
4.21 and 2.71 percent. Even using their nominal 38.7 radians per millisecond and
either fixing the offset at zero or fitting it doesn't recover all those values.
The largest difference from the table is less than half a percentage point. We
haven't reconstructed their full reduction from exposures. The 70 second data
were acquired after an apparatus change.

## The most we can lose

For each scan take the $2\times2$ covariance $S$ of the sine and cosine
coefficients. The usual joint confidence ellipse for the two coefficients has
longest radius $\sqrt{2F_{2,17}(1-\alpha)\lambda_{\max}(S)}$, with $F$ denoting
a quantile. Subtract that radius from the fitted length for a conservative lower
bound. Use $\alpha=0.05/8$ for each ellipse. The union bound then allows us to
use any of the eight scans with at least 95 percent simultaneous coverage under
the stated model. This does not account for an error in frequency, apparatus
systematics or assembly of the plotted points. Use the shortest hold in each
scan and treat contrast as constant over the additional 380 microseconds.

For initial contrast at most one this gives the tightest loss rate at 15.05
seconds. With the apparatus maximum of one half, 10.01 seconds gives about 0.112
per second. The code uses $N=T/\tau$ marks. Taking an integer part would have no
effect at the displayed precision for the tick durations considered.

The last two columns of the first block below give the small-amplitude tick
threshold $(t_m^2/\Gamma)^{1/3}$ for the single-copy trial with variable tick,
and the lower estimate $M^2/(\tau\Gamma)$ for the number of independent
contributors with a Planck tick. Here $t_m=Gm/c^3$. The exact count bound is
$M^2/(\exp(\tau\Gamma)-1)$. Use `expm1` for that denominator. Across these
positive bounds the approximation is accurate to the displayed precision.

The second block repeats the estimates with alternative weighting, dropping one
point at a time, and changing the expected frequency by half a percent in either
direction. The column `HC3max` uses the largest standard error along any
direction in the coefficient plane under the HC3 estimate of unequal variances.
The results are sensitivity checks.

```python
G = 6.67430e-11
light = 299792458
tau = sqrt(hbar * G / light**5)
time_m = G * (hbar / s) / light**3
M = time_m / tau
print("Cs + hypothetical tick", tau, time_m, M, tau / log1p(M * M))
for j, q in enumerate(scans):
    C, e, rss, p, low, a, cov = armfit(q, omega)
    lower = C - sqrt(
        2
        * fdist.isf(0.05 / len(scans), 2, len(q) - 3)
        * np.linalg.eigvalsh(cov[:2, :2])[-1]
    )
    if lower <= 0:
        continue
    T = q[:, 0].min()
    rate = -log(lower) / T
    print(
        j,
        lower,
        rate,
        -expm1(-rate * tau),
        (time_m**2 / rate) ** (1 / 3),
        M**2 / (tau * rate),
    )
```

```python
for q in scans:
    X, y = design(q, omega)
    a = np.linalg.lstsq(X, y, rcond=None)[0]
    r = y - X @ a
    H = X @ np.linalg.inv(X.T @ X) @ X.T
    stat = np.linalg.solve(X.T @ X, X.T)
    V = stat * (r / (1 - H.diagonal()))[None, :]
    D = np.sqrt(np.linalg.eigvalsh((V @ V.T)[:2, :2])[-1])
    p = q[:, 2] ** -1
    b = np.linalg.lstsq(X * p[:, None], y * p, rcond=None)[0]
    print(
        "t,HC3max,weighted, range when dropping one",
        q[:, 0].mean(),
        D,
        np.linalg.norm(b[:2]),
        np.min(np.linalg.norm(a[:, None][:2] - V[:2], axis=0)),
        np.max(np.linalg.norm(a[:, None][:2] - V[:2], axis=0)),
    )
for b in (1, 0.5):
    for q in [scans[3], scans[4]]:
        print("initial", b, "T", q[0, 0])
        for omega2 in [omega * 0.995, omega, omega * 1.005]:
            C, e, rss, p, low, a, cov = armfit(q, omega2)
            lower = C - sqrt(
                2
                * fdist.isf(0.05 / len(scans), 2, len(q) - 3)
                * np.linalg.eigvalsh(cov[:2, :2])[-1]
            )
            rate = -log(lower / b) / q[:, 0].min()
            print("contrast,decay,max lost per mark", lower, rate, rate * tau)
```

## How much can separating two waves change the contrast?

Use the [outgoing record](pair.md#which-waves-can-keep-a-record) for a slow
compact system. We take the incident modes to be in their vacuum state. Let $Q$
be the difference between the two trace-free mass quadrupoles, including the
apparatus. Use the frequency convention
$\hat Q(\omega)=\int e^{i\omega t}Q(t)\,dt$ and sum the squares of all nine
entries. With physical units, the loss exponent is

$$
L=-\log V_{\mathrm{wave}}
=K\int_0^\infty \omega^5|\hat Q(\omega)|^2\,d\omega,\qquad
K=\frac{G}{10\pi\hbar c^5}.
$$

Here $V_{\mathrm{wave}}$ multiplies the contrast from other causes. We use only
$K\ge0$ for the test. The expression comes from the
[quadrupole approximation](../waves/wave_power.md#from-a-source-to-those-two-changes)
and the additional assumption about the wave modes. Compare
[Matsui](https://arxiv.org/abs/2607.20867). It is a calculation at leading
order. It assumes that the frequencies that contribute appreciably have
wavelengths long compared with the apparatus.

Stretching the entire motion to $Q(t/2)$ takes $\hat Q(\omega)$ to
$2\hat Q(2\omega)$. The loss is multiplied by $4/2^6=1/16$.

### A fixed opening and return

Instead vary only the quiet hold $H$. Put $\dot Q=A+B$, the changes during the
opening and closing. Let each be smooth, real, supported in a window of length
at most $T$, and unchanged apart from a shift of the second window. Assume the
windows are separated by at least $H$. The two histories agree before and after
the experiment.

Define

$$
J(A)=\int_0^\infty\omega^3|\hat A(\omega)|^2\,d\omega,\qquad
L_* = K[J(A)+J(B)].
$$

The loss $L_H$ equals $KJ(A+B)$. The only dependence on $H$ is in the product of
the two Fourier transforms. For times $t$ in the first window and $s$ in the
second, the weighting of this product is

$$
\lim_{\epsilon\downarrow0}\int_0^\infty
\omega^3e^{-\epsilon\omega}\cos(\omega(s-t))\,d\omega
=\lim_{\epsilon\downarrow0}6\operatorname{Re}(\epsilon-i(s-t))^{-4}
=\frac{6}{(s-t)^4}.
$$

This follows by three differentiations of the exponential integral. The absolute
bound $6/H^4$ holds even before the limit. The frequency integral of the
weighted product converges by Cauchy–Schwarz for finite $J$. Thus

$$
|L_H-L_*|\le\frac{12K}{H^4}
\int |A(t)|\,dt\int |B(s)|\,ds.
$$

How large can those two integrals be relative to $L_*$? On $[0,T]$ we have
$\int |A'|^2\ge(\pi/T)^2\int|A|^2$. Expand the integral of
$|A'-(\pi/T)\cot(\pi t/T)A|^2$ and integrate the product by parts. $A$ vanishes
at the ends. Translate each window to use this argument.

By Parseval, $\int_0^\infty|\hat A|^2=\pi\int |A|^2$. Weight frequencies by
$|\hat A|^2$ and divide by the total. The mean square frequency is at least
$(\pi/T)^2$. The mean cube is at least the mean square raised to $3/2$ by
convexity. So

$$
J(A)\ge\frac{\pi^4}{T^3}\int|A|^2,\qquad
\int |A|\le\frac{T^2}{\pi^2}\sqrt{J(A)}.
$$

The zero function also satisfies the bounds. Use $2\sqrt{J(A)J(B)}\le J(A)+J(B)$
to obtain

$$
\boxed{|L_H-L_*|\le a_H L_*,\qquad
a_H=\frac{6}{\pi^4}\left(\frac{T}{H}\right)^4.}
$$

### Let the strengths vary

For two gaps $h<t$ put $a=a_h<1$ and $b=a_t$. The difference
$|e^{-L_h}-e^{-L_t}|$ is at most $(a+b)L_* e^{-(1-a)L_*}$. Maximize over all
$L_*\ge0$. The largest possible change is bounded by

$$
\boxed{\frac{a+b}{e(1-a)}.}
$$

The observed contrast can be the length of a sum of complex amplitudes
$w_i e^{-L_{i,H}}$ with $\sum_i |w_i|\le1$. The triangle inequality gives
exactly the same bound if the weights are fixed.
[Quiet.lean](../../checks/Quiet.lean) verifies this part, starting from the two
relative error inequalities.

```sh
cd space/lean/ReasonSpace
lake env lean ../../../physics/gravity/notes/checks/Quiet.lean
```

Use the existing simultaneous error regions for eight fitted contrasts. Take a
lower value at the earlier scan and an upper one at the later scan. We treat the
contrast as constant over each short scan and use its shortest hold for the
bound. The last number printed is the minimum $T$ needed for this necessary
inequality to allow the drop. It is about 7.50 s for the 5 to 15 s comparison at
the nominal frequency. That would require some part of at least one change to
extend much longer than the pulse pair. The two neighboring trial frequencies
are sensitivity checks. Varying populations, phase rates or motion during the
hold are outside the test.

```python
# Use the same simultaneous confidence regions as in the rate test.
def envelope(j, rate):
    data = scans[j]
    contrast, *_, cov = armfit(data, rate)
    radius = sqrt(
        2
        * fdist.isf(0.05 / len(scans), 2, len(data) - 3)
        * np.linalg.eigvalsh(cov[:2, :2])[-1]
    )
    return data[:, 0].min(), max(0.0, contrast - radius), min(1.0, contrast + radius)


def compare_windows(j, k, rate, T):
    h, v, _ = envelope(j, rate)
    t, _, w = envelope(k, rate)
    c = 6 / pi**4
    first, last = c * (T / h) ** 4, c * (T / t) ** 4
    assert first < 1
    limit = (first + last) / (np.e * (1 - first))
    gap = v - w
    duration = (np.e * gap / (c * ((1 + np.e * gap) / h**4 + 1 / t**4))) ** 0.25
    print(j, k, round(rate, 3), h, t, v, w, gap, limit, duration)
    assert gap > limit


for rate in [0.995 * omega, omega, 1.005 * omega]:
    for a, b in [(2, 4), (3, 4), (3, 7)]:
        compare_windows(a, b, rate, 1.0)
```

## Bound the effect of a delay in whole marks

Use the [finite pulse record](wave_records.md). Let $A$ denote the difference of
the opening pulses between the two alternatives and $B$ the difference for
closing. Keep their shapes fixed, separated by at least $h$ seconds of silence.
Assume the entire span of each set of pulses is at most $T$ seconds, including
any extra marks used in making the second differences. Use $\tau$ seconds per
tick and $h>\tau$.

In units of $k/\pi$ the loss of a list is the quadratic form with diagonal one.
At odd lags the coefficient is zero. At positive even lag $2j$ it is
$-1/(4j^2-1)$. Split each window into two groups according to parity. There are
at most $n=\lfloor T/(2\tau)\rfloor+1$ entries per group, filling in zeros.

### How little can one window cost?

In a row with $p$ places to the left and $q$ to the right in its group, subtract
the absolute values of the off-diagonal entries from one. Using
$1/(4j^2-1)=[1/(2j-1)-1/(2j+1)]/2$, what remains is

$$
\frac12\left(\frac{1}{2p+1}+\frac{1}{2q+1}\right)
\ge\frac{1}{p+q+1}\ge\frac1n.
$$

Use $2|ab|\le a^2+b^2$ on each pair. The loss of a window is at least $1/n$
times the sum of squares, in the same units. Apply this separately to $A$ and
$B$. Call the sum of their individual losses $L_*$.

### How much can the windows do together?

Across the gap each weight is at most $\tau^2/(h^2-\tau^2)$ in magnitude. Each
entry has at most $n$ partners of the same parity in the other window. The same
inequality for a pair gives

$$
|L_h-L_*|\le a_h L_*,\qquad a_h=\frac{(n\tau)^2}{h^2-\tau^2}.
$$

The phase response between windows vanishes because the lag exceeds one. For
$a_h<1$, the pointwise change of contrast from $e^{-L_*}$ is at most

$$
a_h L_*e^{-(1-a_h)L_*}\le\frac{a_h}{e(1-a_h)}.
$$

This also bounds the change in **each expected asymmetry**. Allow a fixed
mixture with the sum of absolute weights at most one, as in
[the earlier calculation](#let-the-strengths-vary). The phase offsets of the
mixture must stay fixed relative to each other. We allow a common starting phase
to change from scan to scan.

For $\tau\le T$ we can use $n\tau\le\min(T,T/2+\tau)$. For the first inequality,
if $\tau>T/2$ there is at most one entry per group. Otherwise use the second
inequality. With $T=1$ second and any $\tau\le1$ second, the change in asymmetry
is at most 0.0153 at 5.11 seconds and 0.00164 at 15.05 seconds. The tick limits
here deliberately allow more than the apparatus timing could support.

## Compare the scans at any common frequency

The times in each scan, sorted and rounded to microseconds, start at a different
time but have the same spacing. Put $u=j-9.5$ for $j=0,\ldots,19$. Let the mean
reading at that index be

$$
c+a\sin(fu)+b\cos(fu)+e_j.
$$

Here $f$ is the unknown phase per sample and $e_j$ is the pointwise change
bounded above. If only the wave delay changes the contrast, $a^2+b^2$ must be
the same in both scans. We can let $a,b,c$ themselves change.

Use fixed odd and even weights to measure two numbers. Regress each scan on
sine, cosine and an intercept at a **template** phase of $\pi/4$ per sample,
about one cycle per eight readings. This choice uses the approximate period
visible in the scans. We are not fitting $f$. On the symmetric grid the sine row
of the regression is odd and the cosine row is even with sum zero. Without
$e_j$, the two expected coefficients are therefore

$$
s(f)a,\qquad t(f)b.
$$

The scale factors are unknown but common. This includes aliases. If both
absolute coefficients are larger in one scan than in the other, neither scale
factor is zero. Squaring and adding after canceling each factor shows that the
underlying contrast was larger too.

### How much do we allow for error?

Apply the [same simultaneous intervals](#let-the-strengths-vary) to the two
coefficients, now with individual coordinate radii from the ellipse. Even with a
wrong template these cover the **projection of the true means** under the stated
noise assumptions. Projected normal noise and residual noise are independent.
Any mismatch left in the residual gives a noncentral chi-square denominator in
place of a central one. It is stochastically larger because the probability for
spherical normal noise to land inside a ball decreases as we move the ball away
from zero. Slice parallel to the shift and use symmetry and monotonicity of the
normal density on each slice. Thus the usual ellipse is conservative for this
projection.

Allow for eight scans as before. Then widen each interval again by the pointwise
wave allowance times the sum of absolute weights for that coefficient. This lets
the wave effect vary within a scan. For sensitivity, separately treat the third
column as known independent Gaussian standard errors before offset removal. Use
a single ellipsoid for **all twenty readings** within each scan. Its radius in
units of those errors is the square root of the upper $0.05/8$ critical value of
$\chi^2_{20}$. Cauchy–Schwarz bounds the error of a projection by that radius
times the length of its weights multiplied entry by entry by the reported
errors. This covers all choices of zero-sum weights simultaneously. Subtracting
any common offset cancels.

The ratio of the later upper bound to the earlier lower bound in each component
constrains that component's change. The larger of the two ratios bounds the
change in contrast. At $T=1$ second and $\tau\le1$ second it is below 0.634 with
the regression errors and below 0.931 in the sensitivity check. For
$\tau\le0.001$ second the first calculation would need $T$ of at least 3.91
seconds for this comparison to allow equal contrasts. The calculation gives a
necessary duration under these assumptions. It leaves the actual pulse duration
open.

As before we have the published points, without the individual exposures. The
first coverage calculation treats the template as fixed. We explored the data in
developing the comparison. We haven't assigned a significance to that
exploration. Timing jitter that invalidates the common grid, a changing
frequency, different mixtures or a changing visibility for any other reason
would require a different test.

```python
from scipy.optimize import brentq


def templates(n):
    u = np.arange(n) - (n - 1) / 2
    phase = np.pi * u / 4
    T = np.column_stack((np.sin(phase), np.cos(phase), np.ones(n)))
    weights = np.linalg.solve(T.T @ T, T.T)
    a, b = weights[:2]
    assert np.allclose(a, -a[::-1]) and np.allclose(b, b[::-1])
    assert np.allclose(weights[:2].sum(axis=1), 0)
    return T, weights


def readings(scan):
    t, y, err = scan[np.argsort(scan[:, 0])].T
    n = len(t)
    us = np.rint(t * 1e6).astype(int)
    assert n == 20 and np.all(np.diff(us) == 20)
    assert np.max(abs(t - us * 1e-6)) < 4e-14
    T, W = templates(n)
    fit = W @ y
    R = W[:2]
    rms2 = sum((y - T @ fit) ** 2) / (n - 3)
    radius = np.sqrt(
        2 * fdist.isf(0.05 / len(scans), 2, n - 3) * rms2 * (R * R).sum(axis=1)
    )
    # Separate sensitivity check using the third column.
    alt = sqrt(chi2.isf(0.05 / len(scans), n)) * np.linalg.norm(R * err, axis=1)
    return t[0], fit[:2], radius, alt, np.sum(abs(R), axis=1)


templates_result = [readings(s) for s in scans]


def window(t, T, tick):
    # t is a lower bound on the gap. T and tick are upper bounds.
    width = min(T, 0.5 * T + tick) if tick <= T else tick
    a = width**2 / (t * t - tick**2)
    assert 0 <= a < 1 and t > tick
    return a / (np.e * (1 - a))


def corrected(i, T, tick, tabular=False):
    h, raw, rad, alt, k = templates_result[i]
    p = window(h, T, tick)
    r = (alt if tabular else rad) + p * k
    return np.abs(raw) - r, np.abs(raw) + r


for i in [2, 4]:
    h, raw, rad, alt, k = templates_result[i]
    print("hold, weights, comparison", h, k, raw)
    print("errors, alternative", rad, alt, window(h, 1, 1))
for tabular in (False, True):
    for tick in [1, 0.001]:
        lo = corrected(2, 1, tick, tabular)[0]
        hi = corrected(4, 1, tick, tabular)[1]
        print(
            "tabular errors, tick limit, lower, upper, ratio",
            tabular,
            tick,
            lo,
            hi,
            max(hi / lo),
        )
        assert np.all(lo > hi)

        # Full duration where this comparison first loses power.
        def margin(T):
            early = corrected(2, T, tick, tabular)[0]
            late = corrected(4, T, tick, tabular)[1]
            return min(early - late)

        print("required duration at least", brentq(margin, 1, 5))
```
