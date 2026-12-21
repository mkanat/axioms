# Space From Reason Alone

Max Kanat-Alexander

December 14, 2026

## Abstract

You can build space exactly as we experience it (with orientation, dimension,
and distance) from just the concepts of differences and similarities. This
happens through a new set of concepts that help us understand what it
fundamentally means for logic to be consistent in the physical universe.

To my knowledge, this is the first publication that proves that you can force
Euclidean geometry purely through comparisons of difference and similarity on a
finite number of things.

## Foreword

I have written this using language that is understandable by non-mathematicians.
However, it is still mathematically correct and provable, if occasionally
_slightly_ loose in its language. There is a separate document that contains the
[formal mathematical statements](formalized.md).

## Part I. The Foundations of Space

### 1. Logic and Illogic

Before we start, we are about to make an argument based on _logic_. Let's define
that enough so that we can at least start the paper, and then we will get more
into it as we go.

It is actually simplest to define this, at first, by defining what is
_illogical_. For now, we will say that a statement is _illogical_ if it allows
no further reasoning to be based upon it. In essence, an illogical statement
creates something that is _unknowable_.

For example, let's say that I tell you, "Alice is taller than Bob and Bob is
taller than Alice." I am _capable_ of thinking that. Obviously, I just did. But
the height of Bob and Alice are, after that statement, _unknowable_.

A statement is _logical_ if it allows for further reasoning or knowledge to
exist. It makes something knowable.

Our goal is to provide a series of statements that make space (position,
direction, and form) fundamentally knowable, starting from _nothing_ but pure
reason.

### 2. The Observer

Before space exists, there is an **Observer** with no location, which occupies
no space, has no time, no energy, and no mass. It has one ability: the ability
to make decisions.

Many of the mathematical statements in this paper actually work just fine
without the Observer, but the explanation for how all of this comes into
existence and _why_ these decisions are made is much clearer when you add in the
Observer. Also, the whole reason we are even making space in this paper is to
describe a thing that is being observed (by you, at least).

Every time the Observer makes an arbitrary decision, we call this an "axiom."
Our goal here is to find the simplest set of axioms from which we can produce
space, and which logically "make sense" that the Observer would be able to make.
(Like the Observer can't just say "space exists," because there's no way to
describe "space" when it makes that decision.)

The Observer's first decision is:

**Existence**: The Observer exists.

### 3. Creation

To start off with, we must imagine that there is nothing. No space, nothing to
look at, nowhere to look _from_.

The next decision the Observer must make is:

**Entities**: Entities can exist that are not the Observer.

Such Entities have no identity or qualities. They do not occupy space or have
mass, because such concepts don't exist yet. All we know is that they are not
the Observer. The next (obvious) decision is:

**Creation**: The Observer can create Entities.

That axiom isn't actually really necessary---it's not so much that "creation"
occurs. Instead, the Observer simply knows that Entities exist that are not it.
But it's simpler for us to talk in terms of "creation" so that's the terminology
we will use in this paper.

Also, for the rest of this paper, since we are talking about space, we often
call these Entities "points." We might refer to them by names like "A" or "B"
for convenience. However, they remain anonymous Entities with no inherent
qualities, space, mass, energy, etc.

The first creation is a single point:

![A single point with no dimension](figures/single_point.svg)

_Figure 1: A single point, with no dimension._

### 4. Difference

A single point is not very useful or interesting. We need a second point to
start to be able to reason about anything. This gives us our next axiom:

**Difference**: Entities can exist that are not each other.

Think about it this way: when there is no space, what is a “second point?” The
simplest possible definition of a second point is: **A second point is not the
first point.** We don’t know anything about its relationship to the first point
except that they are _different._

![Two points that are not each other](figures/two_points.svg)

_Figure 2: Two points that are not each other._

Here is the same axiom stated in a different way that will help us reason about
space:

**Point Difference**: Any two points that exist in the same universe are
different from each other.

In other words, the _definition_ of a point is that it is not another point.

### 5. Similarity

Now we have two points. We could go on happily creating new points, simply
knowing they are different from each other, and nothing else. However, we could
not build space from this.

To reason through the problem, think about it this way: you start off with two
points that are equally different from each other. You add a third point. You
could, through a series of other axioms, build up the concepts necessary to
"draw" that as an equilateral triangle (two dimensions). With four points, you
could draw an equilateral pyramid (three dimensions). With five, you could draw
some four-dimensional shape, and so on. Basically, you could only have one shape
in the universe, and to have more, you'd have to keep adding dimensions. Since
this is obviously _not_ the space that we are experiencing, there must be
further axioms.

This gives us our next axiom:

**Similarity**: One Entity can be compared to two other Entities and can be more
like the first, more like the second, or equally similar to both of them.

At first, in a universe with only three Entities, this decision is made _only_
as an ability to compare the third Entity to the first two Entities.

To help understand this as a way to build space, let's call our first point A,
and our second point Z. Now we add a third point, which we call B. We know they
are all different from each other, but now that we have _three_ total points, we
can ask a question: Is B more like A, more like Z, or equally similar to both of
them?

![Three lines between points A and Z showing the three possibilities for point B: B closer to A (more like A), B closer to Z (more like Z), and B right in the middle (equally similar to both)](figures/first_question.svg)

_Figure 3: The first similarity._

Figure 3 shows a line to help us understand this, but there is no "space" yet,
just this one question about Similarity that we can answer.

#### 5.1 Intuitively Reasoning About Similarity

You can reason about Difference and Similarity yourself, intuitively.

With just Difference, you could tell me that an apple is _not_ a banana, even if
all that existed in the whole universe was just one apple and one banana.

Then we add in Similarity. If I just say "is a banana more similar?" you would
look at me like I'm crazy. More similar to what? If I asked you "is a banana
more similar to an apple?" you'd also probably get annoyed with me---more
similar _compared to_ what? A question you can reason about would be "is a
banana more similar to an apple or a zebra?" And that's our A, B, and Z above.

#### 5.2 A Syntax for Similarity

Instead of having to write out "A is more similar to B than it is to C" over and
over, we invent the following shorthand:

- $B \leftarrow A \mathrel{-} C$ — A is more similar to B.
- $B \mathrel{-} A \rightarrow C$ — A is more similar to C.
- $B \mathrel{-} A \mathrel{-} C$ — A is equally similar to both.

### 6. Universal Similarity

So now we have point B, and we can know whether it is more similar to A, more
similar to Z, or equally similar to both of them.

Now, we could go on just adding more points here and comparing them just to A
and Z. We could say point D is more similar to A and point E is more similar to
Z. Dates are more similar to Apples, and Elephants are more similar to Zebras.

Unfortunately, that system does not allow us to create space. It just keeps
making points more similar to A, more similar to Z, or equally similar to both.
It doesn't even give us _one_ dimensional space, because there's never any way
to say where points "are" other than that they have one of three relationships
to A and Z.

This leads into our next required axiom.

**Universal Similarity**: Any Entity has a Similarity compared to any two other
Entities.

In other words, _any_ point can be compared to any other two points.

This also gives us a definition of "a universe." If you can compare one point to
two others, those three points are all in the same universe.

What this means is that for our three points A, B, and Z, A can be compared to B
and Z, B can be compared to A and Z, and Z can be compared to A and B.

![Three separate comparison lines showing Universal Similarity: A closer to B than Z, B closer to Z than A, and Z closer to A than B](figures/universal_similarity.svg)

_Figure 4: A is more similar to B than Z, B is more similar to Z than A, and Z
is more similar to A than B._

### 7. Collection

Okay, now here is the magic, the one core rule that makes all of space behave
like it does and that also helps us understand the fundamental nature of logic
itself:

**Collection**: A Collection of Entities can itself be treated as an Entity for
the purposes of Similarity or forming another Collection.

When we say a "Collection," we just mean two distinct Entities, chosen in any
way you please. This axiom is _the_ organizing principle that causes space to
exist as we experience it. It (along with the logical rules that fully explain
how Collections work, in [Part III]) is the most significant discovery of this
paper.

It sounds extremely simple, but most of the power of our statements in the paper
actually come from this one axiom.

When we need syntax for a Collection, we write it like $(A,B)$.

#### 7.1 Reasoning About Collections Intuitively

You use Collections inherently all the time. Look at any three objects on your
desk. Is the middle one more similar to the one on the right or the one on the
left? Did you have to think about every single particle in the middle object and
reason about exactly how similar it was to every particle on the left and right
objects? No. You just thought of each object as a single unit.

You can think of this in terms of space or distance, too. How far is the left
object from the middle object? Did you have to think about the exact distance of
every particle in each object? No. Logically, what you probably did was pick
some part of the middle object (like its edge, which really consists of many,
many particles) and compared it to some part of the left object.

#### 7.2 Using Collections to Construct a Universe

The full details of Collections are in [Part III]. The
[formal proof](formalized.md) fully explains how those details work together to
guarantee normal (Euclidean) space.

However, most importantly, our axiom means we can compare the Similarity of an
Entity to a Collection. You can reason about this intuitively.

![A date is more similar to an apple and a banana considered together than to a zebra.](figures/entity_and_collection.svg)

_Figure 5: Comparing an Entity to a Collection._

There you can see that a date is more similar to the collection of (Apple,
Banana) than it is to a Zebra.

In fact, when constructing space as we experience it, there's only one question
you _must_ ask that involves a Collection:

