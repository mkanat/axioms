# Which universes take only $n-2$ answers?

The [bounds for Part III](../../notes/collections.md) count supplied answers.
Here we allow arbitrarily nested Collections, at no charge for their length. We
assume $n\geq3$, distinct individual Entities and no dimension cap.

**An individual Similarity sheet can be forced with $n-2$ answers in some
realization exactly when the sheet can be drawn on a line.** The same test works
for a full Ordering, including all its ties.

There are three different questions hiding here.

- Can _these answers_ ever be forced that cheaply? Try drawing them on a line.
- Do we get that price for _this particular drawing_? Every drawing on a line
  gets it. A different drawing giving exactly the same individual answers can
  cost as much as $\binom n2-1$.
- Do we have to preserve _every Collection answer_ as well? Then the
  [shape](shape.md) itself has to be a line with rational ratios of lengths to
  attain $n-2$.

For example, take A, B, C, D in that order at $0,1,3,7$. The six lengths are all
different. Two nested Collection answers can force that Ordering. Assign the
same ranks to lengths very close to one another in a nearly regular tetrahedron.
In that universe even just the individual sheet requires five answers. The
Ordering alone tells us which questions about individuals have which answers. It
leaves open how much a carefully chosen Collection question can tell us.

## A finite test for the line

For each choice of left-to-right order, introduce positive gaps between
neighbors. Each distance is now a sum of consecutive gaps. Write down the
desired equalities and strict inequalities between these sums. We may require
every gap and every strict margin to be at least one by rescaling. Feasibility
is an ordinary linear problem with integer coefficients. Reversing the list
makes no difference.

For instance, a triangle with all three sides equal fails the test. So does any
sheet in which each of four Entities is tied in its judgments of the other
three. The equally spaced line passes, and so does every irregular spacing. When
we know the sheet we can look for candidate endpoints first. Each endpoint must
have a strict ranking of all the others in their line order.

## A question can test any rational dot product

Write a displacement as a sum $uX=\sum_i u_i X_i$, where the coefficients sum to
zero. A Collection question with judge P and alternatives Q, R tests the sign of

$$
\|P-Q\|^2-\|P-R\|^2=(R-Q)\cdot(2P-Q-R).
$$

The converse is useful. Given any two nonzero rational rows $u,v$ summing to
zero individually, **one** nested question tests $(uX)\cdot(vX)$. Clear
denominators, then scale one row by a positive integer if necessary to ensure
$u\ne\pm v$. Take a strictly positive dyadic contribution vector $h$ of sum one
and a sufficiently small positive power of one half $\delta$. Use the three
contribution vectors

$$
P=h+\delta v,\qquad Q=h-\delta u,\qquad R=h+\delta u.
$$

The displayed difference is $4\delta^2(uX)\cdot(vX)$. All three participants are
distinct and contain all individuals, so Participation holds. A positive dyadic
vector of sum one can be made by listing labels with the given multiplicities
over a common power-of-two denominator, splitting the list in half recursively
and pairing the results. If the two halves give the same contribution vector,
keep just one of them. This avoids ever pairing a participant with itself.

Two special cases are worth remembering. A tie can say that a whole displacement
is zero, by taking parallel rows. A strict answer can say $\|uX\|<c\|vX\|$ for a
positive rational $c$, by using the two rows $u-cv,u+cv$ when they are nonzero.

## Why a line suffices, even with irrational gaps

For rational positions $t_i$, choose the extremes as 0 and 1. Write $x$ for the
vector between them. Each of the other $n-2$ positions can be specified by one
tie saying that its displacement from the first endpoint is $t_i x$. This even
determines the exact shape.

For arbitrary real positions, all the desired distance ties become linear
equations in the ordered positions. Each one equates two **oriented**
displacements with the same left-to-right orientation. Let $r$ be the number of
independent equations, with translation removed. Give $r$ ties setting these
displacements equal as vectors. This enforces every target tie.

Complete those $r$ rational rows and the endpoint displacement row to a basis of
the $n-1$ displacement rows. The endpoint row is independent of the ties since
it is nonzero on the given line. For each of the $n-2-r$ other rows $w$,
approximate its true value on the normalized line by a rational $c$ and give one
strict answer

$$
\|wX-cx\|<\delta\|x\|
$$

