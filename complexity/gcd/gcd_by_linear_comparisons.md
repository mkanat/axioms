# GCD by Linear Comparisons

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

_December 16, 2026_

## Abstract

We study the complexity of computing the greatest common divisor of two positive
integers of at most $b$ bits each by deterministic linear decision trees. Each
query asks whether an affine expression in the two inputs is nonpositive. For
$b\geq4$, the minimum worst-case number of comparisons lies between $2b-2$ and
$2b$, even when each leaf may return an arbitrary affine function of the inputs.

With at most $D$ adaptive rounds of parallel comparisons, the minimum worst-case
comparison count is $\Theta(D\,2^{b/D})$ for $1\leq D\leq b$. The minimum size
of an explicit tree is $\Theta(4^b)$ comparison and output records. One
construction attains both orders simultaneously. For $b\geq4$, the sequential
and storage lower bounds follow by exhibiting more than $4^b/8$ input pairs with
the same GCD that must reach distinct leaves.

## 1. Introduction

For two positive integers below $2^b$, separate binary searches identify both
operands in at most $2b$ comparisons. Once both integers are known, a decision
tree can return their GCD from a table. How many comparisons can we save by
computing the GCD directly?

There are $(2^b-1)^2$ possible ordered pairs of positive inputs and only $2^b-1$
possible values of the GCD. If each leaf stores a constant, counting the outputs
gives a lower bound of just $b$ comparisons. If a leaf can evaluate an affine
function of the inputs, even the argument that each output needs a separate leaf
no longer applies.

We prove that for $b\geq4$, computing the GCD directly can save **at most two
comparisons** in the worst case relative to the $2b$ bound. The key is to count
inputs that give the _same_ output. A sequence of binary affine comparisons cuts
out a convex region in the plane. For one fixed value of the GCD, any two
distinct input pairs giving that value have an integer point between them where
the GCD is different. A single affine output cannot be correct at all three
points. Sections 3 and 4 use this fact to prove the lower bound even for the
decision problem of testing equality with that fixed value.

Two additional costs arise in this construction. First, binary search uses
earlier answers to choose later questions. Section 5 determines how the total
number of comparisons grows when we limit the number of rounds in which answers
become available. Second, the table of results requires space. For inputs up to
16 bits each, 32 comparisons suffice, yet every explicit tree in this model
requires more than $2^{29}$ leaves. Section 6 relates the size of the tree to
the cost of executing it once or repeatedly.

Section 7 compares these results with earlier bounds on the arithmetic
complexity of GCD. Access to parity, remainders or individual input bits can
invalidate the convexity argument.

## 2. What does a comparison cost?

