# Nine Questions About Geometry

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

_December 22, 2026_

## Abstract

One Similarity question tells us whether an angle is acute, right or obtuse. Two
ties can force the four altitudes of a tetrahedron to meet. In between, we'll
see how to give three people equal say by pairing them up, and what the number
of dimensions has to do with how people can disagree.

## 1. How wide is the angle?

<!-- keep-instructions-with-figures -->

Here's a triangle. I'd like to know whether the angle at B is a right angle. Who
should I ask?

![A triangle with a dashed segment from B to the midpoint of AC.](figures/nine_angle.svg)

_Figure 1: Triangle ABC and the mark for $(A,C)$._

In [Space From Reason Alone](../space/space_from_reason_alone.md) we can take A
and C together as a **Collection**, written $(A,C)$. We can ask the Collection a
question just as we would ask an individual point.

**Is $(A,C)$ more similar to A or to B?**

The
[Euclidean Representation Theorem](../space/space_from_reason_alone.md#371-the-euclidean-representation-theorem)
lets us draw the answers. More similar means closer. Equally similar means
equally far away. We'll call that a **tie**. The mark for a Collection is
halfway between the marks for its two members.

So draw a circle around $(A,C)$ through A. Where's B?

![A circle with diameter AC passes through B. A small square marks the angle at B.](figures/nine_diameter.svg)

_Figure 2: A, B and C on the same circle._

Here we got a tie. By Thales's theorem the angle at B is a right angle. What
would the other two answers look like?

![In three triangles with the same base AC, the orange segment from the midpoint to B is longer than, equal to and shorter than half the base.](figures/nine_angles.svg)

_Figure 3: An acute angle, a right angle and an obtuse angle at B._

Read from left to right. If $(A,C)$ favors A, the angle is acute. If it ties A
and B, the angle is right. If it favors B, the angle is obtuse.

We'll use the same convention throughout. The drawings can show us a whole
circle even if we have only three points. Drawing the circle creates no new
Entities. Even the green mark in Figure 1 just stands for a Collection we can
already ask about.

## 2. Is it a parallelogram?

<!-- keep-instructions-with-figures -->

Take four corners in order around a quadrilateral. Pair the opposite corners A
and C.

![The blue diagonal AC has a dot at its midpoint and matching ticks on its two halves.](figures/nine_diagonal.svg)

_Figure 4: The Collection $(A,C)$._

Now pair B and D. Where do we put the second mark?

![The orange midpoint of BD surrounds the blue midpoint of AC.](figures/nine_diagonals.svg)

_Figure 5: The two diagonal midpoints at the same place._

**The quadrilateral is a parallelogram exactly when $(A,C)$ and $(B,D)$ are
indistinguishable.** That means they give the same answer to every Similarity
question we can ask them both. In the drawing their marks coincide. That's the
familiar rule that the diagonals bisect each other.

Do we have to ask both Collections every question they can answer to see if we
can tell them apart?

Here's a shortcut we'll use again. Call the two Collections X and Y. Ask X
whether it's more similar to Y or to $(X,Y)$.

![On the left the mark for (X,Y) is halfway between X and Y. On the right all three marks coincide.](figures/nine_coincide.svg)

_Figure 6: Separate and coincident marks for X and Y._

If the marks are even a little way apart, the Collection is only half as far
from X as Y is. **A tie means the two marks coincide.**

We can ask this question under
[Participation](../space/space_from_reason_alone.md#28-participation). Pick A
from X, B from Y and C from $(X,Y)$. We have three distinct participants and can
pick a different individual from each.

## 3. How do I take the same step somewhere else?

<!-- keep-instructions-with-figures -->

I took a step from A to B. You start at C. Where would the very same step take
you?

![A blue arrow goes from A to B. C is above and to the right of A.](figures/nine_shift.svg)

_Figure 7: One step and a second starting point._

Pair my destination with your starting point. Let's call that mark M.

![A segment joins B to C. A dashed segment joins A to its midpoint M.](figures/nine_shift_mid.svg)

_Figure 8: M halfway between B and C._

Now go from A to M and keep going just as far again. Call the endpoint D.

![The dashed line AD and the orange line BC meet at their common midpoint M. Blue arrows go from A to B and from C to D.](figures/nine_shift_end.svg)

_Figure 9: The two steps AB and CD._

Notice which letters changed places since Figure 5. The steps from A to B and
from C to D are **the same displacement** exactly when $(A,D)$ and $(B,C)$ are
indistinguishable. That's a translation. The two blue arrows are parallel, point
the same way and have the same length. The test works even when the four points
happen to lie on one line.

In the example above, we can first mark M with an individual point and then
[extend the line](../space/space_from_reason_alone.md#13-the-one-dimensional-ruler-extending-and-subdividing-the-1d-line)
through M. At either step we use the point already there if we have one.

## 4. How do we give three people equal say?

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
leave it alone. So ask whether **G and $((A,B),(C,G))$ are indistinguishable**.
We can use the shortcut from Section 2 with G as X.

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

## 5. Is P inside?

<!-- keep-instructions-with-figures -->

Suppose A, B and C all favor the same one of two proposals. Could P favor the
other one?

![A point P in the shaded interior of triangle ABC.](figures/nine_hull.svg)

_Figure 13: P inside triangle ABC._

Try drawing a straight line that puts all three corners on one side and P on the
other. You can't. Yet every question with two different marks divides the page
just that way. The line of ties runs halfway between the marks, perpendicular to
the segment joining them.

Here's a different P. Let U be $(B,C)$ and V be $(U,P)$. Ask everyone whether
they favor U or V.

![A, B and C are on the blue side of a dashed line. P is on the orange side. U is halfway between B and C, and V is halfway between U and P.](figures/nine_separate.svg)

_Figure 14: The line of ties between U and V._

A, B and C favor U. P favors V.

Imagine stretching a rubber band around a set of pins. The band and everything
inside it give us the **convex hull**. For two pins it's just the segment
between them. For four pins in three dimensions it can be a solid tetrahedron.

**P belongs to the convex hull exactly when P shares every strict preference
that all the pins have in common.** We use questions they can all answer.

Why can we always catch an outside point? In the drawing, find the spot on the
hull closest to P. Imagine looking straight at P from there. Every pin is beside
you or behind you. If any pin were even a little way ahead, you could get closer
to P by taking a small step toward that pin. So walking halfway to P takes you
farther from every pin.

We may have no Entity at that closest spot. But every spot in the hull is a
weighted average of the pins. We can approximate those weights with
[finite Collections](../space/formalized.md#13-proof-of-the-list-description-and-the-domain-test)
by dividing the votes into halves, quarters, eighths and so on. Use every pin,
giving some a tiny share if necessary. Put U close enough to the spot and let V
be $(U,P)$. Since all the preferences were strict and there are only finitely
many pins, they still all favor U, and P favors V.

This is a proof about all finite Collections. We haven't asked the Observer to
keep trying questions forever to certify that P is inside.

## 6. Which station is closest?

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

The houses for which A is at least as good as every other station belong to A's
**Voronoi region**. A house can belong to more than one region. Drawing the
entire map just shows how the same questions would sort houses anywhere on the
page.

## 7. Where are the nine points?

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

Take all four individuals together with equal shares. Call the result
$N=((A,B),(C,H))$. Here's the surprise. **N is equally similar to all six
Collections.**

Let's see why. Leave out $(B,C)$ and $(A,H)$ for a moment. Join the other four
marks.

![The marks for (A,B), (A,C), (C,H) and (B,H) form a rectangle. Its diagonals meet at N.](figures/nine_mid_rectangle.svg)

_Figure 20: Four of the six marks and their center N._

Starting at $(A,B)$, one blue side runs parallel to BC and the other parallel to
AH. They're half-size copies of those segments. Since AH is perpendicular to BC,
we have a rectangle.

Its diagonals both give N as their midpoint. Each gives A, B, C and H a quarter
of the say. So N is equally far from all four corners. Choose a different
altitude and we get another rectangle with the same center and two corners in
common. That puts all six marks on one circle.

![The green circle through the six midpoints has its center N halfway from H to O.](figures/nine_six_circle.svg)

_Figure 21: Six marks on a circle centered at N._

There's another way to locate N. Draw the circle through A, B and C and call its
center O. Shrink that circle halfway toward H.

![A large gray circle through A, B and C surrounds a green circle through the three purple midpoints. The orange segment from H to O passes through N.](figures/nine_shrink.svg)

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

We drew the nine locations using just A, B, C and H. If we want to ask F a
question as an individual, we have to have a point there.

## 8. Can we get any split we want?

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

Now try getting A, B and C to agree against D. That's exactly the question we
answered in Section 5.

[Radon's theorem](https://ti.inf.ethz.ch/ew/courses/Geo20/lecture/gca20-5.pdf)
says that among any $d+2$ points in $d$ dimensions we can divide the points into
two nonempty groups whose convex hulls meet. In our language, **there's always
at least one split that no Similarity question can produce by strict
preferences.**

The converse is useful too. Whenever the two hulls are disjoint, take the
closest pair of spots, one on each hull. The plane halfway between them
separates the groups strictly. As in Section 5, we can approximate both spots by
finite Collections closely enough to preserve every answer. We can even give
everyone a small share in both proposals, so everyone can answer.

That gives us a way to recognize dimension. In a universe with at least three
individuals, take the largest set of individuals for which **every** split into
two nonempty groups occurs for some question. Subtract one from its size. That's
the dimension of the smallest Euclidean space in which we can draw the whole
system.

Why? Radon gives the upper bound. For the other direction, choose $d+1$ corners
spanning $d$ dimensions, like the three corners of a triangle or the four
corners of a tetrahedron. Every spot in their hull has a unique list of shares
in those corners. Two disjoint groups of corners therefore have disjoint hulls.
We can get every split.

## 9. What do two ties tell us about a tetrahedron?

<!-- keep-instructions-with-figures -->

Here's a way to get all seven splits of four people. Give them the four corners
of a tetrahedron.

![A tetrahedron ABCD with the hidden edge AC dashed.](figures/nine_tetra.svg)

_Figure 27: Four points spanning three dimensions._

Let's do what we did for the nine-point circle. Pair the four corners every
possible way. Join the marks for opposite edges. Each segment has the same
midpoint, $G=((A,B),(C,D))$.

![Three colored segments connect the midpoints of AB and CD, AC and BD, and AD and BC. They meet at G.](figures/nine_tetra_pairs.svg)

_Figure 28: The six edge midpoints and G._

Ask G whether it favors $(A,B)$ or $(A,C)$. Then ask G whether it favors $(A,B)$
or $(A,D)$. Suppose we get **two ties**.

We've picked one end of each colored segment. G is equally far from those three
ends, so it's equally far from all six. Take just the blue and purple segments
and join their ends.

![A blue quadrilateral inside the tetrahedron and a face-on view of the same rectangle. Its diagonals meet at G.](figures/nine_tetra_rectangle.svg)

_Figure 29: Four edge midpoints seen from two directions._

The diagonals bisect each other, so we have a parallelogram. They're also equal,
so it's a rectangle. Its sides run parallel to AD and BC. Those two edges never
meet, yet their directions are perpendicular!

The other two choices of colored segments do the same for the other two pairs of
opposite edges. This is precisely the condition for an
[orthocentric tetrahedron](https://demonstrations.wolfram.com/TwoConditionsForATetrahedronToBeOrthocentric/).
Drop a perpendicular from each corner to the plane of the opposite face.

![Four perpendiculars, each from a different vertex to the opposite face, meet at H.](figures/nine_tetra_heights.svg)

_Figure 30: The four altitudes through H._

In a triangle the altitudes always meet. In a tetrahedron they can miss one
another. Our two answers from G force all four through a single spot. Neither
question mentioned an altitude.
