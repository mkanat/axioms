# Can a one-dimensional piecewise fractional-linear dynamical system perform universal computation?

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

_December 19, 2026._

## Abstract

Start with a rational number in the unit interval. Look up which of finitely
many intervals contains it, apply the corresponding function $(ax+b)/(cx+d)$ and
repeat. Can one fixed table of such functions simulate an arbitrary program?

We give a partial answer. Write each branch as an integer matrix with no common
factor. If every determinant is $1$ or $-1$, a single binary stack suffices to
simulate the system, and we can decide whether it ever reaches a specified
rational point. The same conclusion holds if the absolute determinants of the
**products**, reduced after multiplication, stay bounded. For any proposed bound
we can decide whether it holds, even over all rational starting points at once.

For the general case we give an equivalent machine. It has one binary stack and
can also multiply or divide the positive rational represented by the stack by
any of a fixed finite set of primes. Even the prime 2 lets it recognize a set of
stack contents no ordinary pushdown machine can recognize. Whether these
operations suffice for universal computation remains unresolved here.

We show that the same universality question arises for a finite rule that
retains just three references to Collections in the setting of _Space From
Reason Alone_. The position of one Collection relative to two others represents
the number. Moving the endpoints implements division.

We can rule out a bounded-time implementation of two independent counters with
any fixed bound on the number of representations of each pair. In fact, for all
but finitely many values of the second count, a particular sequence of additions
and subtractions that restores the counts must visit arbitrarily many different
representations as the first count grows.

We also examine two ways to encode a pair of counters. For the first, a test
that preserves the input must follow a nonrepeating path in the limit of large
inputs. For the second, both zero tests can preserve the input, but even
incrementing one counter requires a growing number of operations under an
explicit cost model.

Finally we investigate certificates that an orbit avoids the target. Finite
automata suffice whenever the sequence of branches eventually repeats. We
exhibit an orbit with no such certificate and show why any universal table would
require an infinite computable family of disjoint orbits escaping these tests.

## 1. What would count as an answer?

Suppose we want to know whether the orbit of $3/4$ ever reaches $3/7$. Our table
has just one instruction. Replace $x$ by $x/(1+x)$. One step suffices. In
general the $k$th iterate is $x/(1+kx)$, so we can decide reachability without
waiting for a point to turn up.

Now allow the instruction to depend on the current number. Even if each
instruction has a simple formula for its iterates, we no longer know how long we
will keep using it. Can that choice of instruction turn arithmetic on a single
number into a computer?

### 1.1 The rules

Partition $[0,1]$ into finitely many intervals with rational endpoints.
Endpoints belong to exactly one piece. Singletons are allowed. On each piece
specify

$$
 f(x)=\frac{ax+b}{cx+d},\qquad
 A=\begin{pmatrix}a&b\\c&d\end{pmatrix}.
$$

The coefficients are rational, the denominator never vanishes on the piece and
the image lies in $[0,1]$. We require $ad-bc\ne0$. At a singleton we can send
its point to any rational destination by a translation. We do not require
continuity across pieces or injectivity of the whole map.

**Reachability** asks, given the table and rational $x_0,h$, whether
$f^k(x_0)=h$ for some integer $k\ge0$. We can make $h$ absorbing by giving it
its own identity branch. This leaves the answer unchanged. When studying
products of matrices we always specify which table we use, since changing a
formula even at one point can change those products.

We ask for **universality** in the following sense. There must be one fixed map,
a fixed halt point and a total computable encoding of a program and its input as
a rational starting point. The orbit must hit the halt point exactly when the
program halts. This asks only for faithful halting behavior. A simulation that
also returns the program's output would give at least this much. A decision
procedure for reachability rules out even this requirement, by undecidability of
the halting problem. Conversely, undecidability with a different table for each
input would need further work to give one universal table.

The use of rational inputs matters. An arbitrary real starting point could
already contain infinitely many answers in its digits.

### 1.2 Where the question comes from