with a small positive rational $\delta$ exceeding the approximation error. These
are true answers in the given universe. After fixing the endpoint length at one,
every individual displacement is a fixed linear combination of the basis
displacements. All the points are therefore as close as we wish to the
prescribed positions along $x$, in every dimension. There are only finitely many
strict target comparisons. Choose the errors small enough to preserve all their
signs. This uses $n-2$ answers in total. The
[extra-coordinate bound](../../notes/collections.md#why-fewer-than-n-2-answers-cannot-suffice)
shows that fewer cannot work.

## Why the answers must admit a line

Suppose $n-2$ answers force the individual sheet. For each supplied question
write its expression as $(uX)\cdot(vX)$. Choose one factor of each, set the
chosen rows to zero on a new scalar coordinate $t$, and fix one label at zero to
remove translation. Every such choice gives a one-dimensional solution space. If
there were two free dimensions, two independent label coordinates could be
varied to reverse a preference about the fixed label.

Call a nonconstant solution a direction. Appending any multiple of any direction
to the original drawing preserves every supplied answer. A strict individual
preference on a direction must agree with the forced sheet, since a sufficiently
large multiple would otherwise reverse that answer. In particular, no two
directions give opposite strict preferences.

### Combining the directions

The
[order argument](../archive/README.md#the-lines-agree-on-left-to-right-order-up-to-reversal-and-ties)
uses only the absence of opposite strict preferences. Thus we can orient two
directions $s,t$ so that no two labels are in reverse order. Every distance on
$s+t$ is the **sum** of the corresponding distances on $s$ and on $t$. Its
strict preferences are precisely the union of theirs. It is therefore still
compatible with every remaining direction. Repeat, taking one generator per row
choice. We get a line $z$ whose strict preferences are the union of all the
strict preferences. Each label pair has consistent orientation throughout the
sum. The same argument retains every strict disjoint comparison when forcing the
full Ordering.

No two entries of $z$ coincide. Such a pair would coincide on every direction,
contrary to the
[single-switch argument](../archive/README.md#a-repeated-coordinate-must-split-after-a-single-switch).
That proof works for all nested questions since it uses only their two linear
factors.

### A strict preference cannot disappear

It remains possible in principle that the line has an extra tie. Suppose two
distances are equal on $z$. Orient the two label pairs from left to right in
$z$. Let $c$ be the difference of their displacement rows and $d$ their sum.
Their squared-distance comparison is $(cX)\cdot(dX)$. The individual distances
in the sum for $z$ add without cancellation. Every direction must tie this
comparison since opposite strict answers were excluded. Thus $ct=0$ for every
direction and $dt\ne0$ for at least one.

Fix such a $t$, calling the chosen rows $u_i$ and their alternatives $v_i$. For
each $i$ with $v_i t\ne0$, switch only that row and append the resulting
direction $s^i$ in a fresh perpendicular coordinate. Call the enlarged drawing
$Y$. In these new coordinates the vectors $u_iY$ for the switched indices form a
diagonal matrix with nonzero diagonal. Indeed $u_j s^i=0$ for $j\ne i$, and
$u_i s^i=0$ would put $s^i$ on the original line, which fails $v_i s^i=0$.

If $cX\ne0$, the nonzero vector $cY$ is zero on all appended coordinates. It
lies outside the span of these $u_iY$. Project $cY$ onto the orthogonal
complement of that span to obtain $w$ with $(cY)\cdot w\ne0$. Replace $Y$ by

$$
Y+\lambda t w^T.
$$

Each $u_iY$ stays fixed. Each $v_iY$ either stays fixed or changes by a vector
perpendicular to $u_iY$. All supplied answers survive. The target expression
changes by $\lambda(dt)(cY)\cdot w$, so either strict answer is possible. We can
avoid the finitely many values of $\lambda$ causing a collision. This
contradicts forcing.

Hence $cX=0$. The comparison was a genuine tie. This proves the necessity and
also a stronger fact. At this minimum, each target tie represents equality of
two suitably oriented displacement **vectors** in every compatible drawing.

## The same answers can require the maximum

Let $m=\binom n2$. Give the $m$ individual squared distances values $x_e$ with
$|x_e-1|<\eta$. For small enough $\eta$ we are in the open neighborhood of the
regular simplex consisting entirely of realizable squared distances. Choose
$\eta$ small enough that even $|x_e-1|<6\eta$ is in that neighborhood.

Every supplied answer tests a linear form in the $m$ squared distances. With
fewer than $m-1$ answers there is a nonzero change $y$ annihilating all their
forms and satisfying $\sum_e y_e=0$. Normalize $\max_e|y_e|=1$. Some two entries
differ by at least one. If their differences are disjoint, a third difference
shares an endpoint with each. So **two incident differences** have entries of
$y$ differing by at least $1/2$.

The drawings given by $x+5\eta y$ and $x-5\eta y$ both exist. They preserve
every supplied answer exactly. The two incident differences occur in opposite
orders, since their original squared lengths differed by less than $2\eta$. That
changes an individual answer. Conversely $m-1$ neighbor comparisons can specify
the entire Ordering.

Thus an open neighborhood of the regular simplex has maximum cost for both
targets, even with arbitrary nesting. Every weak Ordering occurs in that
neighborhood by assigning sufficiently small perturbations according to rank. So
does every realizable individual sheet.
