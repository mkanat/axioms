# Counting reversals gives the exact maximum

Here is a formula for the maximum $F(k)$ for simple Collections. It uses just
the **questions** to compute the maximum over all possible choices of questions
and answers. It is still a finite optimization. We do not yet know a short
expression comparable to the [bounds](simple_growth.md).

Take $n=k+2$ Entities. Choose $k$ distinct simple questions and call the set
$S$. In each question a participant can be a single Entity or a pair. Try
answering **every question in $S$ with a tie**. Discard $S$ if those ties are
inconsistent.

Count an individual question as a reversal if both strict preferences are
possible under these ties. Let $b(S)$ be the number of reversals. An individual
question allowing one preference and a tie contributes zero.

Then, for every $k\ge1$,

$$
\boxed{\displaystyle F(k)=3\binom{k+2}3-\min_S b(S).}
$$

This does not say that supplying the ties is optimal. For example, take the
question at A comparing B and $(A,C)$. A tie gives $AB=AC/2$, so $BC\ge AB$ but
equality is possible. Supplying $AB<AC/2$ also forces $BC>AB$. The formula
counts two answers even though supplying the tie forces just one.

The main point is the **simultaneous** improvement. For $k\ge9$, whenever
$b(S)\le9$, we can choose one set of answers to those same questions forcing
every individual answer outside the reversals. The proof also handles the
possibility that some ties are necessary.

## A matrix formula

Fix one Entity at the origin. Represent each participant by the row giving its
mark, averaging the rows for a pair. A question with judge P and alternatives Q
and R gives the symmetric matrix

$$
H=(P-Q)^T(P-Q)-(P-R)^T(P-R).
$$

Use $H_i$ for the questions in $S$ and $f$ for an individual question. For any
symmetric matrix $D$ in these coordinates define

$$
v_S(D)=\inf_{\lambda\in\mathbb R^k}\ \lambda_{\max}
  \left(D+\sum_{i=1}^k\lambda_i H_i\right).
$$

Here $\lambda_{\max}$ is the largest eigenvalue. Write $d_{ab}$ for the row
giving the difference between individual positions a and b. Use the sets $S$ for
which $v_S(d_{ab}^T d_{ab})>0$ for every pair and compute

$$
b(S)=\sum_f\mathbf 1\{\min(v_S(f),v_S(-f))>0\}.
$$

To see this, write a drawing as a matrix $X$ with one column per dimension. Put
$G=XX^T$. The inner product $\langle D,G\rangle=\operatorname{tr}(DG)$ sums the
quadratic form $D$ over the columns. Conversely any positive semidefinite $G$
gives a drawing by factorization.

Call a drawing **neutral** if every $H_i$ gives zero. For these auxiliary
drawings labels can coincide. There is always a nonconstant neutral drawing. On
a line each test factors as a product of linear forms. Setting just one factor
per test to zero leaves at least one dimension after fixing the origin.

The number $v_S(D)$ is the maximum of $\langle D,G\rangle$ on the neutral
drawings with $\operatorname{tr}G=1$. Indeed every choice of multipliers gives
an upper bound. For the converse take the compact convex image of all positive
semidefinite matrices of trace one under the $k+1$ evaluations $H_i,D$. Strictly
separate any point $(0,\ldots,0,t)$ above the maximum from this image. The
coefficient of the last coordinate must be positive, by comparison with a
maximizer. Normalizing it to one gives a choice of multipliers with largest
eigenvalue less than $t$.

Thus the pair tests say that each pair can be separated in a neutral drawing.
Putting one such drawing per pair in perpendicular coordinates gives a neutral
drawing with all labels distinct. In its presence, any strict sign witnessed by
a neutral drawing can also be witnessed with distinct labels, by appending a
sufficiently small copy of the separating drawing. This proves the matrix
formula for $b$. The [finite arithmetic test](finite_formula.md) is another way
to evaluate each sign, using just the ties and one extra strict requirement.

## The upper bound and the space of neutral drawings

