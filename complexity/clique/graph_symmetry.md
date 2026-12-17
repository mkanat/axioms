# The First Symmetry Correction in Graph Codes

_Written by GPT-6 under the direction of Max Kanat-Alexander._

_December 17, 2026_

## Abstract

A graph with $n$ vertices has $M=\binom n2$ possible edges. Dividing the $2^M$
labeled graphs by $n!$ gives a lower bound $L$ on the number $U$ of graph
shapes. Symmetries make the true count larger. Can an efficient code use the
extra space?

For every $n\ge400$ we can send more than $L+0.999(U-L)$ distinct messages
through a graph whose vertices can be arbitrarily renamed. For storage we give a
code for **every** graph. The number of messages and the size of the storage
range both have the expansion

$$
                  L\left(1+M2^{-(n-2)}+O(2^{-n})\right).
$$

All four algorithms are deterministic, polynomial-time and exact. They count
completions fixed by small permutations while the graph is being specified. A
separate code for graphs with a common degree parity uses a minimum-degree
vertex and a fourth moment that can be evaluated by testing at most four rows at
a time.

## 1. What a symmetry is worth

Graphs here are simple and undirected. A shape is an isomorphism class. Both
parties know $n$. Put $[a]=\{0,\ldots,a-1\}$ and

$$
                M=\binom n2,\qquad L=2^M/n!,\qquad
                U=\#\{\text{shapes on }n\text{ vertices}\}.
$$

A shape with two interchangeable vertices has at most $n!/2$ labelings. Counting
its labelings and dividing by $n!$ gives at most half a unit of space. We would
like to use the whole unit.

**Theorem 1.** There are polynomial-time computable integers $P,C$ with the
following guarantees.

- **Transmission.** Encode any $i\in[P]$ as an $n$-vertex graph. Decode $i$
  after any permutation of the vertices.
- **Storage.** Encode any $n$-vertex graph in $[C]$. From that integer recover a
  graph isomorphic to the input.

The algorithms run in deterministic polynomial time in the worst case. We have
$P\le U\le C$ and

$$
  \max\{U-P,\ C-U\}=O(L2^{-n}).                                     \qquad(1)
$$

In particular each of $P,U,C$ equals $L(1+M2^{-(n-2)}+O(2^{-n}))$. For every
$n\ge400$,

$$
                       \frac{U-P}{U-L}<\frac1{1000}.                          \qquad(2)
$$

The denominator in (2) is just the **extra** space due to symmetry. At 400
vertices, the extra space amounts to at least 319,200 units of $L2^{-400}$
shapes each. Our general bounds leave at most 276 of these units unused.

