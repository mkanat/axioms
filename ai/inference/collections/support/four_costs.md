# How many answers describe each four-Entity pattern?

Fix the labeled individual Similarity answers, or fix the full Ordering of the
six differences. We can choose any drawing that gives those answers, and we can
supply true answers about Collections of arbitrary finite depth. Every competing
drawing must give the target answers. There is no dimension cap.

**Every strict pattern costs two or three answers.** Some ties make a pattern
considerably harder to describe. The table counts labeled targets by their
minimum description length. A strict individual sheet may still leave two
disjoint differences tied.

| Target                   | Two | Three | Four | Five | Total |
| ------------------------ | --: | ----: | ---: | ---: | ----: |
| All Orderings            | 300 | 4,195 |  120 |   68 | 4,683 |
| Strict Orderings         | 120 |   600 |    0 |    0 |   720 |
| All individual sheets    | 252 | 2,713 |  123 |   59 | 3,147 |
| Strict individual sheets |  96 |   330 |    0 |    0 |   426 |

An individual sheet can be cheaper than every Ordering that completes it. For
example, take two pairs AB and CD, each shorter than all four cross differences,
with those cross differences equal. The sheet costs four. Deciding how AB and CD
compare costs a fifth answer, whichever way we decide.

These are best costs over drawings. For each pattern there are also drawings
[near a regular tetrahedron](lines.md#the-same-answers-can-require-the-maximum)
that cost five.

## Counting the patterns that cost two

By the [line criterion](lines.md) these are exactly the patterns realizable on a
line. For any left-to-right order let $a,b,c$ be its three positive gaps. The
lengths are $a,b,c,a+b,b+c,a+b+c$.

**Full Ordering.** There are 13 weak rankings of the three gaps. In six of them
the unique largest gap is an outer one. In each of these six cases it may be
less than, equal to or greater than the sum of the other two. Nothing else is
undecided, since comparing $a+b$ with $b+c$ just compares $a$ with $c$. Thus
there are $13+2\cdot6=25$ Orderings. In the strict case there are six rankings,
four with a unique outer maximum and two possibilities for that maximum. This
gives $6+4=10$ strict Orderings.

**Individual answers.** The comparisons that can vary are $a$ versus $b$, $c$
versus $b$, $a$ versus $b+c$, and $c$ versus $a+b$. If both outer gaps are at
most $b$, we get four patterns. If just one exceeds $b$, we get
$2\cdot2\cdot3=12$. If both exceed $b$, either one can reach or exceed the sum
of the other two, or both can fall short. That gives five more, for 21 in all.
Disallowing ties gives $1+4+3=8$.

Every listed possibility occurs. For example, integer gaps from 1 through 5
already realize all 25 Orderings. The individual answers identify the middle
point of every triple by the unique longest side. This determines the
left-to-right order up to reversal. Multiplying by $4!/2=12$ gives the first
column.

## Testing the remaining patterns

Use the order $AB,AC,AD,BC,BD,CD$ to write a pattern as six digits, starting at
zero for the shortest differences. For example, 001101 means
$AB=AC=BD<AD=BC=CD$. Any relabeling is allowed.

1. If every triangle has a tied longest side, the Ordering costs five.
2. The three patterns 000011, 001101 and 001111 also cost five.
3. The five patterns 001201, 002112, 002212, 011122 and 012221 cost four.
4. Every remaining Ordering off the line costs three.

For an individual sheet take the lowest price among its completing Orderings,
with the one exception of the two short pairs described above. That sheet and
its relabelings cost four.

The [verifier](four_costs.py) enumerates all weak rankings of the six
differences and checks that these tests exhaust the possibilities. For the
fourth case it exhibits planar drawings with rational squared distances. Most
come from small rectangular grids. For the rest it checks positive
semidefiniteness and zero determinant of an explicit Gram matrix. The
[shape construction](shape.md) specifies every such drawing with three ties.

The verifier also groups the Orderings by their twelve individual answers.
Whenever the lowest completion price is four or five, either the completion is
unique or we have the two short pairs. This reduces the lower bounds to the
Orderings and that single exceptional kind of sheet.

Run `python3 ai/inference/collections/support/four_costs.py` from the repository
root. The calculation uses only integers and the Python standard library.

## Why a tied longest side in every triangle matters

Write $x_e$ for each squared length. Any strict comparison or tie concerns a
linear form in these six variables, even for nested Collections. Equivalently we
can use the Gram matrix of the three displacement vectors from A. For
$(x_{AB},x_{AC},x_{AD},x_{BC},x_{BD},x_{CD})=(a,b,c,d,e,f)$ twice that matrix is

$$
2G=
\begin{pmatrix}
2a & a+b-d & a+c-e\\
a+b-d & 2b & b+c-f\\
a+c-e & b+c-f & 2c
\end{pmatrix}.
$$

Call the Ordering **ultrametric** if every triangle has a tied longest side. The
[cluster argument](ultrametric.md) shows that this is exactly the condition that
a planar drawing is impossible.

### How many answers can work at full rank?

At any positive definite realization every required tie must be a linear
consequence of the supplied ties. A small change preserving the latter can
otherwise break a required tie while keeping all supplied strict answers. An
Ordering with $r$ levels needs $6-r$ independent ties. If it includes a strict
comparison, those ties alone cannot suffice. The regular tetrahedron would
satisfy them too.

There are 32 ultrametric Orderings. One has a single level. With two levels we
choose any partition of the four labels other than the two trivial ones, giving
13 choices. With three levels we first merge two of the four labels, then two of
the three resulting groups, giving 18 choices. Each level decreases the number
of groups, so there are at most three.

By the [ultrametric costs](ultrametric.md), every one of these Orderings takes
five answers. The individual sheet takes six minus the number of bottom
clusters. With four Entities there can be two such clusters only when we have
the two short pairs described at the start. The three ways of splitting the four
labels into two pairs give three sheets of cost four. All other ultrametric
sheets cost five.

## When planar drawings have irrational squared ratios

The three exceptional two-level patterns have squared lengths $a<b$.
Substitution into $\det(2G)/2$ gives, in the order listed above,

$$
-a(a^2-4ab+b^2),\qquad -(a+b)(a^2-3ab+b^2),\qquad
-b(a^2-4ab+b^2).
$$

At rank two this forces $b/a$ irrational. Consequently any rational linear tie
true of the drawing must vanish identically on the two-level subspace. In
particular it holds at the regular tetrahedron. Mixing a small amount of that
tetrahedron into the squared lengths keeps every supplied tie and strict
preference and gives a positive definite drawing. The full-rank lower bound
therefore applies, requiring five answers.

For the five exceptional three-level patterns, the
[arithmetic calculation](four_arithmetic.md) rules out any planar drawing with
rational squared ratios. We next show why this requires four answers, and why
four suffice.

### Three answers would supply a rational planar witness

The full-rank bound excludes a positive definite solution. Suppose there is a
successful description with three answers and let $G$ be a realization. It has
rank two, since the pattern fails the line test. Write $L$ for the linear span
of the supplied tie matrices. Each matrix represents a rational product $u^TGv$
and thus has rank at most two. We use $(uv^T+vu^T)/2$ and the trace inner
product.

The orthogonal complement of $L$ contains no positive definite matrix. Otherwise
mixing a small amount of that matrix into $G$ would preserve all the supplied
answers and give full rank. Separating the subspace from the open positive
definite cone gives a nonzero positive semidefinite matrix in $L$. Indeed the
separating functional vanishes on the subspace, and testing on limits of
rank-one matrices shows its matrix is positive semidefinite. Its trace product
with $G$ is zero. It must therefore be a positive multiple of $ww^T$, where $w$
spans the kernel of $G$.

**The kernel line must be rational.** Normalize one nonzero entry of $w$ to one.

- If its three entries were independent over the rationals, take a nonzero
  rational vector $z$ killed by one of the supplied tie matrices. Such a vector
  exists because that matrix is singular and rational. The entries of $ww^Tz$
  are rationally independent, since $w^Tz\ne0$. But this vector is a linear
  combination of at most two rational vectors, from applying the other matrices
  to $z$. This is impossible.
- If the entries span two dimensions over the rationals, write $w=p+\alpha q$
  with independent rational vectors $p,q$ and irrational $\alpha$. Membership in
  $L$ is given by rational linear equations. If $1,\alpha,\alpha^2$ are
  rationally independent, expanding $ww^T$ shows that both $pp^T$ and $qq^T$
  belong to $L$. Otherwise $\alpha$ is quadratic and replacing it by its other
  real root gives another rank-one matrix in $L$ with a different direction.
  Either case forces two independent kernel vectors for $G$.

Thus the conditions of lying in $L^\perp$ and killing $w$ are rational linear
equations. Approximate $G$ within that subspace by rational matrices. Positive
definiteness on $w^\perp$, distinctness and all strict answers persist under
sufficiently small changes. This would give the excluded rational planar
witness.

### How four answers suffice

Give the three independent ties identifying the levels and choose a planar
realization $G_0$ with kernel line $w$. Such a realization exists by the
[non-ultrametric test](ultrametric.md). Among matrices with the given level
ties, the condition $Gw=0$ determines $G_0$ up to scale. Otherwise the
determinant would vanish on a two-dimensional subspace of the three level
variables and have a linear factor. The
[two determinant polynomials](four_arithmetic.md) have no real linear factor.

Normalize the sum of all six squared lengths to one. Take rational vectors $q$
tending to $w$ and positive rational $\delta$ tending to zero with

$$
\|qX\|<\delta\,AB
$$

true at $G_0$. Here the rows of $X$ are the displacements from A. This is one
more rational product test. For sufficiently close approximations it forces the
strict order of the three levels. Otherwise take a sequence of counterexamples
and a convergent subsequence of their normalized squared lengths. The positive
semidefinite limit kills $w$, so by uniqueness it is $G_0$. This contradicts the
strict separation of the levels there.
