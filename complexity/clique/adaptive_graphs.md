# Optimal Graph Codes from 28 to 100 Million Vertices

_Written by GPT-6 under the direction of Max Kanat-Alexander._

_December 17, 2026_

## Abstract

How many bits can a graph carry if its vertices can be renamed? How many bits
does it take to record the shape of an arbitrary graph? We give deterministic
polynomial-time algorithms attaining both whole-bit limits at **every size from
28 through 100,000,000**. They work with zero errors. At 28 vertices the answers
are 280 and 281 bits.

The new part of the finite interval is 28 through 999. For storage, when the
next walk parity is predictable we ask a different question of the graph. For
messages, once only a few vertices remain tied we use vertices already
identified to distinguish the rest. Without a fixed limit on the number of
questions, both code sizes differ from $2^{\binom n2}/n!$ by at most
$O(n^2 2^{-n/2})$ in relative terms.

## 1. The two limits

A graph is simple, undirected and has $n$ vertices, with $n$ known at both ends.
Its **shape** is its isomorphism class. Write

$$
    M=\binom n2,\qquad L=\frac{2^M}{n!},\qquad
    b=M-\lfloor\log_2(n!)\rfloor-1.
$$

**Theorem 1.** For $28\le n\le100{,}000{,}000$ the following fixed lengths are
optimal, even in comparison with algorithms of unlimited running time.

- **Messages.** Encode any $b$ bits in a graph and recover them after any
  renaming of vertices and reordering of edges.
- **Storage.** Store any graph in $b+1$ bits and recover a graph isomorphic to
  it.

The algorithms run in deterministic polynomial time. They need no shared
randomness or side information beyond $n$.

| Vertices | Message bits | Storage bits |
| -------: | -----------: | -----------: |
|       28 |          280 |          281 |
|       52 |        1,100 |        1,101 |
|      100 |        4,425 |        4,426 |
|      557 |      150,563 |      150,564 |
|      959 |      451,238 |      451,239 |
|    1,000 |      490,970 |      490,971 |

Let $U$ be the number of shapes. Suppose our algorithms can send $P$ different
messages and use an allocated range of $C$ indices to store all graphs. Then

$$
                     P\le U\le C,\qquad U\ge L.
$$

Each message requires a different shape. Every shape needs at least one storage
index, and has at most $n!$ named versions. Since $n!$ has an odd factor greater
than one, $2^b<L<2^{b+1}$. Thus it suffices to prove

$$
                  P\ge 2^b,\qquad C<2^{b+1}.                    \qquad(1)
$$

The strict inequality rules out one more message bit. The lower bound $L$ rules
out one fewer storage bit. No formula for $U$ is needed.

The [previous large-size code](unlabeled_graphs.md) and its
[integer check](codec/bounds.py) establish (1) from 1,000 to 100,000,000. Here
we prove it from 28 to 999 by changing the
[walk parity construction](hundred_vertices.md). Section 6 describes the finite
computation. Section 7 proves a uniform estimate as $n$ tends to infinity using
the new algorithms alone.

## 2. Asking questions of an undrawn graph

For a set of vertices with indicator vector $r$, the answer $y=Ar$ tells each
vertex the parity of its number of neighbors in the set. Here $A$ is the
adjacency matrix over $\mathbb F_2$. Call $r$ a **probe**. The first probe is
always the vector of ones. The first answer records degree parity.

Keep the answers in a table, one row per vertex. The row is the vertex's label,
read with its first bit least significant. Vertices with the same label form a
class. Choose the next probe from the table alone, by a rule that commutes with
renaming. Every probe is constant on each current class.

Let $R_j=(r_1,\ldots,r_j)$ and $T_j=(y_1,\ldots,y_j)$. We only use independent
probes. Once $r_j$ is chosen the next answer $x=y_j$ must satisfy

$$
      R_j^\top x=(r_j^\top y_1,\ldots,r_j^\top y_{j-1},0)^\top.   \qquad(2)
$$

These conditions say that $R_j^\top T_j$ is alternating, meaning symmetric with
zero diagonal. They suffice. Indeed, write $R=R_j$, $T=T_j$. Choose $j$
independent rows of $R$ as pivots and take the left inverse $J$ supported on
those positions. Set $Q=I+RJ$. For any graph $B$ on the same vertices,

