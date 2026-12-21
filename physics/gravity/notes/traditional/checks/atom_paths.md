# Checking the atom paths

> **[Traditional physics and experiments](../README.md)** · The phase
> calculation assumes atom optics and a gravitational response.

[The comparison](../paths/joining_paths.md) ·
[Single steps](../paths/path_calculation.md) ·
[Held atoms](../paths/held_atoms.md)

Use NumPy 2.5.5 and SciPy 1.18.1 on Python 3.13. Save the six inputs in `data/`
using the filenames in the first column.

| File                            | Source                                                                                                      | SHA-256                                                            |
| ------------------------------- | ----------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------ |
| `Fig2.tab`                      | [Overstreet et al., Harvard Dataverse](https://dataverse.harvard.edu/api/access/datafile/5257879)           | `f8b3145d6834ed94330853a70a6f6e377828f5aab0487e11a09e7acb50dc6cb4` |
| `abmassNSF.pdf`                 | [Science via NSF](https://par.nsf.gov/servlets/purl/10340035N)                                              | `e68803ec93a4e43dc64f86c164c4c3f918fef1c9531c29072673b75f48825170` |
| `panda-Data_Fig_3b.csv`         | [Panda et al., Zenodo](https://zenodo.org/api/records/10995225/files/Data%20Fig%203b.csv/content)           | `ae415c34d4aa352736541f63c37e28436974a74e7da1fecf8fc4ca475a99f8d1` |
| `panda-Data_Fig_3a.csv`         | [Panda et al., Zenodo](https://zenodo.org/api/records/10995225/files/Data%20Fig%203a.csv/content)           | `ff33e8cc3f89ef86611345f65b1bd34280331adfb45bf1f69b1d7a80d032ec9f` |
| `panda-Data_Extended_Fig_1.csv` | [Panda et al., Zenodo](https://zenodo.org/api/records/10995225/files/Data%20Extended%20Fig%201.csv/content) | `a28c10a8e560a3b4f455228c1928e162a5123f1e98d2a557d1d4c87b9b517ba9` |
| `panda-Data_Fig_3d.csv`         | [Panda et al., Zenodo](https://zenodo.org/api/records/10995225/files/Data%20Fig%203d.csv/content)           | `32e7e645dff173253344d95c0ef1d1a56cfcf91339d926d099c0422811190d03` |

Run all the Python blocks from this file in order in the directory containing
`data/`.

````sh
awk '/^```python$/ {inside=1; next} /^```$/ {inside=0} inside' atom_paths.md |
  OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -u -
````

Run the
[algebra checks](https://github.com/mkanat/axioms/blob/main/physics/gravity/notes/checks/JoiningPaths.lean)
from the repository root.

```sh
cd space/lean/ReasonSpace
lake env lean ../../../physics/gravity/notes/checks/JoiningPaths.lean
```

## Test zero in the measured rows

The two narrow columns already include the factor of thirteen. Each row contains
three measurements made in separate shots. We first propagate their errors as
independent. The last comparison bounds the error in a row by adding the three
standard deviations with their absolute weights.

```python
from pathlib import Path
import numpy as np
from scipy.stats import chi2

raw = np.loadtxt("data/Fig2.tab", skiprows=1)
coords, group = np.unique(raw[:, 0], return_inverse=True)


def combine(values, errors):
    w = 1 / errors**2
    return np.sum(values * w, axis=0) / np.sum(w, axis=0), np.sum(w, axis=0) ** -0.5


def by_height(y, e):
    pairs = [combine(y[group == i], e[group == i]) for i in range(len(coords))]
    return np.array([v[0] for v in pairs]), np.array([v[1] for v in pairs])


Y, E = raw[:, 2::2], raw[:, 3::2]
bar, eb = by_height(Y, E)


from scipy.stats import norm

d = Y[:, 0] - Y[:, 1:].mean(axis=1)
de = np.linalg.norm(E * [1.0, 0.5, 0.5], axis=1)
dif, dd = by_height(d, de)
print(
    "per height mrad",
    np.column_stack((coords * 1000, dif * 1000, dd * 1000, dif / dd)).round(3),
)
for n, r, sig in [("six", dif, dd), ("nine", d, de)]:
    q = sum((r / sig) ** 2)
    print(n, q, chi2.sf(q, len(r)))
for i in range(len(raw)):
    sel = np.arange(len(raw)) != i
    q = sum((d[sel] / de[sel]) ** 2)
    print("omit run", i + 1, round(q, 2), chi2.sf(q, 8))
for j in range(len(coords)):
    q = sum((dif / dd) ** 2) - (dif[j] / dd[j]) ** 2
    print("omit height", j, round(q, 3), chi2.sf(q, len(coords) - 1))
for i in range(4, 6):
    cut = group == i
    for y, e in ((Y, E), (d[:, None], de[:, None])):
        q = np.sum(((y[cut] - combine(y[cut], e[cut])[0]) / e[cut]) ** 2, axis=0)
        print("repeats", i, q, chi2.sf(q, cut.sum() - 1))
worst = np.max(np.abs(d) / (E @ [1, 0.5, 0.5]))
print("any Gaussian correlation, 9", worst, min(1, 18 * norm.sf(worst)))
print("diag residuals", (d / de).round(4))
```

## Reconstruct the trajectories and subdivide them

Compare the mean slope over a short gap with the derivative, then check both
ways of subdividing the wide gap. The numbers for the middle path and the
thirteen adjoining pairs are predictions.

```python
from numpy.polynomial.legendre import leggauss

Gtest = 6.6743e-11
hRb = 4.59135925890e-9 / (2 * np.pi)


def annulus(z, deriv=False, ri=0.068, ro=0.078, H=0.03):
    def d(r):
        def F(x):
            if deriv:
                return 2 * np.hypot(x, r)
            return x * np.hypot(x, r) + r * r * np.arcsinh(x / r)

        return F(z + H / 2) - F(z - H / 2)

    return -(d(ro) - d(ri)) / (H * (ro * ro - ri * ri))


def path_setup(apex=0.14, T=0.82, g=9.80, sep=0.25, n=64, heights=coords):
    r, w = leggauss(n)
    t = np.r_[r - 1, r + 1] * T / 2
    w = np.tile(w * T / 2, 2)
    B = 0.24 + t * sep / (26 * T)
    dz = sep * (1 - abs(t) / T)
    u = heights[:, None] - g * (t - apex) ** 2 / 2 + (sep / T) * np.minimum(t, 0)
    return u, dz, B, w


def broad_model(extra=False, **cfg):
    u, dz, B, w = path_setup(**cfg)
    l = u - dz

    def v(z, deriv=False):
        return annulus(z, deriv) - annulus(z - B, deriv)

    def pair(a, b):
        return (v(a) - v(b)) @ w

    f = Gtest * 1.25 / hRb
    h = dz / 26
    wide = pair(u, l)
    narrow = 13 * np.array([pair(z + h, z - h) for z in (u, l)])
    if extra:
        slope = np.array([v(z, True) @ (dz * w) for z in (u, l)])
        paths = [u - i * dz / 13 for i in range(14)]
        tiles = np.array([pair(a, b) for a, b in zip(paths, paths[1:])])
        assert np.max(abs(f * (tiles.sum(0) - wide))) < 1e-11
        return f * (slope - narrow), f * tiles
    return f * np.vstack([wide, narrow]).T


print("quadrature", np.max(abs(broad_model(n=128) - broad_model())))
err, tiles = broad_model(extra=True)
print("slope corrections", err.T.round(6))
print("tiles for +43 mm, mrad", (1000 * tiles[:, 4]).round(3), 1000 * tiles[:, 4].sum())
print("vary apex")
for apex in [0.1, 0.14, 0.18]:
    print(apex, (broad_model(apex=apex) @ [1, -0.5, -0.5]).round(5))


def halves(**cfg):
    u, dz, B, w = path_setup(**cfg)
    scale = Gtest * 1.25 / hRb

    def v(z, deriv=False):
        return annulus(z, deriv) - annulus(z - B, deriv)

    top, center, bottom = [u - x * dz for x in (0, 0.5, 1)]
    first, second, total = [
        scale * ((v(r) - v(s)) @ w)
        for r, s in [(top, center), (center, bottom), (top, bottom)]
    ]
    assert np.max(abs(first + second - total)) < 1e-12
    D = np.array([scale * (v(z, True) @ (dz * w)) for z in (top, center, bottom)])
    endpoint = (D[0] + D[2]) / 2
    closure = (D[0] - 2 * D[1] + D[2]) / 4
    return 1000 * np.stack([first, second, total, endpoint, closure], axis=1)


print("half paths, mrad", halves().round(2))
for apex in (0.10, 0.14, 0.18):
    print("apex and closure", apex, halves(apex=apex)[-2:, 4])
```

## Read the plotted predictions

Use the vector paths on page 2 of the specified PDF. The five fills select the
wide device, the two narrow devices, the midpoint prediction and the remainder.
The narrow-axis labels in Figure 2B have yet to be multiplied by thirteen. We
use the outermost vertical crossings of each colored band, including its drawn
border. Taking the median over 21 cuts within 2 mm of each height reduces the
effect of the small holes around the data markers. This procedure estimates the
printed predictions and their widths. It doesn't alter the data file.

```python
import re, zlib

blob = Path("data/abmassNSF.pdf").read_bytes()
pos = re.search(rb"\b2 0 obj\b[\s\S]*?stream[\r\n]+", blob)
data = zlib.decompress(blob[pos.end() :]).decode("latin1")


def edges(rgb):
    result = []
    for ox, oy, chunk in re.findall(
        r"1 0 0 1 (\S+) (\S+) cm\n" + re.escape(rgb) + r"  scn\n([^Q]+)\nQ", data
    ):
        o = np.array([float(ox), float(oy)])
        starts = []
        for line in chunk.splitlines():
            if line[-1:] not in ["m", "l", "c", "f"]:
                continue
            if line.endswith("m") or line.endswith("f"):
                if len(starts) > 1:
                    result.append(np.vstack([starts, starts[0]]))
                starts = []
                if line.endswith("f"):
                    continue
            if line.endswith("c"):
                b, c, d = np.array(line.split()[:-1], float).reshape(3, 2) + o
                a = starts[-1]
                for t in np.linspace(0.1, 1, 10):
                    starts.append(
                        a * (1 - t) ** 3
                        + 3 * b * (1 - t) ** 2 * t
                        + 3 * c * t * t * (1 - t)
                        + d * t**3
                    )
            else:
                starts.append(np.array(line.split()[:2], float) + o)
    return result


def intercepts(paths, x):
    edges = np.vstack([np.column_stack([p[1:], p[:-1]]) for p in paths])
    u, h, v, j = edges.T
    yes = (u - x) * (v - x) < 0
    return np.sort(h[yes] + (j[yes] - h[yes]) * (x - u[yes]) / (v[yes] - u[yes]))


curves = [
    edges(c)
    for c in [
        "0.984 0.8 0.8",
        "0.808 0.796 0.902",
        "0.698 0.698 0.82",
        "0.8 0.8 0.796",
        "0.839 0.839 0.839",
    ]
]


def section(x, j):
    xzero = [346.586, 346.694, 346.694, 346.586, 346.694][j]
    yzero = [335.367, 211.208, 211.208, 335.367, 113.536][j]
    scale = [271.30, 33.195 / 0.26, 33.195 / 0.26, 271.3, 271.3][j]
    v = intercepts(curves[j], xzero + 390.20 * x)
    if len(v) == 0:
        return np.array([np.nan, np.nan])
    return np.array(
        [(0.5 * (v[0] + v[-1]) - yzero) / scale, (v[-1] - v[0]) / (2 * scale)]
    )


def target(h):
    return np.array([[section(x, j) for j in range(5)] for x in h]).transpose((2, 0, 1))


def smooth_target(h):
    return np.nanmedian(
        [target(h + dx) for dx in np.arange(-0.002, 0.0021, 0.0002)], axis=0
    )
```

## Compare the measurements and transfer the scale

For the Student intervals the variance comes only from the deviations of the
repeat remainders around their own means, with three degrees of freedom. For the
three held-out wide readings we add the rank-one covariance from their shared
scale estimate to the measurement and position variances.

```python
from scipy.stats import t as student, f as fisher

a, w = smooth_target(coords)
a0 = a[:, :3]
e0 = w[:, :3]
for name, pred in [("published", a0), ("reconstruction", broad_model())]:
    print(name, pred.round(4))
    print("measured errors alone", np.sum(((bar - pred) / eb) ** 2, 0))
    print("independent plot widths", np.sum((bar - pred) ** 2 / (eb**2 + e0**2), 0))
    print(
        "correlated plot widths",
        [
            r @ np.linalg.solve(np.diag(s * s) + np.outer(v, v), r)
            for r, s, v in zip((bar - pred).T, eb.T, e0.T)
        ],
    )
print("repeats wide", sum(((Y[:, 0] - bar[group, 0]) / E[:, 0]) ** 2))
print("published width", e0.round(4))
rw = sum(((d - dif[group]) / de) ** 2)
rb = sum((dif / dd) ** 2)
print("scatter", rw, "F", rb / 6 / (rw / 3), fisher.sf(rb / 6 / (rw / 3), 6, 3))


def examine(pred):
    dot = lambda a, b: (a / dd) @ (b / dd)
    est = dot(pred, dif) / dot(pred, pred)
    err = dot(pred, pred) ** -0.5
    qhat = dot(dif - est * pred, dif - est * pred)
    qraw = dot(dif - pred, dif - pred)
    extra = np.sqrt(rw / 3)
    print("shape", pred.round(4))
    print("scale, error, Qhat and Q1", est, err, qhat, qraw)
    print(
        "student",
        extra * err,
        est / (err * extra),
        2 * student.sf(abs(est) / (err * extra), 3),
    )
    print("unity 95% CI", est + np.array([-1, 1]) * student.ppf(0.975, 3) * extra * err)


for pred in (a[:, 4], a[:, 0] - a[:, 1:3].mean(1), broad_model() @ [1, -0.5, -0.5]):
    examine(pred)


def offset_test(pred):
    X = np.column_stack([np.ones(len(coords)), pred]) / dd[:, None]
    cov = np.linalg.inv(X.T @ X)
    z = cov @ X.T @ (dif / dd)
    se = np.sqrt(np.diag(cov) * rw / 3)
    print("offset and scale", z, se, 2 * student.sf(abs(z[1]) / se[1], 3))


offset_test(a[:, 4])
offset_test(broad_model() @ [1, -0.5, -0.5])
for j in range(3):
    q1 = sum((Y[:, j] - a0[group, j]) ** 2 / (E[:, j] ** 2 + e0[group, j] ** 2))
    print("all runs, diagonal", j, q1, chi2.sf(q1, len(Y)))
print("scatter among all channels", np.sum(((Y - bar[group]) / E) ** 2))
print("noise inflation", np.sqrt(rw / 3))


def scale_fit(obs, nom, C):
    p = np.linalg.solve(C, nom)
    est, err = p @ obs / (p @ nom), 1 / np.sqrt(p @ nom)
    r = obs - nom * est
    return est, err, r @ np.linalg.solve(C, r)


for label, f in [("published", a[:, 0]), ("rough", broad_model()[:, 0])]:
    y1 = bar[:, 0]
    e1 = eb[:, 0]
    m = e0[:, 0]
    for kind, C in [
        ("stat", np.diag(e1**2)),
        ("diagonal", np.diag(e1**2 + m**2)),
        ("shared", np.diag(e1**2) + np.outer(m, m)),
    ]:
        est, err, q = scale_fit(y1, f, C)
        expected = 35.2 * est
        expected_error = np.hypot(est, 35.2 * err)
        print(
            label,
            kind,
            est,
            err,
            q,
            expected,
            expected_error,
            (33.3 - expected) / np.hypot(6.2, expected_error),
        )

    def predict_mask(i):
        j = np.logical_not(i)
        est, err, q = scale_fit(y1[i], f[i], np.diag(e1[i] ** 2 + m[i] ** 2))
        C = np.diag(e1[j] ** 2 + (est * m[j]) ** 2) + np.outer(f[j], f[j]) * err**2
        d = y1[j] - est * f[j]
        return [
            est,
            err,
            q,
            d @ np.linalg.solve(C, d),
            35.2 * est,
            np.hypot(est, 35.2 * err),
        ]

    print("far only", predict_mask(coords < -0.10))
```

## Check the held atoms

The histogram check uses order statistics. At a bin edge $b$ the reading $y_i$
lies to its left after standardization if the subtracted center exceeds
$y_i-b\,\delta y_i$. Sorting these numbers gives an interval of possible centers
for each cumulative count. Intersect the intervals across all bin edges.

```python
prefix = "data/panda-Data_"


def datafile(part, skip=1, use=None):
    return np.loadtxt(prefix + part + ".csv", delimiter=",", skiprows=skip, usecols=use)


y, dy = datafile("Fig_3a").T


def fitdata(vals, unc):
    w = unc**-2
    mu = (w @ vals) / w.sum()
    Q = sum(((vals - mu) / unc) ** 2)
    dof = len(vals) - 1
    sig = 1 / np.sqrt(w.sum())
    return np.array(
        [len(vals), mu, sig, Q / dof, sig * np.sqrt(Q / dof), chi2.sf(Q, dof)]
    )


print("raw", fitdata(y, dy))
print("range", y.min(), y.max(), dy.min(), dy.max())
z, a, da = np.array(
    [
        [float(m) for m in re.findall(r"[\d.]+", line)]
        for line in Path(prefix + "Fig_3d.csv").read_text().splitlines()
    ]
).T
print("gaps", fitdata(a, da), z, a, da)
cent, nums = datafile("Fig_3b", use=(0, 1)).T
edges = np.r_[cent - 0.19, cent[-1] + 0.19]
print(
    "hist",
    len(y),
    nums.sum(),
    nums - np.histogram((y - fitdata(y, dy)[1]) / dy, edges)[0],
)
pos = datafile("Extended_Fig_1").T
print("xyz", pos.shape, pos.min(1), pos.mean(1), pos.max(1))


# All centers reproducing the histogram with each row in its own error units.
# The count below edge j is the count of y_i-edge_j*dy_i below the center.
sorted_shifts = np.sort(y[None, :] - edges[:, None] * dy, axis=1)
nprev = np.r_[0, nums.cumsum()].astype(int)
lb = max(sorted_shifts[1:][np.arange(len(nums)), nprev[1:] - 1])
ub = min(sorted_shifts[:-1][np.arange(len(nums)), nprev[:-1]])
print("histogram centers", lb, ub)
assert np.array_equal(nums, np.histogram((y - (lb + ub) / 2) / dy, edges)[0])
w = dy**-2
minus = (w @ y - w * y) / (w.sum() - w)
print("omit 1", minus.min(), minus.max())
print("stat + syst", np.hypot(fitdata(y, dy)[4], 2.66))
```

## Compare the two possible field maps

On the axis the integral for a complete annulus also has an elementary
antiderivative, providing a check on the quadrature. We evaluate the effect of
the finite packet spacing at 301 axial positions.

```python
from numpy.polynomial.legendre import leggauss

ri, ro, half, slot = 0.005, 0.0127, 0.0127, 0.00285
rho = 19250


def solid(z):
    def p(x):
        return np.hypot(ro, x) - np.hypot(ri, x)

    return 1e9 * 2 * np.pi * rho * Gtest * (p(z - half) - p(z + half))


def cylinder(z, s=slot, n=48):
    x, w = leggauss(n)
    r = 0.5 * (ro + ri + (ro - ri) * x)
    weight = (2 * np.pi - 2 * np.arcsin(s / r)) * r * w * (ro - ri) / 2
    a = np.asarray(z)[..., None]
    return (
        1e9
        * Gtest
        * rho
        * ((1 / np.hypot(a - half, r) - 1 / np.hypot(a + half, r)) @ weight)
    )


def mass(s):
    def area(r):
        return r**2 * (np.pi - np.arcsin(s / r)) - s * np.sqrt(r * r - s * s)

    return rho * 2 * half * (area(ro) - area(ri))


zgrid = np.linspace(0, 0.04, 301)
print(
    "cylinder check",
    np.max(abs(cylinder(zgrid, s=0) - solid(zgrid))),
    np.max(abs(cylinder(zgrid, n=32) - cylinder(zgrid))),
)
for s in [0, slot]:
    print("slot", s, mass(s), 1e9 * Gtest * mass(s))
    print("g", cylinder(np.array([0.0127, 0.014, 0.015, 0.016, 0.017, 0.018]), s))
xdata, ydata, field = pos
distance = np.hypot(xdata, ydata)
far = (distance > 0.8) & (abs(ydata) > 0.9 * distance)
print(
    "distant",
    far.sum(),
    np.quantile(field[far] * distance[far] ** 3 / ydata[far], [0.05, 0.5, 0.95]),
)
near = (np.abs(xdata) < 0.0005) & (ydata > 0.008) & (ydata < 0.023)
print(
    "near axis",
    near.sum(),
    np.median(np.abs(field[near] - solid(ydata[near]))),
    np.median(np.abs(field[near] - cylinder(ydata[near]))),
)
X, W = leggauss(12)
for gap in z:
    zsample = np.linspace(0.008, 0.021, 301)
    eff = cylinder(zsample[:, None] + X * gap * 0.5e-6) @ W / 2
    print("gap", gap, "max correction", np.max(abs(eff - cylinder(zsample))))
```
