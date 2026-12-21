# Put the source at the corner of a square

> **[Proposed Rules](README.md)** · A square distinguishes proposed responses to
> the same geometric diagonal.

[Gravity](../../README.md) ·
[Early Rules of attraction](../topics/early_rules.md) ·
[What failed](../traditional/overview.md#what-we-stopped-pursuing)

_Research notes, December 20, 2026_

Can we tell the [smooth](gravity_and_the_present.md) and
[finite](equal_shares.md) proposals apart without knowing how far apart the
marks on the time ruler are? The
[square in the space paper](../../../../space/space_from_reason_alone.md#161-another-way-to-make-the-square)
suggests a test.

Keep one probe still. Measure only the signed pull to the right. Put the same
source in four places, one at a time. All horizontal and vertical intervals
between adjacent marks in the drawing have length $R$.

```text
                  C
                  │
                  │
B ───── Probe ─── A ───── D
```

Use $A,B,C,D$ for the four readings. The probe, $A$ and $C$ occupy three corners
of a square. The source at $C$ is $\sqrt{2}R$ away. Its pull points diagonally.
Only $1/\sqrt{2}$ of it points to the right.

## What should the instrument read at C?

If the source produces equal and opposite contributions at $A$ and $B$, their
average gives the fixed background. Subtract it and form two ratios.

$$
b=\frac{A+B}{2},\qquad
P=\frac{A-b}{D-b},\qquad
Q=\frac{C-b}{A-b}.
$$

$P$ compares the near and far pulls on the horizontal line. $Q$ gives the
horizontal part of the diagonal pull as a fraction of the near pull. A common
nonzero instrument gain and the number of Entities in an ideal point source
cancel.

Suppose the near pull is **one and a half times** the far pull. Then

| Proposal            |   $P$ |            Predicted $Q$ |
| ------------------- | ----: | -----------------------: |
| Smooth              | $3/2$ | $3\sqrt 2/7\approx0.606$ |
| Finite equal shares | $3/2$ |             $1/3$ or $1$ |

The separation between these answers survives finite precision. Even if all we
know is $1<P<2$, the smooth prediction is between $0.530$ and $0.708$. The
finite Rule still gives just $1/3$ or $1$. A measurement near $0.6$ in that
range could rule it out. The numbers in the table are predictions for a
hypothetical result at the other positions.

**Can we reach that range?** We do not know. If every accessible distance is
many ruler gaps, $P$ will be very close to four. Both proposals then approach
the same $Q=1/(2\sqrt{2})$. The distinguishing effect can be arbitrarily small.

## Why the smooth proposal gives one answer

Write $x=R^2$ and $y=h^2$, with $h$ the ruler gap. Up to a common multiplier the
three contributions at $A,C,D$ are

$$
\frac{1}{x+y},\qquad
\frac{1}{\sqrt 2(2x+y)},\qquad
\frac{1}{4x+y}.
$$

Consequently

$$
P=\frac{4x+y}{x+y},\qquad Q=\frac{x+y}{\sqrt2(2x+y)},\qquad
\boxed{\sqrt2\,Q(P+2)=3}.
$$

That last equality contains neither $h$ nor $R$. The first three readings
$A,B,D$ predict the fourth one, $C=b+(A-b)3/[\sqrt2(P+2)]$. An exact inverse
square satisfies the same equality with $P=4$.

## Why the finite Rule gives different answers

Let $n,m,k$ count the parts needed for the side, diagonal and double side. Write
$d(n)=n(1+n^2)$. The horizontal separations are $R,R,2R$, so now the three
contributions are proportional to

$$
\frac{1}{d(n)},\qquad \frac{1}{d(m)},\qquad \frac{2}{d(k)}.
$$

The horizontal step at $C$ is a fraction of the horizontal separation. The
diagonal enters only through the choice of $m$. Both ratios are rational.

$$
P=\frac{d(k)}{2d(n)},\qquad Q=\frac{d(n)}{d(m)}.
$$

Substituting in the smooth equality would require $\sqrt 2=6d(m)/(d(k)+4d(n))$.
This is impossible for positive integer counts. The distinction between a
rational and an irrational value is useful for the proof. For an experiment we
need the size of the discrepancy.

### A range with room for measurement error

If $R\le h$ the first and last counts are both two and $P=1/2$. Otherwise $k=2n$
or $2n-1$. For $n\ge3$ we have

$$
d(k)-4d(n)\ge d(2n-1)-4d(n)=4n^2(n-3)+4n-2>0.
$$

That would give $P>2$. So $1<P<2$ forces $n=2$. Only $k=3$ works, since $k=4$
gives $P=17/5$. The diagonal count is either two or three. That gives the two
values in the table. Both occur. For $R/h=5/4$ the diagonal takes two parts. For
$R/h=3/2$ it takes three.

The same test at $R=2h$ gives $P=17/5$ under both proposals. The smooth
prediction is $Q=5/(9\sqrt 2)\approx0.393$. The finite prediction at that
separation is $Q=1/3$.

### A check for any measured range below four

Suppose the whole uncertainty interval for $P$ lies above one and its upper end
is $P_{\max}<4$. From the
[doubling calculation](four_distances.md#why-the-equal-share-rule-needs-four-readings),
$n(4-P)<6$. Only finitely many counts need checking.

$$
2\le n < \frac{6}{4-P_{\max}}.
$$

For each $n$, keep only triples with a common possible separation $r=R/h$. For
count $j$ the allowed interval is $(j-1,j]$ when $j>2$ and $(0,2]$ when $j=2$.
Apply those restrictions to $r,\sqrt2r,2r$. The Python example below squares the
endpoints before intersecting the intervals, so it also handles the jumps
exactly. Compare the resulting points with the joint uncertainty region of the
two measured ratios.

```python
from fractions import Fraction as F
from math import ceil


def d(n):
    return n * (1 + n*n)


def low(n):
    return n - 1 if n > 2 else 0


def possibilities(lower, upper):
    assert 1 < lower <= upper < 4
    for n in range(2, ceil(6 / (4 - upper))):
        for k in (2*n-1, 2*n):
            p = F(d(k), 2*d(n))
            if not lower <= p <= upper:
                continue
            for m in range(n, k+1):
                left = max(low(n)**2, F(low(m)**2, 2), F(low(k)**2, 4))
                right = min(n*n, F(m*m, 2), F(k*k, 4))
                if left < right:
                    yield p, F(d(n), d(m))


assert set(possibilities(F(11, 10), F(19, 10))) == {
    (F(3, 2), F(1)), (F(3, 2), F(1, 3))
}
assert set(possibilities(F(17, 5), F(17, 5))) == {(F(17, 5), F(1, 3))}
print(sorted(possibilities(F(3399, 1000), F(3401, 1000))))
```

## What would the experiment require?

The point-source approximation must hold for both bodies. An actual Collection
can straddle a jump in the part count. Even a small source at a threshold can
spoil the test. The probe must have the same initial state, the instrument must
respond linearly to the same component, and the rest of the apparatus must give
the same background at every placement. A support that moves with the source
needs its own calculation. The
[atom experiments](../traditional/laboratory/atom_experiments.md) used different
geometries.

[AtThePresent.lean](../checks/AtThePresent.lean) checks the background
cancellation, the smooth identity, its impossibility for the integer
denominators and the count restrictions in the middle range. The
[companion note](../axioms/squaring.md#checking-the-reasoning) gives the
command.
