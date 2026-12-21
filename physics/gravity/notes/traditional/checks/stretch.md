# Check the square and the wheel

> **[Traditional physics and experiments](../README.md)** · The square test
> needs an exact scaling law. The wheel calculation uses measured geometry and a
> chosen response.

[Two starting separations](../present/doubling_the_diagonal.md) ·
[The rational profile](../present/rational_profile.md) ·
[Wheel inputs](../verification.md#five-gaps)

Run [Stretch.lean](../../checks/Stretch.lean) from `space/lean/ReasonSpace`. It
checks the fraction recovered by polarization, iteration of exact doubling, its
consequence for a limit, the incompatibility on two lines, the polynomial
identities and the last sign test given the error bounds. The calculus and the
rational-history argument are in the notes.

```sh
lake env lean ../../../physics/gravity/notes/checks/Stretch.lean
```

Use the Markdown sources of
[this page](https://raw.githubusercontent.com/mkanat/axioms/main/physics/gravity/notes/traditional/checks/stretch.md)
and
[the geometry](https://raw.githubusercontent.com/mkanat/axioms/main/physics/gravity/notes/traditional/checks/five_gaps.md)
in the same directory. Only the opening part of the geometry calculation is
needed. We used Python 3.13, NumPy 2.5.5 and SciPy 1.18.1.

````sh
{
  awk '/^```python$/ {p=1; next} /^```$/ {p=0} /^checks =/ {exit} p' five_gaps.md
  awk '/^```python$/ {p=1; next} /^```$/ {p=0} p' stretch.md
} | OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -u -
````

## Differentiate the quotient

Compute $Y,Y',Y''$ in squared separation by differentiating $QY=P$ twice. The
routine `profile` returns the potential, radial step fraction and spatial
Laplacian, all per unit source strength. At rational $r$ we can also compute the
normalized quantities $F,\eta,D$ exactly. The scan is a check on the analytic
estimates. For reciprocal distances $F$ is the same and its logarithmic
derivative changes sign. Hence the two $\eta$'s sum to $2F$.

```python
from fractions import Fraction as F
from math import isqrt


def profile(x):
    n = isqrt(x.numerator // x.denominator)
    assert x > 0
    if n == 0:
        n = isqrt(x.denominator // x.numerator)
        low, high = F(1, n + 1), F(1, n)
    else:
        low, high = F(n), F(n + 1)
    a = x + low * high
    b = low + high
    p = b * (3 * a * a + b * b * x)
    u = a * (a * a + 3 * b * b * x)
    dp = b * (6 * a + b * b)
    du = 3 * a * a + 3 * b * b * (a + x)
    ddp = 6 * b
    ddu = 6 * a + 6 * b * b
    f = p / u
    h = (dp - f * du) / u
    k = (ddp - f * ddu - 2 * h * du) / u
    return f, -2 * h, 6 * h + 4 * x * k


def sample(r):
    w, a, l = profile(r * r)
    return r * w, r**3 * a, r**3 * l


for n in (1, 2, 3, 4, 10, 1000, 10**18):
    assert sample(F(n)) == (1, 1, 0)
    trials = [sample(n + F(j, 200)) for j in range(201)]
    errors = [max(abs(row[i] - (i < 2)) for row in trials) for i in range(3)]
    assert errors[0] <= F(3, 4096 * n**6)
    assert errors[1] <= F(1, 100 * n**5)
    assert errors[2] <= F(13, 100 * n**4)
    print(n, *map(float, errors))
for j in range(1, 100):
    r = F(100 + j, 100)
    u, v, w = sample(r)
    h, k, l = sample(1 / r)
    assert h == u and v + k == 2 * u
print("at 3/2:", sample(F(3, 2)))
print("at 3:", sample(F(3)))
print("diagonal:", profile(F(2)))
```

## Bound every radius

From
[the pull calculation](../present/rational_profile.md#could-the-turning-wheel-tell),
let $D_0(u)=(1+u)^2/9-4u$. It decreases up to $1/16$, and is already negative at
$3/100$. On an interval $l\le u\le h$ use

$$
|\eta-1|\le\frac{2h^3}{1-h^3}
+\frac{3h^2(1+h)}{(1-h^3)^2}\sqrt{D_0(l)} .
$$

When $D_0(l)$ is negative, no point of that or any later interval is needed.
Subtract the first term from $3/10000$, check positivity and square. The
following rational decisions cover the **whole** range, beyond the sampled radii
above.

```python
def uniform(N):
    # u in [l,h], D >= |b-a|^2 on that interval.
    bound = F(3, 10000)
    for j in range(N):
        l = F(3 * j, 100 * N)
        h = F(3 * (j + 1), 100 * N)
        D = (1 + l) ** 2 / 9 - 4 * l
        if D < 0:
            break
        first = 2 * h**3 / (1 - h**3)
        coeff = 3 * h * h * (1 + h) / (1 - h**3) ** 2
        assert bound > first and (bound - first) ** 2 > coeff**2 * D
    print("uniform enclosure", j, N)


uniform(100)
```

## Apply the bound to the wheel

Use [the previous geometry](five_gaps.md#which-torque). Each signed contribution
to the sixteenth harmonic contains a cosine and a moment arm factor
$x r_y-y r_x$. Here $r_y$ is positive, at least the gap $g$. For each pair of
parts we have $x\ge x_{\min}>0$ and $|y|\le T_t/2$. Bound $|r_x|$ by
$X+u_{\max}+w/2-x_{\min}$, with $u_{\max}$ the outer end of the source part and
$w$ its width. The maximum absolute separation with this setup is on the
positive side. Consequently

$$
|x r_y-y r_x|\le x r_y
\left(1+\frac{T_t(X+u_{\max}+w/2-x_{\min})}{2x_{\min}g}\right).
$$

Replace the cosine by one. The call with `j=0, full=False` integrates the
positive term $x r_y$ with the _same_ leading factor as the original harmonic.
Multiply by the parenthesis and sum over both test and both source parts. The
three quadrature settings give a check on numerical convergence. At the nearest
gap the modeled torque is about 10.92 in the earlier conventional units, whereas
the positive bound is about 58.25. Only their ratio matters.

For each ordered pair of data $y_i,y_j$ with uncertainties $\sigma_i,\sigma_j$
and positive predicted shape $t_i,t_j$, the common error multiplier must be at
least

$$
\frac{y_i t_j-y_j t_i}{\sigma_i t_j+\sigma_j t_i}.
$$

The maximum over all pairs is sufficient too, by overlap of intervals for the
common positive strength. The expression increases with $t_j/t_i$. For a lower
bound on that maximum take the most favorable ratio in each pair independently,
and for an upper bound take the least favorable ratio. This avoids treating the
corrections as measured or fitting a new length.

```python
def envelope(s, n, ny, q):
    tot = 0.0
    pos = 0.0
    for det in (test, tail):
        for src in (source, arm):
            kw = dict(target=det, rot=src, n=n, ny=ny, q=q)
            tot += modes(s, **kw)[0]
            upper = modes(s, j=0, full=False, **kw)[0]
            # Bound |y*rx| relative to x*ry using the support box.
            xm = det[0] - det[1] / 2
            rx = X + src[1] + src[2] / 2 - xm
            pos += upper * (1 + Tt * rx / (2 * xm * s))
    return np.array([tot, pos])


def quality(shape, frac):
    # Worst necessary and sufficient multipliers for the widened bounds.
    # Scan ordered upper and lower ratios for each pair of settings.
    ys = []
    for amps in (1 - frac, 1 + frac):
        asc = shape * amps
        desc = shape * (2 - amps)
        expr = (np.outer(data, desc) - np.outer(asc, data)) / (
            np.outer(sigma, desc) + np.outer(asc, sigma)
        )
        np.fill_diagonal(expr, 0.0)
        ys.append(expr.max())
    return min(ys), max(ys)


for n, ny, q in [(6, 3, 30), (9, 5, 42), (11, 6, 54)]:
    curves = np.array([envelope(g, n, ny, q) for g in gap])
    tor, absolute = curves.T
    frac = 0.0003 * absolute / tor
    print((n, ny, q))
    print("torque", tor, "bounds", absolute)
    print("relative", frac, quality(tor, frac), quality(tor, 0 * frac))
```
