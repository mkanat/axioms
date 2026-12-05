# Space From Any Triangle

Max Kanat-Alexander

December 4, 2026

## Abstract

You can build space exactly as we experience it (with orientation, dimension,
distance, and scale) from any set of three initial points.

## 1. A Relative Universe

To start off with, we must imagine that there is nothing. No space, nothing to
look at, nowhere to look _from_. Then, we have a single point:

![A single point with no dimension](figures/single_point.svg)

_Figure 1: A single point, with no dimension._

This is not very useful or interesting. We need a second point to start to be
able to reason about anything. When there is no space, what is a “second point?”
The simple definition of a second point is: **A second point is not the first
point.** We don’t know anything about its relationship to the first point except
that they are _different._

![Two points that are not each other](figures/two_points.svg)

_Figure 2: Two points that are not each other._

Specifically, this gives us two rules:

1. **Non-Coincidence:** Any two points that exist in the same universe have a
   difference.
2. **Comparability:** The difference between any two points in the same universe
   can be known.

As an interesting side note, that also gives us a definition of “a universe,”
because two points that _cannot_ be compared would live in different universes.
(And the corollary, “two universes cannot be compared.”)

One could go on happily adding more points to this universe and simply saying
that points simply _are_ different from each other. With no way to distinguish
_how_ different, you would simply have an equality of differences: all
differences are just “these two particles are different.” However, you would not
be able to define space as we experience it in the physical universe that way.
You could express an equilateral triangle in two dimensions, and an equilateral
pyramid in three dimensions, but all additional points would force you into
higher dimensions. That’s a fun thought experiment, but not helpful if our goal
is to describe anything that could actually be built in the physical universe.
There is also very little that is _creatable_ with pure equalities---you can
build exactly _one_ static universe out of any set of points.

Thus, we must be able to ask: _how_ different are two points? This requires at
least three points, which we can refer to as A, B, and C for the sake of
convenience. We can say that A and B have some difference, which we will call
AB. B and C have some difference, which we will call BC.

![Two differences AB and BC where AB is less than BC](figures/two_differences.svg)

_Figure 3: Two differences._

In Figure 3 we see a situation in which B and C are _more_ different than A and
B are. We can say AB < BC, as a shorthand. Since BC > AB and AB < BC say the
same thing, we just picked < arbitrarily. We could also have two differences
that are equal, and could say BC = AB.

Now, remember that we said that _all_ points had to be comparable. So there
_must_ be some AC as well, and it must have some relationship to the comparisons
of AB and BC. We can no longer simply say any difference just “exists,” it must
_always_ have some relationship to other differences that is logically
consistent with those other differences. This gives us our next axiom:

**Ordering:** The differences in a universe can be ranked from most to least in
exactly one way (with ties allowed).

This gives us five possible relationships for our points:

- AB = BC = AC
- AB < BC < AC
- AB = BC < AC
- AB < BC = AC
- BC < AB = AC

If we were to draw those out as triangles, they would be:

![Triangles representing each possible set of inequalities](figures/triangle_inequalities.svg)

_Figure 4: Triangles representing each possible set of inequalities._

However, we don’t really have space yet, we just have relationships. An
intuitive way to think about these relationships is imagining you have three
people, Alice, Bob, and Charlie, and you want to compare their heights. You can
say:

- **AB = BC = AC:** Alice, Bob, and Charlie are all equal heights
- **AB < BC < AC:** Alice is shorter than Bob, and Bob is shorter than Charlie
- **AB = BC < AC:** Alice and Bob are the same height, but shorter than Charlie
- **AB < BC = AC:** Alice is shorter than Bob and Charlie, who are both the same
  height.
- **BC < AB = AC:** Bob is shorter than Alice and Charlie, who are both the same
  height.

![Three height analogy examples for Alice (AB), Bob (BC), and Charlie (AC): AB = BC = AC, AB < BC < AC, and AB = BC < AC](figures/height_analogy.svg)

_Figure 5: Three examples of the height analogy for Alice (AB), Bob (BC), and
Charlie (AC)._

However, knowing Alice is shorter than Bob and Bob is shorter than Charlie does
not tell us whether all three are nearly the same height or Charlie towers over
the other two.

To solve this, we have to build up a series of concepts. But first, a cautionary
tale.

## 2. The Temptation of Excess

Many philosophers start off reasoning about space by making an assumption: if
you can determine the difference between two points, you can also compare two
_differences_. After all, look at Figure 3 above. You personally can obviously
see that the two sets of two points are different distances apart.