[Kurganskyy, Potapov and Sancho Caparrini, Theorem 4 and Section 5](https://www.cs.us.es/~fsancho/ficheros/TurkuDef.pdf#page=14)
give a universal construction for one-dimensional piecewise rational maps. They
specifically ask about the intermediate class in which the numerator and
denominator are both at most linear. Their construction uses more general
rational functions. At the other end, requiring $c=0$ gives the piecewise affine
problem. See
[Reachability in Injective Piecewise Affine Maps](https://arxiv.org/abs/2301.09752)
for results with additional restrictions.

The distinction between choosing and following a branch is essential.
[Quartz, Shevchenko, De Sterck and Liu, Theorem 3.2](https://arxiv.org/pdf/2611.06562#page=5)
give a fixed family of projective transformations with absolute determinants
equal to one prime. Their question asks whether **some word** of those
transformations sends a fixed source to a specified target. Reversing the word
and inverting each matrix exchanges source and target. This still leaves the
choice of word. For example, their Section 6.2 guesses how many zeros to delete
and checks the guess afterwards. Here an interval must select each next step
before we know whether it will succeed. Undecidability for arbitrary products
does not give a universal deterministic table.

We study the deterministic version with the endpoint conventions above. The
historical question motivates the investigation. We make no claim of priority
for the reductions below or of a complete account of which variants remain open.

## 2. How much can we store in one rational number?

For a moment work on the positive rationals. The empty stack represents 1. Push
a letter on the left by applying the corresponding function

$$
 L(t)=\frac{t}{1+t},\qquad R(t)=t+1.
$$

A number less than 1 begins with L. A number greater than 1 begins with R. To
remove L use $t/(1-t)$. To remove R subtract 1.

For example, $3/2$ begins with R. Removing it gives $1/2$. Removing L then
gives 1. Thus $3/2$ represents the word RL. To rebuild it from 1 we push L first
and then R.

**Lemma 1.** Every positive rational represents exactly one finite word.
Comparison with any fixed positive rational requires inspecting only a bounded
initial part of the word.

**Proof.** Write the number as $m/n$ with positive integers $m,n$. Removing the
first letter subtracts the smaller integer from the larger. Their sum decreases
until they are equal. At each stage there was just one choice. Conversely each
push can be undone, giving uniqueness.

For comparison, remove a common prefix with the fixed word. Both push functions
preserve order. At the first disagreement use the ordering L, empty, R.
Inspecting at most the length of the fixed word plus one suffices. The finite
control can remember the removed letters and put them back. $\square$

This is the Stern–Brocot encoding. For earlier work on arithmetic with finite
automata see
[Raney, On Continued Fractions and Finite Automata](https://doi.org/10.1007/BF01355980).
There is a distinction between reading one word while producing another and
having to do everything at the accessible end of a single stack.

## 3. When does one stack suffice?

Multiplying all four entries of a matrix by the same nonzero number preserves
the function. Clear denominators and divide by the greatest common divisor of
the integer entries. Call the result **primitive**. Its sign is immaterial.
Write $D(A)$ for the absolute determinant of this primitive representative. For
example, twice the identity has $D=1$.

**Theorem 2.** If each branch has $D=1$, rational point reachability is
decidable. For a fixed table and target, the stack words of all positive
rational starting points in the interval that reach the target form an
effectively computable regular language.

### 3.1 Executing an integer matrix

Temporarily allow all rational numbers and a point at infinity. A finite control
distinguishes zero, infinity and the two signs. For a nonzero finite number the
stack holds its absolute value. Zero and infinity use an empty stack with
distinct control states.

Every integer matrix of determinant $\pm1$ acts by a finite sequence of

$$
 t\mapsto -t,\qquad t\mapsto 1/t,\qquad t\mapsto t+1.
$$

Indeed, integer row additions, exchanges and sign changes reduce the first
column to $(1,0)$ by the Euclidean algorithm. Its entries are coprime by the
determinant condition. The remaining diagonal entry is $\pm1$, and one sign
change if necessary and a row addition finish the reduction. The three displayed
operations implement these row operations by left multiplication. Subtraction of
1 is addition of 1 between two negations. Exchanging rows lets us add in the
other direction. Reverse the reduction to obtain the desired program.

Negation changes a sign. Reciprocation interchanges zero and infinity. For
positive magnitudes reciprocal exchanges L with R throughout the word, since
$1/L(t)=R(1/t)$ and $1/R(t)=L(1/t)$. A single flag reverses the interpretation
of the letters. Every later push and pop respects that flag.

Adding 1 to a positive number pushes R. At zero it gives 1 and at infinity it
leaves infinity fixed. For a negative number $-t$ with $t>1$, pop R and retain
the negative sign. For $t=1$ the result is zero. The remaining case looks as if
we have to change the whole word. But if $t=L(u)$ then

$$
 1-t=\frac{1}{1+u}=L(1/u).
$$

Pop L, toggle the reciprocal flag, push L and set the sign positive. All three
generators therefore use just one stack. Intermediate infinity causes no
ambiguity because the matrices act on the projective line, where a nonzero
column $(m,n)$ represents $m/n$, including infinity for $n=0$.

### 3.2 Deciding whether the computation ever stops

At a simulated instruction boundary, first test equality with the target. Use
Lemma 1 and the sign information to select the unique branch. Execute its fixed
matrix program, then repeat. Only instruction boundaries count as visits to the
target.

Here is the decision argument. A pushdown rule replaces a top letter $A$ in
state $p$ by a fixed word $w$ and changes state to $q$. Use a permanent bottom
symbol so an empty stack can be tested. The target configurations are regular,
since equality with a fixed rational is a finite word test. Represent them by a
finite automaton with an entry state for each control state, reading stacks from
the top. Initially use separate internal states with no edges back to the entry
states.

Whenever the automaton has a path from $q$ to $s$ labeled $w$, add an edge from
$p$ to $s$ labeled $A$ for that rule. Repeat until nothing changes. There are
only finitely many possible edges. Any stack accepted after one machine step
from a predecessor now makes that predecessor accepted as well. Induction on run
length gives completeness. For soundness, an accepting path starting with an
added edge can be expanded by performing its machine step and replacing the edge
by its justifying path. This removes one edge of that insertion rank and
introduces only earlier ones. Counting edges from highest rank down proves
termination. A path starting with an original edge stays inside the original
target automaton.

This is the saturation argument for pushdown reachability. See
[Bouajjani, Esparza and Maler](https://portal.fis.tum.de/de/publications/reachability-analysis-of-pushdown-automata-application-to-model-c/).
Taking the initial control state and restricting to valid input words proves
Theorem 2. $\square$

## 4. Can larger determinants cancel?

Consider the following table. Everywhere outside the two displayed pieces use
the identity.

| Current position  | Next position |
| ----------------- | ------------- |
| $0\le x\le 1/4$   | $(x+1)/2$     |
| $1/2\le x\le 5/8$ | $(2x-1)/(2x)$ |

Both branches have $D=2$. Starting in the first piece we visit the second and
return to the first. The product in order of action is

$$
 \begin{pmatrix}2&-1\\2&0\end{pmatrix}
 \begin{pmatrix}1&1\\0&2\end{pmatrix}
 =2\begin{pmatrix}1&0\\1&1\end{pmatrix}.
$$

Thus every two steps we apply $x/(1+x)$. The primitive products from the first
piece alternate between determinants of magnitude 2 and 1. Starting in the
second piece adds at most a factor of 2 to that bound. There are infinite orbits
of distinct points, yet all primitive products have bounded determinant.

### 4.1 A finite choice of coordinates

For an orbit let $P_0=I$ and $P_{k+1}=A_k P_k$, where $A_k$ is the matrix
selected at time $k$. We always measure $D$ **after** removing common factors.

**Lemma 3.** For a given positive integer $B$, every matrix with $D\le B$ can be
written, up to a scalar, as $C U$, where $U$ is an integer matrix of determinant
$\pm1$ and $C$ belongs to an effectively given finite list.

**Proof.** Start with the primitive matrix. By integer column operations, use
the Euclidean algorithm on the bottom row to make it $(0,d)$ with $d>0$. Make
the upper left entry $a$ positive and reduce the upper right entry modulo $a$ by
adding multiples of the first column. The result is in column Hermite normal
form

$$
 C=\begin{pmatrix}a&b\\0&d\end{pmatrix},
 \qquad ad\le B,\quad 0\le b<a.
$$

The inverse of the column operations supplies $U$. $\square$

### 4.2 Checking a bound without trusting it

**Theorem 4.** Given $B$, we can decide whether $D(P_k)\le B$ for every $k$ on a
specified rational orbit, or simultaneously on every rational orbit in $[0,1]$.
If the bound holds, reachability is decidable on those inputs. In the
simultaneous case the set of starting words reaching any specified rational
target is regular.

**Proof.** Start with $C=I$ and stack coordinate $y=x_0$. Maintain

$$
 P_k=C U_k\quad\text{up to scalar},\qquad y=U_k(x_0),\qquad x_k=C(y).
$$

Only $C$ is kept in the finite control. We never store $U_k$. The preimages of
the table pieces under $C$ have rational endpoints. Indeed $C(y)=(ay+b)/d$ is
increasing. Thus Lemma 1 still selects the branch and tests the target.

For the selected matrix $A$ compute $D(AC)$. This is exactly $D(P_{k+1})$. Right
multiplication by $U_k$ preserves the common divisor of the entries because both
$U_k$ and its inverse have integer entries. It also preserves the absolute
determinant.

If the result exceeds $B$, enter a special overflow state. Otherwise factor
$AC=C'V$ up to a scalar by Lemma 3. Keep $C'$ and apply $V$ to the stack by
Section 3.1. This restores the invariant. All choices can be tabulated in
advance since only finitely many pairs $(A,C)$ occur.

Apply Section 3.2 first to overflow, continuing past visits to the proposed
target. This computes exactly which inputs ever violate the bound, since the
simulation is exact up to the first violation. For a single input test
membership. For all inputs intersect with the regular language for the unit
interval and test emptiness, handling zero separately. If overflow is impossible
on the inputs in question, apply the same procedure to the target. $\square$

Trying $B=1,2,3,\ldots$ therefore gives a procedure guaranteed to finish
whenever a bound exists. We have not proved that this search can detect the
absence of a bound.

**Corollary 5.** A universal table must have an encoded input whose orbit avoids
the halt point, never repeats a point and has unbounded $D(P_k)$.

**Proof.** Run two searches in parallel, alternating finite steps. Iterate the
table directly, answering yes on hitting the target and no on a repeated point
before a hit. At the same time try successive bounds for this input alone and
decide reachability as soon as a bound passes. If every encoded input were
covered by at least one search we could decide program halting. An input missed
by both has all three stated properties. $\square$

The order of the quantifiers matters. Even a different, unknown finite bound for
each nonrepeating orbit would suffice for this decision procedure.

## 5. What operation is missing from the stack?

Fix a finite set $S$ of primes. Give a deterministic machine a finite control
and the stack of Section 2. Besides testing for empty, reading the top, pushing
and popping, it may execute the following two instructions for each $p$ in $S$.

> Replace the word representing $t$ by the word representing $pt$ or $t/p$, as
> directed.

Each of these operations acts on the whole word. We charge one machine step for
it and make no assertion that it takes constant time on a conventional computer.

**Theorem 6.** A table whose branch determinants $D$ have prime factors only in
$S$ can be simulated by this machine. Conversely every such machine can be
simulated on a single unit interval with branch determinants having prime
factors only in $S$. The translations are effective and preserve halting.

### 5.1 From the interval to a stack

Integer row and column operations reduce a primitive matrix $A$ to
$\operatorname{diag}(D(A),1)$, allowing sign changes and interchanges. This is
the two by two Smith normal form. To see it directly, move a nonzero entry to
the upper left and make it positive. Divide the other entries in its column and
row by it, subtracting multiples to leave remainders. Any nonzero remainder
gives a smaller positive pivot. When the off-diagonal entries vanish, if the
pivot fails to divide the last entry, add the second row to the first and reduce
again. Eventually the pivot divides every entry. It is 1 because the operations
preserve the common divisor. The determinant gives the other diagonal entry up
to sign.

Undoing the operations yields $A=U\operatorname{diag}(D(A),1)V$ with $U,V$
unimodular. Execute $V$, multiply the magnitude by the prime factors of $D(A)$
with multiplicity, then execute $U$. The middle operation fixes zero and
infinity and preserves signs. At each branch boundary the machine tests for the
target and selects the branch as in Section 3.2. Section 3.1 supplies all other
operations. The orientation flag used there can remain set during a prime
instruction. In that case the physical stack represents $1/t$ instead of $t$, so
we need physical division by $p$.

That is why we allow both directions. A division changes $1/t$ to $1/(pt)$ while
leaving the flag set. With the flag clear we simply multiply.

### 5.2 From a stack to the interval

Number the control states by positive integers $j$. Store the stack value $t>0$
in state $j$ as the point

$$
 E_j(t)=\frac{1}{j+1/(1+t)}.
$$

Its range is the open interval $(1/(j+1),1/j)$. Different states have disjoint
ranges. The encoding and its inverse are fractional-linear with unimodular
integer matrices, being compositions of additions of integers and reciprocals.
The empty stack is the rational point $E_j(1)$, with L and R on opposite sides.

If an instruction changes the value by $g$ and enters state $k$, use the branch
$E_k\circ g\circ E_j^{-1}$ on the appropriate piece. All stack operations of
Section 2 have unimodular matrices. Multiplication or division by $p$ has
primitive determinant of magnitude $p$. The encodings on either side preserve
that magnitude. A change of state alone uses $g(t)=t$. Unused points outside the
state intervals can be fixed.

For halting, enter a cleanup state that pops until the stack is empty. Every
finite word takes finite time to empty. Make the empty point there the fixed
halt point. This avoids collapsing an interval to a constant, which would
violate the determinant condition. Every encoded run now reaches that point
exactly when the machine halts. $\square$

### 5.3 What changes with just the prime 2?

Start on a word consisting of $m$ copies of R. It represents $m+1$. While the
number exceeds 1 divide it by 2. Halt if it is exactly 1, and otherwise stay
forever in a rejecting state. All required comparisons use the top letter or the
empty test. The accepted words among these inputs are exactly

$$
 R^{2^k-1},\qquad k\ge0.
$$

On stack words L and R the machine can do this without first checking whether
the input consists entirely of R. We take the intersection with the regular
language of such inputs afterwards.

A finite automaton reading just R eventually repeats a state, so an infinite set
of accepted lengths has bounded gaps after that repetition. Here the gaps
double. By the saturation proof in Section 3.2, an ordinary pushdown machine
starting with the input on its stack could not have this acceptance set.

Thus dividing by 2 alone takes us beyond ordinary stack operations **on this
representation of the input**. The example has an easy arithmetic decision
procedure. It supplies neither an undecidability proof nor a separation under
arbitrary computable recodings.

## 6. Why three references lead to this question

There is a direct application to the model in
[How Little Do We Need to Compute?, Section 5.1](minimal_computation.md#51-could-we-use-just-three-references).
We can translate in both directions. This section alone uses the space axioms.
The interval problem and the other results in this paper stand independently.

### 6.1 From three references to an interval table

Take three rational positions $x,y,z$ on a line. Allow a finite controller to
form midpoints, compare two distances and replace its three positions by
expressions so formed. There are only finitely many instructions, each with a
fixed finite decision tree. The controller has no further numerical constants,
tests of identity or tests of legality. Assume the proposed simulation uses only
legal operations on all encoded runs.

Put $u=y-x$ and $v=z-x$. Every expression has the form $x+\alpha u+\beta v$ for
dyadic rational coefficients. Midpoint formation preserves this assertion. Thus
the updated differences satisfy

$$
 (u',v')=(a u+b v,c u+d v).
$$

If $u\ne0$ the observable coordinate is $t=v/u$. Testing two absolute distances
reduces to testing the sign of the product of the sum and difference of two
linear forms. After division by $u^2$ the possible cuts are rational. On a
branch the next coordinate is

$$
 t'=\frac{c+dt}{a+bt}.
$$

The direction $u=0,v\ne0$ is infinity. The zero vector is a separate state.
Either can be handled by a singleton. A singular update may send a whole
interval to one direction, or to the zero vector. Separate its kernel first. For
any required constant destination use a cleanup state as in Section 5.2,
retaining the old magnitude as a stack until it is empty, then translating that
singleton to the destination. The old magnitude is rational, so cleanup
terminates on every relevant input.

To put everything on the unit interval, give each instruction and each sign its
own interval $E_j(|t|)$. Reserve distinct rational singleton points for zero,
infinity, the zero vector and halting as required by the control states. Split
each branch also at zeros and poles of its output, so the next sign is known. On
each remaining piece apply the inverse chart, the signed update and the new
chart. All cuts remain rational, and a singleton source can use translation. Fix
any unused points. This yields a table of Section 1.1.

### 6.2 From an interval table to three references

The converse uses the
[Euclidean representation theorem of Space From Reason Alone](../space/space_from_reason_alone.md#371-the-euclidean-representation-theorem).
It lets us check the construction in a drawing where forming a Collection takes
a midpoint and Similarity compares distances. The Observer needs no access to
the drawing.

**Theorem (three-reference equivalence).** Under the finite instruction
convention of Section 6.1, a universal interval table exists if and only if a
universal rule with three persistent Collection references exists that works on
every triple of distinct individuals satisfying the space axioms. We allow
effective preparation of the input and finite temporary expressions inside each
instruction. Only the three references and a finite control state pass to the
next instruction. The rule has no separate access to the original individuals
after preparation. Universality here means the halting condition of Section 1.1.

**Proof.** For the forward reduction of Section 6.1, apply the proposed rule to
three individuals drawn at 0, 1 and 2, an allowed instance by the converse part
of the representation theorem. Every prepared Collection has a computable
rational position. The interval simulation needs to agree only on legal runs, so
it need never infer identity from equality of positions. This proves the
implication from a universal rule to a table.

For the other implication, suppose we are given any table. The three references,
in order, are $X,U,Y$. Place $U$ strictly between $X$ and $Y$ in the drawing. In
coordinates along that segment with $X$ at 0 and $Y$ at 1, put $U$ at

$$
 t=\frac14+\frac{x}{2},
$$

where $x$ is the current value of the table. This convention separates the three
positions even at $x=0$ and $x=1$. All three individuals will contribute to each
reference. We will change the segment at each step.

**Preparing the input.** From the individuals A, B and C form

$$
 P=(A,(B,C)),\qquad Q=(B,(A,C)).
$$

Both contain all three individuals. Their positions differ by one quarter of the
vector from B to A, so they are distinct even if the original individuals are
collinear. Write the initial $t$ as $m/n$ with $0<m<n$. In coordinates from P to
Q take $X=P$, $U$ at $m/2^k$ and $Y$ at $n/2^k$, choosing $2^k\ge n$. Repeated
bisection supplies both positions. Their ratio gives the required $t$. Discard
the designations of P and Q.

**Which expressions are legal?** Any average of $X,U,Y$ with nonnegative dyadic
weights summing to 1 can be formed. To see this, write the weights with common
denominator $2^k$ and lay out that many leaves in the order $X,U,Y$, with
multiplicities given by the numerators. Bisect this list recursively. For a
constant block use its existing participant. For a nonconstant block the left
half has strictly smaller average position than the right half, by the ordering.
Thus every actual pairing is of distinct participants, as required by
[Sections 7 and 26](../space/space_from_reason_alone.md#26-collections-of-collections).
The list describes how to prepare a fixed expression. No instruction tests for
equality of Collections.

**Testing a cut.** Use the common center

$$
 W(t)=\tfrac14 X+\tfrac14 U+\tfrac12 Y
$$

in drawing coordinates. Here and below an offset is measured in units of the
directed segment from $X$ to $Y$. For any fixed integer form $at+b$, the
position $W(t)+s(at+b)$ has weights

$$
 \left(\tfrac14-s(a+b),\quad\tfrac14+sa,\quad\tfrac12+sb\right).
$$

Choose $s$ a sufficiently small positive power of $1/2$ to keep every weight
positive. One choice works for the finite list of forms in a table. Thus the
preceding construction produces the position by pairings.

For a rational cut $p/q$ in the $t$ coordinate, $q>0$, ask whether
$W(t)+s(qt-p)$ is closer to $W(t)-1/8$ or to $W(t)+1/8$. Both alternatives are
also dyadic averages. Choose $s$ small enough that the subject stays strictly
between them for all $1/4\le t\le3/4$. It is closer to the first below the cut,
equally close at the cut, and closer to the second above the cut. Even at
equality the three participants are distinct. Each contains all three
individuals, so we can assign a different representative to each as required by
[Participation](../space/space_from_reason_alone.md#28-participation). This
handles the halt point and every branch endpoint, including singletons.

**Applying a branch.** Rewrite the selected formula in the new coordinate by
substituting $x=2t-1/2$ and encoding the result in the same way. Clear rational
coefficients and choose the common sign to obtain

$$
 t'=\frac{at+b}{ct+d},\qquad ct+d>0
$$

on this piece. The sign is constant because the piece is an interval without a
pole. Form the following three positions from the old references and replace all
three simultaneously.

$$
 X'=W(t),\qquad U'=W(t)+s(at+b),\qquad Y'=W(t)+s(ct+d).
$$

The preceding weight formula permits each expression. As $1/4\le t'\le3/4$, the
new middle position is strictly between the other two. Its position relative to
the new segment is exactly $t'$. **Changing both endpoints does the division.**
The Observer never has to divide two numbers.

For example the branch $x\mapsto x/(1+x)$ becomes $t\mapsto(12t-1)/(16t+4)$. At
$x=1/2$ the old $t$ is $1/2$. The offsets of $U'$ and $Y'$ from $X'$ are $5s$
and $12s$, giving $t'=5/12$, which decodes to $1/3$.

All the pairings and tests for one step are fixed when we write the table.
Induction gives the encoded orbit, with a stop precisely at the target. This
completes the reverse simulation. $\square$

### 6.3 Does the space theorem decide universality?

It gives an equivalence. A proof of impossibility for **all** such
three-reference rules would rule out a universal interval table. The two lower
bounds in
[Section 5 of the linked paper](minimal_computation.md#5-what-is-actually-minimal)
concern particular ways of implementing two separately accessible counts. A
general table need never implement these operations. The construction using
Creation also lies outside the equivalence, since its growing set of individuals
supplies additional memory.

### 6.4 Can one number hold two counters in bounded time?

The question about references suggests an experiment. Give the machine a pair of
counts. Ask it to add one to the first count, then subtract one. Repeat. The
counts are unchanged after every round. Must the machine ever find itself in
exactly the same state twice?

Allow a finite control and one interval coordinate. In between requests the
control state and coordinate together constitute a **representation**. Suppose
we can request Add or Take on either count in any order, with a uniform bound on
the number of table steps per request. Take reports zero if the chosen count is
zero and otherwise subtracts one. Allow a pair to have many representations.
Every request must work on every representation and leave a representation of
the new pair. Different pairs cannot share a representation, since repeated Take
on one count distinguishes them.

**Theorem (repeating a round).** For all but finitely many second counts $j$
there is an integer $m\ge1$ with the following property. A round adds one to the
first count $m$ times and then takes one from it $m$ times. For every $r\ge1$,
for all sufficiently large first counts $i$, the starting state and the states
after the first $r$ rounds are pairwise distinct, whatever representation of
$(i,j)$ we start with.

In particular, no uniform finite bound on the number of representations per pair
is possible. This applies to the observable states of three references in
Section 6.1, where a state specifies a direction and the finite control. The
case of just one representation has a short
[order argument](minimal_computation.md#52-what-if-a-comparison-can-choose-every-operation).
Here we need a different fact about interval maps.

**Proof.** Place the finitely many control states in disjoint copies of the
interval, using affine coordinates. Let $F$ and $D$ be Add and Take on the first
count. Unrolling the time bound gives each a finite partition into
fractional-linear pieces. We can include constant pieces, as may arise in
Section 6.1. Include every endpoint among the cuts. Write $S_{ij}$ for the
nonempty set of representations of $(i,j)$.

**Where can large counts accumulate?** For each $j$, consider all limits of
representations with second count $j$ as the first count goes to infinity. This
is the nonempty compact set

$$
 K_j=\bigcap_{n\ge0}\overline{\bigcup_{i\ge n}S_{ij}}.
$$

Each point belongs to at most two such sets. Indeed, for each $j$ giving that
limit we can pass to a sequence approaching it from one side. The point itself
can represent at most one pair. Two different second counts approaching from the
same side would be indistinguishable by any fixed finite test. But one more Take
than the smaller second count suffices to distinguish them, and this test has
only finitely many cuts.

Discard the finitely many $j$ for which a cut of $F$ or $D$ lies in $K_j$. Each
map carries $K_j$ into itself by continuity, since changing $i$ by one still
leaves $i$ tending to infinity. Neither map can be constant near a point of
$K_j$, since the images of a sequence with distinct large first counts must
themselves represent distinct pairs.

**Which periodic points can occur?** For either map there are only finitely many
periodic points off the cuts whose orbit avoids the cuts and whose return
derivative has absolute value at most one, with one exception. A whole interval
may return by the identity. No point of $K_j$ can lie in such an open interval.
Nearby representations with arbitrarily large first counts would return
unchanged after a positive number of additions or a positive number of
successful subtractions.

To verify the finiteness assertion, take such a periodic point $p$ and double
the period if needed so the return $G$ is increasing. Let $I$ be the maximal
open interval about $p$ following these same pieces for one return. Assume $G$
is not the identity. On at least one side of $p$, all the way to an endpoint of
$I$, $G$ moves points strictly toward $p$. Indeed, if $G'(p)<1$ both sides work
locally and there is at most one other fixed point. If $G'(p)=1$, the fixed
point is double and one side works. Monotonicity prevents overshooting.

Every point on that side follows the periodic sequence of pieces forever. The
endpoint of $I$ on this side is a cut or reaches a cut along the prescribed
branches before the return is complete. Thus some side of some cut has this same
infinite periodic sequence, up to a cyclic shift. Each cut has only two sides.
The successive pieces on a side are uniquely determined for every finite prefix
by one-sided limits and monotonicity. Hence only finitely many periodic
sequences arise. For each, the product for its shortest repeating block is a
fractional-linear map. Its square fixes $p$, since a monotone map has no cycles
of length greater than two. The square has at most two fixed points unless it is
the identity, in which case an open neighborhood of $p$ returns by the identity.
This proves the assertion.

**Why must a round change the representation?** Discard the finitely many
additional $j$ whose $K_j$ contain one of those exceptional points of either
map. On every remaining $K_j$ both maps have nonzero derivative and every
periodic point of each map is repelling. Apply
[Mañé's expansion theorem](https://doi.org/10.1007/BF01217727), with its
[correction](https://doi.org/10.1007/BF01225382), in the
[compact-set form stated by Matheus, Corollary 3](https://matheuscmss.wordpress.com/2010/05/06/axiom-a-versus-newhouse-phenomena-for-benedicks-carleson-toy-models/).
It says that on such a compact forward invariant set for a twice continuously
differentiable interval map, the absolute derivatives of the iterates grow
uniformly at least exponentially. We may apply it separately to $F$ and $D$.
Each agrees near $K_j$ with a smooth interval map. Indeed $K_j$ stays a positive
distance from all cuts, so we can use smooth cutoffs to interpolate to a
constant in the gaps, leaving a neighborhood of $K_j$ unchanged.

Choose $m$ large enough that both $F^m$ and $D^m$ have absolute derivative
greater than two throughout $K_j$. The round $G=D^m\circ F^m$ therefore has
absolute derivative greater than four there. On some open neighborhood of $K_j$
it has absolute derivative greater than two. For all sufficiently large $i$,
**every** representation in $S_{ij}$ lies in this neighborhood, or compactness
would give another limit point outside it. A round stays in $S_{ij}$ at its end,
so the same estimate applies to every succeeding round.

Fix $0\le u<v\le r$. At any repetition $G^u(x)=G^v(x)$ the two derivatives have
different magnitudes, by the chain rule for the intervening rounds. On each of
finitely many pieces these two formulas are fractional-linear. They cannot be
identical at the level of formulas on a piece containing such a repetition, so
equality has at most two solutions there. The finitely many endpoints add only
finitely many more possibilities. Taking all $u,v$ leaves only finitely many
possible starting points, each representing at most one pair. This proves the
theorem. $\square$

The order of the quantifiers matters. The theorem does not assert that some one
pair has infinitely many representations. It also allows an implementation whose
time per request grows with the counts. We look at that possibility next.

## 7. Can we run a two-counter program?

A positive answer would follow if we could implement two unbounded nonnegative
counters with increments and conditional decrements. See
[How Little Do We Need to Compute?, Section 4](minimal_computation.md#4-what-can-two-counts-compute)
for the simulation. We try two encodings. In one the updates are immediate. In
the other the tests are easy. In both cases we need the tests to leave enough
information to continue.

We use a finite control with one positive rational register. At a given
instruction we can branch on finitely many rational cuts and apply a
fractional-linear formula. Section 5.2 places each instruction in its own
interval, so this convention gives no additional storage.

### 7.1 A test that must keep its input

Store the two counts $i,j$ as

$$
 N=2^i3^j.
$$

Multiplication and exact division by 2 or 3 implement the updates. Testing $i=0$
means recognizing the powers of 3 among these inputs. We could keep dividing by
3 until the result is less than 3 and test for 1. But every power of 3 would
then leave us with 1. How would we know which power to use for the next
instruction?

[Kurganskyy, Potapov and Sancho Caparrini, Section 4](https://www.cs.us.es/~fsancho/ficheros/TurkuDef.pdf#page=13)
use a degree-two operation to keep a copy during a test. For example $N+1/N$
lets us subtract 2 repeatedly, reading parity from the integer part and
recovering $N$ from the fraction for $N>1$. No single fractional-linear branch
can produce $N+1/N$ on infinitely many inputs. Cross multiplication would give a
polynomial identity, impossible since $(N^2+1)/N$ is already in lowest terms.
This leaves the possibility of a loop taking a different number of steps for
each input.

### 7.2 Follow the instruction for very large inputs

Imagine running a proposed test without specifying $N$ beyond saying that it is
sufficiently large. For any fixed number of steps there is a common path for all
sufficiently large $N$. Along a fixed prefix the register is a fractional-linear
function of $N$. It approaches a rational point from one side or goes to
infinity. Each of finitely many cuts therefore gives a fixed answer eventually.
The required size of $N$ may increase with the length of the prefix.

Record the instruction, the limiting point and the side of approach at each
step. At infinity record the direction of escape. This record determines its
successor, since each branch is strictly monotone on a sufficiently small
one-sided neighborhood. It can disagree with the instruction taken **at** an
endpoint.

**Theorem 7.** Suppose a deterministic test terminates on every $2^i3^j$,
reports whether $i=0$ and retains enough information to distinguish every pair
of different inputs. Then its record for large inputs is infinite and never
repeats an instruction with the same limiting point and side. In particular no
test with an eventually periodic record works, even with no bound on its running
time.

**Proof.** A finite record ending in a return gives the same answer for all
sufficiently large inputs. Both answers occur arbitrarily far out. Suppose
instead that a record repeats. Let $F$ be the register update along the prefix
up to the first occurrence and $G$ the update around the resulting cycle. Use
the coordinate $s=F^{-1}(x)$ at the cycle entrance, so the first visit has
$s=N$. The cycle acts by

$$
 H=F^{-1}\circ G\circ F.
$$

It fixes infinity and preserves the side $s\to+\infty$. Thus $H(s)=a s+b$ with
rational $a>0,b$. There is a threshold $T$ above which the entire cycle follows
its prescribed branches and makes no return from the test.

If $a>1$, or $a=1$ and $b\ge0$, all sufficiently large inputs stay in the cycle
forever. If $a=1$ and $b=-p/q<0$ for positive integers $p,q$, take two large
powers of 3 congruent modulo $p$. After a whole number of cycles the larger
reaches exactly the smaller one's entrance configuration. No deterministic
continuation can recover which input was given.

It remains to consider $0<a<1$. Put $h=b/(1-a)$ and $\lambda=1/a$. Each cycle
divides $s-h$ by $\lambda$. Choose $K>0$ large enough that $h+K>T$. Sample each
sufficiently large input on the unique cycle visit where

$$
 K\le s-h<\lambda K.
$$

All earlier visits were above threshold. The sampled coordinate is

$$
 s=h+K\lambda^{\{\log_\lambda((N-h)/K)\}},
$$

where braces denote fractional part. Every sampled point has the same
instruction. Different inputs must give different points, or they would have
identical continuations.

The samples with $i>0$ are dense in this interval. At least one of
$\log_\lambda 2$ and $\log_\lambda 3$ is irrational, since otherwise positive
powers of 2 and 3 would be equal. In the first case take $N=2^m$ for $m\ge1$,
and in the second take $N=2\cdot3^m$. In either case the logarithms modulo 1
follow an irrational rotation plus a constant and an error $\log_\lambda(1-h/N)$
tending to zero. Every tail of an irrational rotation is dense. Indeed,
pigeonholing multiples modulo 1 gives a positive iterate arbitrarily close to
zero on the circle. Repeating that small step in its direction goes around the
circle with arbitrarily small gaps. The vanishing error preserves visits to
every open interval.

Now take the infinitely many distinct samples from $N=3^j$. Only finitely many
sampled points can ever land exactly on an instruction cut before returning.
Otherwise two would visit the same instruction at the same cut, erasing the
distinction between their inputs. Include any poles or singleton tests among
these cuts. Choose a power-of-3 sample avoiding them. Its finite terminating
path uses strict comparisons, so a whole neighborhood follows it and returns the
same answer. That neighborhood contains a sample with $i>0$, a contradiction.
$\square$

The argument also applies to a conditional decrement. Given the branch taken and
the resulting counts, one can reconstruct the original counts. It applies when
the input is supplied through a fixed invertible fractional-linear change of
coordinate, by prepending that change to the test. It gives no contradiction for
a nonrepeating limiting path.

### 7.3 Storing the counts one exponent higher

Try $X=2^N$ with $N=2^i3^j$. Now there is a particularly simple test that
returns the exact input. Start with $X+1$ and divide by 2 until the register is
in $[1,2)$. Count the divisions modulo 2 or 3 in the finite control. Since
$N\ge1$, exactly $N$ divisions leave

$$
 1+2^{-N}.
$$

Subtract 1 and take the reciprocal. We have $X$ back and know whether $N$ was
divisible by the chosen prime. For example $N=6$ gives $65/64$ after six
divisions, and the reciprocal of its fractional part restores 64. The technique
works for any fixed modulus.

The difficulty has moved to the updates. Incrementing $i$ now requires
$X\mapsto X^2$ and incrementing $j$ requires $X\mapsto X^3$. Successful
decrements require the corresponding roots on the promised inputs. The next
bound explains why repeating a fixed number of tricks like the one above cannot
even implement the first increment.

### 7.4 How far can whole arithmetic loops take us?

In addition to a fixed finite list of rational fractional-linear operations,
allow the following as single operations on their indicated domains.

- Replace $t$ by its fractional part.
- For $t>0$, multiply by the unique integral power of 2 putting it in $[1,2)$.

On positive inputs these shortcuts can take arbitrarily many ordinary steps by
repeated subtraction, doubling or halving. We may even retain the number of
repetitions modulo any fixed integer in the finite control. Tests and choices of
branches do not count as changes of the register.

**Theorem 8.** Starting at $X=2^N$, any such program producing $X^2$ requires at
least $\log_2 N-O(1)$ register operations, even counting each shortcut as one.
The constant depends only on the finite list. The same lower bound holds for
$X^3$ and, on the appropriate divisible exponents, for $X^{1/2}$ and $X^{1/3}$.

**Proof.** At a given input write the current value as

$$
 t=\frac{aX+b}{cX+d}
$$

with integers of absolute value at most $H\ge 2$. Allow constant representations
as well. Initially $H=2$ suffices. We need only a representation valid at this
input. In particular the coefficients can depend on all the decisions already
made.

While $X>4H$, a nonconstant linear form $aX+b$ has magnitude between $X/2$ and
$2HX$. A nonzero constant form has magnitude between 1 and $H$. We show that a
single operation needs at most $C H^2$ as the new coefficient bound, with fixed
$C\ge2$.

A fixed matrix gives this immediately by multiplication after clearing
denominators. For fractional part, if $c\ne0$ then $|t|\le4H$, so subtracting
its floor changes coefficients by at most a quadratic bound. If $c=0$ the
fractional part is simply a remainder over $|d|$ since $X$ is an integer. This
gives a constant representation of height at most $H$.

For normalization write $t=X^e u$, where $e$ is the degree of the numerator
minus that of the denominator. Both forms are nonzero here. The estimates give
$1/(4H)\le u\le4H$. Since $X$ is a power of 2, normalizing $t$ gives exactly the
normalization of $u$. If $e=1$, represent $u$ as $(aX+b)/(dX)$. If $e=-1$, use
$bX/(cX+d)$. For $e=0$ keep the original representation. The remaining power of
2 needed to normalize $u$ has numerator and denominator at most $8H$.
Multiplication gives the claimed bound.

Starting from 2, the recurrence $H_{r+1}=C H_r^2$ gives
$\log_2 H_r\le (1+\log_2 C)2^r$. As long as $H_r<X^{1/4}/8$, every preceding
step satisfies the size hypothesis. At this height a nonzero positive result is
either at most $4H_r$, or at least $X/(2H_r)$ and at most $2H_rX$. Indeed only a
linear numerator over a constant denominator can exceed $4H_r$. For sufficiently
large $X$ neither range contains a requested power or root. Therefore
$H_r\ge X^{1/4}/8$ is necessary. Taking logarithms twice proves the bound.
$\square$

For the counter encoding this gives at least $i+j\log_2 3-O(1)$ operations. An
unbounded sequence of shortcuts is still allowed in the original universality
question. Also, the bound counts single fractional-linear steps outside the two
shortcuts. It makes no claim about treating some other entire loop as one
operation.

## 8. Could the two necessary conditions be sufficient?

There are two reasons we might hope a table is computationally powerful. It may
have a nonrepeating orbit with unbounded reduced determinants as in Corollary 5.
It may also have a nonrepeating one-sided record of the kind required by Theorem
7 for the first counter encoding. Both can happen even when every rational
point-to-point question is decidable.

Consider a standard example from the
[study of rational base expansions](https://arxiv.org/pdf/1510.04121#page=11).
On $[0,1)$ take the fractional part of $3x/2$. Fix 1 separately. The two
matrices on $[0,1)$ are

$$
 \begin{pmatrix}3&0\\0&2\end{pmatrix},\qquad
 \begin{pmatrix}3&-2\\0&2\end{pmatrix}.
$$

After $k$ steps the diagonal entries are $3^k$ and $2^k$, which are coprime. No
common factor can be removed. Thus $D(P_k)=6^k$.

Start at $1/2$. Each new reduced denominator is twice the preceding one, since
the numerator stays odd and the denominator is a power of 2. This orbit never
repeats and avoids the fixed point 0. It also misses the cut $2/3$, so the
limiting path from just above $1/2$ follows these same distinct points. For a
large input $N$ we can approach that limit by starting at $1/2+1/(4N)$.

Nevertheless, write any input in $[0,1)$ in lowest terms as $m/n$. Each step
gives $(3m-2en)/(2n)$ with $e$ either 0 or 1. Once $n$ is even, the numerator is
odd, so the exponent of 2 in the denominator increases by one forever. We can
stop with a negative answer once it exceeds that of the target, provided no
previous step hit the target. While the denominator stays odd it divides its
predecessor, because the extra 2 must have canceled. There are only finitely
many such fractions in the interval. Direct iteration therefore finds a hit, a
repetition or an even denominator. This decides reachability.

## 9. Can we always certify that an orbit misses the target?

A positive answer would rule out universality. Search for a hit by iterating the
map. In parallel search for a set $I$ of rational points containing the start,
excluding the target and satisfying $f(I)\subseteq I$. Such a set is called a
forward invariant. We need a way to check the certificate without testing
infinitely many individual points.

### 9.1 Certificates we can check

Call a set **regular** if a finite automaton recognizes its positive members in
the L and R notation of Section 2, with a separate flag for zero. This includes
every finite union of intervals with rational ends, restricted to rational
points, by Lemma 1.

**Lemma 9.** Given a table and a regular set $I$, we can compute a finite
automaton for $f(I)$. Consequently we can check a proposed regular invariant.

**Proof.** We use the finite-word version of
[Raney's transducer construction](https://doi.org/10.1007/BF01355980). See also
[Řada and Starosta, Section 2](https://arxiv.org/pdf/1901.01383#page=4). Here
are the details needed for rational endpoints and both orientations.

Separate zero, the cuts and any points mapping to zero. There are only finitely
many of them. By Lemma 1 a bounded prefix of the word decides which remaining
piece applies. Handle short words individually. For each long enough prefix let
$C$ be its product of L and R matrices. The possible inputs with that prefix are
$C(t)$ for arbitrary positive rational tails $t$. The chosen branch $A$ sends
all points with this prefix to positive values. Thus $AC$ can be scaled to a
nonnegative integer matrix. Indeed the denominator has constant sign on the open
interval of tails, and once it is positive, the numerator is positive there too.
Both linear forms must then have nonnegative coefficients.

When the top row dominates the bottom row entry by entry, subtract the bottom
row from it and emit R. This factors R off the left of the matrix. In the
opposite case subtract the top row from the bottom and emit L. Repeat until the
rows are incomparable. Each subtraction reduces the sum of the entries. For each
input letter remaining in the tail, multiply on the right by its matrix and
repeat the same reductions.

There are only finitely many reduced matrices for each initial prefix. The
absolute determinant $d$ is unchanged. After possibly exchanging the rows for
this estimate, write them as $(a,b)$ and $(c,e)$ with $a>c$ and $e>b$. Then

$$
 d=(a-c)e+c(e-b)=(e-b)a+b(a-c).
$$

All entries are at most $d$. On exhaustion of the input, emit the word for the
remaining matrix applied to 1, the value of the empty tail. This gives a finite
device reading one word and emitting its image. Combine its states with those of
the input automaton and label the paths by their outputs. Expanding finite
output blocks into individual letters and allowing empty transitions gives an
automaton for the image. Check whether $f(I)$ intersects the complement of $I$
by finite graph search. $\square$

### 9.2 When does this search succeed?

**Proposition 10.** Every rational orbit that misses the target and eventually
repeats its sequence of branches has a regular invariant excluding the target.
The points themselves need never repeat.

**Proof.** A repeating point gives a finite invariant. Otherwise discard a
finite prefix and take twice the period of the branch sequence. On the interval
of points following that block the return map $G$ is increasing and
fractional-linear. Indeed each successive branch restriction cuts out an
interval by monotonicity, and doubling the period makes the orientation
positive.

The successive block starts are strictly monotone and converge to some $z$ in
the closed unit interval. The formula for $G$ has no pole there, since the
images are bounded. Thus $G(z)=z$ by continuity of the formula, even if the
actual table uses another branch at $z$.

Suppose the starts increase, the decreasing case being symmetric. There are only
finitely many points in the block domain that hit the target during this block,
since each partial product is injective. Choose a late block start $r$ so that
$[r,z)$ avoids them. This interval is in the block domain and maps into itself
by monotonicity. For rational $z$ we are done with the block starts.

For irrational $z$ the block domain has rational ends, so $z$ is interior. The
fixed-point equation is a nonzero rational polynomial equation of degree at most
two. Its irrational root is simple. Thus $G(t)-t$ changes sign there, and a
rational $s$ just above $z$ satisfies $G(s)<s$. Extend the interval to $[r,s]$.
It still avoids the forbidden points, which are rational, and maps into itself.

In either case take the rational points in the interval and all their images at
intermediate phases of the block. Include the discarded finite prefix up to $r$.
The union is invariant, avoids the target and is regular by Lemma 9. $\square$

### 9.3 A counterexample to completeness

**Theorem 11.** Even for the single prime 2 of Theorem 6 there is a rational
start that never reaches the target and has no regular invariant excluding it.

**Proof.** Use the state intervals of Section 5.2. At the entry instruction with
register $t>0$, perform the following routine.

1. Add 1. While the result is at least 2, divide it by 2. Call the result $u$.
2. If $u=1$ or $u\ge3/2$, go to the cleanup routine and halt.
3. Otherwise return to entry with $2/(u-1)$.

Every operation is fractional-linear on its piece. The last update has matrix
with rows $(0,2)$ and $(1,-1)$. Its absolute determinant is 2. Cleanup turns
every halting branch into a visit to a single target.

Start with 4. At entry with $t=2^k$, $k\ge2$, the loop produces $u=1+2^{-k}$.
The next entry is $2^{k+1}$. So every power of 2 from 4 onward occurs at entry
and the computation runs forever.

Suppose a regular invariant certified this run. In state $j$ the chart $E_j$
prefixes the word by $L^j R$, since $E_j(t)=L^j(R(t))$. An integer $m\ge1$
therefore has word $L^j R^m$ there. Membership along these integers is
eventually periodic, by repetition of the automaton state while reading R. Let
$d>0$ be an eventual period.

For large $k$ the invariant contains $2^k$ at entry and hence every larger
integer congruent to it modulo $d$. Some such integer $m$ satisfies

$$
 3\cdot 2^{k-1}\le m+1 <2^{k+1},
$$

because the interval eventually has length greater than $d$. The loop then gives
$u=(m+1)/2^k\ge3/2$. This input reaches the target, contradicting invariance.
$\square$

The earlier example in Section 5.3 concerned one automaton recognizing all
successful inputs. Here even a certificate tailored to **one specified
unsuccessful input** fails. The powers of 2 themselves give a short mathematical
proof of nontermination. The obstruction concerns the language used to express
that proof.

### 9.4 What would a universal table have to evade?

Fix the table and the target. Call a rational start **safe** if its orbit misses
the target. A computably enumerable list of safe points may run forever and need
never announce that a particular point is absent. Two orbits **meet** if some
point appears in both, possibly at different times.

**Theorem 12.** Suppose a table is universal in the sense of Section 1.1. Given
any computably enumerable list of safe points, one can effectively produce an
infinite sequence of encoded inputs whose orbits

- are safe and pairwise disjoint,
- never meet any orbit from the list,
- admit no regular invariant excluding the target,
- have unbounded reduced determinants and no eventually periodic branch
  sequence.

The construction uses the proposed universal encoding.

**Proof.** Enlarge the list by enumerating every point certified safe by a
regular invariant. Lemma 9 lets us test every finite automaton in turn. Also
enumerate points for which some determinant bound passes and the resulting
decision procedure in Theorem 4 answers no. Run all searches in parallel.
Finally enumerate every point whose orbit meets an orbit already listed.
Equality of two rational iterates is decidable, so we can search all pairs of
times. A meeting alone does not exclude a visit to the target **before** the
meeting. Require that the new point avoids the target up through its meeting
time. Its remaining tail is then safe.

We use the standard diagonal argument for the
[productive complement of the halting set, Proposition 5C.2](https://www.math.ucla.edu/~ynm/lectures/lnl.pdf#page=196).
Let $E(e)$ encode program $e$ running on its own index. Write a program that on
input $n$ waits for $E(n)$ to appear on the enlarged list and then stops. Let
$e$ be its index. If $E(e)$ appeared, the program would halt on $e$,
contradicting safety of the list. Thus $E(e)$ stays off the list and the program
runs forever on $e$. By universality $E(e)$ is safe.

Add this point to the original list and repeat the construction. Every new orbit
avoids all earlier ones because it is safe and would otherwise have been
enumerated by the meeting test. Proposition 10 excludes eventual periodicity of
the branch sequence. $\square$

### 9.5 A result for a fixed table

**Corollary 13.** Fix a table and a target. Among safe inputs, set aside every
input with a regular invariant excluding the target and every input with bounded
reduced determinants. If the remaining orbits fall into only finitely many
classes under meeting, reachability of this target is decidable for this table.

**Proof.** Meeting is an equivalence relation because two orbits agree forever
after they meet. Choose one rational representative per remaining class. A
program can contain that finite list as constants. On input $x$, search
simultaneously for a hit and for membership in the enlarged safe list of Theorem
12 starting with those representatives. One search must succeed. $\square$

This gives existence of a decision procedure for the fixed table. It does not
tell us how to extract the representatives from the table. Even if there are
infinitely many classes, Theorem 12 rules out universality when no algorithm can
produce an infinite sequence of representatives of distinct remaining classes.
That conclusion alone would give no decision procedure.

## 10. What remains to be shown?

Theorem 6 makes the general question equivalent to asking whether **some finite
set of prime multipliers and divisors** makes the single stack universal. Every
finite table uses only finitely many primes. Conversely a universal machine with
such a set gives one fixed table and one halt point. The smallest nonempty case
to try is $S=\{2\}$. The example in Section 5.3 explains why the ordinary
pushdown proof fails there.

The two counter encodings in Section 7 leave different tasks. With $2^i3^j$ a
successful zero test must exploit a nonrepeating limiting path. With
$2^{2^i3^j}$ the missing operations are exact powers and roots on the encoded
inputs. Theorem 8 permits routines whose lengths grow with the counts. Other
encodings could avoid both requirements. Section 6.4 applies across all
encodings of two reusable counters. Either there is no uniform time bound per
request or repeatedly restoring the counts can require arbitrarily many distinct
representations of a single pair.

For a negative answer, Section 9 gives a test that can rule out a particular
table even when some products have unbounded determinants. Theorem 11 prevents
us from completing the argument by searching for regular invariants alone. We
have neither ruled out the infinite family required by Theorem 12 for all tables
nor built a table simulating every program. The general question remains
unresolved here.