Given three Entities A, B, and C, is A more similar to B, more similar to
$(A,C)$, or equally similar to both? Well, let's imagine we drew all of these
relationships as triangles, and just said that more similar means "closer."
(Because that's what it means.)

![Three triangles with (A,C) halfway between A and C. From left to right, B is closer to A than (A,C) is, farther from A, and equally far from A.](figures/collection_three_options.svg)

_Figure 6: A preview of the geometry. Compare the blue line from A to B with the
green line from A to $(A,C)$._

You will notice that the magic is that $(A,C)$ acts identically to a point in
the middle of A and C. That's not an assumption we are making---it is a proven
fact, as explained in [Part IV].

### 8. Reasoning May Only Use Points That Exist

Okay, we are about to get into how we build space for real, but before we do,
there's a very important rule that we need to set down.

**No Imaginary Points**: Reasoning can only be done about existing points and
similarities between those existing points.

In other words, when we describe how to reason or build space, we can't make up
imaginary points or use some form of reasoning that exists "outside the
universe." That assumes that some "other form" of space exists where we are
modeling space before space exists---nonsensical circular reasoning.

That's not a new axiom, I'm just pointing out that the axioms we have laid out
do _not_ permit "imagining" a point or talking about "all points that could
possibly exist" or something like that.

This sounds obvious, but actually, the vast majority of mathematicians,
philosophers, and physicists throughout history have justified their arguments
about space via arguments that explained points that _do_ exist by talking about
points that "could" exist. For us, this would be like saying "think without
having a thought."

If our premise is that space can evolve purely from reason, then the components
of space _are_ reason. Points are just ideas, as are Similarities and
Collections. You can't have an idea without having an idea.

#### 8.1 Things That Don't Exist

Just to clarify, this means that the following things do not exist and never
will:

- Infinite numbers of points (the Observer possesses infinite potential to
  create new ones, but may not _reason_ based on points it has not created)
- Infinite "background space" or any sort of pre-existing "space"
- Any sort of universal "ruler" or "compass" that exists outside of our axioms

#### 8.2 Collections Are Not A Loophole

[Part IV] clarifies this, but using Collections does not allow us, when
constructing actual space, to reason with imaginary points.

You may have noticed that we placed a mark halfway between A and C in Figure 6.
That might look like an "imaginary point." However, that mark was just there to
help you, the viewer, understand the reasoning. We have not created an actual
point there. The Observer is just "considering A and C together," which has a
certain _meaning_ when you do a Similarity comparison.

However, if all the Observer has is point A and point C, it can't compare them
to themselves, no matter how it reasons about it. That is, it can't think "is
$(A,C)$ more similar to A or C?" In fact, _no_ Similarity question can be asked
in that universe, because there are only two points. If you wanted to be able to
ask any Similarity question, you'd have to actually _create_ a third point.

### 9. Degree of Difference

If B is more similar to A than it is to Z, then it's also _less_ similar to Z
than it is to A. This gives us automatically the concept of a "degree of
difference" as the opposite of similarity. You could say, "A and B are less
different, and B and Z are more different."

Because eventually we want to discuss "distance" (in terms of space) it's easier
for us to talk about "differences" than "similarities" in most of this paper, so
that's the terminology we mostly use from here. However, keep in mind that
underneath, everything is still Similarity comparisons. This is just another way
of _talking_ about those comparisons.

To make our lives easier, we are going to bring in two consequences of our
axioms from [Section 40] and [Section 41]:

**Symmetry**: A is exactly as different from B as B is from A.

**Ordering**: We can rank all the differences between points in the whole
universe from the least to the greatest (allowing some differences to be equal
to others).

This gives us **Comparability of Difference**: The difference between two
Entities can be greater than, less than, or equal to the difference between
another two Entities.

To be clear, the compared differences can share a point, so you can compare "how
different" A and B are with "how different" B and Z are.

#### 9.1 Notation for Differences and Difference Comparisons

We can write the difference between A and B as $AB$ and the difference between B
and Z as $BZ$. Because of Symmetry, $AB$ and $BA$ mean exactly the same thing.

![Three points A, B, and Z along a line with segment AB highlighted in blue and labeled AB, and the longer segment BZ highlighted in teal and labeled BZ, showing that AB is less than BZ](figures/degree_of_difference.svg)

_Figure 7: The difference $AB$ is less than the difference $BZ$._

So we can write $A \leftarrow B \mathrel{-} Z$ as $AB < BZ$. If B is equally
similar to A and Z, we would instead write $AB = BZ$. We only ever use the `<`
(less than) symbol, never the `>` (greater than) symbol.

The whole set of relationships in Figure 7 could be written $AB < BZ < AZ$.

## Part II. Constructing Space

So how do we actually construct space from our axioms?

### 10. Multiple Dimensions

When you think through Universal Similarity, you start to realize that there are
perfectly logical relationships between three points that you can't "draw" on a
single line.

For example, is the word CAT more similar to BAT or HAT? Let's say all we care
about is how many letters we'd have to change to turn one word into another.
Well, either way, we only have to change the first letter, so CAT is equally
similar to BAT and HAT.

Now, by Universal Similarity, we can ask that same question about any of these
three words, relative to the other two. So how many letters do we have to change
to turn BAT into HAT? Also one! And so on.

![On a line with BAT in the middle, CAT is closer to BAT than to HAT. On an equilateral triangle, each word is equally far from the other two.](figures/cat_bat_hat.svg)

_Figure 8: Each word is equally similar to the other two. Can we draw that on a
line?_

If we put BAT in the middle, we've drawn CAT closer to BAT than to HAT. Try
putting either of the other words in the middle. No matter which one you pick,
the two on the ends are farther apart.

But draw an equilateral triangle and we can show all three Similarity
relationships at once.

So this gives us the idea that some relationships have some sort of property,
something like a "dimension." What is that, _actually_?

### 11. What Is A Dimension?

To understand the problem we face, imagine we have a universe consisting of only
four points A, B, C, and D, with the following differences:

$$
AB = BC = AC = AD = CD < BD
$$

We have no idea if those represent a flat 2D diamond or something like a 3D
paper airplane.

![A flat diamond and a folded paper airplane give the same answers to all twelve Similarity questions about A, B, C, and D individually.](figures/hinged_diamond_2d_3d.svg)

_Figure 9: Four points that could either be a 2D diamond or a 3D paper
airplane._

This problem continues as you have more points. Ordering of differences alone
can never put an _upper limit_ on how many dimensions points are in: even five
points that _could_ sit on a 1D line _could_ be represented in 2, 3, or 4
dimensions, six points could live in up to 5 dimensions, etc. (The proof of this
is called Schoenberg's Theorem, if you want to look it up.)

There have been a shockingly large number of ways to try to solve this problem
throughout the history of mathematics. However, nearly _all_ of them fail if you
try to answer a single question: **what is a dimension?**

#### 11.1 Past Attempts At Defining "Dimension"

If we start with a universe with nothing in it but ideas and the Similarities
between them, what do we actually mean by "a dimension?" If we are _creating_ a
universe, there is not yet any concept of "dimension." Nobody has ever "seen"
anything.

There are three classic ways to define dimensions, to try to solve this:

1. **Maximum Equidistant Points**: How many points can be equally distant from
   each other in this space? If it's 2 you have 1 dimension, 3 for 2 dimensions,
   4 for 3 dimensions, and so on. The problem with this is that it doesn't solve
   our "diamond vs paper airplane" problem. That rule could say "only 3 points
   can be equidistant," but there _aren't_ more than three equidistant points in
   that whole universe, and it's still unclear whether it's in two dimensions or
   three. So this doesn't really do anything for us.
2. **Reflection Capacity**: In a flat 2D plane, for any three points A, B, and
   C, at most one other point can match B's exact distances to A and C. To
   expand it to 3D, you need to say "for any four points," and so on. If that's
   hard to imagine or understand, don't worry about it, because it doesn't
   work---it requires reasoning about points that don't exist. No matter how
   many points you have, you have to "imagine" another point in order to prove
   the existing points are in a certain number of dimensions.
3. **Sweeping Out Lines**: Start with a line (1D). Take a point off that line
   and connect it by a straight line to every single point on the first line.
   That whole "sweep" of lines defines a 2D plane. Repeat with a point off the
   plane to get 3D, and so on. The problem is that it assumes pre-existing
   "lines" already filled with points that haven't been created yet, and it
   relies on rules saying lines must always cross somewhere (even at imaginary
   "points at infinity"). Once again, it reasons about points and space that
   don't exist yet.

The creators of those rules tended to assume that some sort of "space" _already
existed_ so that they could reason about space. The elimination of these three
systems and the rejection of pre-existing "space" eliminates about 12 different
mathematical and philosophical theories of how to form dimensions. Going through
all of those theories and explaining exactly _how_ they are eliminated would
make for a very interesting paper, but it would be a _very long_ distraction
from this one.

What matters is that after a comprehensive review of mathematical and
philosophical literature, I found only two reasonable mechanisms for creating
dimensions:

1. Another system involving taking the difference between differences (think
   "the size of the missing gap between two lines") and basing various
   calculations on that. In fact, an earlier draft of this paper was entirely
   based on that system, which has historical grounding going all the way back
   to Euclid (though it had to be slightly corrected to be used in this paper).
   Unfortunately, that system had numerous flaws and required the Observer to
   make a lot of complex and arbitrary decisions to make the universe "work."
2. The system in this paper (in particular, Collections and [Part III]). Many
   _components_ of this system have existed in past literature. However, to my
   knowledge, this paper is unique in how we _force_ dimensions to exist through
   Similarity and Collections alone.

#### 11.2 The Dimensional Ladder

In order to establish dimensions, we will go through this process:

1. Create one line that we _know_ is straight as our one-dimensional reference
   frame.
2. We use that 1D frame as the basis for a plane, our 2D reference frame.
3. The 2D frame can be used as the basis for our 3D reference frame.

This specific process is not unique to this paper, many mathematicians
throughout history have built space in the same way. Our tools are different
(and more powerful, in some respects) but the overall progression is similar.

### 12. The First Line

Let's build the 1D reference frame.

First, we create 3 points, A, B, and C.

Now, what would we have to decide about these three points to get B _exactly_
halfway between A and C?

Well, certainly B would have to be equally similar to A and C. So let's make
that our first decision.

$$
A \mathrel{-} B \mathrel{-} C
$$

In other words, $AB = BC$. Is that enough? Well, even if we went ahead and said
that $AB = BC < AC$, we'd still have the same problem we had with the diamond
and the paper airplane. We could draw those relationships in more than one way.

This is where Collections come in. If you recall, we mentioned there was going
to be exactly one question we were going to have to ask with them, and here it
is: Is A more similar to B or to $(A,C)$?

![Both drawings have AB equal to BC and shorter than AC. On the left A is closer to the mark for (A,C) than to B. On the right that mark falls exactly on B.](figures/frame_1d_midpoint.svg)

_Figure 10: Two ways to draw $AB = BC < AC$. Using a Collection comparison lets
us differentiate between these two potential shapes._

All we have to do to get B to be exactly in the middle of that line is to say:

$$
B \mathrel{-} A \mathrel{-} (A,C)
$$

That's it! Now the picture on the right is the _only_ relationship we could draw
between those three points.

How does that work? Well, it's fascinating to go through all the Similarity
comparisons and axioms that are making that work. The full explanation is in
[Part IV] if you want to read about it. However, the simplicity is that $(A,C)$
_acts_ like a point exactly between A and C. So our
$B \mathrel{-} A \mathrel{-} (A,C)$ tells us that $AB$ is exactly half of $AC$.
Our first decision tells us that $BC$ is just as long as $AB$.

Remember, we don't really have "space," we just have reasoning about Entities.
But for the first time, we now have three Entities that can have only one
possible, _exact_ similarity relationship to each other.

This gives us four properties of classic one-dimensional geometry.

1. **Betweenness**: B is between A and C. See [Section 44] for the general
   definition of "between."
2. **Straightness**: Points A, B, and C can be considered to be "straight"
   relative to each other. Any three points are "straight" if one point is
   between the other two.
3. **Midpoint**: B isn't just between A and C, it's _exactly_ between A and C. B
   is the exact midpoint of A and C if B is between A and C and $AB = BC$.
4. **Unit**: We can say that the basic unit of distance measurement in our
   universe is $AB$. Now $BC$ is one unit and $AC$ is exactly two units. (Or we
   could say that $AC$ is our unit, and that $AB$ represents exactly "half" of
   $AC$.) We could also continue to subdivide it by placing new exact midpoints
   between A and B, and thus continue to get smaller measurements.

This gives us, in terms of Entity comparisons, a one-dimensional "line." (It's
not a solid line, though, it's just three points with a specific relationship to
each other. But when we say "line" going forward, we mean "any set of mutually
straight points.")

#### 12.1 What If We Started With Any Three Points?

You might be wondering, "Well, what if I didn't make those particular decisions
about A, B, and C? Can I still build space?"

Yes! In fact, you can start with _any_ three points, with any valid set of
Similarity relationships between them.

If one of them is already the midpoint of the other two, we're done. We can
check that by asking the same two questions we asked in [Section 12].

Otherwise, pick any two of them, say A and C, and create a fourth point D with
the following relationships.

$$
A \mathrel{-} D \mathrel{-} C
$$

$$
D \mathrel{-} A \mathrel{-} (A,C)
$$

![A, B, and C form a line, a scalene triangle, or an equilateral triangle. In each case D sits halfway between A and C, right at the mark for (A,C).](figures/three_starting_arrangements.svg)

_Figure 11: In all three cases, the same two decisions put D exactly halfway
between A and C._

Now we have our 1D reference frame, A — D — C.

We didn't have to change a single decision we had already made about A, B, or C.
In fact, we didn't even have to know what shape they formed!

### 13. The One-Dimensional Ruler: Extending and Subdividing the 1D Line

Thanks to the way our axioms are structured, we can both extend our 1D line as
far as we want and subdivide it as finely as we want.

Let's go back to our line from Figure 10, where B is the midpoint of A and C.

![A, B, C, and P are equally spaced on a line. C is the midpoint of B and P.](figures/frame_1d_extend.svg)

_Figure 12: Extending a line past its end point._

**Extending past C:** Have the Observer create a new point P. Now make the same
two decisions we made in [Section 12], only this time make _C_ the midpoint of B
and P.

$$
B \mathrel{-} C \mathrel{-} P
$$

$$
C \mathrel{-} B \mathrel{-} (B,P)
$$

So $AB = BC = CP$, and we've extended our line by exactly one unit!

You can keep repeating this indefinitely past C, or turn it around and do it
past A by making A the midpoint of B and a new point.

As a side note, this gives us various interesting models for "numbers" that do
not cleanly map onto our normal concepts of "integers." There are various things
we could choose to "count" in this model:

1. The number of distinct Entities.
2. The number of equal differences (3, but each one is actually a separate
   difference with a particular spatial relationship).
3. The _order_ of equal differences (AB is the first, BC is the second, CP is
   the third, and so on).
4. The total "size" between two points (AB is 1 unit "wide," AC is 2 units
   "wide," AP is 3 units "wide," etc.)

And for 2, 3, and 4 above, they can all be reversed---you can start from A and
go the other direction. You could _choose_ to reason about those reversed
relationships as "negative numbers," but that's a pretty arbitrary way to think
about it. If you want to reason about real universes, there is much more meaning
and simplicity in just reasoning about points and differences between them than
there is in trying to fix the whole universe into the limited concept of
"integers."

These four ways of thinking about this system as "numbers" are just the most
limited four initial suggestions; it is my present belief that all real
mathematics that could actually describe our shared universe can be derived from
these concepts of entities, similarity, and differences. The above just shows
some of the most limited ways one could use it.

![H is halfway between A and B. The two equal segments AH and HB make up AB.](figures/frame_1d_halve.svg)

_Figure 13: Subdividing AB into smaller segments._

**Subdividing (exact halving):** Pick any segment on the line that doesn't
already have a midpoint, say AB. Have the Observer create a new point H. This
time, make the _new_ point the midpoint.

$$
A \mathrel{-} H \mathrel{-} B
$$

$$
H \mathrel{-} A \mathrel{-} (A,B)
$$

Repeating this cuts segments into halves, quarters, eighths, and so on, to
arbitrary precision.

Now, you might be wondering, "Okay, but what if I want _thirds_?" Well, see
[Appendix A] for how to do that! There are also lots of other exact
relationships you could derive. You could, in fact, choose to use _any_ of those
as your basis of unit distance or other calculations. We just chose midpoints
and halving because it's the simplest to explain and build the foundations of
the universe with.

### 14. Perpendicular Points

Okay, now we have our one-dimensional reference frame, and a one-dimensional
ruler if we want it. Now, how do we expand this into multiple dimensions?

Well, first we need a point that we know _can't_ be on the 1D line.

Starting from our 1D reference frame, we create a point D with these two
relationships:

- $BD = AB$
- $AD = CD$

Those two decisions give us the complete Ordering of these four points:

$$
AB = BC = BD < AD = CD < AC
$$

![Creating fourth point D with BD equals AB and AD equals CD forces D strictly off the straight line A-B-C at a right angle to AC at midpoint B](figures/frame_2d_point_d.svg)

_Figure 14: Point D is forced to be perpendicular to AC, right at B._

This lets us define a new term:

**Perpendicular**: when B is the exact midpoint of A and C, a point D off line A
— B — C is perpendicular to AC at B if AD = CD.

Now, why is D _guaranteed_ to be off the entire line A — B — C? The simplest
explanation is:

1. D is a new point distinct from B (the unique midpoint of A and C).
2. A and D are equally as different as C and D are (AD = CD).

So even without deciding that $BD = AB$, D _can't_ be on the line. B is the only
point on that line equally similar to A and C.

![Everywhere D could sit given AD equals CD and D distinct from B: (a) in 2D, anywhere along the vertical midline through B except B itself; (b) in 3D, anywhere on the entire vertical plane perpendicular to A-B-C at B except B itself](figures/frame_2d_d_locus.svg)

_Figure 15: Everywhere that D could be with just those relationships._

You can see that in any number of dimensions, the one place D _cannot_ be is on
the line. Another thing you can see is that everywhere it _could_ be is
somewhere that we would consider "perpendicular" to the line A — B — C when
thinking of normal geometry.

#### 14.1 Perpendicular Concepts

If these are just "entities" we are reasoning about, what does it look like to
reason about an entity that is perpendicular to another?

What we need here are two _logically independent factors_ to compare.

Think of your own personal scale of enjoyment---a continuous gradient from
_dislike_ through _neutral_ to _like_, subdividable as finely as you
want---applied to two completely unrelated everyday things: soup and forests.

Consider four possible versions of your preferences:

- **A:** Dislike soup, neutral on forests
- **B:** Neutral on soup, neutral on forests
- **C:** Like soup, neutral on forests
- **D:** Neutral on soup, like forests

![Perpendicular concepts using soup and forests: A (dislike soup, neutral forests), B (neutral on both), and C (like soup, neutral forests) lie along a continuous soup enjoyment scale with B at the midpoint, while D (neutral soup, like forests) rises vertically above B along an unrelated forests enjoyment scale with BD equals AB equals BC and equal diagonals AD equals CD](figures/soup_forests_perp.svg)

_Figure 16: Soup and forests have zero overlap, keeping D balanced between A and
C (AD = CD, perpendicular)._

Let's explain some of those difference relationships:

1. AB = BC: You can see that the difference between "neutral about soup" and
   "like soup" is the same difference as "neutral about soup" and "dislike
   soup."
2. AD = CD: The difference between liking soup and liking forests is the same as
   the difference between disliking soup and liking forests. (How you feel about
   forests is independent of how you feel about soup. That is, liking forests
   doesn't lean you toward liking or disliking soup.)
3. BD = BC: The _amount_ that I "like" forests can be measured in the same way
   as the amount that I "like" soup.
4. BD < AC: The range of feelings I can have about soup is greater than the
   range of feelings I can have about forests. (True because this diagram
   doesn't let you dislike forests.)

That's not every single difference relationship, just a few to help you get the
sense of how the reasoning works.

What would it look like if we have two concepts that are different, but not
fully perpendicular? Well, imagine that instead, we compared stew and soup. If
you have a feeling about stew, that probably influences your feeling about soup.

![Tilted non-perpendicular concepts using soup and stew: A (dislike soup), B (neutral), and C (like soup) lie along a horizontal soup enjoyment scale, while the stew scale tilts right toward C because liking stew leans toward liking soup, making CD visibly shorter than AD](figures/soup_stew_tilted.svg)

_Figure 17: Related tastes like soup and stew lean toward each other (CD < AD,
tilted rather than perpendicular)._

As you can see, liking stew and liking soup are related concepts---you get
closer to liking soup as you walk up the stew scale. (But wait, what about if
you dislike stew? Well, getting ahead of ourselves a bit, but that diagonal line
goes down below the A — B — C line and you get closer to disliking soup the more
you dislike stew, too.)

So that gives us some idea of what perpendicular and non-perpendicular
_reasoning_ would be.

#### 14.2 The Logic of Shared Midpoints

The one thing we haven't yet explained, in terms of pure reason, is why B would
be _shared_ between the concept of "soup" and "forests." Like, why would B be
the _same point_ on both lines?

Really there does have to be some common shared concept right at that neutral
point in order for the two axes to cross. In this case, instead of saying
"neutral," it's probably more accurate to say "no feeling." You can have "no
feeling" about both soup and forests, and it's the same concept.

This actually gives us an interesting principle about what the "neutral point"
of a dimension actually is:

**Neutral Point**: When we construct a new independent dimension, its neutral
point is the state in which the difference represented by that dimension is
absent.

When you have a normal X,Y grid and either X or Y is 0, that's what that 0
means.

#### 14.3 Our First Four Points Are Flat

Remember the diamond we could fold into a paper airplane in Figure 9? Can we do
the same thing with our four points in Figure 14?

![Before folding, the green circle halfway between A and C surrounds B. Folding the right wing along BD leaves AB and BC equal, but the straight line from A to C now misses B.](figures/frame_2d_fold_bd.svg)

_Figure 18: Try folding along BD. B is still equally far from A and C, but the
relationship with $(A,C)$ changes._

Uh oh, the relationship with $(A,C)$ is no longer the one we specified. Also, A,
B, and C are no longer straight, and we guaranteed they were straight in
[Section 12].

So our four points are already guaranteed to be in _exactly_ two dimensions.

### 15. Four Directions: The Two-Dimensional Reference Frame

Before point D existed, there was no concept of "up" or "down" or "above" or
"below" or "horizontal" or "vertical." After D exists, we know that our
one-dimensional reference frame represents a certain "direction" and D is in
_one_ perpendicular direction. We could say that "up" is defined, but not
"down."

So let's create our fifth point E and make B the exact midpoint of D and E, just
like we did when we extended our ruler in [Section 13].

$$
D \mathrel{-} B \mathrel{-} E
$$

$$
B \mathrel{-} D \mathrel{-} (D,E)
$$

That gives us our second straight 1D line D — B — E, perpendicular to our first
line A — B — C, directly at B!

![B is the midpoint of both AC and DE. The two lines cross at a right angle at B.](figures/frame_2d_point_e.svg)

_Figure 19: Four directions._

Since we can extend or subdivide both of those lines (in the same way that we
could extend or subdivide the one-dimensional "ruler") we now have our classic X
and Y axes for a two-dimensional universe: our two-dimensional reference frame!

### 16. The First Point on Our Grid

_Note: The remaining Sections of [Part II] are written by GPT-6.3 Astra based on
many rounds of previous work by me and Gemini 4 Neon. From this point forward
most of the logic is similar to other derivations of geometry, although it does
specially show how to use our system to accomplish these standard steps.
Exception: [Section 21] was written by me._

Okay, now we have two rulers that both use the same unit of measurement. How do
we use them to put a point somewhere that isn't on _either_ ruler?

Let's say I want to go one step to the right and one step up from B. I already
have C, which is one step to the right, and D, which is one step up. How do I
get the fourth corner of that square?

Well, let's just create it! We'll call it R. What do we have to decide about R?

1. $CR = DR = BC = BD$. That gives us four equal sides.
2. $BR = CD$. That gives us two equal diagonals.

![The sixth point R completes the square B–C–R–D. The four sides are equal and the two diagonals are equal. The dashed lines from A and E to R are equally long and longer than AC.](figures/frame_2d_square.svg)

_Figure 20: (a) The four corners of our square. (b) How R relates to A and E._

Why did we bother to say that $BR = CD$? Well, try folding the square along CD,
just like our paper airplane. Did you change the length of any of the four
sides? No! But you brought R closer to B, and now $BR < CD$.

Now look at Figure 20(b). Did you notice that we never said _anything_ about how
R relates to A or E? Could I decide, for example, that R was more similar to A
than to E?

No. There's only one place I can put R in the drawing and have my four equal
sides and two equal diagonals. And with R there, $AC < AR = ER$.

In fact, there's only one way left to rank _all_ the differences among our six
points. In our usual way of writing coordinates, R is the point `(1, 1)`.

#### 16.1 Another Way to Make the Square

Look at Figure 20(a) again. Where would we put the mark for $(B,R)$? Halfway
between B and R. But that's also _exactly_ halfway between C and D!

So what if we just created R and made $(B,R)$ the midpoint of C and D, using the
same two decisions we made in [Section 12]?

$$
C \mathrel{-} (B,R) \mathrel{-} D
$$

$$
(B,R) \mathrel{-} C \mathrel{-} (C,D)
$$

![On the left, an open circle marks (C,D) halfway along CD. On the right, the line from B through that mark continues just as far to R. The mark for (B,R) falls on the same open circle.](figures/frame_2d_square_midpoints.svg)

_Figure 21: The marks for $(C,D)$ and $(B,R)$ fall in exactly the same place._

Now we know exactly where R is. In the drawing, start at B and go to the middle
of CD. Keep going just as far in the same direction and there's R!

What's interesting here is that these are really two ways of making _the same
decision_. Once we have our reference frame, giving the figure four equal sides
and two equal diagonals forces the marks for $(B,R)$ and $(C,D)$ to fall in
exactly the same place. And putting those marks in the same place forces the
four sides to be equal and the two diagonals to be equal!

And how many points did we have to create where the diagonals cross? None!

### 17. Making Our Reference Frame Into an Actual 2D Grid

Let's go back to our first square in Figure 20(a). We got to R by going one step
to the right and one step up from B.

What if I want to go _two_ steps to the right and just one step up?

Well, that's easy. I already went one step to the right from D to R. Just extend
that line one more step, like we did with our ruler! Let's call the point we get
T.

But what if I hadn't made R? Do I have to construct a whole bunch of squares to
get to the point I want?

![On the left, extending DR by one step gets us to T. On the right, the midpoint of C₄ and D₂ puts T in the same place without using R.](figures/frame_2d_reach_plane.svg)

_Figure 22: Two ways to get to T, the point `(2, 1)`. Did we actually need R?_

Look at Figure 22(b). On our horizontal ruler, go two steps to the right of B to
get C₂. On our vertical ruler, go one step up. We're already there at D.

Now here's a funny thing to do. Go _twice as far_ as you wanted to go on each
ruler. That puts us at C₄ and D₂. Create a point exactly halfway between C₄ and
D₂.

Where did we end up? Right back at T!

How do we know? Put one finger on B and another on D₂. Now move both fingers
halfway toward C₄. Where did they end up? On C₂ and T. Your fingers are still
one directly above the other, but they're only half as far apart. So T is
exactly one step above C₂.

Try the same thing starting with your fingers on B and C₄ and going halfway
toward D₂. You'll find that T is exactly two steps to the right of D. And what
did we have to know about R to do any of that? Absolutely nothing.

(If you're wondering why that trick with your fingers always works in the space
we've built, see [Section 42].)

You can do this in any of the four quadrants. Extend A — B — C left and right
and D — B — E up and down as far as needed, and subdivide them as finely as you
want. Pick a mark on each ruler, go twice as far from B in each direction, and
take the midpoint between the results. If you only want to go in one direction,
of course, you already have the point on the ruler.

#### 17.1 Can We Always Keep Going?

What if I did this _both_ ways? I extended the line from D through R and created
T. Then I decided to put a point halfway between C₄ and D₂. Do I get another
point?

No. I find out something about T! It's the midpoint of C₄ and D₂.

Remember, creating a new point doesn't change a single relationship between the
points we already have. For example, I could have created T before I'd even
thought of C₄. Creating C₄ later doesn't move T.

So, can I ever run out of room to put a new point?

Well, take any two of our points. If we don't already have a point halfway
between them, we can put one there. We know that because in the drawing from
[Section 37.1] we can leave every point exactly where it is and put a dot
halfway between those two. The other half of that theorem tells us that the
Similarity answers we get from the new drawing are all consistent.

And how do I know there's always _some_ pair that doesn't already have a
midpoint? Think about whichever two points are closest together. If there were a
point halfway between them, they wouldn't be the closest points!

Of course, the Observer doesn't have to go looking for the two closest points in
the universe. I'm just pointing out that as long as there are only finitely many
points, we can always create another one.

### 18. Which Side of the Line?

Okay, now we know how to put a point two steps to the right and one step up. But
suppose I just _showed_ you T. How would you know it was to the right of B? For
that matter, how would you know which way "right" was?

Well, which end of our horizontal ruler did we decide to call "right"? C. Which
end did we call "left"? A.

Now remember the very first question about Similarity we asked back in
[Section 5]? Is a banana more similar to an apple or a zebra?

Take any point P in our plane, other than the four ends of our reference frame.
Let's ask that exact same question about P, twice.

1. **Is P more similar to A or C?** If $PA < PC$, it's on the left. If
   $PC < PA$, it's on the right. If $PA = PC$, it's on the vertical axis D — B —
   E.
2. **Is P more similar to D or E?** If $PD < PE$, it's above AC. If $PE < PD$,
   it's below AC. If $PD = PE$, it's on the horizontal axis A — B — C.

![The nine positions of P relative to the five-point cross. Comparing PA and PC gives left, centered, or right. Comparing PD and PE gives above, centered, or below. Both comparisons tie at B.](figures/nine_orientations.svg)

_Figure 23: The nine possible pairs of answers to those two questions._

Try it with T. It's more similar to C than to A, and more similar to D than to
E. So it's in the upper right quadrant. How about R? Exactly the same answers! I
know which _quadrant_ those two points are in. How would I tell them apart?
Well, R is equally similar to D and C. But T is more similar to C than to D!

Each question has three possible answers. Put the answers together and you get
nine possibilities---four quadrants, the four directions along the axes, and one
very interesting point right in the middle where _both_ answers are "equally
similar."

We already have that point. It's B.

Now, what would happen if we created _another_ point that gave us those exact
same two answers?

### 19. Building the Three-Dimensional Reference Frame

Well, we already did this once! Remember how we got off the line A — B — C? We
created a point D that was equally similar to A and C. The only point on the
line that could give us that answer was B. And D couldn't be B.

Let's go back to our five-point cross and do the same thing again. This time
we'll create a point F and make two decisions about it.

$$
AF = CF
$$

$$
DF = EF
$$

Look at Figure 23. Where in that whole picture can you put F?

Nowhere! The only point in that plane equally similar to both ends of each axis
is B.

![The five-point cross seen at an angle. F lies one unit from B perpendicular to both axes. G continues the line from F through B by one more unit, completing the third axis.](figures/frame_3d_ortho_axes.svg)

_Figure 24: (a) F gives us a third dimension. (b) G gives us the opposite
direction along that same axis._

Turn the paper so you're looking at it edge-on. F can come straight out of the
paper at B, at a right angle to _both_ axes. That's how we get our third
dimension.

How far out of the paper? Well, we haven't said! Let's make $BF = AB$ so we can
use the same unit on all three rulers. That's Figure 24(a).

Now create G and make B the exact midpoint of F and G, just like we did with D
and E in [Section 15].

$$
F \mathrel{-} B \mathrel{-} G
$$

$$
B \mathrel{-} F \mathrel{-} (F,G)
$$

How many differences are there between those seven points? Twenty-one. How many
different _sizes_ do we have to keep track of here?

Three! We have six equal arms like $AB$, twelve equal diagonals like $AD$, and
three equal differences all the way across the frame, $AC = DE = FG$.

### 20. Building a Three-Dimensional Grid

Let's go back to the first square we made in Figure 20. What if I want a point
one step directly above R, in the direction of F?

Well, R is already one step to the right and one step up on our piece of paper.
So I could tell you to go one step in each of three directions. But there's a
much simpler way to think about it. How many directions do I need to get from B
to R?

_One._ I can go straight from B to R!

So let's use B — R as one ruler and B — F as the other. Now we're right back to
our problem in [Section 17].

1. Extend B — R to P, with R the exact midpoint of B and P. Extend B — F to Q in
   just the same way.
2. Create S exactly halfway between P and Q.

![The square B–C–R–D lies in the horizontal plane. B–R–P and B–F–Q are straight, with equal steps on each. The midpoint S of PQ is directly above R, one unit out of the plane.](figures/frame_3d_grid.svg)

_Figure 25: The midpoint S of PQ is one step above R, at `(1, 1, 1)`._

Look at the triangle B — P — Q. R and S are the midpoints of two of its sides.
So going from R to S takes us in the direction of F, exactly half as far as
going from B to Q. That's the one step we wanted!

We could have started with _any_ point on our 2D grid. We could have gone two
steps below it by putting Q four steps from B in the direction of G. And we can
subdivide all three rulers just as finely as we want to.

In other words, if I tell you how precisely I want to locate something, you can
make the grid fine enough to do it. And if I come back tomorrow and say,
"Actually, I need it ten times as precise," you can keep right on going without
changing any of the positions you already established.

#### 20.1 Which Side of the Plane?

Ask our two Similarity questions from [Section 18] about S. You get exactly the
same answers you got for R! In fact, _every_ point on the third axis gives us
the same two answers we got for B.

So we need one more question. **Is the point more similar to F or G?**

Let's call the direction of F "above" the plane and the direction of G "below"
it. So S is above the plane, because it's more similar to F. R is equally
similar to F and G, so it's in the plane. As usual, we don't have to ask F or G
which way it is. We picked them to _define_ those directions.

That gives us three questions with three possible answers each, or 27 different
combinations. Eight of those are the 3D equivalent of our four quadrants, called
"octants." What are the other 19? Well, twelve are the four quadrants in each of
our three coordinate planes, six are the directions along the axes, and one is
still B.

### 21. Why Three?

Nothing in our axioms says we have to stop at three dimensions. I could create a
new point equally similar to A and C, to D and E, and to F and G. The only place
in our three-dimensional space that satisfies all three conditions is already
occupied by B. So the new point would give us a fourth dimension, and we could
go on doing this indefinitely. So why is the space we experience limited to
three dimensions?

Well, I can't prove that, but I do have a thought as to why the Observer might
_choose_ to limit space to three dimensions.

Remember that a Similarity comparison requires three objects? Well,
three-dimensional space is the first time you have three _axes_. It lets the
Observer reason about a question like "is the Y more similar to the X or the Z?"

#### 21.1 An Intuitive Exercise

Look at a corner of the ceiling, where two walls meet. Hold a pencil vertically
in front of you, point down, parallel to the vertical line where the two walls
meet.

Now tilt the pencil so the tip goes to the left. Which edge of the ceiling is
the pencil more similar to, in terms of its direction? Now tilt the pencil so
the tip goes to the right of the vertical line.

You can tell which way the pencil is tilted just by looking at three _lines_.
Even if you knew _nothing else_ about the universe, you could actually use those
three lines to reason about:

1. How your pencil is tilted.
2. Where your pencil is.
3. The shape of your pencil.

In other words, you don't have to personally reason about the location of every
point in the universe just to know where something is. You only have to reason
about the relationship of those three lines and then you can compare that to
your pencil.

## Part III. The Laws of Logical Consistency

What is the logical system that allows us to actually do what we just did?

### 22. The Nature of Truth

We are about to lay down a system of logic. Before we do so, there is one point
that we have to make that seems obvious, but must be said:

**Truth**: There is no truth or knowledge other than the Observer's decisions.

In traditional logic, it is often said "there are no unstated premises." I
believe the formulation here is more precise and useful.

This principle comes _before_ the axiom of Existence.

There is a corollary that is important to state to understand the nature of
logic itself: changing a decision also requires a decision.

**Persistence of Truth**: Any decision by the Observer remains true unless the
Observer decides to cancel it.

For the purposes of our logical arguments, we assume the Observer never decides
to cancel the axioms. Thus, decisions build upon each other.

### 23. The Logic of Space

At this point, it is worth discussing how the fundamental nature of logic
interacts with the axioms we are about to lay out, to help us understand certain
things.

At no point have we laid down a rule that says the Observer _must_ follow our
axioms. In fact, at any time, the Observer _could_ choose to make a decision
that violates any of these axioms. After all, the fundamental power we gave the
Observer is the power of decision.

Instead, what we are saying is: the Observer _chooses_ to follow the axioms
because the axioms we are about to explain enable _logic itself_, and as we have
shown above in [Part II], thus create space as we experience it. In other words,
space is constructed the way that it is because it is _logical_.

In every attempt I made to dispense with these axioms, including the ones we are
about to lay out, the universe or some part of it _became unknowable_. You
couldn't figure out where some point _was_, or you got yourself into "dead ends"
where you couldn't put down new points, or some other trouble.

Interestingly, this gets us into the Observer's _values_ to a certain degree.
Values are what guide its intentions, and can help explain logic and illogic
themselves.

Here are the first values we will lay out for the Observer:

**Knowledge**: The Observer values things being knowable over things being
unknowable.

**Freedom**: The Observer values Freedom (defined, for this paper only, as the
ability to keep creating Entities in order to have more that is knowable) over
Restriction (defined as any state that would prevent the creation of further
Entities or make something about Entities unknowable).

These are, interestingly, principles that are senior to logic. They explain "why
logic," at least in the context of creating space. Together these give us a key
_intention_ that the Observer has that we have to assume if we want to make our
arguments at all:

**A Logical Universe**: The Observer intends to create a logical universe.

Given that you can see around you right now the location, direction, and form of
things, it would seem that you do live in a universe where those things are
knowable.

This explains _why_ the Observer makes all the decisions we are about to lay
out: they provide a logical universe.

### 24. Transitivity

Let's start with the problem of circular reasoning.

To help us understand this, imagine that you have three people---Alice, Bob, and
Zed---and you want to rank their heights. There is an _illogical_ way you can
try to do this. You could say Alice is shorter than Bob, Bob is shorter than
Zed, and Zed is shorter than Alice.

![Height diagram of Alice (short) and Bob (taller than Alice) showing two conflicting ghost silhouettes for Zed: a tall blue Zed taller than Bob on the right, and a tiny red Zed shorter than Alice on the left](figures/circular_reasoning.svg)

_Figure 26: Circular reasoning---Zed can't be two heights at once._

In other words, if Zed is taller than Bob, and Bob is taller than Alice, then
Zed _must_ be taller than Alice.

Now think about that in terms of Similarity. What if I told you:

1. Silence is more like a whisper than speech.
2. Silence is more like speech than a shout.
3. Silence is more like a shout than a whisper.

All of a sudden, silence has become unknowable. We can rule all of this out with
one new axiom:

**Transitivity**: If A is at least as similar to B as it is to C, and at least
as similar to C as it is to D, then A must be at least as similar to B as it is
to D.

By "at least as similar" we mean either more similar or equally similar.

In other words, for any four Entities A, B, C, and D:

- If $B \leftarrow A \mathrel{-} C$ and $C \leftarrow A \mathrel{-} D$, then
  $B \leftarrow A \mathrel{-} D$.
- If $B \mathrel{-} A \mathrel{-} C$ and $C \mathrel{-} A \mathrel{-} D$, then
  $B \mathrel{-} A \mathrel{-} D$.
- If $B \mathrel{-} A \mathrel{-} C$ and $C \leftarrow A \mathrel{-} D$, then
  $B \leftarrow A \mathrel{-} D$.
- If $B \leftarrow A \mathrel{-} C$ and $C \mathrel{-} A \mathrel{-} D$, then
  $B \leftarrow A \mathrel{-} D$.

### 25. Selection

Before we continue, we have to clarify one thing. Remember when we said that
Entities have no inherent identity, and our labels are just a convenience? That
applies to all of our axioms. In particular:

**Selection**: When the Observer considers multiple Entities, it considers them
all simultaneously, with no inherent order.

In other words, it doesn't "first consider the similarity of B to A and Z and
then consider the similarity of A to B and Z." There is _no sequence_ in those
considerations. They are logically simultaneous.

For example, asking whether A is more similar to B or C is the very same
question as asking whether A is more similar to C or B. If A favors B, it favors
B whichever way I ask.

Surprisingly, that property _is necessary_ for all the rest of our axioms to be
valid, and so I had to state it here.

### 26. Collections of Collections

Collections can also contain other Collections.

A Collection of Collections would be written like $((A,B), (C,D))$.

A few clarifications are necessary:

1. **Collections Act Like Entities**: Collections can be treated as though they
   were Entities and be put into Collections. In this way, a Collection can
   actually contain any number of Entities.
2. **Defining "Distinct"**: Remember that the two members must be distinct. You
   cannot have two "copies" of the same Entity in one Collection (that doesn't
   make sense---that would require the Observer knowing the copy exists, which
   inherently creates another entity). Note: Collections act like Entities, and
   $(A,B)$ is _not_ distinct from $(A,B)$.
3. **Order Doesn't Matter**: $(A,B)$ and $(B,A)$ are the same Collection.
4. **Shared Entities**: Two different Collections _may_ have Entities in common.
   For example, it is perfectly fine for the Collections $(A,B)$ and $(B,C)$ to
   exist and even be in one collection together, like $((A,B),(B,C))$.

How many times can you do this? Well, how many sets of parentheses can you
write? There's no particular limit. Any Collection we actually consider has to
be one we could finish writing down.

It's worth noting that I _believe_ we could have written the axiom of Collection
to say that any number of Entities may be in a Collection (not just two), but
limiting it to two and then requiring Collections to be "nested" inside each
other makes reasoning about Collections simpler and makes it simpler to express
most of our following axioms.

### 27. Similarity of Collections

Remember the question we asked in [Section 7]? Is a date more similar to an
apple and a banana considered together, or to a zebra?

Well, we can ask that same sort of question about _three Collections_. Is
$(C,D)$ more similar to $(A,B)$ or to $(E,F)$?

How much freedom does the Observer have in answering a question like that? Let's
start with a slightly simpler example.

![Three scales run from an apple to a zebra. The banana and the date each appear near the apple. On the last scale the two fruits appear together near the zebra, with a question mark.](figures/collection_conflict.svg)

_Figure 27: If a banana and a date are each more like an apple than a zebra, how
can they be more like a zebra when you consider them together?_

What are the rules that prevent such illogical decisions from being made? This
is what the coming sections will cover.

### 28. Participation

Before we answer the question in Figure 27, there's something a little more
fundamental we have to work out. Which questions can we _ask_?

For example, is $(A,B)$ more similar to A or to B?

Count how many Entities we actually created in order to ask that question. Two!
Considering A and B together didn't create a third Entity. And remember that it
takes _three_ Entities to ask a Similarity question.

On the other hand, what if I asked you whether $(A,B)$ is more similar to A or
to C? Now we _do_ have three Entities: A, B, and C. Thus, it should be possible
(and is) to reason about how similar $(A,B)$ is to A vs C.

What's the rule that tells us which comparisons are "allowed?" Well, let's call
each Entity or Collection in a Similarity question a "participant," and then we
can set this axiom:

**Participation**: A Similarity comparison requires the participation of three
distinct individual (non-Collection) Entities, one from each distinct
participant.

In other words, you have to have at least three distinct real Entities for _any_
comparison. There has to be at least one Entity from each participant, and the
three have to be distinct Entities (not two of the same one).

So, you _can't_ compare $(A,B)$ to A and B. There are only two distinct
Entities.

You can't compare $(A,B)$ to $(A,B)$ and C. There are only two distinct
_participants_.

On the other hand, totally fine to compare $(A,B)$ to B and C, because you can
pick out A, B, and C separately from the three participants.

So, what if we want to compare $((A,B),C)$ to A and C? Here's how that ends up
working:

1. We select $(A,B)$ from $((A,B),C)$.
2. That's a Collection, not an individual Entity, so we select B from $(A,B)$.
3. Now, we have B, A, and C.

This isn't so much a reasoning process the Observer goes through. It's more us
here clarifying in the paper which comparisons are _impossible_ due to how the
axiom of Similarity is fundamentally constructed, and then setting a rule about
our _axioms_:

**Axioms and Participation**: Axioms about Similarity comparisons only apply
when every Similarity comparison they involve is possible per Participation.

If we can select three distinct Entities, one from each of three distinct
participants, we _can_ ask the question. Per Universal Similarity, it has
exactly one answer. If we can't, it has no answer at all. That's different from
answering "equally similar."

For example, in Figure 6 we can select B from B, A from A, and C from $(A,C)$.
Does that mean we just ask whether A is more similar to B or C? Well, no!
Picking out C tells us we can ask the question. We still have to consider _all_
of $(A,C)$ when we answer it.

### 29. Agreement

Okay, so something is obviously wrong with Figure 27. But what, specifically?
This leads us into our next axiom:

**Agreement**: If both members of a Collection give the same answer to a
Similarity question, the Collection gives that answer. If one member is equally
similar to both alternatives, the Collection gives the other member's answer.

In other words, if both of $(B,C)$ are more similar to A than Z, then $(B,C)$ is
more similar to A. But if B is equally similar to A and Z, then we go with C's
answer.

So, when both members can answer the question, the _only_ situation in which
Agreement leaves the Collection's answer up to the Observer is when either:

- B is more similar to A and C is more similar to Z
- B is more similar to Z and C is more similar to A.

(That is, when they are similar to opposite items.) However, other axioms may
also prevent those decisions, as we go.

The problem with the example in Figure 27 is that the Banana and the Date are
_both_ more similar to the Apple, and so the Collection _can't_ be more similar
to the Zebra.

Notice that in Figure 6 it's A that is answering the question. $(A,C)$ is one of
the things we're asking A _about_. Agreement doesn't give us that answer.

### 30. Equal Contribution

Let's say Alice and Bob are on a committee considering two proposals, P and Q.
Alice favors P and Bob favors Q. So we have $P \leftarrow A \mathrel{-} Q$ and
$P \mathrel{-} B \rightarrow Q$.

The committee is $(A,B)$ (Alice and Bob together). Since Alice and Bob disagree,
Agreement doesn't tell us what the committee thinks. Let's say I decide that the
committee favors both proposals equally.

$$
P \mathrel{-} (A,B) \mathrel{-} Q
$$

Now, if I'm Alice's friend, I might instead think of it as "Alice and the
Committee." That would be $(A,(A,B))$. The way that Agreement works, if I'm the
Observer, that means I must choose $P \leftarrow (A,(A,B)) \mathrel{-} Q$.
(Which makes sense, I value Alice's opinion equally with how I value the
Committee's opinion.)

If I'm Bob's friend, I might think of it as "Bob and the Committee,"
$(B,(A,B))$. Per Agreement, that gives me
$P \mathrel{-} (B,(A,B)) \rightarrow Q$.

![Alice favors P and Bob favors Q. Their committee favors both proposals equally. Considering Alice with the committee favors P. Considering Bob with it favors Q.](figures/grouping_committee.svg)

_Figure 28: Alice and the committee give us one answer. Bob and the same
committee give us the opposite answer._

How many Alices are there on the left side of Figure 28? Just one! I considered
Alice's opinion and I considered the opinion of a committee that Alice was on.

This gives us an intuitive understanding of our next axiom:

**Equal Contribution**: The two members of a Collection contribute equally to
it.

By "contribute" we mean they have equal participation in any Similarity
comparison (even if one collection is smaller or larger than the other).

If a member is itself a Collection, its two members share _its_ contribution
equally, and so on.

### 31. Uniqueness of Collections

Another problem we have is that there are an infinite number of ways you could
_choose_ to group the same Entities. However, some of those groupings are just
the same Collection in a different form. We already know this for simple
collections like $(A,B)$ vs $(B,A)$. How can we tell when two nested Collections
are actually the same?

Yes, there is an axiom that handles this for us:

**Uniqueness of Collections**: Two Collections are the same Collection if and
only if each individual Entity makes the same _total contribution_ to both.

So now, what is a "total contribution?" Well, basically, if we come across the
same individual Entity more than once when looking over a whole collection, we
"add up" all of its contributions.

_(Note: It may sound like we are inventing arithmetic here for "adding" things,
which would be outside of our axioms. However, there is a way to do this
entirely _without_ arithmetic, that is covered more completely and formally in
the [formal paper](formalized.md). I just thought it was unnecessarily complex
to describe it here---this "total contribution" concept is easier to
understand.)_

To understand this, let's bring in Carol (C) to our committee. I could consider
Carol's opinion together with the opinion of Alice and Bob's committee. Or I
could consider the opinions of two committees, one with Carol and Alice on it
and one with Carol and Bob on it. How much of a say does Carol get either way?

![Carol has half the say when considered alongside Alice and Bob's committee. She also has half the total say when she serves on both committees, one with Alice and one with Bob.](figures/grouping_contributions.svg)

_Figure 29: The width of each person's share shows how much of a say that person
has. Carol serves on both committees in the second example._

Here, each person gets the same amount of say in both groupings.

- In $(C,(A,B))$, Carol contributes as much as Alice and Bob together. Alice and
  Bob contribute equally.
- In $((C,A),(C,B))$, Carol contributes as much as Alice in the first committee
  and as much as Bob in the second. So again, Carol contributes as much as Alice
  and Bob together. And since the two committees contribute equally, so do Alice
  and Bob.

So yes, they're the same Collection. In fact, you couldn't put those two
Collections together into a new Collection. Remember, the two members of a
Collection have to be _distinct_!

Anywhere we use one, we can write the other instead, even inside another
Collection. It can't change which questions we can ask or any of the answers.

### 32. Separation

Let's go back to Alice and Bob. If I asked you, "Which one is Alice?" you could
point at the picture of Alice in Figure 28. But what if there were no pictures,
just dots with no labels? That's what Entities are really like. Could you still
tell Alice and Bob apart?

You could, actually: ask them about P and Q. Alice favors P and Bob favors Q.
Even if they agreed about every other proposal ever made, _one_ question lets us
tell them apart.

This gives us a concept that we have to define so that we can talk about it:

**Distinguishability**: Two participants are **distinguishable** if there is at
least one Similarity question which they answer differently.

Remember that the Entities the Observer creates have _no_ inherent qualities. If
there's absolutely nothing about any Similarity comparison that can ever tell
them apart, they are _the same Entity_. (In other words, there are not two
Entities, there is only one.)

This gives us our next axiom:

**Separation**: Once there are at least three individual Entities in the
universe, any two distinct individual Entities must be distinguishable.

Why three? Well, before there are three we can't ask any Similarity questions,
so the rule doesn't make sense. (Note that this is one of the reasons the
Observer has to exist---something has to be making a _sequence_ of decisions as
the universe is constructed, otherwise you get inconsistencies when there are
only one or two points.)

This is a requirement on the individual Entities the Observer creates. For
Collections, we already have the rule in [Section 31]. (Two Collections can have
different contributions and still give us exactly the same answers to every
question we can ask about both of them, so Separation does not work the same way
for them.)

#### 32.1 Separation of Just Three entities

There is a bit of a trick to apply Separation in a universe with just three
Entities, because you can't _ask_ one Entity two different Similarity questions
about other Entities in that universe. (Like, B can only say whether it's more
similar to A or C.)

The trick here is that B actually has four participants it can compare itself
to: A, C, $(A,C)$, $(B,C)$, $(A,B)$ and all sorts of Collections of Collections.
So you can apply Separation that way.

### 33. Balance

Now, let's put Carol on two committees, one with Alice and one with Bob. Alice
favors P and Bob favors Q. Carol is equally in favor of P and Q.

![Alice favors P, Bob favors Q, and Carol favors both equally. The committee of Alice and Carol favors P. The committee of Bob and Carol favors Q.](figures/committee_agreement.svg)

_Figure 30: Our two committees and what they favor._

We can tell these two committees apart, because they have different opinions
about P and Q.

Now I have a _different_ question. If I consider the two committees together,
$((A,C),(B,C))$, which of the two committees is that Collection more similar to?

![The Collection in the middle encloses both committees. Is it more similar to Alice and Carol's committee on the left, to Bob and Carol's on the right, or equally similar to both?](figures/committee_comparison.svg)

_Figure 31: The two committees are themselves the members of the Collection in
the middle._

Just looking at that, it looks pretty obvious that the Collection in the middle
is equally similar to both $(A,C)$ and $(B,C)$. We can see that when we look at
it, none of our axioms actually _say_ that, yet. Thus, our next axiom:

**Balance**: A Collection is equally similar to its two members.

### 34. Affinity

Now, let's take the exact same example we were working on in the Balance
section, above, and ask a different question: is $(A,C)$ more similar to the
Collection in the middle of Figure 31 or the committee on the right?

![Is Alice and Carol's committee more similar to both committees together on the left or to Bob and Carol's committee on the right?](figures/committee_member_comparison.svg)

_Figure 32: This time we're asking $(A,C)$ the question._

That's a bit tougher, because Carol is in all three groups. You can't compare
Carol to herself, but as long as you have three distinct Entities in three
distinct participants, you _can_ compare Carol to Collections containing Carol,
per Participation. (That can be hard to think about, but you can reason about it
intuitively: are you and your friend together more similar to you and your mom
or you and your dad?)

Well, to answer this, let's go back to Equal Contribution and analyze how much
"say" each person has.

![Carol has half the say in all three Collections. The other half goes to Alice in the first row, to Alice and Bob equally in the second, and to Bob in the third.](figures/committee_balance.svg)

_Figure 33: Carol has half the say in all three Collections, but Alice's and
Bob's say changes in the big Collection._

Okay, look at that figure. Is $(A,C)$ more similar to $((A,C),(B,C))$ or to
$(B,C)$? Well, at least in $((A,C),(B,C))$, Alice has _some_ say. She has _no_
say in $(B,C)$. And Carol's contribution is the same either way. So it looks
like $(A,C)$ is pretty clearly more similar to $((A,C),(B,C))$.

The interesting thing here, and the key point of this section is: $(B,C)$ would
_also_ be more similar to the big group than it is to $(A,C)$. This is an
example that helps us understand our next axiom:

**Affinity**: If the two members of a Collection are distinguishable, each is
more similar to the Collection than it is to the other member.

### 35. Stability

Let's say Alice, Bob, and Carol are trying to schedule a meeting. Each of them
has a proposal for when the meeting should end. Those three proposals are our
Entities A, B, and C.

Bob has one rule: he wants to get out of the meeting as early as possible. He
wants to end by 9:00, but Alice wants to end at 10:40. Carol wants to end even
later, at 11:00!

So if we ask Bob whose proposal he prefers, it's pretty obvious.

![Bob wants to finish at 9:00. He picks Alice's 10:40 over Carol's 11:00.](figures/stability_individuals.svg)

_Figure 34: Bob picks Alice. He gets out twenty minutes earlier._

What could I do to give Carol an advantage? Well, I could put Bob himself on a
committee with her. Let's give them equal say by splitting their proposals down
the middle. Thus, the committee proposes the meeting end at 10:00.

Now which proposal does Bob pick?

![Bob picks the committee's 10:00 over Alice's 10:40.](figures/stability_committee.svg)

_Figure 35: Now Bob picks the committee. He gets out at 10:00._

However, what if Bob only had a _quarter_ of the say on the committee? We could
do that by making a Collection out of the committee and Carol: $((B,C),C)$. Bob
has half the say on the committee, but the committee itself only has half the
say. So altogether Bob has a quarter of the say.

![Bob and Carol split the committee's half of the bar equally. Carol has the other half to herself.](figures/stability_quarter.svg)

_Figure 36: Bob gets half of the committee's half._

Now that whole group's proposal is 10:30. That's still better than Alice's
proposal, though.

![With a quarter of the say, Bob still picks the Collection's 10:30 over Alice's 10:40.](figures/stability_quarter_comparison.svg)

_Figure 37: Bob still doesn't want Alice's proposal._

Now, let's do it one more time. Let's make yet another Collection with Carol,
again.

![The Collection from Figure 36 gets half the bar. Bob has an eighth of the whole bar and Carol has the other seven eighths.](figures/stability_eighth.svg)

_Figure 38: Bob now only has an eighth of the say._

This reduces Bob's say quite a bit, which makes the overall Collection's
proposal 10:45.

![Bob now picks Alice's 10:40 over the Collection's 10:45.](figures/stability_eighth_comparison.svg)

_Figure 39: Bob goes back to picking Alice._

The important fact here is: we did not have to take away _all_ of Bob's say in
order for him to go back to preferring Alice. We just had to reduce his say
sufficiently in the Collection that he could eventually change his mind back to
Alice.

The example demonstrates our final axiom:

**Stability**: If B is more similar to A than to C, consider C together with B.
Then consider the resulting Collection together with C, and so on. At some
finite step, B must be more similar to A than to the Collection.

In other words, if Bob favors Alice over Carol, at some point his own
contribution to the Collection _must_ become small enough that he favors Alice
again. It could happen the very first time, or it could take a million steps. In
our example it took three.

### 36. Proof vs Construction

There is a different sort of reason that the Observer uses when _constructing_ a
universe from when we are _proving_ things about that universe.

In any universe the Observer is actually _constructing_, they cannot do an
infinite amount of reasoning. That is, no rule can require them to construct an
infinitely-nested set of Collections. No such Collections _actually exist_. The
same goes for creations, as we noted in [Section 8].

However, when we need to _prove_ things about the universe, we can make
statements about infinite things if the properties we are proving are inherently
guaranteed by the axioms.

For example, in [Section 35], Bob went back to preferring Alice after three
steps. But there's no upper limit on how many steps it _could_ take for
Stability to kick in. So when we prove things about Stability, we have to reason
about arbitrarily deep nestings of Collections.

This gives us two important principles about how we _use_ our axioms:

**Construction Reasoning**: Every construction in any real universe has to
finish in a finite number of steps. That includes _all_ the reasoning the
Observer does along the way.

**Proof Reasoning**: We can prove that something is true for an infinite number
of possible cases without having to consider each case individually.

In other words, we can _prove_ that our axioms create geometry by reasoning
about arbitrarily large numbers of points, Similarity questions, Collections,
etc. However, when the Observer actually _constructs_ the universe, there is
always a finite amount of reasoning involved.

Whenever we use these axioms, we should be clear about which one of these two
things we are doing.

#### 36.1 Collections of Collections in Proofs vs Construction

If you recall, back in [Section 7.2], I said that we _could_ build our grid by
just asking one type of Collection question: "is A equally similar to B and
$(A,C)$?" So why do we need Collections of Collections in our axioms? We need
them mostly only to prove things, not to construct our grid.

That said, you _can_ use Collections of Collections while constructing a
universe! [Appendix A] gives an example of how you can create exact thirds using
them (as opposed to a midpoint) if you want. It's just not _necessary_ to do
anything other than midpoint construction purely to build the grid in [Part II].

## Part IV. The Euclidean Representation Theorem

Now, how do all the axioms in [Part I] and [Part III] actually justify what we
did in [Part II]?

### 37. Euclidean Space Is Formed From Logical Consistency

Let's say the Observer has created some finite number of Entities. By Universal
Similarity, every Similarity question we can ask about those Entities and their
Collections has exactly one answer ([Section 28]). Even if the Observer never
"asks" such a question, the relationships _exist_ ([Section 36]).

Now, what happens if we insist that all those answers make sense _together_
(that is, every single one follows the axioms in this paper)? Magic happens: you
get **Euclidean space**.

#### 37.1 The Euclidean Representation Theorem

Assume you know every Similarity relationship and Entity in the universe. If
those Entities and relationships obey all of the axioms in this paper, then
there is a way to draw each individual Entity as a distinct point in Euclidean
space that preserves all of those Similarity relationships.

Conversely, the relative position of any finite set of points in Euclidean space
can be described exactly by a set of Entities and Similarity relationships that
follow the axioms in this paper.

(In other words, you can start from Similarity decisions and get space, or start
from space and know the Similarity decisions.)

Given any drawing in N-dimensional Euclidean space:

1. To answer "Is B more similar to A or to C?" look at which is closer to B in
   the drawing. If they're equally far from B, the answer is "equally similar."
   Any of the three can be a Collection.
2. When comparing a Collection, put a mark halfway between its two members in
   the drawing. If either member is itself a Collection, find its mark the same
   way. If the two marks coincide, the Collection's mark goes right there, too.

If two drawings give us the same answer to _every_ Similarity question,
including the ones about Collections, they have to be the same shape. You could
move the whole drawing, turn it around, flip it over, or enlarge or shrink it
uniformly. Even the number of dimensions you _need_ to draw it is fixed. (See
[Section 28 of the formal proof](formalized.md#28-proof-of-symmetry-comparison-and-uniqueness-t3).)

#### 37.2 Why Halfway?

Wait a minute. In the second instruction above, I told you to put a mark
_halfway_ between the two members of a Collection. How did I get away with that?

All we said in Equal Contribution was that each member of a Collection has half
the say. How did half the _say_ turn into half the _distance_?

##### 37.2.1 An Intuitive Explanation

Let's go back to our old friends Alice, Carol, and Bob. Remember the meeting in
[Section 35]? Alice wanted it to end at 10:40 and Carol wanted it to end at
11:00.

First, Bob considers just Alice's proposal. Then he gives Alice and Carol an
equal say. Let's say they split the difference and propose 10:50. Finally, Bob
considers just Carol's proposal.

![Alice proposes 10:40. With equal say, Alice and Carol propose 10:50. Carol proposes 11:00.](figures/alice_carol_contributions.svg)

_Figure 40: How much of a say does each person have?_

What changed the first time? Bob took half the say away from Alice and gave it
to Carol.

What changed the second time? He did _exactly the same thing_.

Now let's draw that. Where do we put the mark for $(A,C)$?

![The bars from Figure 40 line up with A at 10:40, the mark for (A,C) at 10:50, and C at 11:00. Each step takes us ten minutes later.](figures/contributions_to_midpoint.svg)

_Figure 41: Each time, the meeting ends ten minutes later._

##### 37.2.2 Why Does a Collection Represent A Halfway Point?

Up until this point, every time we have talked about splitting a "say" we have
just said that we _decided_ the members would split the difference. It turns
out, that's not an arbitrary decision---in our system of axioms, they _have_ to
do so.

Let's go back to Alice and Carol. Is $(A,C)$ equally similar to A and C? We
can't ask that question---we need a third Entity. So let's bring in Bob.

Now, let's put Alice, Bob, and Carol on a committee. We'll call it the Full
Committee. Now let's create three _more_ Collections:

1. The Full Committee plus Alice.
2. The Full Committee plus Alice and Carol.
3. The Full Committee plus Carol.

Here's what that looks like:

![The Full Committee has half the say in all three Collections. Alice gets the other half on the left, Alice and Carol share it equally in the middle, and Carol gets it on the right.](figures/meeting_balance.svg)

_Figure 42: Our three big Collections._

By Uniqueness of Collections ([Section 31]), the middle Collection _is_ the
Collection of the two outside Collections.

By Balance ([Section 33]), when comparing a Collection to its members, it is
equally similar to both.

The [formal proof](formalized.md#part-ii-the-euclidean-representation-theorem)
shows how we can use this logic to get a drawing with a halfway mark between two
points for _every_ Collection, starting with just the Similarity relationships.

### 38. How This Is Represented as Space

Okay, so now we know that $(A,C)$ can be represented as a "mark" halfway between
A and C. How do we put an actual _point_ there?

Look back at [Section 12] where we first made a midpoint.

What if we'd only made our first decision, $A \mathrel{-} B \mathrel{-} C$?

![The two blue sides of triangle ABC are equal. B is above the green mark for (A,C).](figures/midpoint_first_decision.svg)

_Figure 43: B is equally far from A and C._

You can see that _could_ be a triangle, so we don't know if those points are a
triangle or a line.

What if we'd only made our second decision, $B \mathrel{-} A \mathrel{-} (A,C)$?

![The blue side AB is as long as the green segment from A to the mark for (A,C). B is off the line.](figures/midpoint_second_decision.svg)

_Figure 44: B and the mark for $(A,C)$ are equally far from A._

Once again, that _could_ be a triangle (or a line).

We must make both decisions to get three points that can _only_ be drawn as a
line:

![The blue point B lies inside the green circle for (A,C), exactly halfway between A and C.](figures/two_midpoint_decisions.svg)

_Figure 45: Together the two decisions give us our first straight line._

#### 38.1 Why Does This Work?

$B \mathrel{-} A \mathrel{-} (A,C)$ says that the distance from A to B is half
the distance from A to C.

$A \mathrel{-} B \mathrel{-} C$ says that the distance from B to C is just as
long as the distance from A to B.

![Two straight steps, each half the length of AC, reach C exactly.](figures/midpoint_two_steps.svg)

_Figure 46: Two steps take me exactly from A to C._

So, with just three Entities, we can make two decisions about Similarity that
tell us _exactly_ where B is in relation to A and C. That gives us the start of
our ruler, and from there, the rest of Euclidean space as we described in
[Part II].

### 39. Why Distinguishability Matters

If you recall, the axiom of Affinity was:

> If the two members of a Collection are distinguishable, each is more similar
> to the Collection than it is to the other member.

Why did we have to say "if the two members of a Collection are distinguishable."
It's because sometimes you can't distinguish an Entity from a Collection, in
terms of Similarity.

Look at the blue dot inside the green circle in Figure 45. B is an individual
Entity, and $(A,C)$ is a Collection, but they would answer all Similarity
questions identically.

So what would happen if we had a Collection $(B,(A,C))$? B and $(A,C)$ are two
members of that Collection, but they are not distinguishable.

Well, where would we draw the mark for $(B,(A,C))$? Well, just like with all
Collections, it would go halfway between B and $(A,C)$, which is just right on
top of B. (That Collection is also not distinguishable from B.)

Now, let's ask: is B more similar to $(B,(A,C))$ or to $(A,C)$? Obviously, it's
equally similar to both, because it's in the same place as both of them.

(By the way, if you think that it's weird that you can have multiple Collections
that point to the same place, just think: how many different ways could you
_describe_ your location right now? But there's still only one body there.)

But if we hadn't put that qualification into Affinity, we would have been forced
to say that B is _more_ similar to $(B,(A,C))$ than to $(A,C)$. That's
impossible, those two things are in the same place per our other axioms. It also
would break the formal proof of the Euclidean Representation Theorem, which
requires $(B,(A,C))$ and $(A,C)$ to be in the same place.

#### 39.1 Reasoning Intuitively About Why Distinguishability Matters.

Let's look at this intuitively with our friends Alice, Bob, and Carol again.

Suppose Alice and Carol are on a committee together. Every time I ask Bob and
the committee the same question, I get exactly the same answer. Here are three
questions I asked them about some proposals P, Q, and R.

![Bob and the committee of Alice and Carol both pick P over Q, R over Q, and favor P and R equally.](figures/committee_same_answers.svg)

_Figure 47: Bob and the Committee completely agree._

If I covered up the pictures and the names, could you tell me which answers were
Bob's?

Despite that, can Bob join the committee? Of course! Let's give Bob half the say
and Alice and Carol's committee the other half. That's $(B,(A,C))$.

![Bob and the committee considered together still pick P over Q, R over Q, and favor P and R equally.](figures/committee_bob_joins.svg)

_Figure 48: A committee with all three of them._

Did Bob's joining the committee change a single answer? No. By Agreement
([Section 29]), every time Bob and the committee agree, that's the answer they
have to give when we consider them together. And they _always_ agree!

So did adding Bob make the committee _more_ like Bob? How could it? It already
gave exactly the same answers he did.

## Part V. Derived Theorems

There are many other principles that, in other forms of geometry, are considered
to be axioms. In our system, we derive them as theorems.

### 40. Symmetry

Back in [Section 9], we borrowed two results we hadn't proved yet, Symmetry and
Ordering. Let's start with Symmetry.

How different is A from B? Exactly as different as B is from A.

That sounds obvious when you're looking at the distance between two points. But
look at the question we started with in [Section 5]. We asked B whether it was
more similar to A or to Z. We didn't ask A _anything_. So how do we know that
when we turn around and ask A a question about B, we're talking about the very
same difference?

Because the theorem in [Section 37.1] gives us _one drawing_ that answers both
questions. In that drawing, the distance from A to B is the same whichever way
we go. So $AB$ and $BA$ are two ways of writing the same difference.

### 41. Ordering

We can put _all_ the differences into a single ordering, from smallest to
largest, allowing ties. How do we know? We can reproduce every Similarity answer
in the _same drawing_. So we can rank all the lengths in that drawing together.

### 42. Flatness

How do we know that lines in our universe are straight and not curved? You might
think that we already settled that in [Section 38.1] when we showed how one
point is exactly between two others. However, there is another situation in
which that _could_ be true.

Get a globe. Put A on the equator and C at the North Pole. Follow a line between
those two points and put a new point B right between them. If we measure
distances along the surface of the globe, B is in fact halfway between A and C.

![A is on the equator and C is at the North Pole. Matching ticks on the line of longitude show that B is halfway from A to C.](figures/flatness_globe.svg)

_Figure 49: It's just as far from A to B as it is from B to C._

So how do we _know_ if any space we have created is actually _flat_?

To demonstrate this, we have to draw triangles, not lines. Let's try drawing a
flat triangle and a triangle on the surface of our globe, just by adding a new
point, D.

![Triangle ACD on a plane and on a globe. On the globe, A and D lie on the equator and C is the North Pole.](figures/flatness_triangles.svg)

_Figure 50: On the globe, we put D a quarter of the way around the equator from
A._

If you look, you will see that both of those are triangles where $AC = CD = AD$.

However, now let's say we have B, which is the same midpoint between A and C
that we were talking about earlier, and we add a new midpoint M between C and D.

![The blue line goes from B to A and the orange line from B to M. The lengths shown below each drawing match on the left. On the globe, BM is longer.](figures/frame_2d_diagonals.svg)

_Figure 51: Is B more similar to A or to M?_

Now, notice something interesting: BCM in the flat triangle is also an
equilateral triangle. In fact, they _must_ have this relationship. Our axioms
force this statement:

**Flatness**: If B is equally similar to A and C, then $(B,C)$ is equally
similar to $(A,C)$ and C.

![B is equally similar to A and C. The mark for (B,C) is equally far from the mark for (A,C) and C.](figures/flatness_comparison.svg)

_Figure 52: If the two blue sides are equal, the two orange sides are equal._

The [formal proof](formalized.md#39-proof-of-flatness-paper-42-t6) explains how
this is forced.

This means that the sides of the smaller triangle must have the relationship
$BC = CM = MB$. But if you look carefully at the globe, you will see that the
sides have the relationship $CB = CM < BM$. So that sort of curvature is ruled
out. That's why this principle is called "flatness."

#### 42.1 Changing Scale

What if we wanted to shrink a triangle toward a point that wasn't one of its
corners?

![A favors B over C. Pairing A, B, and C each with D gives a smaller triangle with the same proportions. (A,D) favors (B,D) over (C,D).](figures/collection_preservation.svg)

_Figure 53: You can make Collections in between D and the triangle that would
let you place points there and scale the triangle in the direction of D._

You can see that there are Collections involving D that we could use to shrink
that triangle toward D. That changes the scale of the triangle without changing
any of the Similarity relationships among its three points. A very similar rule
to Flatness guarantees we can do this and preserve those Similarity
relationships.

**Preservation**: If A is more similar to B than to C, then $(A,D)$ is more
similar to $(B,D)$ than to $(C,D)$. If A is equally similar to B and C, then
$(A,D)$ is equally similar to $(B,D)$ and $(C,D)$.

### 43. Roundness

_Note: From this point forward, Part V was written by GPT-6.3 Astra and has not
yet been edited._

How do we know that a circle has to be round?

First off, what is a circle? Well, just to simplify this for our explanation, to
draw a circle, you pick a point on some flat plane and then draw all the points
that are a specific distance from that point.

That all sounds normal, but what if we change our definition of "distance?"

Ordinarily, to find the distance between two points, we square the horizontal
and vertical distances, add the squares together, and take the square root.

![Two points are 4 units apart horizontally and 3 vertically. The square root of 4 squared plus 3 squared is the square root of 25, or 5.](figures/ordinary_distance.svg)

_Figure 54: The old Pythagorean Theorem._

So if you draw a circle using that rule, it looks like this:

![An ordinary circle with its center marked.](figures/roundness_circle.svg)

_Figure 55: A circle drawn using squares and a square root._

What if instead we raised the horizontal and vertical distances to the _fourth_
power, added the results together, and took the fourth root? That would make a
"circle" look like this:

![A circle drawn using fourth powers looks like a square with rounded corners.](figures/roundness_square.svg)

_Figure 56: A circle drawn using fourth powers and a fourth root._

If we measure the sides of an equilateral triangle that way and then shrink it
by half, it's still an equilateral triangle. So Flatness doesn't solve this.
What _does_ prevent circles in our universe from looking like that? It's this
rule:

**Roundness**: If P and Q are each equally similar to A and B, then $(P,Q)$ is
equally similar to A and B.

![P and Q are each equally far from A and B. The mark for (P,Q) is also equally far from A and B.](figures/roundness_comparison.svg)

_Figure 57: If P and Q are each equally similar to A and B, so is $(P,Q)$._

Basically, this says that if two points are equally far from A and B, their
midpoint must be, too. The
[formal proof](formalized.md#40-proof-of-roundness-paper-43-t6) explains how our
axioms force this.

#### 43.1 Preventing Our Rounded Square

How does Roundness prevent a circle from looking like our fourth-power rounded
square from before? Let's draw them side by side. In each drawing, call the
center P. Put A at the top. To find B, go diagonally up and to the right from P.
On the rounded square, that takes us to the "corner."

![An ordinary circle on the left and a rounded square on the right. In both, A is directly above P and B is diagonally up and to the right of P.](figures/roundness_top_corner.svg)

_Figure 58: An ordinary circle and a fourth-power rounded square, side by side._

The center P is equally far from A and B. Where else could we put a point that's
equally far from A and B?

Well, how about right between them? Let's call that point Q.

![A line joins A and B in each drawing. Q is halfway along that line.](figures/roundness_midpoint_q.svg)

_Figure 59: In both drawings, $QA = QB$._

All good so far. But now put M halfway between P and Q.

![In each drawing the dashed line joins P to Q. The orange point M is halfway along it.](figures/roundness_midpoint_m.svg)

_Figure 60: M is halfway between P and Q._

By Roundness, M has to be equally far from A and B. In other words, $MA = MB$
must be true.

Well, we know that $PA = PB$, because that's how we defined "a circle." Let's
call the length of $PA$ 1. How long are $MA$ and $MB$?

![Q is halfway between A and B, and M is halfway between P and Q. On the left, MA and MB are both about 0.600. On the right, MA is about 0.543 and MB is about 0.651.](figures/roundness_corner.svg)

_Figure 61: Length measurements._

So you can see, circles in our universe must be round.

### 44. Betweenness

We know how to put B exactly halfway between A and C. How would we know if other
points are between A and C?

Let's pick two Collections in our universe. We'll draw one as a green circle and
the other as an orange circle.

![B is on the line between A and C. A and C are both closer to the green circle than to the orange circle.](figures/betweenness_agreement.svg)

_Figure 62: Which circle is closer to B?_

We aren't going to name them, because then we'd have to draw a bunch of other
points and complicate the example. Just imagine those Collections exist somehow.

You'll notice that A, B, and C all agree about how similar they are to the two
Collections (they are all more similar to the green one and less similar to the
orange one).

In fact, that is what it means for one point to be "between" two other points in
our universe.

**Betweenness**: B is between A and C if it agrees with A and C every time they
both favor the same Collection.

The [formal proof of Betweenness](formalized.md#32-proof-of-betweenness-t5)
provides the full explanation of how our axioms force this rule.

<a id="46-the-pythagorean-theorem"></a>

### 45. The Pythagorean Theorem

Let's put B halfway between A and C. Now let's add a fourth point D that's
equally similar to A and C.

![B is halfway between A and C. D is directly above B. The two blue sides from D to A and C have matching tick marks.](figures/pythagoras_perpendicular.svg)

_Figure 63: $BD$ meets $AC$ at a right angle._

Now let's consider the Collection $(A,D)$. Per Flatness ([Section 42]), that
gives us a smaller triangle with the same proportions.

![The blue point B lies inside the green ring for (A,C). The two orange sides from (A,D) to A and (A,C) are equal.](figures/pythagoras_flatness.svg)

_Figure 64: Flatness forces the two orange sides to be equal when we scale our
triangle down._

Now look at just the right triangle $ABD$.

![The mark for (A,D) is joined to A, B, and D by three orange lines with matching tick marks.](figures/pythagoras_radii.svg)

_Figure 65: Just the right triangle ABD._

You can see that the distance from $(A,D)$ to each corner of the triangle is the
same. Surprisingly, this _is_ the core principle that becomes the Pythagorean
Theorem:

**The Pythagorean Theorem**: If B is halfway between A and C, and D is equally
similar to A and C, then $(A,D)$ is equally similar to A and B.

Making that into the full Pythagoream Theorem that we actually know requires a
bit more work in the
[formal proof](formalized.md#25-proof-of-the-parallelogram-identity), but the
above rule is the conceptual core of it.

#### 45.1 Where Do the Squares Come From?

Okay, but when I went to school, the Pythagorean Theorem had a bunch of squares
in it. Where are those?

We just divided $AD$ into two equal pieces. Let's see what happens if we divide
that same line a different way.

Let's say $AB$ is 4 units long and $BD$ is 3 units long. We don't know how long
$AD$ is, so let's call its length $L$.

![The blue side AB is 4 units long, the red side BD is 3 units long, and the green diagonal AD has length L.](figures/pythagoras_lengths.svg)

_Figure 66: A right triangle with sides of different lengths._

Now, in the Euclidean drawing that [Section 37.1] guarantees we can make, draw a
dotted line from B that meets $AD$ at a right angle. We're just measuring things
in our drawing here, for the sake of this explanation.

![A dotted line from B meets AD at a right angle. It divides the triangle into a blue triangle next to A and a red triangle next to D.](figures/pythagoras_altitude.svg)

_Figure 67: The dotted line from B divides $ABD$ into two right triangles._

Okay, so you can see that we have a big right triangle and two smaller right
triangles inside of it. What if we turn all three triangles to face the same
way?

![The original triangle and the two smaller triangles all have their right angle at the bottom right. The corresponding sides are colored alike. The long green sides have lengths L, 4, and 3.](figures/pythagoras_similar.svg)

_Figure 68: Three triangles of the same shape, with corresponding sides in
matching colors._

How much did we shrink the original triangle to get the middle triangle? Well,
its longest side used to be $L$. Now it's 4. So we multiplied every length by
$4/L$.

![The smaller triangle has a green hypotenuse AB of length 4. Its blue side runs from A to where the dotted line meets AD.](figures/pythagoras_blue_piece.svg)

_Figure 69: The blue piece of $AD$ next to A is $4 \times 4/L$ units long._

And how about the last little triangle on the right of Figure 68? Its longest
side is 3, so this time we multiplied every length by $3/L$. Look at what
happened to the red side that used to be 3 units long.

![The smaller triangle has a green hypotenuse BD of length 3. Its red side runs from D to where the dotted line meets AD.](figures/pythagoras_red_piece.svg)

_Figure 70: The red piece of $AD$ next to D is $3 \times 3/L$ units long._

Now put those two pieces back together.

![The blue piece of length 4 squared divided by L and the red piece of length 3 squared divided by L make up the entire diagonal AD.](figures/pythagoras_total.svg)

_Figure 71: The blue and red pieces together span the full length $L$ of $AD$._

So:

$$
L = \frac{4^2}{L} + \frac{3^2}{L}
$$

Multiply both sides by $L$, and what do we get?

$$
L^2 = 4^2 + 3^2
$$

There's the traditional Pythagorean Theorem: $AD^2 = AB^2 + BD^2$.

### 46. The Triangle Inequality

_Note: From this point forward, Part V is written by GPT-6.3 Astra and has not
yet been edited._

Back in [Section 12], we decided that B was equally similar to A and C. Then we
asked, "Is A more similar to B or to $(A,C)$?"

We drew two answers to that question.

![AB and BC are equal. On the left the green mark for (A,C) is directly below B and closer to A. On the right B is inside the green ring for (A,C).](figures/triangle_inequality.svg)

_Figure 72: A's two possible comparisons of B and $(A,C)$._

What happened to the third answer? Could A be more similar to B than to $(A,C)$?

![Above, AB and BC are equal and lie on a straight line. Below, the green mark for (A,C) is farther from A than B is, putting C beyond its position in the first drawing.](figures/triangle_third_answer.svg)

_Figure 73: Our first decision about B and the third possible answer about A._

Um, something is weird in that picture. It looks like $AC$ has two different
lengths. That can't be true, according to our Euclidean Representation Theorem
in [Section 37.1].

This shows us the simplest form of the Triangle Inequality as expressed in our
system: If B is equally similar to A and C, then A cannot be more similar to B
than to (A,C).

That forces the traditional Triangle Inequality of $AC \leq AB + BC$.

#### 46.1 The Triangle Inequality as Logic

Wildly, what we just described above in simple terms as a basic version of the
Triangle Inequality actually extends to a broad general principle of our logic,
forced by our axioms:

**Two Entities cannot both be more similar to a third Entity than to a
Collection composed entirely of themselves.**

This lets us state the Triangle Inequality more precisely:

**Triangle Inequality**: Let T be any Collection composed entirely of A and C.
If A is more similar to B than to T, then C must be more similar to T than to B.
If A and C are both equally similar to B and T, then B and T are
indistinguishable.

In our formal proof, we
[prove the Triangle Inequality](formalized.md#22-proof-of-a-numerical-measure-for-the-ranking)
before we even know we can draw our points in Euclidean space.

#### 46.2 Collection Member Similarity

Believe it or not, we can generalize this even further, beyond just three points
to a relationship that any Collection must have. Let's go back to Alice, Bob,
and Carol again to demonstrate this.

Bob wants the meeting to end at 9:00, Alice at 10:40, and Carol at 11:00. We put
Alice and Carol on a committee $(A,C)$. They propose 10:50.

![Bob proposes 9:00. The mark for Alice and Carol at 10:50 is halfway between Alice's 10:40 and Carol's 11:00.](figures/committee_pair_time.svg)

_Figure 74: Alice and Carol's joint proposal._

Now let's have the two of them, together, split the difference with Bob. That
gives us our Full Committee, $((A,C),B)$. It proposes to end the meeting at
9:55.

![The purple dot at 9:55 is halfway between Bob's 9:00 and Alice and Carol's 10:50.](figures/committee_full_time.svg)

_Figure 75: The Full Committee's proposal._

Now a visitor walks in and says, "How about 10:25?" The point in between that
and the Full Committee's proposal is 10:10.

![A dotted line at 10:10 divides the timeline. Bob's 9:00 is on the committee's side. Alice's 10:40 and Carol's 11:00 are on the visitor's side.](figures/committee_visitor_time.svg)

_Figure 76: The dotted line is halfway between the two proposals._

But now, let's ask each person on the Full Committee, "Which of those two times
is closer to the time you wanted?"

Alice and Carol both prefer the visitor's proposal. Bob prefers the Full
Committee's.

Here is now the key question: **Could we have had a committee where _nobody_
preferred 9:55 to 10:25?** The answer is _no_.

**Collection Member Similarity**: Compare a Collection to something
distinguishable from it. If every individual member can make that comparison, at
least one must favor the Collection.

Look at the dotted line in Figure 76. For the Full Committee to be on its side
of that line, at least one of its individual members _must_ also be on that
side. That's true no matter how you group the Collections and compare them to
something else.

### 47. Non-Coincidence

_Note: From here on, Part V is written by GPT-6.3 Astra and has not been
edited._

In Figure 45, B and the mark for $(A,C)$ were in exactly the same place. Could
two different _points_ be in the same place?

No. The theorem in [Section 37.1] gives each individual Entity its own position
in the drawing. Why did we need that?

If two points occupied the same position, they'd give the same answer to every
Similarity question we could ask them both. Once we have at least three
individual Entities, that would violate Separation ([Section 32]). With just two
points there are no Similarity questions at all, and we can always draw the
points separately.

So if we go to put a point somewhere and there's already a point there, we've
found out something about that point. That's what happened with T in
[Section 17.1].

### 48. Linear Consistency

Let's say A, B, and C are on a straight line, and A, C, and D are also on a
straight line. How do I know it's the _same_ line?

In our drawing, there's only one straight line through A and C. So we can put
all four points in order along that line, starting from either end.

That's how we know that when we extend our ruler in [Section 13], the new point
is on a straight line with _every_ point on the ruler. We only had to use two of
them to extend it.

And if B is halfway between A and C, D can't be halfway between them, too. That
would put B and D in the same place, which we just ruled out in [Section 47].

### 49. Interchangeability

For this result and the next one, we don't even need the drawing. We can get
them just from Transitivity.

Let's say A is equally similar to B and C. Now I tell you A is more similar to B
than to D. Do I have to tell you how A compares C to D?

No. By Transitivity ([Section 24]), A must be more similar to C than to D. In
general, B and C are interchangeable for A in any comparison with D, whenever we
can ask all three questions. That doesn't mean they're interchangeable for
anybody _else_.

### 50. Most Similar

Suppose I give you a group of Entities and ask you which one A is most similar
to. Is there always an answer?

Yes, as long as the group is finite, there's at least one alternative, and A can
compare any two of them.

Pick one. Compare it to each of the others in turn, always keeping the one A is
more similar to. If there's a tie, keep either one. By Transitivity, the one
we've kept beats or ties everything we've considered so far. There could even be
a tie for first place among _all_ of them.

Here we're asking what _one_ Entity is most similar to. With Ordering
([Section 41]), the answers from _every_ Entity have to fit together.

### 51. Euclid's Common Notions

At the beginning of Book I of the _Elements_, Euclid gives us five
[Common Notions](formalized.md#ref-euclid). How many of those do we have to take
as axioms?

Let's say I've drawn the square in Figure 20. Once I've decided what to use as
my unit of length, do I get to make a separate decision about the _area_ of that
square?

No. Remember [Section 37.1]. If two drawings give us the same complete set of
answers, we can turn one around or flip it over, but once we've agreed on a
unit, we can't change its size or shape. So we have to agree on the area of the
square, too. The same goes for the volume of a cube, and we could keep going in
as many dimensions as we like.

So let's see how the five Common Notions work. I'll use lengths for the
examples. We could just as well compare two areas, or two volumes.

#### 51.1 Two Things Equal to the Same Thing Are Equal to Each Other

Remember when we first extended our ruler in Figure 12? We already knew that
$AB = BC$. Then we made $CP = BC$. So $AB = CP$, even though those two parts of
the ruler don't have a single point in common. By [Section 41], all three
lengths are tied in the same ordering.

#### 51.2 If We Add Equals to Equals, the Wholes Are Equal

Let's put B between A and C, and E between D and F, as in Figure 78. Suppose I
tell you that $AB = DE$ and $BC = EF$. Could $AC$ be longer than $DF$?

No. We know from [Section 46] that going from A to C by way of B takes us
exactly as far as going straight from A to C. The same goes for D, E, and F.
We've gone just as far on each step, so $AC = DF$.

![Two straight segments, AC and DF. The shorter parts AB and DE match, and the longer parts BC and EF match.](figures/common_notions.svg)

_Figure 78: Equal parts give us equal wholes. What if we start with the wholes?_

Notice that the two parts of the top line share B. Did we count anything twice?
No. A point has no length. In the same way, two squares can share a side when we
add their areas, because a line has no area.

#### 51.3 If We Subtract Equals from Equals, the Remainders Are Equal

This time I'll tell you that $AC = DF$ and $AB = DE$. Put your hand over the two
blue parts of Figure 78. We've covered up exactly the same amount of each line,
so what's left must be the same length. That is, $BC = EF$.

Did we ever have to give the Observer the ability to add or subtract? All we
asked it to do was put one point between two others and say which lengths were
equal.

#### 51.4 Things That Coincide Are Equal

Let's go back to our first straight line, with B halfway between A and C. Draw a
line from A to B. Now draw a line from A to the mark for $(A,C)$.

![On the left, the blue line goes from A to B. On the right, a dashed green line goes from A to the mark for (A,C), directly over the blue line.](figures/coincident_segments.svg)

_Figure 79: B and the mark for $(A,C)$ are in exactly the same place._

You just drew right over the first line, all the way from one end to the other.
How could the two lengths differ?

#### 51.5 The Whole Is Greater Than the Part

Look at Figure 78 again. Could $AB$ be as long as $AC$? Only if we had nothing
left to go when we got to B. But B and C are two different points, so they can't
be in the same place ([Section 47]). So $AB < AC$, and going the other way,
$BC < AC$.

What if we're talking about volume? Cut a corner off a cube. However small the
piece you cut off, as long as it has some volume, what's left has less volume
than the whole cube. If all you left out was the _point_ at the corner, how much
volume would you have left out? None at all!

So how many of the five did we have to take as axioms? None of them.

### 52. The Golden Ratio

Just for fun, how few Similarity questions would we have to answer to get the
**Golden Ratio**?

#### 52.1 A Triangle Inside a Triangle

Suppose we already know that C is between A and B. Let's call the mark for
$(A,C)$ M. How far is B from M?

Well, if we have a fourth point D, these three answers will tell us.

1. $A \mathrel{-} D \mathrel{-} (A,C)$, so $AD = DM$.
2. $D \mathrel{-} (A,C) \mathrel{-} B$, so $DM = MB$.
3. $A \mathrel{-} B \mathrel{-} D$, so $AB = BD$.

![A, M, C and B lie in that order on a line. The three blue lengths AD, DM and MB are equal. The whole base AB is as long as BD. The shaded triangle ADM has the same shape as the whole triangle ADB.](figures/golden_triangle.svg)

_Figure 80: What shape is the little blue triangle?_

The little blue triangle is exactly the same shape as the big one. Both have two
equal sides, and they share the angle at A.

How much did we enlarge the little triangle? Since all three blue lengths are
equal, we can do the whole comparison along the bottom of the picture. Divide
the whole line by the blue piece. Now divide the blue piece by the short piece.
You get exactly the same number both times!

$$
\frac{AB}{MB} = \frac{MB}{AM} = \varphi
$$

That's the Golden Ratio. So if $AM$ is one unit long, B is exactly $\varphi$
units away from the mark for $(A,C)$, or about 1.618 units.

#### 52.2 How Many Questions Was That?

Three? Well, how did we know that C was between A and B?

Go back to our definition of Betweenness in [Section 44]. It says what happens
_every time_ A and B agree. We can't count that as one Similarity question.

What if we don't even know whether any three points are on a straight line? It
turns out that [four ties](formalized.md#452-proof-from-four-ties-alone) among
Collections of five points can give us the whole picture in Figure 81. They even
put C between A and B for us.

![A, the mark M for (A,C), C and B lie in that order on a line. D is above B and E is below B. The right triangle ABD has AD to BD in the same ratio as MB to AM.](figures/golden_four_ties.svg)

_Figure 81: A different triangle. Exactly the same division of the line._

Try dividing the sloping side of the triangle, $AD$, by the upright side, $BD$.
You get the Golden Ratio again!

And if all we have to go on is a finite list of Similarity answers, that's
[the minimum](formalized.md#454-proof-that-three-ties-cannot-suffice) for
getting the Golden Ratio between two distances. Four ties and five points.

## Part VI. Acknowledgements

I am deeply indebted to thousands of years of mathematicians and philosophers. I
have attempted to cite every work that I depended on while drafting this in the
[Referenced Works in the formal paper], but it is certainly possible that I
missed somebody.

The single person who I am the most indebted to is L. Ron Hubbard, for
[The Factors](https://www.scientologyreligion.org/background-and-beliefs/the-factors.html)
and
[The Axioms of Scientology](https://www.scientologyreligion.org/background-and-beliefs/the-axioms-of-scientology.html).
Although the reasoning in this paper represents hundreds of hours of my personal
work (with some particular inspiration from OpenAI's GPT-6.3 Astra on the Laws
of Logical Consistency), Hubbard's work gave me the confidence that I _could_
build space from nothing but reason, even when I hit multiple
seemingly-insurmountable barriers along the way. It also provided the framework
of the Observer and its most fundamental capabilities.

---

## Appendix A: How Do I Get Thirds In a Single Dimension?

Look back at Figure 12 in [Section 13]. We took three equal steps from A to P.
If I decide that AP is my unit, AB is exactly a third of it! And AC is two
thirds of it. I can do the same thing with any number of equal steps. If I use
five steps as my unit, two of them give me two fifths.

"Wait a minute. I already decided that _AB_ was my unit. How do I get a third of
_that_?"

Well, if all I do is extend the ruler one AB at a time and cut segments in half,
I can get as close as I want to a third of AB, but I'll never get there exactly.

So let's have the Observer create one new point T with these two Similarity
relationships:

$$
A \mathrel{-} T \mathrel{-} (T,B)
$$

$$
T \mathrel{-} A \mathrel{-} (A,(T,B))
$$

How many points did we use? A, T, and B. You can pick all three of them out of
either comparison.

Now, wherever you see $(T,B)$, read it as X. Do you recognize those two
decisions? They're the ones we used in [Section 12] to make a midpoint! Only
this time we've put T halfway between A and _X_.

![A, T, the mark for X, and B occur in that order. T is halfway from A to X, and X is halfway from T to B.](figures/frame_1d_third.svg)

_Figure A1: Finding a third of AB without changing our unit._

How far is it from A to T? Exactly as far as it is from T to X, by the two
decisions we just made. And how far is it from X to B? Well, X is the mark for
$(T,B)$, so it's exactly halfway between T and B.

That's three equal steps from A to B. So $AT$ is exactly one third of $AB$!

### A.1 Starting With a Midpoint

Could we do it using just the kind of question in [Section 7.2]?

Well, let's go back to Figure 13. We've already created H and put it exactly
halfway between A and B. This time, let's create T with these two relationships:

$$
A \mathrel{-} T \mathrel{-} (T,B)
$$

$$
H \mathrel{-} T \mathrel{-} (T,A)
$$

![Before, H is halfway between A and B. After, T is one third of the way from A to B. The upper brackets show that T is equally far from A and the mark for (T,B). The lower brackets show that T is equally far from H and the mark for (T,A).](figures/frame_1d_third_from_midpoint.svg)

_Figure A2: A, H, and B stay right where they were. Only T is new. The open
circles are the marks for the two Collections._

The first says that $AT$ is half of $TB$. The second says that $TH$ is half of
$AT$. Together they put T exactly a third of the way from A to B, even if we
haven't decided in advance that T is on the line.
[Section 36 of the formal proof] shows why.

[Referenced Works in the formal paper]: formalized.md#referenced-works
[Section 36 of the formal proof]: formalized.md#36-proof-of-exact-thirds-paper-appendix-a-t5

<!-- Section links generated by tools/section_links.py -->

[Part I]: #part-i-the-foundations-of-space
[Section 5]: #5-similarity
[Section 7]: #7-collection
[Section 7.2]: #72-using-collections-to-construct-a-universe
[Section 8]: #8-reasoning-may-only-use-points-that-exist
[Section 9]: #9-degree-of-difference
[Part II]: #part-ii-constructing-space
[Section 12]: #12-the-first-line
[Section 13]: #13-the-one-dimensional-ruler-extending-and-subdividing-the-1d-line
[Section 15]: #15-four-directions-the-two-dimensional-reference-frame
[Section 17]: #17-making-our-reference-frame-into-an-actual-2d-grid
[Section 17.1]: #171-can-we-always-keep-going
[Section 18]: #18-which-side-of-the-line
[Section 21]: #21-why-three
[Part III]: #part-iii-the-laws-of-logical-consistency
[Section 24]: #24-transitivity
[Section 28]: #28-participation
[Section 29]: #29-agreement
[Section 31]: #31-uniqueness-of-collections
[Section 32]: #32-separation
[Section 33]: #33-balance
[Section 35]: #35-stability
[Section 36]: #36-proof-vs-construction
[Part IV]: #part-iv-the-euclidean-representation-theorem
[Section 37.1]: #371-the-euclidean-representation-theorem
[Section 38.1]: #381-why-does-this-work
[Section 40]: #40-symmetry
[Section 41]: #41-ordering
[Section 42]: #42-flatness
[Section 44]: #44-betweenness
[Section 46]: #46-the-triangle-inequality
[Section 47]: #47-non-coincidence
[Appendix A]: #appendix-a-how-do-i-get-thirds-in-a-single-dimension