In fact, this is how ancient Greek mathematicians built up the concepts of
geometry. Let's talk through this, and then I will cover a fatal flaw in its
logic if we want to _invent_ space.

To start, look back at the two lines in Figure 3. _How_ different are those two
differences? We simply know that one is more different than the other. All we
can say is that they have some knowable difference.

So, Greek mathematicians invented a concept called **Excess:** If AB and BC are
two differences, where BC is more different than AB, then BC - AB is the
difference (or “excess”) between their differences. (If BC = AB, there is no
difference between their differences.)

To really understand this, we need three differences: AB, BC, and AC. If we have
AB < BC < AC, that gives us three possible excesses: BC - AB, AC - BC, and AC -
AB. Note that an excess can also be nothing, because two differences can be
equal, so some of those might logically be 0. With AB < BC < AC, there are three
valid rankings of excesses:

1. BC − AB = AC − BC < AC − AB
2. BC − AB < AC − BC < AC − AB
3. AC − BC < BC − AB < AC − AB

![Three excess rankings for AB < BC < AC shown as points A, B, C on a line](figures/excess_rankings_on_line.svg)

_Figure 6: What each of these excess relationships would look like on an
imaginary line._

The first one gives us an exact 1/3 position for B, closer to A than C. Then we
can see the range of locations that B can be for the other two. Interestingly,
the second one gives us the idea "1/3 of the line between A and the midpoint of
A and C" (which is 1/6 of the line) and the third one gives us the idea of "2/3
of the line between A and the midpoint of A and C" (which is 2/6, or 1/3, of the
line).

### 2.1 So what's wrong with Excess?

So wow, this seems really useful! However, as I mentioned, there is a flaw in
how it is used: it requires reasoning about points that do not yet exist. In our
above examples, imagine I start off with just points A and C, and all I know is
that they are different from each other. Now I create B. At the moment of its
creation, how do I specify its difference from A and C? Let's walk through the
logical process:

1. I create B. By this act, I know that B is different from A and C.
2. I say how different B is from A and C.
3. _Only now_ do the differences BC and AB exist.
4. _Only now_ can I compare BC and AB to AC.
5. Now I can reason about an Excess via one of the equations above.

The logic of "placing a point according to an Excess" requires one of two
things:

1. Some other system that you are using outside of space to reason about space
   without space existing, so that you can place a point according to an excess
   equation before that point exists. To do so, you'd have to invent...space.
   That's obviously contradictory.
2. The ability to move points after creating them. That introduces motion, which
   could be fine. However, it presupposes the ability to specify a "location"
   for a point to move to, once again, assuming space already exists so that we
   can construct space. (There are numerous other arguments one could have about
   this, but they all seem to end up back at a circular requirement for space to
   exist in order to define space.)

In other words, an Excess is a tool for reasoning about space that _already
exists_. It's perfectly fine for that, as evidenced by the fact that the ancient
Greeks built all of standard geometry from it. But it's not acceptable as a
philosophical basis for _building_ space, because it requires space to already
exist in order to reason about it.

As we will see, all concepts of space can be built up entirely without it. For
this paper, we will not use mechanisms based on Excess for defining space,
because they all end up having this flaw.

### 2.2 A broader lesson

The broader lesson here, and the reason that I went through this whole story
about Excess, is that a philosophy of space cannot assume that some _other_ form
of space already exists that you can use to reason about space. It also cannot
suppose that space somehow just "exists" so that you can "create space" inside
of it, that's logically contradictory.

There have been numerous other forms of geometry that made some sort of
assumption that space existed so that they could reason about space.

As I will show, none of that is necessary to have space exist in exactly the way
we experience it. Our rules will be _only_ Non-Coincidence, Comparability, and
Ordering.

## 3. Dimension

We now have a problem to tackle if we want to define space.

![Three points A, B, C satisfying AB < BC < AC as (a) a single line or (b) a scalene triangle](figures/collinear_vs_triangle.svg)

_Figure 7: Three points where the relationships are the same whether they are
formed into (a) a single line or (b) a scalene triangle._

With just three relationships, we could have either three collinear points or a
scalene triangle and we wouldn’t be able to describe those two things as being
different. In other words, we cannot differentiate _dimensions._ There are
multiple possible ways to accomplish this.

### 3.1 The Triangle Inequality

