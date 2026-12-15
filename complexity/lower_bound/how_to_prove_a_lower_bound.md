# How to Prove a Lower Bound

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

_December 15, 2026_

## Abstract

An Observer can find the midpoint of a segment with two decisions about one new
Entity. Suppose we had a million possible input segments. Would the Observer
need a million ways of finding the midpoint?

One construction works on all of them. This is the difficulty with counting
answers to a geometric problem. Even a single course of action can produce
infinitely many different lengths.

We give several ways to prove what every algorithm must do. For a family
specified by one variable point, we bound the number of input positions that can
each be isolated by a short execution. The bound allows creation, Change,
arbitrary finite Collections in a question and constructions that leave the
input line. We apply it to
[the greatest common divisor](../gcd/the_cost_of_finding_the_gcd.md).

## 1. Who has to do the work?

Give the Observer three individuals A, B and X. Tell it to finish with a fourth
individual if X favors A over B and to finish with three otherwise. Keep the
three fixed.

One question suffices. Why is even that one necessary?

Give the Observer the same three roles in two arrangements. In one X favors A,
and in the other it favors B. Until it asks something, the Observer has the same
instructions and the same identity answers in both. A creation would already
spoil the second case. Stopping would spoil the first.

We just analyzed every possible procedure up to its first question. We knew
nothing about its later instructions. Quite often the best place to start a
lower bound is the first point at which two runs _must_ differ.

## 2. The statement we want to prove

### 2.1 What is supplied?

We use [The Cost of an Algorithm](../algorithm/the_cost_of_an_algorithm.md).
Specify the initial individuals, their designated roles, the promises about
them, which ones must stay fixed, the permitted actions and the observable goal.
A single finite procedure must solve the whole family. Every permitted outcome
of a construction has to work. A failed attempt at an inconsistent placement
cannot be used as a test.

Here are the counts for one run.

| Symbol | Count                                          |
| ------ | ---------------------------------------------- |
| $I$    | Identity tests                                 |
| $R$    | Similarity questions read                      |
| $F$    | Elementary Similarity decisions imposed        |
| $C$    | Fresh individuals created                      |
| $U$    | Applications of Change                         |
| $W$    | Sequential work $I+R+F+C+U$                    |
| $D$    | Length of a longest chain of dependent actions |
| $S$    | Peak stock of individual Entities              |

Write $Q=R+F$ and $K=C+U$. A Change reuses an individual but gives it a new
position in the history. Thus $K$ can greatly exceed the extra stock $C$.

In the usual vocabulary we read or impose an ordinary comparison or the
half-distance comparison of §7.1 of
[Space From Reason Alone](../../space/space_from_reason_alone.md). Compound
procedures pay for all their actions. Our counting results even allow a fixed
expression for any permissible finite Collection in a single comparison. The
expression and its operands have to be determined by the instructions, the given
roles and the answers so far. There is no free selection of an expression based
on hidden information.

### 2.2 The order of the quantifiers

Let $E_N$ be a set of inputs on which we measure the cost. For example, we might
include all inputs up to size $N$. For work, the quantity we seek is

$$
W^*(N)=\inf_{P}\ \sup_{e\in E_N}\ \sup_{h\text{ a run of }P\text{ on }e} W(h).
$$

The infimum ranges over algorithms correct on the **whole family**. A different
procedure can attain the infimum at a different $N$, provided each procedure
still solves the whole family. To prove a lower bound, take any such procedure
and find an expensive run. Different procedures may have different expensive
inputs.

For a lower bound we can give a competitor more freedom, provided all the old
procedures remain available at no greater cost. Restricting competitors to our
favorite construction goes the wrong way. Restricting the _test inputs_ to a
difficult subset is often useful.

## 3. Four places to look

### 3.1 Count what the goal requires

Suppose the goal needs $n$ individuals favoring A, the anchors are fixed and
there are none initially. One creation or Change can add at most one such
individual. A Change to X leaves every other individual's comparison with A and
B alone. Hence $C+U\geq n$. If Change is unavailable, $C\geq n$.