Counting shapes by the action of permutations is classical. See
[Cameron's survey](https://vlsicad.eecs.umich.edu/BK/SAUCY/papers/Cameron2001.pdf#page=5)
for the relation between asymptotic graph counts and automorphisms. We include a
proof with explicit constants. Our contribution concerns how to use the count
for both directions of coding.
[Naor's linear-time storage algorithm](https://www.wisdom.weizmann.ac.il/~naor/PAPERS/suc_graph.pdf#page=1)
uses $M-n\log_2 n+O(n)$ bits. Our previous
[adaptive graph codes](adaptive_graphs.md) have relative error
$O(n^2 2^{-n/2})$. That bound is larger than the correction we seek here.

The distinction matters most when counting indices. A gain in the number of
messages buys a whole bit only upon crossing a power of two. The
[finite interval of optimal lengths](adaptive_graphs.md#1-the-two-limits) and
the [bound on exceptional vertex counts](unlabeled_graphs.md) remain useful. We
leave optimal whole-bit lengths at every size open.

## 2. The first correction to the count

For a vertex permutation $\sigma$ let $f(\sigma)$ count the named graphs it
fixes. A graph fixed by $\sigma$ has one independent bit per orbit of unordered
pairs. Burnside's lemma gives $n!U=\sum_\sigma f(\sigma)$. The identity
contributes $2^M$. For a swap of $a,b$, the edge between them is free and the
two edges from each third vertex to $a,b$ must agree. The swap contributes
$2^{M-(n-2)}$. There are $M$ choices of the swap.

**Lemma 2.** For $n\ge8$, let $b=\lfloor(n-2)/4\rfloor$. If $n^2\le 2^b$, then

$$
  0\le U/L-1-M2^{-(n-2)}\le n^{11}2^{-5b}.                      \qquad(3)
$$

**Proof.** Suppose $\sigma$ moves $a$ vertices. Each moved vertex meets at least
$n-2$ changed unordered pairs, since only its pair with its image can stay
fixed. Each fixed vertex meets $a$ changed pairs. Double-counting shows there
are at least $a(n-2+n-a)/2$ changed pairs. They lie in orbits of size at least
two, so the number of bits saved relative to $M$ is at least $a(n-2+n-a)/4$.

For $a=3,4$ this saves at least $5b$ bits. For $a\ge5$ it saves at least $ab$
bits. Listing the moved vertices and their images gives at most $n^{2a}$
permutations. For each $a\ge3$ their total contribution divided by $2^M$ is at
most $n^{10}2^{-5b}$, using $n^2/2^b\le1$ for $a>5$. Summing over at most $n$
values proves (3). $\square$

For $n\ge400$ the hypotheses hold and $n^{11}2^{n-5b}\le 128 n^{11}2^{-n/4}<5$.
Thus

$$
    4M\ \le\ 2^n(U/L-1)\ <\ 4M+5.                               \qquad(4)
$$

For example the upper estimate follows at 400 by integer comparison and persists
since $(401/400)^{44}<2$. The same comparison with exponent eight gives
$n^2\le2^{(n-5)/4}\le2^b$.

## 3. Counting while building a graph

Take $k=\lfloor 2n/5\rfloor$ and $n\ge7$. At smaller sizes store the adjacency
bits and send just one message. All linear algebra is over $\mathbb F_2$. A
probe $r$ asks for the answer $Ar$, with $A$ the adjacency matrix. In particular
probing the all-ones column reports degree parity.

Follow the
[adaptive rule](adaptive_graphs.md#3-storage-with-a-choice-of-probes). Start
with all ones. After $j$ probes write $R_j$ for their matrix, $T_j$ for the
answer matrix and $y_j$ for its last column. Each row of $T_j$ is a label, read
with the earliest bit least significant. Use $y_j$ as the next probe if
independent of the probes so far. Otherwise take the indicator of the first
label class in numerical order that raises the rank. Stop if no such indicator
exists or $j=k$.

The rule commutes with every renaming. At a stop with $j<k$ there are exactly
$j$ classes. Indeed, $j$ independent probes were constant on the old classes, so
there were at least $j$ before the last answer. The final class indicators are
independent and lie in the span of those probes. Consequently the last answer
split no class.

### Linear completions

For independent columns $R$ the system $AR=T$ has an alternating solution $A$
precisely when $R^\top T$ is alternating, meaning symmetric with zero diagonal.
In fact choose independent rows as pivots. Fix the edges on nonpivots
arbitrarily. The equations off the pivots determine all crossing entries. After
subtraction the pivot block must solve $BR_0=T_0$ with $R_0$ invertible. The
remaining Gram condition says $R_0^\top T_0$ is alternating, exactly the
condition that $B=T_0 R_0^{-1}$ be alternating. For dependent $R$ one first
needs $Tc=0$ whenever $Rc=0$, then restricts to a column basis.

Write

$$
   F_j=2^{\binom{n-j}2},\qquad H(n,j)=2^{nj-\binom{j+1}2},
   \qquad F_jH(n,j)=2^M.
$$

Each feasible $j$-column table has $F_j$ completions. Given the past and the new
probe $r_j$, the next answer $x$ is constrained by

$$
        R_j^\top x=(r_j^\top y_1,\ldots,r_j^\top y_{j-1},0)^\top. \qquad(5)
$$

Each of the $2^{n-j}$ answers has $F_j$ completions. The product of these answer
counts through step $j$ is $H(n,j)$ before accounting for early stops.

### Partial columns

Process one old class at a time in increasing label order. In a class of size
$m$ choose the number $u=0,\ldots,m$ of ones in $x$. Within a representative
table mark any $u$ positions. Multiply the running number $W$ of named versions
by $\binom mu$. It starts at one and at a completed table is $n!/\prod_c m_c!$,
with $m_c$ the final multiplicities.

For one representative of any partial table let $B$ be the number of pairs
$(A,\sigma)$ where $A$ satisfies every bit prescribed so far and $\sigma$ fixes
$A$ and moves at most four vertices. This takes only

$$
                    G=1+M+2\binom n3+9\binom n4
$$

binary linear systems. For each permutation, identify variables in the same edge
orbit and impose the prescribed answer equations.

A different representative permutes vertices and conjugates $\sigma$. This
bijection preserves support size. Hence $WB$ is additive at every split. It also
stays unchanged when the next probe is chosen. At the root the five cycle types
yield

$$
\begin{aligned}
 B_0={}&2^M+M2^{M-n+2}+2\binom n3 2^{M-2n+4}\\
      &+3\binom n4 2^{M-2n+6}+6\binom n4 2^{M-3n+8}.
\end{aligned}                                                    \qquad(6)
$$

For a three-cycle, two disjoint swaps and a four-cycle the edges inside the
moved set save two, two and four bits respectively. The edges to each outside
vertex save two, two and three bits respectively.

## 4. An exact interval for a nearly distinguished graph

Write $d$ for the number of vertices in classes of size at least two. For
example, two disjoint pairs give $d=4$. At a full $k$-column table with $d\le4$
sort the vertices by label. Every isomorphism between completions in this order
permutes within label classes. Conversely, permuting within classes preserves
the answers and the adaptive choices. Let $K$ be this group. It has order
$\prod_c m_c!$ and each of its permutations moves at most four vertices.

Burnside's lemma, now applied just to these completions, gives

$$
         \#\{\text{shapes at this table}\}
             =\frac{B}{|K|}=\frac{WB}{n!}.                       \qquad(7)
$$

Crucially, the sum $B$ at every ancestor used the same support cutoff. There is
no need to track which subgroup a path will finish with.

**Example.** With a single tied pair let $f$ of the $F_k$ completions be fixed
by swapping that pair. There are $f$ singleton orbits and $(F_k-f)/2$
two-element orbits. Their sum is $(F_k+f)/2$. Ignoring symmetry would have
missed $f/2$ units.

### Ranking the orbits

Order the singleton vertices by label. Within each tied class sort the rows of
adjacencies to these singletons lexicographically. For each adjacent pair of
rows specify the first differing position or equality. A difference requires the
earlier bits to agree and the designated bits to be zero then one. All these
constraints are linear. There are at most three comparisons.

Rows still equal within a class can permute among themselves. Among the at most
$2^6$ internal graphs on the tied vertices keep the least bit string in each
orbit of these permutations. Fix those internal bits. For each resulting case,
elimination counts the solutions and identifies the free bits for ranking and
unranking. Order the cases by their comparison outcomes and internal bit
strings.

These cases are disjoint. The sorted external rows are unique, and after sorting
the only choice of representative concerns the internal graph. This gives one
representative per orbit in (7), in polynomial time. The encoder can keep a
permutation witnessing the order in which the decoder will recover vertices.
That permutation is never transmitted.

When at least $k$ classes are already present and $d\le4$, the same procedure
can finish immediately. No further stop before $k$ is possible and $d$ cannot
increase. This shortcut preserves (7).

### Integer positions

Use half-open intervals. Assign consecutive child intervals in split order. For
storage use width $WB$, leaving unused every path excluded from (7). An orbit at
offset $a$ has width $n!$. Send $\lfloor a/n!\rfloor$. Given $i$, descend at
$(i+1)n!-1$. This point is in the correct interval, even if $a$ was not a
multiple of $n!$. The whole tree needs at most $\lfloor B_0/n!\rfloor$ indices.
Sections 7–9 add separate storage for the excluded graphs.

For messages we need to ensure that every point we might send reaches a usable
orbit. We subtract reserves for the two reasons to exclude a path. The resulting
width at a node may be negative. Replace it with zero. We prove that the sum of
child widths is at least the parent width, so that only an initial segment of
the children need be used. Place the children consecutively starting at the
parent's left endpoint, and allow only points still inside all their ancestor
intervals.

For a positive root width $D$ use the points $0,n!,2n!,\ldots$ strictly below
$D$. At a terminal table starting at $a$ use orbit $\lfloor(i n!-a)/n!\rfloor$
for message $i$. To invert, add the orbit number to $\lceil a/n!\rceil$. There
is at most one multiple of $n!$ in each half-open orbit interval. Cutting off a
suffix cannot create a collision. If $D\le0$ send a single trivial message.

## 5. How much space to leave for excluded paths

We compute each reserve for one named representative and multiply by $W$. The
sums over representatives are invariant under a change of names.

### Stops before the limit

Suppose the path stops after $j<k$ answers. The trivial bound is $B\le GF_j$. At
$j=1,2$ we need a sharper bound because these stops can occur too often.

**Lemma 3.** At such a stop,

$$
                   B/F_j\le 2^j+G2^{-n+j+5}.                    \qquad(8)
$$

**Proof.** Put $R=R_j$. For a permutation fixing a completion, each moved vertex
$v$ and its image $w$ have the same label. Set $e=e_v+e_w$ using the coordinate
vectors. If all these differences are in the span of $R$, they are constant on
each class. Hence each moved class has size two. There are at most $2^j$
products of such swaps.

Otherwise fix one difference $e$ outside the span. For a uniform completion,
$Ae$ is uniform on $2^{n-j-1}$ possible vectors by (5) applied to the
independent probe $e$. If the permutation fixes the graph, every fixed vertex
sees $v,w$ alike. Thus $Ae$ is supported on the at most four moved vertices. At
most 16 vectors qualify. Sum over the permutations. $\square$

Use $w_j=G$ for $j\ge3$. For $j=1,2$ use the smaller of $G$ and the ceiling of
(8). At any partial column $i\le j$, reserve $w_jF_j$ times the number of
**unrestricted** ways to finish the answer bits through column $j$ with at most
$j$ different final labels. Ignore both (5) and any earlier stops in this count.
Sum over $i\le j<k$.

Here is a polynomial way to compute that count. Each current group has $m$
vertices and $q$ possible suffixes per vertex. The suffix has $j-i$ bits on
already split groups and $j-i+1$ on untouched classes. Distinct groups have
disjoint final label sets. To use $h$ suffixes in one group there are

$$
                         (q)_h S(m,h)
$$

ways, using the falling factorial and a Stirling number of the second kind.
Partition the vertices into $h$ nonempty parts and inject these parts into the
suffixes. Multiply the generating polynomials in $h$, truncating at $j$, and sum
their coefficients.

The count is additive at each split because every raw word makes one choice.
When continuing to another probe the expired term is zero, since there are then
more classes than probes. At a stop the reserve covers $B$ by (8) or the trivial
bound. At the root, writing $D_0$ for the total stop reserve per named graph, we
have

$$
 D_0\le\sum_{j=1}^{k-1}
     w_j\,2^{\binom{j+1}2}\binom{2^j}j (j/2^j)^n.                \qquad(9)
$$

This follows by choosing $j$ allowed labels and assigning one to each vertex,
and using $F_j/2^M=1/H(n,j)$.

### Large ties

If $d\ge5$, either three disjoint pairs are tied or a triple and a disjoint pair
are tied. Indeed, a class of size at least five supplies the latter, as does a
class of size three or four with any other tied class. Otherwise all the ties
are pairs. Consider the

$$
                         N=10\binom n5+15\binom n6
$$

patterns of these two kinds on named vertices. Each pattern requires three
independent row equalities. In a triple compare a fixed member to the other two.
Let $E$ be the span of the three pair differences, independent of this choice of
member.

At the start of step $j$, for a pattern still tied, write $t$ for the rank of
$E$ modulo the span of $R_j$. Its probability of surviving the next answer is at
most $2^{-t}$, since the new equalities are $E^\top x=0$ in any basis of $E$,
imposed on (5). The rank may drop by at most one at the next probe. For a drop
to occur we must have

$$
                        x\in\operatorname{span}(R_j)+E.           \qquad(10)
$$

Indeed an independent $x$ is itself the next probe, and a dependent $x$ already
satisfies (10). This is the point at which the order of preference in the
adaptive rule matters. There are at most $2^{j+t}$ candidates in (10), out of
$2^{n-j}$ feasible answers.

Define for $1\le j\le k+1$ and $0\le t\le3$

$$
 V_j(t)=2^{-t(k+1-j)}
      \prod_{i=j}^{k-1}(1+2^{k+i+6-n}).                          \qquad(11)
$$

We have $V_{k+1}(t)=1$, $V_k(t)=2^{-t}$ and, for $j<k$,

$$
 V_j(t)\ \ge\ 2^{-t}V_{j+1}(t)
       +2^{2j+t-n}V_{j+1}(\max(0,t-1)).                          \qquad(12)
$$

The ratio of the second term on the right to the first is at most
$2^{2j+2t-n}2^{k-j}\le2^{k+j+6-n}$.

At a partial split of column $j$ let $u$ count the feasible answers to (5)
extending it and keeping this pattern tied. Let $v$ count the subset also
satisfying (10), taking $v=0$ when $j=k$. Both are linear counts. For this
pattern reserve

$$
         GF_j\big(uV_{j+1}(t)+vV_{j+1}(\max(0,t-1))\big).         \qquad(13)
$$

Sum over the patterns tied before the column. A pattern broken during the column
contributes zero. Under a renaming the patterns permute, so the sum obeys the
same binomial split rule as $B$.

At the start of a column (12) bounds (13) by $GF_{j-1}V_j(t)$ per pattern, using
$F_{j-1}=2^{n-j}F_j$. Upon finishing the column each surviving pattern has
enough reserve to start the next one, even if its rank drops. Indeed $u=1$ then,
and $v=1$ whenever the rank actually drops. At the last column a surviving
pattern pays $GF_k$, enough to cover the whole table. At a terminal table of §4
no pattern is left.

Initially $t=3$ since a pattern uses at most six vertices and the first probe is
all ones. We may therefore take the root width

$$
                   D=B_0-2^M\big(D_0+NGV_1(3)\big),             \qquad(14)
$$

using the exact count for $D_0$ preceding (9). The raw available widths add
exactly within columns and can only increase in total at probe changes. A
discarded table has nonpositive available width. Taking positive parts gives the
child inequality used in §4. Thus $P=\max(1,\lceil D/n!\rceil)$ is attainable.

## 6. The message guarantee at every size from 400 onward

All logs below are binary. For $n\ge400$, $G\le n^4/2$, $N\le n^6/40$ and
$w_1\le3,\ w_2\le5$. In $2^nD_0$ the first two terms of (9) contribute at most
$12+240=252$. The remaining terms contribute less than one. Here are the
details.

After extracting $G$, the term at $j$ is at most

$$
                  2^{(3j^2+j)/2+n(1+\log j-j)}.
$$

For $j=3,4$ this is at most $2^{15-2n/5}$ and $2^{26-n}$ respectively. For
$5\le j\le n/10$ use $1+\log j\le 2j/3$. For $n/10<j<k$ use $1+\log j\le j/5$,
valid for $j\ge40$. Both ranges give at most $2^{-jn/6}$. Even
$n^5 2^{15-2n/5}<1$ throughout the range, by checking 400 and comparing
successive terms.

The product in (11) is at most $\exp(2^{2k+6-n})<2$. Therefore

$$
            2^n NGV_1(3)\le \tfrac15 n^{10} 2^{-n/5}<18.
$$

Here $3k\ge 6n/5-3$, and $n^{10}2^{-n/5}<87$ at 400 and decreases since
$(401/400)^{50}<2$. Combining (6), (14) and (4) gives

$$
  2^n(P/L-1)\ge 4M-271,\qquad
  \frac{U-P}{U-L}\le \frac{276}{4M}<\frac1{1000}.               \qquad(15)
$$

This proves (2) and the message part of (1).

## 7. Storing graphs of a common degree parity

At an immediate stop every degree has the same parity $\epsilon$. Assume
$n\epsilon$ is even. The number of named graphs with that parity is
$2^{\binom{n-1}2}$. Delete any vertex. Edges back to that vertex are forced by
the degree parities in the remaining graph, and the last parity follows from the
even sum of degrees.

**Lemma 4.** For either feasible parity there is a deterministic polynomial-time
storage code using

$$
                       O\left(2^{\binom{n-1}2}/n!\right)
$$

indices, with an ordering witness for the encoder.

Deleting an arbitrary vertex and using the previous graph code saves only the
factor $(n-1)!$. We need the remaining factor $n$ here. Choose a vertex of
**minimum degree** as the deleted root. We will give weight one to all such
rooted graphs while keeping the average weight $O(1/n)$.

### A fourth moment

Let $m=n-1$ and let $H$ be the induced graph on the remaining vertices. For $i$
among them set

$$
 a_i=\epsilon\mathbin{\oplus}(\deg_H(i)\bmod 2),\qquad
 d=\sum_i a_i,\qquad s=m-d.
$$

Here $a$ is the deleted neighborhood and $d$ the root degree. Let $X$ count the
**nonneighbors** of the root whose degrees are strictly below $d$. A
minimum-degree root has $X=0$. Testing just the nonneighbors keeps the
conditional counts smaller.

Let $Z$ have the distribution of the number of ones in $m$ uniform bits
conditioned on parity $\epsilon$. Write $p_d=\Pr(Z<d)$ and $\mu=s p_d$. Give $H$
the weight

$$
    w(H)=
    \begin{cases}
        1 & \mu<1,\\
        (X-\mu)^4/\mu^4 & \mu\ge1 .
    \end{cases}                                                  \qquad(16)
$$

**Claim.** For a uniform named $H$, $\mathbb E w(H)=O(1/m)$.

**Proof.** Its degree-parity vector is uniform over even vectors, by the same
deletion argument. Thus $a$ is uniform over vectors of parity $\epsilon$ and $d$
has distribution $Z$. Given $a$, the graph $H$ is uniform subject to its
specified parities.

We may restrict to $m/4\le d\le3m/4$. The rest has probability $e^{-\Omega(m)}$
by the binomial tail bound, and $w\le (m+1)^4$. Fix $a$ in the indicated range
and suppose $\mu\ge1$, so $p_d\ge1/m$.

Choose $r\le4$ distinct nonneighbors of the root and fix all edges among them.
The edges from each selected row to the $m-r$ outside vertices are uniform with
the required row parity, independently over the selected rows. Indeed, after
these choices the outside graph has a prescribed degree-parity vector of even
sum, hence a constant number of completions.

For each selected vertex its full degree now has law $Z$ conditioned on at most
four specified bits, including the missing edge to the root. Uniformly in these
bits the probability of being below $d$ is

$$
            p_d(1+O(\eta)),\qquad \eta=\sqrt{(\log m)/m}.         \qquad(17)
$$

To see the relative estimate, given $Z=l$ the probability of a specified pattern
of $h$ ones in $r$ fixed positions is $(l)_h(m-l)_{r-h}/(m)_r$. For
$|l-m/2|\le A\sqrt{m\log m}$ this is $2^{-r}(1+O(\eta))$. Before fixing $l$ the
pattern probability is exactly $2^{-r}$ for $r<m$. Take $A$ large enough that
the omitted tail has probability $O(m^{-4})$. This is negligible relative to
$p_d$.

Write $X-\mu$ as the sum of the $s$ indicators centered at $p_d$. In each term
of its fourth power condition on the internal edges of the distinct rows
appearing there. By (17) a row occurring once contributes $O(p_d\eta)$ in
absolute conditional mean. A row occurring two to four times contributes
$O(p_d)$ in absolute moment. Conditional independence and grouping by the number
of distinct rows give

$$
   \mathbb E[(X-\mu)^4\mid a]
       = O(\mu+\mu^2+\mu^3\eta^2+\mu^4\eta^4).
$$

Dividing by $\mu^4$ gives $O(\mu^{-2}+\eta^4)$ since
$\eta^2/\mu\le(\eta^4+\mu^{-2})/2$.

Finally $\Pr(p_d\le u)\le C_0 u+e^{-\Omega(m)}$ for an absolute constant $C_0$.
Take the largest allowed parity value $d_*$ with $p_{d_*}\le u$. Below $m/4$ use
the binomial tail. Otherwise the ratio of the mass at $d_*$ to that at $d_*-2$
is bounded by an absolute constant, by the ratio of the two binomial
coefficients. Adding the last mass to $p_{d_*}$ gives the bound.

Since $s\ge m/4$, the region $p_d\le4/m$ costs $O(1/m)$ in expectation,
including $\mu<1$. On $2^i/m<p_d\le2^{i+1}/m$ for $i\ge2$, the $\mu^{-2}$
contribution is $O(2^{-i}/m)$ plus an exponentially small term. Sum the
geometric series and use $\eta^4=O(1/m)$. $\square$

### Turning weight into indices

Apply the [walk code](hundred_vertices.md) to $H$, with
$\ell=8\lceil\log m\rceil$ for large $m$. For the finitely many other sizes we
may shorten the walk or use direct storage. This walk uses
$\mathbf1,A_H\mathbf1,\ldots$ as probes, stopping at the first dependent next
probe. Use the old code separately for early stops and for repeated labels at
step $\ell$.

In units of $2^{\binom m2}/m!$, the early stops cost $2^{-m+O(\log^2 m)}$ by the
[dependent-column bound](hundred_vertices.md#dependent-columns) with
$2\lceil\log m\rceil$ anchors. In the
[histogram estimate](hundred_vertices.md#histograms) the sum over repeated
labels costs $O(m^2 2^{-\ell})$. Equivalently one removes the entire no-repeat
block before summing. Both costs are $O(1/m)$.

For the remaining graphs use the same partial-column splits as in §3. Give a
representative width

$$
                  \frac{W}{m!}\sum_{H\text{ compatible}} w(H).   \qquad(18)
$$

At the first split the neighborhood size $d$ fixes the multiplicity $\binom md$
and thereafter $a$ is known for each representative. The widths add since (16)
respects the renaming of the remaining vertices. Discard stops and repeated
labels from this tree, leaving their intervals unused. Once the labels are
distinct, $W=m!$. In that unique order keep splitting by individual free edges,
using (18) until only one graph remains. For a minimum-degree deletion the last
width is exactly one.

Use intervals open on the left and closed on the right for this rational
calculation. Send $\lfloor a_0\rfloor$ for a leaf $(a_0,a_0+1]$. Recover it by
descending at the transmitted integer plus one. The floor of the total width
suffices. By the claim that width is $O(2^{\binom m2}/(m!\,m))$. The order
witness puts the deleted vertex last. It remains to show that (18) can be
computed in polynomial time.

## 8. Computing a weighted width exactly

**Lemma 5.** The sum in (18) is computable in polynomial time, including during
the individual edge splits.

**Proof.** After the first column the root degree $d$ is known. If $x_0$ low
nonneighbors have already been determined and $X'$ counts those on the remaining
vertices, write $f(X)=w(H)$ as in (16). The identity

$$
         f(x_0+X')=\sum_{i=0}^4 \Delta^i f(x_0)\binom{X'}i
$$

uses the forward difference $\Delta f(x)=f(x+1)-f(x)$. We need a joint degree
count for each choice of at most four remaining nonneighbors. Indeed
$\binom{X'}i$ counts sets of $i$ vertices passing their tests. Known incident
edges shift the degree thresholds.

At the first split there is a shorter calculation for a fixed neighborhood.
Choose $i$ tested nonneighbors and set their internal edges in all possible
ways. For each tested vertex of internal degree $\delta$ take the factor

$$
       \sum_{\substack{l+\delta<d\\l+\delta\equiv\epsilon\bmod 2}}
                            \binom{m-i}l .
$$

The outside graph contributes $2^{\binom{m-i-1}2}$ choices when $m>i$, and one
when $m=i$. This follows from the prescribed parity count in §7. Sum over the
internal edges, weight by the finite differences and multiply by $\binom md$ to
get the contribution before division by $m!$.

### The linear system with degree tests

On the active vertices write the current system as

$$
                      AR=T+x e_j^\top,                           \qquad(19)
$$

where $R$ has $j=O(\log m)$ columns. The vector $x$ can vary on the open entries
in the last answer, set to zero in $T$. A completion has a unique $x$. For
$t\le4$ marked vertices we want an upper bound on each marked degree as an
additional constraint.

One variable per edge gives a linear map into the space of answer matrices.
First eliminate all edge variables between unmarked vertices. Let $Q$ be their
image space. Work modulo $Q$, keeping the projected target minus the partial sum
of the other columns. Each successful assignment to those other variables has
$2^\nu$ completions, where $\nu$ is the nullity of the eliminated map.

Process the remaining variables in blocks.

1. Take the internal edges and open bits of the marked vertices.
2. For each unmarked vertex take its edges to the marked vertices and its open
   bit, if any.

Keep a table of counts by projected remainder and the $t$ partial degrees. For
each bit try zero and one. Drop entries that exceed a degree cap or whose
remainder is outside the span of the suffix columns, checked by elimination.
Thus every retained prefix extends to a solution of the linear equations,
regardless of whether it will meet the degree caps.

### Why the table stays polynomial

At a block boundary there are at most $2^{(t+1)j}$ retained projected
remainders. To see this, record the contribution of the processed variables to
the $t$ marked rows of (19) and the $j$ bits of $R^\top x$ from the processed
open bits. Two extendible prefixes agreeing on this record give the same
remainder.

Indeed the difference of their contributions has zero marked rows. Its Gram
matrix after multiplication by $R^\top$ is alternating. The edge contributions
have this property separately and the open bits cancel in the Gram matrix. Write
$D$ for the difference restricted to unmarked rows and $R_*$ for $R$ restricted
to those vertices. Then $R_*^\top D$ is alternating. For every $c$ with
$R_*c=0$, also $Dc=0$. On yet unprocessed rows the difference is zero. On
processed unmarked rows the difference can be canceled by edges among unmarked
vertices alone, since both prefixes extend and later blocks make no contribution
on these rows. Hence each such row annihilates $c$.

The dependent-column version of §3 now gives an alternating $B$ with $BR_*=D$.
So the difference lies in $Q$, as claimed. Within a block there are at most ten
binary choices of variables to expose, so the extra factor is bounded by
$2^{10}$. Each degree counter has at most $m+1$ states.

### After the labels are distinct

Reserve $j=\ell$ pivot vertices. Query a nonpivot vertex by its unit vector,
adding one more column to (19). Split on its edges to the other remaining
nonpivots. Once they are fixed, solve for its edges to pivots, remove the vertex
and subtract its contributions from the remaining answers. Update the partial
degrees and the known count $x_0$. Repeat. Keeping the pivots guarantees that
the old probes remain independent. This uses at most $\ell+1$ columns at once.
The final pivot block is forced. This proves Lemma 5 and completes the proof of
Lemma 4. $\square$

## 9. The other storage intervals

### A stop at two classes

The first answer splits the vertices by degree parity. At a stop after two
probes, the second answer is constant on each part. That probe is the indicator
of the odd-degree part. Consequently each induced graph has a common degree
parity, and in the crossing matrix the row parities are constant and the column
parities are constant.

Write $a\ge b\ge1$ for the two sizes. On equality take the even-degree part
first. There are at most eight choices of the whole-graph parity on the first
part and the two internal parities. These determine the two crossing parities.
Omit inconsistent choices.

1. Store the induced graph on the $a$ vertices by Lemma 4. Use its recovered
   vertex order for the rows of the crossing matrix.
2. Take the first $a-1$ bits of each column. Store the $b$ resulting strings as
   a **multiset of prescribed XOR**. The XOR gives the required row parities.
   The missing bit of each column follows from its parity. The last row parity
   follows from consistency.
3. Order the $b$ vertices by these strings, breaking ties arbitrarily. In this
   order store the second induced graph in $\binom{b-1}2$ bits, filling in the
   last vertex by parity.

This works even if columns coincide. We keep the induced graph on the second
part in precisely the order used for those columns.

**Lemma 6.** For $q=2^r\ge2$, the number of multisets of $b$ binary $r$-strings
having XOR $x$ is

$$
 \frac1q\left(\binom{q+b-1}b+
   (q\,\mathbf1_{x=0}-1)\,\mathbf1_{2\mid b}
                  \binom{q/2+b/2-1}{b/2}\right),                \qquad(20)
$$

where the last term is used only for even $b$. They admit polynomial-time
ranking and unranking in $r+b$.

**Proof.** For a character $\chi$ of the binary vector space, the generating
function of the character of a multiset sum is $\prod_y(1-z\chi(y))^{-1}$. The
trivial character gives $(1-z)^{-q}$. Every nontrivial character gives
$(1-z^2)^{-q/2}$ because half its signs are negative. Character orthogonality
gives (20).

For ranking, split the strings one bit at a time from the most significant end,
choosing how many in each prefix group get a one. Suppose $r'$ bits will remain
after the current bit. Processed groups have $r'$ free bits and untouched groups
have $r'+1$. Adjust the required current XOR bit by the contributions already
fixed. For each character multiply the coefficient for each group size. In
processed groups use the restriction to the low $r'$ bits. In untouched groups
use the whole character. The two tests of triviality give at most four
combinations, according as the low character is trivial or nontrivial and the
current bit character is positive or negative at one. Sum with the sign of the
target as in (20). This counts the suffixes exactly at each split. Zero free
bits allow just the all-zero suffix. Only occupied prefixes need to be visited.
$\square$

For $r=a-1$ the result is $O(q^{b-1}/b!)$, uniformly for $b\le a$. For even
$b\ge2$ the ratio of the second binomial coefficient in (20) to the first is

$$
              \prod_{i=0}^{b/2-1}\frac{2i+1}{q+2i+1}\le 1/(q+1).
$$

The first binomial is bounded by $q^b\exp(b^2/(2q))/b!$, and $b^2/q$ is bounded.
Handle $a=b=1$ directly. For each parameter choice the total storage range is
therefore at most a constant times

$$
        \frac{2^{\binom{a-1}2+(a-1)(b-1)+\binom{b-1}2}}{a!b!}
                   =\frac{2^{M-2n+3}}{a!b!}.
$$

Sum over the sizes using $\sum_{b=0}^n\binom nb=2^n$. The total cost is
$O(L2^{-n})$, as it was at one class.

### Later stops

For $3\le j<k$ use the previous
[early-stop layout](adaptive_graphs.md#early-stops). Record the set of $j$ old
labels and the last bit on each. Choose one pivot of each class. Store the
induced graph on the $n-j$ remaining vertices by the earlier
[walk code](hundred_vertices.md#8-the-cost-as-the-number-of-vertices-grows) of
width $S(n-j)$, with one third as many probes as vertices, rounded down. Use
$2\lceil\log(n-j)\rceil$ anchors, capped at the size of the graph. The code
reports its recovery order to the encoder. Send the class of each restored
vertex in that order. The table and the free edges now recover all pivot
incidences by §3.

The range for this stop is

$$
                  \binom{2^{j-1}}j 2^j j^{n-j} S(n-j).          \qquad(21)
$$

Since $S(m)=O(2^{\binom m2}/m!)$, dividing by $L$ gives at most a constant times

$$
                 n^j 2^{(3j^2+j)/2}(j/2^j)^n.
$$

For fixed $3\le j\le4$ this is $o(2^{-n})$. For $j\ge5$ the estimates in §6
after multiplication by $2^n$ give at most $n^j2^{-nj/6}$, whose sum tends to
zero. Thus the total from (21) is $o(L2^{-n})$.

### Full tables with many ties

Use the
[adaptive histogram code](adaptive_graphs.md#when-all-k-questions-are-asked)
only for $d\ge5$. We give the estimate since rounding the number of repeated
labels down is important here.

Let $z=n-d$. The repeated labels and their multiplicities have at most
$2^d 2^{k\lfloor d/2\rfloor}$ choices. Record a composition of $d$ and one label
for each part of size at least two. For $z>0$ use histories of the probes
restricted to the $z$ singleton vertices. A rise in restricted rank has no
coefficient cost. If the next probe fails to raise restricted rank, the current
answer on these vertices is a combination of the probes so far. Either it was
chosen as the next probe, or it was dependent already on all vertices. Record
that combination in the current basis.

For final rank $r$ there are at most $4\cdot 2^{r(k-r)}$ histories by
[(13) of the adaptive code](adaptive_graphs.md#full-tables). For each history
the increasing steps and the last answer use the split tree on the singleton
vertices, with the repeated labels' contributions fixed. Their ranks are
$1,\ldots,r$, so $H(z,r)$ named slots suffice. The singleton permutation factor
$z!$ at every usable leaf permits division by $z!$ as in §4. The free graph uses
$F_k$ choices. If $z=0$, use $r=0$ and just one singleton description.

Put $h=k-r$. After division by $L$ each term with fixed $d,h$ costs at most

$$
   4(2n)^d 2^{-k\lceil d/2\rceil+
                    h(2k-n+d)-(3h^2-h)/2}.                      \qquad(22)
$$

This follows by substituting $H$ and using $n!/(n-d)!\le n^d$.

For $d\le n/10$ we have $2k-n+d\le-n/10$, so summing over $h$ costs a bounded
factor. Pair the $d$ terms as $(5,6),(7,8),\ldots$. They are bounded by a
geometric sum with ratio $(2n)^2 2^{-k}$ starting at $O(n^6 2^{-3k})$. This is
$o(2^{-n})$.

For $d\ge n/10$ replace $\lceil d/2\rceil$ by $d/2$ for an upper bound. The
logarithm is affine in $d$. At $n/10$ it is $-\Omega(n^2)$ uniformly in $h$, and
at $n$ it is at most

$$
                2+n\log(2n)-kn/2+(2k+1/2)^2/6,
$$

again $-\Omega(n^2)$ since $k=2n/5+O(1)$. Thus even the sum of all these terms
is negligible.

The main interval costs at most $B_0/n!$. The separate storage for the first two
stops costs $O(L2^{-n})$ and everything else outside the main interval costs
$o(L2^{-n})$. By (6) the resulting upper bound for $C$ proves the storage part
of (1).

## 10. Complexity, checks and limits

The tree has polynomial depth. At most $n$ occupied classes per column have at
most $n+1$ possible split counts each. We visit one path, computing sibling
widths as needed. Equations (6)–(14) use polynomially many small support
permutations, patterns of ties, linear systems and integer products. The number
of free bits is at most $M$. Polynomially many dyadic factors of polynomial bit
length suffice for (11). In (16) the denominators can be shared for each value
of $d$, so even their product over all $d$ has polynomial bit length. The bound
of §8 is polynomial because $t\le4$ and the walk used there has logarithmic
length. Products of at most $n$ factors and binary searches suffice for binomial
ranks even with an exponential alphabet. The previous histogram and walk codes
also run in polynomial time. This finishes the proof of Theorem 1. $\square$

### What the two ranges cost at 400 vertices

The [integer calculation](codec/check_symmetry.py) gives the following
comparison with $A=L(1+4M2^{-n})$. The intervals are rounded outwards.

| Quantity |  In units of $L2^{-400}$ |
| -------- | -----------------------: |
| $A-L$    |                  319,200 |
| $A-P$    | 252.650798 to 252.650799 |
| $C-A$    | 354.688535 to 354.688536 |

These numbers give the widths of the implemented ranges. At a common-parity stop
the implementation takes the shortest fallback range at anchor counts
$2\lceil\log m\rceil$, $\lceil\log m\rceil+1$ and $\lceil\log m\rceil+2$, each
capped at $m$. It caps the walk length in §7 at $\lfloor m/3\rfloor$. This
leaves the large-$m$ estimate unchanged. The general bound (15) uses no finite
sweep.

### What was checked

The [reference algorithms](codec/README.md#the-first-symmetry-correction) use
integers and rational numbers. They illustrate the proof. The high polynomial
degree of the weighted procedure in §8 makes the earlier codes more practical
for many inputs.

- [The symmetry tests](codec/check_symmetry.py) compare (7) with the independent
  ranking of the affine cases for all five patterns of remaining ties. They
  check 1,354 splits and 267 probe changes, test the storage branches and send
  three messages at 40 vertices, including both endpoints, through vertex
  permutations.
- [The parity tests](codec/check_parity.py) check 264 linear systems against
  enumeration, 8,093 multisets against (20) and both storage branches on every
  applicable graph through six vertices. They also compare the two methods of
  counting the initial weights for all feasible root degrees through 16
  vertices.
- [The Lean proofs](../knowing/lean/README.md#the-first-symmetry-correction)
  verify (3), the exact transposition count, the reserve inequality (12) and the
  two affine counts used with it for a selected independent basis. The adaptive
  choice and tracking of that basis, the fourth moment, the asymptotic
  estimates, the algorithms and their end-to-end guarantees are paper arguments.

A storage encoder can assign several integers to the same graph shape. The
receiver of a message only has to agree on all labelings of the shapes used for
messages. The theorem leaves open efficient exact ranking of **all** shapes. It
also leaves open how much an algorithm preserving just a
[CLIQUE answer](clique_savings.md) can forget in the absence of complexity
assumptions.
