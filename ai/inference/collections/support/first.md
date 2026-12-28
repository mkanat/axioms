# How many answers can we infer from the first few decisions?

**Starting with no prior answers, $k$ decisions can settle individual Similarity
questions on at most $\binom{k+2}{3}$ triples of Entities.** Even one forced
answer on a triple uses up one of those triples. This holds for any $n$, any
finite nesting, any mixture of strict answers and ties, and any way the
Collections overlap.

Consequently, putting $s=\min(n,k+2)$, the exact maximum number of settled
individual questions is

$$
3\binom{s}{3}=\frac{s(s-1)(s-2)}{2}.
$$

We count any individual answers supplied among the $k$ decisions. The maximum
can be attained using only Collection questions, so the entire number can also
be inferred without supplying a single individual answer.

| Supplied answers | Triples with a settled answer, at most | Individual answers settled, at most |
| ---------------: | -------------------------------------: | ----------------------------------: |
|                1 |                                      1 |                                   3 |
|                2 |                                      4 |                                  12 |
|                3 |                                     10 |                                  30 |
|                4 |                                     20 |                                  60 |
|                5 |                                     35 |                                 105 |
|                8 |                                    120 |                                 360 |

If we count all comparisons in the Ordering, including disjoint pairs, the exact
maximum is $\binom{\binom{s}{2}}2$. The
[count below](#counting-every-comparison-in-an-ordering) also shows that
reaching either maximum concentrates all the answers on the same $s$
individuals.

If we count [only disjoint comparisons](disjoint.md), one answer can settle two
of them, and two can settle six when six Entities are available.

If we [allow only simple pairs](first_two.md), a single answer can settle two
individual questions. Two answers can settle nine individual questions or eleven
comparisons in the Ordering. These are the maxima for any $n\ge4$.

The table assumes at least $k+2$ individuals. To attain the bound, choose $s$ of
them. Place each interior one halfway between its neighbors using
[one nested answer per midpoint](../../notes/collections.md#one-answer-can-put-an-entity-exactly-halfway-between-two-others).
This forces an equally spaced line on those $s$ individuals. Every comparison
within them follows. All other individuals can be put anywhere distinct.

The bound concerns the **first** $k$ decisions taken together. The next answer
after a long history can have a much larger effect than an answer given at the
start.

## The connection with connecting differences

The old graph argument says a direct comparison connects two lengths. Here we
will associate to $k$ decisions at most $k$ independent linear relations among
the individual positions. Every triple with even one forced answer must appear
as the **exact support** of some combination of the relations. In other words,
all three labels must have nonzero coefficients and every other coefficient must
vanish. The relations are a device for counting. They need not themselves be
true equations in the actual drawing.

Here is why this is sufficient. In a space of rows of dimension $d$, choose $d$
pivot columns, so values there determine a row. Every nonzero row uses at least
one pivot. Count supports of size three.

- **One pivot.** That pivot determines a row up to scale. At most $d$ supports
  occur.
- **Two pivots.** For each fixed two, the possible rows with the other pivots
  set to zero have dimension two. Off the pivot columns, such a row must be
  nonzero at just one position. There can be at most two such positions, since
  the corresponding coordinate vectors are independent.
- **Three pivots.** Choosing the three determines the support.

The total is at most

$$
d+2\binom d2+\binom d3=\binom{d+2}{3}.
$$

So it remains to construct one such row space of dimension $d\leq k$.

## Building the row space

Write the drawing as an array $X$ with one position per row. Every question has
the form

$$
(u_i X)\cdot(v_i X)
$$

whose sign is the answer, using rows $u_i,v_i$ with coefficient sum zero. This
is the
[difference of two squared lengths](lines.md#a-question-can-test-any-rational-dot-product).
For a set $I$ of questions let $L_I$ be the span of **both** rows from each
question in $I$.

Choose $I$ maximizing $|I|-\dim L_I$, taking a largest such set in case of a
tie. Put $L=L_I$ and call the other questions $J$. The empty set is available,
so $\dim L\leq |I|$. Every nonempty $S\subseteq J$ satisfies

$$
\dim(L+L_S)-\dim L\ \geq\ |S|+1.
\tag{1}
$$

Otherwise adding $S$ to $I$ would improve the maximum or its tie breaker.

The extra one in (1) matters. Even after including any one more row $c$ along
with $L$, every group of remaining questions contributes at least as many
dimensions modulo that space as there are questions in the group. Thus we can
select one of the two factors from each question in $J$, independently modulo
$L+\operatorname{span}(c)$. The elementary selection argument is given below.

Choose one generic linear combination $w_i$ of the two factors at each $i\in J$
and put

$$
U=L+\operatorname{span}\{w_i:i\in J\}.
$$

Then $\dim U=\dim L+|J|\leq k$. We can choose the combinations so that **no new
difference of two distinct labels belongs to $U$**. Indeed for each $c=e_a-e_b$
outside $L$ we just proved that independence modulo $L$ and $c$ can be achieved
by individual factor choices. A determinant witnessing it is a nonzero
polynomial in the coefficients of the combinations. The product of these
finitely many polynomials and one witnessing independence modulo $L$ is still
nonzero. Choose coefficients where the product does not vanish.

## Why every settled triple is counted

Take a triple with a forced answer, naming its judge A and the alternatives B
and C. Let $E$ be the two-dimensional space spanned by $e_B-e_A$ and $e_C-e_A$.
It consists of all rows supported within this triple whose coefficients sum to
zero.

**First, $U$ must meet $E$ in at least one nonzero row.** Otherwise a basis of
$L$, the chosen combinations $w_i$ and the two rows spanning $E$ would all be
independent. Expanding a nonzero minor in the $w_i$ by multilinearity gives some
choice of actual factors, one per question in $J$, with the same independence.
We can give each individual a new perpendicular height, zero on all rows of $L$
and on the chosen factors. We can still assign the height differences B from A
and C from A arbitrarily. All supplied answers survive. Making first one and
then the other height difference sufficiently large reverses the target
preference. This is impossible.

If $U\cap E$ has dimension two, or its one-dimensional generator has three
nonzero coefficients, we have the required support. The only possible problem is
that $U\cap E$ consists of multiples of just one pair difference. Call the pair
P and Q and the remaining label R, regardless of which one is the judge.

**A pair alone cannot be the intersection.** By construction $e_P-e_Q$ already
belongs to $L$, and $c=e_R-e_P$ lies outside $L$. Use (1) to choose actual
factors from the questions in $J$ independently modulo $L$ and $c$. Starting
from any realization $X$, construct an auxiliary drawing $Y$ satisfying

- $\ell Y=\ell X$ on a basis of $L$,
- $wY=0$ for each of these newly selected actual factors $w$,
- $cY$ equal to any desired vector.

This is a linear system with independent rows, solved one coordinate at a time.
In $Y$, the displacement between P and Q is the same nonzero vector as before. R
can go anywhere relative to them. Thus for any choice of judge in the triple we
can make either strict preference hold. For instance, if R judges, put R near P
or near Q. If P judges, put R very near P or very far away.

Some other points of $Y$ might coincide. Use the combined drawing
$[X\ \lambda Y]$. It keeps all individuals distinct. Each question in $I$ has
its original expression multiplied by $1+\lambda^2$, since both factors belong
to $L$. Every other question has one factor zero in $Y$, so its expression stays
unchanged. Large $\lambda$ makes the strict preference in $Y$ decisive. Again
the target could be reversed.

This excludes the last possibility. Every affected triple occurs as a
three-label support in the **same** row space $U$, completing the proof.

## The selection argument

Given finitely many groups of rows, suppose every subfamily of $h$ groups spans
at least $h$ dimensions. Then we can select one row from each group so the
selected rows are independent. This works in a quotient space too, which is how
we used it above.

Induct on the number of groups. Zero or one group is immediate. If some nonempty
proper subfamily spans exactly its own size, first solve that subfamily by
induction. Quotient by its span. The remaining groups still satisfy the
hypothesis, by applying it to their union with the subfamily, so induction
finishes the selection. Otherwise every nonempty proper subfamily spans at least
one extra dimension. Take any nonzero row from one group and quotient by it. The
other groups lose at most one dimension, so induction works again.

## Counting every comparison in an Ordering

The same $k$ answers can settle at most

$$
\boxed{\binom{\binom{s}{2}}{2}}
$$

comparisons of individual differences, including disjoint ones. Again the
equally spaced line attains the bound. This counts comparisons, not the number
of possible lists of ranks.

For a settled comparison between two disjoint differences, take $E$ to be the
span of their two displacement rows. As before, $U$ must meet $E$. If the
intersection is just one of those two rows up to scale, that row belongs to $L$.
Hold its displacement fixed and prescribe the other displacement arbitrarily,
using exactly the auxiliary drawing argument above. We can make it shorter or
longer, a contradiction. Thus a row of $U$ has support exactly the four labels.
Each four-label support accounts for at most three disjoint comparisons. Each
three-label support accounts for at most three individual comparisons.

Count both sizes of support together. For each fixed set of pivot columns used,
let $R$ be the space of rows restricted to the nonpivot columns, allowing only
those chosen pivots to be nonzero. If we choose $j$ pivots, then $\dim R\leq j$.

- **One pivot.** It determines just one support up to scaling.
- **Two pivots.** A triple needs a one-coordinate row in $R$, and a quadruple
  needs a two-coordinate row. If $R$ contains two coordinate axes, there are at
  most two singletons and one pair. If it contains just one axis, no pair can
  involve that axis, since subtraction would give a second axis. Off that axis
  there is at most one dimension left, hence at most one pair. If it contains no
  axis, it has at most three two-coordinate supports. Indeed pick two
  independent rows with such supports if possible. If their supports intersect,
  the union contains only three positions. If they are disjoint, a combination
  using both has four positions. In every case we get at most three supports.
- **Three pivots.** At most three coordinate axes can occur in $R$. If there is
  a row supported on the three pivots alone, restriction has a nontrivial
  kernel, leaving at most two axes. In either case we count at most three
  supports.
- **Four pivots.** Only the four pivots themselves can form a support.

This gives at most

$$
3d+9\binom d2+9\binom d3+3\binom d4
=3\binom{d+2}{3}+3\binom{d+2}{4}
=\binom{\binom{d+2}{2}}{2}
$$

settled comparisons. For $k>n-2$ simply use the total available.

## When is the maximum reached?

Suppose $1\leq k\leq n-2$. Attaining either maximum for the number of settled
answers requires **all of them to be concentrated on $k+2$ individuals**. For
the individual maximum this follows directly from the counts. We need $d=k$, and
each single pivot must give a row supported on itself and two nonpivots. Each
pair of pivots must then permit two distinct three-label supports using both
pivots. This requires the two single-pivot rows to use exactly the same pair of
nonpivots. Indeed their two restrictions must span two coordinate axes.

For the Ordering maximum, a single pivot cannot earn three comparisons from a
four-label support. A single row on four labels can compare two disjoint
differences only when the coefficients within each pair are opposites. All three
pairings cannot satisfy this simultaneously. Thus each single pivot must again
have exactly two nonpivots. If two of these pairs were different, a combination
using both pivots would involve at least three nonpivots unless the pairs shared
one position and it canceled. Even then it gives only one support. This falls
short of three.

So the row space is supported on the $k$ pivots and two common other labels.
Equality in the count requires every comparison of the requested kind among them
to be settled.

We may choose the generic combinations in the proof to keep every nonzero
coordinate of either factor, by avoiding finitely many additional zeros of
linear polynomials. Consequently every supplied test, after cancellation of
common contributions, also uses just those $k+2$ labels. The arguments in the
[line criterion](lines.md) now apply to those labels alone.