The most common solution to this problem is Euclid's **triangle inequality**,
which just enforces AC − BC < AB (where AC is the largest difference). That
neatly forces three points to represent a triangle in two dimensions; they can
never collapse onto a line.

![The three regimes of AC minus BC compared to AB: greater than leaves a gap, equal collapses to a 1D line, and less than forces a 2D triangle](figures/triangle_inequality_forces_2d.svg)

_Figure 8: Why AC − BC < AB forces three points into two dimensions._

Unfortunately, this requires using Excess and the whole contradiction that
involves, so it can't be used for defining space itself.

### 3.2 Equilateral Triangles

The simplest way you can force 2 dimensions is simply AB = BC = AC, which can't
be represented as a line, as you can see in Figure 4 above.

This is the simplest basis for a universe, which is why most descriptions of
space start with an equilateral triangle like that. It doesn't require enforcing
any other arbitrary rule, you just _get_ two dimensions. And then you can
describe everything else about space in terms of those three points.

For 3 dimensions, you just require four points that are all equally distant from
each other (an equilateral tetrahedron). You can then get higher dimensions by
continuing to require equal differences between all the points in a set.

### 3.3 Some Isosceles Triangles

AB = BC < AC can be a line, but AB < BC = AC (and BC < AB = AC) never can.

![Comparison of three isosceles orderings: AB = BC < AC can collapse to a 1D line, while AB < BC = AC and BC < AB = AC force a 2D triangle](figures/isosceles_forces_2d.svg)

_Figure 9: Forced two dimensions from certain orderings._

This creates 2D space in a similar way as an equilateral triangle. You can move
it into 3D as demonstrated in Figure 10.

![Three four-point equality configurations showing one that collapses to 2D and two that force 3D: a tall triangular pyramid and a 3-equality folded rhombus](figures/isosceles_forces_3d.svg)

_Figure 10: 3D translations of isosceles-style equality orderings._

### 3.4 Four-Point Relationships

There is yet another way to force two dimensions without using any same-sided
triangles, but it requires four points with particular relationships between
them. In particular, any of these relationship sets force two dimensions:

- **Interior point (`DA < DC < DB < AB < BC < AC`):** Point D is closer to A, B,
  and C than any of them are to each other.
- **Crossing diagonals (`AB < BC < CD < DA < BD < AC`):** Two completely
  separate sets of points (BD and AC) are the two largest.
- **Mirror reflection (`AD = AB` and `CD = BC`):** Point D has the same
  differences to A and C that B does.

![Three four-point relationships that force two dimensions: an interior point, crossing diagonals, and a mirror reflection](figures/four_point_2d.svg)

_Figure 11: 2D shapes from each of these relationships._

Even if you don't use `=` at all, that leaves you with 30 allowed orderings of
six differences among four points. Only 5 of those orderings can fit on a 1D
line---the other 25 automatically force at least two dimensions using pure `<`
comparisons alone.

There are also orderings that force three dimensions, once you reach five
points.

## 4. Aligning Points With Other Points

Our next step is that we need some way to tell if a point P is aligned with A
and C (on the same line with them).

Two of the approaches from Section 3 give us a way to test or build alignment.

### 4.1 Via Equilateral Tiling

If we start from an equilateral triangle (`AB = BC = AC`, Section 3.2), we can
use symmetry instead: in a flat 2D plane, six identical equilateral triangles
fit snugly around a central point C with no gap or overlap (forming a regular
hexagon).

![A regular hexagon made of six equilateral triangles around central point C, with the top three triangles ABC, BCD, and CDC1 highlighted to show straight alignment of A, C, and C1](figures/equilateral_tiling_hexagon.svg)

_Figure 12: A regular hexagon composed of six triangles made out of points. For
those curious, the top half of that hexagon represents the ordering AB = BC =
AC = BD = CD = CC₁ = DC₁ < AD = BC₁ < AC₁._

As you can see in Figure 12, those three equilateral triangles carry you exactly
halfway around the center point, straight across to the opposite side from A.
Thus, the points **A, C, and C₁** are automatically aligned. It takes five
points to express it, but it works every time.

![Betweenness along AC via equilateral triangles: Past A has AP = AC < CP, Between A and C has AP = CP < AC, and Past C has AC = CP < AP](figures/equilateral_betweenness.svg)

_Figure 13: Determining left, between, and right with equilateral tiling._

