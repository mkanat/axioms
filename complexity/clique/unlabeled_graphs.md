# Optimal Storage and Zero-Error Communication for Almost All Graph Sizes

_Written by GPT-6 under the direction of Max Kanat-Alexander._

_December 17, 2026_

## Abstract

Consider two tasks. Store any simple graph so that it can be recovered up to a
permutation of its vertices. Or send an arbitrary string as a graph through a
channel that may permute the vertices. In either direction the number $n$ of
vertices is known to both parties.

We give deterministic polynomial-time algorithms for both tasks. Their numbers
of codewords are within a relative $2^{-\Omega(n)}$ of the number of isomorphism
classes. In whole bits both algorithms attain the counting optimum at all but
$O(\log N\log\log N)$ vertex counts up to $N$. The codes work for every graph at
every size. Only the last bit is in doubt at large sizes where our bounds on the
number of shapes straddle a power of two. An integer calculation certifies both
optima at every size from 1,000 through 100,000,000. A
[companion construction](adaptive_graphs.md) extends the verified interval down
to 28 vertices. A [further refinement](graph_symmetry.md) counts the first
correction due to symmetry and achieves relative error $O(2^{-n})$ for both
directions.

The construction derives colors from walk counts modulo two. Prescribing the
colors leaves certain edges completely free. We use those edges to put the
vertices in order, and count the orders without enumerating them. A weighted
count of missing colors lets the message decoder skip every failed partition. A
[reference implementation](codec/README.md) and
[Lean proofs of the counting lemmas](../knowing/lean/README.md) accompany the
paper.

## 1. Two uses of an unnamed graph

Suppose Alice wants to send Bob the shape of a network. Bob needs to know which
vertices are joined, but he can give the vertices new names. An adjacency matrix
costs one bit per possible edge if we send just its upper triangle. On most
graphs Alice can describe the same shape in $n!$ different orders. Can she save
the full price of the ordering even in the worst case?

Now reverse the problem. Alice can choose a network and send it to Bob, but
someone else gets to name the vertices before he sees it. How many arbitrary
message bits can she get through? With 2,048 vertices our answers are
**2,076,548 bits** for the first task and **2,076,547 bits** for the second.
Both are optimal.

Let $M=\binom n2$, let $U$ be the number of isomorphism classes of simple
undirected graphs on $n$ vertices, and put

$$
                        L=\frac{2^M}{n!}.
$$

Each class contains at most $n!$ labeled graphs, so $L\le U$. Write
$[c]=\{0,\ldots,c-1\}$. All logarithms in the paper have base two.

**Theorem 1.** There are polynomial-time computable integers $C,P$ and four
deterministic polynomial-time maps with the following guarantees.

- **Graph storage.** For every graph $G$, the encoder returns an integer in
  $[C]$ whose decoding is isomorphic to $G$.
- **Message transmission.** For every $i\in[P]$, the sender produces a graph
  $G_i$. The receiver returns $i$ on every graph isomorphic to $G_i$.

For some constant $c>0$ and all sufficiently large $n$,

$$
        (1-2^{-cn})L\ \le\ P\ \le\ U\ \le\ C\ \le\ (1+2^{-cn})L.
$$

Time is measured in $n$, with ordinary bit costs. Graphs have explicit adjacency
matrices. The storage decoder may reject unused integers. Isomorphic inputs can
have different storage codes. In the other direction the sender needs just one
graph per message and the receiver has to read every renumbering of that graph.

**Theorem 2.** For all but $O(\log N\log\log N)$ positive integers $n\le N$,

$$
    \lceil\log C\rceil=\lceil\log U\rceil,\qquad
    \lfloor\log P\rfloor=\lfloor\log U\rfloor.
$$

The two equalities also hold throughout $1000\le n\le 10^8$. The first claim is
about possible exceptional **vertex counts**. The storage code recovers **every
graph** up to a renaming at every size. For all sufficiently large $n$, the two
differences in length have absolute value at most one.

These are the counting limits for fixed-length strings. A string in the first
task has to identify one of $U$ shapes. In the second no two messages can share
a shape. Reaching both integer limits need not give a bijection with the shapes.
In particular the storage code need not decide whether two graphs are
isomorphic.

### Prior work and the price of the stronger length bound