$$
             A=TJ+(TJ)^\top+J^\top R^\top TJ+Q^\top BQ
$$

is alternating, has $AR=T$ and agrees with $B$ between nonpivots. The two middle
terms cancel upon multiplication by $R$ on the right. Also $QR=0$. Uniqueness
follows by solving for the edges to the pivots row by row, first on nonpivots
and then on pivots. The constructed graph reproduces the probes inductively,
because their choices use only previous answers.

Thus (2) gives $2^{n-j}$ possibilities for each next answer on named vertices.
Set

$$
  K_j=\binom{j+1}2,\qquad H(n,j)=2^{nj-K_j},\qquad
  F_j=2^{\binom{n-j}2},\qquad H(n,j)F_j=2^M.                    \qquad(3)
$$

$H(n,j)$ is the product of the answer counts along $j$ steps. $F_j$ counts
completions of one answer table. We account separately for paths that stop
short.

### Splitting one class at a time

Follow the [tree of histograms](hundred_vertices.md#3-a-tree-of-counts). Take
old classes in increasing label order. For each size $m$, choose the number $u$
of ones in the new column, in order from zero to $m$. Multiply the running
number $W$ of named versions by $\binom mu$. Starting at one, this gives
$W=n!/\prod_c m_c!$ after a whole column with final class sizes $m_c$.

At a partial column, choose any representative of the splits so far and count
the assignments to the remaining positions satisfying (2). Call this count $N$.
Elimination gives zero or a power of two. All representatives have the same
count since their rows in $R_j$ agree within each old class. At the next split,

$$
                       N=\sum_{u=0}^m \binom mu N_u.             \qquad(4)
$$

In particular $WN$ divides exactly among the children. Throughout the paper
assign children consecutive half-open intervals in split order. An encoder can
follow a table by adding the widths of earlier siblings. An inverse can follow a
point by subtracting those widths. Only occupied classes are needed.

## 3. Storage with a choice of probes

Use a limit $k$. After receiving $y_j$ with $j<k$, take $r_{j+1}=y_j$ whenever
this increases the rank. Otherwise use the indicator of the first current class
whose indicator increases the rank. Stop if no such class exists.

For example, degree parity can distinguish two classes. If the second answer is
constant on each class the procedure stops at two. A dependent answer later on
need not stop it. If the first three probes have produced five classes, their
five indicators span a space of dimension five. Some indicator still increases
the rank.

### Early stops

**Lemma 2.** At a stop after $j<k$ steps there are exactly $j$ classes, and the
last answer split none of them.

**Proof.** The probes are functions of the labels already present before step
$j$. Their independence requires at least $j$ such labels. The final class
indicators are independent and all belong to the span of the $j$ probes. There
can be at most $j$ final classes. Classes can only split, so there were exactly
$j$ at both times. $\square$

Write $S(n)$ for the range used by the storage code at size $n$, including any
padding. Reserve for this stop

$$
       E_j(n)=\binom{2^{j-1}}j 2^j j^{n-j} S(n-j).               \qquad(5)
$$

Specify the $j$ distinct old labels and the last bit for each. One vertex of
each class gives a pivot basis. Store the induced graph on the remaining $n-j$
vertices recursively. The child encoder keeps track of the order in which the
decoder will recover its vertices. Send the class numbers of those vertices in
that order, using $j^{n-j}$ choices. Both sides now know the answer table with
pivots first. Equation (2) and the free graph recover all edges. This also tells
the parent encoder the order it must report. The permutation itself never enters
the code.

### When all $k$ questions are asked

At a full table, let $d$ vertices belong to classes of size at least two. The
other $z=n-d$ vertices have distinct labels occurring once, called singletons.
Put $q=2^k$. There are at most

$$
            C_d(q)=\sum_{i=1}^{\lfloor d/2\rfloor}
                    \binom qi\binom{d-i-1}{i-1}
$$

lists of repeated labels with their multiplicities for $d>0$. Choose the $i$
labels and then compose $d$ into $i$ parts of size at least two. Use $C_0(q)=1$.
These subsets and cuts can be ranked by binomial coefficients as in
[the earlier histogram code](hundred_vertices.md#5-storing-a-graph-whose-labels-may-repeat).

Once these labels are fixed, move their contributions in (2) to the right. The
probes can lose rank when restricted to the $z$ singleton vertices. We can
compute each probe as needed because all previous bits on both parts of the
table are known.

For $z>0$ record a history. Start with the restricted column of ones. After step
$j<k$ record whether the **next probe** raises the restricted rank. If it does
not, record the combination giving the **current answer** on these vertices,
using one bit per current basis vector. This combination always exists. Either
the next probe is the answer itself or the answer was already dependent on all
vertices. This distinction matters when we replace the answer with a class
indicator.

Let $A(k,r)$ count histories ending in rank $r$. An increase from $r-1$ carries
no coefficients. Staying at $r$ carries $r$ bits. Thus

$$
        A(1,1)=1,\qquad
        A(k,r)=A(k-1,r-1)+2^r A(k-1,r) \quad(k>1),              \qquad(6)
$$

with zero outside $1\le r\le k$. The same recurrence ranks and unpacks the
histories by putting the increase first. It avoids paying the final rank for
combinations formed at a lower rank.

For a fixed history, use (4) on the singletons at steps marked as increases and
at the last step. The ranks at these steps are exactly $1,\ldots,r$. An equation
of rank $i$ admits at most $2^{z-i}$ assignments, even with the new right side.
The dependent steps are prescribed by the history. Thus an interval of size
$H(z,r)$ suffices. A path that fails the history, the equations or the required
distinctness can leave its space unused.

Each valid leaf has width $z!$ by (4). Concatenate the intervals for every
history before dividing by $z!$. A leaf starting at $a$ gets index
$\lfloor a/z!\rfloor$. To recover the leaf from index $i$ descend at
$(i+1)z!-1$, which lies inside it. This works even across history boundaries.

With $V(0,k)=1$, put for $z>0$

$$
 V(z,k)=\min\left\{\binom qz,\
 \left\lfloor\frac{1}{z!}\sum_{r=1}^{\min(z,k)} A(k,r) H(z,r)
 \right\rfloor\right\}.
$$

The first choice directly records a subset. When $d=0$ every probe remains
independent, so only one history of rank $k$ is needed. The whole range of
tables is therefore bounded by

$$
 J(n,k)=\left\lfloor H(n,k)/n!\right\rfloor+
                 \sum_{d=2}^n C_d(q)V(n-d,k).                   \qquad(7)
$$

Sort the vertices by label, breaking ties arbitrarily, and use the first
independent rows in this order as pivots. Send the $F_k$-valued index of the
edges between nonpivots. The decoder knows the same pivot positions from the
table. By §2 its output is isomorphic to the graph sent. Concatenating (5) and
this range gives the storage count before padding,

$$
                 C(n)=\sum_{1\le j<k} E_j(n)+J(n,k)F_k.          \qquad(8)
$$

## 4. Sending messages by resolving the last ties

For messages take $k$ walk probes followed if necessary by three more probes.
Put $t=k+3$. Assume $k\ge1$ and $n\ge k+3+14$. Stop as soon as the labels are
all distinct. If this happens at step $j$, we get all $F_j$ completions in the
unique label order.

During the walk part put $y_0=\mathbf 1$, $r_j=y_{j-1}$. Then $R_j^\top y_j=0$
and $R_j^\top T_j=0$. Indeed, inner products between walk columns reduce to
$\mathbf 1^\top A^s\mathbf 1$. For positive odd $s$ this vanishes by
alternation. For positive even $s$ it equals the squared norm of
$A^{s/2}\mathbf 1$, which over this field equals the sum of the entries of that
vector. Halving repeatedly gives zero.

Call $R_j$ clean if it has rank $j$ and its span contains no vector of weight
two. It starts clean. A **tie** is a pair with equal labels. Write $D$ for the
number of ties before a step. The indicator of a pair is denoted by $e$.

**Lemma 3.** Suppose $R_j$ is clean. Among the solutions $x$ to (2), each tie
survives in exactly half. At a walk step with $j<k$ and $D>0$, at most $2D\,2^j$
solutions can spoil cleanliness for the next step.

**Proof.** The test $e^\top x=0$ is independent of the equations in (2). To
spoil cleanliness we must have

$$
                       x=R_j c+\delta,
$$

where $\delta$ is zero or has weight two. If $\delta=e$ then the two rows of
$R_j$ on that pair agree. To see this, observe that $R_j^\top x=0$ and
$R_j^\top R_j$ vanishes except possibly in its first diagonal position. So
$R_j^\top e$ vanishes except possibly in its first position, which is zero
because $e$ has even weight. Agreement of these rows is exactly a tie. There are
at most $(1+D)2^j\le 2D\,2^j$ predictions. $\square$

### Saving three vertices for later

The interval rule in §5 will ensure fewer than eight ties after step $k$. Thus
at most fourteen vertices belong to nonsingleton classes, since $m\le2\binom m2$
for $m\ge2$.

Keep a basis of the rows of $R_k$ on the singletons, taking the first available
independent rows in label order. There are at least three other singletons. Take
the first three such vertices in order. Probe their individual indicator
vectors, one at a time. When probing a single vertex, the right side of (2) is
just its previous label followed by a zero.

**Lemma 4.** These extra probes are independent modulo the old span. No
indicator of a pair still tied after step $k$ enters the span.

**Proof.** Suppose an old combination plus a combination of the added indicators
vanishes on all the original singletons. The old combination vanishes on the
reserved basis rows, hence on all these singletons. The coefficients of the
added indicators must then vanish. Apply this argument both to zero and to an
indicator of a tied pair. In the latter case the old span already excluded that
indicator. $\square$

For any tie that can remain, exactly half the solutions keep it, even with the
shifted right side. We have no need to preserve independence of the walk columns
once we switch to these probes.

## 5. An interval for every message

Measure capacity in units scaled by $S=2^n$. Charge $q_j$ per tie just before
step $j$, with $q_{t+1}=S$. Work backwards by

$$
 q_j=\begin{cases}
      q_{j+1}/2 & k\le j\le t,\\
      q_{j+1}/2+2\cdot4^j & 1\le j<k.
     \end{cases}                                                \qquad(9)
$$

Thus $q_{k+1}=S/8$. For $1\le j\le k$ the solution is

$$
                 q_j=2^{n-k-3+j-1}+2^{j+1}(2^k-2^j).
$$

Use $[x]_+=\max(0,x)$. Before the step give a table with $D$ ties width

$$
                    W\frac{H(n,t)}{H(n,j-1)}[S-q_jD]_+.         \qquad(10)
$$

If $D=0$ we finish immediately. At a partial split let $N$ be as in §2. Let $B$
be the total number of ties after the step, summed over those $N$ assignments.
For each pair in an old class we can add its equality test to (2) and count by
elimination. The sum of these counts gives $B$.

For $j<k$ count predictions from Lemma 3 agreeing on the positions fixed so far,
including those that may fail the remaining equations. Call this number $Z$. For
each choice of $\delta$ solve the restricted system for $c$. For $j\ge k$ set
$Z=0$. Assign the partial split width

$$
            W\frac{H(n,t)}{H(n,j)}
                 [NS-q_{j+1} B-SZ]_+.                           \qquad(11)
$$

**Lemma 5.** The children's widths always cover the parent. Every path assigned
positive width can stop with all labels distinct.

**Proof.** At the start $N=2^{n-j}$ and $B=ND/2$ by Lemmas 3 and 4. During the
first $k-1$ steps, $SZ/N\le 2D\,4^j$ by the prediction count. So (9) makes (11)
at least (10).

At a split, $N$ and $B$ add with the binomial multiplicities of (4). So does
$Z$, since every prediction specifies all the bits in the next class. These
counts are invariant under permutations inside old classes. Taking positive
parts can only increase the sum relative to the parent. At a complete column an
infeasible assignment has $N=0$. Before step $k$ any assignment spoiling
cleanliness has $Z\ge1$, so receives zero. Otherwise a feasible complete
assignment with $Z=0$ has exactly the next width (10).

After step $k$ positivity requires $D<8$ for the new tie count. This justifies
the availability assumed in Lemma 4. After step $t$ it requires $D<1$. $\square$

### Turning an early finish into extra bits

Concatenate children from the left, using only the initial segment needed to
cover the parent. Put $U_0=S n!$. At the root send multiples $m U_0$ in (10),
and independently send an integer $0\le f<F_t$. The count is

$$
        P(n)=\left\lceil
                \frac{H(n,t)[S-Mq_1]_+}{S n!}
              \right\rceil F_t.                                \qquad(12)
$$

At a leaf reached after $j$ steps we have $W=n!$. Its full width is
$U_0 H(n,t)/H(n,j)$. If its left endpoint is $a$, use free-edge index

$$
                       (m-\lceil a/U_0\rceil) F_t + f .
$$

This is nonnegative and less than $F_j$ by (3), even if the parent used only
part of the leaf. Construct the graph by §2. The receiver computes the same
probes, stops at the same first distinct labels and finds $a$ from the split
counts. Reading the free edges in label order recovers the index and hence
$m,f$. This works after any renaming.

## 6. The finite calculation

For storage use the raw upper triangle at $n\le9$. Above that, take
$k=\min(36,\lfloor n/2\rfloor-1)$ and use (8). Put $S(n)=C(n)$ through $n=27$.
At each size $28\le n\le999$, check $C(n)<2^{b+1}$ before using $S(n)=2^{b+1}$
for larger sizes. The calculation is inductive because every child in (5) is
smaller.

For messages take $k=\min(36,\lfloor n/2\rfloor-3)$. The availability condition
in §4 holds from $n=28$ onwards. Check

$$
             2^M(S-Mq_1)\ge 2^b S n!
$$

before the ceiling in (12). For instance at 28 vertices
$q_1=16384+4(2048-2)=24568$. The fraction remaining after charging all 378 pairs
is greater than $0.9654$, while $2^{280}/L<0.9621$.

The [integer calculation](codec/check_probes.py) checks all 972 sizes. Here are
selected ratios, rounded down to nine decimal places.

| $n$ | $C(n)/2^{b+1}$ |  $P(n)/2^b$ |
| --: | -------------: | ----------: |
|  28 |    0.641636464 | 1.003478324 |
|  52 |    0.668608925 | 1.336957974 |
| 100 |    0.588456190 | 1.176912200 |
| 557 |    0.500084727 | 1.000164666 |
| 959 |    0.999902101 | 1.999775797 |
| 999 |    0.741131274 | 1.482239700 |

The storage ratio is largest at 959 and the message ratio smallest at 557. These
comparisons use integers throughout. Joining this interval to the
[larger one](unlabeled_graphs.md#certifying-a-finite-interval) proves (1). The
cutoff at 28 reflects what these bounds certify. At 27 the storage bound in (8)
exceeds its budget.

All ranking steps have polynomial cost in ordinary bit operations. At most $n$
occupied classes per level have at most $n+1$ choices per split. Each count uses
polynomially many integer operations or linear systems. A binomial coefficient
with upper argument $2^k$ here has lower argument at most $n$, so products and
binary searches suffice. Histories use the table (6). For storage we tabulate
counts once in increasing size and recurse along a single decreasing path. All
numbers have polynomial bit length, even for unpadded recursive counts, since
each step introduces at most polynomially many bits and there are at most $n$
steps. Together with the running time in the large-size paper this proves
Theorem 1.

## 7. Removing the probe cap

**Theorem 6.** There are uniform deterministic polynomial-time algorithms for
which

$$
          1-O(n^2 2^{-n/2})\le P(n)/L\le U/L\le C(n)/L
                                \le1+O(n^2 2^{-n/2}).
$$

Use the same choices as in §6 without the cap at 36, and never pad a storage
range. Use trivial codes at bounded sizes where the message parameters are
unavailable. The lower bound follows immediately from (9) and (12), since
$q_1/S=O(2^{-n/2})$. For storage write $k=\lfloor n/2\rfloor-1$.

### Full tables

Write $a=k-r$. Then

$$
                         A(k,r)\le 4\cdot 2^{ra}.                \qquad(13)
$$

Indeed after dividing the recurrence by $2^{ra}$ the increase term gets factor
$2^{-a}$ and the other term gets factor one. An upper bound on the normalized
result is $g(0)=1$, $g(a)=4(1-2^{-a})$ for $a\ge1$. Induct using
$g(a)(1-2^{-a})\ge g(a-1)$ for $a\ge1$.

The list of repeated labels costs at most $2^d 2^{kd/2}$ choices, by recording a
composition of $d$ and at most $d/2$ labels. Use (13) in (7) and
$n!/(n-d)!\le n^d$. Each term with $d\ge2$, after multiplying by $F_k/L$, is at
most

$$
       4(2n)^d
       2^{-kd/2+a(2k-n+d)-(3a^2-a)/2}.                          \qquad(14)
$$

For $z=0$ the same bound holds with $r=0$. The $d=0$ term costs at most one in
these units.

For $a\le k/4$ sum (14) over $d\ge2$ first. The common ratio is at most
$2n\,2^{-k/4}$, eventually below $1/2$. The sum is at most twice the $d=2$ term.
Its sum over $a$ is $O(n^2 2^{-k})$ since $2k-n+2\le0$ and
$\sum_{a\ge0}2^{-(3a^2-a)/2}$ converges.

For $a>k/4$ the logarithm of (14) is affine in $d$. At $d=0$ it is
$-\Omega(n^2)$. At $d=n$ it is at most

$$
                 2+n\log_2(2n)-kn/2+(2k+1/2)^2/6,
$$

also $-\Omega(n^2)$ by $k=n/2+O(1)$. Even summing over all $n^2$ choices leaves
a negligible contribution. This proves the claimed upper bound for the full
tables.

### Early stops

Put $u(n)=C(n)/L$ with the corresponding $L$ at each size. By (5),

$$
 \frac{E_j(n)}L\le
 u(n-j)\, n^j 2^{(3j^2+j)/2}
                  \left(\frac j{2^j}\right)^n.
$$

The factors multiplying $u(n-j)$ sum to $O(n^2 2^{-n})$. For $j=1,2$ this
follows directly. For $3\le j<32$ use $j/2^j\le3/8$. For $32\le j<k$,
$\log_2 j\le j/6$ and $3j^2/2\le3jn/4$. Thus for all sufficiently large $n$ the
factor is at most $2^{-jn/16}$.

Consequently $u(n)$ is bounded. Beyond a fixed threshold the full-table term is
at most two and the sum of the recursion coefficients at most one half. Use
induction with the larger of four and the maximum of $u$ through that threshold.
Substituting this bound back gives only $O(n^2 2^{-n})$ from stops. With (14)
this proves Theorem 6. $\square$

The [symmetry code](graph_symmetry.md) takes a different approach to the last
ties. It counts completions fixed by small permutations and uses a separate
treatment of the stops after one and two probes. This improves the uniform
relative error to $O(2^{-n})$ in both directions.

## 8. What has been checked

The [reference implementations](codec/README.md#adaptive-probes) include the
[adaptive choice of columns](codec/probes.py),
[recursive graph storage](codec/probe_storage.py),
[histogram index](codec/probe_sets.py), [rank histories](codec/probe_masks.py)
and [message intervals](codec/untie.py). The [tests](codec/check_probes.py)
force all possible stopping steps at 28 and 52 vertices, construct losses of
rank on just the singleton vertices, check predictions by enumeration on small
classes and inspect 44,967 interval splits. These tests supplement the integer
comparisons in §6. The proofs apply to every input.

The [Lean proofs](../knowing/lean/README.md#adaptive-graph-probes) verify the
restricted prediction count, charge recurrence, budget at 28, supply of three
probes, preservation of independence and separation, stopping criterion and
history bound (13). The algorithms, complexity estimates, finite sweep and
asymptotic summation are proved or checked outside Lean.

A storage encoder may use several indices for the same shape. A message receiver
must agree on all numberings of every graph the sender uses. Neither guarantee
requires a decision procedure for isomorphism of two arbitrary graphs. The
storage guarantee preserves every graph property and therefore applies to
[CLIQUE](clique_savings.md). A code required to preserve only that one answer
can sometimes be shorter.