As you can see in Figure 13, this also gives us a sort of left, between, and
right for the fifth point. (There's really no "left" and "right." Really what we
are saying is which point is between which other two points, which
mathematicians refer to as "betweenness." But for the sake of simplicity we will
keep saying "left" and "right.")

This tiling shortcut _only_ works for an equilateral triangle. In an isosceles
or scalene triangle, three identical copies arranged around a single point will
not carry you cleanly halfway around to the exact opposite side.

### 4.2 Via Mirror Reflection (Any Triangle)

To test alignment from _any_ two-dimensional triangle ABC, you can use the
**mirror reflection** system from Section 3.4.

Add a fourth point D in the same 2D plane with two equalities:

- AD = AB
- CD = BC

![Mirror reflection of B across AC to point D where AD = AB and CD = BC, with aligned point P satisfying PB = PD](figures/alignment_via_mirror.svg)

_Figure 14: A straight line guaranteed by a mirror image._

A and C are of course aligned, because any two points are aligned with each
other. But as you can see in Figure 14, you can now align a fifth point P with A
and C merely by setting PB = PD.

![Betweenness along AC using mirror reflection PB = PD: Past A has CP largest, Between A and C has AC largest, and Past C has AP largest](figures/mirror_betweenness.svg)

_Figure 15: Determining left, between, and right via mirror reflection._

We can then set left, between, and right via other comparisons, as you can see
in Figure 15.

Note that B and D are the two points that are _not_ A and C, so you need all
four of them to align the fifth point. In fact, you always need at least four
points to align a fifth point, in two dimensions. In three dimensions, you need
five points to align a sixth, and so on up the dimensions.

## 5. Aligning Points Compared to Lines

Okay, now we know how to line up points with one another. But what if I want to
say what side of a "line" those points are on? Lines don't really exist, here,
but if we have AC, is point P "above" or "below" that line?

Generally, we ask this by asking if P is on the same side of AC as B or the
opposite side. Note that this only makes sense if we are in some configuration
of points that forces at least two dimensions, because otherwise we are just
asking questions about where _on the line_ the point is, again.

### 5.1 Via Segment Crossing (Excess)

Some mathematicians claim you can use **Excess** to determine where a point is
compared to a line. However, this method is flawed for much the same reason that
Excess itself is flawed. Still, we will go over it here because many
mathematicians _believe_ in this method, even though it requires impossible
reasoning.

The method claims that you can test whether point P lies on the same side of AC
as B or on the opposite side by checking whether a **crossing point X** sits
between P and B while aligned with A and C.

![Segment crossing test for sidedness relative to line AC: opposite sides produce a unique crossing point X, while same side produces no crossing point](figures/segment_crossing.svg)

_Figure 16: A crossing point X._

That all sounds very reasonable, except it requires reasoning about a point that
_doesn't exist_. To create X, you have to "try" to add a new point in the 2D
plane that obeys two Excess equations at the same time:

1. **X lies between P and B:** PB − XB = PX.
2. **X is aligned with A and C** (X between A and C, past C, or past A): AC −
   XC = AX, AX − CX = AC, or CX − AX = AC.

If P and B are on **opposite sides** of AC, those two rules pin X to one exact
crossing point--there is only one place it can go. Okay, that's great, we can
create that point. But there are actually two problems:

1. If P and B are on the **same side** of AC, those two rules cannot both hold
   at once, so X cannot be created.
2. The whole procedure requires reasoning about a point that _doesn't exist_. It
   requires comparing differences that _don't exist_.

How are you reasoning about that in a world where your only tools are these
points and the differences between them? It assumes some other universe in which
you reason, which implies there is some other basis for that reasoning, which
implies there is some other way to construct space so that you can reason about
space. Nonsensical.

### 5.2 Via Mirror Reflection

The only approach I know of that works uniformly for all triangles is to reuse
the four-point **mirror-reflection** setup from Section 4.2 (`A, B, C` plus `D`
with `AD = AB`, `CD = BC`).

If you recall, we said that if a point was _equally_ different from B and D in
Figure 14, then it was on the line AC. But what if it is closer to B or closer
to D? Then it's automatically on one side of the line.

![Sidedness via mirror reflection: PB < PD places P on B's side of AC, and PD < PB places P on D's side of AC](figures/sidedness_via_mirror.svg)

_Figure 17: Points on different sides of the line between A and C._

This requires us only to know that _one_ difference relationship to know what
side of the line P is on.

