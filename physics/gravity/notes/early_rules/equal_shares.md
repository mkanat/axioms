# Can the Observer actually make the proposed step?

[Gravity](../../README.md) · [Early Rules of attraction](README.md) ·
[What failed](../README.md#what-we-stopped-pursuing)

_Research notes, December 20, 2026_

Put two Entities at opposite corners of a square. Make each side as long as the
gap between two successive marks on the time ruler. Release the Entities from
rest. Where are they at the next reading?

The [projection proposal](../present/gravity_and_the_present.md) gives a simple
numerical answer. Each moves one third of a ruler gap toward the other. There is
a problem with carrying out that instruction using only finitely many Similarity
decisions. The fraction one third is easy. The problem is **turning a ruler gap
to point exactly along the diagonal**.

## What can go wrong with a square?

Use one ruler gap as the unit. The diagonal is $\sqrt{2}$. If the projection
proposal is exact, the next squared separation has to be

$$
\left(\sqrt{2}-\frac{2}{3}\right)^2
=\frac{22}{9}-\frac{4\sqrt 2}{3}.
$$

This is irrational. We can start with all squared distances rational, including
those to the clock, the records and any other corners of the square. For
example, take the pair at $(0,0,0)$ and $(1,1,0)$ with the ruler along the third
axis and all its marks at integer heights away from the bodies. The two
remaining corners, if used, are references. They make no contribution to the
pull.

**Claim.** From such a start, any finite procedure using the following
operations has at least one allowed outcome in which all squared distances are
still rational in the original units.

- Ask a permissible Similarity question.
- Create or Change **one** Entity at a time. Specify its new relationships by
  finitely many answers, keeping all the relationships among the remaining
  Entities fixed. There is no upper bound on dimension.
- Make further choices based on answers. The procedure has to work for every
  allowed answer history, including the ones left open by earlier decisions.

So this instruction cannot **force** the exact next separation on every allowed
history. It is possible to draw the requested motion. Postulating an operation
that picks it from all the drawings would add something to the physical Rule.

[The proof for a single Change](#why-one-change-always-has-a-rational-option) is
at the end. There is also a
[more general result for a whole interval of separations](../present/finite_decisions.md).

## One possible Rule that the Observer can carry out

Use the actual line between the two Entities for the step. We can point along it
just by taking a share of it.

> Divide their separation into the fewest equal proper parts such that each part
> is at most one new ruler gap long. If there are $n$ parts, add one part
> divided by $1+n^2$ to each Entity's step toward the other.

The number $n$ is a way of comparing the pair with the latest gap. At a
separation of exactly $n$ gaps, $1/(1+n^2)$ is the share of the pair in
[the mixture closest to the new present](squaring.md). This also gives the old
projection fraction. Using it for the whole interval is a **new physical
hypothesis**. In particular the actual separation can be shorter than $n$ gaps.
Requiring a proper part means at least two pieces. This avoids landing both
members of an isolated resting pair on their common midpoint.

Write $h=PT$ for the new gap and $R_{ij}$ for a separation in any drawing. Form

$$
n_{ij}=\min\{m\in\mathbb{Z}:m\ge2,\ R_{ij}\le m h\}.
$$

At each new present let the previous step persist and add the contributions
computed from the current positions of all material Entities. This gives

$$
x_i^{\mathrm{next}}-2x_i+x_i^{\mathrm{old}}
= \sum_{j\ne i}\frac{x_j-x_i}{n_{ij}(1+n_{ij}^2)}.
$$

No mass unit, time in seconds, minimum spatial length, or measured gravitational
strength enters this equation. It still requires an actual arrangement, a clock,
and a choice of which Entities participate.

### What the Observer decides

1. Compare $AB$ with $2PT,4PT,8PT,\ldots$ until the comparison succeeds. Search
   the resulting integer interval for the first success starting at two.
   [T3b in §28](../../../../space/formalized.md#28-proof-of-symmetry-comparison-and-uniqueness-t3)
   makes each rational comparison one permissible question. The search ends for
   every finite $AB$ and positive $PT$.
2. Keep positions as the Collections in
   [§9 of Gravity from Similarity](../../../gravity_from_similarity.md#9-how-the-observer-can-carry-out-a-tick).
   Multiply the destination equation by a common denominator. The two integer
   sums of positions on its sides have equal total coefficient. After moving
   negative terms across, pad both lists equally to a power of two, including
   three shared reference labels. The lists can be compared by midpoint ties.
   All this is finite. It does not require a new individual at every division
   point.
3. Compare target positions in advance. Provided none coincide and the level is
   clear, use the temporary positions in §9.3 and fix each target by those same
   ties, one Change at a time. The clock hand supplies the triggers. This
   retains the paper's bookkeeping assumption about identifying the material
   bodies and the records.

For the square, $n=2$. Let $A',B'$ be the destinations. Require $10A'=9A+B$ and
$10B'=A+9B$ with the old positions retained. Each travels a tenth of the
diagonal. The new squared distance is $32/25$, and the line of motion is
determined exactly.

### Can we ask every spatial question from the new present?

Yes, in this setup. Let $T$ be the newest mark, $P$ its predecessor and $A,B$
the two bodies. Use one temporary Entity $W$. Place it so that **$T$ is the
midpoint of $B$ and $W$**. Now consider $(A,W)$.

$$
\frac{A+W}{2}=T+\frac{A-B}{2}.
$$

The distance from $T$ to this Collection is half the distance between the
bodies. The direction is the one from $B$ to $A$.

![The newest mark T is the midpoint of B and W. The line between T and the midpoint of A and W is parallel to AB and half as long.](../figures/measuring_from_the_present.svg)

_Figure 1._ Here the two bodies are eight gaps apart. The upper blue line
measures four gaps. The open circle is a Collection.

Now ask one question.

> Is $T$ more similar to $(A,W)$ or to $P$?

If it favors $(A,W)$, the bodies are less than two ruler gaps apart. A tie means
exactly two. We can use $T,A,P$ as the representatives. In the square example
this one question settles $n=2$.

For any integer $m\ge2$, choose a power of two $K\ge m$. Pair down two lists of
length $K$ as in §9.2 of the paper. Use $A,W$ and $K-2$ copies of $T$ in the
first list. Use $m$ copies of $P$ and $K-m$ copies of $T$ in the second. Their
distances from $T$ are $AB/K$ and $m\,PT/K$. The question at $T$ therefore
compares $AB$ with $m\,PT$. The same representatives still work.

**How do we put $W$ there in the first place?** We need to force $W+B=2T$. Pad
both sides equally as above, including three common reference labels, to obtain
two Collections $L$ and $Q$ representing the two means. Make two decisions from
$T$.

1. Let $T$ tie $L$ and $Q$.
2. Let $T$ tie $L$ and $(L,Q)$.

If $L$ and $Q$ had distinct marks equally far from $T$, their midpoint would be
closer to $T$. Both ties hold exactly when $L$ and $Q$ have the same mark. The
padding supplies distinct representatives for the alternatives, with $T$ as
subject. If two lists already describe the same participant, their equality
needs no question. The same procedure works for recording a position, comparing
destinations and making each temporary or final move.

**Where can $W$ wait?** In the drawing of §9.1, the bodies are at height zero.
The fixed references $D,E$ are at $-1,1$. The first two clock anchors are at
$2,3$. Keep $W$ at height $1/4$ on the clock line between uses. It can be put
there by the equation $8W=3D+5E$. When the newest mark has height $t\ge4$, the
reflection of any body through it has height $2t$. All clock marks are at or
below $t$, the records have negative heights, and the hand is between the
initial anchors. This leaves the reflection free. Reuse $W$ for each successive
$B$ and return it before extending the ruler again. The temporary body moves use
height $1/2$, also distinct.

For $b$ bodies the hand in §9.3 can visit $4b+1$ stops between returns home. Use
$b$ to make the records, $b$ to visit the reflections, one to return $W$, and
$2b$ to move the bodies in two passes. All comparisons for a given $B$ are
finite and can be done during its visit. If $S$ is the Collection for a hand
stop, entry into the tie at $T$ between the hand and $S$ identifies that stop.
All stops lie on the same side of $T$ on the clock line. The hand and the
temporary Entity have separate jobs and neither is a material source.

### Predictions and limitations

For two Entities released from rest the fraction by which the separation closes
in one tick is restricted to the list

$$
\frac{2}{n(1+n^2)}=\frac15,\ \frac1{15},\ \frac1{34},\ \frac1{65},\ldots
$$

Each fraction can be tested as an equality by Similarity decisions. The
fractional change due to the pull is constant throughout a given interval. At
just over two gaps it jumps from $1/5$ to $1/15$. That is a substantial physical
consequence of the rounding choice.

Let $r=R/h$. For $r\ge1$, $r\le n\le r+1$. Compare the inward change per
companion in ruler units with the old projection proposal. Their ratio is

$$
\left(\frac{r}{r+1}\right)^3
\le\frac{r/(n(1+n^2))}{1/(1+r^2)}
=\frac{r(1+r^2)}{n(1+n^2)}\le1.
$$

The lower bound follows from $(1+r^2)/(1+n^2)\ge r^2/n^2$. Thus the new proposal
has the same leading inverse square at large separations. The exact distance
tests can distinguish the two. For example, prepare $R=5h/3$. At $R,2R,4R$ the
counts are $2,4,7$. The ratios of successive single-source pulls are $17/5$ and
$175/68$. They **decrease**. The [smooth proposal](turning_points.md) requires
the ratios to increase. A [fourth distance](four_distances.md) lets us test the
Rule even when we know neither the gap nor the background.

Within a single interval the pull grows linearly with distance. An isolated pair
staying in that interval obeys $x_{t+1}+x_{t-1}=b x_t$ with $b=2-2/[n(1+n^2)]$.
Thus $x_t=U\cos(t\theta)+V\sin(t\theta)$ with $2\cos\theta=b$. The ellipse is
centered on the origin of the relative coordinates and its squared radius
oscillates at twice the frequency. That is a poor description of a nearly
circular planetary orbit if it stays in one interval. An orbit crossing many
intervals needs its own analysis. The smooth drift theorem cannot simply be
applied across jumps.

Each pair contributes opposite changes along its own line. Hence the total
change of step is zero and the total oriented area per tick is conserved. For
compact Collections in a uniform external field the count in the falling body
cancels upon averaging. A Collection spanning a jump can respond differently
depending on its internal arrangement. Counts need not be equal for atoms of the
same kind. As in the original paper, the procedure has to stop if two
destinations coincide. A general collision Rule remains open.

There is still an empirical problem. In the distant limit, a compact source of
$N$ Entities gives an acceleration of approximately $Nh^3/(\tau^2 R^2)$ if one
tick lasts $\tau$ in the reporting units. The arithmetic of the Rule supplies
neither the laboratory value of $h/R$ nor the number of ticks in a laboratory
interval nor the source count. The
[two apparatus configurations](../laboratory/atom_experiments.md) allow a weaker
comparison in which this unknown strength cancels.

## What if we let the bodies continue their motion first?

At rest there is no difference. In an orbit it matters whether we take a
fraction of the line between the two bodies **now**, or the line that would
separate them **after each repeated its previous step**.

Keep the count $n$ from the current separation. Use the line between the two
destinations given by persistence of motion. We can do that using exactly the
same integer sums of positions. With relative vector $x_t$ and total count $N$
in the compact-body approximation, put

$$
\beta_t=\frac{N}{n_t(1+n_t^2)},\qquad
x_{t+1}=(1-\beta_t)(2x_t-x_{t-1}).
$$

This changes the area swept by the pair. The cross product gives

$$
x_t\times x_{t+1}=(1-\beta_t)(x_{t-1}\times x_t).
$$

For $0<\beta_t<1$ the orbital area per tick decreases, even starting on a
circle. The update still preserves the motion of the arithmetic center. If total
angular momentum is to be conserved, we need an account of where the missing
orbital part goes.

### How fast does an orbit shrink?

We can test the order of these two operations in a regime where the rounding of
the fraction is small. Use an isolated pair of compact groups with fixed counts.
Write $r=|x|$ in ruler gaps and $v$ for the previous relative step. For $r\gg1$
the change of the step is approximately

$$
-\frac{N}{r^3}x-\frac{N}{r^3}v.
$$

The first term supplies the leading ellipse. The second term opposes the motion.
For this calculation we assume a well-resolved orbit and rounding errors smaller
than the second term. One sufficient scaling is $1/r\ll |v|/r\ll1$ throughout
the orbit. We assume no upper speed of one ruler gap per tick.

Use the same
[leading ellipse and integration over a turn](recorded_positions.md#where-the-formula-comes-from)
as for the previous-position proposal. There $a$ is the semimajor axis, $e$ the
eccentricity, $p=a(1-e^2)$, $L^2=Np$ and $P_0$ is the period in ticks. Over a
single turn we can use the leading, constant $L$ inside the first-order loss
integral. The energy change per tick is $-N|v|^2/r^3$. Use

$$
|v|^2=\frac{N^2}{L^2}(1+2e\cos\phi+e^2),\quad
\frac{1}{r}=\frac{1+e\cos\phi}{p},\quad dt=\frac{r^2}{L}d\phi.
$$

The mean of $(1+2e\cos\phi+e^2)(1+e\cos\phi)$ over a turn is $1+2e^2$. Thus

$$
\Delta E\simeq-\frac{2\pi N^3(1+2e^2)}{L^3p},\qquad
\frac{\Delta P_0}{P_0}\simeq
-\frac{12\pi^2}{P_0}\frac{1+2e^2}{(1-e^2)^{5/2}}.
$$

As before, take a ratio to eliminate the unknown tick duration. The inputs are
the measured periods and eccentricities in the
[binary comparison](recorded_positions.md#a-test-without-a-time-calibration) and
[Will's Table 8](https://arxiv.org/pdf/1403.7377#page=73) for PSR J1738+0333.
Use absolute values of the period derivatives.

| Pair of systems                       | Predicted ratio | Timing ratio after reported corrections |
| ------------------------------------- | --------------: | --------------------------------------: |
| Double Pulsar divided by Hulse–Taylor |           0.560 |                                   0.521 |
| J1738+0333 divided by Double Pulsar   |           0.278 |                                   0.021 |

The change of order lets a nearly circular orbit shrink. It gives a poor account
of how fast different orbits shrink under these assumptions. The second
discrepancy is about a factor of thirteen. The two binaries in that row are both
close to circular. The difference between their periods alone is insufficient to
account for their different rates of change. A rule that only adjusts the common
strength cannot resolve this.

## Checking the fractions

This Python 3 calculation uses rational comparisons for $R^2/h^2$, including the
square example. A separate
[orbit check](orbital_checks.md#using-the-previous-positions) uses the exact
order of operations before comparing with the leading loss.

```python
from fractions import Fraction


def parts(squared_distance):
    low, high = 1, 2
    while high**2 < squared_distance:
        low, high = high, 2 * high
    while high - low > 1:
        middle = (low + high) // 2
        if squared_distance <= middle**2:
            high = middle
        else:
            low = middle
    return high


def fraction(squared_distance):
    n = parts(squared_distance)
    return Fraction(1, n * (1 + n**2))


assert 2 * (1 - 2 * fraction(2))**2 == Fraction(32, 25)
assert 2 * fraction(4) == Fraction(1, 5)
assert 2 * fraction(4 + Fraction(1, 10**100)) == Fraction(1, 15)
for k in range(10, 500):
    r = Fraction(k, 10)
    ratio = r * fraction(r*r) * (1 + r*r)
    assert (r / (r + 1))**3 <= ratio <= 1

radii = [Fraction(5 * i, 3) for i in (1, 2, 4)]
a, b, c = [r * fraction(r*r) for r in radii]
print(a / b, b / c)
```

## Why one Change always has a rational option

Use the
[finite record test in §29](../../../../space/formalized.md#29-proof-of-the-finite-record-test-t3)
and the
[description of a Change](../../../../time/relational_foundations_of_observable_time.md#22-change-and-rule-governed-creation).
Choose an unchanged point as origin. Take a basis of differences to unchanged
points with Gram matrix $H$. Its entries are rational by the distance identity
$2x\cdot y=|x|^2+|y|^2-|x-y|^2$. Solving linear equations shows that all
unchanged points have rational coefficients in this basis. The basis need not be
orthonormal.

Let $a$ be the coordinates of the projection of the new position on this span
and $s$ its total squared distance to the origin. Its dot products with old
vectors are linear in $a$. Each question therefore gives a rational affine
equality or a strict inequality in $(a,s)$. Requiring the new individual to miss
every old one gives further strict inequalities. The only other condition is

$$
Q(a,s)=s-a^{\mathsf T}Ha\ \geq\ 0.
$$

The excess is the squared length in an extra perpendicular direction. Every
feasible choice gives a drawing preserving all old answers.

The equalities cut out a rational affine space. If some feasible point has
$Q>0$, choose a sufficiently close rational point in that space. The strict
inequalities stay true. Otherwise take a feasible point with $Q=0$. The strict
inequalities hold throughout a neighborhood in the affine space. Therefore $Q$
has a local maximum there, since there is no feasible point with $Q>0$. Its
directional derivatives along the affine space all vanish.

These stationary equations are **linear with rational coefficients**. Their
solutions in the affine space form another rational affine space. The quadratic
is constant there, since its derivative vanishes along every segment in that
space. Its value is zero. Again choose a nearby rational point there, keeping
the strict answers. This proves the claim for one operation, including a
tangency. With zero unchanged points there are no new pair distances to handle.

Repeat the argument at each operation. A query about already chosen points just
reads the answer from the current drawing. At every creation or Change we can
keep rational squared distances. The construction must finish on this history
too. Comparing with an unchanged ruler fixes the unit throughout.

This restriction concerns a sequential construction. A simultaneous finite
record can impose relationships on several undetermined points at once. The
[golden ratio in Part VIII](../../../../space/formalized.md#part-viii-the-minimum-for-the-golden-ratio)
illustrates the difference. An extra dimension bound, a jointly selected
configuration, an irrational reference already present, or a stronger primitive
would require a separate analysis.
