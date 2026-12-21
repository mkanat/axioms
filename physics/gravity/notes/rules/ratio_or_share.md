# What should move when the lists tie?

> **[Proposed Rules](README.md)** · The two lists give a ratio and a share.
> Choosing either to govern motion adds a physical Rule.

In [the list comparison](../axioms/squaring.md#the-general-question) let $T$ be
the present and $L,Q$ the two lists. Write $h$ for the clock gap and $R$ for the
separation. At a tie the body-to-clock ratio is $h^2/R^2$. The body share of the
total is $s_*=h^2/(h^2+R^2)$. Here are the different instructions we tried.

## How does that make something fall?

There is an important choice here. Suppose we simply move each body by the share
$s_*$ of its separation from the other. Then the step is

$$
R s_* = \frac{R h^2}{h^2+R^2}.
$$

Far away that falls as $1/R$. We have lost a power of distance.

Look again at [Figure 1](../axioms/squaring.md#a-tie-at-two-gaps). Start at five
down, the position we get with five clock entries. The closest mixture is four
down and two across. We gained two units across, but **we gave up one unit
down**. Which of these changes should govern the motion?

In the unpadded drawing, going from the clock midpoint $H$ to the closest
mixture gains $s_* R/2$ along the bodies' line and gives up $s_* h/2$ along the
ruler. Double both to undo the original halving. The
[smooth proposal](gravity_and_the_present.md) takes the amount given up along
the ruler and adds that much to the step toward the other body. That gives
$h s_*=h^3/(h^2+R^2)$, approaching an inverse square. Turning that length to
point along the line between the bodies is still a
[construction problem](../axioms/finite_decisions.md).

### Which four would we measure?

At the closest mixture, divide the amount given up along the ruler by the amount
**remaining** along it. In [Figure 1](../axioms/squaring.md#a-tie-at-two-gaps)
that's one unit divided by four. In general it is $s_* /(1-s_*)=h^2/R^2$. If we
take this ratio of one ruler gap for the extra step, we get $h^3/R^2$ exactly.

|                   Separation | Step using the ratio | Step using the share |
| ---------------------------: | -------------------: | -------------------: |
|                         $2h$ |                $h/4$ |                $h/5$ |
|                         $4h$ |               $h/16$ |               $h/17$ |
| First step divided by second |                  $4$ |               $17/5$ |

So the [four-distance experiment](four_distances.md) asks a real physical
question. Does the body respond to the ratio, to the share, or to something
else? The exact ratio grows without bound at close approach and has the same
finite construction problem. A tie by itself cannot choose between these Rules.

Could a third body settle the choice? The [two triangles](three_bodies.md) show
what happens if each body considers all its companions in a single mixture. A
right angle singles out the inverse square under that proposal. Opening the
angle exposes a conflict with keeping the center at rest.

### A finite choice

There is a finite way to use the test for the
[equal-share Rule](equal_shares.md). Use one body entry. Try clock entries in
square arrays, starting with two rows of two. Stop at the first array of $n$
rows of $n$ entries for which $T$ favors $Q$ or ties.

$$
n^2h^2\ge R^2\quad\Longleftrightarrow\quad nh\ge R.
$$

Give each body the share $1/(1+n^2)$ of **one of the $n$ equal parts of the line
between them**. At exactly $n$ gaps that part is one gap and we have an exact
tie. Between thresholds the test rounds up. Choosing square arrays, requiring
proper parts, making the step attractive, and adding it to the previous motion
are physical choices. The space paper fixes the answer to each question. It
leaves those choices open.

For example, at the diagonal of a unit square the exact tie needs two clock
entries. The first permitted square array has four. Thus the closest share is
$1/3$ and the finite Rule uses $1/5$ of half the diagonal. We can
[test the distinction with a square](square_test.md) without first measuring
$h$.

## An extra condition on a score

The [midpoint identity](../axioms/squaring.md#what-a-collection-leaves-out)
tells us what happens when we calculate the average of two squared distances.

Could we have used some other way of scoring a difference? Suppose the score $f$
depends only on distance, is nonnegative and starts at zero. Add one
requirement.

> The amount left out when we replace two members by their Collection must be
> the same wherever we view the pair from.

Put the members at distance $a$ on either side of their midpoint. Viewed from
that midpoint, the amount left out is $f(a)$. Viewed from distance $b$ along the
perpendicular bisector, it is $f(\sqrt{a^2+b^2})-f(b)$. Equating the two shows
that $g(x)=f(\sqrt{x})$ adds on nonnegative arguments.

Since $g$ is nonnegative, adding a positive argument cannot decrease it. Adding
equal parts gives $g(x)=xg(1)$ on the nonnegative rationals. Trapping a real
number between rationals gives the same result there. So $f(a)=f(1)a^2$. The
common factor cancels in a ratio for every nonzero score.

This last requirement concerns a numerical score. It goes beyond the ordinal
Similarity axioms. The two [list comparisons](../axioms/squaring.md) use the
answers directly and need no such requirement.

[Check the algebra of the score](../checks/CollectionLoss.lean)
