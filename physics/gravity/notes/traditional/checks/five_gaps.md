# Checking the turning wheel

> **[Traditional physics and experiments](../README.md)** · These are
> predictions of a specified response for the turning wheel.

[What the five gaps tell us](../laboratory/five_gaps.md) ·
[Sources and dimensions](../verification.md#five-gaps)

Run the Python blocks in order. The first four use just the numbers below. For
the last two put the
[article PDF](https://pmc-oa-opendata.s3.amazonaws.com/PMC13737168.1/PMC13737168.1.pdf)
in `data/micro-issue.pdf`. We used Python 3.13, NumPy 2.5.5, SciPy 1.18.1 and
MuPDF 1.28.2. PDF coordinates depend on the particular file and the program that
prints them.

````sh
awk '/^```python$/ {inside=1; next} /^```$/ {inside=0} inside' five_gaps.md |
  OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -u -
````

## Which torque?

Take $z$ up the suspension wire, $x$ along the balance and $y$ toward the wheel.
The test wafer is centered at $(L,0,0)$. A point $(u,v)$ in the face of a spoke
has coordinates

$$
x_s=X-u\cos\theta+v\sin\theta,\qquad
z_s=u\sin\theta+v\cos\theta .
$$

The front of the wheel is at $y_s=g+T_t/2$, where $g$ is the surface gap and
$T_t$ the detector thickness. For a pair of volume elements use
$\boldsymbol r=(x_s-x,y_s-y,z_s-z)$. For a pull of magnitude $r^{-p}$ the torque
per common coefficient at angle $\theta$ is

$$
B(\theta)=\int_{\mathrm{test}}\int_{\mathrm{source}}
     \frac{x r_y-y r_x}{r^{p+1}}\,dV_s\,dV_t .
$$

For a single symmetric spoke $B$ is even. The sixteen rotated copies add in
phase at the sixteenth harmonic. The cosine coefficient is

$$
K(g)=\frac{32}{\pi}\int_0^\pi B(\theta)\cos(16\theta)\,d\theta .
$$

This formula uses the nominal centered apparatus. Table 1, Supplementary Figure
1 and Supplementary Note 2 give the inputs in millimeters. Include the test
wafer with its first straight support, the source wafer and a straight spoke
running back to the hub. Omit the more distant braces, central parts, opposite
wafer, individual machining differences, small eccentricity, vertical offset and
tilt. A perfectly round centered hub alone gives zero in this mode.

```python
import numpy as np
from numpy.polynomial.legendre import leggauss
from functools import lru_cache
from scipy.stats import chi2

# mm, s, atto N m
gref = 6.67430e-11
rho = 2313.5
L = 23.694
X = 41.726
R0 = 18.000
Dx, Tt, Dz = 2.598, 0.4871, 2.597
Sx, St, Sz = 2.5883, 0.4985, 2.5878
gap = np.array([0.654, 0.854, 1.054, 1.354, 1.554])
data = np.array([11.16, 9.80, 7.47, 6.16, 4.94])
sigma = np.array([1.07, 1.06, 1.19, 1.11, 1.17]) / 2


@lru_cache(None)
def grid(a, b, n):
    z, w = leggauss(n)
    return 0.5 * (a + b + (b - a) * z), w * (b - a) / 2


def plate(x0, length, width, shift=0, thick=Tt, angle=0):
    return x0, length, width, shift, thick, angle


def detector(p, n=6, ny=3):
    x0, l, w, z0, h, a = p
    nodes, weights = zip(
        grid(-l / 2, l / 2, n), grid(-h / 2, h / 2, ny), grid(-w / 2, w / 2, n)
    )
    x, y, z = [v.ravel() for v in np.meshgrid(*nodes, indexing="ij")]
    dvol = np.prod(np.meshgrid(*weights, indexing="ij"), axis=0).ravel()
    return (
        x0 + x * np.cos(a) - z * np.sin(a),
        y,
        z0 + x * np.sin(a) + z * np.cos(a),
        dvol,
    )


test = plate(L, Dx, Dz)
tail = plate(L - Dx / 2 - 5.003 / 2, 5.003, 0.189)
source = (R0 - Sx / 2, R0 + Sx / 2, Sz)
arm = (4.994, R0 - Sx / 2, 0.499)
```

## Two ways to integrate

For the inverse square, integrate first along each source coordinate using
$\boldsymbol r/r^3=-\nabla_s(1/r)$. Each answer is a difference between two face
integrals. The mixed derivative of `rectangle` in its first two arguments is
$1/r$. The remaining integrations use Gauss–Legendre quadrature.

For this **absolute check only** multiply the result in fifth powers of
millimeters by $10^3 G\rho^2$ to get attonewton meters. The length factor is
$10^{-15}$ in SI and the torque unit is $10^{-18}$ newton meters. We use the
paper's density and reference $G$. The shape test below doesn't use either.

```python
def rectangle(u, v, d):
    # Integral of 1/sqrt(u^2 + v^2 + d^2) over a signed rectangle from 0,0.
    t = d * d
    r = np.sqrt(u * u + v * v + t)
    return (
        u * np.arcsinh(v / np.sqrt(u * u + t))
        + v * np.arcsinh(u / np.sqrt(v * v + t))
        - d * np.arctan((u * v) / (d * r))
    )


def field(u, v, d):
    def face(x):
        return (rectangle(u[1], v[1], x) - rectangle(u[0], v[1], x)) - (
            rectangle(u[1], v[0], x) - rectangle(u[0], v[0], x)
        )

    return face(d[0]) - face(d[1])


def torque(
    theta, s, target=test, rot=source, n=6, ny=3, x0=X, z0=0.0, yshift=0.0, full=True
):
    x, y, z, w = detector(target, n, ny)
    c = np.cos(theta)[:, None]
    t = np.sin(theta)[:, None]
    a = (x0 - x) * c + (z - z0) * t
    b = (x - x0) * t + (z - z0) * c
    lower = s + Tt / 2 - y + np.asarray(yshift).reshape(-1, 1)
    da = (rot[0] - a, rot[1] - a)
    db = (-rot[2] / 2 - b, rot[2] / 2 - b)
    dy = (lower, lower + St)
    T = x * field(da, db, dy)
    if full:
        T -= y * (-c * field(db, dy, da) + t * field(da, dy, db))
    return (T @ w) * gref * rho**2 * 1000


def modes(s, j=16, N=16, q=24, **kw):
    stops = [0, 0.1, 0.25, 0.5, 1.0, 2.0, np.pi]
    t, w = map(np.concatenate, zip(*[grid(a, b, q) for a, b in zip(stops, stops[1:])]))
    return (
        2
        * N
        / np.pi
        * ((np.cos(np.multiply.outer(np.atleast_1d(j), t)) * w) @ torque(t, s, **kw))
    )


checks = []
for target in (test, tail):
    for src in (source, arm):
        checks.append(
            np.concatenate(
                [modes(s, target=target, rot=src, n=9, ny=5, q=42) for s in gap]
            )
        )
print("pairs", np.round(checks, 6))
print("face sum", np.sum(checks, axis=0))
```

At the smallest gap the four terms are 10.2420, 0.4903, 0.1862 and 0.0015. The
two terms involving the rotating spoke contribute 0.492 in total. The authors'
full geometry gives 0.53 for the spoke and $11.17\pm0.26$ for the total. Our
10.92 is 0.25 lower. We haven't explained the difference and do not adjust any
dimensions to make it go away. Putting all the silicon in the wafers at their
centers, with no supports, would give 27.17.

For general powers use the gamma integral

$$
r^{-(p+1)}
=\frac{2}{\Gamma((p+1)/2)}
\int_0^\infty q^{p+1}e^{-q^2r^2}\,d\log q,\qquad p>-1 .
$$

The three spatial factors separate. `scalar` integrates a Gaussian and `linear`
its first moment. We also check two alternatives at $p=2$ by multiplying the
integrand by a function of $q$.

- For the two projections the radial vector factor is $1/[r(r^2+h^2)]$. Multiply
  by $F(qh)/(qh)$, where $F(x)=e^{-x^2}\int_0^x e^{t^2}\,dt$. To see this,
  represent $1/r$ and $1/(r^2+h^2)$ by gamma integrals with powers $1/2$ and
  $1$. Group terms with the same sum $q^2$ of the two integration variables.
- For a potential $-e^{-r/\lambda}/r$, multiply by $\exp[-1/(4\lambda^2 q^2)]$.
  This gives the force factor $(1+r/\lambda)e^{-r/\lambda}/r^3$. Here it
  replaces the entire interaction. The paper also considers an **addition** to
  the inverse square. The strength tests for those two questions differ.

```python
from scipy.special import erf, gamma


def spectral(
    gaps,
    orders=(16, 32),
    targets=(test, tail),
    rotors=(source, arm),
    n=8,
    nt=24,
    nk=18,
    ntop=12,
    offset=0,
):
    # Integrate q in d log q, with gaps and lengths in mm.
    stops = np.log([0.005, 0.06, 0.16, 0.6, 2, 6, ntop])
    u, d = map(np.concatenate, zip(*[grid(a, b, nk) for a, b in zip(stops, stops[1:])]))
    q = np.exp(u)

    def scalar(x1, x2):
        return np.sqrt(np.pi) / (2 * Q) * (erf(Q * x2) - erf(Q * x1))

    def linear(x1, x2):
        return (np.exp(-((Q * x1) ** 2)) - np.exp(-((Q * x2) ** 2))) / (2 * Q**2)

    Q = q[:, None, None]
    y, dy = grid(-Tt / 2, Tt / 2, 16)
    ga = gaps[None, :, None] + Tt / 2 - y
    normal = linear(ga, ga + St) @ dy
    transverse = scalar(ga, ga + St) @ (dy * y)
    stops = [0, 0.05, 0.125, 0.25, 0.5, 1.0, 2.0, np.pi]
    t, dth = map(
        np.concatenate, zip(*[grid(a, b, nt) for a, b in zip(stops, stops[1:])])
    )
    c = np.cos(t)[:, None]
    s = np.sin(t)[:, None]
    A = 2 * 16 / np.pi * np.cos(np.multiply.outer(orders, t)) * dth
    right = np.zeros((len(q), len(orders), len(gaps)))
    for target in targets:
        x, _, z, w = detector(target, n, 1)
        w = w / Tt
        u = (X + offset - x) * c + z * s
        v = (x - X - offset) * s + z * c
        for a, b, h in rotors:
            du1, du2 = a - u, b - u
            dv1, dv2 = -h / 2 - v, h / 2 - v
            mx = scalar(du1, du2)
            mz = scalar(dv1, dv2)
            nx = linear(du1, du2)
            nz = linear(dv1, dv2)
            f = ((mx * mz) @ (x * w)) @ A.T
            g = ((-c * nx * mz + s * mx * nz) @ w) @ A.T
            right += (
                f[:, :, None] * normal[:, None, :]
                - g[:, :, None] * transverse[:, None, :]
            )
    return q, 2 * d[:, None, None] * right


def kernel(spec, p=2, lam=None):
    q, wt = spec
    k = q ** (p + 1) / gamma((p + 1) / 2)
    if lam is not None:
        assert p == 2
        k *= np.exp(-0.25 / (lam * q) ** 2)
    return np.einsum("q,qjg->jg", k, wt)


from scipy.special import dawsn


def projection(spec, h):
    q, wt = spec
    return kernel((q, wt * (dawsn(q * h) / (q * h))[:, None, None]))[0]
```

## Removing the strength

Call the five positive predicted signals $z_i$, their common multiplier $a$, the
readings $d_i$ and the standard errors $\sigma_i$. For a tolerance $k$ each
reading gives an interval $[(d_i-k\sigma_i)/z_i,(d_i+k\sigma_i)/z_i]$ for $a$.
Every lower end must be below every upper end. Thus the least possible tolerance
is

$$
k_*=\max_{i,j}
\frac{d_i z_j-d_j z_i}{\sigma_i z_j+\sigma_j z_i}.
$$

This is exact even though the numerical integrations are approximate. It makes
the effect of the uncertain first point explicit. For the inverse cube the
limiting pair is $i=4,j=1$. The 2.576 band requires $z_4/z_1\ge 0.37728$. The
nominal answer is 0.34071. Common gap offsets of $\pm0.020$ mm give 0.33831 and
0.34303. Opposite offsets chosen to favor the proposal give 0.36275 at the same
size.

```python
from scipy.optimize import brentq, minimize_scalar
from scipy.stats import norm


def qual(shape):
    z = shape / shape[0]
    # Smallest largest absolute standardized residual at a common scale.
    g = (data[:, None] * z - data * z[:, None]) / (
        sigma[:, None] * z + sigma * z[:, None]
    )
    a, b = np.unravel_index(np.argmax(g), g.shape)
    return g[a, b], a + 1, b + 1


spec = spectral(gap, n=10, nt=36, nk=23)
T = lambda p=2, lam=None: kernel(spec, p, lam)[0]


def pointmass(s, order=16, n=65):
    stops = [0, 0.05, 0.125, 0.25, 0.5, 1.0, 2.0, np.pi]
    t, dth = map(
        np.concatenate, zip(*[grid(a, b, n) for a, b in zip(stops, stops[1:])])
    )
    d = s + (St + Tt) / 2
    dsq = (X - L - R0) ** 2 + 4 * (X - L) * R0 * np.sin(t / 2) ** 2 + d**2
    return (
        (2 * 16 / np.pi)
        * np.sum(d * dth * np.cos(order * t) / dsq**1.5)
        * L
        * Tt
        * St
        * Dx
        * Dz
        * Sx
        * Sz
    )


zstar = norm.isf(0.05 / 10)
print("simultaneous band", zstar)
K = 1000 * gref * rho**2
print("reference", T() * K)
print("point sources", np.array([pointmass(s) for s in gap]) * K)
np.testing.assert_allclose(np.sum(checks, axis=0), T() * K, atol=3e-5, rtol=0)
for p in (1, 2, 3, 4):
    z = T(p)
    print("power", p, data[0] * z / z[0], qual(z))
for h in (0.1, 0.5, 1, 2, 4):
    print("projection", h, qual(projection(spec, h)))
for l in (0.5, 1, 2):
    print("screened", l, qual(T(lam=l)))
lo, hi = [brentq(lambda p: qual(T(p))[0] - zstar, a, b) for a, b in ((0, 2), (2, 4))]
print("power crossings", lo, hi)
print(
    "projection crossing", brentq(lambda h: qual(projection(spec, h))[0] - zstar, 1, 4)
)
threshold = (data[3] - zstar * sigma[3]) / (data[0] + zstar * sigma[0])
print("minimum ratio", threshold)


def cube(delta, dx=0, common=0):
    local = spectral(
        np.array([gap[0] + delta + common, gap[3] - delta + common]),
        orders=(16,),
        offset=dx,
    )
    a, b = kernel(local, 3)[0]
    return b / a


print("motion of support", [cube(0.02, dx) for dx in (-0.05, 0, 0.05)])
print("opposite gap errors", brentq(lambda d: cube(d) - threshold, 0, 0.1))
print("frequency check", (11.41 - 11.16) / np.hypot(0.46, 0.27))
print("common errors", [cube(0, common=dx) for dx in (-0.02, 0.02)])
```

The two inverse-square integrals agree to better than 0.00003 attonewton meters
at all five gaps. This checks integration of the same idealized shapes. The
diagnostic $k_*$ crosses 2.576 at powers about 0.43 and 2.73, and for the
projections near $h=2.07$ mm. A purely screened potential with $\lambda=0.5$ mm
gives $k_*=5.88$. The second drive frequency differs from the first by 0.47
combined statistical errors at the nearest gap.

## Checking the scatter

Figure 3b gives the forty-six individual estimates of $G$ with statistical
uncertainties. Read their centers and upper and lower caps from the PDF. The
vertical plot extends from 1 to 14 in units of
$10^{-11}\,\mathrm{m^3\,kg^{-1}\,s^{-2}}$. The conversion back to torque uses
the same nominal geometry factor the authors used to draw $G$.

```python
from pathlib import Path
import subprocess, hashlib, re

pdf = Path("data/micro-issue.pdf")
assert (
    hashlib.sha256(pdf.read_bytes()).hexdigest()
    == "4fff79489235248bd29ffa983d18c843b8416bd08a3a6abaeb5f13a4615d8487"
)
f = subprocess.check_output(["mutool", "show", str(pdf), "pages/5/Contents"]).decode()


def shifts(text):
    return np.array(
        [
            line.split()[4:6]
            for line in text.splitlines()
            if line.startswith("1 0 0 1 ") and line.endswith(" cm")
        ],
        float,
    )


centers = shifts(f[f.index("1 0 0 1 92.413002014") : f.index("1 0 0 1 91.15599823")])[
    ::2, 1
]
j = f.index("1 0 0 1 91.15599823")
caps = np.cumsum(shifts(f[j : f.index("\nQ\n", j)]), axis=0)[::2]
assert caps.shape == (92, 2)
top, bottom = caps[::2, 1], caps[1::2, 1]
print("check", np.max(abs(centers - 0.5 * (top + bottom))))
scale = 13 / (658.073 - 601.570)
Gvals = 1 + (centers - 601.570) * scale
errs = (top - bottom) / 2 * scale


def combine(v, e):
    w = 1 / e**2
    y = np.average(v, weights=w)
    return y, 1 / np.sqrt(w.sum()), np.sum(w * (v - y) ** 2)


print("46", combine(Gvals, errs))
print("err", np.quantile(errs, [0, 0.25, 0.5, 0.75, 1]))
print("torque", combine(Gvals * 11.17 / 6.6743, errs * 11.17 / 6.6743))
print("tail probability", chi2.sf(combine(Gvals, errs)[2], 45))
print("sigmas", Gvals.std(ddof=1), errs.mean())
```

The plotted data give $6.657\pm0.166$ in these units. With independent Gaussian
errors the scatter about the weighted mean gives $\chi^2=54.78$ for 45 degrees
of freedom, an upper tail of 0.15. Rounding the printed conversion factor and
reading the vector figure limit the precision. These are the same runs that
supplied the first point.

## Averaging the lengths of arrows

The supplement's Equations 14–19 describe the order of operations. For an
illustrative run take the two components to be $a+\epsilon_1$ and $\epsilon_2$,
with independent centered Gaussian errors of spread $s$. The expected length
exceeds $a$ for $s>0$ by convexity. Integrating the two-dimensional Gaussian in
polar coordinates gives the mean

$$
s\sqrt{\frac{\pi}{2}}e^{-t}
\big[(1+2t)I_0(t)+2t I_1(t)\big],\qquad t=\frac{a^2}{4s^2},
$$

where $I_j$ are modified Bessel functions. Use each recovered run error as a
trial $s$. Weight the means by $1/s^2$. Reuse that distribution at the other
four gaps and keep the quoted errors on the final measurements fixed.
Numerically minimize the largest standardized residual over a common strength.
This time the relation to that strength is nonlinear.

```python
from scipy.special import i0e, i1e


def expected(z, sig):
    z, sig = np.atleast_1d(z), np.atleast_1d(sig)
    t = (z[:, None] / (2 * sig)) ** 2
    e = sig * np.sqrt(np.pi / 2) * ((1 + 2 * t) * i0e(t) + 2 * t * i1e(t))
    return np.average(e, axis=1, weights=sig**-2)


sdev = errs * (11.17 / 6.6743)
zstar = norm.isf(0.05 / 10)


def miss(pred):
    return np.max(abs(data - pred) / sigma)


def best(z, noise=0):
    z = z / z[0]
    meas = lambda a: expected(a * z, sdev * noise) if noise > 0 else a * z
    f = minimize_scalar(
        lambda a: miss(meas(a)),
        bounds=(0, 20),
        method="bounded",
        options={"xatol": 1.0e-10},
    )
    return f.fun, f.x, meas(f.x)


print("statistical scale", np.quantile(sdev, [0, 0.25, 0.5, 0.75, 1]))
print("amplitude means", expected(T() * K, sdev))
for noise in (0, 1, 1.2):
    for name, z in [
        ("inverse", T(1)),
        ("square", T()),
        ("cube", T(3)),
        ("four", T(4)),
        ("screened", T(lam=0.5)),
        ("projection", projection(spec, 4)),
    ]:
        print(name, noise, best(z, noise)[0])
print("critical noise ratio", brentq(lambda w: best(T(3), w)[0] - zstar, 0.1, 1.5))
```

The median reconstructed error per segment is 2.01 attonewton meters. For the
inverse square with the external strength fixed, the five means move from
$(10.92,8.85,7.19,5.28,4.31)$ to $(11.08,9.05,7.44,5.63,4.75)$. The 1.06 noise
multiplier is a sensitivity threshold for the inverse cube with strength free.

Actual component errors could be unequal, correlated or estimated with noise.
Run counts and the distribution of errors at the other gaps could differ. These
trials neither recover the signed data nor supply a new confidence limit on the
physical force.
