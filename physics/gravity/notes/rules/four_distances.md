# One probe, one source, four distances

> **[Proposed Rules](README.md)** · The cancellation assumes specific pair
> responses and a common measuring procedure.

[Gravity](../../README.md) ·
[Early Rules of attraction](../topics/early_rules.md) ·
[What failed](../traditional/overview.md#what-we-stopped-pursuing)

_Research notes, December 20, 2026_

Keep the probe in one place. Put the same source on the same side of it at
$R,2R,4R,8R$. Use a signed reading along that line, in any consistent units.
Call the four readings $A,B,C,D$.

What happens to the change in the reading each time the source moves? Compare
the three changes by forming

$$
U=\frac{A-B}{B-C},\qquad V=\frac{B-C}{C-D}.
$$

| Proposed interaction             | Prediction                                   |
| -------------------------------- | -------------------------------------------- |
| Exact inverse square             | $U=V=4$                                      |
| Two smooth projections           | $1/4<U<V<4$ and $V=(21U-4)/(4U+4)$           |
| Equal shares of the present line | At least one of $U,V$ is strictly below four |

For example, under the [equal-share Rule](equal_shares.md), either ratio alone
can exceed four. **They cannot both do it in the same run.** We can make this
prediction without knowing how many ruler gaps there are in $R$.

## What cancels?

Suppose the readout at distance $s$ is $b+g f(s)$, where $f$ is the source
contribution. The background $b$ disappears from each difference. The fixed
nonzero gain $g$ disappears from each ratio. Any common multiplier of the source
response disappears too. This includes a constant source count and the
conversion from a change per tick to the reporting units.

The probe must be reset to the same state or held fixed and read through the
restraint. Assume the same linear response and unchanged background while the
source moves. A support that moves with the source contributes a changing field.
The source and probe must act as points to the required precision. In the
equal-share case, a Collection can span a jump in the count even when it is
small. For a Rule with memory the preparation history matters too.

The [two atom experiments](../traditional/laboratory/atom_experiments.md) used
extended sources and different spatial differences. Their published numbers do
not constitute this four-distance test.

## Smooth projections

For the
[smooth proposal](../traditional/early_rules/turning_points.md#1-what-the-two-projections-put-into-the-equation)
write $f(s)=K/(s^2+h^2)$ in any units. Subtract two such expressions. The
difference is proportional to the difference of the squared distances divided by
the product of the two denominators. Thus

$$
U=\frac{16R^2+h^2}{4(R^2+h^2)},\qquad
V=\frac{64R^2+h^2}{4(4R^2+h^2)}.
$$

Eliminating $h/R$ gives the relation in the table. Equivalently, one can check
the following equality directly on the readings, without any division.

$$
25(A-B)(C-D)=4(A-C)(B-D).
$$

The numbers 25 and 4 come from the geometry. The squared distances in units of
$R^2$ are $1,4,16,64$ and $(4-1)(64-16)/[(16-1)(64-4)]=4/25$. An exact inverse
square also passes this equality. For that law both ratios are exactly four,
while for a positive ruler gap the smooth proposal makes each smaller.

## Why the equal-share Rule needs four readings

Use ruler units $r=R/h$. Put $n(r)=\max(2,\lceil r\rceil)$ and $d(n)=n(1+n^2)$.
The contribution from a single Entity is $f(r)=r/d(n(r))$.

First take $r>1$. Each time we double the distance, the part count either
doubles or falls one short of doubling. If the current count is $n$ and the next
is $m$, define

$$
p=\frac{f(r)}{f(2r)}=\frac{d(m)}{2d(n)},\qquad \delta=4-p.
$$

Direct expansion gives

| Next count $m$ |    Shortfall $\delta$ |
| -------------- | --------------------: |
| $2n$           |           $3/(1+n^2)$ |
| $2n-1$         | $(6n^2+1)/(n(1+n^2))$ |

Both shortfalls are positive, decrease as $n$ grows above one, and are less than
three for $n\ge2$. The second is always larger than the first at the same $n$.
So $1<p<4$. From one doubling to the next, the shortfall can grow only when the
count goes from doubling exactly to falling one short. **That switch cannot
occur twice in succession.**

Call the next pull ratio $q=f(2r)/f(4r)$. We have $U=(p-1)/(1-1/q)$. If $U\ge4$,
then

$$
4-p\le\frac{4-q}{q}<4-q.
$$

The shortfall grew. If $V\ge4$ it would have to grow again. That proves the
claim for $r>1$.

For $0<r\le1$ the first two counts are both two. The source contribution
doubles. If the third count is also two, $U=1/2$. Otherwise that count is at
least three, so the third contribution is smaller than the second and $U<0$.
This covers all positive ruler gaps.

For example, at $r=11/4$ the four counts are $3,6,11,22$. The equal-share Rule
gives $U\approx4.035$ and $V\approx2.702$. This illustrates why applying the
smooth prediction to the first three readings could lead us astray.

## What would be decisive?

Two ratios significantly above four would contradict all three ideal models. One
ratio significantly above four would already contradict the smooth proposal. A
result indistinguishable from four on both ratios would leave all three
possibilities open. Taking $h/R$ small makes the deviations arbitrarily small.
In an experiment the two ratios share readings, so their uncertainties must be
considered together.

## Checking the algebra

[FourDistances.lean](../checks/FourDistances.lean) verifies the equal-share
prediction for all positive separations. It checks both possibilities at each
doubling by expanding the polynomial inequalities. It also checks that the
denominators are nonzero and that any common nonzero gain and fixed background
cancel. To run it from the repository root, use

```sh
cd space/lean/ReasonSpace
lake env lean ../../../physics/gravity/notes/checks/FourDistances.lean
```

This Python 3 example uses rational arithmetic and includes an arbitrary fixed
background and gain. The proof above covers separations between the examples as
well.

```python
from fractions import Fraction
from math import ceil


def ratios(force, r):
    a, b, c, d = [17 - 3 * force(j*r) for j in (1, 2, 4, 8)]
    return (a - b) / (b - c), (b - c) / (c - d)


def shares(r):
    n = max(2, ceil(r))
    return r / (n * (1 + n*n))


for i in range(1, 15000):
    r = Fraction(i, 48)
    assert ratios(lambda x: 1 / x**2, r) == (4, 4)
    u, v = ratios(lambda x: 1 / (1 + x*x), r)
    assert Fraction(1, 4) < u < v < 4
    assert (4*u + 4)*v == 21*u - 4
    assert min(ratios(shares, r)) < 4

print(ratios(shares, Fraction(11, 4)))
```
