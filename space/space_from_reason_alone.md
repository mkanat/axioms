# Space From Reason Alone

Max Kanat-Alexander

December 11, 2026

## Abstract

You can build space exactly as we experience it (with orientation, dimension,
and distance) from just the concepts of differences and similarities. This
happens through a new set of concepts that help us understand what it
fundamentally means for logic to be consistent.

## Foreword

I have written this using language that is understandable by non-mathematicians.
However, it is still mathematically correct and provable, if occasionally
_slightly_ loose in its language. There is a separate document that contains the
[formal mathematical statements](formalized.md).

## 1. Logic and Illogic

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

## 2. The Observer

Before space exists, there is an **Observer** with no location, which occupies
no space, has no time, no energy, and no mass. It has one ability: the ability
to make decisions.

There are mathematical mechanisms to make space without this Observer, but every
one I found in a comprehensive survey of past mathematical literature ran into
logical contradictions at some point. Multiple earlier drafts of this paper hit
those contradictions very hard and could not continue. Of all the approaches I
examined, the only one that solved them was to have _something_ that can make a
_sequence_ of decisions that logically build on each other, but which only
_become_ true after being made.

Every time the Observer makes an arbitrary decision, we call this an "axiom."
Our goal here is to find the simplest set of axioms from which we can produce
space, and which logically "make sense" that the Observer would be able to make.
(Like the Observer can't just say "space exists," because there's no way to
describe "space" when it makes that decision.)

The Observer's first decision is:

**Existence**: The Observer exists.

## 3. Creation

To start off with, we must imagine that there is nothing. No space, nothing to
look at, nowhere to look _from_.

The next decision the Observer must make is:

**Entities**: Entities can exist that are not the Observer.

Such Entities have no identity or qualities. They do not occupy space or have
mass, because such concepts don't exist yet. All we know is that they are not
the Observer. The next (obvious) decision is:

**Creation**: The Observer can create Entities.

That Axiom isn't actually really necessary---it's not so much that "creation"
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

## 4. Difference

A single point is not very useful or interesting. We need a second point to
start to be able to reason about anything. This gives us our next Axiom:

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

## 5. Similarity

Now we have two points. We could go on happily creating new points, simply
knowing they are different from each other, and nothing else. However, we could
not build space from this.

To reason through the problem, think about it this way: you start off with two
points that are equally different from each other. You add a third point. You
could, through a series of other Axioms, build up the concepts necessary to
"draw" that as an equilateral triangle (two dimensions). With four points, you
could draw an equilateral pyramid (three dimensions). With five, you could draw
some four-dimensional shape, and so on. Basically, you could only have one shape
in the universe, and to have more, you'd have to keep adding dimensions. Since
this is obviously _not_ the space that we are experiencing, there must be
further Axioms.

This gives us our next Axiom:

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

### 5.1 Intuitively Reasoning About Similarity

You can reason about Difference and Similarity yourself, intuitively.

With just Difference, you could tell me that an apple is _not_ a banana, even if
all that existed in the whole universe was just one apple and one banana.

Then we add in Similarity. If I just say "is a banana more similar?" you would
look at me like I'm crazy. More similar to what? If I asked you "is a banana
more similar to an apple?" you'd also probably get annoyed with me---more
similar _compared to_ what? A question you can reason about would be "is a
banana more similar to an apple or a zebra?" And that's our A, B, and Z above.

### 5.2 A Syntax for Similarity

Instead of having to write out "A is more similar to B than it is to C" over and
over, we invent the following shorthand:

- $B \leftarrow A \mathrel{-} C$ — A is more similar to B.
- $B \mathrel{-} A \rightarrow C$ — A is more similar to C.
- $B \mathrel{-} A \mathrel{-} C$ — A is equally similar to both.

<!--
## 6. Degree of Difference

If B is more similar to A than it is to Z, then it's also _less_ similar to Z
than it is to A. This gives us automatically the concept of a "degree of
difference" as the opposite of similarity. You could say, "A and B are less
different, and B and Z are more different."

Because eventually we want to discuss "distance" (in terms of space) it's easier
for us to talk about "differences" than "similarities" in most of this paper, so
that's the terminology we will use.

This leads to our next Axiom:

**Comparability of Difference**: The difference between two Entities can be
greater, lesser, or equal compared to the difference between another two
Entities.

To be clear, the compared differences can share a point, so you can compare "how
different" A and B are with "how different" B and Z are.

We can write the difference between A and B as "AB" and the difference between B
and Z as "BZ."

![Three points A, B, and Z along a line with segment AB highlighted in blue and labeled AB, and the longer segment BZ highlighted in teal and labeled BZ, showing that AB is less than BZ](figures/degree_of_difference.svg)

_Figure 4: The difference AB is less than the difference BZ._

We can express that one difference is less than another as AB < BZ, or that they
are equal as AB = BZ.

Just to be clear, you cannot compare a difference to itself. You can only
compare two separate differences. (In other words, you cannot make the statement
AB = AB because no such comparison is possible.)
-->

## 6. Universal Similarity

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

This leads into our next required Axiom.

**Universal Similarity**: Any Entity has a Similarity compared to any two other
Entities.

In other words, _any_ point can be compared to any other two points.

This also gives us a definition of "a universe." If you can compare one point to
two others, those three points are all in the same universe.

What this means is that for our three points A, B, and Z, A can be compared to B
and Z, B can be compared to A and Z, and Z can be compared to A and B.

![Three separate comparison lines showing Universal Similarity: A closer to B than Z, B closer to Z than A, and Z closer to A than B](figures/universal_similarity.svg)

_Figure 5: A is more similar to B than Z, B is more similar to Z than A, and Z
is more similar to A than B._

## 7. Collection

Okay, now here is the magic, the one core rule that makes all of space behave
like it does and that also helps us understand the fundamental nature of logic
itself:

**Collection**: Any axiom that applies to an Entity also applies to any
collection of Entities.

When we say a "Collection," we just mean two distinct Entities, chosen in any
way you please. This axiom is _the_ organizing principle that causes space to
exist as we experience it. It (along with the logical rules that fully explain
how Collections work, in Appendix A) is the most significant discovery of this
paper.

It sounds extremely simple, but most of the power of our statements in the paper
actually come from this one axiom.

When we need syntax for a Collection, we write it like $(A,B)$.

### 7.1 Using Collections to Construct a Universe

The full details of Collections are in Appendix A. The
[formal proof](formalized.md) fully explains how those details work together to
guarantee normal (Euclidean) space.

However, most importantly, our axiom means we can compare the Similarity of an
Entity to a Collection. You can reason about this intuitively.

![A date is more similar to an apple and a banana considered together than to a zebra.](figures/entity_and_collection.svg)

_Figure 6: Comparing an Entity to a Collection._

There you can see that a date is more similar to the collection of (Apple,
Banana) than it is to a Zebra.

In fact, for constructing a universe, there's only one question you _must_ ask
that involves a Collection:

Given three Entities A, B, and C, is A more similar to B, more similar to
$(A,C)$, or equally similar to both? Well, let's imagine we drew all of these
relationships as triangles, and just said that more similar means "closer."
(Because that's what it means.)

![Three triangles with (A,C) halfway between A and C. From left to right, B is closer to A than (A,C) is, farther from A, and equally far from A.](figures/collection_three_options.svg)

_Figure 7: A preview of the geometry. Compare the blue line from A to B with the
green line from A to $(A,C)$._

You will notice that the magic is that $(A,C)$ acts identically to a point in
the middle of A and C. That's not an assumption we are making---it is a proven
fact based on the axioms in Appendix A.

---

## 8. Symmetry

Now we have the ability to compare all of our three points to each other. Let's
reason through this using our Apple, Banana, and Zebra example, from before.
Let's look at all three comparisons that Universal Similarity allows us to do,
and how we would think about them:

1. A banana is more similar to an apple than a zebra.
2. An apple is more similar to a banana than a zebra.
3. A zebra is equally different from an apple and a banana. (Comparing a zebra
   to an apple and a banana doesn't make any sense, so all we can say is just
   that "it's different," which is the same as saying "equally different from
   both.")

![Three lines showing the three comparisons of an apple, banana, and zebra: comparing banana has banana more like apple than zebra; comparing apple has apple more like banana than zebra; comparing zebra puts zebra equally different from both the apple and the banana](figures/three_differences.svg)

_Figure 6: The three differences of an apple, banana, and zebra._

Now, there's an interesting thing you can see in the diagrams in Figure 6. The
degree of difference between an apple and a banana in those first two diagrams
is the same. And the degree of difference between the middle item and the zebra
is the same. Plus look at something interesting:

1. In the first diagram, the apple and the zebra are absolutely different.
2. In the second diagram, the banana and the zebra are absolutely different.
3. In the third diagram, the zebra is equally different from both the apple and
   the banana.

So we start to see that we could draw this as a single set of relationships.

![An acute isosceles triangle with a stylized zebra at the top apex and an apple and banana close together at the bottom corners, showing the apple and banana closer to each other while the zebra is equally different from both](figures/apple_banana_zebra_triangle.svg)

_Figure 7: A triangle showing the relationships of the apple, banana, and
zebra._

You can see that no matter how we choose to compare these three items, each item
has the same _degree of difference_ compared to each single other item.

This gives us a new Axiom:

**Symmetry**: For any two points A and B considered alone, the degree of
difference between A and B is the same as the degree of difference between B and
A.

You can experience this in normal space:

1. Pick two spots on a flat floor.
2. Stand on the first spot.
3. Notice how far away the second spot is.
4. Now stand on the second spot.
5. Notice how far away the first spot is.
6. You noticed two identical distances.

That doesn't say "those two distances always look the same from anywhere you
stand." It just says "if you stand on the first point and look at the second,
you will see the same distance as if you stood on the second point and looked at
the first."

Not only is Symmetry logical, but actually, you _cannot_ build space as we
experience it without this Axiom of Symmetry, even if you look at the universe
from only a single viewpoint. There's a fascinating proof of this, but it's not
that interesting for this paper.

## 9. Transitivity

There is one other logical problem we have to deal with: circular reasoning.

To help us understand this, imagine that you have three people---Alice (AB), Bob
(BZ), and Zed (AZ)---and you want to rank their heights. There is an _illogical_
way you can try to do this: Alice is shorter than Bob, Bob is shorter than Zed,
and Zed is shorter than Alice. (AB < BZ < AZ < AB)

![Height diagram of Alice (short) and Bob (taller than Alice) showing two conflicting ghost silhouettes for Zed: a tall blue Zed taller than Bob on the right, and a tiny red Zed shorter than Alice on the left](figures/circular_reasoning.svg)

_Figure 8: Circular reasoning---Zed can't be two heights at once._

Thinking about that in terms of differences, we can see that it makes one set of
points have two different differences. (AZ in the above circular reasoning
example had two different possible "sizes.") This problem is fixed by one new
axiom:

**Transitivity**: Comparisons of differences are _transitive_. For any three
differences AB, CD, and EF:

- If AB = CD and CD = EF, then AB = EF
- If AB < CD and CD < EF, then AB < EF
- If AB = CD and CD < EF, then AB < EF
- If AB < CD and CD = EF, then AB < EF

Just to be clear, Transitivity applies whether or not the three differences
share points.

In other words, if Zed is taller than Bob, and Bob is taller than Alice, then
Zed _must_ be taller than Alice.

## 10. Ordering

Combining all of our axioms gives us a new principle:

**Ordering**: The differences that exist between points can be ranked from most
to least in exactly one way (with ties allowed).

Mathematicians refer to this as a "strict weak order."

## 11. Reasoning May Only Use Points That Exist

Okay, we are about to get into how we build space for real, but before we do,
there's a very important rule that we need to set down.

**No Imaginary Points**: Reasoning can only be done about existing points and
differences between those existing points.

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
points that "could" exist. You can't explain anything about points that exist
via points that don't exist, that doesn't make any sense.

### 11.1 Things That Don't Exist

Just to clarify, this means that the following things do not exist and never
will:

- Infinite numbers of points (the Observer possesses infinite potential to
  create new ones, but may not _reason_ based on points it has not created)
- Infinite "background space" or any sort of pre-existing "space"
- Any sort of universal "ruler" or "compass" that exists outside of our axioms

## 12. Multiple Dimensions

When you think through the implications of Symmetry and Ordering, you start to
realize that some types of logical relationships between three points _must
exist_, yet cannot be "drawn" on a single line.

![A triangle with a plain brown book at the bottom-left, a podcast microphone at the bottom-right, and colorful fireworks at the top. Each side is a separate labeled scale that extends outward and fades: how colorful between book and fireworks, loudness between podcast and fireworks, and number of words between book and podcast](figures/book_podcast_fireworks.svg)

_Figure 9: Three things that can each be compared with one other, but any two
are equally different from the third._

Figure 9 shows an example of this using normal logic about ordinary things that
we experience in our lives. As you can see, this is a "two dimensional"
relationship (it's a triangle instead of a line).

So this gives us the idea that some relationships have some sort of property,
something like a "dimension." However, this now provides us with a very
important question that we have to answer.

## 13. What Is A Dimension?

To understand the problem we face, imagine you have a universe consisting of
only four points A, B, C, and D, with these difference relationships: AB = BC =
AC = AD = CD < BD.

You have no idea if those represent a flat 2D diamond or something like a 3D
paper airplane.

![Four points A, B, C, D satisfying AB = BC = AC = AD = CD < BD shown as (a) a flat 2D diamond and (b) a folded 3D paper airplane](figures/hinged_diamond_2d_3d.svg)

_Figure 10: Four points that could either be a 2D diamond or a 3D paper
airplane._

This problem continues as you have more points. Ordering of differences alone
can never put an _upper limit_ on how many dimensions points are in: even five
points that _could_ sit on a 1D line _could_ be represented in 2, 3, or 4
dimensions, six points could live in up to 5 dimensions, etc. (The proof of this
is called Schoenberg's Theorem, if you want to look it up.)

There have been a shockingly large number of ways to try to solve this problem
throughout the history of mathematics. However, nearly _all_ of them fail if you
try to answer a single question: **what is a dimension?**

### 13.1 Past Attempts At Defining "Dimension"

If we start with a universe with nothing in it but ideas and the differences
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

What matters is that after a comprehensive review of the mathematical and
philosophical literature, I was left with only one reasonable rule to set
dimensions.

## 14. Difference of Differences

To explain how to set dimensions, first we need to set one more axiom.

As we noted in Section 6, all points have a knowable degree of difference
between them, and those differences can be compared to each other.

Can we somehow express _how much_ larger one difference is than another? And can
we somehow express this without imagining "numbers" or some other arbitrary
thing? (Remember, we can't use reasoning from outside the universe or our
axioms.) Yes we can, with just one new axiom:

**Difference of Differences (Gap)**: Any two unequal existing differences
between points have a **gap** between them, which can itself be compared in our
Ordering.

We write the gap between two differences AB and CD as gap(AB, CD). Note that the
order inside the parentheses has no meaning. gap(AB, CD) means the same thing as
gap(CD, AB). Also, if two differences are equal, swapping one for the other
gives an equal gap: if AB = CD, then gap(AB, EF) = gap(CD, EF).

![Three points A, B, C on a single straight line with AB less than BC less than AC: segment AB is highlighted in blue and labeled gap(AC, BC), and segment BC is highlighted in teal and labeled gap(AC, AB)](figures/excess_on_line.svg)

_Figure 11: The gap between each set of points on a line._

That all seems pretty simple. However, there are a few extra axioms we have to
set out in order to prevent illogical reasoning about _gaps_.

### 14.1 Gaps Are Smaller Than The Whole

The first new required new axiom is:

**Gaps Are Smaller Than The Whole**: A gap is always smaller than the larger
difference being compared. In other words, if AB < CD, then gap(AB, CD) < CD.

![Side-by-side comparison showing why a gap cannot be larger than the whole: on the left, AB and gap(AB, CD) together make CD so gap(AB, CD) is shorter than CD; on the right, an impossible gap(AB, CD) stretches past the end of CD](figures/gap_smaller_than_whole.svg)

_Figure 12: Gaps cannot be larger than the whole._

### 14.2 Gaps Are Complementary

To understand our next problem, imagine we have three people: Alice (youngest),
Bob (middle), and Carol (oldest). We are comparing the difference between their
ages:

- AB = age difference between Alice and Bob
- BC = age difference between Bob and Carol
- AC = age difference between Alice and Carol

And let's say that Bob is closer in age to Alice than to Carol, so AB < BC < AC.

This gives us three possible gaps:

- gap(AC, AB): How much bigger the Alice/Carol age difference is than the
  Alice/Bob age difference.
- gap(AC, BC): How much bigger the Alice/Carol age difference is than the
  Bob/Carol age difference.
- gap(BC, AB): How much bigger the Bob/Carol age difference is than the
  Alice/Bob age difference.

![Age timeline for Alice (youngest, A), Bob (middle, B), and Carol (oldest, C) showing AB less than BC less than AC, with AC, AB, and BC vertically aligned directly below their timeline positions so gap(AC, AB) aligns over BC, gap(AC, BC) aligns under AB, and gap(BC, AB) sits right beneath BC](figures/age_gaps_complementarity.svg)

_Figure 13: Our characters with their age differences and gaps._

Now imagine someone makes these two claims about these people:

1. gap(AC, AB) = BC: The Alice/Carol age difference is larger than the Alice/Bob
   age difference by exactly the age difference between Bob and Carol.
2. gap(BC, AC) < AB: The Alice/Carol age difference is larger than the Bob/Carol
   age difference by an amount that is _less_ than the age difference between
   Alice and Bob.

![Contradictory claims about Alice (A), Bob (B), and Carol (C): Claim 1 sets gap(AC, AB) equal to BC so AB plus BC fills AC completely, while Claim 2 sets gap(BC, AC) shorter than AB so gap(BC, AC) plus BC stops short of Alice and cannot make up AC](figures/age_gaps_contradiction.svg)

_Figure 14: Contradictory claims about our characters._

You can see in Figure 14 why these are contradictory statements: gap(BC, AC)
doesn't make sense, it doesn't agree with the rest of our logic. This is
resolved with an additional axiom:

**Gaps Are Complementary**: For any existing differences AB, CD, and EF where EF
is larger than both AB and CD, gap(AB, EF) compares to CD in the exact same way
that gap(CD, EF) compares to AB:

- If gap(AB, EF) = CD, then gap(CD, EF) = AB
- If gap(AB, EF) < CD, then gap(CD, EF) < AB
- If gap(AB, EF) > CD, then gap(CD, EF) > AB

Intuitively: the gap fills the whole "space" between the two differences
compared, so if you were to add the gap back to the smaller piece, you get the
size of the larger piece.

### 14.3 Gaps Cannot Violate The Ordering

For this next one, take our Alice, Bob, and Carol age-difference example again,
where we know AB < BC < AC.

Now imagine someone claims that gap(AB, BC) > gap(AB, AC).

![Age timeline for Alice (youngest, A), Bob (middle, B), and Carol (oldest, C) showing AB less than BC less than AC, followed by an impossible claim where gap(AB, BC) is larger than gap(AB, AC), which forces BC past the end of AC and contradicts BC less than AC](figures/gap_violates_ordering.svg)

_Figure 15: An impossible gap relationship._

Basically, that forces an impossible Ordering, where a gap is larger than it
possibly could be.

This is solved with another axiom:

**Gaps Cannot Violate The Ordering**: For any three unequal existing differences
AB < CD < EF, gap(AB, CD) < gap(AB, EF) and gap(CD, EF) < gap(AB, EF).

The mathematical term here is that gaps are "order preserving."

### 14.4 Combined Gaps Are Consistent

For this next one, let's add two more people to our Alice, Bob, and Carol
age-difference example: Dave (older than Carol) and Eve (older than Dave). Then,
let's compare everyone's difference from Alice. That gives us four differences:
AB < AC < AD < AE.

Now let's say that the age gaps between Bob, Carol, Dave, and Eve are all the
same size: gap(AB, AC) = gap(AC, AD) = gap(AD, AE).

![Age timeline for Alice (A, youngest), Bob (B), Carol (C), Dave (D), and Eve (E, oldest) with brackets marking the three equal consecutive steps gap(AB, AC), gap(AC, AD), and gap(AD, AE), and two overlapping 2-step brackets underneath for gap(AB, AD) and gap(AC, AE)](figures/overlapping_gaps_setup.svg)

_Figure 16: Our characters and how large their age gaps are._

Now imagine someone claims that the age gap between Bob and Dave is _less_ than
the age gap between Carol and Eve: gap(AB, AD) < gap(AC, AE).

![Side-by-side comparison of gap(AB, AD) and gap(AC, AE) with character portraits on the joints: Bob-Carol-Dave and Carol-Dave-Eve are both two equal steps of the exact same length, so claiming gap(AB, AD) is smaller than gap(AC, AE) forces an impossible red mystery overhang pushing a ghost Eve past the end](figures/overlapping_gaps_contradiction.svg)

_Figure 17: Two equal-step overlapping gaps cannot disagree._

That's logically inconsistent, and you can clearly see it in the figures.

The reason this is logically inconsistent, even in a world without numbers or
fixed sizes, is that those larger gaps are made of steps that share the same
middle gap. You can't make two different claims about the same middle gap.

In fact, the same logic applies whenever any two gaps are each made of two
consecutive steps in the Ordering, even when those steps _don't_ overlap. This
is solved with one last axiom about gaps:

**Combined Gaps Are Consistent**: Suppose one gap is made of two consecutive
steps in the Ordering (for example, AB < CD < EF splits gap(AB, EF) into gap(AB,
CD) and gap(CD, EF)), and another gap is also made of two consecutive steps
(whether or not they overlap). Pair up the two steps of the first gap with the
two steps of the second gap, in either order:

- If both pairs of steps are equal (or the same gap), then the two whole gaps
  are equal.
- If one pair of steps is equal (or the same gap) and the other step in the
  first gap is smaller, then the first whole gap is smaller than the second.
- If both steps of the first gap are smaller than their paired steps in the
  second gap, then the first whole gap is smaller than the second.

If you just assumed "gaps are subtraction," you would have gotten all of these
four extra rules about gaps automatically, more or less, but "subtraction"
doesn't exist in our universe yet, so we had to specify all of these properties
explicitly.

### 14.5 The Observer's Logical Sequence

This axiom of Difference of Differences is the one that most requires the
Observer, and why I could not write this paper without the Observer and its
explicit ability to make decisions. To understand why, let's reason through the
creation of the first three points in the universe:

1. Observer decides point A exists.
2. Observer decides the Axiom of Difference.
3. Observer decides point B exists.
4. Observer decides point C exists.
5. Observer decides all other Axioms up through Ordering are true.
6. This creates a ranking of differences, say AB < BC < AC.
7. _Only now_ does the Observer decide on the Axiom of Difference of Differences
   and its consistency rules (because this is the first time the Observer can
   "observe" multiple differences, to make a decision about them).
8. _Only now_ does the Observer decide on how the gaps are ranked for A, B, and
   C.

Before Step 8, there were 25 possible orderings for the _gaps_ between AB < BC <
AC.

![Four contrasting spatial gap rankings for AB less than BC less than AC: very narrow 2D, flat 2D, tall 2D, and 1D line in exact thirds](figures/gap_rankings_scalene.svg)

_Figure 18: Some of the gap rankings that could exist for AB < BC < AC._

After the Observer decides on the ranking, only one of those relationships
becomes true.

In general this sequence occurs any time the Observer creates a new point:

1. Create a new point, know it is different from all existing points.
2. Set its Similarity relationships to all existing points.
3. Use those relationships to rank its new gaps in the Ordering.

### 14.6 Why Not Magnitude?

Past mathematicians have built space in a way that _seems_ much simpler than
some of the arguments we are about to make in this paper, using the concept of
"Magnitude." Basically, this is the idea that you can _combine_ two differences.
You can think of it like addition: AB + BC. Then you make statements about
whether AB + BC = AC, or AB + BC < AC, or AB + BC > AC.

The problem is that this imagines some ability for the observer _other_ than
Difference and Similarity, some arbitrary idea of "combination" that doesn't
build up logically from previous axioms. It is hard to imagine how an Observer
that can only reason through Difference and Similarity would ever even _think_
of the idea of combination.

On the other hand, it is very easy to see how the Observer would decide that
gaps exist. If the Observer can ask "Is B more similar to A or C," then one can
easily imagine the jump to "Is BC more similar to AB or AC," which is just a
comparison of gap(AB, BC) and gap(BC, AC).

## 16. The Triangle Inequality

Now above I mentioned that there were 25 possible orderings for the _gaps_
between AB < BC < AC before the Observer decided on one. Interestingly, 11 of
those possible orderings cannot be drawn as any shape---they do not create valid
space as we experience it.

![Four invalid non-spatial gap rankings for AB less than BC less than AC: in every case, circular reach arcs for AB and BC cannot meet across AC, leaving two separate B endpoints and an unreachable middle span](figures/invalid_gap_rankings.svg)

_Figure 19: Some invalid orderings, showing what's wrong with them._

The axiom that solves this is one of the most well-known principles of Euclidean
geometry. However, instead of just saying "well, here's our axiom," let's look
through why this axiom would be logically decided by the Observer at this point.
Let's take an example that isn't about space, but just about reason.

Imagine you are thinking about Iced water (A), Lemonade (B), and Hot cocoa (C),
and you want to compare them in terms of temperature. Now imagine somebody tried
to make these claims:

1. Iced water and Lemonade are almost the same (AB is tiny).
2. Iced water and Hot cocoa are very, very different (AC is huge).
3. This means that gap(AC, AB) is very large.
4. (Here's the illogical part) Lemonade and Hot cocoa are almost the same (BC is
   tiny).
5. That means BC is smaller than gap(AC, AB).

![Three separate left-aligned lines with icons for Iced water (A), Lemonade (B), and Hot cocoa (C): AB is tiny, BC is tiny, and AC is huge, showing gap(AC, AB) and gap(AC, BC) are far larger than BC and AB](figures/triangle_inequality_violation.svg)

_Figure 20: An illustration of these illogical claims._

Intuitively, those statements don't make any sense. They are prevented by one
simple new axiom:

**The Triangle Inequality**: For any three points A, B, C, gap(AC, AB) can never
be larger than BC.

(A few readers might be wondering, "What happens when AC = AB? You can't measure
the gap!" That's right. No gap exists. The rule can't be applied and doesn't
apply.)

What's great is, this is a rule the Observer can follow, because of the logical
sequence of creation in Section 14.5. When placing a new point's differences and
gaps into the Ordering, the Observer already knows every existing difference and
gap, so it can check whether the new relationships violate the Triangle
Inequality.

## 17. Forcing Dimensions Through Gaps

Okay, so how do we force dimensions using our axioms of gaps and the Triangle
Inequality, without having to reason about points that don't already exist?

The trick is to walk up a "dimensional ladder."

1. We have a single point. That establishes our 0D reference frame.
2. We use that point as the basis for a line, our 1D reference frame.
3. We use that 1D frame as the basis for a plane, our 2D reference frame.
4. The 2D frame can be used as the basis for our 3D reference frame.

## 18. The First Line

Let's build the 1D reference frame first, using our Observer's logical sequence
from Section 14.5.

1. Start with a single point, A. That is our 0D reference frame.
2. Create a second point, B. By Difference (Section 4), we know only that A and
   B are different, giving us a single difference AB.
3. Create a third point, C. By Similarity, Symmetry, and Ordering (Sections
   5–10), the Observer sets C's differences to A and B so that AB = BC < AC.

_(Note: You don't have to start with AB = BC < AC. You can build space from any
set of three points with any difference relationship to each other. I picked
AB = BC < AC because it is the simplest relationship from which to build space.
However, Appendix B shows that you can still build a 1D reference frame---and
thus all of space---from any valid set of relationships among three points. It's
just a bit more complicated.)_

Now look at Step 3 of the Observer's sequence: deciding more specifically
"where" point B is (getting more specific about its Similarity relationships) by
ranking the gaps in the ordering. There is only one real gap to reason about
here: gap(AC, AB) (there is also gap(AC, BC), but because AB = BC, those gaps
are the same "size").

So the Observer now must decide where gap(AC, AB) sits in the Ordering relative
to AB (= BC) and AC, and must follow these rules:

- By Gaps Are Smaller Than The Whole (Section 14.1), gap(AC, AB) < AC.
- By the Triangle Inequality (Section 16), gap(AC, AB) can never be larger than
  BC (= AB).

That leaves the Observer with only two legal choices:

1. gap(AC, AB) < AB literally means "B lifts off the 'line' between A and C."
2. gap(AC, AB) = AB literally means "B is _exactly_ between A and C."

![Two legal choices when creating C with AB equals BC less than AC: either gap(AC, AB) is less than AB forming a non-straight 2D isosceles triangle, or gap(AC, AB) equals AB locking A, B, C onto a straight 1D line with B at the exact midpoint](figures/frame_1d_midpoint.svg)

_Figure 21: When the Observer creates C with AB = BC < AC, only two legal gap
rankings exist._

Remember, we don't really have "space," we just have reasoning about Entities.
But for the first time, we now have three Entities that can have only one
possible, _exact_ similarity relationship to each other. We have actually now
_defined_ "B is between A and C."

This gives us four properties of classic one-dimensional geometry:

1. **Betweenness**: We can say that B is "between" A and C. Definition: A point
   B is between A and C if AB < AC and gap(AC, AB) = BC.
2. **Straightness**: Points A, B, and C can be considered to be "straight"
   relative to each other. Definition: Any three points are "straight" if one
   point is between the other two.
3. **Midpoint**: B isn't just between A and C, it's _exactly_ between A and C.
   Definition: B is the exact midpoint of A and C if B is between A and C and
   AB = BC.
4. **Unit**: For the first time we can say _exactly_ how different two points
   are, which gives us a one-dimensional "ruler." We can say that the basic unit
   of distance measurement is AB, in our universe (or we could say it's AC, and
   that AB represents exactly "half" of AC). We could also continue to subdivide
   it by placing new exact midpoints between A and B, and thus continue to get
   smaller measurements. But AB is the fundamental "unit" to which everything
   would be compared.

This gives us, in terms of Entity comparisons, a one-dimensional "line." (It's
not really a line, though, it's just three points with a specific relationship
to each other. But when we say "line" going forward, we mean "any set of
mutually straight points.")

## 19. Non-Coincidence

You will see above in Figure 21 that for the first time, we have a point that
has some sort of _exact position_. B is _exactly_ between A and C. All distances
are still relative, but the relationship of B to A and C is now exact.

Now, if you recall, Entities have no actual identity. We are labeling them
things like A, B, and C, but that is simply a convenience for us, the readers.
The Observer only knows that Entities exist, are different, and have definable
Similarity relationships. The only way that the Observer could _know_ any
particular Entity would be by knowing exactly how it relates to other Entities
(especially how it relates to these first three).

Thus, in order for the Observer to preserve reason (the ability to differentiate
between two Entities), they must set a rule at this point:

**Non-Coincidence**: No two points may occupy the same exact position.

What exactly "same exact position" means, mathematically, will be explained by
further axioms we lay down as we go. We have mostly just laid down this rule to
help understand our other upcoming axioms.

## 20. Linear Consistency

In order to preserve Non-Coincidence, the Observer now must lay down an axiom
about straightness and midpoints.

### 20.1 The Problem of Overlapping Midpoints

Before we go into this, let's explain why this is necessary. Let's say we have
our line from Figure 21, where gap(AC, AB) = AB. What happens if I try to add a
point D and also try to claim that it's the midpoint of AC by saying AD = CD =
AB and BD = AC with gap(AC, AD) = AD?

![Trying to add a second midpoint D between A and C: (a) on a straight 1D line, D collides directly with B; (b) without Linear Consistency, A, B, C, and D can form a closed 4-point loop where AB equals BC equals AD equals CD less than AC equals BD, making both B and D midpoints of A and C](figures/frame_1d_second_midpoint.svg)

_Figure 22: A second midpoint between A and C?_

We seem to have two options: have two points occupy the same exact position
(which we have forbidden) or _curve space itself_.

To understand why this is illogical, look at Figure 22(b). Suppose I tell you,
"Start at the midpoint of AC." Which point did I just tell you to start at? B or
D? Remember, there's no "point" in the middle of that "circle."

I just told you _exactly_ how far you are from A and C, and you still can't tell
me where you are---a standard form of illogic (an unknowable state).

Now let me tell you, "Go halfway from where you are to A." Did I just tell you
to cut AB in half or to cut AD in half?

### 20.2 Reasoning in Curved Space

Fascinatingly, I tried very hard to find a valid example of _reasoning_ that
would use curved space and could _not_ find one that was valid in the physical
universe, or even in purely conceptual reasoning. Any time you place four points
into that configuration, if you want to reason about them, you need two separate
axes to compare them on, putting you right back into normal straight space, even
in a world of _pure reason_. Let me give you a few examples that _seem_ like you
can reason about them that way, but it turns out that you can't.

The first is imagining the concept of "coffee orders." You could imagine that
you have two "qualities" that coffee can have: hot vs iced, and milk vs black.

![Four coffee orders arranged in a loop attempting to illustrate two midpoints: A (Hot black coffee) at left, B (Hot coffee with milk) at top, C (Iced coffee with milk) at right, and D (Iced black coffee) at bottom. Arcs AB and CD represent differing only in milk, arcs BC and AD represent differing only in temperature, all four single-property differences are equal, and both opposite pairs AC and BD represent differing in both temperature and milk.](figures/coffee_loop_example.svg)

_Figure 23: Four types of coffee orders._

Wow, that looks like perfect reasoning in curved space. Unfortunately, nope, it
does not match how that actually works in the physical universe. In the physical
universe, between any two temperatures (from "cold" to "hot") and any two
amounts of milk (from "black" to "milky"), you can always distinguish a finer
intermediate point whenever you want. The real reasoning requires two
scales---two straight, normal axes.

Another example is four beats in a rhythm: Beat 1, Beat 2, Beat 3, Beat 4. Beats
2 and 4 are the same distance that Beats 1 and 3 are from each other, but the
gap between each beat is identical. But once again, no, real beats are just
arbitrary points you have chosen on a linear scale of time.

Every single example I tried failed like that. I am unable to discover any
useful form of "curved space" reasoning that could be validly applied to any
_real_ problem. Every example breaks down into either:

1. The claim that absolute binary states exist (which is not true; all such
   states are more correctly modeled as arbitrarily subdividable gradients
   between two unreachable absolute states).
2. The idea of repeating cycles (which are imaginary, because all such cycles
   actually happen linearly in time).

As such, much to my surprise, it does seem like if we want to solve real
problems, our next axiom (which solves all of these problems) is logically
required.

### 20.3 The Axiom of Linear Consistency

**Linear Consistency**: Whenever A, B, C are straight and A, C, D are straight
(for four different points), all four points must fall into a single strict
order P₁, P₂, P₃, P₄ where P₂ is between P₁ and P₃, P₃ is between P₂ and P₄, and
both P₂ and P₃ are between P₁ and P₄.

Basically, you can't specify an Ordering that would cause two points to be in
the same place on a line.

There are actually lots of other forms of illogic that Linear Consistency fixes,
too, but the Curved Space example was the easiest to explain.

<!--
  (1) Given §§14 and 16 (which already imply Menger's M1–M4), Chvátal (2002) proved there are exactly 9 possible 4-point betweenness patterns, and our 1-sentence Linear Consistency kills ALL 6 broken ones at once—not just loops, but also branching Y-forks, bent chains, tripods, and thick diamonds. (Do NOT weaken it to "if 2 triples are straight, all 4 are straight" [Menger's Zweitripeleigenschaft], which fails to rule out the 4-point loop!)
  (2) Fano (1892) and Veblen & Bussey (1906) proved that without strict linear order, stepping along a line by midpoint reflection can wrap around after any prime number p of steps (and no finite N-point non-coincidence rule can kill all primes!). Our 4-point Linear Consistency kills every prime wrap-around simultaneously.
  (3) Linear Consistency immediately guarantees that any two points determine a unique line and that ANY finite set of mutually straight points falls into one global strict linear order (not just our §21 ruler).
-->

## 21. The One-Dimensional Ruler: Extending and Subdividing the 1D Line

Thanks to the way our Axioms are structured, we can both extend our 1D line as
far as we want and subdivide it as finely as we want.

![Extending the locked 1D line past C: placing P with CP equals AB and gap(AP, AC) equals AB extends A-B-C past C in equal integer steps](figures/frame_1d_extend.svg)

_Figure 24: Extending a line past its end point._

**Extending past C:** Have the Observer create a new point P with CP = AB, BP =
AC, and AP > AC, and rank its gaps so that gap(BP, BC) = CP and gap(AP, AC) =
CP.

Because gap(BP, BC) = CP and gap(AP, AC) = CP, P is "straight" with A, B, and C
(C is "between" B and P).

You can keep repeating this indefinitely past C, or turn it around and do it
indefinitely past A (via AP = AB, BP = AC, CP > AC, with gap(BP, AB) = AP and
gap(CP, AC) = AP).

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

![Subdividing the locked 1D line by exact halving: placing H with AH equals HB and gap(AB, AH) equals AH bisects AB cleanly](figures/frame_1d_halve.svg)

_Figure 25: Subdividing AB into smaller segments._

**Subdividing (exact halving):** To bisect any segment on the line that doesn't
already have a midpoint (such as AB), have the Observer create a new point H
with AH = HB < AB and rank gap(AB, AH) = AH. That locks H strictly on segment AB
as its exact midpoint, just like we did to fix B between A and C. Repeating this
cuts segments into halves, quarters, eighths, and so on, to arbitrary precision.

Now, you might be wondering, "Okay, but what if I want _thirds_?" Well, see
Appendix C for how to do that! There are also lots of other exact relationships
you could derive. Appendix B has examples of various other ratios that go beyond
halves and thirds. You could, in fact, choose to use _any_ of those as your
basis of unit distance or other calculations. We just chose midpoints and
halving because it's the simplest to explain and build the foundations of the
universe with.

## 22. Perpendicular Points

Okay, now we have our one-dimensional reference frame, and a one-dimensional
ruler if we want it. Now, how do we expand this into multiple dimensions?

Well, first we need to have points that we know _can't_ be on the 1D line (a
point that is not straight with any of our existing points).

To make our lives easier, we will give this point a particular type of
relationship with the first three points. _(Note: Once again, just like when we
were setting up our 1D reference frame, there are less-efficient ways to
accomplish this with more points, but we are going with the simplest mechanism.
Every other mechanism also needs the axioms defined in the rest of this paper,
so they don't change anything interesting.)_

Starting from the 1D Reference Frame we are building on, we create a point D
with these particular relationships:

- BD = AB
- AD = CD, with AB < AD = CD < AC
- gap(AD, AB) < gap(AC, AD)

In full, that makes the complete ordering of these four points:

- **Differences:** AB = BC = BD < AD = CD < AC
- **Gaps and differences together:** gap(AD, AB) < gap(AC, AD) < AB = BC = BD =
  gap(AC, AB) < AD = CD < AC

![Creating fourth point D with BD equals AB and AD equals CD forces D strictly off the straight line A-B-C at a right angle to AC at midpoint B](figures/frame_2d_point_d.svg)

_Figure 26: Point D is forced to be perpendicular to AC, right at B._

Drawn out in normal, Euclidean space, that gives points B and D a specific
relationship. (Note: we don't yet _have_ normal Euclidean space at this point in
our axioms---we will solve that in coming sections.)

This lets us define a new term:

**Perpendicular**: when B is the exact midpoint of A and C, a point D off line A
— B — C is perpendicular to AC at B if AD = CD.

Now, why is D _guaranteed_ to be off the entire line A — B — C? The simplest
explanation is:

1. D is a new point distinct from B (the unique midpoint of A and C).
2. A and D are equally as different as C and D are (AD = CD).

Even without all the other relationships specified in the Ordering, with just
those relationships set, D _can't_ be straight with A — B — C.

![Everywhere D could sit given AD equals CD and D distinct from B: (a) in 2D, anywhere along the vertical midline through B except B itself; (b) in 3D, anywhere on the entire vertical plane perpendicular to A-B-C at B except B itself](figures/frame_2d_d_locus.svg)

_Figure 27: Everywhere that D could be with just those relationships._

You can see that in any number of dimensions, the one place D _cannot_ be is on
the line. Another thing you can see is that everywhere it _could_ be is
somewhere that we would consider "perpendicular" to the line A — B — C when
thinking of normal geometry.

### 22.1 Perpendicular Concepts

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

_Figure 28: Soup and forests have zero overlap, keeping D balanced between A and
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

And gaps help fix the relationships of our points. For example, gap(AC, AB) = AB
says "the concepts of liking, feeling neutral, and disliking soup are all one
straight scale."

That's not every single difference relationship, just a few to help you get the
sense of how the reasoning works.

What would it look like if we have two concepts that are different, but not
fully perpendicular? Well, imagine that instead, we compared stew and soup. If
you have a feeling about stew, that probably influences your feeling about soup.

![Tilted non-perpendicular concepts using soup and stew: A (dislike soup), B (neutral), and C (like soup) lie along a horizontal soup enjoyment scale, while the stew scale tilts right toward C because liking stew leans toward liking soup, making CD visibly shorter than AD](figures/soup_stew_tilted.svg)

_Figure 29: Related tastes like soup and stew lean toward each other (CD < AD,
tilted rather than perpendicular)._

As you can see, liking stew and liking soup are related concepts---you get
closer to liking soup as you walk up the stew scale. (But wait, what about if
you dislike stew? Well, getting ahead of ourselves a bit, but that diagonal line
goes down below the A — B — C line and you get closer to disliking soup the more
you dislike stew, too.)

So that gives us some idea of what perpendicular and non-perpendicular
_reasoning_ would be.

### 22.2 The Logic of Shared Midpoints

The one thing we haven't yet explained, in terms of pure reason, is why B would
be _shared_ between the concept of "soup" and "forests." Like, why would B be
the _same point_ on both lines?

Really there does have to be some common shared concept right at that neutral
point in order for the two axes to cross. In this case, instead of saying
"neutral," it's probably more accurate to say "no feeling." You can have "no
feeling" about both soup and trees, and it's the same concept. (Now,
interestingly, you know which axis you are reasoning on, but that's because
you're comparing B to some other point at any given time, and you choose to
compare how similar it is to A vs C or D vs...well, hmm, that's a
problem---we'll get to that soon.)

This actually gives us an interesting principle about what the "neutral point"
of a dimension actually is:

**Neutral Point**: When we construct a new independent dimension, its neutral
point is the state in which the difference represented by that dimension is
absent.

When you have a normal X,Y grid and either X or Y is 0, that's what that 0
means.

### 22.3 A Four-Point Universe Is Illogical

There is a _very_ strange problem you run into when you try to prove things
about a universe with exactly and only four points: none of our rules so far
guarantee that those four points live in _flat_ space. There are still Orderings
we could propose that would produce hyperbolic space, where space is sort of
"curved," or various other forms of space.

![In both drawings B is the midpoint of AC, BD equals AB, and AD equals CD. In the Euclidean drawing the gap from AB to AD is smaller than the gap from AD to AC. In the hyperbolic drawing it is larger.](figures/frame_2d_point_d_hyperbolic.svg)

_Figure 30: Adding a fourth point D to the 1D reference frame and setting a gap
ordering that creates hyperbolic space._

In fact, you can prove that it is _not possible_ to make a rule that would
prevent hyperbolic space with only four points and the axioms in this paper. The
math to prove that is somewhat complex---it is in the
[formal math statements](formalized.md).

At first, this frustrated me to no end. It made me go off on a long search for
other methods of building space that could be done logically from difference and
similarity, without assuming background "space" or using imaginary points.
Perhaps such a system exists, and it makes four-point universes work.

However, eventually I realized something important: trying to reason with our
four-point universe above does not work. In fact, we just hit the exact problem
in Section 22.2: when we compare B on the vertical axis, if B represents the
concept "no feeling," what's it being compared to? We need two other points to
compare the concept to.

Well, how did we establish that B had no feeling about soup? We put it exactly
halfway between liking and disliking soup. So how are we going to establish that
B has no feeling about forests? Obviously, we need to make a point that is the
mirror image of D across the line A - B - C.

Once we build up a bit more of a 2D grid, below, we can start to have any number
of points and everything is fine, because we always have our grid to compare
them to. Like, we could just keep comparing how things relate to our two
perpendicular concepts. It's uniquely this four-point configuration where we
cannot reason about what B actually is.

This solves a mystery as to the logical reasoning for _why_ it takes an odd
number of points to fully lock down a dimension. (1 for 0D, 3 for 1D, 5 for 2D,
7 for 3D, etc.) Every core dimensional axis _must_ have its opposite end if we
want to reason.

A dimensional axis must be composed of three points with the shared neutral
point as its midpoint. Saying otherwise is saying two things:

1. _It is possible for a concept to exist whose opposite can not be conceived._
2. _It is possible for two concepts to exist that cannot be compared._

No such concepts are conceivable. Even for concepts that don't _seem_ to be on a
scale (like "oak tree") you still _must_ be able to conceive an opposite ("not
an oak tree"). Even for concepts that _seem_ incomparable, you can always create
an axis with "uncertain" in the middle and "is definitely an X" and "is
definitely not an X" as the two endpoints.

![The horizontal axis runs from definitely not an oak tree to definitely an oak tree. The vertical axis runs from definitely not love to definitely love. On either axis, the shared midpoint means uncertain about the question being asked.](figures/oak_trees_vs_love.svg)

_Figure 31: Oak trees vs love._

That grid is not very _useful_ (it doesn't give you much knowledge) but you
_can_ make it and you _can_ reason with it a tiny bit.

In other words, you can _create_ the universe of Figure 26, but if you want to
use it to _reason_, you have to put a point on the other side of line AC,
opposite from D.

## 23. Four Directions: The Two-Dimensional Reference Frame

Before point D existed, there was no concept of "up" or "down" or "above" or
"below" or "horizontal" or "vertical." After D exists, we know that our
one-dimensional reference frame represents a certain "direction" and D is in
_one_ perpendicular direction. We could say that "up" is defined, but not
"down."

There are multiple places we could put our fifth point (which we will call E)
and still be able to build up normal space, later. However, the _simplest_
option is to put it directly perpendicular to B compared to the AC line, on the
opposite side of D:

- BE = BD
- DE = AC and gap(DE, BD) = BD
- AE = CE = AD

That puts B between D and E, which gives us our second straight 1D line D — B —
E that is perpendicular to our first line A — B — C, directly at B!

![Creating fifth point E with BE equals BD, DE equals AC, AE equals CE equals AD, and gap(DE, BD) equals BD locks a second straight line D-B-E crossing A-B-C directly at B](figures/frame_2d_point_e.svg)

_Figure 32: Four directions._

Since we can extend or subdivide both of those lines (in the same way that we
could extend or subdivide the one-dimensional "ruler") we now have our classic X
and Y axes for a two-dimensional universe: our two-dimensional reference frame!

### 23.1 Our Reference Frame Is Flat

Remember before in Section 22.3 when we had four points and we couldn't
guarantee that they were flat? With our two-dimensional reference frame, this is
handled!

To demonstrate this, let's go back to when we first talked about the problem of
"folding" into other dimensions: Figure 10, back in Section 13. Now, let's try
to do the same thing with our new five-point reference frame: let's fold it
along A — B — C.

![Before folding, D, B, and E lie on one straight line. When we lift the wing with E, the red path through B bends and the dashed straight line from D to E passes above B.](figures/frame_2d_fold.svg)

_Figure 33: Folding our five-point cross along A — B — C._

Uh oh, B is no longer the midpoint of D and E. So that's not the same shape, and
actually not the same set of Orderings anymore.

Our five-point cross is _guaranteed_ to be in _exactly_ two dimensions.

## 24. The First Point on Our Grid

Okay, so now we have two rulers that both use the same unit of measurement. How
do we use them to put a point somewhere that isn't on _either_ ruler?

Let's say I want to go one step to the right and one step up from B. I already
have C, which is one step to the right, and D, which is one step up. How do I
get the fourth corner of that square?

Well, let's just create it! We'll call it R. There are five other points in the
universe, so we have five new differences to decide on.

1. CR = DR = BC = BD. That gives us four equal sides.
2. BR = CD. That gives us two equal diagonals.
3. AR = ER > AC. R is equally different from A and E, and both of those
   differences are larger than AC.

![The sixth point R completes the square B–C–R–D. The four sides are equal and the two diagonals are equal. The dashed lines from A and E to R are equally long and longer than AC.](figures/frame_2d_square.svg)

_Figure 34: (a) The four corners of our square. (b) How R relates to A and E._

Why did we bother to say that BR = CD? Well, try folding the square along CD,
just like our paper airplane. Did you change the length of any of the four
sides? No! But you brought R closer to B, and now BR is smaller than CD.

Now, you might look at Figure 34(b) and think, "Well, obviously AR is larger
than AC." But the Observer can't look at the picture! So far, even with the
first two decisions, it could still decide that AR and ER were both _smaller_
than AC, or even equal to AC.

Interestingly, once we've made those three decisions, there's only one way left
to rank all the differences and gaps among our six points. Draw those
relationships in ordinary Euclidean space and there's our first square! In our
usual way of writing coordinates, R is the point `(1, 1)`.

Now, how different are the two opposite corners C and D? It's two steps to go
from C to B to D, just like it's two steps to go from A to B to C. But we
already compared C and D directly in Section 22. We decided that CD < AC!

## 25. Flatness

Look at Figure 34(a). You can see right where the two diagonals cross. But how
many points did we create there? None!

Okay, let's cut CD in half. Have the Observer create M as the exact midpoint of
C and D. Now, how do we know that M is _also_ halfway between B and R?

![In triangle ACD, B is the midpoint of AC and M is the midpoint of CD. Is BM half of AD? In the square B–C–R–D, is M equally different from B and R?](figures/frame_2d_diagonals.svg)

_Figure 35: Does cutting one diagonal in half cut the other one in half, too?_

Well, first of all, how big is BM?

Look at the triangle A — C — D in Figure 35(a). Start at C and go halfway to A.
Where are you? At B. Now start over at C and go halfway to D. That puts you at
M. So if I cut two sides of a triangle in half, does that cut the third side in
half, too? Is BM exactly half of AD?

It depends! There are many types of non-flat space that could exist. Let's see
what happens if we do the same thing backwards and _double_ two sides of a
triangle.

Go back to our five-point cross in Figure 32. This time, instead of creating R,
let's extend our two rulers. Extend B — C out to C₂ (making C the exact midpoint
of B and C₂), and B — D out to D₂ (making D the exact midpoint of B and D₂).
We've doubled BC and BD. Do we have to make C₂D₂ exactly twice CD?

![B is the common endpoint of two sides with midpoints C and D. The bars compare C₂D₂ with two copies of CD. They match in flat space. C₂D₂ is longer in hyperbolic space and shorter on a sphere.](figures/flatness_midpoint_scaling.svg)

_Figure 36: Doubling two sides of a triangle. What happens to the third side?_

- In flat space (a), C₂D₂ is exactly twice CD, meaning gap(C₂D₂, CD) = CD.
- In hyperbolic space (b), the two rays flare apart faster the further out you
  go, so C₂D₂ is _more_ than twice CD. That is, gap(C₂D₂, CD) > CD.
- On a sphere (c), for a small enough triangle, C₂D₂ is _less_ than twice CD.
  That is, gap(C₂D₂, CD) < CD.

In fact, the little triangle B — C — D in Figure 36(b) comes from a cross small
enough to give us the gap Ordering in Figure 30(a)! Yet when we double BC and
BD, C₂D₂ is _more_ than twice CD.

Notice that the Observer can ask this question using just the five points B, C,
D, C₂, and D₂. It doesn't have to go all the way around a sphere and come back
to B to find out that something's different!

Why would the Observer choose (a)?

Well, how small is "small enough"? On a sphere, that depends on how big the
sphere is. In hyperbolic space, tiny triangles behave nearly flat (doubling
their legs almost doubles the far side), medium triangles flare noticeably, and
large triangles flare wildly. In both cases there's an invisible magic size
baked into the universe itself that decides what counts as "small" versus
"large."

The illogical part of _reasoning_ with these spaces in our system would be
assuming the existence of some sort of invisible "ruler" that the Observer never
decided to create.

When did the Observer decide how big BC was compared to that magic size? Back in
Section 18 we decided we could call AB one unit. So we know that BC is one unit,
too. But does that make it "small" or "large"?

Go back to our soup-and-forests example. If C is "mildly like soup" and D is
"mildly like forests," and you double both feelings from neutral to C₂
("strongly like soup") and D₂ ("strongly like forests"), why would the
difference between them suddenly grow by _more_ or _less_ than double?

Mathematically, both kinds of curved space _are_ consistent. The Observer
_could_ make an additional decision about how big that magic size is relative to
BC. To keep that hidden absolute scale out of our reasoning, the Observer makes
a simpler decision. Whatever size triangle we start with, doubling two sides
doubles the third.

**Flatness (Midpoint Scaling)**: Whenever three non-straight points B, C₂, and
D₂ have C as the exact midpoint of BC₂ and D as the exact midpoint of BD₂, the
difference between C₂ and D₂ is double the difference between C and D: gap(C₂D₂,
CD) = CD.

Now go back to Figure 35(a). B and M are the exact midpoints of CA and CD, so by
Flatness, BM is exactly half of AD. And we already know that AD = CD from
Section 22 and BR = CD from Section 24. So BM is exactly half of BR!

## 26. Roundness

Are we done? Well, we know exactly how different M is from B. How different is
it from R?

Look at Figure 35(b). We still have to establish that BM = MR. Now, C is equally
different from B and R, and so is D. If I go exactly halfway from C to D,
shouldn't I _still_ be equally different from B and R?

You'd think so! Let's try that same reasoning with a different set of points.

Even in a completely flat space, differences can still stretch unevenly in
different directions. (In mathematics, one example is the $L_4$ metric, where a
"circle" of equal differences around a point bulges out into a rounded square.)
This space passes Flatness---doubling a triangle still doubles every side---yet
turning a shape can warp it.

Look at what that hidden preferred direction does to a **perpendicular
bisector**---points that are equally different from two distinct points A and B
(meaning `XA = XB`). In $L_4$, with A and B tilted as shown in Figure 37, the
points equally different from A and B **bend into an S-curve**. Pick the two
points P and Q shown on that curve (`PA = PB` and `QA = QB`), and mark their
exact midpoint M (`PM = QM < PQ` and `gap(PQ, PM) = PM`, labeled `mid(P, Q)` in
Figure 37). Where did M end up? Off the curve, closer to A than to B
(`MA < MB`)! We caught the warp using just **five existing points**.

![For the tilted pair A and B shown in L4 space, the points equally different from A and B form an S-curve. P and Q lie on it, but their midpoint M is closer to A than to B.](figures/rel_bisector_l4_bend.svg)

_Figure 37: For this choice of A and B in $L_4$, P and Q are each equally
different from A and B, but their exact midpoint M is closer to A (`MA < MB`)._

Why would the Observer reject direction-warped flat space?

For the exact mirror reason we rejected curvature. Just as Flatness rules out a
hidden absolute size, Roundness rules out a hidden preferred direction. In our
system, entities are defined purely by their differences from one
another---there is no invisible compass or background grid telling space which
direction is "upright" and which is "tilted." If two points P and Q are each
equally balanced between A and B, then why would the Observer favor A over B
when it creates the exact midpoint of P and Q?

Now try the same experiment in ordinary Euclidean space (Figure 38).

![In round Euclidean space, the set of points equally different from A and B is a straight line, so for any P and Q on it, their midpoint M stays right on the line with MA equal to MB](figures/rel_bisector_flat_l2.svg)

_Figure 38: In the Euclidean plane the perpendicular bisector is straight. The
exact midpoint M of P and Q stays balanced (`MA = MB`)._

Again, direction-warped flat spaces like $L_4$ _are_ mathematically consistent
if you allow hidden favorite directions baked into space itself. To say that no
direction is secretly privileged, the Observer adopts our final geometric
axiom---using only five existing points and no imaginary points:

**Roundness**: Whenever two distinct points P and Q (both distinct from two
other distinct points A and B) are each equally different from A and B
(`PA = PB` and `QA = QB`), and a fifth point M is the exact midpoint of P and Q
(`PM = QM < PQ` and `gap(PQ, PM) = PM`), then M must also be equally different
from A and B (`MA = MB`).

So what happens in Figure 35(b)? C and D are each equally different from B and
R. By Roundness, their exact midpoint M is, too! That gives us BM = MR.

Flatness gave us gap(BR, BM) = BM. Now we know that gap(BR, BM) = MR, which is
exactly what it means for M to be _between_ B and R (Section 18). And since BM =
MR, M is the exact midpoint of BR. We cut _both_ diagonals in half by creating
just one point!

Look at what our three geometric axioms accomplish together:

- **Linear Consistency (Section 20):** A line can't branch, loop back on itself,
  or have two different midpoints for the same segment.
- **Flatness (Section 25):** No hidden absolute size. When we double two sides
  of a triangle as in Figure 36, the third side doubles, too.
- **Roundness (Section 26):** No hidden preferred direction. If P and Q are each
  equally different from A and B and we create their midpoint M, then M has to
  be equally different from A and B, too.

### 26.1 Can We Always Take the Next Step?

Now, remember the sequence of decisions the Observer makes in Section 14.5.
Every time it creates a point, it has to decide how different that point is from
_every other point_.

For example, look back at Figure 36. We doubled BC and BD, and then we spent
quite a bit of time talking about how different C₂ was from D₂. But wait a
minute. What did the Observer decide about how different C₂ was from D? Or from
E, which we didn't even show in that figure?

Let's say I decide that C₂ is equally different from D and E, but that both of
those differences are _smaller_ than BC₂.

Believe it or not, I can make that decision and rank all the other differences
and gaps among those seven points without violating a single one of our axioms!

Okay, now let me try to cut DC₂ in half.

![At left, the cross A–B–C and D–B–E with the two extensions C₂ and D₂. At right, the proposed differences DC₂ and EC₂ are equal and shorter than BC₂. The two steps from B through a proposed midpoint M to C₂ fall short of BC₂.](figures/frame_2d_failed_midpoint.svg)

_Figure 39: What happens if I decide that DC₂ = EC₂ < BC₂ and then try to create
the midpoint M of DC₂?_

Remember, B is already the midpoint of DE. So if I could put M halfway between D
and C₂, I'd have two midpoints in the triangle D — E — C₂. By Flatness, BM would
be half of EC₂.

Now look at the bottom of Figure 39. I have half of EC₂ and half of DC₂. Well, I
just said those two wholes were equal. So even if I put those two halves end to
end, I couldn't get from B to C₂! That's exactly the problem we ran into with
the Triangle Inequality in Section 16.

So, did I do anything illogical when I decided that DC₂ = EC₂ < BC₂?

No. What's illogical is to insist that I can keep that decision _and_ cut DC₂ in
half.

Remember when I told you to start at the midpoint of AC in Figure 22(b)? You had
two points to choose from. Well, now let me tell you, "Start at the midpoint of
DC₂." Where do you start? You can't find even _one_ point that meets that
description!

I can think the thought "M is the midpoint of DC₂." I can even tell you, "Put
another point halfway between B and M." But how much do you now know about where
to put that other point?

That's a dead end, and it's perfectly all right for the Observer to get itself
into one. I can still create other points. I can't cut _that particular
difference_ in half or use its midpoint to build anything else.

Remember back in Section A.1 when we said that the Observer values _Freedom_?
Well, I just gave up some of my Freedom! And I did it without violating a single
one of our axioms.

So when I say we _can_ build Euclidean space, that word "can" is important.
There are decisions we can make that let us keep extending and subdividing our
rulers as far as we want.

## 27. Making Our Reference Frame Into an Actual 2D Grid

Let's go back to our first square in Figure 34(a). We got to R by going one step
to the right and one step up from B.

What if I want to go two steps to the right and just one step up? Well, now that
we have Flatness, we have a very handy way of doing that.

1. **Double both steps.** Extend our horizontal ruler out to C₂, two steps from
   B. Double that to get C₄, four steps from B. On our vertical ruler, double BD
   to get BD₂.
2. **Cut C₄D₂ in half.** Have the Observer create T as the exact midpoint of C₄
   and D₂.

![The horizontal ruler extends four steps from B to C₄ and the vertical ruler two steps from B to D₂. The midpoint T of C₄D₂ is two steps to the right of D and one step above C₂.](figures/frame_2d_reach_plane.svg)

_Figure 40: Getting to `(2, 1)` by doubling and cutting in half._

Look at the triangle B — C₄ — D₂ in Figure 40(b). This time we have the
midpoints of _all three sides_! So we can use Flatness starting from any of the
three corners.

Start at C₄. C₂ is halfway to B and T is halfway to D₂. So C₂T is half of BD₂.
That's one step. Now start at D₂. D is halfway to B and T is halfway to C₄. So
DT is half of BC₄. That's two steps. There's our point `(2, 1)`!

You can do this in any of the four quadrants. Extend A — B — C left and right
and D — B — E up and down as far as needed, and subdivide them as finely as you
want. Pick a mark on each ruler, double both differences from B in their
respective directions, and take the midpoint between the results. Whenever a
point we need already exists, we just use it.

This gives us every point on a grid of whole steps, half steps, quarter steps,
eighths, and so on. If you only want to go in one direction, of course, you
already have the point on the ruler.

## 28. Which Side of the Line?

Okay, now we know how to line up points with one another. But what if I want to
say what side of a "line" those points are on? If we have AC, is point P "above"
or "below" that line?

Well, remember the very first question about Similarity we asked back in Section
5? Is a banana more similar to an apple or a zebra?

Take a point P in our 2D grid, other than A, C, D, or E. Let's ask that exact
same question about P, twice.

1. **Is P more similar to A or C?** If PA < PC, it's on the left. If PC < PA,
   it's on the right. If PA = PC, it's on the vertical axis D — B — E.
2. **Is P more similar to D or E?** If PD < PE, it's above AC. If PE < PD, it's
   below AC. If PD = PE, it's on the horizontal axis A — B — C.

![The nine positions of P relative to the five-point cross. Comparing PA and PC gives left, centered, or right. Comparing PD and PE gives above, centered, or below. Both comparisons tie at B.](figures/nine_orientations.svg)

_Figure 41: The nine orientations for P in our two-dimensional reference frame._

For example, take R from Figure 34. It's more similar to C than to A, and more
similar to D than to E. So it's in the upper right quadrant. We didn't have to
create a single additional point to find that out.

Each question has three possible answers. Put the answers together and you get
nine possibilities---four quadrants, the four directions along the axes, and one
very interesting point right in the middle where _both_ answers are "equally
different."

We already have that point. It's B.

Now, what would happen if we created _another_ point that gave us those exact
same two answers?

## 29. Building the Three-Dimensional Reference Frame

Look at how we climbed from 1D to 2D in Sections 22 and 23. On the 1D line A — B
— C, only the midpoint B is equally different from A and C, so creating a new
point D with AD = CD forced D off the line. Then we mirrored D across B to E.

Climbing from 2D to 3D uses the exact same two-point move! Let's start with just
our five-point cross again.

![The five-point cross seen at an angle. F lies one unit from B perpendicular to both axes. G continues the line from F through B by one more unit, completing the third axis.](figures/frame_3d_ortho_axes.svg)

_Figure 42: (a) F is equally different from A, C, D, and E. (b) B is the exact
midpoint of F and G._

1. **Create a 6th point F.** Have the Observer give F these relationships.

   - BF = AB (= BC = BD = BE)
   - AF = CF = DF = EF (= AD = CD = AE = CE)

   Why is F _guaranteed_ to be off our 2D plane when we draw it? Look back at
   Figure 41. AF = CF puts F right in the middle, horizontally. DF = EF puts it
   right in the middle, vertically. The only point in that whole plane that can
   give us both answers is B!

   But F is a whole unit away from B. Where can it go?

   Turn the paper so you're looking at it edge-on. F can come straight out of
   the paper at B, at a right angle to _both_ axes. And that's the only way to
   keep it equally different from both ends of each axis.

2. **Create a 7th point G.** Now have the Observer give G these relationships.

   - BG = BF (= AB = BC = BD = BE)
   - FG = AC (= DE) and gap(FG, BF) = BF (= BG)
   - AG = CG = DG = EG (= AD)

   Because gap(FG, BF) = BG, F — B — G is straight with B at the exact midpoint
   of F and G. So once again, we have to go straight through B and keep going
   just as far on the other side. F gave us a third dimension. G gives us the
   opposite direction along that same axis.

Remarkably, all seven points (A, B, C, D, E, F, G) still use only three
difference sizes in the entire Ordering---the six equal arms from B, the twelve
equal diagonals, and the three equal diameters AC = DE = FG.

## 30. Building a Three-Dimensional Grid

Let's go back to the first square we made in Figure 34. What if I want a point
one step directly above R, in the direction of F?

1. **Double both differences from B.** Extend B — R to P in the plane of our
   square, with R the exact midpoint of B and P. Extend B — F to Q on the third
   axis in just the same way.
2. **Cut PQ in half.** Take the exact midpoint S of P and Q. There's our point,
   one step out of the plane at R.

![The square B–C–R–D lies in the horizontal plane. B–R–P and B–F–Q are straight, with equal steps on each. The midpoint S of PQ is directly above R, one unit out of the plane.](figures/frame_3d_grid.svg)

_Figure 43: The midpoint S of PQ is one step above R, at `(1, 1, 1)`._

Notice that we can use Flatness again here. Look at the triangle B — P — Q. R
and S are the midpoints of two of its sides, so RS is half of BQ. That's exactly
the one step we wanted!

You can extend and subdivide all three rulers just as we did in Section 21. To
go two steps _below_ the square, for example, you'd go four steps from B in the
direction of G and use that mark in place of Q. And you can start with any point
on the 2D grid. If you want to go straight up or down from B, you already have a
ruler for that.

Now ask our two Similarity questions from Section 28 about S. You get exactly
the same answers you got for R! In fact, _every_ point on the third axis gives
us the same two answers we got for B.

So we need one more question. **Is the point more similar to F or G?** If it's
more similar to F, it's above the plane. If it's more similar to G, it's below
the plane. If it's equally different from both, it's in the plane. S is more
similar to F. R is equally different from both.

That gives us three questions with three possible answers each, or 27 different
orientations. Eight of those are the 3D equivalent of our four quadrants, called
"octants." What are the other 19? Well, twelve are the four quadrants in each of
our three coordinate planes, six are the directions along the axes, and one is
still B.

## 31. Why Three?

And notice the universal dimensional ladder we just uncovered.

- **0D:** 1 point (A)
- **1D:** 3 points (A — B — C)
- **2D:** 5 points (+ D, E crossing at B)
- **3D:** 7 points (+ F, G crossing at B)

Each new dimension adds just two points to this reference frame. One point is
forced off the current frame by matching its differences to both ends of every
existing axis, and a second point mirrors it straight across B. In principle,
the exact same two-point move builds a reference frame in _any_ number of
dimensions ($2n + 1$ points for $n$ dimensions).

So why three? I wondered if it was because, for the first time, we can ask a
Similarity question about the three axes themselves. Is Z more like X or Y?

Well, look at Figure 42. Compare F to C and D. It's equally different from both.
And if we added a fourth axis in exactly the same way, we'd get exactly the same
answer about that one, too.

We've figured out how to get to three dimensions. We haven't found a reason we
_have_ to stop there. To say that every point in the universe has to stay in
those three dimensions, we'd either have to make that another Axiom or find a
way to derive it.

---

## Appendix A: The Laws of Logical Consistency

### A.1 The Logic of Space

At this point, it is worth discussing how the fundamental nature of logic
interacts with the axioms we are about to lay out, to help us understand certain
things.

At no point have we laid down a rule that says the Observer _must_ follow our
axioms. In fact, at any time, the Observer _could_ choose to make a decision
that violates any of these axioms. After all, the fundamental power we gave the
Observer is the power of decision.

Instead, what we are saying is: the Observer _chooses_ to follow the axioms
because the axioms we are about to explain enable _logic itself_, and as we will
show, thus create space as we experience it. In other words, space is
constructed the way that it is because it is _logical_.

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

### A.2 Transitivity

Let's start with the problem of circular reasoning.

To help us understand this, imagine that you have three people---Alice, Bob, and
Zed---and you want to rank their heights. There is an _illogical_ way you can
try to do this. You could say Alice is shorter than Bob, Bob is shorter than
Zed, and Zed is shorter than Alice.

![Height diagram of Alice (short) and Bob (taller than Alice) showing two conflicting ghost silhouettes for Zed: a tall blue Zed taller than Bob on the right, and a tiny red Zed shorter than Alice on the left](figures/circular_reasoning.svg)

_Figure A1: Circular reasoning---Zed can't be two heights at once._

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

### A.3 Selection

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

### A.4 Collections of Collections

Collections can also contain other Collections.

A Collection of Collections would be written like $((A,B), (C,D))$.

A few clarifications are necessary:

1. **Collections Act Like Entities**: The axiom of Collection applies to itself.
   Collections can be treated as though they were Entities and be put into
   Collections. In this way, a Collection can actually contain any number of
   Entities.
2. **Defining "Distinct"**: Note that the axiom says "distinct." You cannot have
   two "copies" of the same Entity in one Collection (that doesn't make
   sense---that would require the Observer knowing the copy exists, which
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

### A.5 Similarity of Collections

You might be wondering, "what does it mean for one Collection to be more or less
similar to another?" Well, fundamentally, this is something the Observer can
decide---remember, it's the _same_ axioms as Entities. In other words, if you
have six entities A, B, C, D, E, F the Observer can make decisions like: "(C, D)
is more similar to (A, B) than to (E, F)."

However, some such decisions might offend you or feel "wrong" (illogical),
because they could conflict with how the Observer has laid out its Similarity
decisions for individual Entities.

![Three scales run from an apple to a zebra. The banana and the date each appear near the apple. On the last scale the two fruits appear together near the zebra, with a question mark.](figures/collection_conflict.svg)

_Figure A2: If a banana and a date are each more like an apple than a zebra, how
can they be more like a zebra when you consider them together?_

What are the rules that prevent such illogical decisions from being made? This
is what the coming sections will cover.

### A.6 Participation

Before we answer the question in Figure A2, there's something a little more
fundamental we have to work out. Which questions can we _ask_?

For example, is $(A,B)$ more similar to A or to B?

That feels weird to think about, for some reason. The question doesn't even make
sense, somehow.

Well, remember that it takes _three_ Entities to ask a Similarity question?
Here, we only have two _actual_ Entities. Although we considered $(A,B)$ to be a
Collection, we didn't actually create more _real_ Entities. We just "looked" at
two of them at a time.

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

For example, in Figure 7 we can select B from B, A from A, and C from $(A,C)$.
Does that mean we just ask whether A is more similar to B or C? Well, no!
Picking out C tells us we can ask the question. We still have to consider _all_
of $(A,C)$ when we answer it.

### A.7 Agreement

Okay, so something is obviously wrong with Figure A2. But what, specifically?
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

The problem with the example in Figure A2 is that the Banana and the Date are
_both_ more similar to the Apple, and so the Collection _can't_ be more similar
to the Zebra.

Notice that in Figure 7 it's A that is answering the question. $(A,C)$ is one of
the things we're asking A _about_. Agreement doesn't give us that answer.

### A.8 Equal Contribution

Let's say Alice and Bob are on a committee considering two proposals, P and Q.
Alice favors P and Bob favors Q. So we have $P \leftarrow A \mathrel{-} Q$ and
$P \mathrel{-} B \rightarrow Q$.

The committee is $(A,B)$ (Alice and Bob together). Since they are split in their
votes, I (the Observer) have to make up my own mind about P vs Q. Let's say that
I choose $P \mathrel{-} (A,B) \mathrel{-} Q$---I'm equally split between the two
proposals.

Now, if I'm Alice's friend, I might instead think of it as "Alice and the
Committee." That would be $(A,(A,B))$. The way that Agreement works, if I'm the
Observer, that means I must choose $P \leftarrow (A,(A,B)) \mathrel{-} Q$.
(Which makes sense, I value Alice's opinion equally with how I value the
Committee's opinion.)

If I'm Bob's friend, I might think of it as "Bob and the Committee,"
$(B,(A,B))$. Per Agreement, that gives me
$P \mathrel{-} (B,(A,B)) \rightarrow Q$.

![Alice favors P and Bob favors Q. Both contribute to the same undecided committee. Considering Alice with the committee favors P. Considering Bob with it favors Q.](figures/grouping_committee.svg)

_Figure A3: Alice and the committee give us one answer. Bob and the same
committee give us the opposite answer._

I didn't have to make a second Alice or a second Bob to do any of that. I just
had to know what Alice thinks and what "the committee" (a sort of imaginary
thing, but which I can totally consider to exist as being a Collection of Alice
and Bob) thinks.

This gives us an intuitive understanding of our next axiom:

**Equal Contribution**: The two members of a Collection contribute equally to
it.

By "contribute" we mean they have equal participation in any Similarity
comparison (even if one collection is smaller or larger than the other).

If a member is itself a Collection, its two members share _its_ contribution
equally, and so on.

### A.9 Uniqueness of Collections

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

To understand this, let's bring in Carol (C) to our committee. I could consider
Carol's opinion together with the opinion of Alice and Bob's committee. Or I
could consider the opinions of two committees, one with Carol and Alice on it
and one with Carol and Bob on it. How much of a say does Carol get either way?

![Carol has half the say when considered alongside Alice and Bob's committee. She also has half the total say when she serves on both committees, one with Alice and one with Bob.](figures/grouping_contributions.svg)

_Figure A4: The width of each person's share shows how much of a say that person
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

### A.10 How Can You Tell Two Entities Apart?

Let's go back to Alice and Bob. If I asked you, "Which one is Alice?" you could
point at the picture of Alice in Figure A3. So, let's take away the pictures.
Can you still tell them apart?

Sure! Ask them about P and Q. Alice favors P and Bob favors Q.

They could agree about every other proposal anybody ever made. It only took
_one_ question to tell them apart.

Two participants are **distinguishable** if there's some Similarity question
where we can put one of them in place of the other and get a different answer.
We can do this with _any one_ of the three participants, keeping the other two
the same. We have to be able to ask both questions.

For example, I could ask Carol whether she is more similar to Alice or to Zed.
Then I could ask her whether she is more similar to Bob or to Zed. If she favors
Alice the first time and Zed the second time, I've told Alice and Bob apart. If
she favors Alice the first time and Bob the second time, I haven't! She gave the
same answer both times. She favored the first alternative.

Remember that the Entities the Observer creates have _no_ inherent qualities.
So, what if there's absolutely nothing about any Similarity comparison that
could ever tell two of them apart? In what sense did we create two different
points?

**Separation**: Once there are at least three individual Entities in the
universe, any two distinct individual Entities must be distinguishable.

Why three? Well, until then we can't ask _any_ Similarity questions.

You might wonder how we're going to do this with _just_ three Entities. If I ask
A about B and C, I can't turn around and ask B about B and C! But I can ask A
about $(A,C)$ and $(B,C)$, and I can ask B about those same two Collections. We
have a lot more questions available to us than you might think.

This is a requirement on the individual Entities the Observer creates. For
Collections, we already have the rule in Section A.9. Two Collections can have
different contributions and still give us exactly the same answers to every
question we can ask about both of them.

### A.11 Balance

Let's take the two committees from the bottom of Figure A4. Just to save us some
parentheses, let's call the committee of Alice and Carol X, and the committee of
Bob and Carol Y. Let's say Carol is equally in favor of P and Q.

Is there any way to tell the two committees apart? Yes. Per Agreement, X favors
P and Y favors Q.

Now I have a _different_ question. If I consider the two committees together,
which of the two committees is that Collection more similar to?

Well, why would it be more similar to one than the other? Carol has exactly the
same say she had on either committee. Alice and Bob each have half the say they
had on their own committee.

What if I start with just Alice and Carol? Which is more like their committee,
the two committees considered together, or Bob and Carol's committee?

In the first case, Alice still has some say. In the second case, we've lost
Alice's opinion entirely and replaced it with Bob's.

Let's call the two committees considered together M, so $M = (X,Y)$.

![X gives Alice and Carol equal say. Y gives Bob and Carol equal say. In (X,Y), Carol still has half the say and Alice and Bob each have a quarter.](figures/committee_balance.svg)

_Figure A5: What changes as we go from X to $(X,Y)$ and from $(X,Y)$ to Y?_

We'll call these two decisions **Balance**.

1. A Collection is equally similar to its two members.
2. If the two members are distinguishable, each is more similar to the
   Collection than it is to the other member.

In our syntax, the first part gives us $X \mathrel{-} M \mathrel{-} Y$. The
second part gives us $M \leftarrow X \mathrel{-} Y$ and
$X \mathrel{-} Y \rightarrow M$.

Wait a second. Didn't we say in Section A.6 that we _can't_ ask whether $(A,B)$
is more similar to A or B?

Yes! We still can't. But here we can pick Alice out of X, Bob out of Y, and
Carol out of M. We can ask all three questions in Figure A5 with just three
individual Entities in the universe.

Why did we say "if the two members are distinguishable"? We'll see an example of
what would go wrong without that in Section A.15.

### A.12 Stability

Let's say A is more similar to B than to C.

What could I do to give C an advantage? Well, I could consider C together with A
itself! In fact, that gives us exactly the question we asked in Figure 7. Is A
more similar to B or to $(A,C)$?

Let's say that was enough to change the answer in favor of $(A,C)$. Okay, maybe
we gave A too much of a say. Let's consider $(A,C)$ together with C. Now A only
has a quarter of the say. If we do that again, A only has an eighth of the say.

![A favors B over C. With half the say given to A the Collection wins, with a quarter the two tie, and with an eighth B wins again.](figures/collection_stability.svg)

_Figure A6: One possible series of answers. Each time, we consider the last
Collection together with C._

In Figure A6 we got back to favoring B when A had an eighth of the say. What if
we could _never_ get back to favoring B? That would mean that no matter how
little say we gave A, just the fact that A had _any say at all_ was enough to
wipe out B's advantage.

We're going to rule that out.

**Stability**: If A is more similar to B than to C, consider C together with A.
Then consider the resulting Collection together with C, and so on. At some
finite step, A must be more similar to B than to the Collection.

As usual, A, B, and C can themselves be Collections. If at some step the
Collection _is_ B, we can't ask the question at that step. We can still consider
that Collection together with C and ask at the next step.

A might still favor B the very first time, or it could take a million steps to
get that answer. We haven't said _how much_ of a say A can have without wiping
out B's advantage. We've just said it can have _some_.

### A.13 What Have We Just Built?

That's it. Those are all the axioms we need.

Let's say the Observer has created some finite number of Entities. We want to
know if all the decisions the Observer has made about them make sense
_together_.

For example, suppose I only told you what Alice and Bob thought about P and Q.
You might be able to tell me what their committee thought, or you might not.
Either way, there has to be _some_ answer for the committee that's consistent
with everything else I've told you.

Now apply that to _every_ Similarity question we can ask about the Entities that
exist, including any way we could group them into Collections. There has to be a
way to answer all of those questions that obeys all of our axioms at the same
time. That's what we mean here by a _consistent_ set of decisions.

There's a difference between having a rule that applies to any Collection you
could ever consider and having to actually sit down and consider every possible
Collection. For example, I can tell you that $(A,B)$ and $(B,A)$ are the same
Collection without going through every pair of things in the universe to see if
that's true.

Okay, so what do we get if we follow those rules?

**The Euclidean Representation Theorem**

For any complete, consistent set of answers, there's a way to draw the
individual Entities as distinct points in ordinary Euclidean space, using as
many dimensions as we need. We can reproduce _every single answer_ from that one
drawing using just two instructions.

1. Wherever we come across a Collection, put a mark exactly halfway along the
   straight line between its two members. If either member is a Collection,
   figure out where its mark goes the same way.
2. Answer any allowed Similarity question by looking at which of the two
   alternatives is closer to the thing we're asking about. If they're just as
   far away, the answer is "equally similar."

If the Observer has only made a few decisions so far, there could be lots of
ways to draw them. The question is whether there's _at least one_ way to draw
them all together.

It also works the other way around. Start with _any_ finite arrangement of
distinct points in Euclidean space and answer the questions that way. You will
never violate any of our axioms.

So we can rule out any set of decisions that can't be drawn in Euclidean space,
and we haven't ruled out _any_ shape we could have drawn in it.

Where in the world did we get a straight line from? Or "halfway"? All we said
about halves was that we give each member of a Collection half the say!

Here's one way to get an idea of how the mathematics works. Imagine I have a
list of how much of a say each Entity has in a Collection. What changes in that
list when I go from A to $(A,C)$? I take half the say away from A and give it to
C. What changes when I go from $(A,C)$ to C? I do _exactly the same thing_.

![A has all the say, then A and C each have half, then C has all the say. The two identical changes correspond to two equal steps along a straight line.](figures/contributions_to_midpoint.svg)

_Figure A7: We start with the contributions at the top. We get the geometry at
the bottom._

Now, you could quite reasonably object that there's no reason why changing who
has a say in a committee should have _anything_ to do with moving a certain
distance in a particular direction.

That's where most of the work in the proof goes. We have to show that we can
compare changes in contributions the same way no matter which Collection we
start with. We then have to show that we can represent those changes as steps in
space and that ordinary Euclidean distances give us the right answers to all of
our Similarity questions. Once we've done that, the two identical changes in
Figure A7 give us two steps of exactly the same size in exactly the same
direction.

The Observer didn't have to create a point to put at the mark labeled $(A,C)$.
All we did was figure out how to draw the answers to questions about A and C
considered together.

### A.14 A Few Things We Didn't Have to Assume

**Interchangeability**. Let's say A is equally similar to B and C. If A is more
similar to B than to D, can it be _less_ similar to C than to D?

No. In fact, Transitivity tells us that A has to give exactly the same answer
about C vs D as it gave about B vs D, whenever we can ask all three questions.
That doesn't mean B and C are interchangeable for anybody _else_.

**Most Similar**. Give me any finite, nonempty group of alternatives that A can
compare to one another, two at a time. At least one of them must be most similar
to A. How do I know? Pick one. Compare it to each of the others in turn, always
keeping the one A is more similar to. If there's a tie, keep either one. By
Transitivity, the one we've kept beats or ties everything we've considered so
far. There could even be a tie for first place among _all_ of them.

**Symmetry**. Go back and look at Figure 5. Did you notice anything wrong with
it when you first saw it?

If you tried to draw all three of those answers in _one_ picture, the line from
A to B would have to be shorter than the line from A to Z. The line from B to Z
would have to be shorter yet. And then the line from Z to A would have to be
shorter than _that_!

The line from Z to A is the very same line we started comparing things to, from
A to Z. We've just said it's shorter than itself.

What's interesting here is that each of A, B, and Z only answered _one_
question. None of them individually violated Transitivity. But once we require
the answers to make sense for Collections too, we can put _all_ the
relationships in a single order, from most to least similar, allowing ties. The
relationship of A to Z and the relationship of Z to A have just one place in
that order.

**Preservation**. Say A is more similar to B than to C. What if I consider A
together with D, B together with D, and C together with D? Which of the last two
Collections is the first one more similar to?

It's still the one with B in it!

![A favors B over C. Pairing A, B, and C each with D gives a smaller triangle with the same proportions. (A,D) favors (B,D) over (C,D).](figures/collection_preservation.svg)

_Figure A8: Consider each of the three Entities together with the same fourth
Entity._

You can see why in the drawing. Both of the lengths we're comparing have been
cut in half. So the shorter one is still shorter. If they had been equal, they'd
still be equal.

This works for any three participants and any common fourth participant,
provided we can form all three Collections and ask both questions.

### A.15 Back to Our First Three Points

Let's see if we can actually put a point B exactly halfway between A and C. You
might think the only decision we'd have to make is
$A \mathrel{-} B \mathrel{-} C$.

Well, the tip of an isosceles triangle is equally far from either end of its
base. So we could have made that decision and still gotten a triangle!

What if we just made the decision $B \mathrel{-} A \mathrel{-} (A,C)$? Look at
the last triangle in Figure 7. We could still have a triangle.

Now make _both_ decisions.

![On the left B is equally far from A and C. In the middle B and (A,C) are equally far from A. On the right both statements hold and B falls exactly at the mark for (A,C).](figures/two_midpoint_decisions.svg)

_Figure A9: Either decision by itself allows a triangle. Together they give us
our first straight line._

The second decision says that the distance from A to B is half the distance from
A to C. The first says that the distance from B to C is just as long as the
distance from A to B. So if I go from A to B and then from B to C, I've gone
exactly as far as if I'd gone straight from A to C. I couldn't have gone even a
little bit out of my way.

And now we can finally see why we needed that qualification in Balance. B is an
individual Entity. $(A,C)$ is a Collection. They're certainly different
participants. But try to find a Similarity question where you can put one in
place of the other and change the answer. You can't. They're in exactly the same
place in our drawing.

We can even ask whether B is more similar to $(B,(A,C))$ or to $(A,C)$. We can
pick B, C, and A out of those three participants, respectively. All three marks
are in exactly the same place, so the answer is "equally similar."

If we had left out "if the two members are distinguishable," Balance would have
required B to be _more_ similar to $(B,(A,C))$ than to $(A,C)$. We'd have
forbidden the very first straight line we wanted to construct.

So, with just three Entities, we can make two decisions about Similarity that
tell us _exactly_ where B is in relation to A and C. We have the beginnings of a
ruler.

## Appendix B: Building the 1D Reference Frame From the Other Starting Relationships

In Section 18, the Observer locked a straight 1D reference frame in just three
points by choosing AB = BC < AC and ranking gap(AC, AB) = AB.

In general, however, three points A, B, and C can rank their three differences
(AB, BC, and AC) in five different ways:

- AB < BC = AC (acute isosceles)
- BC < AB = AC (mirror acute isosceles)
- AB = BC = AC (equilateral)
- AB = BC < AC (either the 1D midpoint line from Section 18, or a non-straight
  2D isosceles triangle if gap(AC, AB) < AB)
- AB < BC < AC (scalene---either a 1D line if gap(AC, AB) = BC, or a 2D scalene
  triangle if gap(AC, AB) < BC)

What if the Observer's first three points _didn't_ land on the 1D midpoint line
of Section 18---say, they landed in a 2D triangle, or in an ordering whose exact
shape you don't even know yet?

It turns out every single one of them still lets the Observer lock a straight 1D
reference frame A — D — C using our Gap axioms (Section 14), and each has its
own fun little twist.

### B.1 AB < BC = AC (Acute Isosceles Triangle)

This is the exact same relationship as our Apple, Banana, and Zebra from
Figure 7. Here we know that A, B, and C _cannot_ lie on a single straight line
(since if they did, the longest side would have to be strictly longer than both
of the other two). However, before we rank the gap, we don't know the exact
shape of the triangle---there are three options that matter, depending on how
gap(AC, AB) compares to AB:

![Three possible shapes for AB less than BC equals AC before D exists: wide triangle where gap(AC, AB) is less than AB, exact 2:1 triangle where gap(AC, AB) equals AB, and narrow triangle where gap(AC, AB) is greater than AB](figures/frame_1d_acute_before.svg)

_Figure B1: The three possible shapes of AB < BC = AC._

Regardless of which shape we have, the Observer can use our Gap axioms
(Section 14) in the exact same way to lock a fourth point D strictly onto a
straight 1D line between A and C, simply by placing D so that:

- DC = AB
- AD = gap(AC, AB)

Why doesn't our uncertainty matter? Because in all three cases, setting DC = AB
and AD = gap(AC, AB) makes gap(AC, DC) = AD---the exact equality case of the
Triangle Inequality---which puts D directly on the 1D line between A and C. It
_cannot_ bend into two dimensions.

![After placing D with AD equals gap(AC, AB) and DC equals AB in all three cases of AB less than BC equals AC, A, D, and C always lock strictly onto a straight 1D line](figures/frame_1d_acute_after.svg)

_Figure B2: After placing D with DC = AB and AD = gap(AC, AB), A — D — C are
locked strictly onto a straight 1D line in all three cases._

When the Observer also sets Similarity for D to all other points upon creating
it, the six differences among A, B, C, and D can fall into exactly five complete
rankings---two of which freeze exact shapes (the golden triangle where AD = BD,
and the exact 2:1 midpoint triangle where AD = AB = DC):

![Five panels showing all five possible complete rankings of the six differences after placing D with DC equals AB and AD equals gap(AC, AB) on AB less than BC equals AC: 1. Very wide, 2. Golden ratio, 3. Moderately wide, 4. Exact 2:1 midpoint, and 5. Narrow](figures/frame_1d_d_rankings.svg)

_Figure B3: The five complete rankings that put D in different relative
relationships with A, B, and C._

This four-point setup gives you a locked 1D line A — D — C _plus_ a bonus point
B already guaranteed off the line---ready to launch straight into a 2D reference
frame!

### B.2 BC < AB = AC (Mirror Acute Isosceles)

This is simply the mirror image of AB < BC = AC from B.1, with A and C swapped
(BC is now the short side instead of AB).

Just as in B.1, A, B, and C are already forced into a 2D triangle, and we don't
know ahead of time whether gap(AC, BC) is shorter than, equal to, or longer than
BC. And just as before, it doesn't matter! Have the Observer create D with:

- DC = BC
- AD = gap(AC, BC)

In every case, DC = BC and AD = gap(AC, BC) = gap(AC, DC), locking A — D — C
cleanly onto a straight 1D line with no surprises.

![Mirror acute isosceles triangle BC less than AB equals AC before and after placing D at AD equals gap(AC, BC) and DC equals BC, locking A, D, C into a 1D line](figures/frame_1d_mirror_acute.svg)

_Figure B4: The mirror case BC < AB = AC works identically to B.1, locking A — D
— C onto a straight 1D line via DC = BC and AD = gap(AC, BC)._

Just like Figure B3, the six differences among A, B, C, and D can fall into
exactly five complete rankings. Here, because D sits on the same side as the
short leg BC, the two exact equality rankings freeze two different famous
triangles: the exact 2:1 midpoint triangle (AD = BC = DC) and the regular
heptagon triangle (AD = BD):

![Five panels showing all five possible complete rankings of the six differences after placing D with DC equals BC and AD equals gap(AC, BC) on mirror acute isosceles BC less than AB equals AC: Wide, Exact 2:1 midpoint, Moderately narrow, Regular heptagon, and Very narrow](figures/frame_1d_mirror_acute_rankings.svg)

_Figure B5: All five possible complete rankings after placing D on BC < AB = AC.
Two rankings freeze exact shapes: AD = BC = DC (panel 2, exact 2:1 midpoint) and
AD = BD (panel 4, the regular heptagon triangle)._

### B.3 AB = BC = AC (Equilateral Triangle)

You might expect the most symmetric shape of all---an equilateral triangle where
all three sides are equal---to be the easiest starting point. Surprisingly, it
is the only one that takes five points instead of four!

Why? Look at Difference of Differences (Section 14): it needs two existing
differences that are _not equal_. When AB = BC = AC, all three existing
differences are identical, so you don't have two unequal differences to compare
yet.

Getting unstuck is simple: have the Observer create a fourth helper point P so
that PA is shorter than AC (PA < AC). You don't need to care where P ends
up---it can sit in 2D or float out in 3D! All we needed was a difference unequal
to AC.

Now that PA < AC both exist, have the Observer create a fifth point D and rank
its differences so that:

- AD = PA
- DC = gap(AC, PA)

Because AD = PA and DC = gap(AC, PA) = gap(AC, AD), A — D — C is locked strictly
onto a straight 1D line, even if our helper point P was floating off in 3D.

![Equilateral triangle ABC has all three sides equal so a fourth helper point P with PA less than AC creates two unequal differences, and a fifth point D placed with AD equals PA and DC equals gap(AC, PA) locks A, D, C into a straight 1D line](figures/frame_1d_equilateral.svg)

_Figure B6: Starting from an equilateral triangle takes five points to lock a 1D
reference frame, because all three initial differences are equal._

Once D is placed on segment AC, only three complete rankings of the six
differences among A, B, C, and D are possible---depending simply on whether our
helper distance PA happened to be shorter than half of AC, equal to half of AC,
or longer than half of AC:

![Three panels showing all three possible complete rankings of the six differences after placing D with AD equals PA and DC equals gap(AC, PA) on an equilateral triangle AB equals BC equals AC: D closer to A, Exact midpoint, and D closer to C](figures/frame_1d_equilateral_rankings.svg)

_Figure B7: All three possible complete rankings after placing D on an
equilateral triangle AB = BC = AC. Because triangle ABC already has a fixed
shape, BD is always longer than both AD and DC and shorter than the three equal
sides; AD = DC freezes D at the exact midpoint._

### B.4 AB = BC < AC (Wide-Base Isosceles Triangle)

In Section 18, we saw that when AB = BC < AC, there are only two legal shapes:

1. **A straight 1D line:** gap(AC, AB) = AB, so B sits right at the exact
   midpoint of AC (the 3-point 1D frame from Section 18).
2. **A 2D isosceles triangle:** gap(AC, AB) < AB, so B lifts off the line
   between A and C (forming an obtuse, right, or acute isosceles triangle with
   base AC longer than the equal legs).

![Two possibilities for AB equals BC less than AC before D exists: either a 1D line where B sits at the exact midpoint of AC, or a 2D isosceles triangle where B lifts off AC so gap(AC, AB) is less than AB](figures/frame_1d_obtuse_before.svg)

_Figure B8: Before D exists, AB = BC < AC allows only two shapes: a 1D midpoint
line or a 2D isosceles triangle._

What if the Observer chose the 2D isosceles triangle (or you weren't sure which
of the two you had) and you now want to lock a 1D line on AC using a fourth
point D with DC = AB and AD = gap(AC, AB)?

- If A, B, and C had started on a 1D line (gap(AC, AB) = AB), then AD = AB and
  DC = AB. That puts our brand-new point D right on top of B---impossible,
  because our axiom of Difference (Section 4) says any two points in the
  universe must be different from each other!
- That leaves only the 2D isosceles triangle, where gap(AC, AB) < AB. Here D
  lands cleanly on segment AC (closer to A), safely separated from B sitting
  above the line.

So placing D with DC = AB and AD = gap(AC, AB) doesn't just lock A — D — C into
1D---it simultaneously proves A, B, and C formed a 2D triangle!

![After placing D at AD equals gap(AC, AB) and DC equals AB for AB equals BC less than AC, the 1D line case is ruled out because D collides with B, forcing ABC into 2D while locking A, D, C into a 1D line](figures/frame_1d_obtuse_after.svg)

_Figure B9: Placing D via DC = AB and AD = gap(AC, AB) rules out the 1D line
case by our axiom of Difference, forcing ABC into 2D while locking A — D — C
into 1D._

Because the 1D line is ruled out and both AD and BD are always shorter than the
three equal segments AB = BC = DC, only three complete rankings are
possible---with the single exact equality (AD = BD) freezing the obtuse golden
triangle:

![Three panels showing all three possible complete rankings of the six differences after placing D with DC equals AB and AD equals gap(AC, AB) on a wide-base isosceles triangle AB equals BC less than AC: Flat, Golden obtuse, and Tall](figures/frame_1d_obtuse_rankings.svg)

_Figure B10: All three possible complete rankings after placing D on AB = BC <
AC. Both AD and BD are always shorter than AB = BC = DC, and AD = BD (panel 2)
freezes the exact obtuse golden triangle._

### B.5 AB < BC < AC (Scalene)

When all three sides have different lengths (AB < BC < AC), we know the least
about the starting shape. A, B, and C could already be sitting flat on a 1D line
(if the Observer chose gap(AC, AB) = BC, with B closer to A than to C), or they
could form any 2D scalene triangle (if gap(AC, AB) < BC)---wide, exact 2:1, or
narrow.

![Three representative shapes for AB less than BC less than AC before D exists: a 1D line with B between A and C, a wide 2D scalene triangle where gap(AC, AB) is less than AB, and a narrow 2D scalene triangle where gap(AC, AB) is greater than AB](figures/frame_1d_scalene_before.svg)

_Figure B11: Before D exists, AB < BC < AC could be a 1D line or almost any 2D
scalene triangle._

Once again, having the Observer create a fourth point D with DC = AB and AD =
gap(AC, AB) cuts right through all of that uncertainty:

- In every single case, DC = AB and AD = gap(AC, AB) = gap(AC, DC), so A — D — C
  is locked strictly onto a straight 1D line.
- Notice a clever detail if A, B, and C happened to start on a 1D line: unlike
  B.4, D never collides with B! Why? Because B sits at distance AB from A
  (closer to A), whereas we placed D at distance AB from C (closer to
  C)---landing cleanly at the mirror spot on the other side of the midpoint.
- _(And if you actually wanted to force A, B, and C into a 2D triangle just like
  B.4, you could flip the placement to AD = AB and DC = gap(AC, AB) instead. On
  a 1D line, D would then land right on top of B, ruling the 1D line out by
  Difference!)_

![After placing D at AD equals gap(AC, AB) and DC equals AB for AB less than BC less than AC, A, D, and C always lock strictly onto a straight 1D line and D never collides with B even in the 1D line case](figures/frame_1d_scalene_after.svg)

_Figure B12: Placing D at DC = AB and AD = gap(AC, AB) locks A — D — C strictly
into 1D in every case---even on a 1D line, D lands safely past B with no
collision._

Unlike the symmetric cases above---where only a single proportion can vary---a
scalene triangle has two free proportions (both AB and BC can vary relative to
AC). As a result, once D is placed, the three smaller differences AD, BD, and
AB = DC can appear in all six strict 2D orders below BC < AC, with pairwise
equality boundaries meeting at a single exact 2D shape: the 30°–60°–90° right
triangle (AD = BD = AB = DC). Meanwhile, if A, B, and C started on a 1D line, AD
equals BC, and BD can be shorter than, equal to (exact thirds), or longer than
AB = DC:

![Eight panels showing the six strict 2D rankings and two exact shape-freezing equalities after placing D with DC equals AB and AD equals gap(AC, AB) on a scalene ordering AB less than BC less than AC: six strict 2D permutations of AD, BD, and AB equals DC, plus the exact 30-60-90 right triangle and 1D line exact thirds](figures/frame_1d_scalene_rankings.svg)

_Figure B13: Complete rankings after placing D on AB < BC < AC. In 2D, AD, BD,
and AB = DC can occur in all six strict orders (panels 1–6), with pairwise
equalities meeting at the exact 30°–60°–90° right triangle (panel 7); on the 1D
line AD = BC, exact thirds (panel 8) sits between BD < AB = DC and AB = DC <
BD._

## Appendix C: How Do I Get Thirds In a Single Dimension?

Look back at Figure 24 in Section 21. We took three equal steps from A to P. If
I decide that AP is my unit, AB is exactly a third of it! And AC is two thirds
of it. I can do the same thing with any number of equal steps. If I use five
steps as my unit, two of them give me two fifths.

"Wait a minute. I already decided that _AB_ was my unit. How do I get a third of
_that_?"

Well, if all I do is extend the ruler one AB at a time and cut segments in half,
I can get as close as I want to a third of AB, but I'll never get there exactly.
So let's have the Observer make a different decision.

![T is between A and B. The brackets under TB show that it exceeds AT by exactly AT. Together AT and TB make up the unit AB.](figures/frame_1d_third.svg)

_Figure C1: Finding a third of AB without changing our unit._

Have the Observer create T between A and B. Remember, that means gap(AB, AT) =
TB. This time, instead of making the two differences equal like we did in Figure
25, have it decide that AT < TB and gap(TB, AT) = AT.

How much bigger is TB than AT? By exactly AT! So TB is twice AT, and AT is
exactly one third of AB.
