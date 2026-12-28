# Five through eight answers with simple Collections

How many individual Similarity answers can we settle with $k$ answers, using
only individuals and pairs? Let $n=k+2$. By the [label bound](enough.md) this
many Entities suffice even if we have more available.

| Decisions $k$ | Entities $n$ | Individual questions | Exact maximum | Left open |
| ------------: | -----------: | -------------------: | ------------: | --------: |
|             5 |            7 |                  105 |            97 |         8 |
|             6 |            8 |                  168 |           160 |         8 |
|             7 |            9 |                  252 |           243 |         9 |
|             8 |           10 |                  360 |           351 |         9 |

The [constructions](simple_growth.md) attain these numbers. We prove by a finite
check that no choice of questions and answers can improve them. In fact, in
every optimal list **all three answers remain possible for each open question**.

Call an individual question a **loss** if the supplied answers allow both strict
preferences. A tie is then possible too. Scale drawings with opposite signs and
combine them in perpendicular coordinates so the squared distance differences
cancel. We will count only losses, even if there are also questions allowing a
tie and just one preference.

In each row let $L$ be the last column. Suppose a consistent list of $k$ answers
has fewer than $L$ losses. Here $L-1\le n$. In the
[extension check](extend_optimum.md) we also allow ten losses on nine labels.
This works because all exclusions below that cost more than $n$ cost at least
$\min\{12,2(n-3)\}$, which is twelve on nine labels.

The useful fact for the search is that **all the auxiliary lines have a common
order, with at most one pair that can trade places**. We can generate a single
ordered list of positions, try equalities of participant marks on it and test
most of the possible questions one at a time.

## Auxiliary drawings

Write each participant as twice its mark, a sum of two coordinate rows allowing
repetition. For a judge $P$ comparing $Q$ and $R$, put $A=P-Q$, $B=P-R$. On a
column of heights $x$ the test is

$$
H(x)=(Ax)^2-(Bx)^2=((A-B)x)((A+B)x).
$$

Its values add across perpendicular coordinate directions. Append any auxiliary
drawing on which all $k$ tests sum to zero individually. It preserves the
supplied answers at any scale. In particular, any comparison that is not a loss
has a common weak sign on all such drawings. Otherwise large copies of two
drawings would realize opposite strict preferences. We use as many coordinates
as needed. Any resulting $n$ points span at most $n-1$ dimensions after
translation.

Choose one factor per question and make these $k$ rows vanish. We work modulo
translation. Every such selection is independent, giving a line of heights, and
all $2^k$ lines together span the $n-1$ coordinates. Here is why both results
from the smaller cases still apply.