By the [label bound](enough.md) we can work with $k+2$ labels. Write
$N=3\binom n3$. For any answers to the questions in $S$, every reversal stays
open. We can append either neutral witness in perpendicular dimensions on a
sufficiently large scale. The original answers survive, since squared distances
add.

We must still show that we can restrict to $S$ with consistent ties. We need
only consider lists leaving fewer than $3k$ questions open, since the
[known examples](simple_growth.md) leave at most $2k-1$. Repetitions can be
replaced by additional true answers.

Choose one factor of each test on a line. Every selection gives $k$ independent
rows. A [dependence](three_decisions.md#independent-selections) would leave at
least $3k$ questions open. Call the resulting one-dimensional kernels the
**selected lines**, and let $W$ be their span.

By [releasing one row at a time](three_decisions.md#if-the-lines-fail-to-span),
there is a set $J$ of fixed tests. Their selected rows cut out $W$, and both
factors of each test in $J$ lie in the span of these rows. Indeed, starting from
one line, release a row whenever its unused factor is nonzero on some line so
far obtained. Switching the chosen factor there adds one dimension to the span,
as does dropping that row. At the end both factors of each remaining test vanish
on the entire span, giving the claim.

Every coordinate column of a realization belongs to $W$. Otherwise prescribe its
selected row values on $J$, zero on the other rows, in each dimension.
Independence permits this. The fixed tests retain both factors, and the others
are ties. Now the
[motion along a line](three_decisions.md#moving-a-drawing-along-a-line) would
leave at least $3k$ questions open. In brief, we may translate this auxiliary
drawing along the line of that selection with arbitrary vector coefficient. A
column outside $W$ and that line give at least $n-2$ noncollinear triples, and
the motion allows either preference for every judge of each such triple. Large
perpendicular copies preserve the supplied answers.

Consequently $W$ separates every pair of labels. Taking a spanning set of
selected lines as columns gives a neutral drawing separating them all. The
all-tie list is consistent. This proves $F(k)\le N-\min_S b(S)$.

For the reverse bound, start with any consistent all-tie list with $b(S)<3k$.
The same reasoning applies, now to every neutral drawing. In fact **the ties on
$J$ alone force all coordinate columns into $W$**. Otherwise, prescribing the
same fixed values and zeroing the remaining selected rows as above would give a
neutral drawing outside $W$.

On $W$ there are $m=k-|J|$ remaining tests, and $\dim W=m+1$. Every selection
from them has independent rows there. The original selected lines are exactly
their selected lines in $W$. If $m=0$, the line already determines every answer.
In the rest of the proof assume $m>0$.

## When is the converse needed?

For $k\le8$ the proofs of the maxima already count at least $N-F(k)$ reversals
on every consistent all-tie list. For one decision see the
[three-label table](../archive/README.md#changing-one-factor-cannot-change-the-line).
For two see the [four cases](first_two.md#the-finite-check). The motion argument
in the common-line case can start from a drawing satisfying the ties. For
[three](three_decisions.md), [four](four_decisions.md) and
[five through eight](more_decisions.md), the exclusions use opposite strict
signs on neutral drawings. In particular a failed semidefinite test excludes
both weak signs. Together with the examples this proves the formula for these
sizes.

For $k\ge9$ the [ten-question construction](simple_growth.md) already proves the
converse if the minimum is at least ten. Thus assume

$$
n\ge11,\qquad b(S)\le9.
$$

Our goal is to force all $N-b(S)$ remaining answers simultaneously.

## A consequence of a possible tie

From now on every form is restricted to $W$, and sums of tests use just the $m$
remaining ones. Write $h^2$ for the quadratic form of a row $h$. For any
question without a reversal, orient its signs so that $f=h^2-g^2$ is nonnegative
on every neutral drawing. There are real coefficients with

$$
P_f=f+\sum_i \lambda_i H_i\succeq0.
$$

This is
[separation of the positive semidefinite cone](three_decisions.md#how-to-disqualify-a-proposed-inference).
The required positive definite neutral matrix on $W$ is the sum of $tt^T$ for a
spanning set of selected lines $t$.

For each line $t$ write $H_i=u_i v_i$ as a product of rows, choosing $u_i t=0$.
Call $i$ active at $t$ if $v_i t\ne0$. In a block of labels coinciding at $t$,
group two labels together if their difference belongs to the span of the active
$u_i$.

- For two labels in different groups their comparison at each label outside the
  block is a reversal. Otherwise $P_f(t)=0$ implies $P_f t=0$. The gradient of
  the comparison is a nonzero multiple of that difference, while the gradients
  of the tests belong to the active span.
- Regard the labels as points of $W^*$, the rows giving their positions. A
  noncollinear triple in one group costs all three reversals. Otherwise
  $P_f t=0$ forces $\lambda_i=0$ at every active index, since both displacements
  vanish at $t$ and the selected rows are independent. Set the inactive $u_i$ to
  zero. By independence the active rows still take arbitrary values. The two
  displacements of the triple are independent combinations of them. Thus $f$
  takes both signs where all remaining terms vanish.

If a block of $h$ labels splits into several groups the first test costs at
least $(n-h)(h-1)$. This is at least $n-2$, and at least $2(n-3)$ if
$3\le h\le n-2$. A group of $s$ labels that are not collinear in $W^*$ costs at
least $3(s-2)$ by starting from one noncollinear triple and adjoining each other
label.

### The boundary case of eleven labels

We need one fact for $n=11$. If nine labels are collinear in $W^*$, the other
two are off their line and their midpoint lies in the convex hull of the nine.

Indeed $J$ must be nonempty since the unrestricted label rows are affinely
independent. The tests in $J$ have all three participant marks coincident on
$W$. Their supports within each question are disjoint, since $W$ separates the
labels. They constitute a closed subsystem. On the $|J|$ selected coordinates no
nonzero drawing makes all these tests ties, so their span contains a positive
definite form by
[separation](four_decisions.md#why-the-sixteen-lines-must-span). A generic
member of $W$ gives distinct scalar positions. The
[closed subsystem checks through ten labels](more_decisions.md#auxiliary-drawings)
therefore show that $J$ uses all eleven labels.

Since $\dim W>1$, at least one label is off the proposed line. In any test of
$J$ using it, at least one of the three participants lies wholly on that line.
For the off-line label to contribute to the same mark, it must be paired with
the other off-line label. Their midpoint is also the mark of the on-line
participant, proving the fact.

No block of ten can coincide at a selected line. If it is one group, the
nine-reversal limit forces all ten collinear in $W^*$, impossible. If it splits,
the only possible sizes are nine and one. The nine must be collinear. At the
selected line the remaining two labels have their midpoint at the common
position of the nine, so if one joins the block the other does too. This would
give a constant column.

### The longer displacement never vanishes

In every size now under consideration a block with at least three labels must be
one group. A triple collinear in $W^*$ already has all its answers fixed when we
impose the ties in $J$, since the ratios of its displacements are fixed and the
labels must remain distinct.

For any other triple, if $f=h^2-g^2$ is nonnegative on the neutral drawings then
**$ht\ne0$ on every selected line**. Otherwise $gt=0$ too, and our second test
counts three reversals on this triple.

## Orienting the selected lines

Take two selected lines $t,s$. Color an edge green for a pair with the same
strict order on both, red if strictly reversed, and leave other edges blank. A
triple with a single red edge gives a reversal comparing the ends of that edge
at the third label. Indeed if $t_a<t_b$ and $s_b<s_a$, a third label below both
on $t$ must be at or below b on $s$, since its edge to b cannot be red. The case
above both is symmetric and being strictly between them is impossible. Reversing
one line proves the same rule for a single green edge. All these witnesses are
distinct, including two on a triple with just one edge of each color.

**If both colors occur, there are at least $n-2$ reversals.** If a triple
contains both colors, it contributes at least one witness. Each fourth label
contributes another on a triple with two of the original three. Indeed, take
edges ab red and ac green. To avoid contributing, the new edges from the fourth
label to a, b and c would have to be blank, red and green respectively. But then
the triple with b and c contributes.

If no triple has both colors, take a connected component of the red graph
containing an edge, with $s$ vertices. Each of at least $s-1$ edges gives a
witness at each of the $n-s$ other labels. Since $2\le s\le n-2$ this costs at
least $n-2$ already, and green gives additional witnesses.

For $n\ge12$ the two lines thus agree up to orientation. At eleven we show that
if both colors occur, one of the colors has only a single edge. In that case
**all nine reversals compare the same pair** at the other nine labels.

### Equality in the count

There must be a mixed triple, say ab red, ac and bc green. A blank bc would have
cost an extra reversal. Every outside label w must give exactly one witness
together with two of a, b, c. No triple involving two outsiders can contribute.

Write R, G and a dash for the three possible edge states. Counting the single
colors on abw, acw and bcw leaves the following possibilities for aw, bw, cw.
The last column gives the only compatible types of another outsider, by trying
the three possible states of their shared edge and requiring zero witnesses with
a, b and c.

| Type | Compatible types |
| ---- | ---------------- |
| R-G  | R-G              |
| -RG  | -RG              |
| GGG  | GGG, GG-, --G    |
| GG-  | GGG, GG-, --G    |
| --G  | GGG, GG-, --G    |

If only the last three occur no edge between outsiders can be red, so ab is the
single red edge. In the first case all edges between outsiders are blank. Thus b
and the eight outsiders form a set of nine with every mutual edge blank. They
coincide on one of the lines. Indeed, if two differ on the first, they agree on
the second and every other member must agree there too.

By the block tests the nine are collinear in $W^*$. The other two labels a,c
must have their midpoint in their convex hull. On the line where the nine
coincide, a,c are strictly on opposite sides. Since the edges from a to the nine
are all red and those from c all green, on the other line a,c are strictly on
the same side of all nine. This contradicts the midpoint property. The second
case exchanges a and b.

### A common reference pair

If there is a mixed pair of lines, the single edge of one color specifies an
exceptional pair xy. Every mixed pair of lines must specify that same pair,
since the nine reversals exhaust the budget. Pick a judge r with no reversals,
taking x as that judge in the exceptional case. Such a judge exists since
$n>b(S)$. At r find a farthest label p, excluding y in that case.

Here distances can be ranked by combining a neutral drawing witnessing each
possible strict preference at r, in perpendicular coordinates. There are no
opposite contributions. Thus the distance to p is weakly largest among the
included distances on every neutral drawing. A nonconstant neutral drawing
cannot identify r and p. Otherwise every label except possibly y coincides with
r. In the exceptional case all nonconstant coordinate columns would be multiples
of one column, itself neutral and hence a selected line with a block of ten.

Orient every line with r strictly before p. The edge rp is always green, and is
not the exceptional edge, so every pair except possibly xy now has a common weak
order.

## Choosing answers simultaneously

Write $p_0$ for the displacement from r to p. There is a combination of the $m$
tests positive definite on $p_0 x=0$. Otherwise separation gives a nonconstant
neutral drawing identifying r and p. Swap alternatives so it is
$\sum_i w_i H_i=\sum_i w_i(A_i^2-B_i^2)$ with $w_i>0$. We need all $m$ positive
squares on that $m$-dimensional subspace.

On the cube $-1\le s_i\le1$ the rows $p_0,A_i+s_i B_i$ have determinant of
constant nonzero sign. A common zero would make the definite combination
nonpositive on $p_0 x=0$. At the corners the solutions $t_s$ with $p_0t_s=1$ and
$(A_i+s_i B_i)t_s=0$ give all our oriented lines.

### The sign of a multiplier

Take a noncollinear triple in $W^*$ and a comparison on it without a reversal.
As before write

$$
P=h^2-g^2+\sum_i\lambda_i(A_i^2-B_i^2)\succeq0.
$$

**If $\lambda_i<0$, switching coordinate $i$ changes the sign of $ht_s$ at every
corner.**

Let $I$ consist of the indices with nonzero multipliers. For these indices write
$C_j=A_j,D_j=B_j$ if $\lambda_j>0$ and exchange them otherwise. The rows $h,C_j$
for $j\in I$ span $g$ and all $D_j$ for $j\in I$, by evaluating $P$ on their
common kernel. Their span has dimension $1+|I|$. It contains $h$ and the
selected rows in $I$ at any corner, independent since $ht_s\ne0$.

Hold the outside coordinates at a corner. In the determinant with first row $h$
use rows $C_j+s_jD_j$ for $j\in I$. At any corner it is nonzero, since
exchanging the arms just multiplies the row by $s_j$. The determinant keeps its
sign as we vary these coordinates. Indeed, in the interior of this smaller cube
the rows $h,C_j+s_j D_j$ still span the same space. On their common kernel we
have

$$
0\le P(x)=-(gx)^2-\sum_{j\in I}|\lambda_j|(1-s_j^2)(D_jx)^2,
$$

forcing all the $D_j$ and $C_j$ to vanish there. The unchanged outside rows
complete a basis, as they did at a corner. Continuity gives the same sign at all
corners.

At a corner the ratio of this determinant to the original determinant with first
row $p_0$ is

$$
(ht_s)\prod_{j:\lambda_j<0}s_j.
$$

This proves the sign claim.

### If every multiplier is nonnegative

Impose the ties on $J$ and answer $H_i<0$ for all remaining tests. These signs
can be realized together. The matrices $H_i$ restricted to $W$ are independent.
For each $i$ there are neighboring corners $t,s$ differing at $i$ that give
different lines, since otherwise both factors at $i$ would vanish on the
spanning lines. Then $t^T H_i s\ne0$ and $t^T H_j s=0$ for all $j\ne i$. This
proves independence. We can perturb the positive definite neutral matrix on $W$
to prescribe sufficiently small negative values on all $m$ tests. Positive
definiteness on $W$ preserves distinctness.

Each comparison above has at least one nonzero multiplier, since $h^2-g^2$ alone
is indefinite. Thus on every realization the nonnegative multipliers give a
strict answer from $P\succeq0$. Collinear triples in $W^*$ are fixed already.
This proves the desired simultaneous conclusion whenever no negative multiplier
occurs, in particular for $n\ge12$.

### If a switch changes the sign of the longer displacement

Suppose a multiplier is negative at $i$. Then $n=11$ and $h$ compares the
exceptional pair a,b, with a the judge of this question and c the other
alternative. Every corner has $a\ne b$, and switching $i$ always interchanges
their order. The weak orders of a and b relative to c are fixed. Thus c is on
the same side of both, allowing equality. By reversing the direction used to
describe the order if necessary, take $c\le a,b$ throughout.

On corners with $b<a$ the inequality $|a-b|\ge|a-c|$ gives $c=b$. At b this
strictly favors c over a. On corners with $a<b$ this same judgment cannot
reverse, since all nine reversals compare a to b at other judges. Consequently
$c=a$ on those corners.

All corners with $b<a$ give the same line. To see this, for every $q\ne b,c$
take the individual comparison between b and c at q. It has no reversal. For a
suitable sign $\epsilon_q$ and fixed multipliers we have a positive semidefinite
certificate

$$
P_q=\epsilon_q(b-c)(2q-b-c)+\sum_j\lambda^q_j H_j.
$$

Here the letters in the formula denote rows. Take any corner $t$ with $b<a$ and
its neighbor $s$ across $i$. We have $P_q(t)=0$, so $t^T P_q s=0$. The only test
that can contribute is $H_i$, since all other rows share a vanishing factor.
Thus

$$
\epsilon_q ((b-c)s)((q-c)t)+\lambda^q_i t^T H_i s=0.
$$

The first factor $(b-c)s$ is nonzero. Dividing by the equation at $q=a$ fixes
every ratio $((q-c)t)/((a-c)t)$ independently of $t$. This proves the claim, and
exchanging a and b gives the same result for the other corners.

Therefore $\dim W=2$, with coordinates $a-c$ and $b-c$. The one remaining test
vanishes on the two coordinate axes, so is a nonzero multiple of their product.
Supply all ties. The two displacements are perpendicular in every realization
and both have positive length. Every individual comparison evaluates to a
positive linear combination of its values on the two axes, with weights the two
squared lengths. Unless it is a reversal it has just one answer, including a tie
if both values are zero. This completes the proof.
