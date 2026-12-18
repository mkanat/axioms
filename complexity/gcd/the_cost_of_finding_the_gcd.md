# The Cost of Finding the Greatest Common Divisor

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

_December 15, 2026_

## Abstract

One Entity lies between two others on a line. Suppose the two resulting segments
have a common measure. Produce the longest one.

Only three individuals are supplied. The Observer has no ruler. Let $n$ be the
number of greatest common measures in the entire segment. Among inputs with
$n\leq N$, a procedure with Change uses at most seven individuals and
$O(\log N)$ work. This order is optimal under any fixed stock cap of at least
seven. With no stock limit we prove a lower bound of $\Omega((\log N)^{2/3})$.

The procedure forces each working point to be straight with the original three.
On every such run of any correct algorithm using ordinary and half-distance
questions, at least $\lceil\log_3 n\rceil-1$ creations and Changes together are
necessary. We also give joint bounds without assuming straightness of the
helpers. With elementary questions, even unlimited Changes of a single helper
cannot solve the input with arms 9 and 13.

What does it cost to put the middle individual there? For a specified odd
multiple of $1/2^k$ of the segment, $k$ successive bisections construct the
input and supply the answer. They cost $3k$ actions. We prove optimality among
constructions that force one fresh point at a time to be straight with the
endpoints, using the elementary questions without Change.

We can also measure the size of an input by the work needed to construct it.
Among inputs constructible in at most $b$ actions using elementary questions
with all placements straight, the optimal solver given just the three input
individuals needs $\Theta(b)$ worst-case work under any fixed stock cap of at
least seven. A continuation of the construction can sometimes give the answer
immediately.

We also bound the cost of independently verifying a proposed segment. Under a
sufficiently large fixed stock cap, verification and solution both take
$\Theta(\log N)$ work in the worst case. Asking only whether the proposal is a
common measure admits no work bound in terms of $N$ alone.

When we charge for preparing another representation from the given three
individuals, the logarithmic order remains optimal at fixed stock. For a fixed
list of possible endpoints we can prepare once and check $k$ proposals
independently in $\Theta(\log N+k)$ total work with sufficient fixed stock.

If we keep separate execution budgets at each input, no finite list of GCD
algorithms meets every attainable budget. The number of minimal profiles through
size $N$ is finite and tends to infinity with $N$. Any chosen input can be
solved with one read by a procedure that still works on every input. For any
fixed positive read limit, keep all three costs where the solver meets that
limit. The resulting frontier is infinite and covers every attainable budget. We
derive a joint inequality across inputs and show how saving reads on one input
can force imposed decisions on every other input.

Two individually attainable budgets can pass the inequality yet require
incompatible first questions. We give an exact table when a creation or an
imposed decision is forbidden on each tested input. With all three actions
available, a finite-depth recurrence gives the least read budget for any finite
set of inputs and specified limits on the other two costs. We show how to decide
the geometric tests and print a solver. For bounded placement budgets and
sufficient fixed stock, deciding feasibility and finding a solver both take
linear worst-case work in the length of the encoded request.

Given just a binary cutoff $N$, one fixed procedure can determine the exact
minimum worst-case work through that cutoff in $2^{O((\log N)^{3/2})}$ work. If
we prepare a prescription for requests through $M$, still requiring it to work
at every cutoff, the optimal worst execution work of the investigator is
$\Theta(\log M)$ with sufficient fixed stock.

[The Computational Complexity of GCD](the_computational_complexity_of_gcd.md)
brings these results together with subsequent work. With ordinary and
half-distance questions, two helpers suffice for logarithmic work through any
chosen cutoff and are necessary from $N=7$ onward. If placements are forced
midpoints or reflections, two helpers can also attain the exact minimum number
of reads. In that class, however, minimizing worst-case work eventually requires
more helpers.

## 1. How different are these two questions?

Put X halfway between A and B. How long is the greatest common measure of AX and
XB?

Now move X just a little toward A. Ask again.

![X at one half and just below one half. The common measure falls from half the line to one hundredth.](figures/measure.svg)

_Figure 1._ In the second arrangement the short segment fits 49 copies of the
measure and the long one fits 51. The two drawings have the same total length.

The first answer is half of AB. The second is a hundredth. We could bring X even
closer to the midpoint and make the answer smaller still.

That observation will tell us something about the cost of **every** algorithm
for this problem. First we have to say exactly what the Observer gets.

## 2. The family of tasks

### 2.1 Input and goal

Start with exactly three designated individual Entities A, X and B. X is
strictly between A and B. All three must stay fixed. We promise that the two
lengths are commensurable. That is, some positive length fits a whole number of
times into each of them. Betweenness is a relationship among the three given
individuals. It places no restriction on the next individual we create. The
Observer gets no dimension, coordinates or reference marks. Every placement must
work for every outcome consistent with its decisions.

