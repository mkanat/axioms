# Radon's Theorem and Dimensional Independence

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

_December 22, 2026_

## Abstract

We characterize the affine dimension of a finite set of points by the patterns
of agreement and disagreement that Similarity questions can produce. We use only
Collections formed from the selected points. As an example, we show how to
identify the one impossible pattern among the four corners of a convex
quadrilateral.

## 1. Agreement and Disagreement

<!-- keep-instructions-with-figures -->

Four people have each suggested a meeting place. Can I offer two alternatives so
that A and D favor one, and B and C favor the other?

In [Space From Reason Alone](../space/space_from_reason_alone.md) we can take
two suggestions together as a **Collection**. The
[Euclidean Representation Theorem](../space/space_from_reason_alone.md#371-the-euclidean-representation-theorem)
lets us draw the mark for $(A,D)$ halfway between A and D. We can pair
Collections, too. Each time, the mark goes halfway between the two marks we
paired.

We can ask each person the same **Similarity** question. Which Collection is
more similar to the place you suggested? In the drawing, you favor the closer
one. If both are equally close, you give a tie.

For these four people, I can just offer $(A,D)$ and $(B,C)$.

![Blue A and D lie to the left of the bisector of the two proposals. Orange B and C lie to the right.](figures/nine_split.svg)

_Figure 1: A and D on one side, B and C on the other._

The dashed line runs halfway between the two proposals. Everyone on the blue
side favors $(A,D)$ and everyone on the orange side favors $(B,C)$. Anyone on
the line would give a tie.

Keep everyone's suggestions exactly where they are. Now I want A and C against B
and D. I can offer any two Collections all four people can compare. Can I do it?

![A blue segment AC crosses an orange segment BD inside the quadrilateral.](figures/nine_crossing.svg)

_Figure 2: The two segments AC and BD._

Where would the crossing go? The entire blue segment would have to be on one
side of the line of ties and the entire orange segment on the other. They share
a spot. We don't need an individual at that spot to see the contradiction in the
drawing.

What if the four don't form a quadrilateral?

![The orange point D lies in the blue triangle ABC.](figures/nine_inside.svg)

_Figure 3: One proposal inside the triangle of the other three._

Now try getting A, B and C to agree against D. Any side of a straight line that
contains all three corners contains the whole triangle. So D has to agree with
them.

How many ways can four people disagree about two proposals? Let's count only
answers where nobody ties and each proposal has at least one supporter. We only
care who agrees with whom, so reversing the order of the proposals makes no
difference.

Any one of the four can disagree with the other three. Or we can have two
against two, in which case we just have to say who agrees with A.

![The top row shows each person alone against the other three. The bottom row shows A and B against C and D, A and C against B and D, and A and D against B and C.](figures/nine_agreement_patterns.svg)

_Figure 4: The seven patterns of disagreement among A, B, C and D._

Look at the bottom row. Figure 1 gave us the pattern on the right. Figure 2
showed why we can't get the one in the middle with those same four points. In
Figure 3 it's the last pattern in the top row that's impossible.

## 2. Radon's Theorem

Imagine stretching a rubber band around a group of pins. The band and everything
inside it give us the **convex hull** of the pins. For two points the hull is
the segment between them. For one point it's just the point itself.

Look at Figures 2 and 3 again. In both pictures the convex hulls of the two
groups meet. That's why we can't put the groups on opposite sides of a line of
ties. The same argument works in higher dimensions. In three dimensions the ties
lie on a plane, and in $d$ dimensions they lie on a hyperplane of dimension
$d-1$ whenever the two proposals have distinct marks.

[Radon's theorem](https://ti.inf.ethz.ch/ew/courses/Geo20/lecture/gca20-5.pdf)
says that we can always find two such groups among four points in a plane.
Here's what it says in our language, in any number of dimensions.

**Radon's Theorem**: Take any $d+2$ points in $d$ dimensions. We can always
divide them into two nonempty groups such that no two Collections can make every
point in one group more similar to the first Collection and every point in the
other group more similar to the second.

Go back to the four points in Figure 1. We've ruled out A and C against B and D.
Can we get all six of the other patterns? Yes. In each case the two groups have
disjoint convex hulls.

To see why that's enough, find the two closest spots in the drawing, one on each
hull. Imagine standing at one spot looking straight at the other. Every member
of your group is beside you or behind you. If anyone were ahead of you, you
could take a small step toward that person, stay in your hull and get closer to
the other spot. So everybody strictly favors their own group's spot.

What if neither spot is the mark of a Collection? Every spot in a convex hull is
a weighted average of the points in the group. By dividing the shares into
halves, quarters, eighths and so on, we can
[approximate those weights](../space/formalized.md#13-proof-of-the-list-description-and-the-domain-test)
as closely as we like with finite Collections. We can even give each person a
small share in both Collections so that
[Participation](../space/space_from_reason_alone.md#28-participation) lets
everyone answer. There are only finitely many people and nobody tied, so
sufficiently close approximations preserve every answer.

The two closest spots belong to the proof. The Observer only needs the original
suggestions and the Collections formed from them. This works for any finite
number of people, provided there are at least three.

So if we know the four points form a convex quadrilateral, we can find the
missing pattern just by asking questions. Start with Collections made from those
four points using one pair of parentheses, then allow two pairs, then three, and
so on. At each step try every comparison all four people can answer. As soon as
we've seen six different patterns, we know which one is impossible. Each of the
six occurs for some finite pair of Collections, so we'll finish.

## 3. Dimensional Independence

Now take just A, B and C from Figure 1. Can we get _every_ pattern of
disagreement among those three? Yes. Whichever corner we pick to disagree with
the other two lies outside the segment joining them. We can do this using only
A, B and C.

**Dimensional Independence**: Take three or more points. Divide them into two
nonempty groups any way you like. If you can always form two Collections from
those points so that every point in the first group is more similar to the first
Collection and every point in the second group is more similar to the second,
the points are dimensionally independent. Any two distinct points are
dimensionally independent.

We can use a different pair of Collections for each pattern. The points stay
exactly where they are.

The usual geometric term for this property is _affine independence_. We treat
two points separately because they establish one dimension even though we need a
third point before we can ask a Similarity question.

## 4. Affine Dimension

The affine dimension of a set of points is the smallest number of dimensions we
need to draw them while preserving all their distances. We can state it entirely
in terms of Similarity.

**Affine Dimension**: Start with a set of at least two points. Select three or
more of them. However we divide the selected points into two nonempty groups,
can we form two Collections from those points so that every point in one group
strictly favors the first Collection and every point in the other group strictly
favors the second? The affine dimension of the set is one less than the largest
number of points for which we can do this. If no such selection exists, the
dimension is one.

For example, in Figure 1 we can get every pattern among three of the points, but
only six of the seven among all four. So those four points require exactly two
dimensions.

Why does the rule work in general? Radon's theorem tells us why we can't have
$d+2$ independent points in $d$ dimensions. If our points require $d$
dimensions, we can pick $d+1$ of them that span those dimensions. They form a
_simplex_, a triangle in two dimensions, a tetrahedron in three, and so on.
Every spot in a simplex has a unique set of shares in its corners. So two groups
with no corners in common can't have a spot in both their convex hulls.

What does a third dimension give our four people?

<!-- keep-instructions-with-figures -->

Put A, B, C and D at the corners of a tetrahedron. Look again at the two
segments that crossed in Figure 2.

![The dashed blue edge AC of tetrahedron ABCD passes behind the orange edge BD.](figures/dimension_opposite_edges.svg)

_Figure 5: The opposite edges AC and BD of a tetrahedron._

AC now passes behind BD. The two edges have no point in common. So we can get A
and C to agree against B and D. That was the missing pattern in Figure 1. Now we
can get all seven.

The third dimension gives them another way to disagree.