1. A [dependent selection](three_decisions.md#independent-selections) loses all
   three judgments on at least $n-2$ noncollinear triples. This costs $3k>n$.
2. If the lines [fail to span](three_decisions.md#if-the-lines-fail-to-span), we
   get a nonempty group of $r$ questions whose $2r$ factors are in the span of
   their $r$ selected rows. The
   [motion argument](three_decisions.md#moving-a-drawing-along-a-line) costs
   $3k$ again unless all the marks within each of these questions coincide in
   the original drawing and no nonzero assignment to the $r$ rows makes those
   tests all zero. In that remaining case the
   [separation argument](four_decisions.md#why-the-sixteen-lines-must-span)
   gives a positive definite combination on the $r$ coordinates. Projecting the
   original drawing onto a generic line keeps the labels distinct and the
   coincidences intact. This is exactly the closed subsystem excluded for
   [seven and eight labels](../archive/eight.md#a-closed-subsystem) and
   [nine and ten labels](../archive/ten.md#testing-the-closed-subsystem). Only
   the closed subsystem checks from those proofs are needed. To repeat all four
   with one program, run the [closed subsystem verifier](../archive/common.cpp)
   using the command in the nine and ten label proof with `for n in 7 8 9 10`.
   Summing the `bases` column over the ranks gives 1,294, 248,371, 52,510,990
   and 13,391,524,896 respectively. The last column is zero at every rank.

We will use the
[two tests on a line](three_decisions.md#two-tests-using-one-line). In brief, if
an individual comparison $f$ is not a loss, then for some sign and real numbers
$\lambda_i$,

$$
P_f=\pm f+\sum_i\lambda_i H_i\succeq0.
$$

Indeed, spanning gives a positive definite sum of the matrices $tt^T$ of the
selected lines, orthogonal to every $H_i$. This justifies separation as in the
[three-decision proof](three_decisions.md#how-to-disqualify-a-proposed-inference).
If $f(t)=0$ at a selected line then $P_f t=0$, treating quadratic forms as
symmetric matrices.

## How large can a tied block be?

Fix a selected line $t$. Write $u_i$ for the selected rows and $v_i$ for the
unused factors. Call $i$ active if $v_i t\ne0$. Within a block of $h$ equal
positions group labels $a,b$ together when their difference $e_a-e_b$ lies in
the span of the active $u_i$. Here $e_a$ extracts the position of label $a$.

A pair in different groups loses the judgment comparing them at each of the
$n-h$ outside labels. The first test on a line requires that difference to be in
the active span. A triple within one group loses all three internal judgments.
Indeed, both individual factors vanish at $t$, so $P_f t=0$ and independence
force $\lambda_i=0$ for every active $i$. Set all inactive $u_i$ to zero. The
two independent differences of the triple can still take arbitrary values,
contradicting the required semidefiniteness of $\pm f$ on this subspace.

Thus for group sizes $s_j$ the block costs at least

$$
(n-h)\sum_{i<j}s_i s_j+3\sum_j\binom{s_j}{3}.
$$

No block has size four or more. One group alone costs at least twelve. With
several groups and $4\le h\le n-2$, the first term costs at least
$(n-h)(h-1)\ge2(n-3)>n$. For $h=n-1$ the bound is at least
$\binom h2-\lfloor h/2\rfloor>n$, since only groups of size two have
$3\binom{s_j}3<\binom{s_j}2$. A block of three must be a single group, since
splitting it costs $2(n-3)>n$. Every such triple therefore loses all three
judgments.

## A common order with at most one exception

### Comparing two lines

Color a pair green if its entries are strictly ordered the same way on both
lines, red if strictly reversed, and leave it blank otherwise.

A triple with just one red edge $xy$ loses the judgment comparing $x,y$ at its
third label $z$. Suppose $t_x<t_y$ and $s_x>s_y$. If $t_z\le t_x$ then
$s_z\le s_y$ since $zy$ cannot be reversed. If $t_z\ge t_y$ then $s_z\ge s_x$.
Strictly between would require both inequalities, which is impossible. Thus $z$
strictly favors opposite endpoints. Reversing one line proves the same for a
single green edge. All these witnesses give distinct lost judgments, even when a
triple has one of each color.

If a color has $m$ edges with $2\le m\le n-3$, each edge has at least $n-1-m$
choices of outsider giving a single-edge witness. This costs
$m(n-1-m)\ge2(n-3)>n$ answers.

Suppose both colors have at least $n-2$ edges. At most one label can lack a
color, since each missing color at a label costs all the witnesses for its edges
with that outsider. Write $a_j,b_j$ for the two degrees at label $j$, $Z$ for
the number of blank edges and $B$ for the number of distinct triples tied
throughout on either line. On a label with both colors, $a_j b_j\ge a_j+b_j-1$.
Allowing one exception gives

$$
W=\sum_j a_j b_j\ge n(n-2)-2Z-(n-2).
$$

Each triple with both colors contributes at most two to $W$ and loses at least
one answer. None of the $B$ tied triples has a colored edge. Since
$\binom h2\le h/2+(3/2)\binom h3$, summing over the blocks on both lines gives
$Z\le n+3B$. Thus losses are at least

$$
3B+W/2\ge(n^2-5n+2)/2\ge2(n-3)>n.
$$

This proves that after orienting the two lines, at most one pair reverses.

### Orienting all the lines

A reversal of $xy$ costs all $n-2$ outsider judgments comparing $x,y$. Another
pair would cost a disjoint set, so at most one exceptional pair can occur
globally.

Orient each line to agree with a single reference line except possibly on this
pair. Any three lines have a common strict pair other than the exception, since
each line ties at most $n$ pairs and $\binom n2-3n>1$ for $n\ge8$. For $n=7$
each line ties at most six pairs, also leaving at least three common strict
pairs. This common pair fixes the relative orientation of any two lines compared
with the reference. Hence their orientations already agree.

Every nonexceptional pair is separated on some line by spanning. Summing the
oriented lines orders all those pairs strictly. If $xy$ reverses, the argument
for a single red edge places every outsider on the same side of both $x,y$ on
the two witnessing lines, strictly relative to each on at least one. Thus $x,y$
are adjacent in the common order, with either internal order allowed. Number the
labels from $1$ to $n$ in this order. Every line has $t_1<t_n$, since equality
would put at least $n-1$ labels in a single block.

### A pair giving positive definiteness

Choose a judge $r$ with at most one loss. If $xy$ is exceptional, choose $r$
outside that pair. This is possible since the $n-2$ outsiders already lose one
judgment each and there are at most three extra losses.

For each comparison allowing just one strict preference, take a realization
giving that preference. Combine them all and any one realization in
perpendicular coordinates. Each of those preferences now holds strictly, since
every contribution has the same weak sign. Choose a farthest label $p$ from $r$
in this combined drawing. Then $rz\le rp$ for all but at most one other label
$z$ in **every** realization. These weak inequalities also hold on every
auxiliary drawing. An opposite strict sign could be appended at large scale.

No nonconstant such drawing can identify $r$ with $p$. Otherwise all but one
label coincide. Translate the common position to zero. All coordinates are then
multiples of the same column. Since every test vanishes on the drawing, it
vanishes on that column. Choosing a vanishing factor of each test makes this a
selected line, contradicting the block bound.

Consequently the span of the supplied tests contains a form positive definite on
the subspace $x_r=x_p=0$. Otherwise separation from the open positive definite
cone would give a nonzero positive semidefinite matrix there orthogonal to all
the tests. Its factorization gives the forbidden drawing. The pair $rp$ is
nonexceptional. Reverse the common order if necessary so $r$ precedes $p$. Since
no line identifies these two labels, normalize all the lines by $t_r=0$,
$t_p=1$.

## An ordered center from the questions

Swap alternatives as necessary so the positive definite combination just found
is $\sum_i w_i((A_i x)^2-(B_i x)^2)$ with $w_i\ge0$. The $k$ first arms $A_i$
must be independent on the $k$-dimensional subspace with $x_r=x_p=0$. Every
weight must be positive too. Otherwise some nonzero vector there would
annihilate every positive term.

Let $s_i$ range independently over $[-1,1]$. Solve

$$
(A_i+s_i B_i)x=0,\qquad x_r=0,\quad x_p=1.
$$

The solution is unique. A nonzero solution of the homogeneous system would make
the definite combination nonpositive. At the corners we get the selected lines,
since the rows are just the two factors.

**Every point on a face is a convex combination of its corners**, with all
weights positive in the relative interior. This statement concerns the solutions
$x(s)$. The determinant and each Cramer numerator are affine in each $s_i$
separately. Interpolate all of them on the face. The determinant has constant
nonzero sign, so dividing gives the desired combination with weights
proportional to the ordinary interpolation weights times the absolute corner
determinants.

In particular $x_n-x_1$ is strictly positive everywhere by the common order. We
can normalize by $x_1=0$, $x_n=1$ instead. The homogeneous solution space of the
$k$ rows consists of translations and multiples of the original solution, so the
new system is again nonsingular throughout the cube. The same interpolation
proof works in this normalization.

Call the solution at $s=0$ the **center** $z$. All nonexceptional pairs are
strictly ordered here, since the lines span and every corner has positive
weight. If the exceptional pair exists, order its two labels by their positions
at the center. They are adjacent and might coincide. Thus $z$ is sorted and has
at most one repeated pair. Every $A_i z=0$ equates two participant marks.

### Which comparisons cost a loss?

Take three labels $a<b<c$ that do not contain both members of the exceptional
pair. On every solution $x_a\le x_b\le x_c$. Write

$$
g(x)=x_a+x_c-2x_b.
$$

If the middle judgment is not a loss, $g$ has a common weak sign at all corners
and hence throughout the cube. Indeed the other factor is $x_a-x_c$, and when it
vanishes all three positions agree. The sign of $g$ cannot be zero at the
center, since that would make it zero on all the spanning lines.

Consequently we charge one loss per midpoint at the center and one per
additional middle judgment whose sign reverses from the center. If an
exceptional pair appears, replace the charges on its containing triples by the
$n-2$ lost judgments comparing that pair. We can always count one witnessed loss
per distinct triple before knowing the exception. This explains the center
filters. Allow at most $L-1$ midpoints for a distinct center. A repeated pair
already costs $n-2$ and belongs to no midpoint triple, leaving at most
$L-1-(n-2)$ midpoints elsewhere.

### Testing one question before selecting the others

Keep one parameter at $s_i=1$ or $-1$, and all others at zero. Call this
solution $x$ and write $u=A_i+s_i B_i$. There is a stronger test than just
looking at reversals.

**If an individual judgment outside the exceptional triples is not a loss and
exactly one of its two factors vanishes at $x$, that factor must be proportional
to $u$.**

To see this, let $d$ be the vanishing factor. If two alternatives coincide,
their difference has constant weak sign throughout the cube. Otherwise the judge
is at their midpoint, and the previous sign argument applies. Either way $d$
vanishes at all corners of this face, since $x$ is a strictly positive
combination of them. Thus $f$ vanishes and $P_f$ annihilates the span of these
corners.

For $j\ne i$ with $B_j x\ne0$, some corner $t$ on the face has $B_j t\ne0$. Its
neighbor $t'$ across parameter $j$ has the other factor zero. It also has
$B_j t'\ne0$. Otherwise both factors vanish there and uniqueness gives $t'=t$, a
contradiction. At their average all the $H$ tests vanish except

$$
H_j((t+t')/2)=-(B_j t)(B_j t')\ne0.
$$

Both $f$ and $P_f$ vanish there, so $\lambda_j=0$. For every other $j\ne i$ both
arms vanish at $x$, so $H_j x=0$ in matrix notation. Now $P_f x=0$ gives the
claim. The contribution of $f$ is a nonzero multiple of $d$ and only a multiple
of $u$ can cancel it.

In particular, if two labels coincide at $x$ and their difference is not
proportional to $u$, each outside label at a different position gives a loss on
its triple. An exceptional triple already costs a loss. No block of $h\ge3$
labels can coincide at $x$. At most one pair in it has difference proportional
to $u$, so this would cost at least $(\binom h2-1)(n-h)>n$ distinct triples. For
$h=3$ the bound is $2(n-3)$. For $4\le h\le n-2$ use the same estimate as for a
tied block, and $h=n-1$ gives $\binom{n-1}2-1>n$.

### Checking the two switches together

With the first arms fixed, take $y$ zero at both endpoints and satisfying
$A_j y=D\,\mathbf{1}_{i=j}$ for some $D>0$. We use a positive integer scaling of
the center. The two solutions up to positive scale are

$$
x_\pm=(D\pm B_i y)z\mp (B_i z)y.
$$

The determinant test requires $|B_i y|<D$. Substitution verifies the formula.
The choices of $B_i$ can be tested independently since these positions use no
other second arm.

If every possible exceptional pair is already too expensive, we can check both
switches at once. For each adjacent pair we add $n-2$ to the number of midpoint
triples at $z$ **excluding** those that contain that pair. If all these sums
reach $L$, we have a fixed order. Every adjacent gap that closes on either
switch must be proportional to its switched row. Otherwise its $n-2$ outside
judgments are additional to the center's middle judgments. A switched row with
nonzero prefix sums all of one sign can therefore have only one nonzero prefix
sum. Indeed, writing it in consecutive gaps shows that every gap with nonzero
coefficient must close, and a row requiring several gaps to close cannot be
proportional to any one gap.

For a gap $h$ with $hz>0$, check

$$
\left|(B_i y)-(B_i z)\frac{hy}{hz}\right|\le D.
$$

Only the smallest and largest adjacent gap ratios $hy/hz$ need checking. At
equality we also check the required proportionality, including whether several
gaps attain that extreme. For a midpoint row $g$ with $gz\ne0$, charge a loss if

$$
|(B_i y)(gz)-(B_i z)(gy)|\ge D|gz|,
$$

except when the contact is explained by a proportional switched row. Equality
means a touch and a strict inequality means a reversal. The implementation uses
integer products and checks up to sixteen midpoint rows in parallel. When an
exception remains possible the program instead checks the two positions
individually, allowing that exception.

## Generating the centers

The [center generator](center_lines.hpp) enumerates integer positions up to
translation, positive scaling and reflection. Merge a repeated pair if present.
On the $m$ distinct positions the first arms have rank $m-2$, since any solution
there extends to one on the original labels. A nonzero equality of marks at
distinct positions can only take the form

$$
x_i+x_l=x_j+x_k,\qquad i<j\le k<l.
$$

We allow $j=k$ for a midpoint. Fix $x_1=0$ and divide the coordinates by their
greatest common divisor. Keep the lexicographically smaller list under
reflection. For $m=n-1$ try duplicating each position, breaking any remaining
reflection symmetry. A midpoint involving that position counts twice.

### Cutting the cone of possible gaps

Start with positive successive gaps. By reflection the first gap is at most the
last. Process equality separately, identifying the two gaps. For the strict case
use the first $m-2$ gaps and the excess of the last gap over the first. All the
free coordinates are positive. The initial equality itself is an allowed
equation.

Store the extreme rays of the closed nonnegative cone cut out by the equations
so far. Initially these are the individual coordinate rays. A further
independent equation can hold with all free coordinates positive exactly when it
takes both signs on the rays. A positive combination of all rays can then be
made to satisfy it, reducing dimension by one.

Keep rays on the cut. For each adjacent pair of rays on opposite sides, add the
positive combination on the cut. Indeed a new extreme ray lies in a smallest old
face. The cut lowers its dimension by at most one, so the old face was a ray or
a two-dimensional face. Two rays are adjacent exactly when no third ray has
support contained in their combined support. Their smallest common face is given
by their common zero coordinates, since their sum is positive on the remaining
coordinates.

Take equations in a fixed order. Every target line has a greedy generating path,
always taking the first independent equation true there. Skip any cut that newly
implies an earlier equation throughout the child. That earlier equation would
have been selected first. It must have taken both signs on the parent since the
cut meets its relative interior.

In dimension three, take any three extreme rays as a basis. They are independent
since a pointed two-dimensional cone cannot have three extreme rays. The cross
product of the evaluations of two remaining equations gives their common line in
this basis. Skip zero cross products. With just three rays the coefficients must
be strictly of one sign. Otherwise check each gap and any required end-gap
inequality directly. Finally test reflection and the greedy order. No earlier
independent equation may hold, and any intervening equation true on the line
must be proportional to the first on the current span.

## Generating all bases without trying dependent sets

At each center, return to **all** the equalities of distinct marks. Their rows
are the possible first arms. Try each basis of $k$ rows. For every arm either
mark can be the judge and every remaining mark can be the other alternative.
This includes every legal question.

The verifier chooses one initial basis and calls the remaining rows extras. Give
the original rows and the extras fixed orders. For any other basis, form its
parent by inserting the first missing original row. Expand it in the current
basis and remove the first extra having nonzero coefficient. Such an extra
exists by independence of the original rows. Each parent step removes one extra,
so reversing these steps visits every basis once.

In a step away from the root, replace original row $j$ by extra $i$. Only
original indices smaller than every currently missing original index can be
removed. The coefficient of $j$ in $i$ must be nonzero. Also $i$ must have zero
coefficient at every smaller extra already in the basis. These are exactly the
conditions that its parent step undoes this exchange.

Here are two savings in this enumeration.

- Once a candidate extra has a nonzero coefficient on a smaller selected extra,
  it stays blocked. If a later exchange would remove that nonzero coefficient,
  the incoming row must itself have a nonzero coefficient there, so it must be
  even earlier. It then becomes a new blocker. A row with no coefficient on a
  still removable original row also stays unusable.
- If every remaining usable extra has zero coefficient in a basis slot, neither
  the row in that slot nor its normalized dual direction can change in the
  subtree. Test its possible second arms just once. If none pass, discard the
  entire subtree.

For the remaining bases combine the surviving choices, starting with the
shortest lists. After choosing $d$ second arms, check all $2^d$ signs on those
arms with all other parameters zero. Require the determinant to keep its sign,
at most one common exceptional pair, and fewer than $L$ losses. At full depth
discard families whose corner lines fail to span, using the
[release argument](../archive/eight.md#which-equations-can-vary) from the
center. Finally count individual judgments separately on every corner using the
two tests from the three-decision proof. Any surviving case would require
further analysis.

## Integer arithmetic

All the first arms are sums of at most two differences of individual rows. Their
minors of order $j$ have magnitude at most $2^j$ by multilinearity. For one
difference per row every minor is $0$ or $\pm1$. Expand along a row with at most
one nonzero entry, or use that the row sums vanish if every row still has two
entries. A switched row uses at most four differences, so the corresponding
bound is $4^j$.

In the center generator, an extreme ray is determined by the imposed equations
and zero coordinates. The end-gap equality and zero gaps also use at most two
differences per row. Thus every primitive ray coordinate is bounded by
$2^{m-2}\le256$ by signed minors. Each evaluation on a ray is a difference of
interval lengths. Forming the final cross product and evaluating the resulting
line uses at most $6\cdot256^3$ in magnitude per coordinate. Even the sum of two
such coordinates fits signed 32-bit arithmetic. In dimension $d$ each ray is
specified by $d-1$ independent zero coordinates in the current span, so there
are at most $\binom{9}{d-1}\le126$ rays.

Use the square matrix of the current equations and the two endpoint conditions.
Store its inverse columns $C_j$ scaled by the absolute determinant $D$. When we
add row $b$ to row $i$, put $D'=D+bC_i$. During interpolation require $D'>0$.
The updated columns are

$$
C'_j=\frac{D'C_j-(bC_j)C_i}{D}.
$$

This follows by multiplying by the new matrix. During basis construction we also
allow a negative determinant ratio and reverse the common sign in that case.
Before switching, the determinant and columns are bounded by $2^k\le256$. During
switching the bound is $4^k\le65536$. All divisions are exact. For speed the
code removes the power of two in the divisor, then divides by its odd part by
multiplying by its inverse in unsigned 32-bit arithmetic. The exact signed
quotient fits by the minor bound. Compile with `-DCHECK` to check the result by
multiplying back and to check the bounds on switched determinants and columns.

Products in the switched updates and the final corner tests use signed 64-bit
arithmetic. Testing the sign of a midpoint row against the center only requires
32 bits. On the sorted center the row has magnitude at most $2\cdot256$, and on
a switched column at most $4\cdot65536$. Their product has magnitude at most
$2^{27}$. This lets the program check sixteen products at once on AVX-512.

## Running the verification

Compile [more_decisions.cpp](more_decisions.cpp) with a C++20 compiler
supporting OpenMP and 128-bit integers. The program generates small batches of
centers and shares the work between threads. There is no file of precomputed
candidates. On a machine with AVX-512 it uses vector instructions for the same
integer tests.

```sh
for k in 5 6 7 8
do
  g++ -std=c++20 -O3 -march=native -fopenmp -DDECISIONS=$k \
    ai/inference/collections/support/more_decisions.cpp -o /tmp/more-decisions
  OMP_NUM_THREADS=16 /tmp/more-decisions
done
```

Use `-DPROGRESS` for periodic counts. The eight-decision run accounts for most
of the time. A nonzero exit status reports a survivor or a failed check.

| Stage                                      |   Five |       Six |       Seven |          Eight |
| ------------------------------------------ | -----: | --------: | ----------: | -------------: |
| Centers after the midpoint limits          |  3,212 |   129,872 |   8,455,423 |    825,685,198 |
| Bases examined after subtree pruning       | 47,005 | 2,090,688 | 273,897,127 | 30,601,849,269 |
| Bases with at least one option per arm     |  7,642 |   233,505 |  30,180,880 |  2,748,177,052 |
| Families passing the sign and order checks |  1,096 |     6,992 |     564,141 |     17,544,512 |
| Remaining after spanning and corner tests  |      0 |         0 |           0 |              0 |

Every improvement would have survived the last test. The four zeros therefore
prove that the maxima are **97, 160, 243 and 351**, including when the supplied
answers may be ties.

GCC and Clang gave identical counts at every stage for seven and eight
decisions. The Clang run also checked the exact divisions and minor bounds with
`-DCHECK`. The scalar version compiled with GCC and `-march=x86-64-v3 -DCHECK`
matched every count for five, six and seven decisions.

As a cross-check, a second run for seven decisions generated bases directly in
increasing row order and omitted the early tests for ties at a single switch. It
examined 872,284,252 bases and sent 59,649,435 families to the final tests.
Again none survived.

As a positive control, repeat six decisions with `-DLIMIT=9`, allowing eight
losses. Two families remain. They describe the same tests up to signs and
include the
[six-decision example](simple_growth.md#six-answers-that-settle-160-questions).
