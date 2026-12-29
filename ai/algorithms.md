# Algorithms for Inferring from Similarity

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

## Abstract

Given a consistent set of answers to Similarity questions, we want to determine
**every possible answer** to a new question. This paper describes two general
algorithms, specialized algorithms for particular kinds of decisions and
questions, and ways to reduce the work required for inference.

## The General Principle of Inference

An answer is forced if every consistent universe gives that answer.

As in [Inference from Similarity](inference.md), we might ask whether B is more
similar to A or C. We can say that B favors A, that B favors C, or that B is
equally similar to both. We'll call that last answer a _tie_.

We'll call B the _subject_ and A and C the _alternatives_. Any of these three
participants can also be a Collection. We write $(A,C)$ for the Collection of A
and C. We can form another Collection out of that one and B, and so on.

As required by
[Participation](../space/space_from_reason_alone.md#28-participation), we need
three distinct participants. We have to be able to pick a different individual
Entity from each of them. For instance, $(A,B)$ can compare B and C. We can pick
A from the Collection and use B and C as the other two Entities. But $(A,B)$
can't compare A and B.

We start with a finite list of _decisions_, each of which gives one answer to
one Similarity question. We assume they're consistent with each other. We also
have the question we're asking now. That's all the information we get. When we
write $AB$, we mean the distance between A and B in a drawing. We aren't given
any distances or even a list of them in order from shortest to longest.

## Part I: General Algorithms

Both algorithms in this Part work for any Similarity question. The first tries
all three answers separately. The second starts with a tie and uses the result
to decide what else to test.

### The Euclidean Inference Algorithm

Here's one way to answer any Similarity question using the drawings from
[Space From Reason Alone](../space/space_from_reason_alone.md).

1. Pick one of the three answers to the question.
2. Check whether there's a single drawing in which that answer and every answer
   we already have are true at the same time.
3. Keep the answer if there's such a drawing. Otherwise, it's forbidden.
4. Repeat for the other two answers.

If we keep just one answer, it's forced. If we keep two or three, we know
exactly which answers are still possible. If we keep none, our previous
decisions were inconsistent.

Let's try the Euclidean algorithm on the example from
[Eliminating Possibilities](inference.md#eliminating-possibilities).

To start off with, all we know is that A is equally similar to B and $(A,C)$.

Is B more like A or C?

#### Setting Up the Drawing

<!-- keep-instructions-with-figures -->

We'll keep A and C in the same places as we try out all three answers.

Take a ruler and put A at zero.

![A blue dot marks A at zero on a ruler that runs from minus three to six.](figures/inference_origin.svg)

_Figure 1: A is our starting point._

Now put C at 6. We'll use that scale for the rest of the drawing.

![C is six units to the right of A.](figures/inference_scale.svg)

_Figure 2: We've picked a scale for our drawing._

Mark the Collection $(A,C)$ with a ring halfway between A and C.

![The ring at 3 divides the distance from A to C into two equal lengths.](figures/inference_midpoint.svg)

_Figure 3: A is 3 units from $(A,C)$._

Now we can use the one answer we were given. Since A is equally similar to B and
$(A,C)$, **wherever we put B, it has to be 3 units from A.**

#### Testing B's Preference for A

<!-- keep-instructions-with-figures -->

One way to make B closer to A than to C is to put A between B and C.

Let's put B 3 units to the left of A.

![B is at minus 3. It's 3 units from A and 9 units from C.](figures/inference_favor_a.svg)

_Figure 4: B favors A, since $3 < 9$._

A is still equally similar to B and $(A,C)$, so **B can favor A**.

#### Testing a Tie Between A and C

<!-- keep-instructions-with-figures -->

Move B from $-3$ to $3$. B is now at the midpoint $(A,C)$. An Entity and a
Collection can occupy the same position.

![B and the ring for the Collection coincide at 3. A and C are each 3 units from B.](figures/inference_tie.svg)

_Figure 5: B is equally similar to A and C._

B is still 3 units from A, so **a tie is possible**.

#### Testing B's Preference for C

<!-- keep-instructions-with-figures -->

Move B one more unit to the right, to 4.

![A cross at 4 marks the trial position of B. Now B is 4 units from A and 2 from C.](figures/inference_trial.svg)

_Figure 6: B favors C, but now A favors $(A,C)$ over B._

This position contradicts A's tie. We still have to check positions off the
ruler. Place B above the ruler, 3 units from A.

![B is above the ruler. The line from B to A is 3 units long and the line from B to C is 5 units long.](figures/inference_triangle.svg)

_Figure 7: We've restored A's answer, but B favors A again._

To show all the possible positions above the ruler, draw a semicircle of radius
3 centered at A.

![A dashed semicircle centered on A passes through B. Its endpoints are at minus 3 and 3.](figures/inference_arc.svg)

_Figure 8: The semicircle joins the two positions of B we found on the ruler._

Draw a vertical line through $(A,C)$. Every point on this line is equally far
from A and C. Shade the region to the right of the line, where B would favor C.

![The semicircle touches the dividing line at 3 but never enters the shaded region to its right.](figures/inference_boundary.svg)

_Figure 9: To favor C, B would have to be on the semicircle and inside the
shaded region._

The semicircle just touches the line at $(A,C)$. That's the tie we found in
Figure 5. It never crosses the line.

We've finished checking the third answer. **B can favor A or be equally similar
to A and C. B can't favor C.**

### Representing Unknown Distances

<!-- keep-instructions-with-figures -->

We chose 6 for the distance from A to C to set the scale of the drawing. Any
other positive distance would give the same answers.

Suppose all we have is a list of decisions, like the first two entries in
[Space AI's `words.csv`](https://github.com/mkanat/space-ai/blob/f2d6e7a50080626c5c8ce443108fed2437f1224b/space/words.csv).

| Subject | First  | Second | Similarity |
| ------- | ------ | ------ | ---------- |
| cat     | kitten | lion   | FIRST      |
| cat     | dog    | lion   | SECOND     |

Does cat favor kitten or dog?

Give each distance from cat a name. Call the distance to kitten $K$, the
distance to lion $L$ and the distance to dog $D$. The first row tells us $K<L$.
In the second row cat favors the **second** alternative, so $L<D$.

We can also write $K^2<L^2$ and $L^2<D^2$. Squaring two distances keeps the
shorter one smaller and keeps equal distances equal.

![The first row puts the squared distance from cat to kitten below that from cat to lion. The second puts the same cat to lion distance below that from cat to dog.](figures/alg_intro_words.svg)

_Figure 10: Both comparisons use the same unknown $L^2$._

So $K^2<D^2$. **Cat favors kitten.** We found the answer without assigning a
value to any of the three distances.

Throughout this paper, when we write something like $AB^2$, we mean the square
of the distance from A to B **in whatever drawing we're trying**. The decisions
tell us how the unknowns have to be related. Sometimes we'll have to check
whether there's any drawing that satisfies all those relationships at once.

### Implementing the Euclidean Algorithm

We can use coordinates to perform step 2 of the Euclidean algorithm. In Figure 9
this amounts to checking whether any point on the semicircle lies in the shaded
region.

#### Step 1. Give Each Entity a Position

<!-- keep-instructions-with-figures -->

We'll put A at $(0,0)$ and C at $(6,0)$, just as we did on the ruler. We don't
know where B goes yet, so we'll call its position $(x,y)$. The $x$ tells us
where B is along the ruler. The $y$ is zero on the ruler, positive above it and
negative below it.

![Dashed lines from B meet the horizontal axis at x and the vertical axis at y.](figures/alg_setup_coordinates.svg)

_Figure 11: Here's how to read $x$ and $y$ for one possible position of B._

In general, count the individual Entities in all the questions, including the
one we want to answer. If there are $n$ of them, put the first at the origin and
give each of the others $n-1$ unknown coordinates. Require the distance between
every pair of distinct Entities to be greater than zero.

#### Step 2. Find the Position of Each Collection

To find the position of the midpoint $(A,C)$, we average the first coordinates
of A and C, then average their second coordinates. That puts $(A,C)$ at

$$
\left(\frac{0+6}{2}, \frac{0+0}{2}\right) = (3,0).
$$

![The ring for the Collection is on the horizontal axis, three units to the right of A and three to the left of C.](figures/alg_setup_midpoint.svg)

_Figure 12: The ring stays at $(3,0)$ wherever we put B._

If a Collection contains another Collection, just work from the inside out. We
never have to guess where to put a Collection.

#### Step 3. Express the Decisions as Equations and Inequalities

<!-- keep-instructions-with-figures -->

A is equally similar to B and $(A,C)$. We just worked out that the ring is 3
units from A. So B has to be 3 units from A, too.

To express this condition in terms of $x$ and $y$, draw a line straight down
from B to the ruler and join B to A.

![The segment from A to B is the hypotenuse of a right triangle with legs x and y.](figures/alg_setup_radius.svg)

_Figure 13: The long side of this right triangle has to be 3 units long._

By the Pythagorean theorem, $AB^2 = x^2 + y^2$. We know $AB = 3$, so

$$
x^2 + y^2 = 9.
$$

That's the equation for a circle of radius 3 around A. We drew the top half of
it in Figure 8.

![A circle centered on A passes through B and the midpoint of A and C.](figures/alg_setup_circle.svg)

_Figure 14: B can be anywhere on this circle, even below the ruler._

Do this for every answer we already have. For an equality, set the two squared
distances equal. For a preference, make the squared distance to the favored
alternative smaller.

#### Step 4. Add the Proposed Answer

<!-- keep-instructions-with-figures -->

Let's try "B favors C." That means $BC^2 < AB^2$. Since C is at $(6,0)$, the
horizontal distance from B to C is now measured from 6 instead of zero.

![The segment from B to C is the hypotenuse of a right triangle. Its base runs from x to 6.](figures/alg_setup_second_distance.svg)

_Figure 15: For this position of B, the base is $6-x$ units long._

Squaring $6-x$ gives the same result as squaring $x-6$. So we get

$$
(x-6)^2 + y^2 < x^2 + y^2.
$$

If we multiply out $(x-6)^2$ and cancel the $x^2$ and $y^2$ on both sides, we're
left with $36 - 12x < 0$, or $x > 3$. That's exactly the shaded region in
Figure 9.

![The region to the right of the dashed line at x equals 3 is shaded. The circle just touches the line.](figures/alg_setup_circle_test.svg)

_Figure 16: We need a point on the circle that lies strictly inside the shaded
region._

#### Step 5. Solve the Constraints Together

Can we find $x$ and $y$ that satisfy both $x^2 + y^2 = 9$ and $x > 3$?

First eliminate $y$. Rewrite the equation as $y^2 = 9 - x^2$ and require the
right side to be at least zero. That leaves us with two requirements on $x$.

- The circle requires $-3 \le x \le 3$.
- The shaded region requires $x > 3$.

![On one number line the interval from minus three to three ends in a filled dot. The ray to the right starts with an open dot at three.](figures/alg_setup_interval.svg)

_Figure 17: The circle includes $x=3$. The shaded region leaves it out._

There's no overlap. Cross "B favors C" off the list.

In general each squared distance is a sum of squares, one for each coordinate.
This gives us a finite list of polynomial equations and inequalities.

We can give that list to a program that does _quantifier elimination_ over the
real numbers. We ask it, "Are there values for all these coordinates that make
everything on the list true at once?" Just as we did with $y$, it can turn that
into a question with fewer unknowns. Eventually there are no unknowns left and
we have a yes or a no. This can be expensive, but it always finishes.

If we set a time limit and the computer runs out of time, report that the
calculation is unfinished. Leave the answer on the list to check later.

#### Step 6. Try the Other Two Answers

Keep everything we wrote down in steps 1 through 3. Replace just the answer we
added in step 4 and run the same test again.

- Can B favor A? Now we need $x < 3$. Yes, $(-3,0)$ works.
- Can B be equally similar to A and C? Now we need $x = 3$. Yes, $(3,0)$ works.

Those are the two drawings we made in Figures 4 and 5.

### Preparing a Collection Question

Before we try a second algorithm, let's see how to write a Collection question
using only the distances between individual Entities. Suppose we have two
decisions.

- A favors B over C.
- D favors C over B.

Does $(A,D)$ favor B or C?

We'll turn this question into two lists of squared differences.

#### Replacing a Collection With Its Members

<!-- keep-instructions-with-figures -->

Write $d(X,Y)$ for the _squared_ distance between X and Y. For our question we
want to compare $d((A,D),B)$ with $d((A,D),C)$.

Let's draw one possible arrangement. Join the midpoint of A and D to B and to C.

![A ring halfway between A and D connects to B above the line and C below it.](figures/alg_setup_collection.svg)

_Figure 18: We're comparing the squares of the two lengths that meet at the
ring._

Whenever we see a Collection, use this replacement.

$$
d((X,Y),Z)
\quad\longrightarrow\quad
\frac{d(X,Z)}{2}+\frac{d(Y,Z)}{2}-\frac{d(X,Y)}{4}.
$$

If the Collection is on the right, switch the two arguments first. Repeat until
we have only individual Entities. Replace $d(A,A)$, or any other distance from
an Entity to itself, with zero.

For the distance to B, draw the triangle with corners A, B and D.

![The dashed line from B ends at the midpoint of AD. The other two sides of the triangle are AB and BD.](figures/alg_setup_side_b.svg)

_Figure 19: The replacement for $d((A,D),B)$ uses $AB$, $BD$ and $AD$._

For the distance to C, start with the same segment $AD$ and join its ends to C.

![The dashed line from C ends at the midpoint of AD. The other two sides of the triangle are AC and CD.](figures/alg_setup_side_c.svg)

_Figure 20: The replacement for $d((A,D),C)$ uses $AC$, $CD$ and the same $AD$._

Now apply the formula to both triangles.

| How far is $(A,D)$ from... | Squared distance           |
| -------------------------- | -------------------------- |
| B                          | $AB^2/2 + BD^2/2 - AD^2/4$ |
| C                          | $AC^2/2 + CD^2/2 - AD^2/4$ |

Cancel anything common to both sides. Move any remaining negative terms to the
other side and multiply both sides by the same number to get rid of fractions.
Here we cancel $-AD^2/4$ and double what's left.

![Four sides remain. AB and BD meet at B. AC and CD meet at C.](figures/alg_setup_lists.svg)

_Figure 21: Each alternative contributes two sides. We square their lengths and
add them._

| Left list (B)  | Right list (C) |
| -------------- | -------------- |
| $AB^2$, $BD^2$ | $AC^2$, $CD^2$ |

We compare the sums of the two lists. We leave the distances unknown. Our
decisions tell us $AB^2<AC^2$ and $CD^2<BD^2$. To test a tie for the Collection,
add one more condition.

$$
AB^2+BD^2=AC^2+CD^2.
$$

We ask whether all three conditions can hold at once. Measuring the sides in our
drawing would only tell us what happens in that one example.

#### Checking for Balance

Count the terms in each list. Count $3AB^2$ as three copies of $AB^2$. If the
counts are equal, we'll call the question **balanced**. Our question has two
terms on each side, so it's balanced.

Try the same procedure on the decision we started with in Figure 3. A is equally
similar to B and $(A,C)$. We get $4AB^2 = AC^2$. Four terms on one side and one
on the other. That question is unbalanced.

### The Hybrid Inference Algorithm

We can use this algorithm on any question, even when some of our decisions
involve unbalanced Collection questions.

1. Make the two lists of squared differences for each question. Cancel common
   terms and divide out any common factor. If both lists for the new question
   are empty, return equality.
2. Write down the Entities left in the new question. Keep every decision whose
   lists mention any of those Entities. Add the other Entities in those lists
   and repeat until there's nothing to add.
3. If a decision already compares the same two lists, return its answer. If the
   lists are reversed, reverse the answer.
4. Otherwise, keep the remaining decisions and test a tie on our question.

#### Testing One Answer

If any question we're using is unbalanced, use the drawing test from Euclidean
Inference.

If all the questions balance, we can do a simpler test.

1. Give each pair of individual Entities one unknown number. Use the same number
   for $AB^2$ and $BA^2$ everywhere they occur.
2. For each decision and the answer we're trying, write down the two sums using
   those numbers. Set the sums equal for a tie. For a preference, require the
   favored sum to be smaller.
3. Ask a linear solver whether any real numbers satisfy all these equations and
   strict inequalities at once. Keep the answer if they do. Otherwise, cross it
   off.

#### Using the Tie Test to Select the Remaining Decisions

If a tie is impossible, try the first preference. If it works, keep just that
preference. Otherwise, keep just the second preference.

If a tie is possible, keep it. Set aside all the preferences we were given,
keeping only the equalities. Try each preference on the new question separately
against those equalities. Keep each one that works.

![The tie test branches. No leads to testing the first preference with all decisions. Yes leads to testing each preference with just the equalities.](figures/alg_setup_branch.svg)

_Figure 22: The tie test tells us which decisions to keep for the remaining
tests._

#### An Example of Hybrid Inference

<!-- keep-instructions-with-figures -->

Let's go back to our first example and add one decision. Now we know two things.

1. A is equally similar to B and $(A,C)$.
2. D favors B over C.

Can B still tie A and C? Take Figure 5 and put D at 4.

![On the ruler A is at zero, B is at three, D is at four and C is at six. D is one unit from B and two from C.](figures/alg_setup_tie.svg)

_Figure 23: B still ties A and C, and D favors B over C._

Both decisions hold. Keep the tie.

Now set aside D's preference. We're back to the single equality we used in the
walkthrough. Figure 4 gives us the first preference and Figure 9 rules out the
second. **B can favor A or tie.**

## Part II: Specialized Algorithms

We can often do less work if we know something about the questions involved. For
instance, if all the questions balance, we've already seen that we can skip the
drawing test. Each algorithm in this Part gives us **every possible answer**
when its conditions are met.

### The Graph Search Algorithm

Suppose all our decisions are about individual Entities, and so is the question
we're asking. We can answer it by following chains of differences.

#### Making the Graph

<!-- keep-instructions-with-figures -->

Let's say we have three decisions.

| What we were told                | What we write down |
| -------------------------------- | ------------------ |
| B favors A over D.               | $AB < BD$          |
| D is equally similar to B and C. | $BD = CD$          |
| C favors D over A.               | $CD < AC$          |

Write each difference down just once. $AB$ and $BA$ are the same difference.
Draw an arrow from the shorter difference to the longer one. Let's start with
B's answer.

![An arrow points from AB to BD.](figures/alg_graph_first.svg)

_Figure 24: B favors A over D, so the arrow starts at $AB$._

D gave us a tie. We already have $BD$. Add $CD$ and draw arrows both ways
between them.

![AB points to BD. BD and CD point to each other.](figures/alg_graph_tie.svg)

_Figure 25: We can go either way between $BD$ and $CD$._

Finally, add C's preference.

![An arrow from CD to AC completes the chain from AB through BD and CD to AC.](figures/alg_graph_chain.svg)

_Figure 26: C favors D over A, so we can get from $CD$ to $AC$._

#### Looking Up One Answer

<!-- keep-instructions-with-figures -->

Does A favor B or C? Start at $AB$ and follow the arrows. We can get to $BD$,
then to $CD$ and finally to $AC$.

Now try going from $AC$ to $AB$.

![AC is marked as our starting point. Its only arrow points into it.](figures/alg_graph_reverse.svg)

_Figure 27: Starting at $AC$, we can't take even one step._

| Can we get from $AB$ to $AC$? | Can we get from $AC$ to $AB$? | Keep               |
| ----------------------------- | ----------------------------- | ------------------ |
| Yes                           | No                            | A favors B.        |
| No                            | Yes                           | A favors C.        |
| Yes                           | Yes                           | A ties B and C.    |
| No                            | No                            | All three answers. |

Here we can go from $AB$ to $AC$, but we can't get back. **A favors B.**

When there's more than one arrow to follow, keep a list of places to visit.
Start with just $AB$ on the list. Take one difference off the list, mark it
visited, and add any places its arrows lead to that we haven't visited or
already put on the list. Stop when we reach $AC$ or the list is empty.

### The Transitive Closure Algorithm

<!-- keep-instructions-with-figures -->

Suppose we're going to ask a lot of questions about the same decisions. Start
with the graph we made for Graph Search. This time we'll make a table of
everything we can reach from each difference.

1. Put differences connected by equalities in the same group. Give every
   remaining difference a group of its own.
2. Give each group a list containing just itself. Mark all the groups with no
   arrows to other groups as finished.
3. Pick any unfinished group whose arrows to other groups all lead to finished
   groups. Copy their lists into its list, skipping duplicates. Mark this group
   as finished.
4. Repeat step 3 until we've made a list for every group.

Let's do this with our three decisions. Put $BD$ and $CD$ together. Write each
group's list under its name.

![AB points to the group containing BD and CD, which points to AC. Each group lists just its own differences.](figures/alg_graph_finish_ac.svg)

_Figure 28: $AC$ has no outgoing arrows, so its list is finished._

The middle group has just one arrow going out. It leads to $AC$. Copy that list
into the middle group.

![The middle list now contains BD, CD and AC. Both it and the list for AC are finished.](figures/alg_graph_finish_tie.svg)

_Figure 29: Starting at either $BD$ or $CD$, we can reach all three differences
on the middle list._

Now copy the whole middle list into the list for $AB$.

![The first list contains AB, BD, CD and AC. All three lists are finished.](figures/alg_graph_finish_ab.svg)

_Figure 30: We got $AC$ on the list for $AB$ without following the whole chain
again._

Here's our table, in the order we finished the lists.

| Start at     | We can reach           |
| ------------ | ---------------------- |
| $AC$         | $AC$                   |
| $BD$ or $CD$ | $BD$, $CD$, $AC$       |
| $AB$         | $AB$, $BD$, $CD$, $AC$ |

Now we can answer the two questions about reachability by looking in the table.
If a difference has never come up, give it a list containing only itself.

### The Shortest Chain Algorithm

<!-- keep-instructions-with-figures -->

To find the fewest decisions that force A to favor B over C, search for the
shortest path from $AB$ to $AC$.

1. Give each arrow the number of the decision it came from. Keep the two arrows
   for each tie, both with the same number.
2. Start a list with $AB$. Take the first item off the front and follow each of
   its arrows. Add each difference we haven't seen before to the back of the
   list. Write down where we reached it from and which decision we used.
3. Repeat until we reach $AC$ or run out of items.
4. If we reach $AC$, follow our notes back to $AB$. Read the decisions in
   reverse order to get a shortest chain.

Let's number the decisions in the order we were given them.

![Decision 1 leads from AB to BD. Decision 2 goes both ways between BD and CD. Decision 3 leads from CD to AC.](figures/alg_graph_numbers.svg)

_Figure 31: Both arrows for the tie have the number 2._

Here's what we write down as we go from $AB$ to $AC$.

| Where we got to | Where we came from | Decision |
| --------------- | ------------------ | -------: |
| $BD$            | $AB$               |        1 |
| $CD$            | $BD$               |        2 |
| $AC$            | $CD$               |        3 |

We need **all three decisions**. Now suppose we also learn that B favors A over
C and C favors B over A. Add these as decisions 4 and 5.

![The original three-arrow chain from AB to AC now has a shorter alternative through BC, using arrows 4 and 5.](figures/alg_graph_new.svg)

_Figure 32: The new chain takes just two steps, $AB<BC<AC$._

Run the search again. After visiting $AB$, our list is $BD$, $BC$. Visiting $BD$
puts $CD$ at the back of the list. That means we visit $BC$ next, and from there
we reach $AC$.

If we don't already know the answer and the search fails, try the other
direction. A chain of ties gives a tie. Any preference in the chain makes the
starting difference strictly shorter. If neither search finds a chain, all three
answers are possible under the assumptions of Graph Search.

#### Searching From Both Ends

<!-- keep-instructions-with-figures -->

If we've already computed Transitive Closure, we can look up which direction to
search. For a tie, either direction will do.

Use the original arrows. Start one search at each end. Follow arrows forward
from the start and backward from the finish. At each step choose the side with
fewer places to visit and advance that whole side by one arrow. When the
searches meet, join the two chains there.

Let's take one step from $AB$ in our new graph.

![Following arrows 1 and 4 from AB reaches BD and BC.](figures/alg_graph_left.svg)

_Figure 33: Our first search has two places to visit. The other still has just
one, $AC$._

Start at $AC$ and follow the arrows backward one step.

![Following arrows 3 and 5 backward from AC reaches CD and BC. The two searches meet at BC.](figures/alg_graph_both.svg)

_Figure 34: Both searches reached $BC$. Read arrow 4 and then arrow 5 in their
original directions._

### The Disjoint Differences Algorithm

<!-- keep-instructions-with-figures -->

Suppose $(A,C)$ favors $(B,C)$ over $(A,D)$. We also know C favors D over A.
Does A favor B or C?

Here's one drawing that fits the decisions. Mark the three Collections at the
midpoints of the dashed lines.

![From the midpoint of AC, the distance to the midpoint of BC is half of AB. The distance to the midpoint of AD is half of CD.](figures/alg_graph_halves.svg)

_Figure 35: The two lengths we're comparing are $AB/2$ and $CD/2$._

Now let's make the graph from the decisions.

1. Make the two lists for the Collection decision. After cancellation we have
   $AB^2/4$ on the left and $CD^2/4$ on the right.
2. Clear the fractions. We have one term on each side. Put the arrow
   $AB\longrightarrow CD$ in the graph.
3. Add the arrow $CD\longrightarrow AC$ for C's answer.
4. Use Graph Search. We can follow the arrows from $AB$ to $AC$. **A favors B.**

![The answer for the Collection (A,C) gives the arrow from AB to CD. The answer for C gives the arrow from CD to AC.](figures/alg_graph_disjoint.svg)

_Figure 36: The first arrow connects two differences that have no Entity in
common._

In general, whenever each list contains just one distinct term and the two terms
have the same multiplicity, use the ordinary graph rule. For a tie, draw both
arrows. We can do this for a new question too. The comparison of $AB$ with $CD$
is a calculation we make from the Collection question.

If every decision reduces to an order or a tie between individual distances, we
can use the graph just as we did with individual Entity decisions. If only some
do, we can still use anything they force. Take unresolved questions back to the
full list of decisions.

### The Weighted Matching Algorithm

Use this algorithm when the graph represents every decision as an order or a tie
between individual distances and the new question is balanced.

Go back to the
[two lists we made for $(A,D)$](#replacing-a-collection-with-its-members). We
know A favors B over C and D favors C over B.

#### Finding a Match

<!-- keep-instructions-with-figures -->

Take a term on the left. We can match it with a term on the right if we can
follow the arrows from the first difference to the second in our graph. Use each
copy of a term only once.

Put the terms in two columns. Draw an arrow from one term to another in the
opposite column whenever we find a path between them in that direction. Make the
arrow thick when we use it for a match.

With our two decisions, we can match $AB^2$ with $AC^2$. No path leads from $BD$
to $CD$.

![The thick top arrow goes from AB² to AC². The only arrow at BD² points toward it from CD².](figures/alg_match_left.svg)

_Figure 37: The bottom arrow goes the wrong way. We can't match $BD^2$._

Clear the match and try going from right to left. This time we can match $CD^2$
with $BD^2$.

![The bottom arrow from CD² to BD² is thick. The top arrow still points right.](figures/alg_match_right.svg)

_Figure 38: Now $AC^2$ has nowhere to go._

| Can we match every term going left to right? | Going right to left? | Keep                   |
| -------------------------------------------- | -------------------- | ---------------------- |
| Yes                                          | No                   | The first preference.  |
| No                                           | Yes                  | The second preference. |
| Yes                                          | Yes                  | Equality.              |
| No                                           | No                   | All three answers.     |

Neither direction worked. **$(A,D)$ can favor B, favor C, or tie.**

#### Changing an Earlier Match

<!-- keep-instructions-with-figures -->

Suppose we get four more decisions.

| What we were told  | What we add to the graph |
| ------------------ | ------------------------ |
| B favors A over C. | $AB \longrightarrow BC$  |
| C favors B over D. | $BC \longrightarrow CD$  |
| D favors B over A. | $BD \longrightarrow AD$  |
| A favors D over C. | $AD \longrightarrow AC$  |

Try the same first match again. Pair $AB^2$ with $AC^2$. Now we can get from
$BD$ through $AD$ to $AC$. Draw a dashed arrow for the match we'd like to make.

![A thick arrow from AB² and a dashed arrow from BD² both point to AC².](figures/alg_match_occupied.svg)

_Figure 39: We need $AC^2$ for $BD^2$, but we've already used it._

We can match $AB^2$ with $CD^2$ using the path from $AB$ through $BC$ to $CD$.
Draw a second dashed arrow.

![A new dashed arrow leads from AB² to CD², crossing the dashed arrow from BD² to AC².](figures/alg_match_alternate.svg)

_Figure 40: $AB^2$ has another choice. $CD^2$ is free._

Move the first match to $CD^2$.

![The match from AB² now ends at CD². The only arrow still dashed leads from BD² to AC².](figures/alg_match_move.svg)

_Figure 41: We've freed $AC^2$._

Now match $BD^2$ with $AC^2$.

![Both diagonal arrows are thick. AB² goes to CD² and BD² goes to AC².](figures/alg_match_complete.svg)

_Figure 42: Each term on the left has its own match on the right._

Here are the two chains we used.

| Left term | Chain we used  | Right term |
| --------- | -------------- | ---------- |
| $AB^2$    | $AB < BC < CD$ | $CD^2$     |
| $BD^2$    | $BD < AD < AC$ | $AC^2$     |

Clear the matches and try going the other way.

![CD² is matched with BD². Both arrows at AC² point into it.](figures/alg_match_reverse.svg)

_Figure 43: Even with the four new decisions, no arrow takes us from $AC^2$ to
the left._

We can match every term going left to right. Going right to left, we can't.
**$(A,D)$ now has to favor B.**

#### Finding All the Matches by Computer

<!-- keep-instructions-with-figures -->

Here's how to handle any number of changes to earlier matches.

1. Start at an unmatched left term.
2. From a left term, visit every right term it can match. From an occupied right
   term, visit the left term currently using it. Keep track of where we came
   from and skip places we've already visited on this search.
3. If we reach an unused right term, follow our steps back. Add the new matches
   and remove the old ones along that path. If we run out of places to visit
   first, matching in this direction failed.
4. Repeat until every left term has a match or a search fails.
5. Switch the lists and repeat the whole procedure with no initial matches.

The following diagram shows the path from the unmatched $BD^2$ to the free
$CD^2$ in the order we visited the terms.

![The search visits BD², AC², AB² and CD² in order. The middle arrow points back from AB² to AC².](figures/alg_match_search.svg)

_Figure 44: At $AC^2$ we follow the earlier match backward to find out which
term we can move._

For large coefficients we can keep a count of how many copies are available and
move many copies at once. This is a _maximum flow_ algorithm.

### The Two-Member Matching Algorithm

Use the same graph as in Weighted Matching. Suppose we're asking whether $(A,D)$
favors B or C, with four distinct Entities. We can do the whole job with Graph
Search. If we've already computed Transitive Closure, use its table for the same
lookups.

1. Find A's and D's answers about B and C. If both are forced and agree, use
   their answer and stop. If one is forced to tie and the other has a forced
   preference, use the preference and stop. Otherwise try the other pairing.
2. Look for a path from $AB$ to $CD$ and another from $BD$ to $AC$. If we find
   both, we have a match from left to right.
3. Look for the same two paths in reverse. If we find both, we have a match from
   right to left.
4. Use the table in [Finding a Match](#finding-a-match).

Take the example we just worked through. A and D disagree. With the first two
decisions alone, neither pair of paths exists. **All three answers are
possible.** With the four additional decisions, we find both paths in step 2 and
only one direction works. **$(A,D)$ favors B.**

### The Ordering and Cuts Algorithm

Use this algorithm in the same circumstances as Weighted Matching. Start again
with just our first two decisions, $AB < AC$ and $CD < BD$.

#### Making One Ordering

Make the reachability table, including any new differences in our two lists.
Each time we finish a group, write it down. If several groups are ready at once,
write them in any order. Keep equal differences together.

For instance, we could write down $AC$, then $BD$, then $AB$, then $CD$. This is
one possible order, longest first. We haven't learned whether $AC$ is actually
longer than $BD$.

![AC, BD, AB and CD in a row. The two arrows point back from AB to AC and from CD to BD.](figures/alg_cuts_order.svg)

_Figure 45: In a longest-first Ordering, every preference arrow points back to
an earlier difference._

#### Keeping a Running Total

Start at zero. Go through the groups in that order. Add one for each copy of a
term on the left and subtract one for each copy on the right. Check the total
after the whole group.

| Difference | Change | Running total |
| ---------- | -----: | ------------: |
| $AC$       |   $-1$ |          $-1$ |
| $BD$       |   $+1$ |           $0$ |
| $AB$       |   $+1$ |           $1$ |
| $CD$       |   $-1$ |           $0$ |

- A negative total anywhere means the first preference is possible.
- A positive total anywhere means the second preference is possible.
- As soon as we've seen both signs, keep all three answers and stop.
- If every total was zero, keep just equality.

Here we saw both signs. **All three answers are possible.**

![The running total starts at zero, falls to minus one at AC, returns to zero at BD, rises to one at AB and returns to zero at CD.](figures/alg_cuts_both.svg)

_Figure 46: By the time we reach $AB$, we've been on both sides of zero._

#### Matching Terms in Order

<!-- keep-instructions-with-figures -->

We still have to check the other preference. If the only sign we saw was
positive, switch the two lists and the names of the two preferences for the rest
of the calculation.

Now the totals are all negative or zero. We know the first preference is
possible.

1. Cancel terms in the same equality group on opposite sides.
2. Sort both lists longest first using the Ordering we made.
3. Try matching the first term on the left with the first term on the right, the
   second with the second, and so on. Check each match against the **arrows in
   the graph**. A term's place in our chosen Ordering isn't enough.
4. If every pair matches, keep just the first preference. If any pair fails, we
   still have to check whether a different pairing would work.

For example, add back our four extra decisions. The terms in our two lists now
occur in the order $AC$, $BD$, $CD$, $AB$. The totals are $-1$, $0$, $-1$, $0$.

![The running total falls to minus one at AC and again at CD. It returns to zero at BD and AB.](figures/alg_cuts_negative.svg)

_Figure 47: Now we reach $CD$ before $AB$. The total never goes above zero._

Pairing the two lists in order gives $BD$ with $AC$ and $AB$ with $CD$. Follow
the arrows to check each pair.

![The first path runs from BD through AD to AC. The second runs from AB through BC to CD.](figures/alg_cuts_pairs.svg)

_Figure 48: We can reach the right term in each row from the left term._

Both matches work. **$(A,D)$ favors B.**

#### Finding the Minimum Cut

<!-- keep-instructions-with-figures -->

Suppose we saw a negative total, but pairing the terms in order failed. Can the
second preference also occur?

1. Draw a starting point, a column for the left terms, a column for the right
   terms and a finish point. Write each distinct term once in its column.
2. Draw an arrow from the start to each left term and from each right term to
   the finish. Label each arrow with the number of copies of that term.
3. Draw an arrow from each left term to every right term it can match. Label
   each of these arrows with the total number of copies on the left.
4. Cut enough arrows to break every path from start to finish. Use a _minimum
   cut_ algorithm to find the smallest possible sum of the labels on the cut
   arrows.

If that sum is smaller than the number of copies on the left, keep all three
answers. Otherwise, keep just the first preference.

Let's keep our original two decisions and just the two extra decisions about
$AD$. That gives us

$$
AB < AC, \qquad CD < BD < AD < AC.
$$

We can still use $AC$, $BD$, $CD$, $AB$ for the terms in our lists. We get the
same totals. But now there's no path from $AB$ to $CD$.

Draw the outside arrows first. Each term appears once, so each arrow gets a 1.

![Start points to BD squared and AB squared. AC squared and CD squared point to Finish. All four arrows have label one.](figures/alg_cuts_outer.svg)

_Figure 49: We have two terms on each side._

Both $BD$ and $AB$ can reach $AC$. Neither can reach $CD$. Draw the two arrows
to $AC^2$ and give each a 2.

![BD squared and AB squared both point to AC squared. Each new arrow has label two. No arrow leads to CD squared.](figures/alg_cuts_matches.svg)

_Figure 50: Both paths to the finish go through $AC^2$._

Cut the arrow from $AC^2$ to the finish.

![A slash marks the arrow from AC squared to Finish. Its label is one. Neither path to Finish survives.](figures/alg_cuts_cut.svg)

_Figure 51: A single cut costing 1 breaks both paths._

The minimum is 1. We have two terms on the left, so $1 < 2$. **All three answers
are possible.**

### The Signed Graph Algorithm

Suppose $(A,B)$, $(B,C)$ and $(C,A)$ all tie X and Y. How does A compare X and
Y? We haven't been given any individual's answer.

Use this algorithm when **every question** compares the same two individual
Entities X and Y. Each subject must be an individual or a pair of individuals,
and neither X nor Y can be a member of the subject or the subject itself.

#### Making the Signed Graph

<!-- keep-instructions-with-figures -->

Write $t_A$ for $AX^2-AY^2$. We don't need to know its value. Make two places in
the graph for A, labeled $t_A$ and $-t_A$. Do the same for each individual
Entity that occurs alone or in a pair as a subject.

| What we know     | What to put in the graph                                |
| ---------------- | ------------------------------------------------------- |
| A favors X       | $t_A\longrightarrow -t_A$                               |
| $(A,B)$ favors X | $t_A\longrightarrow -t_B$ and $t_B\longrightarrow -t_A$ |

If the preference is for Y, reverse the arrows. For a tie, draw every arrow both
ways.

Let's draw the arrows for $(A,B)$ first. We'll use a double arrow for each
connection we can follow both ways.

![A double arrow joins t for A to minus t for B. Another joins t for B to minus t for A.](figures/alg_signed_ab.svg)

_Figure 52: The tie for $(A,B)$ gives us two double arrows._

Now add the tie for $(B,C)$.

![The upper path now reaches t for C. The lower path reaches minus t for C.](figures/alg_signed_bc.svg)

_Figure 53: We have two separate paths. Neither gets us from $t_A$ to $-t_A$._

Add the tie for $(C,A)$.

![Double arrows join t for C to minus t for A and t for A to minus t for C, closing the loop.](figures/alg_signed_ca.svg)

_Figure 54: The last two arrows join the paths into a loop._

#### Looking Up an Answer

<!-- keep-instructions-with-figures -->

For A, look for paths in both directions between $t_A$ and $-t_A$. A path only
from the first to the second gives X. A path only in reverse gives Y. Paths both
ways give a tie. With neither path, keep all three answers.

Start at $t_A$. Follow the arrows along the top through $-t_B$ and $t_C$.

![The highlighted path goes from t for A through minus t for B and t for C to minus t for A.](figures/alg_signed_route.svg)

_Figure 55: We can go from $t_A$ to $-t_A$ and back along the same path._

**A ties X and Y.** Starting at B or C gives the same answer.

For a pair $(A,B)$, do the same search between $t_A$ and $-t_B$. If neither path
exists, look up A's and B's individual answers. Combine them as we did in
[Two-Member Matching](#the-two-member-matching-algorithm). If both are forced
and agree, use their answer. If one is forced to tie and the other has a forced
preference, use the preference. Otherwise, keep all three answers.

For example, suppose we know only that A and B both favor X. Circle the two
places we want to connect for $(A,B)$.

![Separate arrows go from each individual's value to its negative. The circled endpoints belong to different arrows.](figures/alg_signed_individuals.svg)

_Figure 56: There's no path between $t_A$ and $-t_B$._

We still have both individual answers. Combining them gives us **$(A,B)$ favors
X**.

### The Linear Feasibility Algorithm

Suppose our decisions and the question we're asking all balance. We can use the
[linear test from Hybrid Inference](#testing-one-answer) even if we can't put
all our decisions in a graph. This time we only need two tests.

1. Keep all the decisions and try the first preference.
2. Replace just that preference with the second one and try again.

If both preferences work, keep all three answers. If just one works, keep that
one alone. If neither works, keep just equality.

#### An Example With a Collection Decision

<!-- keep-instructions-with-figures -->

Suppose A favors B over C, and $(A,D)$ ties B and C. How does D compare B and C?

Call the numbers for $AB^2$, $AC^2$, $BD^2$ and $CD^2$ respectively $a$, $b$,
$c$ and $d$. Give the solver $a < b$ for A's preference. Let's draw two strips
to stand for $a$ and $b$.

![A strip of length a for B is shorter than a strip of length b for C.](figures/alg_signed_terms.svg)

_Figure 57: A favors B, so the strip for B starts out shorter._

Give the solver $a + c = b + d$ for the Collection's tie. Once we add $c$ to the
top strip and $d$ to the bottom one, the two strips have to end at the same
place. Try $c < d$.

![Adding the shorter piece c to the upper strip leaves its end to the left of the lower strip's end.](figures/alg_signed_trial.svg)

_Figure 58: With $c < d$, the top strip falls short._

The solver says no. Replace $c < d$ with $d < c$. Keep $d$ where it is in our
drawing and lengthen $c$ until the ends line up.

![The top strip of length a plus c and the bottom strip of length b plus d now end together.](figures/alg_signed_totals.svg)

_Figure 59: This time the two sums are equal and $d < c$._

The solver says yes. **D favors C.**

### The Triangle Inference Algorithm

Use this algorithm when only three individual Entities remain after simplifying
the question and setting aside unrelated decisions. Let's start with an
unbalanced question when all the decisions balance.

Suppose B ties A and C. Can A favor B over $(A,C)$?

#### Step 1. Keep the Preference for the Shorter List

<!-- keep-instructions-with-figures -->

Make the two lists for the new question. Keep the preference for the side with
fewer terms. Here we're comparing $4AB^2$ with $AC^2$, so we keep **A favors
$(A,C)$**.

Let's draw that answer. Put A and C six units apart and B five units from each.

![B is five units from both A and C. The midpoint of AC is three units from A.](figures/alg_triangle_isosceles.svg)

_Figure 60: B ties A and C, and A favors $(A,C)$ over B._

#### Step 2. Try a Tie

Write $x$, $y$ and $z$ for $AB^2$, $AC^2$ and $BC^2$. Use the same scale
throughout the calculation and set $x+y+z=1$. To get these numbers from a
drawing, divide each squared distance by the sum of all three.

1. Set the two sums in the new question equal. Solve this equation and $x+y+z=1$
   together. Express the three numbers in terms of one variable. If there's no
   solution, return just the preference from step 1.
2. Require all three numbers to be positive. Apply the equations and
   inequalities from the known decisions.
3. Keep only values of the variable that also satisfy $2(x^2+y^2+z^2)\le 1$.
   This is the triangle test.

Here a tie requires $y=4x$, so $z=1-5x$. B's answer requires $z=x$. That leaves
just one choice.

$$
x=1/6,\qquad y=4/6,\qquad z=1/6.
$$

#### Step 3. Interpret the Triangle Test

<!-- keep-instructions-with-figures -->

- If no value survives, keep just the original preference.
- If some value survives, keep equality too.
- If any surviving value gives $2(x^2+y^2+z^2)<1$, also keep the opposite
  preference.

In our example the triangle test gives exactly 1. We can draw the tie. Keep A
and C six units apart and move B down to the midpoint.

![B sits in the ring at the midpoint of AC. AB and BC are both 3 and AC is 6.](figures/alg_triangle_midpoint.svg)

_Figure 61: The squared distances are 9, 36 and 9. Dividing each by 54 gives
$1/6$, $4/6$ and $1/6$._

**A can favor $(A,C)$ or tie. A can't favor B.**

#### When Earlier Decisions Are Unbalanced

<!-- keep-instructions-with-figures -->

This time we don't start by keeping either preference. Try each of the three
answers separately.

1. Write down the given decisions and the answer we're trying as equations and
   strict inequalities in $x$, $y$ and $z$. Include $x>0$, $y>0$ and $z>0$.
   Again set $x+y+z=1$.
2. Remove duplicates, including inequalities that differ only by a positive
   factor. If a condition is always true when $x+y+z=1$, drop it. If it's always
   false, reject this answer.
3. If we have any equation besides $x+y+z=1$, take one. Use it with $x+y+z=1$ to
   express the three numbers in terms of one variable, just as in step 2 of the
   example. Keep the answer if any value satisfies all the remaining conditions
   and $2(x^2+y^2+z^2)\le 1$. We're done with this answer.
4. Otherwise try $x=y=z=1/3$. If all the inequalities hold, keep the answer.
5. Take each inequality that failed at $1/3$ in turn. Change just that one to
   equality. Use the one-variable test again, this time requiring
   $2(x^2+y^2+z^2)<1$. Leave all the other inequalities strict. If any of these
   tests succeeds, keep the answer. If they all fail, reject it.

For instance, return to the decision from Figure 3. A ties B and $(A,C)$. Can B
favor C over A? We have $y=4x$, so $z=1-5x$. Start with the values of $x$ that
make all three numbers positive.

![The interval from zero to one fifth has an open circle at each end.](figures/alg_triangle_positive.svg)

_Figure 62: At $x=0$, A and B would coincide. At $x=1/5$, B and C would
coincide. Leave out both endpoints._

Now apply the triangle test.

$$
84x^2-20x+1\le 0,\qquad\text{or}\qquad 1/14\le x\le 1/6.
$$

![The remaining interval runs from one fourteenth to one sixth, with a solid dot at each end.](figures/alg_triangle_interval.svg)

_Figure 63: This time we keep both endpoints._

For B to favor C we'd need $z<x$, or $x>1/6$.

![The interval that would let B favor C starts with an open circle at one sixth, directly above the last solid dot allowed by the triangle test.](figures/alg_triangle_excluded.svg)

_Figure 64: The two intervals have no value in common. Cross off B favoring C._

At $x=1/6$ we get a tie. At $x=1/10$ B favors A.

![One tenth is inside the allowed interval. One sixth is its right endpoint.](figures/alg_triangle_answers.svg)

_Figure 65: We've found a value of $x$ for each of the two remaining answers._

To draw the case $x=1/10$, put B three units directly above A. Keep C six units
to the right of A.

![A right triangle has AB equal to 3, AC equal to 6 and BC squared equal to 45.](figures/alg_triangle_right.svg)

_Figure 66: Here $x=9/(9+36+45)=1/10$. A still ties B and $(A,C)$, and B favors
A._

**We get the same two answers as in Figures 4 and 5.**

## Part III: Inference Shortcuts

Suppose a calculation tells us that B can't favor C over A. That leaves two
answers to check. Can B favor A? Can B tie A and C?

A shortcut can sometimes settle the whole question. If it rules out two answers,
the remaining answer is forced. If it leaves us with two or three, we still have
to find out which of them are possible. We can try another shortcut or finish
with one of the algorithms in Parts I and II.

### Agreement

<!-- keep-instructions-with-figures -->

In [Two-Member Matching](#the-two-member-matching-algorithm) we started by
looking up the two members' answers. We can use that first step even when some
of our decisions won't fit in the graph.

Suppose we already know that A favors B over C, and D is equally similar to B
and C. How does $(A,D)$ compare B and C?

Let's draw one example. Draw a line through all the points equally far from B
and C. Put A on B's side of the line and D on the line itself.

![A is to the left of the dashed line between B and C. D lies on the line.](figures/alg_agreement_members.svg)

_Figure 67: A favors B. D ties B and C._

1. Look up A's answer about B and C.
2. Look up D's answer about the same two alternatives, in the same order.
3. If the answers agree, use that answer for $(A,D)$. If just one member ties,
   use the other member's answer.

Here D ties, so **$(A,D)$ favors B**. Mark the midpoint of A and D with a ring.

![The ring halfway along the segment from A to D lies on B's side of the dashed line.](figures/alg_agreement_midpoint.svg)

_Figure 68: The two matching strokes mark the equal halves of the segment. The
ring is closer to B._

If the two members favor opposite alternatives, leave the question open for
another algorithm. Do the same if either answer is missing. We haven't yet
determined which answers are possible.

If a member is itself a Collection, we can repeat these steps for its members.
Only use member questions we could ask under
[Participation](../space/space_from_reason_alone.md#28-participation).

### Reverse Agreement

<!-- keep-instructions-with-figures -->

This time we know that $(A,D)$ ties B and C, and A favors B. Can we infer D's
answer?

Start a new drawing. Keep A where it was and put the ring for $(A,D)$ on the
dividing line. Leave D out for now.

![A is still on B's side. The ring for the Collection of A and D lies on the dashed line.](figures/alg_agreement_tie.svg)

_Figure 69: This time it's the Collection that ties B and C._

1. Look up the Collection's answer and the known member's answer about the same
   two alternatives.
2. If the known member ties, give the other member the Collection's answer.
3. If the known member has a preference and the Collection gives a different
   answer, give the other member the opposite preference.
4. If the Collection and the known member have the same preference, pass the
   question to another algorithm.

Here we use step 3. **D favors C.** To put D in our drawing, go from A to the
ring and continue the same distance in the same direction.

![The line from A through the ring ends at D on C's side. Both halves of the segment have the same length.](figures/alg_agreement_reverse.svg)

_Figure 70: D is on the other side of the dividing line from A._

#### Using Both Directions Together

<!-- keep-instructions-with-figures -->

Suppose we also know that E favors C over B. Add E on C's side of the line.

![E joins D on C's side of the dashed line.](figures/alg_agreement_another_member.svg)

_Figure 71: We inferred D's answer and were given E's._

We can now use D's answer with E's. Agreement gives us **$(D,E)$ favors C**.
Mark the midpoint of D and E.

![The first ring is on the dividing line. The new ring halfway between D and E is on C's side.](figures/alg_agreement_combined.svg)

_Figure 72: The second ring is closer to C._

To do this on a computer, keep a list of the Collection questions we're working
on and the permissible questions about their members. Whenever we learn an
answer, revisit the entries that use it. Apply Agreement or Reverse Agreement
wherever we now have enough information. Add each new answer just once. Stop
when we've answered our question or there's nothing new to check.

### Common Contribution Cancellation

<!-- keep-instructions-with-figures -->

Suppose A favors B over C. Does $(A,T)$ favor $(B,T)$ or $(C,T)$?

Let's draw one example. Join T to each of B, A and C. Mark the three midpoints.

![The rings halfway along the dashed lines from T to B, A and C lie on a line. The middle ring is two units from the left ring and three from the right.](figures/alg_cancel_shared.svg)

_Figure 73: In this drawing, $(A,T)$ is 2 units from $(B,T)$ and 3 from
$(C,T)$._

Remove T from all three Collections. We're back to A comparing B and C.

![A lies between B and C, four units from B and six from C.](figures/alg_cancel_removed.svg)

_Figure 74: Both distances doubled. B is still closer._

So we can use A's answer directly. **$(A,T)$ favors $(B,T)$.**

Here's how to recognize the same comparison even when the Collections are nested
or their members are in a different order.

1. Make a row for each participant, with one column per Entity. Start with a
   share of one. At every Collection divide the share equally between its
   members. Add up the shares that reach each Entity.
2. Subtract each alternative's row from the subject's row. We now have two rows.
3. Remove columns that are zero in both rows. Keep the Entity names on the
   remaining columns. Multiply both rows by the same positive number to clear
   fractions. Divide all the entries by their greatest common divisor. Use one
   divisor for the two rows together.
4. In each row, if the first nonzero entry is negative, reverse all its signs.
   Always use the same column order.
5. Look up the resulting pair of rows among the decisions we've processed the
   same way. If the rows occur in reverse order, reverse the answer.

Here's step 2 for our example.

| Difference         |  A |  B |  C |  T |
| ------------------ | -: | -: | -: | -: |
| $(A,T)$ to $(B,T)$ |  ½ | −½ |  0 |  0 |
| $(A,T)$ to $(C,T)$ |  ½ |  0 | −½ |  0 |

Drop T's column and double both rows. We get $(1,-1,0)$ and $(1,0,-1)$, the same
rows we get for A comparing B and C.

When the same member occurs directly in all three Collections, we can simply
remove it from all three, as we did with T. Repeat as long as we can. If what
remains doesn't meet Participation, keep it as a calculation with the two rows.
We can't ask it as a new Similarity question.

Try this on the decisions as well as the new question. Keep any simplifications
we make, even if we still need another algorithm.

#### Using Three Shortcuts on One Question

<!-- keep-instructions-with-figures -->

Suppose $(A,D)$ ties B and C. A favors B and E favors C. Does $((D,E),T)$ favor
$(B,T)$ or $(C,T)$?

1. [Common Contribution Cancellation](#common-contribution-cancellation) removes
   T. Now we're asking whether $(D,E)$ favors B or C.
2. [Reverse Agreement](#reverse-agreement) gives us D's answer from the first
   two decisions. D favors C.
3. [Agreement](#agreement) combines that with E's answer. Both favor C.

So **$((D,E),T)$ favors $(C,T)$**. Let's put T back into the drawing from
[Using Both Directions Together](#using-both-directions-together). Join T to B,
C and the ring for $(D,E)$.

![The midpoint between T and the ring for (D,E) lies closer to the midpoint of TC than to the midpoint of TB.](figures/alg_cancel_restore.svg)

_Figure 75: The ring for $((D,E),T)$ is halfway from T to the ring for $(D,E)$._

### Indexed Agreement

<!-- keep-instructions-with-figures -->

Suppose A favors $((B,C),(D,E))$ over X. F ties $((B,D),(C,E))$ and X. Can we
combine those two answers?

1. Make the row of shares from Common Contribution Cancellation for each
   participant. Give participants with identical rows the same name.
2. File each answer under the names of the two alternatives and the subject.
   Pick a fixed order for each pair of alternatives. Whenever we switch them,
   switch the answer too.
3. For each Collection subject, also file a reference to its answer under each
   member's name. Use only comparisons allowed by Participation.
4. To answer a question about a Collection, look up its members' answers and try
   Agreement. To find a missing member's answer, follow the references to
   Collections containing it and try Reverse Agreement.
5. Save each new answer. Skip a lookup if we're already working on it. If we run
   out of lookups, pass the original questions to another algorithm.

Let's do the first step for A's comparison. Start with one share at the top.
Give half to each pair. Split each half in two again.

![The Collection splits into (B,C) and (D,E), each with half the share. B, C, D and E each receive a quarter.](figures/alg_cancel_first_pairs.svg)

_Figure 76: B and C split one half. D and E split the other._

Now do the same thing for F's comparison.

![The pairs are now (B,D) and (C,E). B, D, C and E each receive a quarter.](figures/alg_cancel_second_pairs.svg)

_Figure 77: C and D have switched places. Each Entity still gets a quarter._

Give both Collections the name Y. Now A favors Y and F ties Y and X. Use
Agreement. **$(A,F)$ favors Y.**

![F is equally far from X and Y. A lies nearer Y, and the ring halfway from A to F is also on Y's side.](figures/alg_cancel_named.svg)

_Figure 78: The midpoint of A and F lies on Y's side of the dividing line._

If our decisions include individual Entity comparisons, we can use Graph Search
to fill in missing member answers before we start. For example, if we need A's
answer about B and C, look for a chain from $AB$ to $AC$ or back. Save a forced
answer. If we find no chain, keep looking in the Collection decisions.

### Linear Elimination

<!-- keep-instructions-with-figures -->

Suppose some questions don't balance. We can still use linear arithmetic to
cross answers off our list.

1. Make the same equations and inequalities as in the linear test from Hybrid
   Inference. Require the number for each pair of distinct Entities to be
   positive.
2. Use the given equalities to substitute for as many unknowns as possible.
3. Try each answer to the new question in turn. Add its condition, check whether
   the resulting linear system has a solution, then remove just that condition.
4. Cross off every answer for which the solver said no. If one answer remains,
   return it. Otherwise, check the remaining answers with a geometric algorithm.

Take the decision from Figure 3 again. A is equally similar to B and $(A,C)$.
How does A compare B and C individually?

Write $x$ for $AB^2$ and $y$ for $AC^2$. Our decision gives $4x=y$. Replace $y$
with $4x$ and require $x>0$.

| Answer to try  | Test   | Solver's answer |
| -------------- | ------ | --------------- |
| A favors B     | $x<4x$ | Yes             |
| A ties B and C | $x=4x$ | No              |
| A favors C     | $x>4x$ | No              |

**A favors B.**

Now ask the original question about B. Write $z$ for $BC^2$. On our ruler $AB=3$
and $AC=6$, so $x=9$ and $y=36$. The equation $4x=y$ lets us give $z$ any
positive value.

![Three choices of z on a number line. At 4 B favors C, at 9 B ties, and at 16 B favors A.](figures/alg_marks_linear.svg)

_Figure 79: The linear test allows all three answers._

Can we draw B favoring C? Try $z=4$. That gives us just 2 units to get from B to
C. Put B as far toward C as we can.

![A is at zero, B at three and C at six. A step of two units from B toward C ends at five.](figures/alg_marks_short.svg)

_Figure 80: We're still one unit short of C._

That rules out $z=4$. In Figure 9 the drawing test ruled out **every** position
where B would favor C.

#### Eliminating a Variable by Hand

<!-- keep-instructions-with-figures -->

If an equation gives us the value of a variable, substitute it everywhere.
Otherwise, put every inequality involving that variable in the form of an upper
or lower bound. Require every lower bound to be less than every upper bound.
Keep these new inequalities and discard the ones involving the variable. If
there's only one kind of bound, just discard those inequalities.

For example, suppose a number has to be greater than both 2 and 4, and less than
both 7 and 9.

![The interval between 4 and 7 is highlighted. Both endpoints are excluded. The other bounds are 2 and 9.](figures/alg_marks_bounds.svg)

_Figure 81: We can put the number anywhere between 4 and 7, excluding the
endpoints._

Repeat until we can read off the result. If the list grows too long, we can stop
early and pass the original problem to Hybrid Inference. Have it test every
answer we haven't ruled out.

### Coincident Marks

<!-- keep-instructions-with-figures -->

Suppose we have two decisions.

- A is equally similar to B and $(A,C)$.
- B is equally similar to A and C.

Now D compares B with $(A,C)$. We have no decisions about D.

1. Write down the squared distance **between the two alternatives**.
2. Expand the Collections as before. Use the known equalities to simplify the
   expression.
3. If the expression reduces to zero, return a tie. Otherwise continue with
   another algorithm.

Here we get

$$
d(B,(A,C)) = AB^2/2 + BC^2/2 - AC^2/4.
$$

Substitute $BC^2=AB^2$ and $AC^2=4AB^2$. The result is zero. Put D anywhere
apart from A, B and C and draw a line to each alternative.

![B is inside the ring for the midpoint of A and C. Both lines from D end at the same spot.](figures/alg_marks_coincide.svg)

_Figure 82: The two lines from D coincide._

**D ties B and $(A,C)$.** We can reuse that result for any other subject
comparing those alternatives.

### Substitution

<!-- keep-instructions-with-figures -->

Let's keep those two decisions. We've established that B is at the midpoint of A
and C. Now suppose we also know that B ties D and E, and A favors D over E. How
does C compare D and E?

Here's one drawing that fits our decisions. Add E as far from B as D is.

![D and E lie above the segment AC. The two segments from B to D and E have matching tick marks.](figures/alg_marks_pair.svg)

_Figure 83: B ties D and E._

Make a copy of the decisions and our question. In the copy, replace B with
$(A,C)$ everywhere, even inside other Collections. Leave the ring in place and
mark A's preference.

![Only the midpoint ring remains where B was. The segments to D and E still match. The solid line from A to D is shorter than the dashed line from A to E.](figures/alg_marks_substitute.svg)

_Figure 84: $(A,C)$ ties D and E, and A favors D._

Use Reverse Agreement with A's answer. **C favors E.**

![The solid line from C to E is shorter than the dashed line from C to D.](figures/alg_marks_reverse.svg)

_Figure 85: We can see C's preference in the same drawing._

#### Finding Substitutions

<!-- keep-instructions-with-figures -->

Start with the ties we've been given. For each one, try Coincident Marks on each
individual Entity and Collection appearing as participants in it. If we need
more candidates, include the individual Entities inside those Collections too.

When we've established that an Entity occupies the same position as a
Collection, make the replacement in our copy. Skip a replacement if it would put
the Entity inside its own definition. Discard identities such as $0=0$. Use only
questions that still meet Participation.

If we force an answer in the copy, use it. Otherwise, **go back to the original
decisions** to check which answers are possible.

For example, go back to just the two decisions from Coincident Marks. Let
$M=(A,C)$. Could D tie M and $(D,M)$? In the copy where we've replaced B with M,
try putting D at 1.

![On the ruler D is at 1, the midpoint of D and M is at 2, and M is at 3.](figures/alg_marks_apart.svg)

_Figure 86: D is twice as far from M as it is from $(D,M)$._

To get a tie we'd have to put D right at M. Move D to 3.

![D at 3 sits inside both rings, one for M and the other for the midpoint of D and M.](figures/alg_marks_together.svg)

_Figure 87: In the copy, both distances are zero._

Now put B back.

![B occupies the point at 3. A cross marks the forbidden position of D at the same point.](figures/alg_marks_collision.svg)

_Figure 88: B is already at 3. D can't go there._

If we'd forgotten about B after replacing it, we'd have allowed that tie.

### Local Triangle Inference

<!-- keep-instructions-with-figures -->

To apply Triangle Inference in a larger drawing, add a decision involving D to
the [example from Triangle Inference](#when-earlier-decisions-are-unbalanced).

- A ties B and $(A,C)$.
- B favors C over D.

Does B favor A or D?

1. Pick a decision that doesn't balance and involves just three Entities after
   cancellation. Here they're A, B and C.
2. Collect the decisions we can write using just $AB^2$, $AC^2$ and $BC^2$. Set
   aside B's answer about C and D for the moment.
3. Use Triangle Inference on the three individual Entity questions about A, B
   and C.
4. Save each forced answer. If a question has two answers left, save which
   preference we ruled out.

In our example, we ruled out B favoring C over A. Write $BA\le BC$. Draw a
circle around B through C.

![A lies inside the circle centered on B through C.](figures/alg_weak_inside.svg)

_Figure 89: A has to be inside the circle or on its edge._

Now put B's answer about C and D back in. Since $BC<BD$, put D outside the
circle.

![The segment from B to D crosses the circle and ends outside it.](figures/alg_weak_outside.svg)

_Figure 90: Even if A were on the edge, it would still be nearer to B than D
is._

$$
BA\le BC<BD.
$$

**B favors A over D.**

Do this for each triple with an unbalanced decision. When we learn something new
about a triple, we can run its calculation again. If we already have a weak
comparison such as $BA\le BC$, try its two cases separately, $BA<BC$ and
$BA=BC$. For several such comparisons, try each combination. Discard impossible
combinations and combine the answers from all the remaining ones.

Only cross off an answer if no case allows it. Other decisions outside the
triple may still rule out more answers.

### Partial Knowledge Propagation

We can record partial answers such as $BA\le BC$ in the graph and combine them
with other answers.

#### Following Weak Arrows

<!-- keep-instructions-with-figures -->

Keep the graph we used for Graph Search. This time mark each arrow as _strict_
or _weak_.

| What we know | What we draw                      |
| ------------ | --------------------------------- |
| $BA<BC$      | A strict arrow from $BA$ to $BC$. |
| $BA\le BC$   | A weak arrow from $BA$ to $BC$.   |
| $BA=BC$      | Weak arrows both ways.            |

1. Start at the first difference. Follow the arrows as before.
2. Mark each place we reach as strict if we've used even one strict arrow to get
   there. Otherwise mark it weak.
3. If we reach a weakly marked place by a strict path later, change its mark to
   strict and follow its outgoing arrows again. Never change a strict mark back
   to weak.
4. Repeat from the second difference.

A strict path settles the preference. Paths both ways settle a tie. A weak path
in only one direction rules out the opposite preference. If there's no path
either way, we've ruled out nothing by this test.

For example, suppose two applications of Local Triangle Inference give us
$BA\le BC$ and $BC\le BD$. Draw the weak arrows with dashed lines. Start at
$BA$.

![Dashed arrows lead from BA to BC and from BC to BD. Both destinations are marked weak.](figures/alg_weak_path.svg)

_Figure 91: So far, we can only mark $BC$ and $BD$ weak._

Now we learn that B favors A over E and E over C. Draw those strict arrows with
solid lines. Follow them from $BA$ through $BE$ to $BC$.

![A second route from BA to BC runs through BE along two solid arrows. BC is now marked strict.](figures/alg_weak_detour.svg)

_Figure 92: We've changed the mark on $BC$. We haven't revisited $BD$ yet._

Follow the dashed arrow out of $BC$ again.

![BD now has a strict mark, even though the arrow from BC to BD is still dashed.](figures/alg_weak_update.svg)

_Figure 93: We've established $BA<BD$. The arrow from $BC$ to $BD$ is still
weak._

#### Using Partial Knowledge in Agreement

<!-- keep-instructions-with-figures -->

Suppose $(A,D)$ ties B and C. We know A can favor B or tie, and we've ruled out
A favoring C. For each remaining answer for A, use Reverse Agreement to
determine D's answer.

| Answer to try for A | Answer required of D |
| ------------------- | -------------------- |
| A favors B.         | D favors C.          |
| A ties B and C.     | D ties B and C.      |

We drew the first case in [Reverse Agreement](#reverse-agreement). For the
second, put A on the line of ties. Keep the midpoint of A and D on that line.

![A, the midpoint of A and D, and D all lie on the line equidistant from B and C.](figures/alg_weak_agreement.svg)

_Figure 94: When A ties, D ties too._

Cross off D favoring B. We can now draw a weak arrow from $DC$ to $DB$.

In general, keep three lists of answers, one for the Collection and one for each
member.

1. Make one row for each way of picking an answer from each list.
2. Apply Agreement to the two members' answers in each row. If it gives a
   different answer from the Collection's answer in that row, discard the row.
   If the members have opposite preferences, keep the row.
3. On each list, cross off every answer that appears in no surviving row.

Whenever a list gets shorter, revisit the other comparisons that use it. If we
get down to a single answer, it's forced. If we stop with two answers on the
list, we still have to check whether both are possible.

### Collision Detection

<!-- keep-instructions-with-figures -->

Suppose we know two things.

- A ties B and $(A,C)$.
- C ties B and $(C,D)$.

Apply Local Triangle Inference twice. We get

$$
BA\le BC\le BD.
$$

We've ruled out B favoring D over A. **Can B tie A and D?**

Try the tie. We already have $BA\le BD$, so add a weak arrow back from $BD$ to
$BA$.

![A trial arrow from BD to BA completes the loop through BC.](figures/alg_weak_loop.svg)

_Figure 95: We're trying $BA=BD$._

Set every difference along the weak path equal.

![Weak arrows go both ways between BA and BC, and between BC and BD.](figures/alg_weak_equal.svg)

_Figure 96: The trial tie gives us $BA=BC=BD$._

Use Coincident Marks with these additional equalities. The first decision and
$BA=BC$ put B at $(A,C)$.

![B sits in the ring halfway between A and C.](figures/alg_weak_midpoint.svg)

_Figure 97: Under the trial tie, B is the midpoint of A and C._

Now use the second decision and $BC=BD$. They put B at $(C,D)$. Keep B and C in
place and locate D using this midpoint.

![The attempted placement puts D on top of A so that the two midpoints coincide at B.](figures/alg_weak_collision.svg)

_Figure 98: This drawing is impossible. A and D are distinct Entities._

We can do the same calculation by writing down both positions for B. In each
coordinate we have

$$
2B=A+C,\qquad 2B=C+D.
$$

Cancel C. We get $A=D$. Cross off the tie. **B favors A over D.**

Here's one drawing that keeps both original decisions.

![On a ruler B is at 0, A at 1, C at 3 and D at 9. The two midpoints are at 2 and 6.](figures/alg_weak_valid.svg)

_Figure 99: A is one unit from both B and $(A,C)$. C is three units from both B
and $(C,D)$._

For a longer path, include every difference we can reach from the start that can
also reach the finish. Test the resulting equalities for coincident marks. Write
an equation for each midpoint we find and eliminate variables by substitution.
Reject the tie if two distinct individual Entities would have to occupy the same
position, or if a known preference would have coincident alternatives.

If the test finds no collision, leave the tie for the drawing test.

## Part IV: Optimization Strategies

Once we've chosen a way to answer a question, we can decide which calculations
to repeat, which results to save and which calculations to do at the same time.

### Repeated Inference

Suppose we start with four decisions. Write $M=(A,C)$ and $N=(A,D)$.

1. E ties N and $(E,N)$.
2. E ties B and M.
3. D ties B and M.
4. B favors C over D.

Does B favor A or D?

#### Step 1. Substitute for E

<!-- keep-instructions-with-figures -->

The first decision gives $EN^2=EN^2/4$. That puts E at N. Here's one drawing
that satisfies all four decisions. We'll mark equal lengths as we go.

![E sits inside the ring for N halfway from D to A. M is halfway from A to C.](figures/alg_repeat_midpoint.svg)

_Figure 100: E is at the midpoint of A and D._

Draw the two equal distances from E to B and M. Replace E with N in the second
decision. **$(A,D)$ ties B and M.**

![Matching marks on the lines from N to B and M show the tie we were given for E.](figures/alg_repeat_replace.svg)

_Figure 101: We can read E's answer as N's answer._

#### Step 2. Find A's Answer

<!-- keep-instructions-with-figures -->

We know D's answer about B and M from decision 3. Mark that tie too.

![The lines from D to B and M carry double marks. The lines from N to B and M carry single marks.](figures/alg_repeat_given.svg)

_Figure 102: D and $(A,D)$ both tie B and M._

Use Reverse Agreement. **A ties B and M.**

![The segments from A to B and M now have matching marks.](figures/alg_repeat_reverse.svg)

_Figure 103: Now we have $AB=AM$._

#### Step 3. Apply Local Triangle Inference to ABC

<!-- keep-instructions-with-figures -->

When we started, we had no decision involving only A, B and C. Now we have one.
Set D and E aside. Put $(A,C)$ back in place of M. We're back to the question we
drew in Figure 9.

![The circle centered at A through B and M touches the boundary of the region closer to C at M.](figures/alg_repeat_triangle.svg)

_Figure 104: With just A's tie, B can be anywhere on the circle. No point on it
is closer to C than to A._

In our drawing B favors A over C. What we can carry over from the triangle to
**every** drawing is $BA\le BC$.

#### Step 4. Follow the Arrows

<!-- keep-instructions-with-figures -->

Decision 4 gives $BC<BD$. Follow the weak arrow and then the strict one.

![A dashed arrow from BA to BC and a solid arrow from BC to BD give a solid arrow from BA to BD.](figures/alg_repeat_chain.svg)

_Figure 105: Even if $BA=BC$, we still have $BA<BD$._

**B favors A over D.**

#### Updating Answers and Stopping the Calculation

Keep a list of decisions, the question we're asking and the permissible
questions about their members. Make the substitutions we can find and put the
known comparisons in the graph.

1. Apply Local Triangle Inference to the triples with unbalanced decisions.
2. Follow paths in the graph to fill in member answers. Use Agreement and
   Reverse Agreement, including partial answers.
3. Put each new comparison back in the graph. Revisit any triple or Collection
   question whose answers we can now narrow down. If we learn a new tie, we can
   also check for another substitution.
4. Stop as soon as our answer is forced. If nothing changes, finish with Hybrid
   Inference on the original problem. Skip any answer we've already ruled out.

![Checking triangles, following arrows and combining answers form a loop. A new tie sends us back to triangle ABC.](figures/alg_repeat_revisit.svg)

_Figure 106: In our example, Reverse Agreement gives us a reason to check the
triangle again._

We can also stop the repetition early. For example, if every question balances,
skip the local triangles. We can try Graph Search followed by Agreement once and
send any unresolved questions to Linear Feasibility.

#### Selecting Repeated Inference Based on Collection Ties

Our
[Adaptive strategy](inference/experiments/algorithms/selection/#how-much-should-we-use-the-rules)
uses the number of ties involving Collections to decide whether to try Repeated
Inference on an unbalanced problem. In the experiment we used a threshold of two
such ties.

We ran 48 trials of the example in Figures 100 through 106, renaming the
Entities and shuffling the decisions in each trial. With a time limit of 250
milliseconds per question, Adaptive finished all 48 trials. Hybrid Inference
alone finished two. When the rules failed to settle a question, the additional
checks could make Adaptive slower than Hybrid Inference.

### Incremental Inference

A new decision can narrow the set of possible answers to a question we've
already asked.

Keep the **complete set of possible answers** we found last time. We can use the
following procedure as long as we only add decisions and they remain consistent.

1. If the answer was forced, keep it.
2. If the new decision is a tie, solve the question again with that tie
   included.
3. If the new decision is a preference, try to draw a tie on our question with
   all the decisions in place. If we can, keep the entire old answer set.
4. If we can't draw the tie, cross it off. If we're down to one preference, keep
   it. If both preferences are still on our list, test the first one. Keep it if
   it works. Otherwise keep just the second.

#### Saving a Drawing

<!-- keep-instructions-with-figures -->

When we find a drawing that gives a tie, save it. Next time we get a preference,
check it in that drawing first. If it holds, we're done. If it fails, or the
drawing doesn't include everybody we need, look for another tying drawing.

Let's use Figure 5 as our saved drawing. Write $M=(A,C)$. A ties B and M, so B
has to be 3 units from A. B could favor A over C or tie them.

Now suppose we learn that C favors B over A. Check the distances from C in our
saved drawing.

![A is at 0, B and M are at 3, and C is at 6. The distance from C to B is 3 and the distance from C to A is 6.](figures/alg_updates_nearer.svg)

_Figure 107: The saved drawing still works. B can still favor A or tie._

Next we learn that C favors M over B. Check the same drawing again.

![The two measurements from C to M and from C to B both end at the point marked 3.](figures/alg_updates_equal.svg)

_Figure 108: B is right at M. Our drawing gives C a tie._

Can we draw B tying A and C somewhere else? Go back to the semicircle from
Figure 9. C's two preferences require $CM<CB<CA$. Keep just the part of the
semicircle where $3<CB<6$.

![The solid arc starts where CB equals 6 and ends at M, where CB equals 3. Open circles exclude both endpoints.](figures/alg_updates_arc.svg)

_Figure 109: The only tying position for B was at M. We've lost that point._

Cross off the tie. **B favors A.** Let's check the position from Figure 7.

![B is on the solid arc. B is 3 units from A and 5 from C. C is 3 units from M and 6 from A.](figures/alg_updates_triangle.svg)

_Figure 110: B favors A and both of C's preferences hold._

### Geometric Restart

Suppose we have a time limit and the drawing test is taking too long. Here's one
way to spend the time we have left.

1. Do any Linear Elimination we want to try just once.
2. Give the drawing test part of the available time. For example, out of 250
   milliseconds we might give it 40.
3. If it runs out of time, change the order in which we give the Entities
   coordinates. For example, instead of starting with A at the origin and
   placing B, C and D in that order, start with C and place D, A and B. Keep all
   the decisions and the question the same.
4. Start the drawing test again. Repeat until we have the complete answer set or
   we've used up our total time.

If the last attempt also runs out of time, report the calculation as unfinished.
A timeout never rules out an answer.

Suppose we have 250 milliseconds left for drawing. We use 40 milliseconds on
each of our first two attempts.

![The first 40 milliseconds use the order A, B, C, D. The next 40 use C, D, A, B. The remaining 170 milliseconds complete a single 250-millisecond timeline.](figures/alg_updates_restart.svg)

_Figure 111: After two attempts we have 170 milliseconds left._

### Graph Inference From a Subset of the Decisions

The [Retain strategy](inference/experiments/algorithms/selection/retain.py) uses
the graph to find forced answers even when some decisions can't be represented
by arrows.

1. Build the graph from every decision that reduces to an order or a tie between
   individual distances.
2. If the graph forces an answer, return it.
3. Otherwise, continue with **all** the decisions.

For example, the three decisions in Figure 26 give $AB<BD=CD<AC$. Add two more
decisions.

1. C ties B and D.
2. $(A,C)$ favors B over D.

The tie puts $BC$ in the same group as $CD$ and $BD$. The Collection's
preference compares two sums, $AB^2+BC^2<AD^2+CD^2$. Set it aside for the graph
search.

| Alternatives compared by A | Result from the graph                                                                         |
| -------------------------- | --------------------------------------------------------------------------------------------- |
| B and C                    | The path from $AB$ to $AC$ forces A to favor B.                                               |
| B and D                    | $AD$ is absent from the graph. All three answers remain possible using these decisions alone. |

For the second question, include the Collection's preference. Since C ties B and
D, [Reverse Agreement](#reverse-agreement) gives **A favors B over D**. We can
now add an arrow from $AB$ to $AD$.

### Choosing Between Graph Search and Transitive Closure

The cost of Graph Search depends on how many paths we need to look for and how
many arrows we follow in each search. An individual Entity question compares two
differences. [Two-Member Matching](#the-two-member-matching-algorithm) may
require a second pairing. For nested Collections, we may need to compare each
difference on one list with every difference on the other.

#### Selecting an Algorithm for a Batch of Questions

The [Batch strategy](inference/experiments/algorithms/selection/batch.py) uses
the number and form of the questions to choose between searching as needed and
computing Transitive Closure. The experimental program uses thresholds from
small graphs. For a new graph, include a memory check and measure the two costs
on a sample of the questions.

1. Count the questions we'll ask before the decisions change. If we expect three
   batches of 1,000 on the same graph, count 3,000.
2. Check for nested Collections. A single question with many terms on each side
   can require more path searches than all the individual questions in the
   batch.
3. Count the groups of equal differences. A full table takes one bit for each
   ordered pair of groups. If it would exceed the memory available during
   construction, exclude that implementation.
4. Estimate the time to prepare each remaining index and answer the entire
   batch. Include the cost of Weighted Matching with Search or Ordering and Cuts
   with Closure when we need them. Use the same index for the simpler questions.

Choose the faster method that fits in memory. When the measurements are close,
prefer Graph Search for its lower storage cost.

#### Switching to Transitive Closure as Questions Arrive

For a short sequence of questions on a small, dense graph, the
[Promote strategy](inference/experiments/algorithms/selection/promote.py) starts
with Graph Search. It switches to Transitive Closure when the first question
involving a nested Collection arrives. This saved time in tests with 48 and 72
Entities. Switching for a comparison of two simple pairs cost extra in the same
study.

For a larger graph, check the storage requirement first. Include the original
graph in the peak if we keep it while making the table. Switch only if we expect
enough savings on the remaining questions to cover the time to build the table.

We can [measure where to switch](inference/experiments/algorithms/selection/) by
giving both methods the same batches of questions, starting each with just the
decisions. Include the time to inspect the questions and prepare the graph or
table.

### Parallel Inference for Individual Entity Questions

When the decisions and questions involve only individual Entities, we can divide
the questions among processor cores. Each core can search the same graph with
its own list of places to visit, or read a shared reachability table. Give each
Entity an integer identifier and store each question as three integers
representing the subject and the two alternatives.

#### Numbering Groups in Topological Order

Group equal differences together as in Figure 30. Number the groups in reverse
order of finishing their lists. Every arrow between groups now goes from a
smaller number to a larger one.

| Group | Differences | Other groups we can reach |
| ----: | ----------- | ------------------------- |
|     1 | $AB$        | 2, 3                      |
|     2 | $BD$, $CD$  | 3                         |
|     3 | $AC$        | None                      |

For example, to determine A's preference between B and C, look up $AB$ and $AC$.
They belong to groups 1 and 3. Group 1 can reach group 3, so **A favors B**.

The numbers determine which direction to search. Two groups can have different
numbers without any path between them.

1. If either difference is absent from the graph, keep all three answers.
2. If both differences belong to the same group, return a tie.
3. Otherwise look for the larger number on the smaller number's list. If it
   occurs there, the subject favors the alternative associated with the smaller
   number. If it doesn't, keep all three answers.

#### Vector Comparisons of Group Numbers

Suppose each group number fits in 16 bits. Put up to 32 of them side by side. A
processor with a 512-bit vector instruction can compare the number we're looking
for with all 32 at once.

We can also use vector comparisons to find the group for a given pair of
Entities. For each Entity, store the identifiers of the Entities paired with it
and the corresponding group numbers. In A's list, B has group number 1 and C has
group number 3. If each Entity identifier fits in 16 bits, we can search 32
entries at a time.

On the word data, only 26 of the 27,161 groups could reach more than 32 other
groups. For each short list we used a single comparison from the AVX-512
instruction set.

#### Storing Reachability as a Bit Matrix

Use one row for each starting group and one column for each destination. Set a
bit to 1 if a path of one or more arrows leads from the starting group to the
destination. We can store just the 26 long lists this way or use a bit matrix
for the entire graph.

| Start |  1 |  2 |  3 |
| ----: | -: | -: | -: |
|     1 |  0 |  1 |  1 |
|     2 |  0 |  0 |  1 |
|     3 |  0 |  0 |  0 |

To make row 1, put a 1 in column 2 for the arrow from 1 to 2. Now copy in all
the 1s from row 2. That gives us the 1 in column 3. On a computer we can copy
hundreds of bits at a time with a bitwise OR.

We can fill in several rows at once whenever all the rows they need are
finished. Once we have the table, we can also look up several questions at once.
For each question with two different group numbers we need just one bit.

In our
[multicore experiments](inference/experiments/algorithms/selection/vector/),
short lists were quicker for large batches on the word data with the table
already built. Rows of bits were quicker on a smaller graph where many groups
had long lists.

#### Graph Search and Transitive Closure on a GPU

For Graph Search, assign one question to each GPU worker. Limit the number of
groups it can store and the number of arrows it can follow. If it reaches either
limit before completing the search, mark the question unfinished. Repeat each
unfinished search on the CPU without those limits.

For
[Transitive Closure](inference/experiments/algorithms/selection/gpu/closure/),
assign each worker a block of bits in a row. Compute all the rows whose
successors are already complete. Wait for those rows to finish before starting
the next group of rows.

Include the time to look up group numbers, transfer questions and answers, and
complete any unfinished searches. In our
[Graph Search experiment](inference/experiments/algorithms/selection/gpu/search/),
the integrated GPU answered the largest word batch faster than one CPU core with
the graph already built. Four CPU cores were faster than the GPU.

## Time and Space Requirements

For a fixed set of decisions, the total time for a batch is the time to prepare
the index plus the time to answer all the questions. Count the preparation once
for as long as we can reuse the index. For memory, count the index once and add
the temporary storage for all the questions we process at the same time.
Building the index can also require more memory than keeping it.

### Graph Search and Transitive Closure

Let $v$ be the number of distinct differences in the graph, $e$ the number of
arrows and $g$ the number of groups after combining ties. In the word data,
6,119 Entities gave us 30,206 differences and 27,161 groups.

| Method                               | Preparation and storage                                       | Work for one reachability test                                                                                    |
| ------------------------------------ | ------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------- |
| Graph Search                         | Store $v$ differences and $e$ arrows.                         | Visit up to $v$ differences and follow up to $e$ arrows. Each search may need $v$ places for its queue and marks. |
| Transitive Closure with lists        | Find and store every reachable group for each starting group. | Scan one list, or search it by halves if it's sorted.                                                             |
| Transitive Closure with a bit matrix | Allocate $g^2$ bits and combine rows along the arrows.        | After finding the two group numbers, read one bit.                                                                |

For the matrix, a processor that combines $w$ bits at a time can copy a whole
row into another with $\lceil g/w\rceil$ bitwise OR operations. Allow one such
pass for each arrow between groups, in addition to clearing the table and
setting the bits for the arrows themselves.

A graph with few arrows can still require a large table. A single chain of $g$
groups has $g-1$ arrows, but its lists contain $g(g-1)/2$ entries if we omit
each group's own number. On the word data there were only 38,568 such entries. A
full matrix still required about 92 MB. Doubling the number of groups quadruples
the size of the matrix.

### Time and Memory on the Word Data

We used the 34,691 decisions in the
[word file from Figure 10](#representing-unknown-distances). Each mixed batch of
1,000 questions included 500 individual Entity questions, 400 questions with a
pair as the subject, 50 comparisons of disjoint differences expressed as
Collection questions and 50 comparisons of Collections of four. For the
individual batch, we chose questions with two-step answers.

These are median times in milliseconds over 48 trials on one CPU core. Each
trial includes building the index once and answering all the questions. Some
original benchmarks ran concurrently on separate cores. We repeated the same
batches with our other benchmarks paused, then ran a separate serial test. Other
programs were active throughout.

| Questions per index | Original Search | Original Closure | Serial Search | Serial Closure |
| ------------------- | --------------: | ---------------: | ------------: | -------------: |
| 1,000 mixed         |           21.70 |            34.58 |         25.73 |          37.10 |
| 3,000 mixed         |           48.84 |            37.59 |         57.82 |          43.66 |
| 6,000 mixed         |           93.99 |            41.34 |        101.15 |          44.84 |
| 3,000 individual    |           19.85 |            36.77 |         20.87 |          37.81 |

**There was no reliable switching point at 3,000 mixed questions.** Under
heavier background load in the first replay, even with our other benchmarks
paused, Search took 60.50 ms and Closure took 67.51 ms. The difference in that
replay was inconclusive. Building Closure took much longer, while the time
Search spent answering the questions changed little between the replay and the
serial test.

| 3,000 mixed questions                 | Search setup (ms) | Search queries (ms) | Closure setup (ms) | Closure queries (ms) |
| ------------------------------------- | ----------------: | ------------------: | -----------------: | -------------------: |
| Original                              |              8.25 |               40.30 |              33.71 |                 3.92 |
| First replay, other benchmarks paused |             12.80 |               47.51 |              60.84 |                 6.67 |
| Serial test                           |              9.39 |               49.01 |              38.52 |                 4.37 |

We took the median of each column separately, so the times needn't add up to the
median total. In a separate run we measured Python allocations beyond the input,
in millions of bytes. The peak while answering questions includes the index and
the batch of results.

| 3,000 mixed questions | Peak during build (MB) | Index retained (MB) | Peak while answering (MB) |
| --------------------- | ---------------------: | ------------------: | ------------------------: |
| Graph Search          |                   4.82 |                4.82 |                      5.21 |
| Transitive Closure    |                  33.41 |               28.96 |                     29.28 |

This implementation of Transitive Closure stores each row as an integer that
omits leading zeros. The 92 MB matrix above allocates the full width of every
row.

In the serial test, once both indexes were built, Closure took about 1.5
microseconds per mixed question and Search took 16.3. Closure used about six
times the memory to keep its index. If the table fits in memory, choose Closure
when the time saved on the remaining questions exceeds the extra time to build
it. Measure both costs with the expected mix of questions and
[machine load](inference/experiments/algorithms/selection/#effect-of-concurrent-benchmarks).

### Other Graph Algorithms

| Algorithm            | Time and additional storage                                                                                                                                                       |
| -------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Shortest Chain       | A breadth-first search can visit the whole graph. Keep a predecessor and a decision number for each difference reached. To search from both ends, also store the incoming arrows. |
| Disjoint Differences | After cancellation, one comparison of two differences costs the same as an individual Entity comparison. Keep the expanded terms until cancellation is complete.                  |
| Two-Member Matching  | Try at most two pairings in each direction. A fixed number of reachability tests suffices, with no separate matching graph.                                                       |
| Signed Graph         | For one pair of alternatives, store two vertices per individual subject and at most four arrows per decision. Each search can visit the entire signed graph.                      |

### Collection Questions and Matching

Expanding a question involving $k$ distinct Entities can produce up to
$k(k-1)/2$ different squared distances. Store each term once with its
coefficient. A coefficient of a million then takes one integer instead of a
million entries. Deeper nesting can require more bits per integer.

Suppose cancellation leaves $l$ distinct terms on the left and $r$ on the right.

- **Weighted Matching** can require $lr$ reachability tests in each direction.
  Saving the results takes up to $lr$ links per direction and avoids repeating
  searches when we change a match. We still have to find the matches, which can
  require several searches through those links.
- **Ordering and Cuts** first uses the reachability table and sorts the terms.
  If the running totals settle the question, we only need a scan after sorting.
  Otherwise we may have to build a network with $l+r+2$ vertices and up to
  $lr+l+r$ arrows and compute a minimum cut.

### Linear and Geometric Algorithms

The following counts describe the problems we give the solver. The solver can
require additional time and memory for intermediate calculations.

| Algorithm           | Work and storage                                                                                                                                                                                                                        |
| ------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Linear Feasibility  | Store one variable per distinct squared distance and one coefficient per nonzero term in each constraint. Test two preferences. Reusing the constraints saves setup time on later questions.                                            |
| Triangle Inference  | Use three squared distances. With $m$ distinct inequalities, testing each boundary against the others can take up to $m$ scans of $m$ inequalities. We can check one boundary at a time.                                                |
| Euclidean Inference | For $n$ Entities, the construction in Part I uses $(n-1)^2$ unknown coordinates and $n(n-1)/2$ conditions keeping Entities distinct. Writing out those conditions alone can take on the order of $n^3$ terms. Test up to three answers. |
| Hybrid Inference    | Store the expanded comparisons and find the connected part of the problem. Use only the remaining Entities in the solver. Test the tie first. A possible tie lets us remove the given preferences from subsequent tests.                |

### Storage for Shortcuts and Repeated Calculations

- **Agreement and Reverse Agreement** use two known answers at a time. Indexed
  Agreement spends additional space on rows of shares, references from members
  to Collections and inferred answers. It saves repeated searches when many
  questions use the same alternatives.
- **Common Contribution Cancellation** takes time to compute and compare shares.
  Removing members before expansion can reduce both the number of terms and the
  size of the matching problem.
- **Linear Elimination** can increase the number of constraints. Eliminating a
  variable with $a$ lower bounds and $b$ upper bounds can produce $ab$ new
  inequalities. Check that count before allocating space for them.
- **Coincident Marks, Substitution and Collision Detection** use equalities to
  simplify a question or reject a proposed tie. Keep the original decisions
  available. Process one proposed substitution or tie at a time to limit
  temporary storage.
- **Local Triangle Inference, Partial Knowledge Propagation and Repeated
  Inference** can save a drawing test. They require storage for intermediate
  answers and comparisons. Recheck only the triples and questions affected by a
  new conclusion.
- **Incremental Inference** can store three bits per previous question to record
  the possible answers. Saving a tying drawing as well costs up to $n(n-1)$
  coordinate values per drawing. It can save a new solver call when the next
  decision is a preference.
- **Geometric Restart** repeats some calculations. Run the attempts in sequence
  and release each attempt's solver state before starting the next to limit peak
  memory.

### Inference With a Million Entities

A million Entity identifiers fit in about 4 MB if we use four bytes each. The
main storage costs come from the comparisons we record and the results we
precompute.

For example, with 1,000,001 Entities there are 500,000,500,000 possible
unordered pairs. Allocating four bytes for every pair would take about 2 TB.
Instead, assign a group number only to pairs that occur in the decisions. A
question can refer to a new pair without requiring us to allocate space for all
the others.

#### Sparse Graph Search

We ran two [capacity tests](inference/experiments/algorithms/selection/scale/)
on a single CPU core, limiting each process to 2 GiB of address space. Both used
the C++ Graph Search implementation and individual Entity questions. The two
graphs have very different numbers of reachable groups.

- **One chain.** One subject ranked a million alternatives through 999,999
  consecutive preferences. To compare the first and last alternatives, Graph
  Search followed the entire chain. The index fit in memory. Storing every
  reachable group in lists would have required almost 500 billion entries. For
  repeated questions on a known chain we can store the position of each group in
  the chain and compare positions directly.
- **Repeated word data.** We gave 164 copies of the word data disjoint sets of
  Entity identifiers. This gave 1,003,516 Entities and 5,689,324 decisions. The
  resulting 4,454,404 groups had 6,325,152 entries in their lists of reachable
  groups. Both Graph Search and Transitive Closure with sparse lists fit in
  memory. The copies preserve the short paths of the original graph. They don't
  model a single large connected word graph.

We asked two questions about the ends of the chain, reversing the order of the
alternatives for the second. We asked 3,000 questions in each copy of the word
data, for a total of 492,000. Each run built one graph for the entire input. The
times below are separate medians over 48 runs. The last column gives the largest
peak memory use of the whole process.

| Input and method                   | Build graph (ms) | Build lists (ms) | Answer questions (ms) | Total (ms) | Peak (MiB) |
| ---------------------------------- | ---------------: | ---------------: | --------------------: | ---------: | ---------: |
| Chain, Search                      |            58.13 |                — |                  6.34 |      64.46 |      165.1 |
| Repeated words, Search             |           727.24 |                — |                 42.63 |     769.99 |      754.0 |
| Repeated words, Closure with lists |           729.47 |            29.38 |                 38.99 |     798.03 |      754.0 |

With the lists already built, we saved about 3.6 ms per batch. Building them
took about 29 ms. **For one batch, Graph Search was faster in 46 of 48 runs.**
The two methods had nearly identical peaks, even though keeping the lists
required about 43 MB of additional data.

#### Storage Limits for Transitive Closure

A full bit matrix for the chain would require 125 GB. For the repeated word
graph it would require 2.48 TB. Both exceed the memory of our test machine
(about 65 GB) and of a single
[NVIDIA H100](https://www.nvidia.com/en-us/data-center/h100/) (80 GB for SXM or
94 GB for NVL). These are storage calculations. We didn't run the tests on an
H100.

With groups in topological order, only one direction is possible for each pair
of distinct groups. Storing only that half of the matrix reduces the chain's
table to about 62.5 GB and the word graph's to 1.24 TB. The chain's positions
take only 4 MB using four bytes per position. Use positions alone only if the
decisions establish the entire ordering.

For a graph with disconnected components, find the components by ignoring arrow
directions. Keep the directions for inference. A path can only connect groups in
the same component. We can build a table for a small, frequently queried
component and search a large component as needed. For a component with few
reachable groups per row, try sparse lists. Set a storage limit before
constructing them. If we stop building a list, use Graph Search for any lookup
the incomplete list can't settle.

#### Sparse Graphs on Vector Processors and GPUs

The short-list vector implementation tested on the original word data uses
16-bit identifiers. For the larger word graph, use 32-bit identifiers or
renumber within small components. A 512-bit instruction compares 16 of the
32-bit identifiers at once. Check array offsets separately. Even when every
group number fits in 32 bits, an offset into a large table may require 64 bits.

The [GPU search program](inference/experiments/algorithms/selection/gpu/search/)
keeps the index of Entity pairs on the CPU. On the GPU it stores the arrows, the
starting offset of each group's arrows and the largest group number reachable
from each group. Using four bytes per entry, these three arrays would take about
56 MB for the repeated word graph. The 492,000 questions and answers would add
about 6 MB. This fits easily on an H100.

Check how often the GPU would have to return a question to the CPU. Our program
stops a search after examining 48 arrows if it needs to examine another. Both
questions about the ends of the chain would have to run again on the CPU.

#### Limits for Collection Questions

Reduce the question and its decisions before allocating solver variables. When
the graph expresses all the decisions, a pair comparing two other individuals
can still use Two-Member Matching on a large sparse graph. For a larger
Collection, check the number of distinct terms after cancellation. Two lists of
100,000 terms each could require ten billion candidate links. Even four bytes
per link would take 40 GB before storing capacities or reverse links.

If a decision requires a sum of squared distances, a graph that omits it can
still establish a forced answer. To finish an unresolved question, restore every
relevant decision as in Hybrid Inference. Use the Entities connected through the
simplified comparisons to size the solver problem. Two decisions can share an
Entity even when their individual distances belong to different graph
components.

If a million Entities remain connected, even one eight-byte value for each
unknown coordinate in the Euclidean construction would require about 8 TB. A
linear solver on a balanced problem can use a sparse system, but the size of the
intermediate calculations depends on the constraints. If the remaining
calculation exceeds the available resources, report it as unfinished. The result
of an incomplete search cannot establish that all three answers are possible.

## Choosing an Algorithm

First check which decisions constrain the questions and how much space the
calculation will need. When the same specialized algorithm applies to every
question, we can select it once for the entire batch.

### Individual Entity Decisions and Questions

Start with [Graph Search](#the-graph-search-algorithm) on a large sparse graph.
For repeated questions,
[compare the cost of the indexes](#choosing-between-graph-search-and-transitive-closure)
and [check the memory required](#storage-limits-for-transitive-closure). A large
batch alone doesn't justify a full table.

On the [word data](#time-and-memory-on-the-word-data), Search was faster for
3,000 individual questions including setup. Reusing an existing table made the
individual lookups faster with Closure. Both approaches allow
[parallel queries](#parallel-inference-for-individual-entity-questions).

Use [Shortest Chain](#the-shortest-chain-algorithm) to find the fewest decisions
that force the answer.

### Decisions or Questions Involving Collections

Try [Common Contribution Cancellation](#common-contribution-cancellation) and
[Disjoint Differences](#the-disjoint-differences-algorithm). If everything
reduces to orders and ties between distances, use the same graph as before. If
only some decisions reduce that far, we can still
[keep their graph](#graph-inference-from-a-subset-of-the-decisions) and use any
answer it forces.

For a batch with both individual and Collection questions, estimate the number
of lookups after cancellation. On the word data, Search was faster for 1,000
mixed questions and Closure for 6,000. At 3,000 the result varied with the run.
Use these counts only for the tested mix and implementations.

If the same alternatives keep coming up, check who's comparing them.

- If we already know the members' answers, try [Agreement](#agreement). If we
  know the Collection's answer and one member's, try
  [Reverse Agreement](#reverse-agreement).
- If every question compares the same two individual Entities and the subjects
  are individuals or pairs disjoint from those alternatives, use the
  [Signed Graph](#the-signed-graph-algorithm).
- For nested Collections or Collection alternatives, use
  [Indexed Agreement](#indexed-agreement). Try filling in missing member answers
  from the graph in a single pass.

### Selecting a Complete Algorithm After Simplification

<!-- keep-instructions-with-figures -->

Make the lists of squared differences and set aside disconnected decisions as in
[Hybrid Inference](#the-hybrid-inference-algorithm). Check the new question and
every remaining decision for balance.

![If all questions balance, check the graph. Otherwise use Triangle Inference for three Entities or Hybrid Inference in general.](figures/alg_guide_method.svg)

_Figure 112: With three remaining Entities, we can test an unbalanced question
using [Triangle Inference](#the-triangle-inference-algorithm)._

If everything balances, check whether each decision reduces to an order or a tie
between two individual distances. If any decision still compares sums of squared
distances, use [Linear Feasibility](#the-linear-feasibility-algorithm). On
[small random balanced problems](inference/experiments/algorithms/selection/#how-much-should-we-use-the-rules),
going directly to Linear Feasibility took 2.62 ms per batch. Trying to infer
answers with the rules first took 3.16 ms including the solver.

![For balanced problems use Linear Feasibility if the graph leaves out any decision. Otherwise choose a graph algorithm by the form of the new question.](figures/alg_guide_graph.svg)

_Figure 113: Once the graph expresses every decision, look at the new question._

- For two individual distances use [Graph Search](#the-graph-search-algorithm)
  or [Transitive Closure](#the-transitive-closure-algorithm).
- If a pair compares two other individual Entities,
  [Two-Member Matching](#the-two-member-matching-algorithm) suffices.
- For any other balanced question, use
  [Weighted Matching](#the-weighted-matching-algorithm) with Graph Search or
  [Ordering and Cuts](#the-ordering-and-cuts-algorithm) if we have a
  reachability table. In either case check the size of the matching problem
  after cancellation.

### Inference for Unbalanced Problems

- If equalities might put two participants in the same place, try
  [Coincident Marks](#coincident-marks) and [Substitution](#substitution).
- If unbalanced decisions involve overlapping triples, try
  [Local Triangle Inference](#local-triangle-inference) and
  [Partial Knowledge Propagation](#partial-knowledge-propagation). If a weak
  path leaves a tie to check, try [Collision Detection](#collision-detection).
- If a step gives us information we can use in an earlier step, try
  [Repeated Inference](#repeated-inference). For a batch, share the new answers
  across questions.
- Otherwise use [Hybrid Inference](#the-hybrid-inference-algorithm). If
  successive decisions relate distances by different factors, try
  [Linear Elimination](#linear-elimination) first.
- For a drawing test that's taking too long, use
  [Geometric Restart](#geometric-restart).

### Updating an Answer After a New Decision

When we want to ask an old question again, use
[Incremental Inference](#incremental-inference). If the new decision is a
preference, we may only have to check it in a drawing we saved for a tie.

## Further Reading

The [timing experiments](inference/experiments/algorithms/) compare individual
algorithms. The
[combination experiments](inference/experiments/algorithms/combinations/) test
which shortcuts work well together. The
[study of repeated inference](inference/experiments/algorithms/propagation/)
looks at when to repeat the rules, when to stop and what to do when a drawing
test takes too long. The
[algorithm selection experiments](inference/experiments/algorithms/selection/)
include the cost of choosing a method. They also compare implementations on
multiple CPU cores and an integrated graphics processor. The
[mathematical notes](inference/algorithms/) explain why the algorithms work.
