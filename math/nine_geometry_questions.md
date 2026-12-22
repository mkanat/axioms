# Nine Questions About Geometry

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

_December 22, 2026_

## Abstract

We use the Euclidean Representation Theorem from _Space From Reason Alone_ to
express nine geometric concepts in terms of Similarity comparisons among
individual Entities and Collections. We show how these comparisons classify
angles, identify centroids and determine membership in a convex hull. We also
use Radon's theorem to characterize affine dimension in terms of the patterns of
agreement and disagreement that Similarity questions can produce.

## 1. Acute, Right and Obtuse Angles

<!-- keep-instructions-with-figures -->

Here's a triangle. I'd like to know whether the angle at B is a right angle. Who
should I ask?

![A triangle with a dashed segment from B to the midpoint of AC.](figures/nine_angle.svg)

_Figure 1: Triangle ABC and the mark for $(A,C)$._

In [Space From Reason Alone](../space/space_from_reason_alone.md) we can take A
and C together as a **Collection**, written $(A,C)$. We can ask the Collection a
question just as we would ask an individual point.

Is $(A,C)$ more similar to A or to B?

The
[Euclidean Representation Theorem](../space/space_from_reason_alone.md#371-the-euclidean-representation-theorem)
lets us draw the answers. More similar means closer. We'll say that $(A,C)$
_favors_ A if it's more similar to A than to B. Equally similar means equally
far away. We'll call that a **tie**. The mark for a Collection is halfway
between the marks for its two members.

So draw a circle around $(A,C)$ through A. Where's B?

![A circle with diameter AC passes through B. A small square marks the angle at B.](figures/nine_diameter.svg)

_Figure 2: A, B and C on the same circle._

Here we got a tie. By Thales's theorem the angle at B is a right angle. What
would the other two answers look like?

![In three triangles with the same base AC, the orange segment from the midpoint to B is longer than, equal to and shorter than half the base.](figures/nine_angles.svg)

_Figure 3: An acute angle, a right angle and an obtuse angle at B._

**Angle at B**: If $(A,C)$ is more similar to A than to B, the angle is acute.
If $(A,C)$ is equally similar to A and B, the angle is right. If $(A,C)$ is more
similar to B than to A, the angle is obtuse.

We'll use the same convention throughout. The drawings can show us a whole
circle even if we have only three points. Drawing the circle creates no new
Entities. Even the green mark in Figure 1 just stands for a Collection we can
already ask about.

## 2. Parallelograms

<!-- keep-instructions-with-figures -->

Take four corners in order around a quadrilateral. Pair the opposite corners A
and C.

![The blue diagonal AC has a dot at its midpoint and matching ticks on its two halves.](figures/nine_diagonal.svg)

_Figure 4: The Collection $(A,C)$._

Now pair B and D. Where do we put the second mark?

![The orange midpoint of BD surrounds the blue midpoint of AC.](figures/nine_diagonals.svg)

_Figure 5: The two diagonal midpoints at the same place._

The diagonals bisect each other. That's the familiar test for a parallelogram.
In our language, $(A,C)$ and $(B,D)$ are **indistinguishable**. They give the
same answer to every Similarity question we can ask them both.

Do we have to ask both Collections every question they can answer to see if we
can tell them apart?

Here's a shortcut we'll use again. Take the two Collections together. Is $(A,C)$
more similar to $(B,D)$ or to $((A,C),(B,D))$?

![On the left the mark for ((A,C),(B,D)) is halfway between (A,C) and (B,D). On the right all three marks coincide.](figures/nine_coincide.svg)

_Figure 6: Separate and coincident marks for $(A,C)$ and $(B,D)$._

If the blue and orange marks are even a little way apart, the green mark is only
half as far from the blue one as the orange one is. A tie means all three marks
coincide.

**Parallelogram**: The quadrilateral ABCD is a parallelogram exactly when
$(A,C)$ is equally similar to $(B,D)$ and $((A,C),(B,D))$.

We can ask this question under
[Participation](../space/space_from_reason_alone.md#28-participation). Pick A
from $(A,C)$, B from $(B,D)$ and C from $((A,C),(B,D))$. We have three distinct
participants and can pick a different individual from each.

## 3. Displacement and Translation

<!-- keep-instructions-with-figures -->

I took a step from A to B. You start at C. Where would the very same step take
you?

![A blue arrow goes from A to B. C is above and to the right of A.](figures/nine_shift.svg)

_Figure 7: One step and a second starting point._

Pair my destination with your starting point. That gives us $(B,C)$.

![A segment joins B to C. A dashed segment joins A to the mark for (B,C).](figures/nine_shift_mid.svg)

_Figure 8: The mark for $(B,C)$ halfway between B and C._

Now go from A to the mark for $(B,C)$ and keep going just as far again. Call the
endpoint D.

![The dashed line AD and the orange line BC meet at their common midpoint. Blue arrows go from A to B and from C to D.](figures/nine_shift_end.svg)

_Figure 9: The two steps AB and CD._

Notice which letters changed places since Figure 5. This time we want $(A,D)$
and $(B,C)$ to be indistinguishable.

**Equal Displacements**: The step from A to B is the same as the step from C to
D exactly when $(A,D)$ is equally similar to $(B,C)$ and $((A,D),(B,C))$.

The translation that takes A to B takes C to D. The two blue arrows point the
same way and have the same length. The test works even when the four points
happen to lie on one line.

In the example above, we can first put an individual point halfway between B and
C and then
[extend the line](../space/space_from_reason_alone.md#13-the-one-dimensional-ruler-extending-and-subdividing-the-1d-line)
from A through that point. At either step we use the point already there if we
have one.

## 4. Centroids

<!-- keep-instructions-with-figures -->

Alice, Bob and Carol each propose a meeting place. We want the center of gravity
of their three proposals. Pair Alice with Bob and then pair their committee with
Carol. What's wrong?

Carol gets half the say. Alice and Bob each get a quarter.

Try something odd. Give the fourth vote to the very meeting place G we're
considering. Pair A with B and C with G.

![A bar divided into equal quarters for A, B, C and G. Brackets group the first two and the last two.](figures/nine_shares.svg)

_Figure 10: The four shares in $((A,B),(C,G))$._

If G was already the balance point, adding another weight right there should
leave it alone. So G and the four votes taken together should be
indistinguishable. We can use the shortcut from Section 2 again.

**Centroid**: G is the centroid of triangle ABC exactly when G is equally
similar to $((A,B),(C,G))$ and $(G,((A,B),(C,G)))$.

![G lies halfway along the green segment joining the marks for (A,B) and (C,G).](figures/nine_balance.svg)

_Figure 11: G between the two committees._

Look up the line from $(A,B)$ to C. The first step takes us to G. An equal step
takes us to $(C,G)$. How far is it from there to C? Exactly one more step!

So G is two thirds of the way from C to the opposite midpoint. And we can pair
those four votes any way we like. Try pairing G with Alice or Bob instead.

![Three segments run from the corners of ABC to the midpoints of the opposite sides. They cross at G.](figures/nine_medians.svg)

_Figure 12: The three medians of a triangle._

We've found the **centroid**. To place G from scratch, first put a point halfway
between A and B. Then use the
[construction of thirds](../space/space_from_reason_alone.md#appendix-a-how-do-i-get-thirds-in-a-single-dimension)
to go a third of the way from that point toward C.

The same trick works for any finite number of proposals. Fill the empty places
in the next power of two with references to G. Pair everything in equal rounds,
keeping a participant whenever two references name it. In the drawing, adding
any number of weights at G leaves the average at G exactly when the original
average was G.

## 5. Convex Hulls

<!-- keep-instructions-with-figures -->

Suppose A, B and C all favor the same one of two proposals. Could P favor the
other one?

![A point P in the shaded interior of triangle ABC.](figures/nine_hull.svg)

_Figure 13: P inside triangle ABC._

Try drawing a straight line that puts all three corners on one side and P on the
other. You can't. Yet every question with two different marks divides the page
just that way. The line of ties runs halfway between the marks, perpendicular to
the segment joining them.

Here's a different P. Ask everyone whether they favor $(B,C)$ or $((B,C),P)$.

![A, B and C are on the blue side of a dashed line. P is on the orange side. The mark for ((B,C),P) is halfway between the mark for (B,C) and P.](figures/nine_separate.svg)

_Figure 14: The line of ties between $(B,C)$ and $((B,C),P)$._

A, B and C favor $(B,C)$. P favors $((B,C),P)$.

Imagine stretching a rubber band around a set of pins. The band and everything
inside it give us the **convex hull**. For two pins it's just the segment
between them. For four pins in three dimensions it can be a solid tetrahedron.

**Convex Hull**: P belongs to the convex hull of the pins exactly when P favors
the same Collection as the pins every time they all strictly favor one
Collection over another. We use only questions P and all the pins can answer.

Why can we always catch an outside point? In the drawing, find the spot on the
hull closest to P. Imagine looking straight at P from there. Every pin is beside
you or behind you. If any pin were even a little way ahead, you could get closer
to P by taking a small step toward that pin. So walking halfway to P takes you
farther from every pin.

We may have no Entity at that closest spot. But every spot in the hull is a
weighted average of the pins. We can approximate those weights with
[finite Collections](../space/formalized.md#13-proof-of-the-list-description-and-the-domain-test)
by dividing the votes into halves, quarters, eighths and so on. Use every pin,
giving some a tiny share if necessary. Once we have a Collection close enough to
the spot, pair it with P as we did in Figure 14. Since all the preferences were
strict and there are only finitely many pins, they still all favor the original
Collection, and P favors the pair.

This is a proof about all finite Collections. We haven't asked the Observer to
keep trying questions forever to certify that P is inside.

## 6. Voronoi Diagrams

<!-- keep-instructions-with-figures -->

Here are three fire stations and the houses they serve. For simplicity the
trucks can travel in a straight line.

![Three rings labeled A, B and C among dots for houses. Two houses are labeled P and Q.](figures/nine_towns.svg)

_Figure 15: Three stations and their neighborhood._

First let each house choose between A and B.

![The houses to the left of a vertical dashed line are blue. Those to the right are orange. P and Q lie on the line.](figures/nine_two_sites.svg)

_Figure 16: Houses nearer A, houses nearer B and two ties._

P and Q give exactly the same answer. Now ask each house to compare its nearest
station so far with C. If it had a tie, either one will do.

![Three colored regions meet at Q. P is on the boundary between the blue and orange regions. Segments join Q to all three stations.](figures/nine_voronoi.svg)

_Figure 17: The three regions of the Voronoi diagram._

P still has a choice of two stations. Q has a choice of three.

We can choose any set of points to play the role of the fire stations. We call
those points **sites**.

**Voronoi Region**: A point P distinct from the sites belongs to the Voronoi
region of A exactly when P is never more similar to any other site than to A.

Each site belongs to its own region. In Figure 17, P belongs to the regions of A
and B. Q belongs to all three.

## 7. The Nine-Point Circle

<!-- keep-instructions-with-figures -->

Drop a perpendicular from each corner of this triangle to the opposite side.
These are the three **altitudes**. Suppose we have a point H where they meet,
the **orthocenter**.

![Three green altitudes of an acute triangle ABC cross at H.](figures/nine_heights.svg)

_Figure 18: The three altitudes and H._

Now forget about the sides for a moment. We have just four individuals, A, B, C
and H. Pair them up every possible way.

![Blue marks label the midpoints of AB, BC and AC. Purple marks label the midpoints of AH, BH and CH.](figures/nine_six_pairs.svg)

_Figure 19: The six two-member Collections._

Take all four individuals together with equal shares. The resulting Collection
$((A,B),(C,H))$ is equally similar to all six pairs.

Let's see why. Leave out $(B,C)$ and $(A,H)$ for a moment. Join the other four
marks.

![The marks for (A,B), (A,C), (C,H) and (B,H) form a rectangle. Its diagonals meet at the mark for ((A,B),(C,H)).](figures/nine_mid_rectangle.svg)

_Figure 20: Four of the six marks and their center $((A,B),(C,H))$._

Starting at $(A,B)$, one blue side runs parallel to BC and the other parallel to
AH. They're half-size copies of those segments. Since AH is perpendicular to BC,
we have a rectangle.

The two diagonals give us $((A,B),(C,H))$ and $((A,C),(B,H))$ as their
midpoints. Each gives A, B, C and H a quarter of the say. So they are the same
Collection, and its mark is equally far from all four corners. Choose a
different altitude and we get another rectangle with the same center and two
corners in common. That puts all six marks on one circle.

![The green circle through the six midpoints has its center halfway from H to O.](figures/nine_six_circle.svg)

_Figure 21: Six marks on a circle centered at the mark for $((A,B),(C,H))$._

There's another way to locate the center. Draw the circle through A, B and C and
call its center O. Shrink that circle halfway toward H.

![A large gray circle through A, B and C surrounds a green circle through the three purple midpoints. The orange segment from H to O passes through the center of the green circle.](figures/nine_shrink.svg)

_Figure 22: The original circle and its half-size copy._

A goes to $(A,H)$, B to $(B,H)$ and C to $(C,H)$. Those three marks determine
our green circle, so its center is halfway from O to H.

We were promised _nine_ points. Look where each altitude hits its side.

![Three orange dots at the feet of the altitudes join the six midpoints on the circle. The diameter from (C,H) to (A,B) is blue.](figures/nine_nine_circle.svg)

_Figure 23: The nine-point circle and the right angle at F._

At F the two orange segments form a right angle. The blue segment opposite that
angle is a diameter. So F lies on the circle by the very first test in this
paper. The other two altitudes give us the last two points of the
[nine-point circle](https://mathworld.wolfram.com/Nine-PointCircle.html).

**Nine-Point Circle**: Let H be the orthocenter of triangle ABC, distinct from
its corners. Then $((A,B),(C,H))$ is equally similar to all six pairs we can
form from A, B, C and H. If F is a point at the foot of any of the three
altitudes, $((A,B),(C,H))$ is equally similar to F and $(A,B)$.

We drew the nine locations using just A, B, C and H. If we want to ask about F
as an individual, we have to have a point there.

## 8. Radon's Theorem and Affine Dimension

<!-- keep-instructions-with-figures -->

Four people have each suggested a meeting place. I'd like to offer two
alternatives so that A and D strictly favor one, and B and C strictly favor the
other. In this example I can just offer $(A,D)$ and $(B,C)$.

![Blue A and D lie to the left of the bisector of the two proposals. Orange B and C lie to the right.](figures/nine_split.svg)

_Figure 24: A and D on one side, B and C on the other._

Keep everyone's suggestions exactly where they are. Now I want A and C against B
and D. I can offer _any_ two Collections I like. Can I do it?

![A blue segment AC crosses an orange segment BD inside the quadrilateral.](figures/nine_crossing.svg)

_Figure 25: The two segments AC and BD._

Where would the crossing go? The entire blue segment would have to be on one
side of the line of ties and the entire orange segment on the other. They share
a spot. We don't need an individual at that spot to see the contradiction in the
drawing.

What if the four don't form a quadrilateral?

![The orange point D lies in the blue triangle ABC.](figures/nine_inside.svg)

_Figure 26: One proposal inside the triangle of the other three._

Now try getting A, B and C to agree against D. We saw in Section 5 why that's
impossible.

How many ways can four people disagree about two proposals? Let's count only
answers where nobody ties and each proposal has at least one supporter. We only
care who agrees with whom, so reversing the order of the proposals makes no
difference.

Any one of the four can disagree with the other three. Or we can have two
against two, in which case we just have to say who agrees with A.

![The top row shows each person alone against the other three. The bottom row shows A and B against C and D, A and C against B and D, and A and D against B and C.](figures/nine_agreement_patterns.svg)

_Figure 27: The seven patterns of disagreement among A, B, C and D._

Look at the bottom row. Figure 24 gave us the pattern on the right. Figure 25
showed why we can't get the one in the middle with those same four points. In
Figure 26 it's the last pattern in the top row that's impossible.

What do Figures 25 and 26 have in common? The convex hulls of the two groups
meet.
[Radon's theorem](https://ti.inf.ethz.ch/ew/courses/Geo20/lecture/gca20-5.pdf)
says that we can always find two such groups among four points in a plane.
Here's what it says in our language, in any number of dimensions.

**Radon's Theorem**: Take any $d+2$ points in $d$ dimensions. We can always
divide them into two nonempty groups such that no two Collections can make every
point in one group more similar to the first Collection and every point in the
other group more similar to the second.

Go back to the four points in Figure 24. Can we get all six of the other
patterns? Yes. In each case the two groups have disjoint convex hulls.

To see why that's enough, find the two closest spots, one on each hull. If we
could offer those two spots as meeting places, everybody would strictly favor
their own group's proposal. As in Section 5, we can get close enough with finite
Collections to preserve every answer. We can even give each person a small share
in both Collections so that everybody can answer the question.

So if we know the four points form a convex quadrilateral, we can find the
missing pattern just by asking questions. Try all pairs of Collections made from
those four points, starting with the simplest. As soon as we've seen six
different patterns, we know which one is impossible. Each of the six occurs for
some finite pair of Collections, so we'll finish.

Now take just A, B and C from Figure 24. Can we get _every_ pattern of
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

**Affine Dimension**: Start with a set of at least two points. Select three or
more of them. However we divide the selected points into two nonempty groups,
can we form two Collections from those points so that every point in one group
strictly favors the first Collection and every point in the other group strictly
favors the second? The affine dimension of the set is one less than the largest
number of points for which we can do this. If no such selection exists, the
dimension is one.

For example, in Figure 24 we can get every pattern among three of the points,
but only six of the seven among all four. So those four points require exactly
two dimensions.

Why does the rule work in general? Radon's theorem tells us why we can't have
$d+2$ independent points in $d$ dimensions. If our points require $d$
dimensions, we can pick $d+1$ of them that span those dimensions. They form a
_simplex_, a triangle in two dimensions, a tetrahedron in three, and so on.
Every spot in a simplex has a unique set of shares in its corners. So two groups
with no corners in common can't have a spot in both their convex hulls.

What does a third dimension give our four people?

It gives them another way to disagree.

## 9. Orthocentric Tetrahedra

<!-- keep-instructions-with-figures -->

Put A, B, C and D at the corners of a tetrahedron. Look again at the two
segments that crossed in Figure 25.

![A tetrahedron ABCD with the hidden edge AC dashed. The dashed edge passes behind BD.](figures/nine_tetra.svg)

_Figure 28: The opposite edges AC and BD of tetrahedron ABCD._

AC now passes behind BD. The two edges have no point in common. So we can get A
and C to agree against B and D. That was the missing pattern in Figure 24. Now
we can get all seven.

Let's do what we did for the nine-point circle. Pair the four corners every
possible way. Join the marks for opposite edges. Each segment has the same
midpoint, the mark for $((A,B),(C,D))$.

![Three colored segments connect the midpoints of AB and CD, AC and BD, and AD and BC. They meet at the mark for ((A,B),(C,D)).](figures/nine_tetra_pairs.svg)

_Figure 29: The six edge midpoints and the mark for $((A,B),(C,D))$._

Ask $((A,B),(C,D))$ whether it favors $(A,B)$ or $(A,C)$. Then ask it whether it
favors $(A,B)$ or $(A,D)$. Suppose we get two ties.

We've picked one end of each colored segment. The common midpoint is equally far
from those three ends, so it's equally far from all six. Take just the blue and
purple segments and join their ends.

![A blue quadrilateral inside the tetrahedron and a face-on view of the same rectangle. Its diagonals meet at the mark for ((A,B),(C,D)).](figures/nine_tetra_rectangle.svg)

_Figure 30: Four edge midpoints seen from two directions._

The diagonals bisect each other, so we have a parallelogram. They're also equal,
so it's a rectangle. Its sides run parallel to AD and BC. Those two edges never
meet, yet their directions are perpendicular!

The other two choices of colored segments do the same for the other two pairs of
opposite edges. This is precisely the condition for an
[orthocentric tetrahedron](https://demonstrations.wolfram.com/TwoConditionsForATetrahedronToBeOrthocentric/).
Drop a perpendicular from each corner to the plane of the opposite face.

![Four perpendiculars, each from a different vertex to the opposite face, meet at H.](figures/nine_tetra_heights.svg)

_Figure 31: The four altitudes through H._

**Orthocentric Tetrahedron**: If $((A,B),(C,D))$ is equally similar to $(A,B)$,
$(A,C)$ and $(A,D)$, then the four altitudes of tetrahedron ABCD meet at one
point.

In a triangle the altitudes always meet. In a tetrahedron they can miss one
another. Our two ties force all four through a single spot. Neither question
mentioned an altitude.