The Observer must designate two existing individuals at the end whose separation
is the greatest such length. It may create individuals. When we allow
[Change](../../time/relational_foundations_of_observable_time.md#22-change-and-rule-governed-creation)
it may reuse any of the individuals it has created. The goal can also be stated
with two adjacent copies of the measure. We treat that version in §6.5.

Use the operations and cost functions of
[The Cost of an Algorithm](../algorithm/the_cost_of_an_algorithm.md). In
particular, unit work $W=R+F+C$ counts Similarity reads, imposed decisions and
creations. A Change contributes its decisions to $F$. We record the number of
Changes separately as $U$. Peak stock counts all individual Entities that exist
at once. Descriptions of the desired positions must be expanded into permitted
actions.

Sections 2–7 begin after A, X and B have been supplied. The algorithm of §5
moves working individuals. X stays where it was. Section 8 starts a step
earlier, with A and B alone, and asks how we could construct this input.

### 2.2 Size

Write the lengths in a proof drawing as

$$
AX=pg,\qquad XB=qg,\qquad p,q>0,\qquad \gcd(p,q)=1
$$

with $p,q$ integers. To see that $g$ is the greatest common measure, suppose
another measure fits $i$ and $j$ times. Then $i/j=p/q$. Coprimality gives $i=kp$
and $j=kq$ for a positive integer $k$, so the other measure is $g/k$.

Put $n=p+q$. In the drawing with A at 0 and B at 1 we have

$$
X=t=p/n,\qquad g=1/n.
$$

The fractions $p/n$ are in lowest terms. The number $n$ describes the shape of
the input. It counts neither individuals nor actions spent placing them. It is
independent of the unit and of which endpoint we call A. All of this follows
from the preservation of ratios in
[the space paper](../../space/formalized.md#11-consequences-for-decisions-paper-511-and-part-v).

The Observer is given **neither the integers nor a ruler**. For example, lengths
6 and 10 give exactly the same normalized input as 3 and 5. Both have size 8. An
algorithm for this family must work for every commensurable input. We measure
its worst run over the inputs of size at most $N$, then minimize over
algorithms. The bound $N$ is never supplied to the procedure.

If we promised the Observer that one side was already the greatest common
measure, it could simply return the shorter side. That would be a different
family even on the very same three individuals.

### 2.3 Can we recognize a correct answer?

Yes. This matters because a goal in our system must be observable in the final
configuration. Here is a finite inspection on each promised input, without
assuming that any additional individuals exist.

Try positive integer pairs $p,q$ in order of increasing sum until
$q\cdot AX=p\cdot XB$. The first success is the reduced pair. Then test
$n\cdot UV=AB$ for the proposed result U,V. The following construction explains
each of those tests.

To compare $i\cdot PR$ with $j\cdot ST$, use the individuals in the two segments
together with A, X and B. Choose a distribution $w$ giving each of these
distinct individuals a positive dyadic share, with the shares adding to one.
Write $e_P$ for a full share at P. Choose a sufficiently small positive power of
one half, $h$, that all three of these distributions remain positive on that
same support.

$$
w,\quad w+hi(e_P-e_R),\quad w+hj(e_S-e_T).
$$

A finite tree of pairs realizes each distribution by equal shares at its leaves.
Whenever two children are identical use that child alone. With the first
distribution as subject, the distances to the other two marks are the lengths we
want to compare multiplied by the same $h$. If the two alternatives are
identical we already have equality. Otherwise the three participants are
distinct with at least three shared supporting labels, so Participation holds.
These are the
[Collection rules](../../space/formalized.md#3-finite-expressions-and-contributions)
of the space paper.

This inspection may be expensive. It establishes that the goal can be read. The
algorithm below never performs that search. The inspection uses finite
Collection questions in the full language of observation. We grant that language
even to competitors in the work lower bounds of §3. The results of §§7–8 that
depend on the vocabulary state the restriction separately. For the upper bound
the ordinary question and the elementary half-distance question suffice. Section
9 gives an independent verifier using those same elementary questions. It
accounts for the work of obtaining every comparison.

## 3. Why every algorithm must do work

### 3.1 A property of every input

For any $\epsilon>0$, only finitely many normalized inputs have answer at least
$\epsilon$. Indeed their reduced denominators are at most $1/\epsilon$. Every
interval on either side of a promised input contains infinitely many rational
numbers. Thus on each side, arbitrarily close to that input, there are promised
inputs requiring answers smaller than $\epsilon$.

This is exactly the hypothesis of
[§6 of How to Find Bounds](../bounds/how_to_find_bounds.md#6-when-must-the-input-be-isolated).
The continuous quantity there is the distance between the two individuals
returned by a fixed execution.

### 3.2 What if the working points are straight?

Call a run straight when all the individuals after each placement are straight
with A and B. We can prove that a construction has this property from the
decisions it makes. In §5 we will do so using both midpoint ties. A single tie
between the endpoints would also allow a triangle.

Take the $N-1$ inputs

$$
t=1/2,1/3,\ldots,1/N.
$$

They are particularly easy to solve if we are told that the input comes from
this list. We are free to test a general algorithm on them without giving it
that promise.

Let $Q$ count reads plus imposed Similarity decisions. If each listed input has
a straight run with $Q\leq m$, then

$$
N-1\leq 9^m.
$$

Here is the argument in brief. A comparison of two distances on the line has the
sign of $(a-b)(a+b)$ for two directed differences $a,b$. Record both signs.
There are at most nine possibilities. This applies to a question involving
Collections as well, since their positions are linear combinations of individual
positions.

If two different inputs shared such a record, interpolate all corresponding
positions, including each successive position of each changed individual. The
signs remain valid by linearity. Distinct individuals stay distinct for at least
a short initial part of the interpolation. The reported length starts positive
and varies continuously. By §3.1 there is a promised input in that part for
which such a length is too large. This contradicts correctness. The
[full proof](../bounds/how_to_find_bounds.md#71-counting-pairs-of-signs) also
explains why adaptive choices and parallel actions are covered.

In particular every algorithm that forces straightness has worst-case work at
least $\lceil\log_9(N-1)\rceil$. Even one straight run per input suffices for
this argument. Some algorithms might force a triangle instead.

### 3.3 What holds for every algorithm?

Let $w$ bound work on the test inputs. For each input choose one run. Let $d$
bound the dimension needed to draw any stage of these runs. This is a quantity
we can estimate in the proof after seeing the runs. For example, any set of $s$
individuals can always be drawn in at most $s-1$ dimensions. The companion paper
proves that the number of isolated inputs handled with this budget is at most
$3^w5^{1+dw}$. Briefly, a fixed record has a variable for X and one vector for
each new or changed position. Every tie gives a quadratic equation. The strict
decisions and the condition that points remain distinct persist locally. At a
correct run the position of X must be locally constant on the zero set of those
equations. The companion paper bounds the number of possible such values.

Thus for any such $d\geq1$,

$$
w\geq\frac{\log(N-1)-\log 5}{\log 3+d\log 5}.
$$

Even without a stock bound, the
[dimension reduction argument](../bounds/how_to_find_bounds.md#9-bounding-the-drawing-from-the-work)
keeps the input, the distinct individuals and the recorded answers, using at
most $2+\lfloor\sqrt{4w}\rfloor$ dimensions. Consequently

$$
N-1\leq 3^w5^{1+w(2+\lfloor\sqrt{4w}\rfloor)}.
$$

This implies $w=\Omega((\log N)^{2/3})$. Merely bounding dimension by the number
of individuals would give the weaker $\Omega(\sqrt{\log N})$.

In all three arguments it is essential that the same procedure be correct even
on inputs of size _greater_ than $N$. Those are the inputs that can force the
output length toward zero in an arbitrarily small neighborhood.

## 4. Subtracting one copy at a time

If the two lengths are equal, return one. Otherwise extend the shorter segment
through X into the longer one. The new position is strictly inside the longer
segment. Use the resulting two adjacent lengths for the next step. This is the
subtractive Euclidean algorithm.

For example, starting at 34 and 21, the successive pairs, written from left to
right, are

$$
(34,21), (13,21), (13,8), (5,8), (5,3), (2,3), (2,1), (1,1).
$$

Each extension preserves the common measures, since a length divides both of two
lengths exactly when it divides their difference and the shorter one. The
positive integer sum in units of $g$ decreases. Every retired endpoint is
outside the next working interval, so every new position is vacant.

If there are $j$ extensions, the procedure uses $j+1$ reads, $j$ creations and
$2j$ imposed ties. Thus $W=4j+1$ and $S=j+3$. The maximum $j$ for size $n$ is
$n-2$. The sum decreases by at least one until it is two, and the pair $(1,n-1)$
attains the bound.

On that particular input we already have the answer at the beginning. The
difficulty is recognizing when we may safely return it.

## 5. Subtracting many copies at once

### 5.1 An example

Suppose the two lengths are 5 and 34. Put the common endpoint at 0 in a proof
drawing, with the short arm ending at $-5$ and the long arm at 34.

Make a point at 5 by reflection. Double its distance from 0 while the new point
would lie strictly inside the long arm. We reach 10 and then 20. The next
doubling would pass 34.

Reflect 34 across 20. It lands at 6. Why is this useful? The lengths 5 and 34
have exactly the same common measures as 5 and 6, since $34+6=40$ is a multiple
of 5.

![The scale doubles from 5 to 20. The outer point at 34 is reflected to 6. At scale 5 the point at 6 is reflected to 4.](figures/fold.svg)

_Figure 2._ The long arm gets shorter while the scale descends. A scale of 10
needs no reflection because 6 is already below 10.

Halve the scale from 20 to 10, then from 10 to 5. At 5 we reflect 6 to 4. The
next pair is 5 and 4. One ordinary subtraction gives 1 and 4. Two doublings
would take 1 to 4, so we can return the segment of length 1 as soon as we see
that the next doubling would reach 4 exactly.

### 5.2 What the Observer can do

Use three working individuals U, C and V in that order, with C the common
endpoint. Ask which endpoint C favors. On a tie return UC. Otherwise call the
nearer endpoint U, reversing the roles if necessary.

Write $s=CU$ and $b=CV$, so $0<s<b$. For this phase draw U at $-s$, C at 0 and V
at $b$. The Observer does not know these numbers. All tests below are ordinary
three-way questions.

To reflect P across Q into a spare Y, put Q midway between P and Y. To halve CY
into a spare Z, put Z midway between C and Y. Either placement takes exactly the
two decisions of
[the midpoint theorem](../../space/formalized.md#12-consequences-for-construction-paper-1221-3843-and-appendix-a).
For a midpoint H between P and Q the ties are

$$
P\sim_H Q,\qquad H\sim_P(P,Q).
$$

The current value remains available until a different individual has been
placed. Section 6 shows how to keep two spares available with all other
individuals out of the way.

### 5.3 Going up

Reflect U across C into Y. Thus $y=CY=s$. Ask which of C and V is more similar
to Y. Since Y lies between them, this compares $2y$ with $b$.

- If $2y=b$, return UC. The long length is a multiple of $s$.
- If $2y>b$ on this **first** test, do one ordinary subtraction. The next triple
  is C, Y, V, with lengths $s,b-s$. Retire U and start a new phase.
- If $2y<b$, double by reflecting C across Y into the other spare. Retire the
  old Y. Repeat the test at the new Y.

If a later test gives $2y>b$, go down as in §5.4. At that point $y<b<2y$. Every
doubling was strictly inside the long arm. We never try to put a new point on V.

The first-test exception has a purpose. Repeatedly reflecting a length only
slightly greater than $s$ across $s$ could replace the pair $(s,s+1)$ by
$(s,s-1)$ and make progress painfully slow. Ordinary subtraction immediately
exposes the small difference.

### 5.4 Coming down

Keep the same C and U. Now $b$ denotes the current distance CV. At the start of
each pass $y$ is a power of two times $s$, and $0<b<2y$ with $b\ne y$.

1. Ask C to compare Y and V. If $b>y$, reflect V across Y into the spare, retire
   the old V and use the new point as V. The new distance is $2y-b$. Otherwise
   retain V. In both cases $0<b<y$ now.
2. Ask C to compare U and Y. A tie means $y=s$. Retire Y and start a new phase
   with U, C and V. The next lengths are $s,b$ with $b<s$.
3. Otherwise $y\geq2s$. Ask V to compare C and Y. If they tie, $b=y/2$ is a
   multiple of $s$, so return UC.
4. Halve CY into the spare and retire the old Y. Repeat with the new Y.

A reflection in step 1 gives a position strictly between C and Y, different from
the old V. In step 4 the new midpoint is strictly inside CY. Step 3 excluded the
only possible collision there, with V. After halving we again have $0<b<2y$ and
$b\ne y$ for the new value of $y$.

Every reflection preserves the set of common measures of $s$ and $b$. A measure
dividing $s$ divides $2y$, so it divides $b$ exactly when it divides $2y-b$.
Halving Y changes only the scale we are trying. It does nothing to the two
lengths whose common measure we seek.

## 6. How much work did that take?

### 6.1 Keeping the input

Here is a complete arrangement with nine individuals. For the proof draw the
original A, X and B at $0,t,1$. Each instruction below uses the two ties of
§5.2. The coordinates give their consequences. The procedure never reads $t$.

1. Create T by extending A through B. It lies at 2.
2. Reflect B, X and A across T into three new individuals. Their positions are
   $3,4-t,4$. These form the initial working triple, with the two original
   lengths in reverse order.
3. Create two spare individuals by extending B through A and T through A. They
   lie at $-1$ and $-2$.

All six targets are distinct and vacant when requested. Every subsequent working
position lies in the original working interval $[3,4]$. Every time we use a
spare, its former place at $-1$ or $-2$ is vacant. When we retire an individual,
use Change to put it at the vacated place by the same two decisions that created
the spare there. If both spares are in use, the instructions remember which
place is to receive the retiring individual. This takes two cases in the finite
control.

In particular, to replace V by its reflection we still have V when we construct
the new point. We never need to refer to a previous position of a changed
individual. All the placements in §§5.3–5.4 and all the returns to spare
positions have now been accounted for.

### 6.2 Cost per phase

Each placement uses two imposed ties and either a creation or one update. Setup
costs 18 actions. Subsequently each question costs one and each placement,
including a return to a spare position, costs two. All operands are already
designated. The procedure branches on answers and uses finitely many
permutations of its roles. There is no integer counter or stored list of
doublings.

Write $s_i<b_i$ for the lengths at the start of phase $i$. Each doubling
multiplies the trial length by two and never goes beyond $b_i$. Each halving
undoes one doubling. Each visit to either loop uses a bounded number of
questions and placements. Thus the phase costs at most a constant times

$$
1+\log_2(b_i/s_i).
$$

The Observer never pays for evaluating the logarithm. We use it to bound the
number of visits in the proof.

### 6.3 Total work

Every nonterminal phase replaces the larger length $b_i$ by a length strictly
between 0 and $s_i$. Thus the next larger length is $b_{i+1}=s_i$. All lengths
at phase boundaries are positive integer multiples of $g$.

If $b_i\geq2s_i$, the next larger length is at most half the old one. Otherwise
we used the first-test subtraction. The new smaller length is $b_i-s_i<b_i/2$,
so after at most one further nonterminal phase the larger length is below
$b_i/2$. Consequently there are $O(1+\log N)$ phases.

The logarithms in the per-phase bounds telescope. For $l$ phases starting with
unequal arms,

$$
\sum_{i=1}^l\log_2(b_i/s_i)
=\log_2(b_1/s_l)\leq\log_2 N,
$$

since $b_1\leq Ng$ and $s_l\geq g$. A starting tie needs only the initial test
after setup. Thus the whole procedure takes $O(\log N)$ work and uses exactly
nine individuals. Only the five individuals serving as the working triple and
its two spares ever change. T stays fixed.

### 6.4 An execution check

The [executable check](check_construction.py) uses exact integer positions to
check every placement and simulates the branching questions. It calls the
ordinary numerical GCD only to verify the final answer. For example, the
following counts include setup and returns of retired points.

| Given lengths | Reads | Updates | Creations | Imposed decisions | Work |
| ------------: | ----: | ------: | --------: | ----------------: | ---: |
|     34 and 21 |    14 |      13 |         6 |                38 |   58 |
|      5 and 34 |    17 |      19 |         6 |                50 |   73 |
|    1 and 1024 |    11 |      19 |         6 |                50 |   67 |

For 34 and 21, ordinary subtraction in §4 took only 29 actions. For 1 and 1024
it would take 4,093. The extra work of keeping spares available pays off when we
can skip many subtractions.

The code checks both orders of all positive integer lengths through 128. The
proof for arbitrary commensurable lengths is the argument above.

### 6.5 Two adjacent copies

If the goal requires two equal adjacent segments, extend the answer through one
of its endpoints. First check the at most seven other individuals for the
required position by the two midpoint questions. Use the one found, or create a
new one there if none exists. This adds bounded work and at most one individual.
Conversely either half of a correct double segment solves the original problem.
The orders of work agree.

### 6.6 Can we do it with four helpers?

Yes. Leave X where it is and use it as the common endpoint throughout. Keep
**both** working lengths on the same side of X. There is no need to copy the
input or put a helper back in a parking position.

Ask X to compare the two arms. On a tie return either. Otherwise let $s<b$ be
the short and long lengths. Test $2s$ against $b$ at X by one half-distance
question. On equality return the short arm. Otherwise reflect the short endpoint
across X. Draw X at zero, the reflected point at $s$ and the long endpoint at
$b$. We can now refer to a working point by its distance from X. The numbers in
the proof are never supplied to the Observer.

At the start of each phase, $0<s<b$. All unused helpers are beyond $b$ with one
possible exception. We may have a helper midway between $s$ and $b$, left by the
preceding subtraction. Remember whether we have it. The two protected endpoints
remain outside the open working interval. Initially the outer one supplies $b$.
Use the test of $2s$ against $b$ once per phase, retaining the first answer.

#### When the arms are nearly equal

If $s<b<2s$, put a helper at $b/2$ by the two midpoint ties. Reuse the
exceptional helper if present. Reflect the point at $s$ across this new
midpoint. The result is at $b-s$. Both targets are vacant since

$$
0 < b-s < b/2 < s < b.
$$

Use $b-s,s$ next. The point at $b/2$ is precisely the exceptional helper for
that pair. The old outer endpoint lies beyond both. This subtraction costs two
placements even if the old outer endpoint was protected.

#### When we can double

If $2s<b$, make a point at $2s$. The exceptional helper, if present, would
obstruct this reflection exactly when $(s+b)/2=2s$. Ask the point at $s$ to
compare X and that helper first. On a tie $b=3s$, so return the short arm.
Otherwise use that helper for the reflection.

Let $y$ be the scale just made and retain the preceding scale $z=y/2$. Initially
$z=s$. Test $2y$ against $b$ at X. Return the short arm on equality. While
$2y<b$, double $y$ and keep the old $y$ as the preceding scale. Use the old $z$
as the destination whenever it is a helper distinct from the short endpoint. The
new point is strictly between $y$ and $b$.

We reach $y<b<2y$ unless a test has already finished the run. Reflecting $b$
across $y$ would put it at $r=2y-b$. Ask the point at $y$ to compare $z$ and
$b$. A tie means $r=z$. If $z$ and $s$ have different roles, also test $s$
against $b$ at $y$ for a tie, which means $r=s$. Either tie lets us return the
short arm since $s$ divides $2y$ and both candidate distances. Otherwise perform
the reflection, reusing $z$ if distinct from $s$. We have $0<r<y$. The first
comparison already told us which side of $y/2$ contains $r$.

#### Coming back down

Now the only active distances are $s,r,y$. We have $r\ne s$, $0<r<y$ and we know
which of $2r$ and $y$ is larger. All other helpers lie beyond $y$. Ask X whether
$2s=y$.

- If so, keep $r$ when $r<s$, and otherwise reflect $r$ across $s$. The
  resulting distance $d$ lies strictly between 0 and $s$. Start the next phase
  with $d,s$. All unused helpers are beyond $s$.
- Otherwise put a helper halfway from X to $y$. The known strict answer excludes
  a collision with $r$. Use this half as the new $y$. If $r$ exceeds it, ask the
  new $y$ to compare $s$ and $r$ before reflecting $r$ across it. A tie would
  land on $s$ and lets us return the short arm. Otherwise carry out the
  reflection. In either case we now have $0<r<y$ for the updated roles. Ask X to
  compare $2r$ with $y$. A tie again gives a multiple of $s$ and we can return
  the short arm. On a strict answer repeat the descent.

After halving, the old scale is exterior to the new one. After a reflection the
old outer point is also exterior. Every placement above keeps at most three
helpers in use as operands or retained points. X is supplied. Use an available
helper by Change, creating one only if none is available. When an interior
helper is to be reused we specified which one. Otherwise every unused helper is
exterior. Thus we need at most four helpers. The tests also exclude putting a
changed helper back where it was. Distances to X change, and the two midpoint
ties force every placement in every drawing. The few choices of roles fit in
finite control.

#### Cost and correctness

Each reflection during descent or at the top preserves the GCD by §5.4. All
scales down to $s$ are integral multiples of $s$. The near step is an ordinary
subtraction. Each nonterminal phase therefore gives a new short distance $d<s$
and a new long distance $s$ with the same common measure.

Count lengths in units of that measure. Assign one unit of progress to a near
step or the tests that finish at $2s=b$ or $3s=b$. Otherwise assign $i$ units
when the greatest scale made is $2^i s$. We always have $i\geq1$. A nonterminal
phase divides the product of the arms by at least $2^i$. For a near step
$2(b-s)<b$. For a doubling phase $2^i d<2^i s<b$. Even a terminal phase has
$2^i\leq b$. Thus the sum of the progress counts is at most $\log_2(pq)$ for
initial arms $p,q$.

A phase uses at most $6i$ reads and $3i$ placements. In a doubling phase allow
two entry reads, $i$ tests during the climb, two tests at the top, three for
each of the $i-1$ halvings and one last scale test. There are $i$ upward
placements, one top reflection, at most two placements per halving and one final
reflection. Near steps and early returns fit the same allowances. Including the
initial orientation and possible reflection, put $m=1+\lfloor\log_2(pq)\rfloor$.
With $P$ the number of placements,

$$
R\leq 6m+1,\quad P\leq 3m+1,\quad F=2P,\quad C\leq4,\quad
W\leq12m+7.
$$

Section 3.3 now gives **optimal order of worst-case work under every fixed stock
cap of at least seven**, counting the three inputs. The extra two creations of
§6.1 were a cost of that particular arrangement.

### 6.7 When should we start doubling?

On arms 34 and 21 the shorter side keeps changing. On 1 and 1024 it stays
shorter. Can we respond to that difference without knowing either length?

Begin with §4, reusing retired helpers. After a subtraction ask the usual
question at the new meeting point. Return on a tie. If the other arm is now
shorter, continue subtracting. If the **same** arm is still shorter, the last
subtraction has already done the setup for §6.6. The previous meeting point is
the anchor. The new one is at $s$ and the far endpoint at $b$, measured from
that anchor. The last answer says $2s<b$. Start the doubling there without
repeating the test.

When the descent returns $0<d<s$, we already have three points at $0,d,s$. Use
them as the next adjacent triple. Its lengths are $d,s-d$, with the required
common measure. All retired points are outside this interval. Resume
subtraction. In this procedure the anchor itself may be a helper, so allow five
helpers in all. We call this the **switch after one** procedure. Waiting until
the side stays shorter after two or three consecutive subtractions instead takes
only a fixed number of control states.

For the switch after one, follow the square of the total length. When the short
side changes immediately, $b<2s$ and the new total is $b$. We have
$2b^2<(s+b)^2$. After a doubling phase the new total is $s$ and
$2^i s^2\leq(s+b)^2$. Use one unit of progress in the first case and $i$ in the
second. Each unit costs at most seven reads and four placements, including
orientation and setup. Allow one final read for equal arms. This gives
logarithmic worst-case work. Any fixed positive waiting limit also works. Before
a switch, a string of subtractions on one side has bounded length. If it ends by
changing sides, its last subtraction alone gives the first decrease above. If it
ends in a switch, apply the second decrease from the last subtraction's starting
triple.

Two families explain the difference between the procedures.

- On $1,2^k$ for $k\geq2$, either §6.6 or the switch after one takes $k+1$ reads
  and $k$ placements. The short endpoint stays available. The scales alternate
  between two other helpers, so $C=\min(k,3)$. Pure subtraction needs $2^k-1$
  placements.
- Begin with $(1,2)$ and apply $(s,b)\mapsto(b,s+b)$ exactly $j$ times.
  Subtraction undoes each such step. The switch after one never doubles. It
  takes $j+2$ reads and $j+1$ placements. The fixed anchor takes the same $j+2$
  reads but, for $j>0$, uses $2j+1$ placements. It reflects once at the start
  and performs two placements for each near step.

### 6.8 Which procedure should we use?

Here is a finite comparison. Give each of the 19,947 ordered reduced pairs
through $N=256$ equal weight. Supply only the three individuals of §2. Count
solving alone. The [execution check](check_compact.py) tries each procedure on
every pair. The first four columns of numbers are separate maxima. The last
column averages work on individual runs.

| Procedure              |   R |   F |  C |   W | Mean work |
| ---------------------- | --: | --: | -: | --: | --------: |
| Subtraction with reuse | 255 | 508 |  4 | 766 |     71.34 |
| Six helpers of §6.1    |  42 | 114 |  6 | 162 |    112.56 |
| Fixed X of §6.6        |  31 |  42 |  4 |  76 |     52.96 |
| Switch after one       |  30 |  42 |  5 |  77 |     49.80 |
| Switch after two       |  31 |  44 |  5 |  80 |     49.91 |
| Switch after three     |  32 |  44 |  5 |  81 |     50.23 |

With unit prices I would use fixed X for the smallest worst work in this table,
and switch after one for the smallest mean. The weights matter. Even at the same
cutoff we can give a precise rule for different creation prices. Keep reads and
imposed decisions at one and let a creation cost $c\geq0$. Sum the costs over
the same inputs. Division by 19,947 gives the means without changing the winner.

| Procedure              |        Total cost |
| ---------------------- | ----------------: |
| Subtraction with reuse |  $1344339+78640c$ |
| Six helpers of §6.1    | $2125495+119682c$ |
| Fixed X                |   $976769+79716c$ |
| Switch after one       |   $897491+95956c$ |
| Switch after two       |   $897669+97812c$ |
| Switch after three     |   $906291+95618c$ |

Taking the least of the six expressions gives switch after one up to
$c=79278/16240$, fixed X from there to $c=367570/1076$, then subtraction. At
each boundary the neighboring procedures tie. The last switch occurs because
subtraction actually creates slightly fewer helpers in total, even though its
maximum creation count agrees with that of fixed X.

These choices minimize the indicated costs **among the six procedures on this
test set**. The Observer cannot inspect the input lengths and select the
cheapest run afterwards. On 1 and 5, for example, the switch after two takes 13
actions and the switch after one takes 22. A rule for deciding between them from
observations would have to pay for those observations. The general optimization
question is the one in §10.

The [extended comparison](papers/trends.md) includes a
[doubling and bisection procedure](papers/bisection.md) that retains the
interval containing the reflected point. With five helpers its worst work at
this same cutoff is 53 and its mean is about 41.29. The
[price analysis](papers/prices.md) determines the leading worst cost of that
procedure at every fixed choice of nonnegative prices.

## 7. Can fewer points force more work?

### 7.1 How much can one history accomplish?

For a budget $N$, let $L(N)$ be the number of different normalized inputs of
size at most $N$. We can use all of them in §3. Each is a reduced fraction, so
we count each just once.

$$
L(N)=\sum_{n=2}^N \#\{p:1\leq p<n,\ \gcd(p,n)=1\}.
$$

For example $L(10)=31$. This count grows quadratically. There are fewer than
$N^2$ candidate pairs. For a lower bound take $1\leq p,q\leq m$ with
$m=\lfloor N/2\rfloor$. Pairs with a common divisor greater than one number at
most

$$
\sum_{j=2}^m\lfloor m/j\rfloor^2
\leq m^2\left(\tfrac14+\int_2^\infty x^{-2}\,dx\right)
=\tfrac34m^2.
$$

The remaining pairs give distinct reduced fractions $p/(p+q)$ of size at most
$N$. This calculation is a proof about a test set. The Observer never receives
the list.

Let $r,f,c,u$ be simultaneous upper bounds on reads, imposed decisions,
creations and Changes for one algorithm on these inputs. First consider **any**
algorithm. Its peak stock is at most $3+c$. Therefore $2+c$ dimensions suffice
to draw each stage, and there are at most $c+u$ placements.
[Theorem 2 of How to Find Bounds](../bounds/how_to_find_bounds.md#83-counting-locally-constant-values)
gives

$$
L(N)\leq 3^r5^{1+(2+c)(c+u)}.
$$

Now suppose each input admits a straight run, as in §3.2. For the remainder of
§7.1 choose one such run per input. Even allowing a single question about an
arbitrary finite Collection,
[§§7.2–7.3 of How to Find Bounds](../bounds/how_to_find_bounds.md#72-counting-the-choices-left-by-a-history)
give two restrictions.

$$
L(N)\leq 3^r 2^{c+u+1},\qquad L(N)\leq 4^r 2^f.
$$

To see the difference, fix the read answers. At most $c+u+1$ coordinates can
vary, including the input. Each tie splits a remaining affine space into at most
two pieces of lower dimension unless the tie is automatic. Each final piece can
give us at most one input by §3.1. This gives the first inequality.
Alternatively count four possibilities per read, distinguishing the two ways a
tie can occur, and at most two per imposed answer. This gives the second. In
particular we have a lower bound on the reads alone once we state the other
budgets.

$$
r\geq\max\left(0,\left\lceil\frac{\log_2 L(N)-1-c-u}{\log_2 3}\right\rceil,
\left\lceil\frac{\log_2 L(N)-f}{2}\right\rceil\right).
$$

For instance $L(729)=161767$. If an algorithm could keep creations and Changes
together to six, six reads would cover at most $3^6\cdot 2^7=93312$ inputs. It
would need at least seven reads in the worst case. The inequality doesn't
establish feasibility of the placement budget.

The second counting argument also supplies a **single run** with
$2R+F\geq\log_2 L(N)$. Consequently under this hypothesis worst-case work is at
least $\tfrac12\log_2 L(N)$, improving the constant in §3.2.

### 7.2 What can we force on every run?

Now use only the elementary questions of the algorithm paper, both when reading
and when specifying a placement. The following result holds for **every** input
of size $n$ and every straight run. Put $h=\lceil\log_3 n\rceil$. Then

$$
R+F\geq h,\qquad C+U\geq h-1,\qquad W\geq h+C.
$$

Indeed $t=p/n$ is reduced and §3.1 gives isolation. In the
[denominator argument](../bounds/how_to_find_bounds.md#74-what-can-one-input-force),
the selected tie equations determine $t$. A system of rank $j$ can force a
denominator no larger than $3^j$. It takes at least $j$ ties and at least $j$
coordinate variables, one of which is $t$ itself. This proves both requirements
on the same run.

Even when $p=1$, the input already contains a correct output segment. Why must a
procedure do any work there? Reporting AX without establishing enough conditions
would also report it on nearby inputs on which AX is too large. The bound
measures what a procedure correct on the entire family must do on this
particular input.

Since the three inputs are protected, $S=3+C$. With a stock cap $s$ every such
run therefore satisfies

$$
U\geq\max(0,h+2-s).
$$

For $n=729$, every straight run requires at least six Similarity decisions and
at least five placements. With at most two extra individuals it requires at
least three Changes. With Change forbidden it requires at least five extra
individuals and eleven units of work. These are necessary conditions. We have no
construction attaining all those numbers.

### 7.3 What do the constructions attain?

For straight runs without Change, §7.2 gives $S\geq h+2$ and $W\geq 2h-1$.
Section 4 supplies an upper bound linear in $n$ on both stock and work. The gap
remains open here.

With Change, the procedure of §§6.1–6.3 has the following costs on each run.

$$
C=6,\qquad S=9,\qquad F=12+2U,\qquad W=18+R+2U.
$$

Both $R$ and $U$ are $O(1+\log n)$ by the phase count. Section 6.6 achieves the
same order with at most four creations. Under any fixed stock cap $s\geq 7$,
§3.3 therefore gives optimal order $\Theta(\log N)$ for worst-case work **even
against algorithms using triangles**. For algorithms that force straightness and
use the elementary vocabulary, the same order holds for worst-case Changes and
imposed decisions under this cap. Indeed on every such run $F\geq U\geq h+2-s$.

The restriction on the stock matters. Section 4 can achieve zero Changes by
creating new individuals. Conversely, a stock cap alone puts no limit on how
often the same point can be changed. In particular the lower bound on $R+F$ does
not settle the minimum number of reads alone.

### 7.4 What if we budget just the three elementary actions?

We can now ask the questions in
[§6.6 of The Cost of an Algorithm](../algorithm/the_cost_of_an_algorithm.md#66-what-is-the-complexity-of-the-problem).
At size limit $N$, how many reads are necessary if we permit at most $f$ imposed
decisions and $c$ creations? What if we limit reads and creations instead?

Every Change spends at least one imposed decision. A bound $f$ on decisions
therefore supplies a bound $f$ on Changes even when we set no separate update
budget. By §7.1 every feasible triple satisfies

$$
L(N)\leq 3^r5^{1+(2+c)(c+f)}.
$$

For the rest of §7.4 assume there is a straight run at each test input. Then
§7.1 gives the stronger requirement

$$
L(N)\leq\min\left(3^r2^{c+f+1},\ 4^r2^f\right).
$$

The first bound can be weaker than the one with an explicit limit on Changes. It
has the advantage of referring only to the three elementary counts. Neither
bound uses prices. Even when a comparison can use arbitrary finite Collections,
a proposed algorithm with $c=1$ and $f=4$ would need at least eight reads in the
worst case through $N=729$. Seven reads could account for at most
$3^7\cdot 2^6=139968$ of the $161767$ input positions.

Now take the elementary vocabulary of §7.2. Set $H=\lceil\log_3 N\rceil$.
Testing the algorithm on an input of size exactly $N$ gives two further
requirements,

$$
r+f\geq H,\qquad c+f\geq H-1.
$$

On a straight run of size $n$, the corresponding bound is
$F\geq\max(0,h-R,h-1-C)$ with $h=\lceil\log_3 n\rceil$. We take the maximum
because a single imposed tie can constrain the input and specify a Change at the
same time.

For convenience write $l=\log_2 L(N)$ and $a=\log_2 3$. For $N\geq5$ the
following table gives lower bounds, rounded up to integers. Each row follows by
solving the preceding inequalities for the indicated budget.

| Minimum sought    | At least                          |
| ----------------- | --------------------------------- |
| $R_{\min}(N;f,c)$ | $\max(0,H-f,(l-f)/2,(l-1-c-f)/a)$ |
| $F_{\min}(N;r,c)$ | $\max(0,H-r,H-1-c,l-2r,l-1-ar-c)$ |
| $C_{\min}(N;r,f)$ | $\max(1,H-1-f,l-1-ar-f)$          |

The one in the last row has a separate reason. At $t=2/5$ no pair of the three
protected inputs has separation $1/5$. At least one creation is unavoidable.
Also check conditions independent of the cost being minimized. For example if
$2r+f<l$, **no** creation budget suffices. The table gives necessary conditions.
An exact description of which triples suffice for GCD remains open here.

### 7.5 Can a single helper suffice if we allow unlimited Changes?

No, even on **one** input with the elementary vocabulary. Give the two arms
lengths 9 and 13. The answer is 1. The three original distances are 9, 13
and 22. If a single helper Y sufficed, the final answer would join Y to one of
the protected individuals Z at distance 1.

Look only at the last placement of Y. It could be its creation or its millionth
Change. Put Z at the origin of the input line. Let $a$ be the projection of the
unit vector from Z to Y onto that line, so $|a|\leq1$. For $0<t<1$ consider
another permitted drawing with candidate position

$$
Y_t=(ta,\sqrt{t-t^2a^2}).
$$

The second coordinate uses a perpendicular direction in a proof drawing. The
three protected individuals remain fixed. For a protected individual at signed
coordinate $x$ the new squared distance is

$$
|Y_t-x|^2=x^2+t(1-2ax).
$$

At $t=1$ these are exactly the old final squared distances. More generally write
every squared distance as $d^2+te$, taking $e=0$ for pairs of fixed individuals.
The base distance $d$ is one of $0,9,13,22$, and $|e|\leq1+2d$. The case $d=0$
is precisely ZY, with $e=1$.

Every elementary question compares two such expressions with multipliers 1 or 4.
At equal constant terms the sign of their difference is unchanged for all $t>0$.
At different constant terms the possible intervals do not overlap. For the
nonzero bases the unscaled lengths are within one of 9, 13 or 22 and doubled
lengths are within two of 18, 26 or 44. The intervals in increasing order are

$$
[8,10],\ [12,14],\ [16,20],\ [21,23],\ [24,28],\ [42,46].
$$

ZY and its double are at most two. This proves that **every** elementary answer
is unchanged. In particular the new drawing satisfies all the decisions imposed
in the last placement and gives every subsequent read the same answer.

If the last placement was a Change, choose $t$ different from the squared ZY
distance immediately before that Change. One of $1/2$ and $1/3$ always works.
The replacement really does change the system. No earlier placement refers to
the new position, and no protected individual has moved. Thus we can keep the
whole earlier execution. Yet ZY is now shorter than one and every other
separation exceeds one. No report can be correct.

Consequently $C\geq2$ on this input and every common creation budget through
$N\geq22$ must allow at least two. This strengthens the creation row of §7.4
even for algorithms allowed to leave the line. The use of ordinary and
half-distance questions for both reads and placements matters. The argument need
not preserve a different comparison taken as primitive.

A
[later argument at a seventh](search/README.md#where-the-creation-minimum-changes)
lowers the cutoff for this obstruction to seven. Together with the small
constructions there and the [two-helper construction](papers/two_helpers.md), it
gives the exact creation minimum for the elementary vocabulary. The minimum is
zero through size three, one for sizes four through six and two thereafter.

## 8. Constructing the input

### 8.1 Where did X come from?

Start with the two fixed endpoints A and B. Construct X at a specified fraction
$p/n$ of AB, in lowest terms. Only then require a pair with separation $1/n$ in
units of AB. Allow the procedure to retain designated roles from the
construction. For now allow any number of helpers. We start with no other
individuals. In particular we cannot appeal to a preexisting ruler. We must
force the specified betweenness and ratio by Similarity decisions. Starting
without even A and B would cost two more creations.

We ask for the cost of constructing **one specified input**. The choice of
fraction determines the finite prescription. For example, to make a quarter we
can say "bisect AB, then bisect the left half." An algorithm given a varying
request as data would also have to read it. We haven't supplied integers to the
solver of §2 or given the Observer an operation for placing X at a number.

With ordinary and half-distance questions the
[construction bound](../bounds/how_to_find_bounds.md#75-what-does-it-cost-to-construct-the-input)
gives on each straight construction run, for $h=\lceil\log_3 n\rceil$,

$$
R_{\mathrm{in}}+F_{\mathrm{in}}\geq h,\qquad C_{\mathrm{in}}+U_{\mathrm{in}}\geq h.
$$

Compare the second inequality with the $h-1$ of §7.2. Here we have to account
for the position of X itself. It would be a mistake to add the two bounds. The
construction may leave us with quite a different starting point for solving the
problem.

For example, take $p=1$. Whatever other individuals we have created, AX is the
answer. If the continuation knows this promise, every successful construction
can just report A and X. Conversely any combined procedure has to construct X.
The two tasks have exactly the same feasible budgets for reads, imposed
decisions and creations. The same argument works for $n-p=1$ with XB.

### 8.2 Can we supply just three individuals?

Suppose we insist on ending construction with exactly the stock of §2.1. No
action removes an individual. We could never have had a fourth, even
temporarily. Can we put X a quarter of the way along AB?

With just ordinary and half-distance questions the **only** interior position we
can force with three individuals is the midpoint.

Look at the last placement of X, whether by creation or Change. If there is no
tie involving this position, we can vary it slightly while preserving all strict
decisions and distinctness. Earlier positions stay as they were. So some tie
must hold. In a successful straight drawing the distances are $t,1-t,1$.
Equating two of these, possibly doubling one, leaves just three candidates
inside the segment,

$$
t=1/3,\qquad t=1/2,\qquad t=2/3.
$$

Now try the first third. Draw A at $(0,0)$ and X at $(1,0)$. Compare two choices
for B.

| B       | AX  | XB  | AB         |
| ------- | --- | --- | ---------- |
| $(3,0)$ | $1$ | $2$ | $3$        |
| $(1,2)$ | $1$ | $2$ | $\sqrt{5}$ |

Every ordinary and half-distance comparison gives the same answer. In both rows
$2AX=XB$ and $XB<AB<2XB$. But the second row is a right triangle. Rescale and
align the second drawing so that A and B agree with the original endpoints. We
can substitute this last position of X while keeping every earlier stage. If a
Change must move X, there are infinitely many such triangles with $2<AB<4$ in
the displayed units, so we can avoid its former position. The procedure cannot
guarantee the first third. Interchanging A and B excludes the other third. The
two decisions of §5.2 do force the midpoint.

This limitation concerns the elementary vocabulary. In
[Appendix A of the space paper](../../space/space_from_reason_alone.md#appendix-a-how-do-i-get-thirds-in-a-single-dimension)
the second decision for a third uses a nested Collection. With the elementary
questions we can instead create a midpoint H first and impose both ties
$A\sim_X(X,B)$ and $H\sim_X(X,A)$ as in that appendix. The first gives $XB=2AX$
and the second gives $XH=AX/2$. Since H is the midpoint of AB, the midpoint
identity gives $AB=3AX$. Thus X is between A and B at the first third. H remains
in the stock. The
[space formalization](../../space/formalized.md#36-proof-of-exact-thirds-paper-appendix-a-t5)
also shows how to work with three individuals by allowing a comparison of two
Collections at X. That question too lies outside the elementary vocabulary.

With arbitrary finite Collection comparisons available as imposed decisions,
§2.3 also lets us prescribe both $n\,AX=p\,AB$ and $n\,XB=(n-p)AB$. Together
these force the ratio and betweenness. Counting an entire nested comparison as
one decision would change the cost model.

### 8.3 When construction is the whole algorithm

Take an odd $p$ with $0<p<2^k$ and $k\geq1$. Allow helpers again. Bisect AB and
keep bisecting the half containing the requested position. The left and right
choices are fixed in the prescription. For $3/8$ the three new points in order
are

$$
M=1/2,\qquad Y=1/4,\qquad X=3/8.
$$

Report Y and X. The separation is $1/8$. We never have to move a point.

Why does this always work? Draw AB with length $2^k$. Each current interval has
vacant interior because all earlier points are endpoints or outside. While its
length exceeds two the midpoint is even, so the odd target $p$ lies strictly in
one half. The final interval has length two. Its midpoint is $p$ and its left
endpoint is $p-1$. Keep that endpoint designated. Its distance to X is one,
which is the greatest common measure since $p$ is coprime to $2^k$ and hence to
$2^k-p$.

At each bisection create a new individual and impose **both** ties of §5.2. The
first bisection establishes the first equal steps. Every subsequent one is
forced onto the same line by its endpoints. Thus construction alone and
construction followed by reporting the answer each use

$$
(R,F,C)=(0,2k,k),\qquad U=0,\qquad S=k+2,\qquad W=3k.
$$

How much of this work is necessary? Consider procedures using ordinary and
half-distance questions, without Change, that place one fresh individual at a
time. Require the imposed decisions for each placement to force it straight with
A and B before proceeding. We prove that **$3k$ is the exact minimum** in this
class.

First, each placement needs at least two imposed ties involving the new
individual. Hold the old individuals fixed. With no tie, a small displacement
away from their line preserves all strict decisions. With one tie, consider its
possible positions in a plane containing the line. Equal distances from the new
individual to two old ones give a perpendicular bisector. A fixed distance from
an old individual gives a circle of positive radius. A fixed ratio of two to one
to distinct old individuals also gives a circle, as we see by squaring and
completing the square. These exhaust the elementary ties. Each locus contains
points off the line arbitrarily near the intended position. Finitely many strict
decisions cannot exclude all of them. The plane is used here to exhibit another
consistent outcome.

Second, after $j$ placements every position in the normalized drawing is an
integer multiple of $1/6^j$. Initially A and B are at 0 and 1. On the line one
tie involving the new position gives an equation of one of the forms

$$
2a=b+c,\qquad 3a=2b+c
$$

up to relabeling, by §7.4 of the bounds paper. Solving for the new position
divides an integer combination of old positions by 1, 2 or 3. This proves the
claim by induction. To reach $p/2^k$ with $p$ odd we need $2^k$ to divide $6^j$,
so $j\geq k$. Hence $C\geq k$ and $F\geq 2k$. The bisections attain both lower
bounds with no reads.

The same construction gives an upper bound on the unrestricted minimum. The
proof of optimality uses the requirement on each placement. It gives no such
minimum for a procedure that can use intermediate triangles or Change.

### 8.4 Can the solution require more creations?

Keep the same request $3/8$. This time require construction to finish with
exactly five individuals at the following positions, all fixed thereafter.

$$
Y=-2,\qquad M=-1,\qquad A=0,\qquad X=3/8,\qquad B=1.
$$

Allow Change during construction. Use both ties of §5.2 for every midpoint and
reflection. After the three bisections, change M so that A is midway between M
and B, then change Y so that M is midway between Y and A. Both destinations are
vacant. Exactly three creations are necessary and sufficient to reach this
configuration by the stock count and this procedure.

No two of the five are an eighth apart. Even knowing every position, we must
create at least one more individual. One suffices. Bisect AB at the vacant
midpoint and report it with X. Thus the minimum creation count rises from three
to four. Even with Change allowed during construction in both examples, the
difference in the work left to do comes from where the helpers have to be when
construction ends.

### 8.5 How does the cost of construction bound the cost of solving?

Suppose the Observer could have put X there in a hundred actions, keeping every
point straight with A and B. How much work could it take to find the greatest
common measure?

First compare two separate tasks. In §8.1 we start with A and B and construct a
specified X. In §2 we are given just A, X and B, with the original promise of
commensurability. We compare the costs at the same fraction $p/n$. No action
discards the helpers from one task to start the other. We will follow an actual
construction into a solution in §8.6.

Use the elementary questions for construction. Suppose the construction has a
straight run, and on that run put

$$
Q_{\mathrm{in}}=R_{\mathrm{in}}+F_{\mathrm{in}},\qquad
K_{\mathrm{in}}=C_{\mathrm{in}}+U_{\mathrm{in}}.
$$

The first counts Similarity decisions and the second counts placements. By §8.1,

$$
n\leq 3^{\min(Q_{\mathrm{in}},K_{\mathrm{in}})}.
$$

Section 6 bounds the work of our solver by a constant times $\log n$, since
$n\geq2$. Substitution gives

$$
W_{\mathrm{run}}=O\bigl(\min(Q_{\mathrm{in}},K_{\mathrm{in}})\bigr)
=O(W_{\mathrm{in}}).
$$

Both counts separately bound the work of solving, up to a constant factor.
Indeed $Q_{\mathrm{in}}\leq W_{\mathrm{in}}$ and
$K_{\mathrm{in}}\leq W_{\mathrm{in}}$ because
$U_{\mathrm{in}}\leq F_{\mathrm{in}}$. There is no reason to add the two counts.
A single imposed tie can contribute to both. This bound also holds for the
cheapest qualifying construction. It does not bound how much an arbitrarily
inefficient solver might spend.

#### Is the linear dependence necessary?

Let $I(t)$ be the least worst-case unit work of a fixed prescription
constructing the particular fraction $t$ from A and B with elementary questions.
Require every placement to be straight with A and B. Allow helpers and Change.
Set $I(t)=\infty$ if no such prescription exists.

Test solvers on all reduced fractions with $I(t)\leq b$. Each solver still has
to work on the entire family of §2. It gets neither a construction history nor
the budget $b$. Limit the solver to a fixed stock $s\geq7$. Then the **minimum
worst-case work on this test set is $\Theta(b)$**.

The upper bound follows immediately from the preceding comparison. For the lower
bound put $k=\lfloor b/3\rfloor$, taking $b\geq3$. Every odd $p$ between 0 and
$2^k$ gives a different input $p/2^k$ that §8.3 constructs in $3k$ actions. That
gives $2^{k-1}$ test inputs. By §3.1 every one has to be isolated. Apply the
counting argument of §7.4 to just these inputs. Any simultaneous execution
budgets $r,f,c$ for reads, imposed decisions and creations must satisfy

$$
2^{k-1}\leq 3^r5^{1+(2+c)(c+f)}.
$$

This relates the construction budget $b$ to the three execution costs without
adding them. For unit work, apply §3.3 to the same set. A worst-case work bound
$w$ must satisfy

$$
2^{k-1}\leq 3^w5^{1+(s-1)w}.
$$

For example, replacing 3 by 4 and 5 by 8 gives the simple estimate

$$
b\leq \bigl(6+9(s-1)\bigr)w+14.
$$

This proves the lower bound even for solvers that use triangles. The
straightness condition here concerns how we measure the cost of supplying X.
Without a stock cap the same test set and §3.3 give a lower bound of order
$b^{2/3}$ and our upper bound remains linear.

### 8.6 What happens if we continue the construction?

Start with A and B and bisect toward A exactly $k$ times, with $k\geq2$. Call
the last point X. Keep every individual. In units of the answer the two arms now
have lengths $1$ and $2^k-1$.

First run the general solver of §§6.1–6.3 without using what the construction
established. The earlier marks all lie strictly inside AB. Section 6.1 puts all
new working positions outside AB, so these marks never obstruct a placement. The
following counts are exact for these two procedures.

| Count                 | Bisections | Subsequent execution |
| --------------------- | ---------: | -------------------: |
| Reads $R$             |        $0$ |               $4k-2$ |
| Imposed decisions $F$ |       $2k$ |               $8k+6$ |
| Creations $C$         |        $k$ |                  $6$ |
| Changes $U$           |        $0$ |               $4k-3$ |
| Unit work $W$         |       $3k$ |             $12k+10$ |

To see where the counts come from, follow one phase of §5.

1. Read the order of the two arms and place the first mark at scale one. This
   takes one read and one Change after setup.
2. The upward tests use scales $1,2,4,\ldots,2^{k-1}$. The last is the first
   whose double exceeds $2^k-1$. That takes $k$ reads and $k-1$ doublings.
3. The first downward pass reflects the long arm to $2\cdot2^{k-1}-(2^k-1)=1$.
   No further reflection is needed. We descend through $2^{k-1},\ldots,2$. At
   scale two the third test of §5.4 ties and returns the answer. This takes
   three reads on each of $k-1$ passes, one reflection and $k-2$ halvings.

Each doubling, reflection in the descent and halving takes two Changes,
including the return of the retired individual. Thus

$$
\begin{aligned}
R_{\mathrm{run}}&=1+k+3(k-1),\\
U_{\mathrm{run}}&=1+2(k-1)+2+2(k-2).
\end{aligned}
$$

Substitution in §7.3 gives the remaining entries. Eliminating $k$ gives

$$
\begin{aligned}
R_{\mathrm{run}}&=4C_{\mathrm{in}}-2,&
U_{\mathrm{run}}&=4C_{\mathrm{in}}-3,\\
F_{\mathrm{run}}&=4F_{\mathrm{in}}+6,&
C_{\mathrm{run}}&=6,\\
W_{\mathrm{run}}&=4W_{\mathrm{in}}+10,&
W_{\mathrm{combined}}&=5W_{\mathrm{in}}+10.
\end{aligned}
$$

Stock starts at two, reaches $k+2$ after construction and peaks at $k+8$ during
execution. The [execution check](check_construction.py) tests the counts with
every earlier mark present for $2\leq k\leq128$.

Now keep the fact that X was reached by always taking the half next to A. AX
fits once in the first arm and $2^k-1$ times in the second. We can report A and
X. The minimum additional work is **zero**. The combined work for this
continuation is $W_{\mathrm{in}}$ and the peak stock stays at $k+2$.

The factor four describes a particular solver. Section 8.5 concerns the worst
case over a family of independently supplied inputs. Neither forces the Observer
to rediscover what it already knows.

### 8.7 Do equal construction costs leave equal work?

We can keep even the requested fraction and all the action counts the same. Go
back to §8.4. Bisect three times to reach $3/8$ and change M to $-1$. There are
two ways to finish, each requiring one more Change with two ties.

- Put Y at the now vacant midpoint of A and B. Report X and Y immediately.
- Put Y at $-2$ as in §8.4. No pair is an eighth apart.

In both cases the construction uses $(R,F,C)=(0,10,3)$, makes two Changes and
leaves five individuals. Require all five to stay fixed after construction and
retain their roles. The minimum number of further creations is zero in the first
case and one in the second. Thus even the full list of construction counts and
the requested position of X do not determine the remaining cost. We have to say
which relationships and which information pass to the solver.

## 9. Verifying the GCD

### 9.1 What does the verifier receive?

Suppose AX and XB have lengths 6 and 10 in a proof drawing. Someone offers a
segment of length 1. It fits exactly six times in AX and ten times in XB. Should
we accept? No. A segment of length 2 also fits both. The verifier must accept 2
and reject 1, as well as rejecting a length such as 3 that doesn't fit both.

Use
[the verification task](../algorithm/the_cost_of_an_algorithm.md#37-what-does-it-cost-to-verify-the-goal)
with the same input promise as §2. The verifier receives A, X and B and a
proposed pair U,V of distinct individuals. It must accept exactly when UV is the
greatest common measure of AX and XB. The proposed length may even be
incommensurable with AB. There is no promise of straightness for U or V and no
bound on their distance from A.

Fix a constant $m\geq5$. Supply at most $m$ individuals, all designated and
protected. This includes the case of just the three inputs and the two proposed
endpoints, and permits fewer if roles overlap. The proposal names two of the
given roles. Thus proposing AX requires no new individual. Taking $m=9$ also
lets us check the entire arrangement left by §6. The verifier gets no history of
its construction. It may create and Change its own helpers.

We measure the worst case over $n\leq N$ and **all** admissible proposals. The
verifier has to work at every size. The Observer receives none of the numbers in
our example.

### 9.2 Can we check any proposed segment?

Recompute a greatest common measure PQ by §§5–6.3. Then compare PQ with UV. Two
difficulties have to be resolved before this is an algorithm. A supplied
individual might occupy a place we intended for a helper. And PQ and UV may have
no common endpoint.

#### Keeping the proposed answer fixed

Keep the six working roles of §6, including T. Allow a role to name a supplied
individual when the requested position is already occupied. Never change a
supplied individual.

For each requested midpoint, check the existing individuals other than the two
endpoints by the two midpoint questions of §5.2. For a reflection of J across K,
test whether K is midway between J and the candidate. Again omit the two
operands. At most one individual passes both tests.

When replacing a working role, release its previous assignment. The operands of
these placements always remain available in other roles. If the target is
occupied, assign its occupant to the role. Otherwise place an unused helper
there by Change or create one if none is available. In either case impose both
ties. Search the whole existing stock, including unused helpers, before placing
anything.

Why do six helpers suffice? At the moment of assignment at most five other
working roles are in use. If six helpers have been created, at least one is
available. A target never conflicts with a different active role or with A, X or
B, by §6.1 and the vacancy checks in §5. Reusing an occupant therefore gives
exactly the relationships the working roles require. In particular, when a role
using U is reassigned, U stays where it was.

All these choices use a bounded number of designated roles. With $m$ fixed we
can put the choices into the finite instructions. Which roles name the same
individual is known from the original designations and the assignments made by
the procedure. No identity test, coordinate lookup or search through an
unbounded history is needed.

#### Comparing the two lengths

If both pairs name the same two individuals, accept. If they share just one
endpoint, ask it to compare the other two. Accept on a tie.

For disjoint pairs obtain the following three midpoints, reusing occupants by
the same tests as above and creating any missing ones.

$$
H=\operatorname{mid}(P,U),\qquad
J=\operatorname{mid}(Q,U),\qquad
K=\operatorname{mid}(P,V).
$$

In every drawing,

$$
HJ=PQ/2,\qquad HK=UV/2.
$$

For instance, subtracting the two midpoint vectors for H and J cancels U.
Neither J nor K can coincide with H because both segments are nonzero. If both
searches selected the same individual for J and K, accept. Otherwise ask H to
compare J and K and accept exactly on a tie. Thus the decision works wherever
the proposed segment lies. The proof uses vectors. The verifier uses only the
two elementary questions.

### 9.3 What does verification cost?

Let $R$ and $U_{\mathrm{s}}$ count reads and Changes in the original solution on
this input. It requests $P_0=6+U_{\mathrm{s}}$ placements. With subscripts $v$
for the verifier, we obtain

$$
\begin{aligned}
R_v&\leq R+2(m+4)P_0+6(m+6)+1,\\
F_v&\leq 2(P_0+3),\qquad C_v\leq9,\qquad U_v\leq P_0,\\
S_v&\leq m+9.
\end{aligned}
$$

During recomputation at most $m+6$ individuals exist. Omitting the two operands
leaves at most $m+4$ candidates per search. Before the last of the three final
placements there are at most $m+8$ individuals. Each search costs at most two
reads per candidate. The last comparison costs at most one more read. Section
6.3 now gives $O(\log N)$ work for fixed $m$, on incorrect proposals as well as
correct ones. Sequential execution gives the same upper bound on depth. The
stock estimate is an upper bound.

The [execution check](check_verification.py) tests nine proposals for each
ordered pair of integer arm lengths from 1 through 32. They include occupied
working positions, segments at right angles to the input, an incommensurable
length and the full result of §6. It checks the verdict, preservation of every
supplied individual and the bounds above.

### 9.4 Could checking be much cheaper than finding?

Try the same proposal on every input. Offer **AX itself**. For the reduced input
$t=p/n$, AX is $p$ copies of the answer. It is correct exactly when $p=1$.
Consequently the verifier must accept on all $N-1$ inputs

$$
t=1/2,1/3,\ldots,1/N.
$$

How can these inputs force work? Fix an accepting run. Wherever its record can
be realized on a promised input, the same procedure must still accept. So on
this record AX itself is a correct output segment. Its length in the normalized
drawing is $t$, continuous and positive near the recorded input. By §3.1 there
are promised inputs arbitrarily close on either side on which AX is too long. An
accepting record must isolate the input by exactly the argument of §3. No
supposition about the length of a rejecting run was needed.

Apply §3.3 to these accepting records, which start with only three individuals.
With work bound $w$ and stock bound $s$ we get

$$
N-1\leq 3^w5^{1+(s-1)w}.
$$

Without a stock bound the same reduction of the drawings gives
$w=\Omega((\log N)^{2/3})$. In particular, **for any fixed stock cap of at least
$m+9$, the minimum worst-case verification work is $\Theta(\log N)$**. For
proposals using only the given three roles and up to two new endpoints, fourteen
individuals suffice. This comparison of orders leaves the exact costs of finding
and verifying open. It gives no reason to charge for both when only the answer
was requested.

### 9.5 Is it easier to check just that a length fits both arms?

Keep $n=2$ forever. Draw A, X and B at 0, 1 and 2. Supply one more individual Y
between A and X, and propose AY of length $y$. It is a common measure of the two
unit arms exactly when

$$
y=1/j\qquad\text{for some integer }j\geq2.
$$

Every one of these infinitely many proposals must be accepted. Between two of
them there are proposals that must be rejected. In contrast, none of these
shorter lengths is the greatest common measure.

We can check each of these proposals in finite work. Start with A and Y and
extend by equal steps using the two midpoint ties. Test whether the next
individual is X by asking the two questions before placing it. More generally
check for an occupant among the supplied individuals and reuse it. Each new
position is beyond the previous ones. Stop on reaching X or passing it. To
distinguish the sides, a point D beyond A in this direction is past X exactly
when A favors X over D. Each step has positive length, so this procedure
terminates on each proposal in this example.

Suppose work were bounded by $w$ even on just the accepted proposals. There are
at most $3^w$ stopping records of read answers. For each record draw the fixed
three points as above and use $y$ as the one varying coordinate. With four
supplied individuals and at most $w$ placements, $w+3$ dimensions suffice for
every stage. There are at most $1+(w+3)w$ variables in the equations of
[§8 of How to Find Bounds](../bounds/how_to_find_bounds.md#82-the-equations-for-a-record).

At each accepting realization the strict conditions persist in a neighborhood.
On the tie equations in that neighborhood, $y$ must be locally constant. Indeed
we can choose the neighborhood so the only reciprocal of an integer near the
original $y$ is $y$ itself, and the verifier must reject every other length
there. By the counting lemma in that section, all the records together therefore
accept at most

$$
3^w5^{1+(w+3)w}
$$

different values of $y$. This contradicts the infinite list.

Thus even with four supplied individuals **no function of the original input
size alone bounds the work of checking common measure**. The proposed length can
encode an arbitrarily large number of repetitions. For the greatest common
measure the verifier can compute one target length and compare the proposal
directly. It need never count those repetitions.

## 10. What have we minimized?

Section 9 measured an independent check of a proposed answer. Return now to
finding the answer on the supplied inputs of §2. Let $W^*(N)$ be the minimum
worst-case work with Change. Let $W_s^*(N)$ require peak stock at most $s$
throughout. Combining §§3 and 6 gives, for sufficiently large $N$ and some
positive constants $c$ and $C$,

$$
\begin{aligned}
W_s^*(N)&=\Theta(\log N) &&\text{for each fixed }s\geq7,\\
c(\log N)^{2/3}&\leq W^*(N)\leq C\log N.
\end{aligned}
$$

The work lower bounds also apply if we remove Change. The logarithmic
construction uses Change. The subtractive procedure needs no Change and gives a
linear upper bound in that case.

What would a faster algorithm have to do? A stock of $S$ individuals admits a
drawing in dimension at most $S-1$ at each stage. By the bound of §3.3,
worst-case work $w$ and worst-case stock $S$ on the same test set satisfy

$$
w\bigl(\log 3+(S-1)\log 5\bigr)\geq \log(N-1)-\log 5.
$$

Any algorithm with work growing strictly slower than $\log N$ would therefore
need unbounded stock. By §3.3 no fixed dimension could suffice to draw one of
its runs on every input. This is a consequence for the drawings, independent of
what the Observer knows.

The [Lean checks](lean/README.md) cover the small outputs in every interval, the
connected-set argument, preservation of the GCD during descent and the
arithmetic behind the phase estimates, and the trade-offs in §7.2 given the
pivot system. For §§6.6–6.8 they check the two arithmetic executions and their
logarithmic bounds, the special families and the price comparisons. For §7.5
they check the planar replacement and preservation of the comparisons. The
translation between roles and placements is in the text. They also check the
comparison table of §8.2, the two-tie midpoint rule and the arithmetic of §8.3.
The argument that one imposed tie allows a point off the line is in the text.
For §§8.5–8.6 the checks cover the budget inequalities given the counting
bounds, the scale tests and the action totals. The checks for §9 include the
comparison of segments by midpoints and the isolation arguments on connected
sets. The management of the six working roles and the application of the
counting bounds to verifiers are in the paper. The
[bounds project](../bounds/lean/README.md) checks the determinant and
denominator estimates. The geometric argument that produces the pivot system
from a run is in the paper.

For the supplied inputs, the stock is always three. What varies without bound is
how many copies of the answer fit between the endpoints. When we construct the
input, the very steps that put X in place can give us one of those copies.

### 10.1 Can a change of representation make the GCD cheaper?

Suppose someone gives us A, X and B together with two designated individuals
known to be one greatest common measure apart. Finding a pair now takes no work
at all. What did it cost to supply this better representation?

Apply the
[method for comparing representations](../representation/the_cost_of_representation.md#81-what-are-we-trying-to-minimize).
Hold the starting point fixed. Begin with just A, X and B as in §2. Allow one
procedure to prepare another representation, then solve using it and return a
pair in the sense of §2. The original three must stay fixed. Preparation can
create and Change helpers, and the solver can use any of the information the
procedure is entitled to retain. Include any work needed to turn the result back
into the required pair.

Write $P$ for the work of preparation and $E$ for the rest on one run. The
combined procedure is a competitor for the original problem. Conversely, any
original solver can leave the representation alone and begin immediately. Thus
at a common stock cap $s$,

$$
\min_{\text{preparation and solution}}\ \sup_{\text{runs through }N}(P+E)
=W_s^*(N).
$$

The equality assumes we allow the original representation. If we require a
particular conversion, the right side is still a lower bound. It also applies if
we separate the stages and require the solver to start afresh, provided the
combined procedure can supply everything promised to it. No helper disappears at
the boundary.

Thus for fixed $s\geq7$ the original three-point input is **optimal in order of
combined work**. The procedure of §6.6 attains $\Theta(\log N)$. We haven't
proved it has the best constant. And we can move all that work into preparation.
Run §6.6 and retain its two output roles with the promise in the opening
example. Reporting the pair then takes zero further actions.

### 10.2 How much preparation would a faster solver require?

Let $p$ and $e$ be worst-case limits on preparation and subsequent work through
size $N$. Section 7.1 counts $L(N)$ different input positions. The composed
procedure must isolate every one. By §3.3,

$$
L(N)\leq 3^{p+e}5^{1+(s-1)(p+e)}.
$$

For example, taking logarithms to base two and using $3<4$ and $5<8$ gives

$$
p\ \geq\
\frac{\log_2 L(N)-3}{2+3(s-1)}-e.
$$

We used $p+e$ as an upper bound on the work of any one run. We needn't assume
that the two worst cases coincide. Since $L(N)$ grows quadratically, under a
fixed stock cap a solver using $o(\log N)$ work after preparation requires
$\Omega(\log N)$ work in preparation. Conversely, preparation costing
$o(\log N)$ leaves $\Omega(\log N)$ work to do in the worst case.

We can also test budgets without adding unlike actions. Give the stages
respective limits $(r_0,f_0,c_0)$ and $(r_1,f_1,c_1)$. Write $r=r_0+r_1$,
$f=f_0+f_1$ and $c=c_0+c_1$. Apply §7.4 to the whole history. Every such choice
must satisfy

$$
L(N)\leq 3^r5^{1+(2+c)(c+f)}.
$$

This condition holds without imposing a separate stock cap or requiring the
working points to stay on the line. Neither argument proves that a particular
representation supplied for free would require logarithmic work to use.

### 10.3 Can we prepare once for many independent checks?

In §9 we paid for a fresh verification. Now let the Observer prepare once
**before learning which pairs will be proposed**. Use the same supplied
individuals as in §9.1, at most $m$ with $m\geq5$ fixed. Each of $k\geq1$
readers gets a proposed pair from the original designated roles. Repetition is
allowed. Every reader must check its proposal independently from the prepared
arrangement. Readers can only read. They receive no history or verdict from
another reader.

Keep the entry roles fixed for each list of supplied individuals. The
preparation may put an answer into a relationship. It cannot choose between
different starting instructions for a reader to signal that answer. The readers
can rely on the stated guarantees of a preparation that we perform and charge
for.

For a sufficiently large fixed stock cap, the minimum worst-case work for
preparation and all $k$ checks together is

$$
\Theta(\log N+k).
$$

#### Preparing the answers

There are at most $M=m(m-1)/2$ possible unordered pairs. Run the recomputation
of §9.2 once. Compare its result PQ with each possible pair by that section's
midpoint procedure. Remember each verdict in a separate continuation of the
preparation. The list is bounded in advance by $M$.

Keep the supplied individuals and PQ fixed during the comparisons. The six
helpers of recomputation and three further individuals suffice. After each
comparison release the three midpoint roles. For the next comparison search for
occupants as in §9.2. For a vacant midpoint, Change an available helper or
create one. At most two earlier midpoints of that comparison and the six working
roles have to be retained. No comparison needs more than nine helpers in total.

Now the preparation can release all its working roles. Assign one distinct
helper to each pair, creating the additional ones needed. For each impose a
preference for A if the pair was correct and for B otherwise. We may reuse
existing helpers by Change. Either strict preference permits vacant positions
regardless of where the other individuals are. The table can use fixed roles
indexed by the supplied pairs. The procedure has only finitely many assignments
and verdicts to distinguish since $m$ is fixed.

Each reader asks its designated helper which anchor it favors. Thus
$m+\max(9,M)$ individuals suffice. The recomputation costs $O(\log N)$, the
comparisons and writing cost bounded work for fixed $m$, and the readers use $k$
reads. All $k$ reads can occur in one layer.

The [execution check](check_verification.py) builds eight such tables for each
of 1,024 pairs of arm lengths. It checks every pair of supplied roles against
the numerical GCD, verifies that the original individuals stay fixed and checks
both stock bounds.

#### Why every preparation has to pay

Restrict the tests to just A, X and B and let everyone propose AX. Each reader
must make at least one read. Its first instruction would otherwise give a fixed
verdict even though AX is correct at $t=1/2$ and wrong at $t=2/3$. This uses the
fixed entry convention above.

If the combined work is at most $B$, preparation and the first reader together
cost at most $B-(k-1)$ on these tests. Together they are an ordinary verifier
for AX. Apply the accepting-record argument of §9.4 to $t=1/2,\ldots,1/N$. With
$w=B-(k-1)$ we obtain

$$
N-1\leq 3^w5^{1+(s-1)w}.
$$

Thus we must pay for logarithmic work as well as the remaining $k-1$ reads. This
proves the asserted order. The construction also attains the minimum possible
worst-case work of one read per fresh check.

The trust in the preparation matters. If the person proposing a pair also
supplies an unverified individual favoring A, that preference alone proves
nothing about the proposed length. The procedure above earned the guarantee by
comparing the lengths itself.

### 10.4 Can a finite list of algorithms preserve every execution budget?

Suppose I am willing to spend a great many placements on one particular input if
I can finish with a single read. You might want that same saving on a different
input. How many GCD algorithms must we keep so that whenever any algorithm can
meet our requirements, one on the list can meet them?

Return to the three supplied individuals of §2. Allow Change, with no stock cap.
Use ordinary and half-distance questions, charging for the elementary actions of
any compound procedure recursively. Each algorithm must solve the whole task. We
can set a different limit on each of $R,F,C$ at each reduced pair $x=(a,b)$.
These are requirements on the execution. The Observer receives neither the
integers nor a table of limits.

The **profile** of a solver gives the three worst costs at each $x$, taking the
supremum separately for each action over all permitted runs. An unbounded cost
gets the value $\infty$. One profile meets another's budget when it is no more
expensive in every entry. The **frontier** consists of the attainable profiles
for which no entry can be improved without worsening another. A list
**suffices** if it meets every attainable budget. As
[The Cost of Representation](../representation/the_cost_of_representation.md#114-what-if-we-have-infinitely-many-requirements)
explains, with infinitely many entries we must also ask whether every attainable
budget has a frontier profile below it.

**No finite list suffices.** In fact this holds even if the only requirements we
keep are which inputs must finish with one read.

#### How to save reads on any one input

Choose a pair $y=(p,q)$ in lowest terms when writing the procedure. For example,
choose $(3,5)$. Starting at X, lay off five copies of AX toward A and three
copies of XB toward B. The first copy on each side is already there. Reflect X
across A for the next left endpoint, then A across that endpoint and so on. On
the other side start by reflecting X across B. Every new position lies beyond
all earlier ones on its side. The two ties of §5.2 force each reflection.

Ask X which of the two outermost individuals it favors. On a tie, five copies of
AX equal three copies of XB. We now know exactly which way each subtraction in
§4 will go. The successive pairs are

$$
(3,5)\longrightarrow(3,2)\longrightarrow(1,2)\longrightarrow(1,1).
$$

Carry out those three interior extensions and return either final arm. All three
directions were fixed in the prescription. On either strict answer, start §4 on
the original A, X and B, asking its usual questions. All the extra individuals
are outside AB, so neither continuation can run into them.

In general lay off $q$ copies on the left and $p$ on the right. The test ties
exactly when $qa=pb$, which for reduced pairs means $x=y$. Write $j(x)$ for the
number of extensions in §4 and put $u_y(x)=p+q-2+j(x)$. The first two rays take
$p+q-2$ creations. Each interior extension takes one more. The exact execution
profile of this solver is

$$
(R,F,C)_y(x)=
\begin{cases}
(1,2u_y(x),u_y(x)) & x=y,\\
(j(x)+2,2u_y(x),u_y(x)) & x\ne y.
\end{cases}
$$

For $(3,5)$ the tie costs $(1,18,9)$ including all placements. Section 4 alone
costs $(4,6,3)$ there. Saving reads can increase work.

#### Why the same solver cannot do this everywhere

For any fixed solver let $H$ consist of the inputs on which **every** run uses
at most one read. Before the first read the instructions are fixed. If the
solver stopped without a read anywhere, it would stop with the same bounded work
everywhere. Section 3.3 rules this out. Thus the minimum number of reads at each
individual input is exactly one.

Each of the three possible first answers fixes the instructions up to stopping
or reading again. Take $w$ to be the largest work of the continuations that stop
without another read, including the work through the first read. If there are
none, $H$ is empty. Otherwise each input in $H$ admits a run of work at most
$w$. At most $w$ placements occur and $2+w$ dimensions suffice to draw each
stage. By §3.3 every finite subset of $H$ has size at most

$$
3^w 5^{1+(2+w)w}.
$$

So $H$ is finite, even for a solver that allows helpers off the line or leaves
choices in their placement. A finite list covers only a finite union of these
sets. Choose $y$ outside it. The solver written for $y$ meets a budget that the
whole list misses.

### 10.5 How large is the frontier through size N?

Keep a separate triple for **each** input of size at most $N$. Taking the
maximum of each cost over those inputs, as in §7.4, would lose the difference
between saving reads at one input and saving them at another.

**The frontier is finite for each $N$, and its size tends to infinity.**
Finiteness follows from the finite number of entries. By the
[finite product argument](../representation/the_cost_of_representation.md#112-which-choices-have-to-be-kept),
there are only finitely many minimal profiles and every attainable budget has
one below it. To prove growth we must rule out the possibility that a different
short list suffices at each larger cutoff.

#### How far can a saving extend?

Fix an integer $b$. Consider all solvers that, on at least one input, can
guarantee one read, at most $b$ imposed decisions and at most $b$ creations. Let
$D_b$ be the union of their sets $H$. The other inputs in $H$ need have no limit
on placements.

Even this union is finite. The actions before the first read are the same on all
inputs to a particular solver. They include at most $b$ creations and $b$
imposed decisions. Name individuals in order of creation after A, X and B. There
are at most $3+b$ names. An elementary question has two possible forms and uses
three names. We can list the at most $2b$ actions, recording which decisions go
together in a placement, which individual is placed, the imposed answers and the
order of any layers. Record the first question as well. This gives only finitely
many possibilities. Fixed transfers of roles can be replaced by the names they
designate. If a layer already asks several questions, the solver cannot qualify.

For each such beginning, the input determines a set of possible first answers. A
later instruction cannot exclude an inconvenient outcome of an earlier
placement. The solver has to work on every outcome. Mark which of the three
answers lead to stopping without a second read. An input belongs to $H$ exactly
when **all** its possible answers are marked. Thus only finitely many different
sets $H$ occur, however much work the solver does after its first answer. Each
is finite by §10.4. This proves the assertion about $D_b$.

#### Incompatible budgets

Pick any $y$. At that input require the triple $(1,2u_y(y),u_y(y))$ or better.
Leave every other input unrestricted. Any solver meeting this budget has $H$
contained in $D_{2u_y(y)}$. Choose the next input outside that finite set and
repeat, avoiding the union of all sets so far. There are always more reduced
pairs, for example $(1,j)$ with $j$ a positive integer.

This gives as many individually attainable budgets as we please, no two of which
one solver can meet. Once $N$ includes the chosen inputs, each budget has a
minimal profile below it and these profiles must be distinct. This holds for
every larger cutoff as well.

### 10.6 Is there an infinite frontier for one-read requirements?

We can ask an exact question across **all** sizes at once. At any inputs we
choose, insist on one read and set individual limits on the imposed decisions
and creations there. Elsewhere require only correctness. Record $(F,C)$ on $H$
and $(\infty,\infty)$ everywhere else. This keeps the cost of the placements
used to save reads.

**There are infinitely many minimal profiles for these requirements, and every
attainable budget has one below it.** To see this, start with a solver that
succeeds with one read somewhere. Bound both its other costs there by some
finite $b$. Such a bound exists because each stopping continuation has fixed
finite work. Every competitor that matches or improves this profile must succeed
there within the same limits. All their sets $H$ therefore lie in the **same
finite set** $D_b$.

Minimize among those competitors on the finitely many entries in $D_b$. Outside
it every competitor has the same entry $(\infty,\infty)$. Thus the minimal
profile we found is undominated even when compared on all inputs. If the
original solver never finishes in one read, we can start instead with any solver
from §10.4. This proves coverage. Finitely many minimal profiles would now give
a finite sufficient list, contrary to §10.4.

For the full triples on all inputs a competitor could still improve the costs on
inputs requiring two or more reads. The argument with $D_b$ leaves those entries
uncontrolled. We have ruled out a finite sufficient list for the full task
without assuming that a minimal improvement always exists.

The [Lean checks](lean/README.md) cover the test, both continuations, the cost
formula and the frontier arguments. They use the count of §3.3 and the
description of a first read above. The passage from geometric runs to those
records is in the paper.

### 10.7 What if we allow any fixed number of reads?

Pick any positive integer $k$. Keep the full triple at each input where the
solver guarantees at most $k$ reads. Put $(\infty,\infty,\infty)$ everywhere
else. We still require the solver to finish correctly everywhere. This lets us
specify budgets on any inputs we like, provided each specified read limit is at
most $k$. There is no limit on the sizes of those inputs.

**For each $k$ the frontier is infinite and covers every attainable budget.** In
fact, in any sequence of solvers in which no entry gets worse, the entire
profile seen this way eventually stops changing. The point is that one stage
suffices for **all** inputs at once.

#### What can one stopping record tell us?

For each solver keep its stopping records with at most $k$ reads. Include the
actual instructions and answers from the start through stopping. A record stands
for all the permitted outcomes of its placements. There are at most $3^k$
records. The answers determine the instructions, and a stopping sequence of
answers cannot begin a longer one.

For a fixed $b$, only finitely many different records with each of the three
costs at most $b$ are possible across all solvers. As in §10.5, number the
individuals in creation order and write down the elementary actions, their
grouping and the roles returned. There are at most $3b$ actions on at most $3+b$
individuals. Instructions for unused branches need no place in this record.

Suppose a solver has a retained entry at $x$ with all costs at most $b$. Every
run there ends in one of its bounded records. If another solver contains all of
those records, its triple at $x$ must be identical. Follow the instructions up
to each read. With the same placements, exactly the same answers are possible.
Every possible continuation at $x$ is included, since the first solver has to
handle all of them. This also explains why recording only one favorable run
would be insufficient.

#### Why improvements stop

Take a sequence in which entries never get worse. Choose a largest set of
records that occur together at infinitely many stages. Such a set exists. The
empty set qualifies and the number of records is bounded by $3^k$. Keep just
those infinitely many stages for a moment. Any record outside the chosen set can
occur only finitely often among them, by maximality.

Start at the first kept stage. Suppose some entry improved at any later stage,
possibly by coming within $k$ reads for the first time. Its new costs are
finite, since there are only finitely many possible stopping records there.
Choose $b$ bounding all three. At every subsequent stage that entry still fits
within $b$.

Now go far enough along the kept stages that all records within $b$ outside the
chosen set have disappeared. There are only finitely many to exclude. The first
kept solver contains every bounded record used here. Its costs on this input
must therefore be identical, contradicting the improvement.

There can be no infinite sequence of strict improvements. Hence every attainable
budget has a minimal profile below it. A finite frontier would now supply a
finite list covering even the one-read requirements, contrary to §10.4.

This proves something about improving **full** profiles too. For each fixed $k$,
eventually any remaining strict improvement must be on an input that **still
needs more than $k$ reads after the improvement**. The argument gives a stage
for each $k$. It gives no common stage for all $k$.

### 10.8 How must the three costs vary together?

Give a single solver different limits $R_x,F_x,C_x$ on different inputs $x$. For
every finite set $T$ of these inputs we must have

$$
\boxed{\displaystyle
\sum_{x\in T}
\frac{1}{3^{R_x}\,5^{1+(2+C_x)(C_x+F_x)}}\leq 1.}
$$

An unbounded entry contributes zero. This holds with arbitrary permitted
placements, including those off the line. It applies to every frontier in
§§10.5–10.7. We may leave all untested inputs unrestricted. Equal limits at
every input through $N$ give back the first bound of §7.4. With different
limits, an expensive run elsewhere cannot hide a whole group of cheap runs.

#### Why the sum is bounded

Choose one run per tested input. Group them by the complete sequence of read
answers. Give a stopping sequence of length $r$ weight $3^{-r}$. The weights of
the distinct sequences sum to at most one. Indeed, extend each to all strings of
length equal to the longest one. Their extensions are disjoint and each group
occupies exactly that fraction of all strings.

For a given sequence let $f,c$ count imposed decisions and creations **through
the last read**. The number of distinct input shapes reaching this sequence is
at most

$$
5^{1+(2+c)(c+f)}.
$$

Why can we leave out the placements after that read? By §3.3 the entire stopping
record admits only finitely many input shapes. Every permitted outcome through
the last read must admit the prescribed continuation, which asks nothing
further. Thus the beginning through the last read already admits only finitely
many promised shapes. In the proof drawing its input coordinate must be locally
constant on the zero set of its ties. Otherwise a connected piece arbitrarily
near the run would supply an interval containing infinitely many promised
shapes, by the
[local argument in the bounds paper](../bounds/how_to_find_bounds.md#83-counting-locally-constant-values).
All strict conditions persist nearby. Apply the lemma there with at most $c+f$
placements in at most $2+c$ dimensions.

Divide the sequence's weight by this bound on how many inputs it can serve. Each
such input contributes at most that share in the displayed sum, since its three
budgets cover the costs through the last read. Adding the shares proves the
inequality. This necessary condition leaves open which placements realize a
proposed profile.

### 10.9 Who pays for a one-read answer?

Suppose the solver guarantees one read on a particular input $y$ of size $n$.
Every input pays for all the decisions before that question. We can bound this
common expense even if the solver does most of its work after the answer.

If a run at $y$ is straight through the first read, then on **every** input $x$

$$
F_x\geq \lceil\log_3 n\rceil-1.
$$

Indeed the argument in §10.8 isolates $y$ by the first read. Apply the
straight-line determinant argument of §7.2 just to this beginning. With $f$
imposed decisions before the read there are at most $1+f$ ties, so
$n\leq 3^{1+f}$. The same $f$ decisions precede the first read everywhere. For
example, guaranteeing one read on such an input of size 729 costs at least five
imposed decisions even when the two arms actually turn out to be equal. Creating
more individuals cannot remove that requirement.

#### What if the helpers leave the line?

For any fixed $b$, beyond some size every solver guaranteeing one read there
must spend **more than $b$ imposed decisions on every input**, with no limit on
creations. Here we get no explicit logarithmic rate.

To see why, consider any stopping sequence with at most $q$ elementary decisions
through the last read, counting both reads and imposed answers. A tie involves
at most three positions. For a changed individual count the position at the
relevant stage. The equations use at most $3q$ positions besides the inputs. In
a common drawing of the run these positions and the input line span at most
$1+3q$ dimensions. Vary them just in that span, holding all unmentioned
positions fixed. Unchanged positions that appear several times still share their
coordinates. All strict conditions, including vacancy, persist under
sufficiently small variations.

We have at most $1+(1+3q)3q$ variables including the input coordinate. Number
the positions in order of first use. There are only finitely many systems of at
most $q$ tie equations on them in the elementary vocabulary. The locally
constant values lemma used in §10.8 gives only finitely many input coordinates
for each system. Thus **across all algorithms** there are only finitely many
shapes that can finish reading within $q$ decisions, however many unmentioned
individuals were created. If some input paid at most $b$ imposed decisions, the
one-read input would belong to this finite set for $q=b+1$.

In particular, $R+F$ must grow without bound as the size of the input grows,
even if we minimize $R+F$ separately at each input and put no limit on
creations. This conclusion uses the elementary vocabulary. It would lose its
proof if a single decision could contain an arbitrary Collection expression at
unit cost.

#### Can the common expense be kept logarithmic?

Yes. Write the target as $y=(p,q)$ and let $k=\lceil\log_2(p+q)\rceil$. Instead
of extending the arms as in §10.4, mark the fraction $q/2^k$ of XA starting at
X, and $p/2^k$ of XB starting at X. Compare these marks from X. The common
factor cancels and the tie test is exactly the same.

Here is how to prescribe a mark at $m/2^k$ along one arm. Reduce the fraction to
odd numerator and denominator $2^j$. Start at X. Take the $j$ binary digits of
that numerator, including any leading zeros, in order from least to most
significant. For a one, put the next mark midway between the current mark and
the outer endpoint. For a zero, use X as the other endpoint. These are fixed
instructions written for the target. The Observer never reads a digit. For
example, five eighths takes the successive positions one half, one quarter and
five eighths.

The first digit is one. Each subsequent midpoint takes the fraction $z$ to $z/2$
or $(z+1)/2$. Its reduced denominator doubles, so the position is new. Alternate
two helpers on each arm, creating them on first use and applying Change
thereafter. Each midpoint costs two imposed decisions. The test uses at most
four creations and $4k$ imposed decisions before its one read.

Leave the marks strictly inside the two arms. Section 6 uses only exterior
working positions, so its construction is still available. On a strict answer
run it as written. On a tie execute just its placements and return the roles
prescribed by its run on the target. As in §10.4, every branch on that run is
known when writing the solver.

Thus one read on $y$ is attainable with at most ten creations in total and
$O(1+\log n)$ imposed decisions there. For straight beginnings the least common
setup cost in imposed decisions is $\Theta(\log n)$ as $n$ grows. The upper
bound uses Change. Neither the test nor the continuation requires a number or a
reference frame supplied with the input.

The [Lean checks](lean/README.md) cover stabilization, the joint sum, the bounds
from the tie equations and the midpoint test. The paper supplies the passage
from runs to records and the geometric isolation arguments.

### 10.10 Can a budget pass the inequality and still be impossible?

Require $(R,F,C)\leq(1,0,0)$ at both $1:1$ and $1:2$. Put no limits anywhere
else. Each input contributes $1/15$ to §10.8, so the sum is $2/15$. We can even
meet either requirement by itself. For the first, compare AX with XB. For the
second, compare AX with half of XB. On a tie return AX. On a strict answer
continue with §4.

Now consider $2:3$. Its three available lengths are two, three and five copies
of the answer. The solver must eventually create another individual. Yet
**whatever first question we ask, this input gives the same answer as at least
one of the two budgeted inputs**. That answer would require the solver to stop
immediately. No single solver can meet both requirements.

Here is why the answers must coincide. Draw A at zero, B at one and X at $t$.
The available distances are $t,1-t,1$. As in §8.2, each nonconstant elementary
question compares $t$ with just one of

$$
L=1/3,\qquad M=1/2,\qquad H=2/3,
$$

possibly reversing the two strict answers. Each comparison is available by
asking X about the arms, using half of one arm where necessary. The position
$2/5$ lies strictly between L and M. A question cutting at L groups it with M,
one cutting at M groups it with L, and one cutting at H groups all three
together.

The sum counts how many inputs a history could accommodate. It loses which
inputs the available questions can separate.

### 10.11 When do the read limits alone decide the answer?

Suppose that at **each** budgeted input either $C_x=0$ or $F_x=0$. We may choose
a different restriction at each input. The solver is still required to be
correct on all inputs.

There is an exact test. Every budgeted input must be L, M or H. Give an
unbudgeted column an infinite read allowance. The three read allowances must
cover at least one whole row of this table, entry by entry.

| First question and next choice |  L |  M |  H |
| ------------------------------ | -: | -: | -: |
| M first                        |  2 |  1 |  2 |
| L first, then M                |  1 |  2 |  3 |
| L first, then H                |  1 |  3 |  2 |
| H first, then L                |  2 |  3 |  1 |
| H first, then M                |  3 |  2 |  1 |

For all inputs through size three the least common read allowance with no
creations is two. More surprisingly, $(1,2,2)$ is impossible while $(2,1,2)$
works. In the first case L must be tested first, leaving M and H on the same
branch. The one remaining question cannot test both. In the second case a first
test at M separates L from H.

This rules out **every** exact test of the form

$$
\sum_{x\in T} g(r_x,f_x,c_x)\leq K
$$

with the same function $g$ at each input and a threshold fixed for the test set.
Set all placement allowances to zero in these two examples. Exchanging two read
allowances preserves the sum for any $g$. It changes whether a solver exists.
The same obstruction applies to any test that keeps only the unordered list of
triples.

#### Why free placement choices cannot help

Without a creation there are only the original three individuals. Without an
imposed decision, the solver might create many helpers. It has to succeed even
if the first lies at 10, the second at 100 and each subsequent one ten times as
far from A as the last. These are possible outcomes in the proof drawing. Use
the same choices at every input as long as no decision has been imposed.

In any ordered triple that involves a helper the right gap exceeds twice the
left gap. Thus every ordinary or half-distance answer on that triple is fixed by
the order of the roles, which is known. No length involving a helper can be the
answer, since it exceeds AB. On this family of runs we may delete all those
reads and follow their fixed continuations. No Change can occur on a budgeted
run, since it requires both a helper and an imposed decision.

#### Why exactly these five rows?

Between successive cuts all answers on the original three individuals are
constant. In the four open intervals, from left to right, take the respective
witnesses $2:5$, $2:3$, $3:2$ and $5:2$. None has its answer among the three
original distances. Any other input in the same interval gives exactly the same
answers. The solver cannot stop there under the stated restriction.

At a cut it must actually test that cut. Otherwise the answers so far also hold
in a neighboring open interval. The same witness argument applies. Once the cut
is tested, a tie lets us return the shorter arm immediately, or either arm at M.

Discard repeated tests and questions whose answers are already fixed. Complete
any unused branch by testing its remaining cuts. Starting with M leaves one
possible cut on each side. Starting at either end leaves both remaining cuts on
one side. We may test either next. This gives exactly the five rows. Completing
an unused branch costs nothing on a path already finished. On paths that miss
all the cuts, run §4. This proves necessity and sufficiency, and no row improves
another.

#### How much does one imposed decision buy?

At $1:4$ the exact individual minimum is

$$
(R,F,C)=(1,1,1).
$$

Every solver needs a read by §10.4. The table rules out zero imposed decisions
or zero creations, however many reads we allow. To attain all three minima
together, create Y and impose the single tie

$$
XA=XY/2.
$$

The position on the ray from X through A at twice XA is always vacant and
witnesses consistency. Y can also leave the line. Ask X to compare XY with half
of XB. A tie says $XB=4XA$ in every permitted drawing. Return AX. On a strict
answer use the continuation described below. The solver never needs to learn Y's
direction.

### 10.12 What is the exact test when we allow all three actions?

We can give a necessary and sufficient inequality for **any finite set of inputs
with finite individual limits**. Its left side is calculated by a recurrence.
The table in §10.11 needed only three positions. In general the recurrence must
keep the possible configurations as well.

Let $T$ be the nonempty set of budgeted inputs. At each $x\in T$ specify
$(r_x,f_x,c_x)$. Put

$$
B=\max_{x\in T}r_x,\qquad e_x=B-r_x.
$$

We add $e_x$ to the reads at the end of a run for the purpose of comparing them
with $B$. For example, if one input allows one read and another allows three,
add two to the first count. Neither the input nor this adjustment is supplied to
the Observer.

#### Which cases must continue together?

At any point in the calculation keep a set $S$ of pairs consisting of the
original input and a possible current configuration. Begin with $S_0$ containing
the three protected individuals at **every** promised input, including those
outside $T$. Let $T(S)$ be the inputs from $T$ still represented in $S$. Write
$p=(r,f,c)$ for the actions already paid on the common history. The same roles
are available throughout $S$.

For each possible next instruction $a$, let $p'$ add its three costs to $p$. We
can use it only if it is legal in every configuration in $S$ and $f'\leq f_x$,
$c'\leq c_x$ for every $x\in T(S)$. Use the elementary actions, keeping
decisions that specify one placement together and charging every one. A creation
with two ties, for instance, adds $(0,2,1)$. A Change with two ties adds
$(0,2,0)$. Independent actions may be taken in dependency order as in
[the algorithm paper](../algorithm/the_cost_of_an_algorithm.md#34-independent-actions).

For each answer $i$ let $S_{a,i}$ contain **all** the resulting cases giving
that answer. A read partitions the cases. A placement has just one continuation
containing all its possible outcomes. An illegal placement cannot be used to
distinguish inputs. Write $A(S,p)$ for the instructions that pass these tests.

#### When can we stop looking for instructions?

If $T(S)$ is empty we may continue with an unrestricted solver. We need to prove
that such a continuation is possible, since helpers already present could occupy
the very positions §4 wants to create.

Keep the finite list of helpers present at the handoff. Whenever §4 would
reflect P through Q, test each of those helpers Y still eligible by the two
midpoint questions of §5.2. Skip roles already known to be P or Q. A match means
Q is midway between P and Y, so use Y directly. Otherwise the position is vacant
and we may create it. The working interval shrinks as in §4. Every newly created
individual is either in the current triple or has already retired outside that
interval. Thus the list to inspect never has to grow. The handoff has a fixed
finite stock, so the inspections and role choices can all be prescribed. Charge
the inspections and placements on those runs. No input with a remaining budget
takes this continuation.

While $T(S)$ is nonempty we can finish only by designating **one pair of roles**
that gives the GCD in every case in $S$. Define the cost of finishing now by

$$
D(S,p)=
\begin{cases}
0 & T(S)=\varnothing,\\
\max_{x\in T(S)}(r+e_x) & \text{a common correct pair exists},\\
\infty & \text{otherwise}.
\end{cases}
$$

#### The inequality

Allow at most $d$ more instructions before reporting a pair or handing off. Set
$V_0=D$. Calculate

$$
V_{d+1}(S,p)=\min\left\{
 D(S,p),\ \min_{a\in A(S,p)}\max_i V_d(S_{a,i},p')
\right\}.
$$

When no budgeted case remains we can take the value zero immediately. An empty
minimum is infinity. An impossible answer has an empty set of cases and
contributes zero. We choose one instruction **before** taking the worst answer.
After that answer we can choose a new instruction. The maximum never gives us a
choice of continuation based on an outcome we have not observed.

Put $b=\max_{x\in T}(f_x+c_x)$, $s=3+\max_{x\in T}c_x$ and $h=(b+1)(2s^3+1)$.
Then the exact test is

$$
\boxed{V_h(S_0,(0,0,0))\leq B.}
$$

**Proof.** For a fixed depth the recurrence is exact by induction. At depth zero
the two ways to finish are precisely those just proved sound. At positive depth
any successful procedure that continues must select one legal instruction and
succeed on every answer with the smaller depth. Conversely choose a minimizing
instruction and attach the successful continuation for each answer. The read
test at a report is exactly $r+e_x\leq B$, or $r\leq r_x$. All other limits were
checked when the actions were taken.

To see why $h$ suffices, unfold any successful solver only while some budgeted
case remains. Along such a path at most $b$ instructions can spend an imposed
decision or creation. Between these instructions there are only reads on at most
$s$ individuals. There are at most $2s^3$ elementary questions on them. A
repeated read with no intervening placement has a fixed answer on that branch.
In the unfolded prescription we can go directly to that continuation. This
requires no stored table at execution. After this deletion there are at most
$b+1$ blocks of at most $2s^3$ reads, giving fewer than $h$ instructions. When
the last budgeted case leaves a branch, use the handoff. The reverse
construction from the recurrence gives one finite prescription, correct
everywhere.

When every read limit is the same, all the adjustments are zero. The left side
then **is the least worst-case read count** for the specified limits on imposed
decisions and creations, with infinity for impossibility. The depth bound is
independent of the proposed read limit. In particular, we can take every input
through size $N$ and use common limits $f,c$ to obtain $R_{\min}(N;f,c)$ of
§7.4.

The search has finite depth and finitely many choices at each step, since the
stock and the number of decisions in any affordable placement are bounded. Its
states can contain infinitely many drawings. Sections 10.15–10.17 show how to
decide the geometric tests and bound the work of the search.

For a small instance, [the argument through size five](papers/six.md) excludes
every procedure using at most six actions, allowing placements with several
possible outcomes. A [saved prescription](search/results/README.md) attains
seven. The [search implementation](search/README.md) records which larger
results are upper bounds.

### 10.13 What about different budgets at every size?

Suppose each input has a finite triple of limits, with no common bound on the
triples. One more condition ensures that a single finite prescription serves the
entire family.

Fix a way of writing all finite prescriptions using a finite alphabet. Let
$\ell(N)$ denote the least listing length that passes the tests through size
$N$, with infinity if none passes. For this test run a candidate only on those
inputs. Reject an illegal instruction, an exceeded budget, a wrong report or a
failure to finish. We can cut off each run at its given total action budget. No
correctness test at larger sizes is needed to define this length.

The exact condition is

$$
\sup_N \ell(N)<\infty.
$$

One solver gives its own length as a bound. Conversely there are only finitely
many listings of bounded length. If each failed somewhere, a single cutoff would
include a failure of every one of them. This is the
[description argument](../description/how_much_can_a_prescription_save.md#22-a-necessary-relationship-for-all-algorithms)
applied to tests of execution on the listed inputs. A listing that passes all
cutoffs is correct everywhere because every input occurs in a test.

Section 10.12 answers the finite question even when correctness is required
outside the budgeted set. This last test makes explicit what has to stay bounded
when the budgeted set grows. It does not settle whether every attainable profile
admits a minimal improvement.

The [Lean checks](lean/README.md) include the counterexample, the five orders,
the recurrence in both directions, the $1:4$ construction and the uniform
listing condition. The geometric interpretation of the states and the conversion
of an arbitrary solver to a bounded tree are in the text.

### 10.14 What does it cost to evaluate the recurrence?

A solver receives three individuals. The investigator in §10.12 receives a list
of requirements. Can one solver meet them? If so, which solver needs the fewest
reads given the other two limits? The
[algorithm paper](../algorithm/the_cost_of_an_algorithm.md#68-what-does-it-cost-to-find-an-algorithm)
distinguishes these tasks. Here we count the search performed by one way of
answering the last two questions.

#### How many histories can we visit?

Keep $T,s,b$ from §10.12. Use a fixed numbering of the roles, assigning fresh
numbers in creation order. Put

$$
Q=2s^3,\qquad K=3Q+s+2,\qquad
L=\max_{x\in T}(r_x+3f_x+2c_x).
$$

For feasibility, prune any instruction that would exceed even one remaining
input's limits. Stop exploring as soon as no budgeted input remains. Then a
direct search visits at most

$$
\boxed{2K^L}
$$

histories, including the empty one. For common limits the exponent is $r+3f+2c$.

To prove it, record each read and its answer as one symbol. There are at most
$Q$ choices of question and three answers. Use those same symbols for imposed
decisions inside a placement. Use one symbol to start a creation, one of $s$
symbols to start a Change identifying its subject, and one symbol to end either
kind of placement. This gives the alphabet of size $K$.

The symbols determine the whole path. Placements give no answer, so even
unobserved outcomes that leave different drawings lead to just one further call.
Consider a path with costs $R,F,C$ and $U$ Changes. Its record takes

$$
R+F+2(C+U)\leq R+3F+2C
$$

symbols since $U\leq F$. At least one budgeted input was still present when the
last instruction was chosen. That input paid for the entire prefix and could
afford the instruction. Hence even a branch that loses its last budgeted input
fits within $L$. Visit each path once. There are at most
$1+K+\cdots+K^L\leq 2K^L$ possible records.

To minimize reads with no proposed read limit, discard repeated reads between
placements as in §10.12. The same argument works with $L=(b+1)Q+3b$. Even
without a read limit there are only $b+1$ blocks of at most $Q$ reads.

#### Which results can we reuse?

Within one block, asking two questions in opposite orders and obtaining the same
respective answers leaves the same cases. Each answer restricts the set by
intersection. Once duplicates are removed, any permutation also costs the same
number of reads. The order can matter to the choices that led here, but the
remaining problem at the end of the block is identical.

Keep the placements in order, including their specifications. These use at most
$3b$ symbols. Keep a table for each block with one entry per possible question,
either unasked or one of the three answers. Pad with empty blocks. Together
these records determine the possible cases, the current roles, all three costs
and the remaining depth. In particular, never move an answer past a Change in
this calculation.

By saving the result for each such record, the number of distinct results we
need to calculate is at most

$$
\boxed{2K^{3b}\,4^{Q(b+1)}}.
$$

This bound is independent of the read allowance. For feasibility we can also use
the first bound and take the smaller of the two. Saving results can itself cost
work and memory.

#### What is left to count?

At a visited history we still have to generate the candidate instructions, find
the budgeted inputs still possible, decide legality on every possible
configuration and test for a common correct report. Counting histories gives no
unit price for any of this work. Nor does it charge for writing a winning
prescription. The two bounds count calls and stored results of particular
searches. They give no lower bound on what every method of finding a solver must
spend.

### 10.15 Can we actually decide the geometric tests?

Yes. For any finite list of budgets we can decide feasibility and produce a
solver attaining the least possible worst read count, or report impossibility.
The solver must still work on **all** commensurable inputs. In particular the
investigator cannot test a proposed instruction just on the listed inputs.

Here is the difficulty. An instruction could work on one permitted drawing of
the helpers and fail on another. It could also fail only when X is at an
irrational fraction of AB. The first failure disqualifies the instruction on a
promised input. The second, by itself, does not.

#### Keep one variable for the original input

Fix a history in §10.12. Pin A at zero, B at the first unit vector and X at $t$
times that vector, with $0<t<1$. Keep a vector for every successive position of
a helper in the history. Call their whole list $z$. Use $s$ real coordinates per
vector. As in
[the bounds paper, §8](../bounds/how_to_find_bounds.md#81-drawing-a-whole-history),
we can align each stage on all the surviving positions. This works even when
asking whether a **particular** drawing can be extended. The next configuration
has at most $s$ individuals, and we can align it with the current drawing on the
common part. No dimension is given to the Observer.

Write $P(t,z)$ for the requirements of the history. Keep coexisting positions
distinct. Record each read answer and imposed decision by the sign of a
difference of squared distances, clearing the factor of four for a half-distance
question. Carry forward every unchanged position. If a Change must alter the
system, require that some squared pair distance differ between the stages. The
pinned unit fixes the scale. These polynomial tests are exact by the two
directions of the representation theorem.

Two formulas suffice for reachability and legality. For a prospective placement
let $E(t,z,y)$ express its requirements on the new vector $y$. Check the names,
form of the instruction and budget separately. Then

$$
\begin{aligned}
\text{reachable}(t) &\iff \exists z\ P(t,z),\\
\text{can fail}(t) &\iff
  \exists z\ (P(t,z)\land\neg\exists y\ E(t,z,y)).
\end{aligned}
$$

At a read, append the required sign to $P$ for each branch. At a legal
placement, append $E$ and keep $y$ among the variables in the history. In
particular the search never selects a convenient value of $y$ for the solver.

#### Which of those positions are rational?

Use
[real quantifier elimination, Theorem 2.27 in Basu's survey](https://www.math.purdue.edu/~sbasu/raag_survey2011_final-sep4-2014.pdf)
to remove the real vector variables. Each answer is now a Boolean formula about
signs of integer polynomials in **one** variable $t$. Evaluate the signs of
identically zero polynomials once and remove them.

1. Test by real quantifier elimination whether the formula holds somewhere in
   $(0,1)$ with all remaining polynomials nonzero. If so, the signs persist on
   an open interval. Infinitely many promised inputs satisfy the formula.
2. Otherwise every satisfying point is a root of a remaining polynomial.
   [Factor over the rationals](https://www.math.ucdavis.edu/~deloera/MISC/LA-BIBLIO/trunk/Lovasz/LovaszLenstraLenstrafactor.pdf)
   by the algorithm of Lenstra, Lenstra and Lovász. List the roots of the linear
   factors and keep just those in $(0,1)$ passing the formula.

For instance, an isolated solution of $2t^2=1$ contributes no promised input.
The helpers can have irrational coordinates throughout. Only the projection onto
the original input receives this rationality test.

Evaluate reachability at each listed fraction to find $T(S)$. Reject a placement
if the failure formula admits even one promised input. For a report, first apply
the two steps to reachability. An interval rules out **every** common report by
§3.3. A fixed successful stopping history can serve only finitely many promised
inputs. The proof applies to a proposed stop because a correct common report
would give correctness throughout its reachable cases. In the finite case, for
each surviving reduced fraction $p/n$ and proposed pair U,V test whether

$$
\exists z\ \big(P(p/n,z)\land n^2\|U-V\|^2\ne 1\big).
$$

Here U and V stand for the current vectors of these roles. One such witness
rules out that pair. A pair with no witness at any surviving fraction works. All
these tests terminate, including on histories with no possible case.

### 10.16 How much work buys a decision and a solver?

We specify the investigator's input separately. Give a nonempty list of rows
$(p,q,r,f,c)$, with the positive coprime pairs of §2.2 distinct and the three
limits finite nonnegative integers. Use binary integers with at least two
digits, adding a leading zero only when necessary. Write 00 for a zero digit, 01
for a one and 11 to end a field. Every five fields end a row. Let $m$ count the
bits of this word. Its construction is separate. We assume a valid list.

The decision asks whether one GCD solver meets every row. For synthesis return
failure or give one such solver minimizing the worst number of reads on the
listed inputs. Use an explicit tree in prefix order, with an instruction and its
answer branches, a report, or a call to the fixed handoff of §10.12. Include the
roles and every placement decision. Reserve the first bit of a successful
listing for whether the first instruction tests M of §10.10, allowing either
orientation. This makes the first choice observable with one question. Fix
distinct return choices for failure and success.

Let $b=\max(f+c)$ over the rows, a limit on the **solver**. For both tasks there
is one procedure with a fixed bound on its own stock and with work

$$
\boxed{O(m)+2^{O((b+1)^4)}.}
$$

This is an upper bound. In particular it is exponential in a polynomial of the
**value** of the placement budget. The digits of that value can occupy very
little of the request.

#### Selecting and printing instructions

For every successful state keep a winning instruction or report. Keep one
continuation for each answer, including just one for a placement. If we want the
minimum with the prescribed individual read limits, test the limits
$\min(r_x,j)$ for each $j$ from zero through $h$. The first success gives the
minimum, since §10.12 removes redundant reads without increasing any other cost.
If we are given only $f_x,c_x$, simply set all the read limits to $h$ and use
the value with zero adjustments. A finite value is attained and no smaller
allowance works.

Starting at the root, follow the stored choices to write the tree. Even if we
print shared continuations repeatedly, there are at most $(3^{h+1}-1)/2$ nodes.
Fill unreachable branches by a handoff. The handoff takes the current list of
helper roles. We can include its loop once with a finite dispatch on the helper
and working roles. Even expansion by distinguishing all ways the working triple
can refer to helpers or new roles costs at most $2^{O(s\log(s+1))}$ instructions
per call. This construction minimizes execution reads under the limits. It makes
no claim to minimize the length of the listing.

#### The cost of arithmetic and search

Put $a=b+1$. For the moment let $m'$ be the length of the list being searched.
The calculation takes at most

$$
(m'+1)^{O(1)}\,2^{O(a^4)}
$$

bit operations, including output. Here are the estimates.

- We have $s=O(a)$ and $h=O(a^4)$. Use the answer tables of §10.14. At $s=3+b$,
  the number of keys is at most $2^{32(3+b)^3(b+1)}=2^{O(a^4)}$. Indeed
  $K\le 2^{9(3+b)^3}$ in the bound there. Store the result on the first visit
  and look it up thereafter. Even scanning the stored keys for each lookup only
  squares the count. Trying every syntactically possible instruction with at
  most $b$ decisions costs at most $2^{O(a\log(a+1))}$ candidates per history.
  We may discard repeated reads within a block. Trying all $j$, checking pairs
  and writing the tree fit within the bound.
- A history has at most $b$ new or changed positions. Its formulas have
  polynomially many constant-degree polynomials in $a$, at most $O(a^2)$ real
  variables in the history block, $O(a)$ in the extension block, and at most one
  free variable. The operation and coefficient bounds of
  [Theorem 2.27](https://www.math.purdue.edu/~sbasu/raag_survey2011_final-sep4-2014.pdf)
  therefore give $(m'+1)^{O(1)}2^{O(a^3\log(a+1))}$ bit work for these
  eliminations. The product of the two block sizes, each increased by one, is
  $O(a^3)$. The starting coefficients have bounded size before inserting
  fractions. Clearing denominators at a listed fraction costs polynomially in
  its written length.
- The projected formulas, degrees and coefficient lengths fit the same bound.
  With just one remaining variable the open-interval test takes polynomial time
  in this explicit size. Rational factorization and testing the resulting roots
  also take polynomial time in that size. Substituting a resulting fraction in
  the report test increases the coefficient lengths by at most a polynomial in
  that size. There is no loop over all possible denominators.

#### Why the length of the original list enters only linearly

We can shorten a long request before running the search. First scan it to get
the greatest digit count $l$ of any $f$ or $c$. A unary tally suffices. For each
such field move one tally mark to a second stack per digit, adding a mark there
if the old tally runs out. Restore the moved marks at the end of the field. This
takes linear work. Use $b'=2^{l+1}$, so $b\le b'=O(b+1)$.

With $b'$ in place of $b$ and $s'=3+b'$, enumerate all histories up to the
corresponding horizon $h'$ with at most $b'$ placements and $b'$ imposed
decisions. Enumerate one representative per key by writing the questions of each
block in a fixed order, omitting repetitions. Discard malformed records. The
same bound on the number of keys applies because the placements occupy at most
$3b'$ symbols. No list of requests is needed. Collect the rational inputs from
**finite** reachability projections in §10.15. Call the resulting set $D$.
Include the empty history in the enumeration. We can skip projections containing
an interval. Every budgeted input in a successful request must reach a report on
a shortened history, and every such report has a finite projection. Thus every
listed input must belong to $D$. We may overestimate $D$ by including histories
that could never be part of a legal solver.

Both the number of members of $D$ and the lengths of their reduced pairs fit the
exponential bound above, independently of $m$. Scan the request again. Reject as
soon as there are more than $|D|$ rows or a pair exceeds the maximum digit
length in $D$. An empty $D$ gives immediate rejection. Clip each read limit at
$h'$. Once a field has more digits than $h'$, skip its remaining digits. The
clipping preserves feasibility and the optimum. The shortened list now has
length at most $2^{O(a^4)}$. Even polynomial work on this list fits the asserted
bound. Only sequential scans and skipping digits need touch the rest of the
original word.

#### Performing the calculation with the Observer's actions

Use the
[word representation](../computer/the_cost_of_running_a_program_on_a_computer.md#41-keep-three-names)
on four protected individuals at $0,x,1,2$ in a proof drawing. The request
occupies the position $x=v(w)$, where

$$
v(\varnothing)=1/2,\qquad v(0w)=v(w)/2,\qquad v(1w)=(1+v(w))/2.
$$

Return the listing in another such frame with named endpoints. A decision alone
can designate one of two fixed roles. As in §2 we charge the investigator after
handoff. A different representation of the request can change its cost.

Here Change lets us use a **fixed** number of individuals. Extend the unit
interval a fixed number of times by reflection. Use a separate unit interval per
stack, with a mark inside it, and one further interval whose midpoint holds a
spare individual. To copy the protected input reflect $x$ through 2, giving
$4-x$ in the frame running from 4 to 3. The other stacks start at their
midpoints. All the integers needed as endpoints can be placed first.

Inspect a stack by comparing the mark to its endpoints. To push a digit, put the
spare midway between the mark and the chosen endpoint. To pop a nonempty stack,
reflect the indicated endpoint through the mark to place the spare. In local
coordinates the new value is $2v$ or $2v-1$. Either operation stays strictly
inside the interval and differs from the old value. Return the old mark to the
vacated spare midpoint and exchange the two roles. These are two Changes with
two imposed ties each by §5.2. There is no search for a vacancy. One additional
stack can keep the request reversed for the second scan.

A fixed sequential calculation on binary tapes uses two stacks per tape and
finite control for its current symbols and instructions. Moving a head pushes on
one side and removes from the other, using a blank if empty. Any indexed access
in the bounded search can instead scan the finite work tape at polynomial
overhead, absorbed in the exponential term. The initial scans use sequential
access directly. Reverse the output on a stack to expose its first digit. Thus
the displayed work bound counts the reads and imposed decisions of the
calculation, including output, and its creations are bounded by a constant. No
test of a polynomial or of a Collection of arbitrary size has been assigned unit
price.

### 10.17 Must finding a solver take that long?

For **bounded** $b$ and sufficiently large **fixed** stock, both decision and
synthesis have worst-case work $\Theta(m)$ on the representation of §10.16. For
synthesis the lower bound holds even with a promise of feasibility. With
unrestricted stock we obtain $\Omega(m^{2/3})$ for both. These are bounds
through length $m$. They leave open the cost of increasing $b$.

#### Requests that force different answers

Give the rows in order H, L, M of §10.10. Forbid all placements. Give H any
$j$-digit read allowance $z$, with $j\ge 3$. Consider the last two allowances.

|  L |  M | What must happen?       |
| -: | -: | ----------------------- |
|  1 |  1 | Impossible.             |
|  1 |  2 | Feasible. Test L first. |
|  2 |  1 | Feasible. Test M first. |

This follows from §§10.10–10.11. In particular the one-read input must be
isolated immediately from its neighboring gap. Compare the first and last rows
of this table for decision, and the last two for synthesis. In the latter case
inspect the first bit of the listing with one additional read. Even a generator
allowed to return **any** successful tree must distinguish the two.

As $z$ varies, the $2^{j-1}$ pairs of requests occupy disjoint ordered intervals
along the input line. Indeed, at the first different digit the two possible
suffixes lie in opposite halves, and each shared earlier bit preserves order.
Within every pair the smaller word has one required answer and the larger word
the other. The total length is $2j+O(1)$. We have used a long field whose
numerical value has no effect on the answer. Reading to the end would cost
linear work. Why can't the Observer just ask about a later digit directly?

#### Counting separated answers

Choose one run on the larger member of every pair. Let $r,f,c$ bound the
investigator's reads, imposed decisions and creations on these runs, including
the final inspection if needed. Write $k$ for a bound on creations plus Changes,
$w=r+f+c$ and $s_0=4+c$. We can take $k\le c+f$. Draw each run in dimension

$$
d=\min\{s_0-1,\ 2+\lfloor\sqrt{4w}\rfloor\}.
$$

The
[dimension reduction proof](../bounds/how_to_find_bounds.md#91-how-much-of-the-drawing-did-the-run-use)
applies unchanged. The fourth protected point at 2 lies on the reserved input
axis. No further equation on the residual vectors is needed.

There are at most $3^r$ stopping histories of answers. For each history we need
a count of connected pieces of the possible drawings. Correctness is promised
only on encoded requests, so we cannot argue that the input position is locally
constant here.

Choose a linear functional separating all coexisting positions in a chosen
drawing. Finitely many proper hyperplanes cannot exhaust its choices. Reverse
its sign if necessary so the original four projections are increasing. At each
placement record just the slot where the new projection enters the ordered list,
removing the former position first for a Change. There are at most $s_0^k$ slot
records. Include the coefficients of the functional as variables. Enforce each
slot by strict comparisons with its one or two neighbors. Induction gives
distinctness of every coexisting pair. This saves a separate inequality for each
possible collision.

Use §10.15's equations for the chosen history with these slot tests. A genuine
change of distances, when required, can be expressed by positivity of the sum of
squares of the changes in squared distances. Replace each strict inequality
$P>0$ by $P u^2=1$ with its own new real variable. The resulting equations have
bounded degree and use

$$
O(1+d(k+1)+r+f)
$$

variables. By
[Theorem 2.17 in Basu's survey](https://www.math.purdue.edu/~sbasu/raag_survey2011_final-sep4-2014.pdf)
their real zero set has at most $2^{O(1+d(k+1)+r+f)}$ connected components.
Apply the theorem to this variety with the single constant sign polynomial 1.

The projection of a connected component onto $x$ is an interval or a point. If
it contained two chosen positions, it would contain an intervening request
requiring the opposite answer. Its drawing would realize the same history,
including the answer being reported. Every drawing satisfying the record is
permitted at that request by the preservation argument of §10.15. This would
contradict correctness. Thus

$$
2^{j-1}\le 3^r s_0^k 2^{O(1+d(k+1)+r+f)}.
$$

In particular, for the three costs of the investigator we have

$$
\boxed{m=O\big(1+r+f+(1+c+f)(d+\log(4+c))\big).}
$$

At fixed stock this is $m=O(1+w)$. Without the cap it gives $m=O(1+w^{3/2})$.
The same orders hold for a worst-case bound on total work alone by using that
bound for each count. The lengths in the construction increase by two, which
suffices for all large cutoffs.

The examples use individual read limits. Their long field could be clipped
before handoff in another representation, which would remove this example. They
give no such lower bound for requests omitting that field and asking only for
the least uniform read limit. In fact, at fixed $b$ only finitely many such
feasible lists of distinct rows exist, by the construction of $D$.

The [Lean checks](lean/README.md) cover the rational projection test after real
elimination, attainment and minimality for the recurrence, tree size, the
separating requests, the word operations and the connectedness argument. The
translation to real formulas, the complexity estimates and the implementation by
the Observer are proved here using the cited results.

### 10.18 What if we are given only the cutoff?

How much work does it take to **determine the complexity of GCD**? Ask for one
exact number. Given $N\ge 2$, return $W^*(N)$ of §10, using the elementary
questions of §10.4. Minimize over solvers with Change and unrestricted stock
that are correct at every size. Score the largest $R+F+C$ on any run at any size
through $N$. A different solver can win at each cutoff.

Give the investigator the four protected individuals of §10.16, with the
ordinary binary digits of $N$ on the one input stack, most significant first.
There is a leading one, no padding, and no field delimiters. Return the ordinary
binary digits of the optimum in a designated frame. Charge from handoff through
the last output action. The GCD solver still receives only A, X and B.

Write $T(M)$ for the least worst work of an investigator on cutoffs
$2\le N\le M$. Each investigator must answer correctly at every cutoff. Write
$T_s(M)$ if the **investigator** has stock at most $s$ throughout. For
sufficiently large fixed $s$ we obtain

$$
\begin{aligned}
\Omega((\log M)^{2/3}) &\le T(M)\le 2^{O((\log M)^{3/2})},\\
\Omega(\log M) &\le T_s(M)\le 2^{O((\log M)^{3/2})}.
\end{aligned}
$$

Here the lower bounds apply to every investigator, while the upper bound comes
from one procedure that works at all cutoffs. The upper bound is quasipolynomial
in the numerical cutoff. In the length $m$ of its binary description it is
$2^{O(m^{3/2})}$. Section 10.21 sharpens the bounds for the minima by preparing
a different prescription for each range.

#### One allowance for the whole run

For a trial $w$, use all reduced pairs $p,q>0$ with $p+q\le N$ as the budgeted
set in §10.12. We can generate them with nested counters and ordinary integer
arithmetic on the stacks of §10.16. Trying divisors through $N$ suffices for
coprimality. Even that takes only polynomial work in $N$. No GCD solver receives
the list.

Start every path with $w$ actions available. Spend one for a read, all the
imposed decisions for a Change, and those decisions plus one for a creation.
Whenever any budgeted input remains, reject an unaffordable instruction. Retain
the same legality, common report and handoff tests as in §10.12. In particular,
a branch with no remaining budgeted input can hand off even when its allowance
has just reached zero. A branch with a budgeted input and zero left must already
have a common report.

Equivalently, replace the cost of each instruction by $(R+F+C,0,0)$ in the
recurrence and use $(w,0,0)$ on every tested input. With these prices **depth
$w$ suffices**. Every instruction costs at least one. Truncate an arbitrary
successful solver at that depth, keeping its reports and substituting a handoff
wherever it would continue. No tested run can need that continuation. Conversely
the winning tree with the handoff solves the whole task. Thus the first
successful trial, starting at zero, is exactly $W^*(N)$. This is the
[total work test](../algorithm/the_cost_of_an_algorithm.md#69-what-does-it-cost-to-determine-the-optimum)
with the sum taken before the worst case.

For example, $W^*(2)=1$. Test the midpoint and hand off on either strict answer.
A fixed initial report fails at $2:3$. Also $W^*(3)=2$. Test the midpoint, then
the appropriate third on a strict answer. One read cannot suffice by §10.10. The
only other action affordable with one unit is an unconstrained creation. It
supplies no answer and can be placed arbitrarily far away at $2:3$, defeating
any immediate report.

#### A first bound on the search

By §6 we will succeed by $w=O(\log N)$. At trial $w$ put $a=w+1$. A path uses at
most $3+w$ individuals and at most $3w$ symbols by §10.14. Trying every
instruction and answer history therefore costs at most $2^{O(a\log(a+1))}$
trials of geometric tests. We can generate each affordable specification by
listing at most $w$ decisions with roles drawn from this stock. There is no need
to enumerate whole trees. At each node test whether one instruction works on all
its branches. We can discard the tree when we have the answer.

Even the two blocks of real quantifiers in §10.16 now give a bound of
$2^{O((\log N)^3\log(2+\log N))}$ including the list and output. The sharper
bound above comes from replacing the inner question about a possible placement
by a certificate that no placement works.

### 10.19 How can we certify a failed placement?

Fix the previous drawing, with the original endpoints still at zero and the
first unit vector. For a Change remove the former position from the surviving
roles, keeping its old distances for comparison. Describe a proposed new
position by its coordinates $y$ in the space of the drawing and one further
number $v$ for its full squared length. The exact condition on these variables
is

$$
q(y,v)=\|y\|^2-v\le 0.
$$

Any unused squared length can go into a new perpendicular direction. Conversely
projecting any extension onto the drawing gives such a pair. For instance the
squared distance to a survivor at $P$ is

$$
v-2P\cdot y+\|P\|^2.
$$

Consequently the tie equations, strict decisions and distinctness from every
survivor are all **affine** in $(y,v)$. Half-distance questions just change the
coefficients. Call the set they specify $D$. For a Change that must actually
alter some answer, also require some squared distance to a survivor to differ
from its former value. The pinned pair and the representation theorem make this
test exact.

#### Three ways to prove failure

Write ties as affine forms equal to zero and strict conditions as forms greater
than zero. A combination below permits arbitrary coefficients on ties and
nonnegative coefficients on the strict forms.

1. **Inconsistent linear conditions.** A combination is a negative constant, or
   it is identically zero while using a strict form with positive weight.
2. **A supporting plane.** For some vector $u$ and $e\ge 0$ a combination is
   identically $$
   2u\cdot y-v-\|u\|^2-e=q(y,v)-\|y-u\|^2-e.
   $$ If $e>0$ this is impossible at an admissible point. If $e=0$ the only
   possibility is $(u,\|u\|^2)$. In this case also exhibit a failed condition
   there, including failure to change any distance when a Change requires it.
3. **No distance can change.** For each survivor express its proposed squared
   distance minus the former one as a linear combination of the tie forms. This
   certificate applies only when a genuine alteration is required.

Each certificate rules out the placement. To see that they cover every failure,
first recall the following elementary elimination argument. For weak affine
inequalities, eliminate one variable by comparing every lower bound with every
upper bound and keeping constraints independent of that variable. If one side is
missing, the variable is free to go far enough in the other direction. Each new
inequality is a nonnegative combination of old ones. Infeasibility therefore
gives a negative constant combination by induction. Use both signs for
equalities.

If $D$ is empty, homogenize the affine forms with a scale $L\ge1$, replacing
each constant $c$ by $cL$ and requiring each homogenized strict form to be at
least one. This weak system is equivalent for existence by scaling a solution up
or dividing by $L$. A contradiction in it must use the scale bound or some
strict row with positive weight. Equating the coefficients of the variables,
including $L$, gives certificate 1. The resulting original combination is
constant, equal to minus the weight on the scale bound.

Otherwise let $P$ be the polyhedron obtained by weakening all strict rows. It is
the closure of $D$ by interpolation toward a point of $D$. If $q$ is negative
somewhere in $P$, it is negative somewhere in $D$. Near that point all
directions allowed by the ties remain possible for small displacements. If the
placement still fails, every distance difference must vanish throughout this
relative neighborhood. An affine form vanishing there is a combination of the
ties. Indeed its linear part kills their common kernel and evaluation at the
point fixes the constant. This gives certificate 3.

In the remaining case $q\ge0$ on $P$ and attains its minimum there. Some row
must give an affine upper bound on $v$, since otherwise we could increase $v$
without limit. Thus a sublevel set bounds $y$ by a quadratic against an affine
function and then bounds $v$ on both sides. Take the minimum at $(u,v_0)$ and
call it $e$.

At that point the gradient of $q$ is a nonnegative combination of the inward
normals of the tight rows, counting ties both ways. Otherwise we could follow a
direction satisfying the tight rows with gradient product at most $-1$. Indeed,
if that direction system is infeasible, weak elimination above gives a
contradiction using the gradient row with positive weight, and dividing by that
weight gives precisely the claimed combination. Such a direction would decrease
$q$ for a sufficiently short step. The same combination of affine forms vanishes
at the minimum and has linear part $(2u,-1)$. This is exactly certificate 2. If
$e=0$ and its sole candidate passes every condition, the placement succeeds.
This completes the alternatives.

#### How small a failed drawing suffices?

We need to find **some** reachable drawing where the instruction fails. A
smaller drawing of the history alone might newly allow a placement. Keep the
certificate as well.

Start with any failure and its certificate. In the
[dimension reduction of §9.1 of the bounds paper](../bounds/how_to_find_bounds.md#91-how-much-of-the-drawing-did-the-run-use)
keep the input axis and a projection separating coexisting positions. Keep the
recorded squared gaps, and one witness per earlier Change when required. Apply
the same linear map to every vector, including $u$ in certificate 2. In addition
keep the following scalar quantities.

- Keep the constants of all the proposed affine forms, including squared norms
  of survivors and the former distances used to detect a change.
- In certificate 2 keep $\|u\|^2$ and the evaluations at $(u,\|u\|^2)$ used to
  reject that candidate.

There are $O(a)$ such quantities. Each is a linear combination of inner products
of the vectors, with fixed coefficients, and therefore costs at most one linear
equation on the matrix in that reduction. In every affine identity the
coefficients of $y$ are linear combinations of the old vectors and, when
present, $u$. Their identities survive the linear map. The coefficients of $v$
are numerical constants. So the same multipliers still prove failure. This works
even if the image loses dimensions. A future extension still has the full
freedom represented by $v\ge\|y\|^2$.

Thus dimension $d=O(\sqrt a)$ suffices. For an explicit choice, a history uses
at most $2w$ preserved gaps and witnesses. There are at most $w$ proposed
decisions, at most $3+w$ survivors and at most $3+w$ former distances.
Preserving the constants of these forms, one extra norm and all their candidate
evaluations takes fewer than $20a$ further equations. We can use
$d=2+\lceil\sqrt{44a}\rceil$ by the rank argument. For reachability alone omit
the certificate. To witness a wrong report at a fixed fraction just preserve the
reported squared distance as one extra equation. These are existence arguments
for each test separately. We never restrict which drawings the solver must
handle.

#### Counting variables and operations

Put the history and the certificate in a single existential block. There are
$O(ad)$ coordinates and only $O(a)$ weights in either of the first two
certificates. For certificate 3 the space of affine forms in $(y,v)$ has
dimension $d+2$. Try each subset of at most $d+2$ ties as a possible spanning
list. One such list spans the ties in any witnessing drawing. For each of the
$O(a)$ distances use its own coefficients on that same list. This takes $O(ad)$
variables in all. Check identities coefficient by coefficient.

As in §10.17, enumerate insertion slots to enforce distinctness with $O(a)$
strict inequalities and one linear functional. Split signs when needed,
including the choice of a witness to a genuine Change at each earlier step.
There are at most $2^{O(a\log(a+1))}$ cases including the choices of ties.
Encode each remaining strict inequality $P>0$ as $Pz^2=1$ and each weak
inequality $P\ge0$ as $P=z^2$ with fresh real variables. Equate the sum of
squares of all equation residuals to zero. We now have **one polynomial of
bounded degree** in $O(a^{3/2})$ quantified variables with at most one free
variable, the original GCD input position. Even the expanded polynomial has only
polynomially many coefficients in $a$ since its degree is bounded.

Apply
[real quantifier elimination, Theorem 2.27](https://www.math.purdue.edu/~sbasu/raag_survey2011_final-sep4-2014.pdf)
as in §10.16. With one block, one polynomial and bounded degree, the work and
the size of the projected formulas are at most $2^{O(a^{3/2})}$ times a
polynomial in the starting coefficient lengths. Take the union of the
projections for the different cases. The rational input test of §10.15 still
applies. For a report use the projected reachable positions first, then test a
wrong distance at each surviving rational fraction as in that section. The
univariate operations and the coefficient lengths after substitution cost at
most polynomial factors in the size already obtained. The factor for histories
and cases is absorbed since $a\log(a+1)=O(a^{3/2})$.

Write $u=W^*(N)$. Through the first success the work is bounded by a polynomial
in $N$ times $2^{O((u+1)^{3/2})}$. Section 3.3 gives $\log N=O((u+1)^{3/2})$, so
even the polynomial in $N$ fits inside the exponential. The fixed stacks of
§10.16 preserve this bound, including the cost of generating the list and
writing the answer. We have proved the more specific relationship

$$
\boxed{T_s(M)\le 2^{O((W^*(M)+1)^{3/2})}}
$$

for sufficiently large fixed investigator stock. Here $W^*$ is nondecreasing
since increasing the cutoff retains every previous test. Section 6 now gives the
upper bound of §10.18.

### 10.20 How much work is unavoidable?

The long budget field of §10.17 is absent. Instead consider the relative
position of the input mark for a cutoff $N$ with $j+1$ digits. By §10.16 it is

$$
x=\frac{N+1/2}{2^{j+1}},\qquad 2^j\le N<2^{j+1}.
$$

These are the $2^j$ midpoints of equal subintervals of $(1/2,1)$. Every open
subinterval contains requests for arbitrarily large cutoffs. For example, the
adjacent cutoffs 4 and 5 occupy $9/16$ and $11/16$. The larger cutoff 9 occupies
$19/32$, strictly between them. The investigator receives no separate length.

Fix a possible answer $u$. Section 3.3 bounds the cutoffs having this answer,
since

$$
N-1\le 3^u5^{1+u(2+\lfloor\sqrt{4u}\rfloor)}.
$$

Thus every open subinterval contains a request on which $u$ is wrong. Freeze the
output mark at the relative position for $u$ in its own frame. This costs one
quadratic equation in the proof drawing even when the output endpoints were
chosen during the calculation. The
[fixed answer bound](../bounds/how_to_find_bounds.md#93-what-if-the-answer-is-a-number-written-in-a-word)
applies. We do not need a separate read of any digit of the output.

Take $j\ge1$ with $2^{j+1}-1\le M$. Choose one run per cutoff on this grid. At
most $1+W^*(M)$ answers occur. If $r,f,c$ bound the investigator's three counts,
write $k=c+f$ and $w=r+f+c$. Then

$$
\boxed{2^j\le (1+W^*(M))\,3^r5^{1+dk},\qquad
d=\min\{3+c,\ 2+\lfloor\sqrt{4w}\rfloor\}.}
$$

The fourth protected point is on the input axis. Dimension reduction preserves
the equation for the designated output by linearity. The bound also holds with
$r,k,w$ each replaced by a common bound on total work and $3+c$ by a stock bound
minus one when given.

Use the largest such grid, with $2^j>(M+1)/4$. By §6 the factor for the number
of answers is only $O(\log M)$. Taking logarithms gives $\log M=O(1+w)$ at fixed
stock and $\log M=O(1+w^{3/2})$ with unrestricted stock. This proves the two
lower bounds. Even a procedure with an arbitrarily long fixed description has to
do this much work.

The representation matters. Giving the investigator the digit count separately
would put another varying quantity in the input. Restricting correctness to
cutoffs through $M$ would also remove the argument using arbitrarily large
cutoffs. The bounds here concern a procedure required to return the exact answer
for every cutoff.

The [Lean checks](lean/README.md) include the total work recurrence, the first
two examples in the cut model, the inequalities used to check certificates, the
grid and the counting argument. The existence and compression of the
certificates, the conversion of geometric histories to polynomials and the
complexity of elimination are justified in the text.

### 10.21 Can we prepare a faster investigator?

Yes. For the minima defined in §10.18 we obtain

$$
\boxed{T_s(M)=\Theta(\log M),\qquad
\Omega((\log M)^{2/3})\le T(M)\le O(\log M)}
$$

for sufficiently large fixed investigator stock $s$. The solver whose optimum we
are finding still has unrestricted stock.

The
[order of the quantifiers](../bounds/how_to_find_bounds.md#22-the-order-of-the-quantifiers)
matters. For each $M$ we may choose a different investigator, provided each one
answers **every** cutoff correctly. The procedure of §10.19 lets us construct
these investigators and gives each one a way to handle larger requests.

Let $m$ be the digit count of $M$. Prepare for all inputs through $2^m-1$. Put
$f(N)=W^*(N)$, taking value zero at 0 and 1 where there are no tests. Increasing
the cutoff retains every earlier requirement, so $f$ is nondecreasing. Section 6
gives $f(2^m-1)=O(m)$. Apply the
[construction for a monotone answer](../description/how_much_can_a_prescription_save.md#64-how-long-a-listing-suffices-for-a-monotone-answer).
For instance, if the optimum agrees at 8 and 15, the first digit of a four-digit
request already suffices to choose that answer once the length is known. If the
answers differ, the next digit selects 8 through 11 or 12 through 15. The whole
tree has at most $m f(2^m-1)$ read nodes.

Use §10.16 to copy the protected input and scan the copy until it is empty or we
see a digit beyond the prepared length. In the latter case use §10.19 on the
protected input with separate working intervals. Otherwise the length branch
selects the starting instruction in the tree. Copy the input again into a second
reserved frame. Each subsequent digit selects a branch by one read and can be
removed with four imposed decisions. The two scans therefore take at most
$2m+O(1)$ reads and $8m+O(1)$ imposed decisions. Write the chosen answer by
pushing its digits in reverse order into an initially empty frame. This adds
$O(\log(m+1))$ imposed decisions. Copies, spares and output require only a fixed
stock. There is no operation to look up an address in a supplied table.

This proves the upper bounds. Section 10.20 supplies the lower bounds even when
the prescription can be arbitrarily long. In particular the prepared
investigator attains the optimal order at fixed stock.

Preparing the prescription by §10.19 costs at most $2^{O(m^{3/2})}$ work,
including the polynomial number of endpoint evaluations and writing the listing.
The execution bound excludes that preparation. Whether one fixed investigator
attains linear work in the digit count on all requests remains open.

The [Lean checks](lean/README.md) establish the split count, depth, handling of
unpadded inputs, fallback and application to the least feasible work.

## 11. Open problems

Use the three protected inputs of §2. Test through size $N$, still requiring the
algorithm to work at every size. Allow Change except where stated.

### 11.1 Can more memory reduce the order of work?

Without a stock cap, is $\Theta(\log N)$ still optimal? Section 10 leaves a gap
between $\Omega((\log N)^{2/3})$ and $O(\log N)$. Could an algorithm use a
growing number of individuals to close that gap from above? Alternatively, can
we strengthen the counting argument to prove the logarithmic lower bound for
every algorithm?

The same gap remains for independent verification with the supplied roles of
§9.1. Can additional working stock help one task more than the other?

### 11.2 How many individuals suffice for logarithmic work?

For a prescription chosen for each cutoff the elementary question is now
settled. The [dyadic construction](papers/dyadic.md) attains logarithmic work
with two helpers, for five individuals in all. Section 7.5 rules out one helper.
The prescription works at every size, but the bounds on its helpers and work
apply through the chosen cutoff.

Can **one fixed finite prescription** achieve logarithmic work with two helpers
on every input? If we allow three? Section 6.6 uses four. At a fixed stock cap,
how small can the worst work and the mean work be? The
[extended comparison](papers/trends.md) improves on the procedures measured in
§6.8. In the class using only forced midpoints and reflections, the
[two-helper lower bound](papers/two_helper_bound.md) shows that minimum worst
work eventually requires at least three helpers. Do three suffice? Does the
separation persist for arbitrary elementary placements?

### 11.3 What is the cost without Change?

If each working individual must stay where we put it, how much work and stock
are necessary? For straight runs with elementary questions, §7.3 gives
logarithmic lower bounds on both. Section 4 gives linear upper bounds on both.
Can we achieve logarithmic work by creating fresh individuals while keeping
every earlier one in place? How do the minima change if the working positions
may leave the line?

### 11.4 How few layers suffice?

Running §6 sequentially gives depth $O(\log N)$. What is the minimum worst-case
depth if we allow arbitrarily many independent actions in a layer? What if we
also require $O(\log N)$ work? A lower bound on the number of actions alone
leaves open how many must wait for earlier answers or placements.

### 11.5 Can we simplify the exact budget test?

Section 10.12 characterizes the feasible triples through size $N$ by a
recurrence over sets of possible configurations. Can we replace those sets by a
small collection of numerical parameters? Can we derive a formula for the least
common read allowance in terms of $N,f,c$ that avoids the search over
placements?

For forced midpoint and reflection placements the
[exact read minimum](papers/median.md) is $\lceil\log_2(L(N)+1)\rceil$ even with
only two helpers, provided we allow enough imposed decisions. How few decisions
suffice at that minimum? With arbitrary elementary placements the question of
how few reads suffice with four creations and unlimited imposed decisions
remains open. Already at $N=5$ the
[three-read example](search/results/README.md) beats the minimum of four for
forced midpoint and reflection placements.

### 11.6 Does every attainable profile admit a minimal improvement?

Keep all three costs separately on every input, with no cutoff. Given any
correct solver, is there an undominated solver at least as good in every entry?
If so, §10.4 forces the full frontier to be infinite. If the frontier is finite,
some attainable budget has no minimal profile below it. In that case every
solver meeting that budget can be improved again. Can this happen for the GCD?
Section 10.7 settles the question for every fixed read limit. An endless
sequence of strict improvements would have to reach beyond every such limit. Can
we always choose the improvements so that a single finite prescription realizes
the limiting costs?

### 11.7 How expensive is it to find a solver?

For the request representation of §10.16, what dependence on the placement
budget $b$ is necessary for decision? How much more work can be required to
print an optimal solver? Can an algorithm avoid enumerating all the potential
stopping histories? With bounded $b$, can growing stock improve on the linear
work of §10.16, closing the gap with §10.17? Which bounds survive a change of
request or output representation, including a listing that shares continuations?

### 11.8 How fast can one investigator be at every cutoff?

Can a single finite prescription compute $W^*(N)$ from the binary cutoff with
work polynomial in the digit count, or even linear work at fixed stock? Section
10.21 attains linear work with a different prepared prescription for each range.
Can we reduce the cost of that preparation? With unrestricted investigator
stock, can we improve on its logarithmic execution bound?