Put $M=2^b-1$. The inputs are all ordered pairs $(x,y)$ with $1\leq x,y\leq M$.
A tree may be written specifically for this square. It has no obligation outside
it. Unlike the
[geometric task](the_cost_of_finding_the_gcd.md#2-the-family-of-tasks), the
inputs here are integers with a known unit. Scaling both integers can change the
answer to a question.

### 2.1 What must a computation remember?

Suppose we describe each operand separately, then give just the two descriptions
to an arbitrary procedure. For any $x<x'$ choose the other operand to be $x'$.
Then

$$
\gcd(x,x')\leq x<x'=\gcd(x',x').
$$

Thus
[the other operand can distinguish any two values](https://github.com/mkanat/axioms/blob/5b29cc5731eee65f54d11e6e9a884e762a0b57ce/complexity/gcd/lean/GCDTreeExecution.lean#L511-L524).
Each
[separate description must preserve every possible value](https://github.com/mkanat/axioms/blob/5b29cc5731eee65f54d11e6e9a884e762a0b57ce/complexity/gcd/lean/GCDTreeExecution.lean#L526-L540).
This is a property of exact GCD. It says nothing about how much of either
description a particular run has to inspect. A joint description could even
contain the answer.

Now suppose $x$ arrives first. Before $y$ arrives we lose access to $x$ except
for whatever state we retain. Include all storage and control choices that
survive this
[handoff](../description/how_much_can_a_prescription_save.md#31-what-survives-a-handoff).
The minimum is
[exactly $M$ distinguishable states](https://github.com/mkanat/axioms/blob/5b29cc5731eee65f54d11e6e9a884e762a0b57ce/complexity/gcd/lean/GCDTreeExecution.lean#L542-L550).
Keeping $x$ itself suffices. For $M=2^b-1$ and $b\geq2$, the minimum
[fixed-width message has $b$ bits](https://github.com/mkanat/axioms/blob/5b29cc5731eee65f54d11e6e9a884e762a0b57ce/complexity/gcd/lean/GCDTreeExecution.lean#L552-L579).
Even unlimited computation before and after this handoff cannot save a bit.

This is an application of the standard distinct-row argument for
[deterministic one-way communication](https://eccc.weizmann.ac.il/report/2021/065/revision/1/download/#page=10)
(Mande and Sanyal, §2.5). A row lists the answers for one $x$ and every possible
$y$. Distinctness also follows from
[Smith's 1875 determinant formula](https://doi.org/10.1112/plms/s1-7.1.208) for
the GCD matrix. This observation requires neither an ordering of the states nor
a particular method for computing GCD.

### 2.2 Which operations do we count?

To count work we must specify how the procedure can obtain information. We study
trees that learn about the inputs only through binary affine tests and can use
the inputs once more in an affine output at a leaf. At a node choose constants
$a,c,e$ and ask

$$
ax+cy+e\leq0\,?
$$

The answer is one bit. We allow arbitrary real coefficients. A comparison that
reports less, equal or greater in one step would be a different primitive. In
particular, the exact comparison counts below use binary answers. We consider
two tasks.

- **Finding.** Return $\gcd(x,y)$. A leaf may return a constant or any affine
  expression in $x,y$.
- **Checking.** Return yes exactly when $\gcd(x,y)=2$. A leaf may simply carry
  yes or no. For the lower bound we even allow an affine expression at a leaf
  with two denoting acceptance and any other value denoting rejection.

In a round, choose a list of comparisons using only answers from earlier rounds.
Ask all of them, then select a child from the answer string. Different strings
have separate children. Omit impossible strings or give them a single unused
leaf. Every node that asks questions must be reachable. This convention prevents
unreachable subtrees from inflating storage without affecting a single run.
Unfold shared continuations when counting an explicit tree. The
[Lean evaluator](https://github.com/mkanat/axioms/blob/5b29cc5731eee65f54d11e6e9a884e762a0b57ce/complexity/gcd/lean/GCDTreeExecution.lean#L10-L53)
follows the answer string and counts every test in the batch. The
[correctness condition](https://github.com/mkanat/axioms/blob/5b29cc5731eee65f54d11e6e9a884e762a0b57ce/complexity/gcd/lean/GCDTreeExecution.lean#L87-L103)
applies to both tasks.

For one tree let $Q$ be the maximum total number of comparisons on a run. Let
$D$ bound the number of rounds. We count comparisons, including every comparison
in a simultaneous list. Constructing the tree, evaluating its coefficients in
machine instructions and dispatching on a string are separate costs. Section 6
charges for storing the constructed tree.

The binary tests are those of Marc Snir's
[linear decision trees](https://snir.cs.illinois.edu/listed/C7.pdf#page=3)
(1981, §§2–3). Snir studies real input sets. Here correctness is required only
on the integer grid. The
[point location model of Hopkins et al.](https://cseweb.ucsd.edu/~dakane/PointLocation.pdf)
uses three-way sign queries. Grouping comparisons into rounds follows
[Valiant's parallel comparison model](https://www.cs.cmu.edu/~guyb/paralg/papers/Valiant75.pdf)
(1975). We allow the batch size to vary with the answers.

The [algorithm paper](../algorithm/the_cost_of_an_algorithm.md) charges for the
operations that establish a comparison. Here we deliberately give the tree any
affine comparison for one query. The present bounds concern this choice of
primitive.

## 3. Which inputs must have their own leaves?

Consider $(6,10)$ and $(8,14)$. Both have GCD two. Their midpoint $(7,12)$ has
GCD one. A path that accepts both endpoints would also accept the midpoint. For
other pairs the contradiction can take another step. The midpoint of $(6,10)$
and $(10,18)$ is $(8,14)$, which still has GCD two. Taking the midpoint once
more with $(6,10)$ gives $(7,12)$.

**Lemma 1.** In either task, two different inputs with GCD two cannot reach the
same leaf.

The Lean proof combines
[closure under integer midpoints](https://github.com/mkanat/axioms/blob/5b29cc5731eee65f54d11e6e9a884e762a0b57ce/complexity/gcd/lean/GCDTree.lean#L213-L224)
with
[repeated halving at a leaf](https://github.com/mkanat/axioms/blob/5b29cc5731eee65f54d11e6e9a884e762a0b57ce/complexity/gcd/lean/GCDTree.lean#L168-L193).

For each answer along a path, the allowed points lie in a half-plane, open or
closed. Hence if two inputs follow that path, every integer point between them
follows it too. The prescription at the leaf gives the value two throughout the
segment if it gives two at both ends. This holds for an affine expression as
well as for a constant.

Both coordinates of both inputs are even. Their midpoint therefore has integer
coordinates and remains inside the square. If it follows the same path it too
must have GCD two. Keep the first input and replace the second by this midpoint.
We can repeat. The positive integer maximum of the two absolute coordinate
differences halves each time. This is impossible.

The argument requires correctness on all the inputs **between** the tested ones.
Giving the tree the promise that the GCD is two would make the checking problem
trivial.

In the
[geometric isolation proof](the_cost_of_finding_the_gcd.md#3-why-every-algorithm-must-do-work)
an interval admits nearby answers as small as we please. A finite grid has no
such property. Here the divisibility of the coordinates ensures that an integer
midpoint is available for as long as the answers stay equal to two.

There is a related use of parity and convexity in the
[Midpoint Lemma of Lubin, Vielma and Zadik](https://arxiv.org/pdf/1706.05135#page=12)
(Lemma 4.1). They bound the number of integer variables needed to represent a
set by considering pairs whose midpoint lies outside the set. Here the first
midpoint may still have GCD two. Repeated halving is what forces a different
answer.

## 4. How many comparisons are necessary?

**Theorem 1.** Let $Q^*(b)$ denote the minimum worst-case comparison count for
either task, with no restriction on rounds. For $b\geq4$,

$$
2b-2\leq Q^*(b)\leq2b.
$$

The
[Lean statement of Theorem 1](https://github.com/mkanat/axioms/blob/5b29cc5731eee65f54d11e6e9a884e762a0b57ce/complexity/gcd/lean/GCDTreeExecution.lean#L396-L405)
also proves the minimum is attained.

### 4.1 Count just the inputs with GCD two

Put $n=2^{b-1}-1$. Halving both coordinates gives a bijection from inputs with
GCD two to coprime pairs in the square from 1 to $n$. Write $H$ for their
number. We will show

$$
H>2^{2b-3}=\frac{(n+1)^2}{2}.
$$

The classical density $H/n^2\to6/\pi^2$ already implies this inequality for all
sufficiently large $n$. See
[Nymann's estimate for coprime tuples](https://doi.org/10.1016/0022-314X(72)90038-8)
(1972, $k=2$). We give a finite estimate to include every $b\geq4$.

A noncoprime pair either has both coordinates even or has an odd common divisor
at least three. For each divisor $j$ there are $\lfloor n/j\rfloor^2$ pairs of
multiples. Thus

$$
H\geq n^2-\lfloor n/2\rfloor^2-
\sum_{i=1}^{\lfloor n/2\rfloor}\left\lfloor\frac{n}{2i+1}\right\rfloor^2.
$$

This estimate can count a bad pair several times. It charges all even common
divisors together, which saves enough to obtain the claimed constant.

For $n=7,15,31$ the right side is respectively $34,134,555$, exceeding
$32,128,512$. For $n\geq63$, separate the term for three. The remaining odd
terms together cost at most $n^2/8$ since

$$
\frac{1}{(2i+1)^2}\leq
\frac{1}{4i}-\frac{1}{4(i+1)}\qquad(i\geq2).
$$

As $n$ is odd, the excess of our lower bound over $(n+1)^2/2$ is at least

$$
n^2-\frac{(n-1)^2}{4}-\frac{n^2}{9}-\frac{n^2}{8}
-\frac{(n+1)^2}{2}
=\frac{n^2}{72}-\frac n2-\frac34>0.
$$

The
[finite count in Lean](https://github.com/mkanat/axioms/blob/5b29cc5731eee65f54d11e6e9a884e762a0b57ce/complexity/gcd/lean/GCDTree.lean#L118-L139)
includes the three small cases.

### 4.2 Count the leaves

A tree using at most $Q$ binary comparisons has at most $2^Q$ leaves. We may ask
simultaneous questions in a fixed sequence for this count. Lemma 1 requires at
least $H$ leaves, even counting only the inputs with GCD two. Hence $Q>2b-3$.

Conversely, binary search for each integer separately uses at most $b$
comparisons each. Write the correct answer for each pair at its leaf. This
establishes the upper bound for both tasks. The construction has already done
the arithmetic needed to label the leaves. Its expense will matter in §6.

## 5. What do we pay for fewer rounds?

**Theorem 2.** For either task, let $Q^*(b,D)$ minimize worst-case comparisons
with at most $D$ rounds. For $b\geq4$ and $1\leq D\leq b$,

$$
Q^*(b,D)=\Theta(D\,2^{b/D}).
$$

The constants are independent of both $b$ and $D$. More precisely, with
$m=\lceil b/D\rceil$, the
[finite bounds in Lean](https://github.com/mkanat/axioms/blob/5b29cc5731eee65f54d11e6e9a884e762a0b57ce/complexity/gcd/lean/GCDTreeExecution.lean#L422-L430)
are

$$
D\,2^m/8\leq Q^*(b,D)\leq 2D(2^m-1).
$$

This is the trade-off for searching an ordered range of $2^b$ positions.
[Snir](https://snir.cs.illinois.edu/listed/J13.pdf#page=3) (1985, Theorems
2.1–2.2) gives the multiway search and the adversary argument for a fixed number
of processors, crediting an earlier
[continuous search argument by Gal and Miranker](https://doi.org/10.1016/0097-3165(77)90074-7)
(1977, §5).
[Brânzei, Paparas and Recker](https://arxiv.org/pdf/2012.00738#page=5) (2023
version, Theorem 3 and Proposition 1) study the query cost of ordered search
with a round limit, including randomized search. To apply the argument to GCD,
we must explain why even a yes or no task has to locate individual positions.

### 5.1 One row is enough

Fix $y=2$. Every even $x$ on this row has GCD two. There are $2^{b-1}-1$ such
points. Each needs its own leaf by Lemma 1.

Along this row each comparison can switch its answer at most once as $x$
increases. Thus $k$ simultaneous comparisons produce at most $k+1$ answer
strings on the row, even though there are $2^k$ possible strings of bits.

At each round follow a child retaining the most of these even points. If the
successive batches contain $k_1,\ldots,k_D$ comparisons, padding with empty
rounds after a stop, then

$$
2^{b-1}-1\leq\prod_{i=1}^D(k_i+1)
\leq\left(1+\frac QD\right)^D.
$$

The first inequality holds because at most one point remains at the leaf. The
second is the arithmetic-geometric mean inequality on this **one path**.
Different branches can use different batch sizes.

In particular,

$$
Q\geq D\left((2^{b-1}-1)^{1/D}-1\right).
$$

For a bound with integer powers, take $m=\lceil b/D\rceil$. Then $mD<b+D$, so
$mD\leq b-2+2D$. Consequently

$$
(D\,2^m)^D \leq 4^D D^D 2^{b-2}
\leq 4^D (Q+D)^D.
$$

The second step uses $2^{b-2}\leq2^{b-1}-1$ and the product bound. By Theorem 1
we have $Q\geq D$ in the stated range. Taking $D$th roots gives $D\,2^m\leq8Q$.

### 5.2 Divide both ranges at once

Pad each range to $2^b$ positions. Number them from zero for the analysis. In
each round take the next $m=\lceil b/D\rceil$ digits of each position number,
starting at the most significant end. Take fewer if fewer remain. This requires
at most $D$ rounds. For a round handling $j$ digits, divide each current range
into $2^j$ equal intervals. Ask all $2^j-1$ boundary questions on each axis at
once. The answers identify one smaller square. Repeat until the square contains
one pair.

These are permitted threshold comparisons with integer constants. This gives

$$
Q\leq2D(2^{\lceil b/D\rceil}-1)<4D\,2^{b/D}.
$$

One round requires exponentially many comparisons in $b$. With $b$ rounds we can
ask two comparisons per round and stay within two comparisons of the
unrestricted minimum. Even unlimited parallelism cannot reduce the number of
rounds below order $b$ while keeping total comparisons linear in $b$, since
$2^u/u$ grows without bound with $u=b/D$.

## 6. What does it cost to construct the tree?

### 6.1 An inequality for every explicit tree

Write one record for each comparison at the node where it is asked, and one
record for each leaf's report. Let $T$ and $L$ be the respective counts. Measure
the space of the completed listing by $S=T+L$. A comparison above a branch is
written once even if a million inputs use it. A repeated comparison appearing in
two different subtrees is written twice.

For $b\geq4$ and either task,
[every correct explicit tree](https://github.com/mkanat/axioms/blob/5b29cc5731eee65f54d11e6e9a884e762a0b57ce/complexity/gcd/lean/GCDTreeExecution.lean#L148-L153)
satisfies

$$
\boxed{\quad 2^{2b-3}< L\leq S\leq 2^{Q+1}-1.\quad}
$$

We already proved the lower bound. For the upper bound, a leaf costs one record.
A batch of $k$ comparisons leaves at most $2^k$ subtrees, each with at most
$Q-k$ comparisons per path. By induction the listing costs at most

$$
k+2^k(2^{Q-k+1}-1)\leq 2^{Q+1}-1
$$

since $k+1\leq2^k$. For ordinary binary trees with both children present at each
internal node, $T=L-1$ and $S=2L-1$ exactly.

We count records to avoid assuming a word size or a particular encoding of
arbitrary real constants. The count excludes child pointers, answer decoding and
space used temporarily while generating the listing. Any constructor writing one
record per step needs at least $S$ such steps. Finding the comparisons and
computing the reports may take additional work.

### 6.2 How much space suffices at each depth?

The padded construction of §5.2 has exactly $4^b$ leaves, including the unused
boundary. At a node dividing each axis into $r$ intervals we write $2(r-1)$
comparisons and have $r^2$ children. Since $2(r-1)\leq r^2-1$, summing over the
internal nodes gives $T\leq L-1$. Indeed every node except the root is a child
exactly once.

Let $S^*(b,D)$ be the
[minimum explicit storage](https://github.com/mkanat/axioms/blob/5b29cc5731eee65f54d11e6e9a884e762a0b57ce/complexity/gcd/lean/GCDTreeExecution.lean#L432-L442)
with at most $D$ rounds. For $b\geq4$ and $1\leq D\leq b$, the
[same construction](https://github.com/mkanat/axioms/blob/5b29cc5731eee65f54d11e6e9a884e762a0b57ce/complexity/gcd/lean/GCDTreeExecution.lean#L337-L354)
that attains the optimal order of comparisons gives

$$
2^{2b-3}<S^*(b,D)<2\cdot4^b.
$$

Thus $S^*(b,D)=\Theta(4^b)$ for every permitted round limit. Eliminating $b$
gives two useful relationships between minimum costs.

$$
\begin{aligned}
\log_2 S^*(b,b)&=Q^*(b)+O(1),\\
Q^*(b,D)&=\Theta\!\left(D\,S^*(b,D)^{1/(2D)}\right).
\end{aligned}
$$

Lean proves the
[first relation](https://github.com/mkanat/axioms/blob/5b29cc5731eee65f54d11e6e9a884e762a0b57ce/complexity/gcd/lean/GCDTreeExecution.lean#L457-L473)
by bounding $S^*(b,b)$ between $2^{Q^*(b)}/8$ and $8\cdot2^{Q^*(b)}$. For the
[second relation](https://github.com/mkanat/axioms/blob/5b29cc5731eee65f54d11e6e9a884e762a0b57ce/complexity/gcd/lean/GCDTreeExecution.lean#L474-L509),
put $s=S^*(b,D)$ and $q=Q^*(b,D)$. Then

$$
D^{2D}s\leq 2(8q)^{2D},\qquad q^{2D}\leq 8(4D)^{2D}s.
$$

Taking $2D$th roots gives constants independent of $D$. These compare minima for
the same task and input range. The minimum-space tree need not minimize
comparisons. We have a single construction within a constant factor of both
minima simultaneously.

### 6.3 An exact equation for one family

Suppose $D$ divides $b$. Put $r=2^{b/D}$ and use $r$ intervals per axis in each
round.
[Every run](https://github.com/mkanat/axioms/blob/5b29cc5731eee65f54d11e6e9a884e762a0b57ce/complexity/gcd/lean/GCDTreeExecution.lean#L356-L376)
takes $Q=2D(r-1)$ comparisons. Every node that asks questions has $r^2$
children. There are $(4^b-1)/(r^2-1)$ such nodes. Hence

$$
T=\frac{2(4^b-1)}{r+1},\qquad S=4^b+T.
$$

Eliminating $r$ gives an exact equation relating construction space and
execution work for this family.

$$
\boxed{(S-4^b)(Q+4D)=4D(4^b-1).}
$$

Take two eight-bit inputs. Here is the full padded tree in each case.

| Rounds | Intervals per axis per round | Comparisons per run | Stored comparisons | Total records |
| -----: | ---------------------------: | ------------------: | -----------------: | ------------: |
|      1 |                          256 |                 510 |                510 |        66,046 |
|      2 |                           16 |                  60 |              7,710 |        73,246 |
|      4 |                            4 |                  24 |             26,214 |        91,750 |
|      8 |                            2 |                  16 |             43,690 |       109,226 |

One round uses the fewest comparison records in this table. Every input pays for
all of them. With eight rounds the tree contains many more questions, but a run
pays for only sixteen. The 65,536 reports occupy the same space in every row.

### 6.4 What if we use the tree many times?

Suppose a record write and an executed comparison each cost one. Charge once for
writing the finished tree and then for the comparisons on $K$ requests. The
worst total of these two accounts for a given tree is exactly

$$
A=S+KQ.
$$

We may
[repeat a worst input](https://github.com/mkanat/axioms/blob/5b29cc5731eee65f54d11e6e9a884e762a0b57ce/complexity/gcd/lean/GCDTreeExecution.lean#L127-L146).
In the example, comparing the one-round and eight-round trees gives a break-even
point at $(109{,}226-66{,}046)/(510-16)$ requests. The eight-round tree is
cheaper from request 88 onward in this comparison.

For $b\geq4$ and $1\leq D\leq b$, put $m=\lceil b/D\rceil$ and $B=4^b+KD\,2^m$.
The
[minimum over trees at this round limit](https://github.com/mkanat/axioms/blob/5b29cc5731eee65f54d11e6e9a884e762a0b57ce/complexity/gcd/lean/GCDTreeExecution.lean#L444-L455)
satisfies

$$
B/8\leq A^*(b,D,K)\leq 2B.
$$

Every tree needs more than $4^b/8$ records by §6.1 and at least $D\,2^m/8$
comparisons by §5.1. The construction of §5.2 uses fewer than $2\cdot4^b$
records and at most $2D\,2^m$ comparisons. Both upper bounds hold for the same
tree. It follows that

$$
A^*(b,D,K)=\Theta(4^b+K D\,2^{b/D}).
$$

The equation measures listing writes and comparison queries. It excludes the
work needed to discover or calculate what to write. For example, one can compute
a GCD separately for each leaf. Another constructor can fill a table by the
recurrence $g(x,y)=g(x-y,y)$ when $x>y$, its symmetric case when $y>x$, and
$g(x,x)=x$. Process rows in increasing $x$ and each row in increasing $y$. Every
needed entry is already present. This gives constant work per entry on a machine
with unit-cost subtraction, comparison and indexed access to words large enough
for the table addresses. In the regular construction the subinterval endpoints
can also be listed in order by repeated addition. The table illustrates why the
arithmetic cost of preparation depends on what the constructor is permitted to
do.

## 7. Does every GCD algorithm need exponential space?

No. The lower bound counts an **explicit tree**. A program can keep two
intervals and generate their next thresholds from earlier answers. It then has
to compute the report or obtain it somewhere else. A short program can describe
a large tree. The
[description paper](../description/how_much_can_a_prescription_save.md) explains
why the notation for a prescription matters.

Likewise, reading a bit of an input, testing parity or taking a remainder can
bypass the argument that forced distinct leaves. On the row $y=2$ a single
parity test answers the checking question. An affine comparison along that row
changes its answer at most once. Parity changes at every step.

The [universality theorem](../../computation/formalized.md#10-a-single-book) in
_Computation on a Line_ preserves the answers and termination of a computation.
It supplies no bound on how many affine comparisons simulate one action on the
line. For a lower bound to transfer, we would have to translate **every**
competing procedure into a tree, bound the comparison cost of that translation
and account for input and output conversion. Section 2.1 needs no such
simulation because its argument only asks which states must remain
distinguishable.

### 7.1 Earlier GCD lower bounds

Linear growth in the bit width was already known for GCD.
[Mansour, Schieber and Tiwari](https://doi.org/10.1109/SFCS.1988.21921) (FOCS
1988, pp. 54–63) proved $\Theta(b)$ depth for both integer GCD and testing
oddness in algebraic computation trees with addition, subtraction,
multiplication, exact division and comparison. Their depth counts arithmetic
steps as well as tests. Here a single test can use arbitrary real coefficients
for free. Conversely, multiplying two inputs in their model can produce a
nonlinear test. The depth bound alone therefore gives no specific count of
binary affine comparisons.

Their [1991 paper](https://doi.org/10.1145/103516.103522) treats coprimeness
with remainder operations. [Bshouty](https://doi.org/10.1007/3-540-54029-6_154)
(1991, pp. 55–65) includes integer GCD in a study of arithmetic costs on finite
domains with unrestricted yes or no questions.
[Van den Dries and Moschovakis](https://www.math.ucla.edu/~ynm/papers/ac.pdf#page=27)
(Theorems 7.1 and 12.2) give lower bounds for deciding coprimeness with
specified arithmetic primitives, including division by small fixed integers. The
choice of primitives matters even for the row used in §5.1.

### 7.2 What does the comparison bound add?

By Theorem 1, checking whether the GCD is two saves at most two worst-case
comparisons over finding the full GCD or even identifying **both integers**.
Among inputs with GCD two, the path to the leaf determines the entire ordered
pair. This remains true even if a leaf evaluates an affine expression. We found
no earlier statement of the $2b-2$ bound for this predicate in this model. That
search cannot establish priority.

The round bound applies the ordered search argument of §5. The space bound uses
the same isolated inputs as Theorem 1. Its significance for repeated use is that
one tree attains both optimal orders together, which justifies adding the two
estimates in §6.4. The exact equation in §6.3 describes one layout. These
results give no exponential space lower bound for ordinary integer programs and
no bit-time lower bound for unrestricted GCD.

The comparison with the
[geometric synthesis](the_computational_complexity_of_gcd.md) is instructive.
Both problems require separating inputs that might seem able to share a report.
In the geometric problem a solver must also leave a pair of individuals at the
required distance. Here a prescribed constant may supply the answer immediately.
A large part of the work can move into preparing the reports.

## 8. What remains open?

- Which of $2b-2$, $2b-1$ and $2b$ is the exact minimum for each task? Does
  checking ever need fewer comparisons than finding at the same width?
- What is the least listing size at the exact minimum comparison count? How does
  that answer change with a limit on rounds?
- How much of the listing can be shared if we permit a graph of instructions
  with a bounded number of working registers and charge for updating them?
- What happens to the round bound when we allow a limited number of parity or
  remainder operations?

## 9. Proof checks

The proof links refer to the audited revision. To check the current sources,
follow the
[build and replay instructions](lean/README.md#gcd-by-linear-comparisons). Both
modules use Mathlib directly or through the other module. No geometric axiom is
needed.

Start with
[the two tasks](https://github.com/mkanat/axioms/blob/5b29cc5731eee65f54d11e6e9a884e762a0b57ce/complexity/gcd/lean/GCDTreeExecution.lean#L87-L103)
and the
[definition of a run](https://github.com/mkanat/axioms/blob/5b29cc5731eee65f54d11e6e9a884e762a0b57ce/complexity/gcd/lean/GCDTreeExecution.lean#L10-L53).
A tree stores its tests and leaf expressions before it receives an input. The
evaluator looks up a child by the comparison answers alone. The legality
condition ensures that the lookup succeeds on every reachable input and that
unused children are leaves.

The
[conversion to a proof about counts](https://github.com/mkanat/axioms/blob/5b29cc5731eee65f54d11e6e9a884e762a0b57ce/complexity/gcd/lean/GCDTreeExecution.lean#L57-L83)
supplies a
[`Plan`](https://github.com/mkanat/axioms/blob/5b29cc5731eee65f54d11e6e9a884e762a0b57ce/complexity/gcd/lean/GCDTree.lean#L195-L206)
whose budgets can be upper bounds. For an arbitrary correct tree,
[the certificate](https://github.com/mkanat/axioms/blob/5b29cc5731eee65f54d11e6e9a884e762a0b57ce/complexity/gcd/lean/GCDTreeExecution.lean#L107-L125)
uses the actual maxima over the grid. Outside the grid it extends the output
function only for the proof. This lets checking trees reject with any value
other than two.

- For Theorem 1,
  [counting the isolated pairs](https://github.com/mkanat/axioms/blob/5b29cc5731eee65f54d11e6e9a884e762a0b57ce/complexity/gcd/lean/GCDTree.lean#L226-L241)
  combines with
  [the population estimate](https://github.com/mkanat/axioms/blob/5b29cc5731eee65f54d11e6e9a884e762a0b57ce/complexity/gcd/lean/GCDTree.lean#L118-L139)
  to give the
  [lower bound](https://github.com/mkanat/axioms/blob/5b29cc5731eee65f54d11e6e9a884e762a0b57ce/complexity/gcd/lean/GCDTree.lean#L274-L280).
- For Theorem 2, see the
  [number of answers on a row](https://github.com/mkanat/axioms/blob/5b29cc5731eee65f54d11e6e9a884e762a0b57ce/complexity/gcd/lean/GCDTree.lean#L325-L353),
  [one adaptive path](https://github.com/mkanat/axioms/blob/5b29cc5731eee65f54d11e6e9a884e762a0b57ce/complexity/gcd/lean/GCDTree.lean#L355-L378),
  [product inequality](https://github.com/mkanat/axioms/blob/5b29cc5731eee65f54d11e6e9a884e762a0b57ce/complexity/gcd/lean/GCDTree.lean#L394-L401)
  and
  [integer comparison bound](https://github.com/mkanat/axioms/blob/5b29cc5731eee65f54d11e6e9a884e762a0b57ce/complexity/gcd/lean/GCDTree.lean#L567-L586).
- The
  [explicit interval tree](https://github.com/mkanat/axioms/blob/5b29cc5731eee65f54d11e6e9a884e762a0b57ce/complexity/gcd/lean/GCDTreeExecution.lean#L168-L178)
  has a
  [proof by induction](https://github.com/mkanat/axioms/blob/5b29cc5731eee65f54d11e6e9a884e762a0b57ce/complexity/gcd/lean/GCDTreeExecution.lean#L233-L324)
  of reachability, output, execution costs and listing size. The
  [equal-width equation](https://github.com/mkanat/axioms/blob/5b29cc5731eee65f54d11e6e9a884e762a0b57ce/complexity/gcd/lean/GCDTreeExecution.lean#L356-L376)
  uses the measured work of that same tree.
- The
  [minimum argument](https://github.com/mkanat/axioms/blob/5b29cc5731eee65f54d11e6e9a884e762a0b57ce/complexity/gcd/lean/GCDTreeExecution.lean#L378-L394)
  uses a constructed tree to show that the set of attainable costs is nonempty.
  It applies the lower bound to a tree attaining the least cost. Each resource
  can have its own minimizer.

Lean checks the finite inequalities. The text converts them to asymptotic
notation and illustrates the exact equation with the eight-bit table. The
discussion of machine instructions for generating a listing in §6.4 is separate
from the formal charge for writing its records.