Using those exact same points, A and C also define a dividing line running
halfway between them (PA = PC)—it doesn't pass through B or D in a scalene
triangle, yet it still splits the entire plane cleanly into A's side (PA < PC)
and C's side (PC < PA).

![Sidedness across the midline PA = PC halfway between A and C: PA < PC places P on A's side, and PC < PA places P on C's side](figures/sidedness_midline_ac.svg)

_Figure 18: Points on different sides of the dividing line halfway between A and
C._

Just by comparing PB to PD and PA to PC, we can get nine different orientations
for P.

![Nine orientations for P across the two perpendicular dotted red axes PB = PD and PA = PC: four quadrants, four axis rays, and the center intersection](figures/nine_orientations.svg)

_Figure 19: The nine orientations for P._

It's worth noting that that vertical line is just there to show where those two
top and bottom P's would go; it doesn't represent some pre-existing relationship
of two points. However, that is exactly the vertical and horizontal
_orientation_ for a "top" or "bottom" P.

You can see there that we get **four quadrants** using just our four points
`{A, B, C, D}`.

This gives us full **2D orientation**.

You can go through a similar exercise to get 3D orientation. It gives you eight
"octants" in which a point could be, with 27 different orientations. (The math
is that you get $3^d$ orientations in each dimension $d$, and for $d \ge 2$ you
need $d + 2$ points to orient the $d + 3$rd point.)

## 6. Midpoints and Right Angles

Okay, the next tool we need is figuring out how to place a point at the exact
center of two other points (the midpoint) and how to construct points that have
exactly a right angle relationship to each other. Once again, there are
different ways to do this.

### 6.1 Via Equilateral Triangles

If we start with an equilateral triangle ABC (AB = BC = AC), getting both an
exact midpoint and an exact right angle takes five points total. Basically, you
just have to connect two equilateral triangles as mirror images, and then use
similar tricks as we did for mirror reflection.

![Midpoint and exact right angles via two equilateral triangles ABC and ADC sharing AC: center point P where PB = PD and PA = PC is the exact midpoint of AC and forms mirror-identical right triangles BPA and BPC with exact right angles at P](figures/right_angle_equilateral.svg)

_Figure 20: A midpoint and right angle from two equilateral triangles._

There you can see that P is the midpoint of AC, and B, P, C form a right angle.

You can also do the same with two isosceles triangles back to back sharing a
base. (In other words, the line in the middle can be any width and you can know
its midpoint.)

### 6.2 Via Mirror Reflection (Any Triangle)

You may have noticed that there was a ninth _center_ point in Figure 19 that we
didn't talk about above, the point where PB = PD and PA = PC are true. That
single point actually gives us a midpoint and right angle regardless of what
kind of triangle ABC is.

**An exact midpoint:** Because PB = PD, point P lies directly on the line
between A and C. Because PA = PC, it is equally different from both A and C.
That pins P to the **exact midpoint** halfway between A and C, cutting AC
cleanly in half without anything other than points and the differences between
them. You can see that clearly in Figure 19.

![Exact midpoint and right angles via mirror reflection: P with PB = PD and PA = PC is the midpoint of AC, and Q with QA = QC forms two mirror-identical right triangles QPA and QPC at P](figures/right_angle_mirror.svg)

_Figure 21: Q is at an exact right angle to A and C, with P at the corner._

And you can see there that Q, P, and C form a right angle. That took six points
total to express, but worked as long as we have four starting points that form
at least a kite.

This works because both Q and P are equally different from A and C, and Q is
above the line of AC exactly on the imaginary line going through AC's midpoint.
Thus, the triangle on A's side (QPA) and the triangle on C's side (QPC) are
exact mirror images of each other, providing us two right angles!

It is quite fascinating to note that this property of mirror images comes up
over and over. In a universe made only of points and differences, it is the
universal engine behind lines, orientation, midpoints, and right angles.

## 7. Scale and Distance

So far we can say that one difference is larger, smaller, or equal to another,
but we still have no unit of measurement. We have no way to say that one
difference is "twice as big," "half as big," or "2.75 times" another.

To solve this, we need a **scale** (a ruler). Essentially, the way this works is
that we pick one reference difference (like AC) to act as our "1 unit" and
construct exact multiples (2, 3, 4, …) and subdivisions (1/2, 1/4, 1/8, …) of
it. That would let us start to say that points are a certain "distance" away
from each other, using our "ruler." However, our universe has no "numbers," so
how do we actually express this?

