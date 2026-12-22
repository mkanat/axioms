# Seven Questions About Geometry

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

_December 22, 2026_

## Abstract

We show how to use the axioms from
[Space From Reason Alone](../space/space_from_reason_alone.md) to express seven
common geometric concepts:

- **Angles**: If $(A,C)$ is more similar to A than to B, the angle is acute. If
  $(A,C)$ is equally similar to A and B, the angle is right. If $(A,C)$ is more
  similar to B than to A, the angle is obtuse.
- **Parallelogram**: The quadrilateral ABCD is a parallelogram exactly when
  $(A,C)$ is equally similar to $(B,D)$ and $((A,C),(B,D))$.
- **Equal Displacements**: The step from A to B is the same as the step from C
  to D exactly when $(A,D)$ is equally similar to $(B,C)$ and $((A,D),(B,C))$.
- **Centroid**: G is the centroid of triangle ABC exactly when G is equally
  similar to $((A,B),(C,G))$ and $(G,((A,B),(C,G)))$.
- **Convex Hull**: P belongs to the convex hull of the pins exactly when P
  favors the same Collection as the pins every time they all strictly favor one
  Collection over another. We use only questions P and all the pins can answer.
- **Voronoi Region**: A point P distinct from the sites belongs to the Voronoi
  region of A exactly when P is never more similar to any other site than to A.
- **Orthocentric Tetrahedron**: If $((A,B),(C,D))$ is equally similar to
  $(A,B)$, $(A,C)$ and $(A,D)$, then the four altitudes of tetrahedron ABCD meet
  at one point.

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

## 7. Orthocentric Tetrahedra

<!-- keep-instructions-with-figures -->

In a triangle, the three altitudes always meet at one point. What about a
tetrahedron? From each corner, drop a perpendicular to the plane of the opposite
face. These four **altitudes** can miss one another. How can we tell whether
they meet?

![A tetrahedron ABCD with the hidden edge AC dashed. The dashed edge passes behind BD.](figures/nine_tetra.svg)

_Figure 18: The opposite edges AC and BD of tetrahedron ABCD._

Pair the four corners every possible way. Now join the marks for opposite edges,
like $(A,C)$ and $(B,D)$. At the midpoint of that segment, A, B, C and D each
have a quarter of the say. Whichever pair of opposite edges we choose, we get
the same Collection, $((A,B),(C,D))$.

![Three colored segments connect the midpoints of AB and CD, AC and BD, and AD and BC. They meet at the mark for ((A,B),(C,D)).](figures/nine_tetra_pairs.svg)

_Figure 19: The six edge midpoints and the mark for $((A,B),(C,D))$._

Ask $((A,B),(C,D))$ whether it favors $(A,B)$ or $(A,C)$. Then ask it whether it
favors $(A,B)$ or $(A,D)$. Suppose we get two ties.

We've picked one end of each colored segment. The common midpoint is equally far
from those three ends, so it's equally far from all six. Take just the blue and
purple segments and join their ends.

![A blue quadrilateral inside the tetrahedron and a face-on view of the same rectangle. Its diagonals meet at the mark for ((A,B),(C,D)).](figures/nine_tetra_rectangle.svg)

_Figure 20: Four edge midpoints seen from two directions._

The diagonals bisect each other, so we have a parallelogram. They're also equal,
so it's a rectangle. Its sides run parallel to AD and BC. Those two edges never
meet, yet their directions are perpendicular!

The other two choices of colored segments do the same for the other two pairs of
opposite edges. This is precisely the condition for an
[orthocentric tetrahedron](https://demonstrations.wolfram.com/TwoConditionsForATetrahedronToBeOrthocentric/).

![Four perpendiculars, each from a different vertex to the opposite face, meet at H.](figures/nine_tetra_heights.svg)

_Figure 21: The four altitudes through H._

**Orthocentric Tetrahedron**: If $((A,B),(C,D))$ is equally similar to $(A,B)$,
$(A,C)$ and $(A,D)$, then the four altitudes of tetrahedron ABCD meet at one
point.

Neither question mentioned an altitude.