This argument from
[§4.4 of the algorithm paper](../algorithm/the_cost_of_an_algorithm.md#44-what-is-the-value-of-change)
counts the increase of a quantity between the initial and final configurations.
The quantity needn't increase at every step. It suffices to bound how much one
step can help.

### 3.2 Keep a second input possible

In §1 we needed two inputs. A stronger form lets the second input depend on what
the procedure actually asked. Run it on the first. Find a second configuration
in which every answer along that run agrees, every construction on it remains
possible and the result fails.

For instance, in
[§6 of the algorithm paper](../algorithm/the_cost_of_an_algorithm.md#6-global-analysis)
no creation is possible on the all-tie input. Each question along that run
constrains one linear expression on a particular family of drawings. Too few
questions leave a direction in which we can change the drawing and force a
creation. This works for adaptive questions because we preserve the answers to
the ones actually asked.

### 3.3 Bound what one more layer can reach

If a point starts at an integer on a line and every placement is a midpoint or
an extension through another point, then after $h$ layers of placements from
integer inputs, every coordinate is an integer divided by $2^h$. To force a
point at $1/2^n$ requires at least $n$ such layers. A million simultaneous
bisections cannot supply the missing factor of two.

The qualification on placements matters. With other imposed comparisons one can
even construct thirds. Also, the same point could occupy many successive
positions if we allow Change. A chain of $n$ placements needn't require $n$ new
individuals.
[The Cost of Running a Program on a Computer](../computer/the_cost_of_running_a_program_on_a_computer.md#7-the-cost-of-reading-the-last-choice)
gives an example in which the storage bound changes and the depth bound
survives.

### 3.4 Count distinguishable cases

With $r$ three-way questions, at most $3^r$ different answer histories can end
at a stop. If the goal requires $L$ mutually exclusive choices of an _input
label_, and one fixed history can report only one of them, then $3^r\geq L$.
Identity answers about roles already determined by the history supply no further
information here.

What if the result is a new segment? One fixed history can make a midpoint on
every input. Its output length can vary even though no branch has changed. We
need a reason why the same history cannot work over an interval.

## 4. When must the input be isolated?

### 4.1 A test using nearby inputs

Take three fixed individuals on a line. For the proof draw A at 0, B at 1 and X
at $t$ with $0<t<1$. The promised inputs may be just some of the values of $t$.
The Observer gets the three roles and the promise. It never gets $t$.

Suppose the output must include a segment of positive length. At a promised
input $t_0$, assume that arbitrarily close to it there are promised inputs on
which **every** correct output segment is arbitrarily short. More precisely, for
every open interval about $t_0$ and every $\epsilon>0$, there is a promised
input on **each** side of $t_0$ in that interval with every correct output
length below $\epsilon$.

![A fixed construction can vary continuously across inputs. A positive segment at a given input cannot stay correct along an interval requiring arbitrarily short segments.](figures/nearby.svg)

_Figure 1._ On the left a single construction suffices. On the right the
specified values approach zero arbitrarily near the highlighted input. The dots
illustrate selected inputs.

Record one terminating run. Keep every instruction, comparison result, imposed
decision and output role fixed. Allow the input and the positions used in the
run to vary continuously, subject to those same instructions. For this
mathematical test we include unpromised inputs too. At a promised input every
legal realization of the record is a possible run and must succeed.

Near the recorded realization the displayed length stays above half its original
value. If the input coordinate ranges over an interval in this neighborhood,
starting at $t_0$, we get a contradiction. On one of the promised inputs in that
interval the length has to be smaller.

We will use two precise versions of this argument. On a line we can interpolate
directly. In higher dimensions we will count values that are locally constant on
a set of equations. Appendix A explains why the neighborhood argument applies
even at a singular point of that set.

### 4.2 What must be true of the output?

The same proof works with any continuous real quantity of the reported roles
that is positive on the run and forced arbitrarily close to zero nearby. The
reported roles are fixed by the record. A freely supplied procedure that decodes
an arrangement into an arbitrary number would invalidate this step.

We can also use the counting theorems below without the short-segment test. It
suffices to establish the stated isolation property by any argument.

## 5. A bound on the line

**Theorem 1.** Consider $L$ distinct values of $t$ satisfying the two-sided test
in §4. Suppose there is a terminating run on the line at each of them with
$Q\leq q$. Then

$$
L\leq 9^q.
$$

Here and below all runs are of one algorithm, and all three supplied individuals
stay fixed. The only outcomes that can depend on the drawings are comparison
answers. Fixed role changes, loop control and the ordering of independent work
convey no information about the input. The existence of even one short run at
each input suffices for the hypothesis. A lower bound on the worst run follows
immediately.

**Proof.** Choose a fixed order for independent actions. Once earlier answers
are fixed, the prescription fixes the next comparison and its participants. A
fresh label is distinct from all earlier ones and changing its position never
changes its identity. We can therefore follow all identity tests from the record
of roles. We order fresh labels by their creation in this proof, without giving
the Observer an ordering.

A Collection's position is a linear combination of individual positions with
fixed coefficients. Write $a$ and $b$ for the two directed differences from the
subject. The sign of the squared distance gap is the sign of

$$
a^2-b^2=(a-b)(a+b).
$$

Record the signs of both factors, even on an imposed decision. There are at most
nine pairs of signs. They determine the ordinary answer. The extra signs are for
the proof. They need never be read by the procedure.

Each creation or Change supplies a variable for the resulting position. Retain
previous positions in the proof wherever earlier questions used them. Two runs
with the same refined record satisfy the same linear equalities and strict
linear inequalities. Interpolating all corresponding variables preserves these
conditions. Every pair of coexisting individuals is distinct at the start of the
interpolation. Finitely many strict conditions keep them distinct for a
sufficiently short initial part. The same is true of a required nontrivial
change of position.

If the two input coordinates differed, the initial part would cover an interval
on one side of the first input. Section 4 rules this out. Thus the two inputs
agree. The tree of terminating refined records of length at most $q$ has at most
$9^q$ leaves, since a stopping record cannot be the prefix of another. This
proves the claim.

The argument bounds **reads plus imposed decisions**. An algorithm may
substitute one for the other. We haven't proved that it must make this many
reads alone.

## 6. What if the algorithm leaves the line?

### 6.1 Drawing a whole history

We use
[T1 and T3 of the space formalization](../../space/formalized.md#10-representation-theorem-paper-34).
A complete system of answers has a Euclidean drawing. Drawings for the same
answers agree up to similarity. The converse lets us certify a complete system
from any injective drawing.

Pin A and B to the origin and the first unit vector. Use $t$ times that vector
for X. If each stage has dimension at most $d$, the whole run can be drawn
successively in the same $d$ dimensions. At a creation, align the new drawing on
all old individuals. At a Change, align it on the individuals other than the one
being changed. All comparisons on that common part agree, including those
involving Collections. The pinned pair fixes the scale. An isometry between the
two common spans extends to an ambient isometry by completing orthonormal bases.
We can therefore keep the coordinates of each unchanged individual exactly as
they were.

The converse is equally important. Assign a vector to each new position. Keep
the same vector wherever a position persists. If coexisting individuals are
distinct and all the recorded comparisons hold, the drawings give legal stages
with exactly the required preservation. Thus there is no separate variable for
every old point at every step.

This argument uses the rule that the Observer specifies the new position through
the recorded decisions and must accept every consistent realization. Extra
restrictions, such as staying on a specified curve, must be accounted for
separately. A promise to stay on the input line is covered by $d=1$.

### 6.2 The equations for a record

Suppose there are $k$ creations and updates in the record. We have at most

$$
m=1+dk
$$

real variables. The first is $t$. Each remaining block gives a new position. A
question about marks $P,Y,Z$ has squared distance gap

$$
\|P-Y\|^2-\|P-Z\|^2.
$$

This is a polynomial of degree at most two, including for nested Collections.
Put an equation in the record for each tie. Strict answers, distinctness of
individuals and $0<t<1$ are open conditions. Any requirement that a Change alter
some answer is also open here. With A and B pinned, a different system of
answers on the same individuals is equivalent by T3 to a difference in at least
one pairwise distance.

Let $V$ be the real zero set of the tie equations, initially ignoring the open
conditions. In a neighborhood of the recorded run _inside_ $V$ every open
condition still holds. By §4 and Appendix A, $t$ is locally constant on $V$ at
that run. This step saves us from introducing a new variable for each possible
collision.

### 6.3 Counting locally constant values

**Lemma.** On a real zero set of finitely many polynomials of degree at most two
in $m\geq1$ variables, the first coordinate can be locally constant at points
having at most $5^m$ distinct first coordinates.

The lemma counts _values_. One value can occur in many disconnected pieces. We
prove it in Appendix B.

**Theorem 2.** Under the test in §4, suppose the $L$ inputs each admit a run
with at most $r$ reads, at most $k$ creations and updates together and dimension
at most $d$. Then

$$
L\leq 3^r 5^{1+dk}.
$$

**Proof.** There are at most $3^r$ stopping records of read answers. Imposed
decisions are prescribed on each record. Apply the lemma once per record and add
the bounds. Shorter records use no more variables.

In particular, if the work on the chosen runs is at most $w$, then
$L\leq 3^w5^{1+dw}$. In fixed dimension the work grows at least logarithmically
in $L$. With peak stock bounded by $s$, we can take $d=s-1$ by T1. Thus the
product of the work bound and the stock bound must grow at least logarithmically
as well.

## 7. Removing the dimension restriction

### 7.1 How much of the drawing did the run use?

For a run of work $w$, dimension $w+2$ suffices since we start with three
individuals. Using just this estimate in Theorem 2 gives a square root of a
logarithm as a lower bound on work. We can do better.

A comparison uses only one difference of squared distances. Keep its exact value
for every read and every imposed decision in the history. We can often change
the drawing substantially without altering any of these values.

**Lemma.** A record of work $w$ on the three fixed inputs can be realized at the
same $t$ in dimension at most

$$
d_w=2+\lfloor\sqrt{2w}\rfloor.
$$

Here arbitrary intermediate dimensions are permitted. The lemma selects one
realization of the record. It gives no instruction for a procedure to find it.

**Proof.** Work in a drawing of the whole history as in §6.1. Reserve the input
axis. Also reserve one perpendicular direction so that projection onto the
reserved space separates every pair of distinct coexisting points. To see why
one more direction suffices, consider the finitely many nonzero differences
projecting to zero on the input axis. Avoid the hyperplane perpendicular to each
of those differences. Finitely many proper hyperplanes cannot cover a real
vector space. If the input axis already suffices, no second direction is needed.

Write each position as a reserved part and a residual vector. Keep the reserved
parts fixed. On the residual span, of dimension $j$, replace the ordinary
squared length of $v$ by $v^T H v$ for a symmetric positive semidefinite matrix
$H$. The identity is feasible. Each recorded gap imposes one linear equation on
the entries of $H$, since even a Collection uses a fixed linear combination of
residual vectors.

If a Change must actually alter the complete system, keep one nonzero difference
of squared pair distances between its two stages. This costs at most one further
equation per update. Thus the number of equations is at most $Q+U\leq w$.

If $j(j+1)/2>w$, there is a nonzero symmetric matrix $B'$ in the kernel of these
linear equations on perturbations. Reverse its sign if necessary so its largest
eigenvalue $\lambda$ is positive. Then

$$
H=I-B'/\lambda
$$

is positive semidefinite and singular and satisfies all the equations. Apply its
positive semidefinite square root to every residual vector, including old
versions of changed positions. The residual span has decreased in dimension. The
reserved projection prevents every collision. Repeat in the smaller span until
$j(j+1)/2\leq w$. This gives the asserted bound.

The new drawing may change answers the algorithm never used. It keeps each
unchanged individual fixed between successive stages, so even those unasked
answers obey the preservation rules. The output must still be correct because
the algorithm must work for every permitted realization.

### 7.2 A dimension-free work bound

**Theorem 3.** If each of the $L$ inputs in §4 admits a run of work at most $w$,
allowing arbitrary intermediate dimensions, then

$$
L\leq 3^w 5^{1+w(2+\lfloor\sqrt{2w}\rfloor)}.
$$

Compress each chosen run by §7.1 and apply Theorem 2. In particular,
$\log L=O(1+w^{3/2})$, giving a lower bound of order $(\log L)^{2/3}$ for
growing $L$.

A smaller exponent in a lower bound gives no construction that runs faster. To
establish an advantage from higher dimensions one would need an upper bound
there that beats a lower bound on the line.

## 8. What does the proof depend on?

The argument counts finite prescriptions with fixed continuations for answers.
Independent actions can be put in a consistent order for measuring work. If
independent actions can finish together, this count needn't be a lower bound on
depth. A limit of $b$ actions per layer gives $W\leq bD$.

The three pinned roles, one free input parameter and absence of additional
geometric information are hypotheses of §§4–7. Other families may require
different parameter counts or different ways of aligning their stages. When a
task supplies an arbitrary table of answers or a second measuring device, we
must include it in the input.

The proof uses real coordinates, limits and matrix operations. None is a
primitive action of the Observer. The separation between proof and construction
is the one in
[Appendix A of the space paper](../../space/space_from_reason_alone.md).

The [Lean checks](lean/README.md) cover the connected-set argument, the
comparison factors, interpolation of marks and the counting steps given their
respective certificates. The geometric and polynomial arguments that supply
those certificates are proved here.

## Appendix A. Why the projection contains an interval

Choose a closed ball about the recorded realization, small enough that the open
conditions hold throughout it and the reported length stays greater than half
its original value. The portion of $V$ in this ball has finitely many connected
components. To see this, add one variable $u$ and the equation

$$
\|z-z^*\|^2+u^2=r^2,
$$

where $z^*$ and $r$ are the center and radius. Projecting away $u$ gives exactly
that portion. By
[Milnor's Theorem 2](https://www.math.ucdavis.edu/~deloera/MISC/LA-BIBLIO/trunk/Milnor1.pdf)
the zero set upstairs has finitely many connected components. The continuous
image of each is connected, so there are only finitely many downstairs.

These components are compact. Those missing the center stay a positive distance
away from it. Thus if $t$ is not locally constant at the center, its component
contains another value. The projection of a connected set onto a line is an
interval. That interval contains a promised input on which every correct output
is smaller than the retained lower bound, contradicting §4.

Imposing a rational input restriction _before_ taking the projection could
destroy every interval. We use the equations on real variables first and apply
correctness only at the promised inputs.

## Appendix B. Counting values without counting collisions

Let $V$ be given by the equations $g_i(z)=0$ in $m$ variables and put
$F(z)=\sum_i g_i(z)^2$. Thus $F$ is nonnegative, has degree at most four and
vanishes precisely on $V$. For an arbitrary center $c$ and a positive parameter
$e$ minimize

$$
F(z)+e\|z-c\|^2+e^2\sum_{i=1}^m z_i^6.
$$

A minimum exists because the function tends to infinity with the norm. We will
extract one polynomial that every possible first coordinate of a minimizer must
satisfy.

### B.1 A polynomial shared by all minima

At a stationary point, for every $i$,

$$
6e^2 z_i^5=-\partial_i F(z)-2e(z_i-c_i).
$$

The right side has degree at most three in $z$. Consequently we can reduce any
monomial having an exponent at least five by replacing that fifth power using
this equation. Every substitution lowers total degree. Fix an order of
substitution. The coefficients produced are polynomials in the center and
integer powers of $e$, including negative powers.

List the $5^m$ monomials having all exponents below five as a column $v(z)$,
including the constant 1. Reduce each entry of $z_1v(z)$ as just described. This
gives a square matrix $M(e,c)$ with

$$
z_1 v(z)=M(e,c)v(z)
$$

at every stationary point. Since $v(z)$ is nonzero, $\det(TI-M(e,c))$ vanishes
at $T=z_1$. It is monic in $T$ of degree $5^m$. Collect its terms by powers of
$e$ and divide by the lowest power having a nonzero polynomial coefficient. We
obtain a polynomial $P(e,c,T)$ with $P(0,c,T)$ not identically zero and degree
in $T$ at most $5^m$. The division preserves every root for positive $e$.

### B.2 Passing to a locally constant value

Suppose $z^*\in V$ and the first coordinate is constant, say $t^*$, on the part
of $V$ in a ball of radius $r>0$ about $z^*$. Fix $c$ within $r/4$ of $z^*$.
Comparing a minimizer $z_e$ with $z^*$ gives

$$
F(z_e)+e\|z_e-c\|^2
\leq e\|z^*-c\|^2+e^2\sum_i (z_i^*)^6.
$$

As $e$ tends to zero the minimizers stay bounded and every limit point is in $V$
within $r/2$ of $z^*$. Its first coordinate is $t^*$. Take a convergent
subsequence in the polynomial equation. It follows that $P(0,c,t^*)=0$ for every
$c$ in an open ball. A polynomial vanishing on an open ball vanishes
identically. Hence _every_ coefficient of $P(0,c,T)$ considered as a polynomial
in $c$ vanishes at $T=t^*$.

Choose any nonzero coefficient, once for the entire system of equations. It has
degree at most $5^m$ and has every locally constant value as a root. This proves
the lemma.

### B.3 Relation to earlier methods

The idea of bounding computation by the geometry of the possible inputs appears
in Michael Ben-Or's
[Lower Bounds for Algebraic Computation Trees](https://ic.unicamp.br/~rezende/ensino/mo619/Ben-Or%2CAlgebraicComputationTrees1983.pdf).
His component argument uses John Milnor's
[On the Betti Numbers of Real Varieties](https://www.math.ucdavis.edu/~deloera/MISC/LA-BIBLIO/trunk/Milnor1.pdf).
Here we count locally constant values of one coordinate so that open
noncollision conditions need no additional variables. The symmetric perturbation
in §7 is a rank argument of the kind used by Gábor Pataki in
[On the Rank of Extreme Matrices in Semidefinite Programs and the Multiplicity of Optimal Eigenvalues](https://www.convexoptimization.com/TOOLS/Pataki.pdf).
We reserve directions to keep the input and the distinct individuals intact.