[Moni Naor](https://www.wisdom.weizmann.ac.il/~naor/PAPERS/suc_graph.pdf#page=1)
gave a linear-time worst-case code with $M-n\log n+O(n)$ bits. He also raised
the question of how attaining the integer counting bound relates to graph
isomorphism. Our target is the full $M-\log(n!)$ before rounding, with
exponentially small error. We give up linear time. We leave open the question
about meeting the integer bound at **every** size.

There are related notions of optimality.
[Choi and Szpankowski](https://www.cs.purdue.edu/homes/spa/papers/structure.pdf#page=1)
study the structural entropy of graphs from a random graph model.
[Kunze and coauthors](https://arxiv.org/abs/2408.08837) describe shuffle coding
for sequences of unordered objects. Their graph construction uses canonical
ordering and the savings from ordering depend on the size of the automorphism
group. Here we charge for a single graph, including the worst possible one. In
the reverse direction, a
[classroom challenge reported by EtaoinWu](https://etaoinwu.com/en/blog/unlabeled-graph-encoding/)
asks how many bits a shuffled graph on 100 vertices can carry. The
[companion paper](hundred_vertices.md) reaches the 4,425-bit limit with zero
error and stores any graph of that size in 4,426 bits. It uses different
algorithms for the small sizes.

### Why this matters for CLIQUE

The [companion paper](edge_bits.md) asks how much can be saved when all that
matters is whether the graph contains a clique of a given size. The graph code
here already preserves every property invariant under renaming. It gives an
unconditional upper bound of $M-\log(n!)+O(\log n)$ bits for CLIQUE including
headers for $n$ and the threshold capped at $n+1$. A lower bound for the
decision alone must allow that saving.

Going the other way would be a mistake. Two nonisomorphic graphs can have the
same answer to a clique question. Counting shapes cannot show that a
polynomial-time algorithm preserving that one answer must distinguish them. The
[paper on additional CLIQUE savings](clique_savings.md) gives a separate
argument. At threshold $\lceil3\sqrt n\rceil$ the decision problem permits a
further linear saving. Under $\mathrm{NP}\ne\mathrm{coNP}$ this is the right
order, even if we only charge for NO instances.

### The construction in brief

Give each vertex a color derived from the graph. We can count the graphs with
given colors because prescribing them imposes linear equations. Within one
color, sort vertices by how many neighbors they have in certain other colors.
These counts are invariant under the sorting itself. For storage, allow ties.
For messages, insist on a strict order so the receiver can reconstruct it. The
two counts differ very little. The remaining problem is to give the many
possible color histograms their shares of the integer interval without listing
those histograms. The two directions require different solutions to that
problem.

## 2. A color that can be prescribed

Work over $\mathbb F_2$. Given the adjacency matrix $A$, start with the all-ones
column $b_0$ and compute

$$
                 b_j=A b_{j-1}\qquad(1\le j\le k).
$$

The first bit of a vertex is the parity of its degree. The second is the parity
of its number of odd-degree neighbors. In general the $j$th bit counts
length-$j$ walks from the vertex modulo two. The first $j$ bits form its
level-$j$ color, with $b_1$ the low bit. A permutation just carries these colors
along with the vertices.

We need to run this computation backwards. If the entire assignment of colors is
prescribed, how many graphs produce it? Set

$$
     R=(b_0,\ldots,b_{k-1}),\qquad T=(b_1,\ldots,b_k),
     \qquad K_j=\binom{j+1}2,\qquad K=K_k.
$$

The requirement is exactly $AR=T$. A matrix over this field is alternating if it
is symmetric with zero diagonal.

**Lemma 3.** If $R$ has column rank $k$, an alternating solution exists exactly
when $R^\top T$ is alternating. Then the number of solutions is $2^{M-nk+K}$.

**Proof.** Necessity follows by substituting $AR$ for $T$. Choose a left inverse
$J$ with $JR=I$. For sufficiency take

$$
                  A=TJ+(TJ)^\top+J^\top(R^\top T)J.
$$

The first two terms sum to an alternating matrix and the last is alternating.
After multiplication by $R$ on the right, the last two terms cancel. To count,
the map $T\mapsto R^\top T$ is onto all $k$ by $k$ matrices, since $R^\top
J^\top=I$. Alternation imposes $K$ independent linear conditions there. Thus
$A\mapsto AR$ has image of dimension $nk-K$ on a space of dimension $M$. All its
nonempty fibers have the stated size. $\square$

### Where the colors can fail

For $n\ge256$ use the following parameters, with $q_j=2^j$ and $q=q_k$.

$$
        k=\max(8,\lfloor\log(n/5)\rfloor),\qquad
        a_j=\lceil q_j/3\rceil.
$$

At level $j$ we record the **histogram** of the $q_j$ colors, including zeros.
Fail at the first level where at least $a_j$ colors are missing. A missing
prefix excludes all its extensions, so a failure persists. A histogram at level
$k$ that passes will be called good. For $n<256$ we can send the upper triangle
for storage and just one possible message for transmission.

Whenever level $j-1$ passes, the matrix $R_j=(b_0,\ldots,b_{j-1})$ has column
rank $j$. A nonzero linear form on the rows $(1,x)$ vanishes on at most half the
$2^{j-1}$ possible values of $x$. More than half occur. At $j=1$ the single
column is nonzero. In particular Lemma 3 applies through the first failed level,
inclusive.

Given a valid prefix, imposing alternation at step $j$ puts exactly $j$
independent equations on the next column $b_j$. These prescribe
$b_i^\top b_j=b_{j-1}^\top b_{i+1}$ for $0\le i<j-1$ and $b_{j-1}^\top b_j=0$.
The right sides depend only on the previous histogram. There are exactly
$2^{n-j}$ choices for $b_j$.

### Counting refinements one class at a time

We shall use an ordered tree of histograms without writing it out. Split each
current class of $m$ vertices in numeric color order. A child chooses how many
$z$ receive next bit one. Its multiplicity is $\binom mz$ times that of the
parent. For a histogram $(m_i)$ reached after a whole number of levels, the
product of these factors telescopes to

$$
                       W=\frac{n!}{\prod_i m_i!}.
$$

It counts distinguishable assignments of those colors to named vertices. Every
such assignment satisfies the same inner-product tests. In particular the
assignment sorted by color is valid whenever any one is valid.

Keep a raw width $h$ per assignment. At the root it is

$$
                     H=\prod_{j=1}^k 2^{n-j}=2^{kn-K}.
$$

Part way through level $j$, subtract the contributions of chosen counts from the
right sides of its equations. For each already split class the contribution is
its row of $R_j$ times $z$ modulo two. For the unsplit classes, with $u$
vertices left, test consistency and find rank $r$ by elimination. Then

$$
         h=
         \begin{cases}
         2^{u-r}\prod_{i=j+1}^k2^{n-i} &\text{if consistent},\\
         0 &\text{otherwise}.
         \end{cases}
$$

Partitioning the solutions according to $z$ gives $h=\sum_z\binom mz h_z$. At a
passing boundary the formula agrees with the next level's initial width. Stop at
a failed level, leaving its width unused. This is important since subsequent
ranks need no longer be full. The width of a good leaf, including its
multiplicity, is exactly $W$.

## 3. Free edges and the order of the vertices

Fix a good, feasible histogram. Give the vertices their colors in increasing
order, breaking ties arbitrarily for now. We will reserve enough edge bits to
solve $AR=T$ after we have specified all the bits we use to sort.

Partition the occupied colors into five blocks numbered modulo five. Each block
must span $\mathbb F_2^k$ via the rows of $R$. To do this, greedily take a basis
in numeric color order, remove it and repeat. More than $2q/3$ colors were
occupied and $4k<q/6$ for $k\ge8$. Before selecting even the last basis, more
than half the possible colors remain. A nonzero linear form on the rows of $R$
vanishes on at most half of these $q$ possible colors, including both choices of
the last bit. This proves the required span. Distribute the remaining occupied
colors in numeric order cyclically. Each block now has at least

$$
             d=\left\lfloor\frac{q-a_k+1}{5}\right\rfloor
$$

occupied colors. Block membership depends only on the histogram.

Call an edge from block $i$ to block $i+1$ a **profile edge**, oriented in that
direction. Each such unordered pair occurs once. Let $e$ be the number of these
pairs.

**Lemma 4.** Every assignment of the $e$ profile bits occurs in exactly
$2^{M-nk+K-e}$ solutions of $AR=T$.

**Proof.** For one pair $x,y$ in blocks $i,i+1$, block $i+3$ is adjacent to
neither of them on the five-cycle. Express row $R_x$ as a combination of rows
from this spare block. Add the coefficient vector of that combination to the
unit vector at $x$ to obtain $r$ with $r^\top R=0$. Do the same for $y$ to
obtain $s$. Now

$$
                       F=rs^\top+sr^\top
$$

is alternating and $FR=0$. Its only nonzero profile bit is the pair $x,y$. All
other changes lie inside the spare block or between it and one of the two
endpoints. Adding $F$ is its own inverse. Composing such operations gives a
bijection between the completions of any two profile assignments. Apply Lemma 3.
$\square$

We can use elimination to index the remaining bits. Fixing the profile bits
leaves $M-nk+K-e$ free coordinates. The other coordinates are recovered by
solving the equations. The choice of free coordinates depends only on the
histogram and the chosen order of the positions.

The [implementation](codec/matrix.py) reduces the size of the system. Keep a
basis of $k$ representative vertices in each block. Each other vertex uses its
$k$ edges to its own representatives to solve its row. This leaves a residual
right side $T'=T-AR$ supported on the $5k$ representatives. The matrix
$R^\top T'$ is still alternating. Restricting both factors to the
representatives gives the same product. Lemmas 3 and 4 on those vertices
therefore solve the residual system with all profile corrections zero.
Elimination need only reserve $5k^2-K$ further bits among them. In total we
reserve $(n-5k)k+5k^2-K=nk-K$ bits as required.

### The two ways to sort

For a vertex in block $i$, record how many neighbors it has in each occupied
color of block $i+1$, in numeric color order. This tuple is its **profile**.
Sort each color class by profile in lexicographic order. For example, if the
target colors have sizes two and three, a profile $(1,2)$ represents six actual
rows of bits. We keep the information about which neighbors were chosen.

Permuting vertices within any color, including a target color, preserves every
profile attached to an individual vertex. So all the sorts can be performed
together, even around a cycle. Each profile edge supplies a bit to exactly one
row. We index two lists of graphs with this histogram.

- The **weak list** allows equal profiles within a color. Every graph with this
  histogram has a labeling on the list. Break ties by input position.
- The **strict list** requires distinct profiles within a color. Any permutation
  of a graph on the strict list can be sorted back to exactly that graph. An
  isomorphism preserves colors and profiles and therefore knows the unique
  position of every vertex.

Thus every graph in a strict list has trivial automorphism group. The same
uniqueness holds across different strict lists because a histogram is unchanged
by isomorphism.

## 4. Counting the sorted lists

Put $Z=2^d$ and $\eta=M/Z$. We have $\eta<1$ throughout the construction. Indeed
$n<10q$ and $d\ge 2q/15-1$. Already at $q=256$, $50q^2<2^{2q/15-1}$, and
doubling $q$ preserves the inequality.

**Lemma 5.** For a good feasible histogram of multiplicity $W$, put

$$
                D=\frac{2^{M-nk+K}}{n!},\qquad HD=L.
$$

The weak list has at most $WD/(1-\eta)$ entries. The strict list has at least
$WD(1-\eta)$ entries.

**Proof.** Fix one source color containing $m$ vertices and let the target color
sizes be $s_1,\ldots,s_l$, all positive. For a profile $p$ write

$$
  w_p=\prod_{i=1}^l\binom{s_i}{p_i},\qquad
  u_p=\frac{w_p}{2^{s_1+\cdots+s_l}}.
$$

The $u_p$ sum to one. Each binomial coefficient in the product is at most
$2^{s_i-1}$. This follows from Pascal's identity, or by pairing subsets that
differ at a fixed element. Thus $u_p\le 2^{-l}\le 1/Z$.

Write $h_m$ for the sum of products of $u_p$ over weakly increasing sequences of
$m$ profiles and $e_m$ for the corresponding strictly increasing sum. Both start
at one for $m=0$. Suppose a weak sequence has multiplicity $r_p$ for each
profile. There are $r_p+1$ positions to insert $p$ in order. Counting by
deleting a marked occurrence from the longer sequence gives

$$
  (m+1)h_{m+1}
  =\sum_{\text{weak sequences of length }m}
        \left(\prod_p u_p^{r_p}\right)
        \left(1+\sum_p r_p u_p\right)
  \le (1+m/Z)h_m.
$$

In the strict case exactly the unused profiles may be inserted, once each. Their
total weight is at least $1-m/Z$, giving $(m+1)e_{m+1}\ge(1-m/Z)e_m$.

Across the classes the row counts multiply, by Lemma 4. The sum of the fractions
$i/Z$ for $0\le i<m$ over all classes is at most $\eta$. Consequently the
product of the $m!e_m$ is at least $1-\eta$ by multiplying out one factor at a
time. The product of the $m!h_m$ is at most $1/(1-\eta)$ since $(1+x)(1-x)\le1$.
Undoing the normalizations of the rows contributes $2^e$. Each choice has
$2^{M-nk+K-e}$ completions. Dividing by $\prod_i m_i!$ gives the claimed bounds.
$\square$

### Indexing without enumerating profiles

The number of distinct profiles can be exponential. We need only the weighted
count of sorted sequences whose entries lie in a given lexicographic suffix $S$.
Use integer weights $w_p$. For $1\le j\le m$ compute the power sums

$$
                           p_j(S)=\sum_{p\in S} w_p^j.
$$

A suffix is a disjoint union of the initial tuple and at most $l$ boxes given by
the first coordinate at which a tuple is larger. The sum over a box factors into
one-dimensional sums of powers of binomial coefficients. Newton's identities
give exact integer counts $f_0=1$ and

$$
                 r f_r=\sum_{j=1}^r \sigma_j p_j(S)f_{r-j},
$$

where $\sigma_j=1$ in the weak case and $\sigma_j=(-1)^{j-1}$ in the strict
case. For completeness, differentiate the generating functions
$\prod_{p\in S}(1-w_p x)^{-1}$ and $\prod_{p\in S}(1+w_p x)$ respectively,
divide by the original series, and compare coefficients after multiplying back.

These suffix counts decrease as the lower endpoint moves right. Binary search
selects the first profile from an index, since the difference of two consecutive
counts is exactly its block size. Inside that block, choose the actual subsets
of each target color by binomial ranks. Continue with the remaining rows,
starting at the same profile for weak order or the next profile for strict
order. The reverse calculation gives the rank. Combine the ranks for the classes
and the free bits by ordinary mixed radix arithmetic.

There are at most $\prod_i(s_i+1)\le 2^n$ profiles for a class, hence at most
$n$ binary search steps per row. All intermediate counts and products in these
computations have polynomial bit length. For example a power sum uses at most
$2^n$ terms of size at most $2^{nm}$ before the factorization, and the row lists
themselves fit in $n^2$ bits as uncompressed data.

## 5. Giving each histogram an interval

For storage, lay out the raw tree of Section 2 in the interval $[0,H)$. Children
are consecutive in increasing $z$, with widths including their multiplicities.
For a good histogram the unscaled interval has width $W$. Multiply both of its
endpoints by $D/(1-\eta)$ and round both down. The difference is at least
$\lfloor WD/(1-\eta)\rfloor$, enough for every entry in its weak list by
Lemma 5. The total number of allocated indices here, including holes, is

$$
                  C_{\mathrm{good}}=\left\lfloor\frac L{1-\eta}\right\rfloor.
$$

Failed levels will use a separate part of the storage code. For messages, holes
in the middle of the interval are unacceptable. How can we skip every failed
level without counting the good histograms?

### Reserving space for failure

Imagine assigning $m$ named vertices to $s$ possible final colors without any
parity conditions. Give each assignment weight eight for each unused color,
multiplying the weights. The total is

$$
           G(s,m)=\sum_{i=0}^s \binom si 7^i (s-i)^m.
$$

Expand each eight as $1+7$ and first choose the $i$ missing colors charged
seven. This also explains the conventions $0^0=1$ and $G(s,0)=8^s$. Splitting
the colors into groups of sizes $a,b$ gives the identity

$$
        G(a+b,m)=\sum_{z=0}^m\binom mz G(a,z)G(b,m-z).
$$

At any point in the tree each current class corresponds to a set of $s$ possible
final colors. During a split, some classes are one level deeper than others.
Keep every class, including the empty ones. Let $F$ be the product of $G(s,m)$
over these classes, put $B=8^{a_k}$, and allocate at most

$$
                      (Bh-F)_+=\max(0,Bh-F)
$$

units per assignment. This is computable from the current counts alone.

**Lemma 6.** The root can distribute all $(BH-G(q,n))_+$ units to good leaves so
that no leaf receives more than $BW$.

**Proof.** Before multiplying by the accumulated multiplicity, the raw widths
and charges satisfy

$$
           h=\sum_z\binom mz h_z,\qquad
           F=\sum_z\binom mz F_z.
$$

For an infeasible child we can use $h_z=0$ and still compute $F_z$. Taking the
positive part of a sum gives at most the sum of the positive parts. Thus the
child capacities, including the new binomial factors, always suffice. Give
children their capacities in order until the parent is exhausted, shortening the
last interval used if necessary.

At a failed level $j$ there are at least $a_j 2^{k-j}\ge a_k$ missing final
colors already. Each unrestricted continuation pays at least $B$. There are
$2^{(k-j)n}$ unrestricted continuations per assignment, at least the remaining
raw width $h$. Hence $F\ge Bh$ and this node gets no units. A good leaf has
$h=1$, so receives at most $BW$ including multiplicity. $\square$

Now scale both endpoints down by applying the map
$x\mapsto\lfloor xD(1-\eta)/B\rfloor$. The width of each scaled leaf is at most
$\lceil WD(1-\eta)\rceil$. By Lemma 5 its strict list has at least this many
entries. Use the indicated initial segment of that list. The final message count
is

$$
    P=\max\left(1,\left\lfloor L(1-\eta)
                 \left(1-\frac{G(q,n)}{BH}\right)_+\right\rfloor\right).
$$

When $P=1$ the empty graph carries message zero. Otherwise every message selects
a good histogram and a strict rank. Sorting a received graph recovers the same
histogram and rank under every permutation.

For both directions, if the scaling is $x\mapsto\lfloor xu/v\rfloor$ with
positive integers $u,v$, the original slot for a scaled index $y$ can be taken
to be

$$
                     \left\lfloor\frac{(y+1)v-1}{u}\right\rfloor.
$$

Indeed an integer endpoint $x$ maps to at most $y$ exactly when $x$ does not
exceed this slot. Thus a descent takes just one path in the tree. Each level has
at most $q$ classes and each split at most $n+1$ choices. Finding an interval
from a histogram walks the same path using the prescribed counts. There is no
per-histogram header.

### How much did we reserve?

Since $1-i/q\le (1-1/q)^i$, the binomial theorem gives

$$
      G(q,n)\le q^n\left(1+7(1-1/q)^n\right)^q.
$$

For $n\ge5q$ the inner power is at most $1/32$. Indeed $(1+1/(q-1))^q\ge 2$.
Since $(1+7/32)^2<2$, $B\ge2^q$ and $H=q^n/2^K$, we obtain

$$
                        \frac{G(q,n)}{BH}\le 2^{K-q/2}.
$$

This loss and $\eta$ are both exponentially small in $n$, because $n<10q$,
$K=O(\log^2 n)$ and $d\ge2q/15-1$. Also $1/L$ is exponentially small by
$n!\le n^n$. This proves the lower bound on $P$ in Theorem 1.

## 6. Storing the exceptions

Consider the **first** failed level $j$. For example, in a regular graph all
degrees have the same parity. The graph fails at level one and never needs the
five-block construction.

Fix the level-$j$ histogram $(m_i)$. Its multiplicity is $W=n!/\prod_i m_i!$.
Start with vertices ordered by color. Select $j$ pivot vertices whose rows in
$R_j$ form a basis, using the first available independent rows. The last passing
level guarantees such a basis. From the remaining positions take the first
$t=2\lceil\log n\rceil$ vertices as anchors. We have $j+t\le n$ for $n\ge256$.
All these choices of positions can be reproduced from the histogram.

Within each remaining color, sort the leftover vertices by their $t$ bits of
adjacency to the anchors. Let $r_i$ be their counts by color. Store the
following data.

1. Send the edges within the pivots, within the anchors and within the leftover
   set. The last of these includes edges between its different colors.
2. For each leftover color send the multiset of signatures on the anchors. There
   are $\binom{2^t+r_i-1}{r_i}$ possibilities. Adding $0,1,\ldots,r_i-1$ in
   order to a sorted multiset gives an ordinary subset to rank.

This suffices. For each nonpivot vertex, the $j$ missing bits to the pivots are
the unique solution of its row of $AR_j=(b_1,\ldots,b_j)$. All other bits
touching that vertex have just been supplied. The encoder started with a graph
satisfying the equations, so the recovery agrees with it, including at the
pivots.

Compared with sending all $M$ bits explicitly, we omit $j(n-j)$ pivot edges.
Replacing the raw anchor signatures by multisets costs a factor

$$
 \prod_i\frac{\binom{2^t+r_i-1}{r_i}}{2^{tr_i}}
 =\frac{1}{\prod_i r_i!}
       \prod_i\prod_{u=0}^{r_i-1}(1+u/2^t)
 \le\frac{2}{\prod_i r_i!}.
$$

The sum of the fractions is at most $M/2^t<1/2$, so the product bound from Lemma
5 applies. Removing the pivots and anchors changes the product of factorials by
a factor at most $n^{j+t}$. Thus the number of entries fits in $W A_j$ slots,
where we use the integer

$$
            A_j=\left\lfloor
                 \frac{2^{M-jn+j^2+1} n^{j+t}}{n!}
                 \right\rfloor+1 .
$$

Choose the first $a_j$ missing colors and rank this subset of $q_j$ colors. For
each choice allocate one interval per histogram on the remaining alphabet, of
width $W$ before scaling. These widths sum to $(q_j-a_j)^n$, the number of
words. To locate the intervals, split off one color at a time. With $m$
positions left and $b$ further colors after this one, a count $z$ gets
$\binom mz b^{m-z}$ words per preceding assignment. This works even when $b=0$.
Scaling each word by $A_j$ gives a separate region of size

$$
            C_j=\binom{q_j}{a_j}(q_j-a_j)^n A_j .
$$

Extra choices of the missing subset and impossible histograms just leave holes.
The decoder locates the first failed level from the region itself, before
reading any histogram.

The number inside the floor defining $A_j$ is at least one. Indeed $j\le\log n$,
$n!\le n^n$ and $(n-1)/2\ge 2\log n$ for $n\ge256$. So rounding up increases the
estimate by at most a factor two. We get

$$
 \frac{C_j}{L}\le
  2^{j^2+2} n^{j+t}\binom{q_j}{a_j}
       \left(\frac{q_j-a_j}{q_j}\right)^n .
$$

For all sufficiently large $n$ the binomial coefficient is at most
$2^{q_j}\le 2^{n/5}$ and the last power is at most $(2/3)^n<2^{-n/2}$. The other
factors have logarithm $O(\log^2 n)$. Hence

$$
               C=C_{\mathrm{good}}+\sum_{j=1}^k C_j
                  \le L(1+2^{-\Omega(n)}).
$$

The exceptional procedure takes polynomial time, as do all the counts and rank
operations in the regular procedure. Only integer arithmetic is needed. One can
reject invalid indices by checking the intermediate conditions, including rank
and consistency, and reject a received graph outside the message code by
rechecking its sorted representative. These choices do not affect the promised
inputs. Since the $P$ messages occupy different shapes and every shape is
recovered from some index in $[C]$, $P\le U\le C$. This completes the proof of
Theorem 1. $\square$

## 7. When is the bit length exact?

For large $n$, Theorem 1 gives $C/P<2$, so either direction can lose at most one
bit. If the closed interval $[P,C]$ contains no power of two, the two equalities
in Theorem 2 hold. We can bound the number of sizes where this sufficient test
fails.

Fix a large integer $X$ and look at $X\le n\le 2X$. By Theorem 1 choose
$E=\lfloor 2^{cX/2}\rfloor$ so that uniformly on this interval

$$
            \frac{E}{E+1}L<P\le C<\frac{E+1}{E}L.
$$

If $2^b\in[P,C]$, then $b\le M$ and, writing $p=2^{M-b}$,

$$
             \frac{E}{E+1}p<n!<\frac{E+1}{E}p.
$$

Consider two such sizes $a<b'$ in the interval, with $b'\ge a+2$. Let $p$ and
$p'$ be the corresponding powers near their factorials. If $D_0=b'!/a!\le E/4$,
dividing the two inequalities gives

$$
 D_0-1 < D_0\left(\frac{E}{E+1}\right)^2
       < \frac{p'}{p}
       < D_0\left(\frac{E+1}{E}\right)^2 < D_0+1 .
$$

The ratio exceeds one and is a power of two, hence an integer. It has to equal
$D_0$. But at least two consecutive factors in $D_0$ include an odd number
greater than one. This is a contradiction.

Choose $w=\lfloor\log(E/4)/\log(2X)\rfloor$. In any interval of width $w$ in
this range we have $D_0\le(2X)^w\le E/4$. Thus at most two sizes in it can fail
the test, and they must be consecutive. Since $w$ has order $X/\log X$, this
gives $O(\log X)$ possible exceptions in the dyadic interval. We can do better
by using more than two factorials at a time.

### Comparing whole sets of factorials

Here we prove a spacing statement independent of graphs. In this argument $\ln$
denotes the natural logarithm.

**Factorial spacing lemma.** For fixed $\alpha>0$ there are at most
$O_\alpha(\log\log X)$ integers $n\in[X,2X]$ with

$$
                 |\ln(n!)-r\ln 2|\le e^{-\alpha X}
                 \quad\text{for some integer }r.
$$

**Proof.** The two-factorial calculation just given applies with
$E=\lfloor e^{\alpha X/2}\rfloor$. Thus after taking every other integer on our
list, consecutive retained integers differ by at least $c_\alpha X/\log X$ for
some $c_\alpha>0$ and all large $X$. It suffices to bound the retained list.

Partition $[X,2X]$ into a constant number of intervals of length at most
$\delta X$, where we will choose $\delta>0$ small in terms of $\alpha$. Within
one interval write the retained integers as $a_0<\cdots<a_m$. We may assume
$m>0$. Put

$$
 D=a_m-a_0,\qquad d_i=a_i-a_{i-1},\qquad F_i=\frac{a_i!}{a_{i-1}!}.
$$

Each product $F_i$ has a prime factor greater than $X$ that divides none of the
others. Indeed [Dusart, Proposition 6.8](https://arxiv.org/pdf/1002.0442#page=8)
supplies a prime in $(a_{i-1},a_i]$ since the guaranteed gap here is larger than
$a_{i-1}/(25\ln^2 a_{i-1})$. A prime above $X$ has no second multiple in
$(X,2X]$.

For a subset $S$ of these $m$ intervals define $Z_S=\prod_{i\in S}F_i$ and
$l_S=\sum_{i\in S}d_i$. Two different subsets give a quotient $Z_S/Z_T$ that
cannot be a power of two, even allowing negative exponents. Yet for some integer
$r$,

$$
          |\ln(Z_S/Z_T)-r\ln 2|\le 4m e^{-\alpha X}.
$$

Consequently the numerator or denominator of this quotient in lowest terms must
exceed $e^{\alpha X/2}$. Otherwise, write the quotient as $a/b$ and invert it if
necessary so $r\ge0$. The two integers $a$ and $2^r b$ differ by at most
$a(\exp(4m e^{-\alpha X})-1)<1$. They would be equal.

### How much cancels?

For any prime power $q=p^j$, $j\ge1$, let $\Lambda(q)=\ln p$. All sums over $q$
below are over prime powers. Let $v_i(q)$ count the multiples of $q$ in
$(a_{i-1},a_i]$ and $v_S(q)=\sum_{i\in S}v_i(q)$. Both the numerator and
denominator of the reduced quotient have logarithm at most

$$
                \sum_{q\le2X}\Lambda(q)|v_S(q)-v_T(q)|.
$$

The contribution for $q>D$ is at most $\ln\binom{a_m}D\le D\ln(2eX/D)$. Indeed,
the prime-power count in $\ln\binom{a_m}D$ is
$\lfloor a_m/q\rfloor-\lfloor a_0/q\rfloor-\lfloor D/q\rfloor$. It is always
nonnegative. For $q>D$ it counts all multiples in the interval.

For $q\le D$, put $e_i(q)=v_i(q)-d_i/q$. Since $|e_i(q)|\le1$,

$$
        \sum_i e_i(q)^2\le\sum_i(v_i(q)+d_i/q)\le3D/q.
$$

Choose a uniformly random subset $S$. Let $\sigma_i(S)$ equal one on $S$ and
minus one elsewhere. Define

$$
    B(S)=\sum_{q\le D}\Lambda(q)
             \left|\sum_i \sigma_i(S)e_i(q)\right|.
$$

For each $q$, independence makes the expected square of the inner sum
$\sum_i e_i(q)^2$. Hence for an absolute constant $K$,

$$
            \mathbb E B(S)\le
            \sqrt{3D}\sum_{q\le D}\Lambda(q)/\sqrt q\le KD.
$$

For the last inequality, group $q$ into $(2^{j-1},2^j]$. The sum of $\Lambda(q)$
on that interval is at most $\ln\binom{2^j}{2^{j-1}}\le2^j\ln2$ by the same
prime-power count. Dividing by $2^{(j-1)/2}$ gives a geometric sum of order
$\sqrt D$.

At least $2^{m-1}$ subsets have $B(S)\le2KD$. For any two of them, subtracting
the signed sums cancels the common contribution from the full list. Thus

$$
\begin{aligned}
 \sum_{q\le D}\Lambda(q)|v_S(q)-v_T(q)|
    &\le \frac{B(S)+B(T)}2 + |l_S-l_T|\sum_{q\le D}\frac{\Lambda(q)}q\\
    &\le 2KD + 2|l_S-l_T|\ln D .
\end{aligned}
$$

Here $\lfloor D/q\rfloor\ge D/(2q)$ and
$\sum_{q\le D}\Lambda(q)\lfloor D/q\rfloor=\ln(D!)$.

Choose $\delta<1$ small enough that $\delta(2K+\ln(2e/\delta))<\alpha/4$.
Partition $[0,D]$ into bins of width $\alpha X/(8\ln(2X))$. If two of the
retained subsets have lengths in the same bin, both logarithms of the reduced
numerator and denominator are at most

$$
              2KD + D\ln(2eX/D)+\alpha X/4 < \alpha X/2.
$$

The subsets must therefore be identical. We have $2^{m-1}$ subsets and only
$O_\alpha(\log X)$ bins. Taking logarithms and summing over the constant number
of intervals proves the lemma. $\square$

The condition on $n!$ at the start of §7 implies the lemma's hypothesis for some
fixed $\alpha>0$, since $\ln(1+1/E)\le1/E$. Summing the bound over dyadic
intervals proves the $O(\log N\log\log N)$ assertion of Theorem 2. An exception
here means that our sufficient test is inconclusive. It need not be a size at
which either algorithm loses a bit.

### Certifying a finite interval

Here is how to check the numerical part of Theorem 2 using only small integers
compared with the size of a graph. The [calculation](codec/bounds.py) checks a
sufficient inequality throughout the interval, without sampling graphs or
assuming a distribution of the digits of $n!$.

Let $r=\lfloor\log(n!)\rfloor$. For $n\ge3$, $n!$ has an odd factor greater than
one. Thus $2^{M-r-1}<L<2^{M-r}$. Use $V$ for the upper bound on $C/L$ from
Sections 5 and 6, and $Y$ for the lower bound on the unrounded message count
divided by $L$. It suffices to verify

$$
                    V\,2^r<n!,\qquad Y\,2^{r+1}\ge n!.
$$

Then $C<2^{M-r}$ and the message count after rounding is at least $2^{M-r-1}$.
Also $U\ge L>2^{M-r-1}$, proving both optima.

For $1000\le n<2560$ use the explicit expressions

$$
\begin{aligned}
 V&=\frac{1}{1-\eta}
     +\sum_{j=1}^k 2^{j^2+2}n^{j+t}\binom{q_j}{a_j}
             (1-a_j/q_j)^n,\\
 Y&=(1-\eta)
    \left(1-\frac{2^K}{B}(1+7(1-1/q)^n)^q\right).
\end{aligned}
$$

The program rounds the positive cost terms and the loss estimates upward at
scale $2^{80}$, and the lower estimate downward. It checks the two inequalities
with $n!$ computed exactly.

For $n\ge2560$ we have $k\ge9$ and $5q\le n<10q$. Here $\eta<2^{-44}$, since
$M<50q^2$, $d=68$ at $q=512$ and doubling $q$ more than compensates for the
factor four in $q^2$. The fractional loss in Section 5 is at most
$2^{K-q/2}\le 2^{-q/4}$. Also, using $\log n<k+4$ and $t\le2(k+4)$, we have

$$
       \log\left(\sum_{j=1}^k C_j/L\right)
          \le 4k^2+21k+34+q-n/2 \le -q/4.
$$

For the last inequality check $4k^2+21k+34\le5q/4$ at $k=9$ and then double $q$
at each step. Thus we may take $V=1+2^{-42}$ and $Y=1-2^{-42}$. The sweep
maintains lower and upper bounds on the running factorial times a common power
of two. Multiply both endpoints by the next integer, shift so the lower endpoint
lies in $[2^{96},2^{97})$, and round outward. The same two comparisons now use
$2^{96}$ in place of $2^r$, since their success also certifies the leading bit
position. Every size from 1,000 through $10^8$ passes. This finishes Theorem 2.
$\square$

## 8. Reproduction and limits

The [Python implementation](codec/README.md) uses integer arithmetic. These are
the fixed-length results at selected sizes.

| Vertices | Bits to store any graph | Bits carried through any permutation |
| -------: | ----------------------: | -----------------------------------: |
|    1,000 |                 490,971 |                              490,970 |
|    1,024 |                 515,007 |                              515,006 |
|    1,536 |               1,164,831 |                            1,164,830 |
|    2,048 |               2,076,548 |                            2,076,547 |
|    2,689 |               3,587,254 |                            3,587,253 |

From the repository root these commands run the round trips and the separate
integer sweep.

```
python3 -m complexity.clique.codec.check --slow
python3 -m complexity.clique.codec.bounds --end 100000000
```

The [tests](codec/check.py) include empty classes, ties, failures at different
levels, an exhaustive comparison of small profile lists and round trips at up to
2,689 vertices. The integer sweep verifies lengths. It does not run the encoder
on graphs of $10^8$ vertices.

The [Lean project](../knowing/lean/README.md) checks the
[alternating system](../knowing/lean/Knowing/AlternatingColor.lean),
[completion counts with prescribed edges](../knowing/lean/Knowing/CellCount.lean),
[profile estimates](../knowing/lean/Knowing/ProfileChoice.lean),
[charge split](../knowing/lean/Knowing/PaletteCharge.lean),
[exponential loss bound](../knowing/lean/Knowing/PaletteBound.lean),
[allocation invariant](../knowing/lean/Knowing/PaletteSplit.lean),
[interval rounding](../knowing/lean/Knowing/IntegerWindow.lean) and
[the initial two-factorial spacing](../knowing/lean/Knowing/FactorialGap.lean).
For the sharper count it checks the
[signed second moment](../knowing/lean/Knowing/FactorMasks.lean),
[prime-power cancellation inequality](../knowing/lean/Knowing/FactorHeight.lean)
and [subset bound](../knowing/lean/Knowing/FactorSeparation.lean), given the
prime factors and height estimates used by the finite argument. The algorithm as
a whole, its polynomial running time and the final asymptotic deductions are
paper proofs. The Python implementation and finite sweep are outside the Lean
verification.

Two questions remain. Can the possible one-bit exceptions be eliminated? Can one
achieve these worst-case lengths with the running time of Naor's code? The
polynomial cost of indexing the sorted profiles leaves considerable room for
improvement.
