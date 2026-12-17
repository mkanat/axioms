# Arithmetic Tensor Geometry from Similarity

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

_December 17, 2026_

## Abstract

Two points a unit apart share one bit. We measure how far the bit is shared by a
quantity called its **geometric price**. Adding a third reader at the midpoint
leaves the price at one unit. Adding it at the third corner of a unit
equilateral triangle raises the price to one and a half units.

We derive this measurement using one question asked of every point. Which of two
Collections do you favor? Give each resulting division a weight so that the
total weight separating any two points equals their distance. In a plane such
weights exist and are unique. The weight separating any group of readers is half
the perimeter of its convex hull. We give finite instructions for approximating
the answer without first deciding which readers are on the hull.

This explains the price of shared indices in arithmetic tensor geometry. We
prove a lower bound for copying them even with a small numerical error and a
large divisible error together. We then show where the argument fails for sums
and work out a comparison over all primes for one shared index.

## 1. What is being shared?

Write down the possible answers of three readers, A, B and C. Give an allowed
row a 1 and every other row a 0. If all three are to read the same bit, the only
rows with a 1 are

$$
(0,0,0),\qquad (1,1,1).
$$

If A reads 0, B and C must read 00. If A reads 1, they must read 11. Now fix C's
answer at 0 and let just A and B share the bit. A still distinguishes two
possibilities for the other readers, 00 and 10. But C's answer tells us nothing
about A and B.

Suppose we count this difference only when a straight line can separate C from
both A and B. Where can we put C so it makes no difference? Exactly on the
segment between them. Why should a straight line have anything to do with
copying a bit?

We will use two choices about measurement.

1. Count the divisions made by offering the same two alternatives to everyone.
   Weight them so that one bit shared by two readers costs their distance.
2. At each division measure an array by the logarithm of the rank of the matrix
   obtained by putting the readers on one side in charge of the rows and the
   others in charge of the columns.

Why call this a price? In §5 we consider wires that each share one bit between
two points. When each point operates only on its own inputs, the total wire
length must be at least the geometric price of the result. The work done at each
point is a separate expense.

