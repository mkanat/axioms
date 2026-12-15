# The Cost of Finding the Greatest Common Divisor

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

_December 15, 2026_

## Abstract

Put one Entity between two others on a line. Suppose the two resulting segments
have a common measure. Produce the longest one.

Only three individuals are supplied. Yet no constant amount of work suffices.
Let $n$ be the number of greatest common measures in the entire segment. Among
inputs with $n\leq N$, the minimum worst-case work on the line is
$\Theta(\log N)$ when the Observer can change working points. Nine individuals
suffice, including the three unchanged inputs.

The same order of work is optimal in every fixed positive dimension. Allowing
arbitrary intermediate dimensions, we prove a lower bound of
$\Omega((\log N)^{2/3})$. The lower bounds also hold without Change.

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
times into each of them.

The Observer must designate two existing individuals at the end whose separation
is the greatest such length. It may create individuals. When we allow
[Change](../../time/relational_foundations_of_observable_time.md#22-change-and-rule-governed-creation)
it may reuse any of the individuals it has created. The goal can also be stated
with two adjacent copies of the measure. We treat that version in §6.5.

Use the operations and cost functions of
[The Cost of an Algorithm](../algorithm/the_cost_of_an_algorithm.md). In
particular, $W$ counts identity tests, Similarity reads, imposed decisions,
creations and applications of Change. Peak stock counts all individual Entities
that exist at once. Descriptions of the desired positions must be expanded into
permitted actions.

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

The fractions $p/n$ are in lowest terms. The size $n$ is independent of the unit
and of which endpoint we call A. All of this follows from the preservation of
ratios in
[the space paper](../../space/formalized.md#11-consequences-for-decisions-paper-511-and-36).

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
even to competitors in the lower bounds. For the upper bound the ordinary
question and the elementary half-distance question suffice.

## 3. Why every algorithm must do work

### 3.1 A property of every input

For any $\epsilon>0$, only finitely many normalized inputs have answer at least
$\epsilon$. Indeed their reduced denominators are at most $1/\epsilon$. Every
interval on either side of a promised input contains infinitely many rational
numbers. Thus on each side, arbitrarily close to that input, there are promised
inputs requiring answers smaller than $\epsilon$.

This is exactly the hypothesis of
[§4 of How to Prove a Lower Bound](../lower_bound/how_to_prove_a_lower_bound.md#4-when-must-the-input-be-isolated).
The continuous quantity there is the distance between the two individuals
returned by a fixed execution.

### 3.2 What happens on the line?

Take the $N-1$ inputs

$$
t=1/2,1/3,\ldots,1/N.
$$

They are particularly easy to solve if we are told that the input comes from
this list. We are free to test a general algorithm on them without giving it
that promise.

Let $Q$ count reads plus imposed Similarity decisions. If each listed input has
a run on the line with $Q\leq m$, then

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
[full proof](../lower_bound/how_to_prove_a_lower_bound.md#5-a-bound-on-the-line)
also explains why adaptive choices and parallel actions are covered.

In particular every algorithm on the line has worst-case work at least
$\lceil\log_9(N-1)\rceil$. This is a lower bound on the problem. It applies even
to a procedure bearing no resemblance to the one we are about to give.

### 3.3 What if we can leave the line?

Let $w$ bound work on the test inputs. The companion paper proves that in
dimension at most $d$ the number of isolated inputs handled with this budget is
at most $3^w5^{1+dw}$. Briefly, a fixed record has a variable for X and one
vector for each new or changed position. Every tie gives a quadratic equation.
The strict decisions and the condition that points remain distinct persist
locally. At a correct run the position of X must be locally constant on the zero
set of those equations. The companion paper bounds the number of possible such
values.

Thus for fixed $d\geq1$,

$$
w\geq\frac{\log(N-1)-\log 5}{\log 3+d\log 5}.
$$

For arbitrary dimensions, the
[dimension reduction argument](../lower_bound/how_to_prove_a_lower_bound.md#7-removing-the-dimension-restriction)
keeps the input, the distinct individuals and the recorded answers, using at
most $2+\lfloor\sqrt{2w}\rfloor$ dimensions. Consequently

$$
N-1\leq 3^w5^{1+w(2+\lfloor\sqrt{2w}\rfloor)}.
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
[the midpoint theorem](../../space/formalized.md#12-consequences-for-construction-paper-1221-3738-and-appendix-a).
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

Here is a complete arrangement with nine individuals. Draw the original A, X and
B at $0,t,1$.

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
including a return to a spare position, costs three. All operands are already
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
|     34 and 21 |    14 |      13 |         6 |                38 |   71 |
|      5 and 34 |    17 |      19 |         6 |                50 |   92 |
|    1 and 1024 |    11 |      19 |         6 |                50 |   86 |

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

## 7. What have we minimized?

Let $W_d^*(N)$ denote the minimum worst-case work with Change and intermediate
dimension at most $d$. Let $W^*(N)$ allow all finite dimensions. Combining the
bounds gives the following estimates for sufficiently large $N$ and some
positive constants $c$ and $C$.

$$
\begin{aligned}
W_d^*(N)&=\Theta(\log N) &&\text{for every fixed }d\geq1,\\
c(\log N)^{2/3}&\leq W^*(N)\leq C\log N.
\end{aligned}
$$

The lower bounds also apply if we remove Change. The logarithmic construction
uses Change. The subtractive procedure needs no Change and gives a linear upper
bound in that case.

What would a faster algorithm have to do? A stock of $S$ individuals admits a
drawing in dimension at most $S-1$ at each stage. By the bound of §3.3,
worst-case work $w$ and worst-case stock $S$ on the same test set satisfy

$$
w\bigl(\log 3+(S-1)\log 5\bigr)\geq \log(N-1)-\log 5.
$$

Any algorithm with work growing strictly slower than $\log N$ would therefore
need unbounded stock as well as unbounded dimension.

A constant stock suffices for optimal order of work on the line. We have not
minimized the constant nine. The work lower bound does not settle the minimum
parallel depth with unbounded simultaneous work. Nor have we established whether
leaving every fixed dimension can help.

The [Lean checks](lean/README.md) cover the small outputs in every interval, the
connected-set argument, preservation of the GCD during descent and the
arithmetic behind the phase estimates. The complete cost proofs are in the two
papers.

Every instance starts with just three individuals on one line. What varies
without bound is how many copies of the answer fit between the endpoints.