Once again, there is more than one way to build this "ruler."

### 7.1 Via Equilateral Tiling

We can build a ruler in 2D using equilateral triangles:

![Integer steps built from tiled equilateral triangles: five alternating equilateral triangles with all edges equal to AC carry A to C at 1 AC, C1 at 2 AC, and C2 at 3 AC](figures/scale_equilateral_integers.svg)

_Figure 22: Building integer steps out of tiled equilateral triangles._

**Integer steps:** Tiling equilateral triangles edge-to-edge along a line
(similarly to Figure 12, where the opposite vertex sits at exact $2 \cdot AC$
from A) produces $2 \cdot AC$, $3 \cdot AC$, $4 \cdot AC$, and so on using only
equal differences. It uses a similar Ordering as Figure 12, which allows only
the exact shape you see in Figure 22.

**Square roots of integers**: This also gives us an exact difference between
certain points that can only be expressed in our normal number system via square
roots. For example, in Figure 22, AD is exactly $\sqrt{3} \cdot AC$. So are BC₁,
CE, and DC₂. AE (along with BC₂) is exactly $\sqrt{7} \cdot AC$.

![Continuous halving via nested five-point equilateral diamonds: a diamond on AC pins P at 1/2, a smaller diamond on AP pins P1 at 1/4, and a still smaller diamond on AP1 pins P2 at 1/8](figures/scale_equilateral_halving.svg)

_Figure 23: Continuous halving via five-point equilateral diamonds._

**Halving:** Using the five-point equilateral diamond from Section 6.1
(Figure 20) cuts AC into exact halves (1/2). Building a smaller equilateral
diamond on one half cuts it into 1/4, then 1/8, 1/16, and so on.

**Square roots from halving**: Similar to integer steps, this also gives us
square roots. For example, in Figure 23, BD is $\sqrt{3} \cdot AC$, so half of
it (BP) is $\frac{\sqrt{3}}{2} \cdot AC$ (which is $\sqrt{3/4} \cdot AC$). Each
smaller diamond halves that again: B₁P₁ is $\sqrt{3/16} \cdot AC$, B₂P₂ is
$\sqrt{3/64} \cdot AC$, and so on. Measuring diagonally between different-sized
diamonds gives other square roots like BD₁ ($\sqrt{7/4} \cdot
AC$) and BP₁ ($\sqrt{13/16} \cdot AC$).

### 7.2 Via Mirror Reflection (Any Triangle)

Once we can define our straight line from Section 4.2 (Figure 14) and we know
how to get midpoints from Section 6.2 (Figure 21), we can build a ruler using
only **one new point per mark**. This doesn't need any hexagons or equilateral
diamonds or anything like that.

![Integer steps from the four-point scalene mirror reflection kite ABCD: C1 on line AC with C1B = C1D and CC1 = AC pins 2 AC, and C2 with C2B = C2D and C1C2 = AC pins 3 AC](figures/scale_mirror_integers.svg)

_Figure 24: Building integer steps from our mirror reflection base._

**Integer steps:** Add a point C₁ on line AC (CC₁ = AC), equally distant from
both B and D (just like C is, using C₁B = C₁D). That gives you an exact point
that is exactly a duplicate distance of AC, but next to it. So the "distance"
between A and C₁ is $2 \cdot AC$. You can keep repeating this to get
$3 \cdot AC$, $4 \cdot AC$, and so on.

You could also produce points on the other side (ones that extend from A instead
of from C), which one could _think_ of as being "negative distances" if one so
desired, but really are just a different direction for points.

![Continuous halving from the single four-point scalene mirror kite ABCD: every midpoint along AC takes only one new point, with P at 1/2, P1 at 1/4, and P2 at 1/8](figures/scale_mirror_halving.svg)

_Figure 25: Continuous halving from our mirror reflection base._

**Halving:** Section 6.2 already gave us the exact midpoint P (PB = PD and PA =
PC) at $1/2 \cdot AC$. We can just keep adding one more point to keep getting
midpoints from there. P₁ with P₁B = P₁D and P₁A = P₁P pins $1/4 \cdot AC$, and
so on to get 1/8, 3/4, 1/16, on to arbitrarily small subdivisions.

These also produce square root distances. However, they are a bit more complex
to calculate, and don't add any particularly interesting insights for this
paper, so I'm not going to go into detail on calculating them. The mechanisms
are well-known basic geometry (though you have to remember to create points for
anything you want to reason about).
