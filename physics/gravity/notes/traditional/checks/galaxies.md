# Repeating the disk tests

> **[Traditional physics and experiments](../README.md)** · The disk tests use
> measured rotations and assumed matter distributions.

[Results](../galaxies/galaxies.md) · [Source record](../verification.md)

Use the machine-readable tables from the
[SPARC site](https://astroweb.cwru.edu/SPARC/) by
[Lelli, McGaugh and Schombert](https://arxiv.org/abs/1606.09251). Save
[Table 1](https://astroweb.cwru.edu/SPARC/SPARC_Lelli2016c.mrt) and
[Table 2](https://astroweb.cwru.edu/SPARC/MassModels_Lelli2016c.mrt) as
`data/SPARC_Lelli2016c.mrt` and `data/MassModels_Lelli2016c.mrt`, preserving
their line endings. Table 1 lists the original rotation-curve references. We
used Python 3.13, NumPy 2.5.5 and SciPy 1.18.1. Download
[the Markdown](https://raw.githubusercontent.com/mkanat/axioms/main/physics/gravity/notes/traditional/checks/galaxies.md)
and run the following in the directory containing `data`.

````sh
awk '/^```python$/ {inside=1; next} /^```$/ {inside=0} inside' galaxies.md |
  OPENBLAS_NUM_THREADS=1 python3 -
````

## Read the tables

Use the published fields in order. Each row of `profile` contains radius,
observed speed, its random error and the three signed component speeds in the
order gas, stellar disk, bulge. Keep inclinations of at least 30 degrees and
quality 1 or 2. This leaves 153 galaxies, 93 of quality 1.

```python
from hashlib import sha256
from pathlib import Path

import numpy as np
from scipy.optimize import linprog


def rows(name, n, digest):
    data = (Path("data") / name).read_bytes()
    assert sha256(data).hexdigest() == digest
    return [s.split() for s in data.decode("ascii").splitlines()[n:]]


catalog = rows(
    "SPARC_Lelli2016c.mrt",
    98,
    "5aa0501f6b0d881fa579030e315e7b5b6ef561a5bd3a07472f9929c7e5728243",
)
profiles = rows(
    "MassModels_Lelli2016c.mrt",
    25,
    "9108994b12cc401b94a1768beca61c53ec354779385c9c9cc571049f3043244c",
)
assert len(catalog) == 175 and len(profiles) == 3391
assert {r[0] for r in profiles} == {r[0] for r in catalog}
assert all(len(r) == 10 for r in profiles)
assert all(len(r) == 19 for r in catalog)
sample = {}
for row in catalog:
    name, inc, quality = row[0], float(row[5]), int(row[17])
    if quality > 2 or inc < 30:
        continue
    profile = np.array([z[2:8] for z in profiles if z[0] == name], dtype=float)
    assert np.all(np.diff(profile[:, 0]) > 0)
    assert np.all(profile[:, 1:3] > 0)
    sample[name] = (quality, inc, profile)

print(
    "Selected", len(sample), "high quality", sum(q == 1 for q, i, p in sample.values())
)
```

## Test combinations of profiles

At the last radius the lower bound on the extra fraction uses each earlier
radius where every included component pulls inward. Retain the strongest bound.
With relative shape allowance $s$, a positive ratio of two contributions to
squared speed can increase by a factor $(1+s)/(1-s)$. We give each speed a range
from $v(1-f)-ke$ to $v(1+f)+ke$ clipped below at zero, with $e$ the listed
error.

For the full curve write $A$ for the matrix of signed squared component speeds
and $b$ for the strengths of those components. The visible contribution at each
measured radius can range from $(A-s|A|)b$ to $(A+s|A|)b$, with elementwise
absolute values. Overlap with the permitted squared speeds gives two linear
inequalities per radius. We add the extra source columns without any shape
allowance on those columns.

Divide each inequality by the observed squared speed and minimize the largest
violation. The tolerance is $10^{-7}$ in these units. The check recomputes the
violation after undoing the column scaling. The last two counts on each line
refer to failures among all 153 and among the 93 high-quality cases. Short lists
of failures are printed too.

```python
def components(p):
    v = p[:, 3:]
    return v * abs(v)


def limits(p, k, extra=0):
    v, e = p[:, 1:3].T
    return np.maximum(0, v * (1 - extra) - k * e), v * (1 + extra) + k * e


def outer_fraction(p, k, extra=0, shape=0):
    m = components(p)
    m = m[:, np.any(m != 0, axis=0)]
    low, high = limits(p, k, extra)
    ok = np.flatnonzero(np.all(m[:-1] > 0, axis=1))
    if not len(ok) or low[-1] <= 0:
        return 0, None
    ratio = np.max(m[-1] / m[ok], axis=1).clip(min=0)
    ratio *= (1 + shape) / (1 - shape)
    fraction = 1 - ratio * (high[ok] / low[-1]) ** 2
    j = fraction.argmax()
    return max(0, fraction[j]), p[ok[j], 0]


ugca = sample["UGCA442"][2]
print(ugca[[2, 7]])
print("Visible coefficients at the outer radius", components(ugca)[-1])
print("Maximum visible speed from the two radii", 41 * 16.75 / 19.65)
for options in [(0,), (3,), (3, 0, 0.1), (3, 0.05, 0.2)]:
    frac = [outer_fraction(p, *options)[0] for _, _, p in sample.values()]
    print(options, outer_fraction(ugca, *options), np.sum(np.array(frac) > 1.0e-7))
print("Fixed visible fraction", (components(ugca)[-1] @ [1, 0.5, 0.7]) / 56.5**2)


def halo_matrix(r, family):
    match family:
        case "visible":
            return np.empty((len(r), 0))
        case "flat":
            return np.ones((len(r), 1))
        case "shells":
            return np.tri(len(r)) / r[:, None]
        case "decreasing":
            return np.minimum((r[:, None] / r[None, :]) ** 3, 1) / r[:, None]
        case _:
            raise ValueError(family)


def bounds(nhalo, fixed):
    if fixed == "standard":
        stars = [(1.0, 1.0), (0.5, 0.5), (0.7, 0.7)]
    elif fixed == "zero":
        stars = [(0.0, 0.0)] * 3
    else:
        stars = [(0.0, None)] * 3
    return stars + [(0, None)] * nhalo


def possible(p, family, k=3, extra=0, shape=0, fixed=None):
    m = components(p)
    slack = shape * abs(m)
    low, high = limits(p, k, extra)
    halo = halo_matrix(p[:, 0], family)
    mat = np.block([[m - slack, halo], [-m - slack, -halo]])
    rhs = np.r_[high**2, -(low**2)]
    unit = np.tile(p[:, 1] ** 2, 2)
    a0 = mat / unit[:, None]
    scale = np.max(abs(a0), axis=0)
    scale[:3] = 1
    assert np.all(scale > 0)
    a = np.column_stack([a0 / scale, -np.ones(len(rhs))])
    fit = linprog(
        [0] * (a.shape[1] - 1) + [1],
        A_ub=a,
        b_ub=rhs / unit,
        bounds=bounds(halo.shape[1], fixed) + [(None, None)],
    )
    assert fit.success
    x = fit.x[:-1] / scale
    gap = np.max((mat @ x - rhs) / unit)
    assert np.isclose(gap, fit.fun, atol=1e-6)
    return gap <= 1e-7


def count(family, k=3, extra=0, shape=0, fixed=None):
    rejected = []
    for name, (q, inc, p) in sample.items():
        if not possible(p, family, k, extra, shape, fixed):
            rejected.append(name)
    high = sum(sample[n][0] == 1 for n in rejected)
    print(
        family,
        k,
        extra,
        shape,
        fixed,
        len(rejected),
        high,
        rejected if len(rejected) <= 5 else "",
    )


for k in [1, 2, 3, 5]:
    count("visible", k)
for shape in [0.1, 0.2]:
    count("visible", 3, 0, shape)
count("visible", 3, 0.05, 0.2)
for kind in ["flat", "shells", "decreasing"]:
    count(kind)
    count(kind, 3, 0.05, 0.2)
for kind in ["shells", "decreasing"]:
    count(kind, fixed="standard")
assert not possible(ugca, "flat")
```

## Independent check with the visible weights held fixed

For fixed weights we can skip the optimizer. Subtract the visible contribution
from the interval for each squared speed and multiply by the radius. The result
is an interval for the spherical strength enclosed.

For nonnegative density, start at zero and take the running maximum of the lower
ends. No nondecreasing solution can have smaller values. Check those values
against the upper ends.

For nonincreasing density also require concavity when plotted against $r^3$.
Join the lower points by straight lines. Whenever the slope increases, remove
the middle point and use the chord. Every allowed concave function must lie at
least as high as that chord. Continue until we get a concave line. The resulting
line has nonnegative slopes and is itself admissible if it clears the upper
bounds from below. Zero visible weights serve as a mathematical check.

```python
def verify_spherical(p, w, k, decreasing):
    # min nonnegative M = r v_h^2
    r, v, err = p[:, :3].T
    q = p[:, 3:]
    bary = q * abs(q) @ w
    lower = r * (np.maximum(0, v - k * err) ** 2 - bary)
    upper = r * ((v + k * err) ** 2 - bary)
    x, y = np.r_[0, r**3], np.r_[0, np.maximum.accumulate(np.maximum(lower, 0))]
    if decreasing:
        knots = []
        for j in range(len(x)):
            while len(knots) >= 2:
                a, b = knots[-2:]
                if (y[b] - y[a]) * (x[j] - x[b]) >= (y[j] - y[b]) * (x[b] - x[a]):
                    break
                knots.pop()
            knots.append(j)
        y = np.interp(x, x[knots], y[knots])
    return np.all(y[1:] <= upper + 1.0e-6)


for fixed, w in (("standard", [1.0, 0.5, 0.7]), ("zero", [0.0, 0.0, 0.0])):
    for kind in ("shells", "decreasing"):
        for k in (0, 1, 3):
            checked = []
            for _, _, p in sample.values():
                result = verify_spherical(p, w, k, kind == "decreasing")
                assert result == possible(p, kind, k, fixed=fixed)
                checked.append(result)
            print("Independent test", fixed, kind, k, len(checked) - sum(checked))
```

## Withhold the outer velocities

For a curve of length $N$, use just the first $\lfloor3N/4\rfloor$ velocity
intervals. Use the measured radii and visible profiles throughout. Also require
nonnegative total squared speeds at all omitted radii. Minimize and maximize the
last squared speed under those constraints. The printed counts are the number
admitting a solution on the retained points, the number containing the last
central value and the number overlapping its three-error interval. The last
three entries give the median fractional width, median absolute fractional error
of the midpoint and the same error for simply repeating the last speed used in
the fit. Unbounded intervals have infinite width.

```python
def forecast(p, family, n):
    # Only the radii and the visible profiles are used at the omitted points.
    halo = halo_matrix(p[:, 0], family)
    design = np.column_stack([components(p), halo])
    low, high = limits(p[:n], 3)
    unit = p[:n, 1] ** 2
    mat = design[:n] / unit[:, None]
    a = np.vstack([mat, -mat, -design[n:] / unit[-1]])
    b = np.r_[high**2 / unit, -(low**2) / unit, np.zeros(len(p) - n)]
    interval = []
    for sign in (1, -1):
        fit = linprog(
            sign * design[-1], A_ub=a, b_ub=b, bounds=bounds(halo.shape[1], None)
        )
        if fit.status == 2:
            return None
        if fit.status == 3:
            interval.append(0 if sign == 1 else np.inf)
            continue
        assert fit.success
        interval.append(np.sqrt(max(0, sign * fit.fun)))
    return np.array(interval)


for kind in ("visible", "shells", "decreasing"):
    results = []
    for name, (q, inc, p) in sample.items():
        n = 3 * len(p) // 4
        assert 2 <= n < len(p)
        pred = forecast(p, kind, n)
        if pred is None:
            continue
        low, high = pred
        v, e = p[-1, 1:3]
        results.append(
            [
                low <= v <= high,
                low <= v + 3 * e and high >= v - 3 * e,
                (high - low) / v,
                abs(pred.mean() / v - 1),
                abs(p[n - 1, 1] / v - 1),
            ]
        )
        if name == "UGCA442":
            print(kind, name, n, pred, v)
    table = np.array(results)
    print(kind, len(table), table[:, :2].sum(axis=0), np.median(table[:, 2:], axis=0))
```