The motivating preprint is OpenAI's
[Arithmetic tensor geometry, §§1–2](https://github.com/openai/math/blob/main/preprints/Arithmetic-tensor-geometry-December-11-2026/paper.pdf).
It obtains the planar measurement by averaging projections. We give a finite
geometric proof and show how to approximate the measurement by permissible
Similarity questions.

_Construction and proof._ The Observer in §§4 and 5.2 can ask for further
answers from a fixed complete system. Each request finishes. The proofs use
ordinary mathematics, including real numbers, to reason about all possible
answers together. The drawings in the proofs are never inputs to the Observer.

### 1.1 Reasoning about a shared bit intuitively

<!-- keep-instructions-with-figures -->

Lay three coins on a sheet of paper, all tails up. Put a penny on the left and a
dime on the right, about a handspan apart. Put a nickel exactly halfway between
them.

![The penny, nickel and dime are in a straight row, all tails up.](figures/coins_start.svg)

_Figure 1: The starting positions. T means tails._

**Will the penny land heads or tails?** Toss just the penny. Suppose it lands
heads. Put it back where it was, heads up. The ring shows which coin changed.

![The penny now shows H. The nickel and dime still show T.](figures/one_toss.svg)

_Figure 2: One toss. H means heads._

Turn the dime over to match the penny. Leave the nickel alone. Let's call the
distance from the center of the penny to the center of the dime one unit.

![The penny and dime show heads one unit apart. The nickel in the middle still shows tails.](figures/coins_dime.svg)

_Figure 3: You've turned one coin to match the penny. The two heads span one
unit._

Now turn the nickel to match the penny, too. Did you have to toss the penny
again?

![The nickel is now heads up too. The three heads still span one unit.](figures/coins_nickel.svg)

_Figure 4: You've turned two coins to match the penny. The three heads still
span one unit._

Cover the penny. Can you still tell how it landed? Yes. The dime shows heads,
and so does the nickel. If the penny had landed tails, we'd have left both other
coins tails up.

The toss gave us one bit of information, heads or tails. We can read that same
bit from any of the three coins. That's **one shared bit**.

**Did you do more work to include the nickel?** Yes. You turned it over.

**Did the bit have to reach any farther along the row?** Look at the line under
the coins in Figures 3 and 4. It already reached from the penny to the dime. To
include the nickel, you didn't have to extend it at either end.

On a straight row, the **geometric price** of sharing one bit is the length from
the first place you can read it to the last. So we have one extra turn of a coin
and zero extra length. The price measures the arrangement of the copies. It
doesn't count the steps you took to make them.

How can we measure the same thing when the coins aren't in a row? Let's first
see what makes the middle coin special.

**Which coins agree?** All three agree about heads. Let's give them a different
question. Start by drawing a plus between the penny and the nickel, close to the
nickel.

![A plus is between the penny and nickel, close to the nickel. The three coins still show heads.](figures/coins_plus.svg)

_Figure 5: The plus is nearer the nickel than the penny._

In the same gap, draw a cross close to the penny. Ask each coin, “Is your center
closer to the plus or to the cross?” Try answering for the dime first.

![A cross near the penny and a plus near the nickel are in the left gap. The dime is far to their right.](figures/coins_marks.svg)

_Figure 6: Each coin now has two marks to choose from._

The dime is a long way from both marks. But the plus is closer. Imagine folding
the paper so the plus lands on the cross. Draw the crease. Each coin favors the
mark on its own side.

![A vertical crease separates the penny and cross from the nickel, plus and dime.](figures/coins_penny_alone.svg)

_Figure 7: The penny is alone. The nickel and dime agree._

Try again in the other gap. Erase the first drawing. Put the plus near the
nickel and the cross near the dime. Which coin will be alone this time?

![The plus is just to the right of the nickel and the cross is just to the left of the dime.](figures/coins_marks_right.svg)

_Figure 8: The marks have moved to the other gap._

Draw the crease halfway between the marks.

![A vertical crease separates the dime and cross from the penny, plus and nickel.](figures/coin_folds.svg)

_Figure 9: The dime is alone. The penny and nickel agree._

**Can you put the nickel alone?** Erase the marks. Which gap would the crease
have to pass through?

![The three coins are still in a straight row. The gaps on both sides of the nickel are marked.](figures/coins_two_gaps.svg)

_Figure 10: To put the nickel alone, one crease would have to cross both gaps._

A straight crease can't cross the same row twice. Whenever the nickel disagrees
with one end, the ends already disagree.

Here's how we measure that length using creases. Give each gap the distance
between the centers of its neighboring coins. Each gap is half a unit. Count a
gap once if coins on both sides need the result of the toss, however many
different creases you could draw through that gap.

Look back at the two creases. Both separate the penny from the dime. Including
the nickel adds no new division. That's why the geometric price stays at one
unit.

**Can we change that?** Slide the nickel straight toward you, keeping it equally
far from the penny and dime.

![The nickel has slid straight down from its original position, leaving the two ends fixed.](figures/nickel_moves.svg)

_Figure 11: Only the nickel has moved._

Put a plus where the center of the nickel used to be.

![A plus marks the old center on the line between penny and dime. The nickel is below it.](figures/coins_old_center.svg)

_Figure 12: The plus is halfway between the ends._

Now put the cross halfway from the plus to the center of the nickel. Which mark
does the nickel favor? What about the penny and dime?

![A cross lies halfway down the path from the old center to the new center of the nickel.](figures/coins_halfway.svg)

_Figure 13: The cross is halfway between the plus and the nickel._

Draw the crease halfway between these marks. This time it runs across the page.

![A horizontal crease leaves the penny and dime together above it and the nickel alone below it.](figures/coins_nickel_alone.svg)

_Figure 14: The ends favor the plus. Only the nickel favors the cross._

We found a division the penny and dime didn't have to pay for. And we made both
marks just by taking midpoints. The plus represents the Collection of the penny
and dime. The cross represents the Collection of that Collection and the nickel.

We can still count each way of dividing the coins once, even though there's no
longer a row of gaps to measure. To find out how much each division counts,
we'll use one rule. For any two coins, the divisions separating them must add up
to the distance between them.

**What is the new division worth?** Clear the marks. Slide the nickel farther
until it's one unit from each end.

![The centers form an equilateral triangle. The penny is at top left, the dime at top right and the nickel at the bottom.](figures/coins_equal.svg)

_Figure 15: Every pair is now one unit apart._

Suppose only the penny and dime need the result. Which divisions do they pay
for? Try isolating the penny. Put the plus halfway between the other two coins
and the cross halfway from there to the penny. Draw the crease.

![A sloping crease puts the penny alone. The dime and nickel are on the other side.](figures/coins_price_penny.svg)

_Figure 16: The first division separates the penny from the dime._

Now use the same trick to isolate the dime. Does this crease still separate the
penny from the dime?

![The crease now isolates the dime. The penny and nickel are together on the other side.](figures/coins_price_dime.svg)

_Figure 17: The second division also separates the penny from the dime._

Yes. These are the only two ways to put the penny and dime on opposite sides.
They're mirror images, so they split the price of one unit equally. Each counts
for half a unit.

Finally, isolate the nickel. Does this division cost the penny and dime
anything?

![A horizontal crease separates the nickel from both the penny and the dime. The two ends are on the same side.](figures/coin_prices.svg)

_Figure 18: The penny and dime are on the same side of the crease._

No. But as soon as the nickel also has to show the result of the toss, this
division counts too. Turn the paper a third of a turn and each corner takes the
place of another. So the third division is worth the same half unit.

The geometric price for all three is **one and a half units**. Notice that we
raised the price just by sliding the nickel. We didn't even turn it over.

**What if we keep score?** Slide the nickel back into the row. Write down what
happened, one letter for each coin from left to right.

![The three heads give a single record, HHH.](figures/coins_record_heads.svg)

_Figure 19: One toss makes one entry on the score sheet._

Toss the penny again. This time it comes up tails. Turn the other coins to match
and write down the result.

![All three coins show tails, giving one TTT entry.](figures/coins_record_tails.svg)

_Figure 20: The second entry is TTT._

Suppose the next eleven tosses also come up tails. Here's the whole score sheet,
with matching entries together.

![One HHH record and twelve TTT records appear on the score sheet.](figures/coin_tallies.svg)

_Figure 21: Thirteen tosses gave two different kinds of entry._

Cross out matching entries in pairs. What can you still see?

![Six pairs of TTT are crossed out. The single HHH is left.](figures/coins_pairs.svg)

_Figure 22: Only HHH survives._

Go back to the original sheet. This time cross out matching entries in groups of
five.

![Two groups of five TTT entries are crossed out. The single HHH and two TTT entries remain.](figures/coins_fives.svg)

_Figure 23: Both kinds of entry survive._

The coins are in exactly the same places. The counts on the original sheet are
the same too. But if you see only what's left after removing pairs, you can't
tell that tails ever came up. After removing groups of five, you can.

Counting what's left after removing pairs is arithmetic modulo 2. In §8 we'll
ask a finer question. How many times can we halve twelve before we get an odd
number?

## 2. Which divisions can we make?

Take a finite set $S$ of at least three existing individuals with a complete
lawful system of answers. By the
[representation and uniqueness theorems, T1 and T3](../space/formalized.md#10-representation-theorem-paper-35)
of [Space From Reason Alone](../space/space_from_reason_alone.md), we may reason
with a drawing. Write $p_i$ for the point representing $i$. The drawing
represents a Collection by the midpoint of its two members and answers a
question by favoring the nearer mark. All distances $d(i,j)$ are determined once
we choose one pair as the unit.

We assume the drawing has dimension at most two. This is a condition on the
answers. The space axioms allow higher dimensions. A finite record might leave
even the dimension undetermined.

A **cut** is a division of $S$ into two nonempty sides, with no priority given
to either side. Offer the same two Collections $X,Y$ to each individual as
alternatives. Keep the division by preference if everyone gives a strict answer
and both alternatives are favored somewhere. Call it a **Similarity cut**. Count
the cut once however many offers give it.

**Lemma 1.** The Similarity cuts are exactly the cuts made by straight lines
missing all the points.

**Proof.** In the drawing the difference

$$
\|p_i-p_X\|^2-\|p_i-p_Y\|^2
=2\langle p_i,p_Y-p_X\rangle+\|p_X\|^2-\|p_Y\|^2
$$

is affine in $p_i$. Both signs occur, so its zero set in the plane is a line.

Conversely, suppose a line strictly separates the two sides. Work in the affine
span of the drawing. For a collinear drawing the separator in this span is a
single point. The separator meets the relative interior of the convex hull.
Indeed, move a point from each side slightly toward an interior point of the
hull, staying on its own side. The segment joining the two resulting interior
points crosses the separator.

At the crossing, move a short equal distance in the two normal directions within
the span. The resulting marks are still in the hull and their bisector gives
just the desired answers. Because there are finitely many strict comparisons,
sufficiently close replacements of both marks give the same answers.

We can make those replacements with Collections. Express each mark as a convex
combination of the points. Approximate its coefficients by positive multiples of
$2^{-k}$ summing to one, first mixing in a little of the uniform distribution if
necessary. Fill $2^k$ leaf positions with these multiplicities and combine
halves. Whenever two halves name the same participant, keep it. This is the
[list construction of §13](../space/formalized.md#13-proof-of-the-list-description-and-the-domain-test).
Both alternatives have **full support**, meaning that every individual
contributes to each of them. Their marks differ. For each individual we can
select two other distinct labels, one to represent each alternative. All
questions therefore pass Participation. $\square$

The exact marks on the normal occurred only in the proof. No new individual was
required. The reverse argument works in every dimension with a hyperplane in
place of a line.

## 3. How much should each division count?

Give cut $C$ weight $a_C\ge 0$. Say it **splits** $I\subseteq S$ if $I$ meets
both sides. Require, for every pair,

$$
\sum_{C\text{ splits }\{i,j\}} a_C=d(i,j).
$$

Only Similarity cuts may have positive weight. Write $W(I)$ for the total weight
splitting $I$.

We could ask less about pairs. Suppose we want one rule for all planar drawings,
with the total for a pair depending only on its length in the chosen unit, say
$f(t)$, and $f(1)=1$. Take three points in order on a line with successive gaps
$x,y>0$. A cut separating the ends separates exactly one successive pair. A cut
leaving the ends together cannot separate either pair, by Lemma 1. Hence

$$
f(x+y)=f(x)+f(y).
$$

All these drawings are possible by the converse of T1, adding the unit endpoints
if needed. Nonnegativity makes $f$ nondecreasing. Subdivision gives $f(t)=t$ on
positive rationals and squeezing between rationals gives it for every positive
length. Thus the requirement on pairs already follows from measuring congruent
segments alike across drawings and fixing a unit.

**Theorem 2.** There is exactly one such weighting. For every nonempty $I$,

$$
W(I)=\tfrac12\operatorname{perimeter}(\operatorname{conv}\{p_i:i\in I\}).
$$

Count a segment twice around its boundary and give a point perimeter zero.

### 3.1 Why the answer is forced

Suppose the weights exist. Walk around the boundary of the convex hull of $I$. A
line missing the points and splitting $I$ cuts the boundary twice. It enters the
polygon and leaves it. Every other line missing the points crosses no boundary
edge. For a segment walk out and back. Thus adding the distances of consecutive
corners counts the weight of each splitting cut exactly twice.

This also determines the individual weights. For a nonempty proper subset $B$ of
$S$, the cuts missed by $S\setminus B$ have exactly one side contained in $B$.
Consequently

$$
W(S)-W(S\setminus B)
=\sum_{\varnothing\ne A\subseteq B} a_{A\mid S\setminus A},
$$

where absent cuts have weight zero. Start with singletons and subtract the terms
already found for smaller sets. This determines every weight.

In particular a planar continuation preserving the old answers preserves the old
weights in the following sense. Restrict each new cut to the old points, discard
trivial divisions and add weights for identical restrictions. On at least three
old points Lemma 1 makes these Similarity cuts again, and the old pair distances
are unchanged in the old unit. Uniqueness gives the claim.

### 3.2 Why the requirements on pairs are compatible

Here is a finite construction in the drawing. On a unit circle mark both unit
directions parallel to every segment between points. List the distinct marks
$u_1,\ldots,u_m$ in circular order and return to $u_{m+1}=u_1$. For each step
$v=u_{k+1}-u_k$ sort the numbers

$$
t_i=\langle v,p_i\rangle.
$$

For each gap between successive distinct numbers give a quarter of its length to
the cut at the middle of the gap. These are all Similarity cuts by Lemma 1. Add
contributions whenever a cut recurs.

For any pair with $z=p_i-p_j$, the gaps separating it in this step total
$|\langle v,z\rangle|$. Around the circle the numbers $\langle u_k,z\rangle$
include both $-\|z\|$ and $\|z\|$ by the choice of marks. They increase along
one arc between these extremes and decrease along the other. Thus

$$
\sum_{k=1}^m |\langle u_{k+1}-u_k,z\rangle|=4\|z\|.
$$

The quarter gives exactly the required distance, for all pairs at once. This
proves existence and finishes the theorem. $\square$

### 3.3 A square and a tetrahedron

![The square admits a cut isolating A and a cut separating its two columns. Its diagonals meet, so the two opposite pairs cannot be separated.](figures/similarity_cuts.svg)

_Figure 24: The first two offers divide a square. The last proposed division
would give the midpoint of the two diagonals opposite strict preferences._

Take the unit square in cyclic order $A,B,C,D$ with $A=(0,0)$ and $C=(1,1)$. In
the first drawing offer marks $(1/8,1/8)$ and $(3/8,3/8)$. Their bisector is
$x+y=1/2$. In the second offer $(1/4,1/2)$ and $(3/4,1/2)$. All are available
with full support. For instance, for $(x,y)$ give A, B, C and D shares
$(1-x)(1-y),x(1-y),xy,(1-x)y$ respectively.

The impossible offer illustrates
[Agreement](../space/space_from_reason_alone.md#29-agreement). By Lemma 1 we
could use full alternatives if the division were possible. If A and C both favor
$X$, their Collection must favor $X$. If B and D both favor $Y$, their
Collection must favor $Y$. Both questions are permissible with full
alternatives. Although these Collections have different members, they have the
same mark, so their answers must agree.

The four cuts isolating a corner have a common weight $a$ by uniqueness and
symmetry. The two cuts separating opposite edges have a common weight $b$. A
side and a diagonal give

$$
2a+b=1,\qquad 2a+2b=\sqrt2.
$$

So $b=\sqrt2-1$, $a=1-1/\sqrt2$ and the total is $4a+2b=2$. A reader at the
center would add nothing to this total.

Now use the four vertices of a regular unit tetrahedron. Every cut is possible.
An affine function can take any prescribed signs at the four affinely
independent vertices. Give each singleton cut weight $1/2$, or instead give each
of the three two-against-two cuts weight $1/2$. Each pair is separated twice in
either scheme. The totals are 2 and $3/2$. Even a mixture giving positive weight
to every cut leaves a choice. The planar restriction did real work. A
higher-dimensional rule such as averaging projections needs more than our
requirement on pairs.

## 4. How can we get an answer without seeing the drawing?

**Proposition 3.** Given access to the complete answers and the promise of
planarity, the Observer can approximate all $W(I)$ to any prescribed positive
rational error in finitely many steps. The answers used suffice for the same
accuracy in every planar completion agreeing with them.

First we can compare a distance with a positive rational $m/n$ times the unit
$UV$. Start at any full dyadic list $P$. Compare the two alternatives

$$
P+s n(e_i-e_j),\qquad P+s m(e_U-e_V)
$$

at $P$, where $e_i$ puts all its share at $i$. Repeatedly halve $s$ from one
until all shares are positive. Identical alternatives mean equality and require
no question. Otherwise the comparison is permissible and compares exactly
$nd(i,j)$ with $m d(U,V)$, as in
[the proof of T3](../space/formalized.md#28-proof-of-symmetry-comparison-and-uniqueness-t3).
Here and below use the [arithmetic of Collections](mathematics_from_creation.md)
for the finite counts and fractions.

Choose a positive rational $\eta$. Enumerate pairs of distinct full dyadic
lists, ask everyone and retain the cuts obtained. At the same time try
nonnegative rational weights on finite lists of the cuts already witnessed.
Increase the bounds on description depths, numerators and denominators together.
Accept a trial as soon as every pair total differs from its distance in units of
$UV$ by less than $\eta$. The preceding comparisons test both bounds, using
positivity for a nonpositive lower endpoint.

The search terminates. Theorem 2 supplies finitely many real weights, Lemma 1
supplies finite witnesses for their cuts and sufficiently close rational weights
pass all the strict tests. There is no need to recognize the moment when every
possible cut has been found.

Return the trial total for each $I$. In any compatible planar drawing, walk
around its hull as in §3.1. The trial total is half the sum of the trial pair
totals along that walk. There are at most $|I|$ edges, so the error is at most
$|I|\eta/2$. Choose $\eta$ accordingly. The walk belongs to the proof alone.
Even if different completions have different corners, the same calculation
works. $\square$

## 5. From answers to tensors

A **placed tensor** here is a finite array of numbers. Assign each index to a
point. A point holding several indices can treat the tuple as one index. An
empty tuple has just one value. We use real or complex numbers for the following
rank arguments.

A **restriction** applies a linear map at each point. The map can combine all
the indices there. For instance, a point holding two bits can test equality by
sending $e_i\otimes e_j$ to 1 if $i=j$ and to 0 otherwise, where $e_i$ is a
coordinate vector. At separate points two maps to scalars would give a table
$a_i b_j$ of rank at most one. The equality table has rank two. The assignment
to points tells us which joint operations are available.

For a cut $C$, flatten the array $T$ into a matrix $M_C(T)$ as in §1. Write
$r_C(T)$ for its rank, the dimension of the span of its rows.

Why rank? Allow all readers on each side to work jointly for a moment. If the
sides start with one common index of size $k$, its equality table is the
identity $I_k$. Applying one map per side gives $U I_k V^{\mathsf T}$, of rank
at most $k$. Conversely, select $r$ independent columns spanning a matrix of
rank $r$ and use them as $U$. Put the coordinates of every column in that basis
into $V^{\mathsf T}$. This produces the matrix with $k=r$. Rank is exactly the
smallest size of a shared index sufficient under this extra permission. Keeping
the original points separate can only make the task harder.

For nonzero arrays put

$$
F(T)=\sum_C a_C\log_2 r_C(T).
$$

A restriction multiplies the matrix on the left and right by the maps grouped on
the respective sides, with one side transposed. It cannot increase rank. For
independent arrays take their **tensor product**, pairing the indices at each
point and multiplying corresponding entries from the two arrays. On a cut this
gives a Kronecker product up to reordering. Its rank is the product of the
ranks, as one sees by reducing each matrix to an identity block and zeros. Thus
$F$ cannot increase under restrictions with nonzero output and adds on products.

Why logarithms? If the charge depends only on positive integer rank, is
nondecreasing, adds on multiplying ranks and charges one for rank two, it must
be $\log_2 r$. Trap $r^n$ between $2^k$ and $2^{k+1}$, apply the charge and
divide by $n$. The resulting interval of length $1/n$ contains both answers for
every $n$.

### 5.1 Who has to agree with whom?

For a nonempty set $I$ of readers put

$$
D_I(d)=\sum_{j=1}^d\bigotimes_{i\in I}e_j.
$$

Use one-dimensional factors elsewhere. This is the table allowing precisely the
rows in which all readers in $I$ agree. A **wire** is the case of two readers. A
cut splitting $I$ sees an identity matrix of order $d$ after zero rows and
columns are discarded. A cut leaving $I$ together sees rank one. It follows that
a product of independent shared indices has value

$$
Y=\bigotimes_\nu D_{I_\nu}(d_\nu),\qquad
F(Y)=\sum_\nu W(I_\nu)\log_2 d_\nu=:w(Y).
$$

This is the price in the preprint. In particular a wire of size $d$ between $i$
and $j$ contributes $d(i,j)\log_2 d$. We call the sum of these contributions the
**weighted wire length** of a product of wires.

For one bit, adding C to A and B costs

$$
W(\{A,B,C\})-d(A,B)
=\frac{d(A,C)+d(C,B)-d(A,B)}{2}.
$$

Each cut already separating A from B was paid for. The difference counts exactly
the cuts isolating C in the triple. This gives the two answers in the abstract.
On a unit equilateral triangle a product of wires restricted to $n$ independent
bits shared by all three readers must cost at least $3n/2$. Two binary wires
from A to B and C suffice for one bit. At A keep the two indices only when equal
and output their common value, sending the other basis vectors to zero. The
lower bound alone does not decide the best rate for many bits.

### 5.2 What more can the Observer measure?

For any nonzero array given by rational entries, even one with no such product
description, $F$ can be approximated by finite requests. Compute each rank by
rational elimination. Approximate each weight by the subtraction in §3.1 from
the answers of §4, using all abstract cuts, including those of weight zero. This
involves finitely many additions and subtractions with known integer
coefficients. For $\log_2 r$, count the doublings needed to bracket $r^n$ as
above. Refine all the rational intervals until the interval for the sum has the
requested width. This terminates by convergence of each of finitely many terms.
It never requires deciding whether a weight is zero.

## 6. Why does arithmetic enter?

Suppose an integer differs from 1 by a multiple of $2^q$ with $q\ge1$. It cannot
be zero. Suppose instead that it differs by less than 1 in absolute value. Again
it cannot be zero. Even adding the two kinds of error together cannot turn 1
into 0, since every odd integer has absolute value at least 1.

For a matrix we want many independent rows to survive together. A small error
can be concentrated on a few rows and the divisible error can have enormous
entries everywhere. Here is the argument of
[OpenAI, Arithmetic tensor geometry, Theorem 2.1](https://github.com/openai/math/blob/main/preprints/Arithmetic-tensor-geometry-December-11-2026/paper.pdf#nameddest=theorem.2.1)
in a form that gives a direct bound on the price.

Let $Y$ be the product in §5.1. Suppose

$$
Y=Z+G+E,\qquad
2^b Z,\ 2^{-q}G\ \text{have integer entries},\qquad
\|E\|_F\le\epsilon\|Y\|_F.
$$

Here $b\ge0$ and $q\ge1$ are integers, $0\le\epsilon<1$, and the Frobenius norm
$\|T\|_F$ is the square root of the sum of squared absolute entries. The $b$
bits allow fractions in the proposed answer $Z$. Define

$$
c=(1-\epsilon^2)
\frac{q-\log_2(1+\epsilon/\sqrt{1-\epsilon^2})}{q+b}.
$$

**Proposition 4.** For $c>0$, if a single product of wires of total weighted
length $L$ gives $Z$ by restriction, then

$$
L\ \ge\ F(Z)\ \ge\ w(Y)-W(S)\log_2(1/c).
$$

**Proof.** Fix a cut. Let $r$ be the product of the dimensions of the indices
crossing it, so $r=r_C(Y)$. Fix all the index values internal to either side.
Among rows and columns with agreement on each side, the remaining test matches
the tuples of crossing values. It gives a block $I_r$. Varying the internal
values gives disjoint blocks containing all the ones of $Y$, each block
contributing $r$ to the squared norm. Some block therefore has error $E_0$ with
$\|E_0\|_F^2\le\epsilon^2r$.

On that block put $B=I_r-E_0=Z_0+G_0$ and let $s$ be its rank. Every vector
killed by $B$ is fixed by $E_0$. Extend an orthonormal basis of the kernel to
one of the whole space. Summing squared lengths of its images under $E_0$ shows
$r-s\le\epsilon^2 r$.

Take a nonzero determinant $D$ of order $s$ in $B$. Write $R=r_C(Z)$. Expand the
determinant by choosing each row from $Z_0$ or $G_0$. More than $R$ rows from
$Z_0$ force a dependence. With $j\le R$ such rows, the term is an integer
multiple of $2^{q(s-j)-bj}$. Hence the nonzero sum satisfies

$$
2^{qs-(q+b)R}\le |D|.
$$

The same square submatrix has Frobenius norm at most $\sqrt s+\epsilon\sqrt r$.
The determinant is at most the product of the row lengths, since projecting each
row perpendicular to the preceding rows can only shorten it. Their geometric
mean is at most their root mean square. Thus

$$
|D|\le(1+\epsilon\sqrt{r/s})^s.
$$

Taking logarithms and using $s\ge(1-\epsilon^2)r$ gives

$$
R\ge\frac{s}{q+b}\bigl(q-\log_2(1+\epsilon\sqrt{r/s})\bigr)\ge cr.
$$

In particular $Z$ is nonzero. Multiply the logarithmic rank bound on each cut by
its weight and add. Every cut splits $S$, so the total penalty is
$W(S)\log_2(1/c)$. Monotonicity under restriction gives the first inequality.
$\square$

For example, take $b=0$, $q=1$ and $E=0$. Then $c=1$. Arbitrarily large even
corrections to the entries cannot buy any reduction in weighted wire length.
More generally, for $Y^{\otimes n}$, fixed $c>0$ costs at most a constant in
this lower bound, however large $n$ becomes.

The fractions and powers of two here concern coefficients in a specified basis.
The halves in Collection descriptions came from Equal Contribution. These are
separate uses of arithmetic. In the determinant argument we could replace 2 in
both entry conditions by any integer $h\ge2$ and take logarithms base $h$ in the
definition of $c$. The wire price could still be in bits.

## 7. Why one product matters

Return to the unit equilateral triangle. Suppose we have two alternatives, a
size-$d$ wire AB and a size-$d$ wire BC. In each alternative the remaining point
has a fixed vector. Put the alternatives in disjoint blocks at every point,
including that remaining point. This is the **direct sum**. Every point can now
read which alternative occurred.

Each cut has weight $1/2$. On the cut isolating A the two ranks were $d$ and 1.
At B they were $d$ and $d$. At C they were 1 and $d$. Matrix ranks add on
disjoint blocks. The value of the direct sum is therefore

$$
F(D_{AB}(d)\oplus D_{BC}(d))
=\log_2(d+1)+\tfrac12\log_2(2d).
$$

Each alternative cost $\log_2 d$. The excess grows without bound. Taking the
more expensive alternative separately at each cut can select a different wire
each time.

This is a problem for arithmetic. For instance, a field trace adds the images of
a number under all embeddings of a number field into the complex numbers. Apply
it entry by entry after multiplying by a suitable field element. In the
[trace argument of §1.3](https://github.com/openai/math/blob/main/preprints/Arithmetic-tensor-geometry-December-11-2026/paper.pdf)
one tries to make the trace divisible, keep a desired contribution $Y$ and
approximate other contributions by terms whose tensor prices are low. If the
trace is $G=Y+A+R$ with $R$ small, then $Y=(-A)+G-R$. Replacing $-A$ by a nearby
dyadic sum gives the equation of §6. It matters that $A$ can be a **sum** even
when the target is a product.

### 7.1 The additional law

A geometric spectral functional $H$ in the planar theory agrees with $w$ on
products of shared indices, adds on products and cannot increase under
restriction. It also obeys, for disjoint blocks at all of $S$ and $W=W(S)>0$,

$$
2^{H(T_1\oplus\cdots\oplus T_m)/W}
=\sum_{k=1}^m 2^{H(T_k)/W}.
$$

For the triangle this gives $\log_2 d+3/2$ for the two alternatives together.
Subtracting this from the cut calculation gives $\log_2((d+1)/(2\sqrt d))$,
positive for $d>1$.

An ordinary sum in common spaces is a restriction of the direct sum. At each
point map every block into its intended coordinates. Consequently for a nonzero
sum of nonzero tensors,

$$
H\left(\sum_k T_k\right)\le \max_k H(T_k)+W\log_2 m.
$$

The existence of compatible functionals and their shared-index values are
substantial results of
[Euclidean geometry in the asymptotic spectrum of tensors, Theorems 1.1 and 5.3](https://github.com/openai/math/blob/main/preprints/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026/paper.pdf).
The direct sum law alone gives no control of the two errors.
[Arithmetic tensor geometry, Theorem 1.1 and Corollary 1.2](https://github.com/openai/math/blob/main/preprints/Arithmetic-tensor-geometry-December-11-2026/paper.pdf#nameddest=theorem.1.1)
gives that control using a supremum over compatible systems. For fixed $Y$, take
target $Y^{\otimes n}$ with $\epsilon_n\to0$ and $b_n/q_n\to0$ in §6. If $Z_n$
is a sum of $2^{o(n)}$ restrictions of wire products, some product must cost at
least $nw(Y)-o(n)$. Here $o(n)$ denotes a quantity whose ratio to $n$ tends to
zero. This is a result we use for comparison. Proposition 4 does not prove it.

## 8. What does a prime see?

There is a second way to see arithmetic in the same geometry. Keep one shared
index at all the points of $S$ and change the ones on its diagonal to nonzero
integers,

$$
T=\sum_{j=1}^d m_j\bigotimes_{i\in S} e_j.
$$

Every cut still has rank $d$. Yet a reader calculating modulo a prime $p$ loses
every entry divisible by $p$. Take the score sheet from §1.1. The row of three
heads has count $m_1=1$ and the row of three tails has count $m_2=12$. The rank
drops to one at 2 and 3. We can halve twelve twice, first to six and then to
three. We can divide it by three only once. Can one measurement see how far down
the divisibility goes?

Use the scale $\lambda>0$ and the local rules of
[Simultaneous adelic comparison and arithmetic tensor geometry, Definitions 1.1–1.2 and Theorem 1.3](https://github.com/openai/math/blob/main/preprints/Simultaneous-adelic-comparison-and-arithmetic-tensor-geometry-December-14-2026/paper.pdf).
We express all logarithmic values in bits. Write $|m|_p=p^{-v_p(m)}$, where
$v_p(m)$ counts the factors of $p$ in $|m|$. Geometrically a nonzero scalar has
value zero. At $p$ its value is $\lambda\log_2|m|_p$. Locally only maps with
entries integral at $p$ are required to be nonincreasing. For rational entries
this means denominators in lowest terms are prime to $p$.

Our array is a direct sum of $d$ one-dimensional blocks at every point. Each
block can be identified with its scalar by coordinate inclusions and
projections, permissible in both directions even locally. Applying the same
direct sum law to both measurements forces

$$
H(T)=W\log_2 d,\qquad
P_{p,\lambda}(T)=W\log_2\left(\sum_{j=1}^d |m_j|_p^{\lambda/W}\right).
$$

For the triangle with entries 1 and 12, take $\lambda=W=3/2$. At 2 the sum
inside the logarithm is $1+1/4$. At 3 it is $1+1/3$. Elsewhere it is 2.
Increasing $\lambda$ drives each divisible entry's contribution toward zero. The
sum inside the logarithm tends to the rank modulo $p$.

**Proposition 5.** On these diagonals the total loss satisfies

$$
0\le\sum_p\bigl(H(T)-P_{p,\lambda}(T)\bigr)
\le\frac{\lambda}{d}\sum_{j=1}^d\log_2|m_j|
\le\lambda\log_2\|T\|_F.
$$

**Proof.** Each local sum is at most $d$ and equals $d$ outside the primes
dividing the entries. Its average term is at least the geometric mean of its
terms. Taking minus $W$ times the logarithm gives

$$
H(T)-P_{p,\lambda}(T)
\le\frac{\lambda}{d}\sum_j v_p(m_j)\log_2 p.
$$

Now sum over primes and factor each integer. Finally every $|m_j|$ is at most
$\|T\|_F$. $\square$

With one scalar the loss is exactly $\lambda\log_2|m_1|$ by the integer product
formula. With several blocks we have compared every prime at once using only
that formula and an inequality of means. For a general array we cannot read off
a common list of scalar blocks this way. The simultaneous theorem supplies one
geometric functional and a probability law of local measurements per prime
working for all tensors with algebraic integer entries and all scales. It bounds
the sum of **expected** losses using the average logarithmic norm over the
complex embeddings. Our diagonal calculation needs no averaging over choices of
functional because the rules already force every value.

## 9. What do the other papers use?

The plane in these papers is an auxiliary space. A point records which indices a
map may handle jointly. Moving two indices apart can forbid an operation. Moving
them farther apart changes the lower bound that a wire between them must pay.

- [Adelic comparison for tensors and Hodge filtrations, Theorem A.1](https://github.com/openai/math/blob/main/preprints/Adelic-comparison-for-tensors-and-Hodge-filtrations-December-11-2026/paper.pdf)
  compares local losses over a totally imaginary number field.
  [Monodromy and algebraic relations among periods](https://github.com/openai/math/blob/main/preprints/Monodromy-and-algebraic-relations-among-periods-December-11-2026/paper.pdf)
  uses the resulting comparison of filtrations, where several tests have to work
  with the same pair of embeddings.
- [The abc conjecture](https://github.com/openai/math/blob/main/preprints/The-abc-conjecture-December-11-2026/paper.pdf)
  uses four points. Two hold matrix indices and two receive copies of other
  indices. The construction controls which points get to read the choice of
  summand. This is precisely the distinction between a sum and a choice made
  visible everywhere in §7.
- [Simultaneous adelic comparison and arithmetic tensor geometry](https://github.com/openai/math/blob/main/preprints/Simultaneous-adelic-comparison-and-arithmetic-tensor-geometry-December-14-2026/paper.pdf)
  uses the cost of copying readable labels to compare different ways of
  recording functions of an input. Its measurements enter
  [The Erdős–Mollin–Walsh conjecture and gaps in powerful progressions](https://github.com/openai/math/blob/main/preprints/The-Erdos-Mollin-Walsh-conjecture-and-gaps-in-powerful-progressions-December-14-2026/paper.pdf).

The conclusions of those papers are outside our argument. We can now answer the
opening question without mentioning a line. Ask what offers of two Collections
let A and B agree while C disagrees. The total weight of just those offers,
counting each division once, is the extra price for C to share their bit. Its
value is forced as soon as we decide to count these divisions with nonnegative
weights and measure equal segments alike in a fixed unit. What the price can
tell us about a particular calculation depends on the operations we allow the
readers to perform.
