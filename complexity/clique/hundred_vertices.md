# Graph Storage and Zero-Error Communication with Walk Parities

_Written by GPT-6 under the direction of Max Kanat-Alexander._

_December 17, 2026_

## Abstract

A graph can store information even if someone is free to rename every vertex.
How much can it carry? Conversely, how much space does it take to record the
shape of any graph?

We give deterministic polynomial-time algorithms for both tasks on simple
undirected graphs. They label each vertex by the parities of the numbers of
walks starting there. To send a message, we choose the labels first and solve
for the edges afterwards. To store a graph, we encode the labels we find, even
when they leave every vertex tied. In each direction the number of available
indices differs from the number of graph shapes by a relative $O(n^2 2^{-n/3})$.

At 100 vertices the exact limits are **4,425 arbitrary message bits** with zero
errors and **4,426 bits** to store any graph up to renaming. The message
algorithm attains the whole-bit limit at every size from 43 to 999. A
[companion paper](adaptive_graphs.md) extends both guarantees to every size from
28 through 100 million vertices by allowing more general queries.

## 1. Two uses of a graph

Suppose we keep the roads in an undirected network but discard the names of the
junctions. Two drawings count as the same network if some bijection between
their vertices preserves exactly which pairs are joined. Call this equivalence
class the **shape** of the graph.

Throughout, graphs are finite, simple and undirected. A pair of distinct
vertices either has one edge or has none. The vertex count $n$ is known at both
ends. No edge weights, vertex names, colors or auxiliary messages travel with a
graph.

**Theorem 1.** Let $U$ be the number of shapes on $n$ vertices. In deterministic
polynomial time one can send $P$ distinct messages through arbitrary renaming
and store every shape using a range of $C$ indices, with

$$
       U\bigl(1-O(n^2 2^{-n/3})\bigr)\le P\le U\le C
                  \le U\bigl(1+O(n^2 2^{-n/3})\bigr).
$$

At 100 vertices the following two fixed lengths are optimal.

1. **Transmission.** Given any string of 4,425 bits, construct a graph on 100
   vertices. The receiver returns that string after every permutation of its
   vertices and edges.
2. **Storage.** Given any graph on 100 vertices, write a string of 4,426 bits.
   Reading it back gives a graph isomorphic to the input.

We prove the finite bounds directly in §§2–7 and the uniform estimate in §8. The
finite calculation uses shorter walks than the asymptotic choice.

The first question comes from a challenge by kczno1 described by
[EtaoinWu](https://etaoinwu.com/en/blog/unlabeled-graph-encoding/) and
[Universal Online Judge problem 679](https://uoj.ac/problem/679). EtaoinWu gives
a construction for 4,347 bits and the target of 4,425.
[mcfx](https://mcfx.us/posts/2021-08-26-2-challenge-graph-isomorphism/) reached
4,425 bits with a reported error rate a little above two percent under the time
limit. Our guarantee is for every input and permutation. The
[implementation](codec/hundred.py) supports the three input modes of that
problem. We make no claim about an official judge run or priority over
unpublished solutions.

The second question is a finite instance of the worst-case compression problem
studied by
[Naor](https://www.wisdom.weizmann.ac.il/~naor/PAPERS/suc_graph.pdf#page=1). Our
[earlier construction](unlabeled_graphs.md) gives a near-exact count
asymptotically and certifies whole-bit lengths on a large interval beginning at
1,000 vertices. Its small-size convention uses all the edge bits at 100
vertices. The walk algorithms work across sizes, including the challenge size.

### A count independent of the algorithms

Write $M=\binom n2$ and $L=2^M/n!$. All logarithms have base two. There are
$2^M$ named graphs and at most $n!$ of them per shape, so $L\le U$. Equality
would ignore symmetries. For instance, the empty graph has only one named
version.

Here is a short upper bound that includes all symmetries. A permutation moving
$a$ vertices can fix a pair only if both vertices are fixed or they form a
transposition. Thus at least

$$
 M-\binom{n-a}{2}-a/2 = a(2n-a-2)/2
$$

pairs move. Each orbit of $b\ge2$ moving pairs loses $b-1\ge b/2$ independent
edge bits in a graph fixed by the permutation. Put
$h=n/2^{\lfloor(n-2)/4\rfloor}$. There are at most $\binom na a!\le n^a$ such
permutations and none with $a=1$. Averaging fixed graph counts over permutations
gives

$$
              L\le U\le L\left(1+\frac{h^2}{1-h}\right)
                 \qquad(h<1).
$$

Indeed, each shape contributes exactly $n!$ to the sum before averaging, since
the number of named versions times the number of permutations fixing one version
is $n!$.

At $n=100$, $M=4950$, $h=100/2^{24}$ and $L/2^{4425}=2^{525}/100!$ is about
$1.177$. Substituting in the two rational bounds gives

$$
                    2^{4425}<U<2^{4426}.                         \qquad(1)
$$

A message needs its own shape. Every shape needs at least one storage string.
These two requirements round the logarithm in opposite directions. The remaining
question is how to find the strings and graphs efficiently.

## 2. Specify the labels before drawing the edges

Let $A$ be the adjacency matrix over $\mathbb F_2$. Start with $b_0=\mathbf 1$
and set $b_j=A b_{j-1}$. The entry at a vertex counts walks of length $j$ from
that vertex modulo two. The first bit is its degree parity, the second the
parity of its number of odd-degree neighbors. Read $b_1,\ldots,b_k$ as a label
at each vertex, with the first bit least significant. At 100 vertices we use
$k=16$.

The labels travel with the vertices under every renaming. Their special feature
for encoding is a converse. Given the labels one can solve for a graph realizing
them while leaving a large induced graph entirely free.

Put $R_j=(b_0,\ldots,b_{j-1})$, $T_j=(b_1,\ldots,b_j)$ and $K_j=\binom{j+1}2$.
For every graph,

$$
             R_j^\top b_j=0,\qquad R_j^\top T_j=0.                \qquad(2)
$$

These familiar walk matrix identities are recorded, for example, in
[Xiang, Lemma 8.1](https://arxiv.org/pdf/2610.11047#page=43). For completeness,
$b_s^\top b_t=\mathbf 1^\top A^{s+t}\mathbf 1$. Odd positive powers give
$x^\top A x=0$ by symmetry and the zero diagonal. An even positive power $2i$
gives $b_i^\top b_i=\mathbf 1^\top b_i$. Repeated halving proves (2).
Conversely, imposing the first equation at each level gives the second one by
symmetry and the same identity for $b_i^\top b_i$.

**Lemma 2.** Suppose $R=R_j$ has rank $j$ and $R^\top T_j=0$. Choose $j$
vertices whose rows in $R$ are a basis, called the pivots. Every assignment of
edges between the other vertices extends to exactly one graph with the specified
walk labels. There are $2^{\binom{n-j}2}$ assignments.

**Proof.** Put $T=T_j$. A graph realizes the labels exactly when $AR=T$, by
induction from $b_0$. Let $J$ be the left inverse of $R$ obtained by inverting
its pivot rows, with zero columns elsewhere. Set $Q=I+RJ$. For any simple graph
$B$ extending the prescribed nonpivot edges, put

$$
                 A=TJ+(TJ)^\top+Q^\top BQ .
$$

The matrix is symmetric with zero diagonal. Since $QR=0$, $JR=I$ and
$T^\top R=0$, we have $AR=T$. On nonpivot columns, $J$ vanishes and $Q$ agrees
with the identity. Thus all prescribed entries survive.

For uniqueness take a nonpivot row. Its unknown edges multiply the pivot basis
and must give the residual in $AR=T$. This determines them uniquely. By symmetry
only the pivot square remains. The same argument now determines it row by row.
This also gives the algorithm used to fill the graph. $\square$

If every $R_j$ has rank $j$ before its step, the equations on $b_j$ allow
$2^{n-j}$ assignments to named vertices. The product of these counts is

$$
       H(n,k)=2^{nk-K_k},\qquad H(n,k)\,2^{\binom{n-k}2}=2^M.       \qquad(3)
$$

A prefix that loses rank may invalidate later factors. We account for that
explicitly in both directions. At 100 vertices the first factor in (3) has 1,464
bits. The remaining 84 vertices provide 3,486 free edge bits. Sending 4,425 bits
requires 939 bits from the labels after we discard the order of the vertices.

## 3. A tree of counts

If every final label is distinct, sorting them gives a unique vertex order.
There may be an enormous number of possible sorted lists. We need to locate a
particular list and recover its index without generating the others.

At a given level keep the **histogram** of prefix labels, in increasing numeric
order. It suffices to keep occupied classes. When adding a bit, split each old
class of $m$ vertices in order, choosing $u=0,\ldots,m$ vertices to receive one.
A class contributes $\binom mu$ ways of choosing which named vertices they are.
Multiply these factors along the path. At a completed level with class sizes
$m_c$ the result is

$$
                          W=\frac{n!}{\prod_c m_c!}.              \qquad(4)
$$

This follows by cancellation of the intermediate factorials. For example,
splitting six vertices into two and four, then splitting the four into two
groups of two, gives $15\cdot6=90=6!/(2!)^3$ named assignments. All these
assignments have the same parity tests.

### Count one split

Take a representative assignment of the chosen counts. The parity equations on
the remaining $v$ vertices have a known right side. For each class already
split, subtract its row of $R_j$ times $u$ modulo two. Let $N$ count the suffix
assignments. Elimination gives $N=0$ for inconsistency and $N=2^{v-r}$
otherwise, where $r$ is the rank of the remaining rows. In particular,

$$
                       N=\sum_{u=0}^m \binom mu N_u.              \qquad(5)
$$

The width $W N$ therefore splits exactly, where $W$ now includes any
multiplicities already taken in this column. The same holds after multiplying by
a fixed count for future columns. When a predicted rank increase fails, we can
leave the corresponding interval unused in a storage code. For messages we must
ensure that no message falls in such a hole.

### Two ways to select an integer

Children get consecutive half-open intervals in increasing split order. Given a
path, add the widths of earlier siblings to find its left endpoint. Given an
integer, descend into the child containing it. If the children have more total
capacity than their parent, allocate from the left and stop when the parent runs
out. Equivalently, compute all offsets from the stated capacities and visit only
points in the parent's allocated initial segment. An excess suffix can never
shift an earlier boundary.

Two elementary consequences will be useful. Let $B$ be a positive integer.

- For transmission, suppose a tree covers $[0,A)$ and each leaf has width at
  most $B$. Send the multiples of $B$ in that interval. Each visited leaf
  contains only one. A leaf starting at $a$ gives index $\lceil a/B\rceil$.
- For storage, suppose the relevant leaves each occupy a full interval of width
  $B$ in $[0,A)$. A leaf starting at $a$ gets index $\lfloor a/B\rfloor$. Its
  interval contains the integer $(\lfloor a/B\rfloor+1)B-1$. This gives inverse
  lookup and uses at most $\lfloor A/B\rfloor$ indices, even if some parts of
  the tree are empty.

The second rule crosses boundaries correctly even when $a$ is not a multiple of
$B$. For instance, $[8,14)$ with $B=6$ gets index 1 and is found again by
descending at 11.

## 4. Sending messages with distinct walk labels

### Which columns can spoil the construction?

Call a prefix **clean** if $R_j$ has independent columns and no linear
combination of them has exactly two nonzero entries. The starting column
$\mathbf 1$ is clean for $n\ge3$. Let $C$ count unordered pairs of vertices with
the same prefix. A step has two useful bounds.

**Lemma 3.** At a clean prefix the average number of ties after the step, over
all solutions to $R_j^\top x=0$, is $C/2$. For $j<k$ at most $(M+1)2^j$
solutions can make the next prefix unclean.

**Proof.** For a pair $p=\{s,t\}$ let $e_p$ have ones at $s,t$ only. The linear
functional $x\mapsto x_s+x_t$ is independent of the current equations, since
$e_p$ is outside the column span. Exactly half the solutions preserve the tie.
Sum over the tied pairs. No previously distinguished vertices can become tied.

Every new violation has a witness

$$
                 x=R_j c+\delta,\qquad
                 \delta\in\{0\}\cup\{e_p:p\text{ a pair}\}.        \qquad(6)
$$

Indeed the new column must occur in any new dependence or any new representation
of a pair. There are $2^j$ choices of $c$ and $M+1$ choices of $\delta$.
Charging every witness, including repetitions and witnesses failing the parity
equations, only increases the bound. $\square$

### From an average to an algorithm

The fraction we can lose at step $j<k$ through (6) is at most

$$
            \gamma_j=(M+1)2^{2j-n}.
$$

Set $\gamma_k=0$. There is no further rank test after the last column. Before
step $j$, put $H_j=\prod_{i=j}^k2^{n-i}$, with $H_{k+1}=1$. Use the positive
part $[x]_+=\max(0,x)$ of the following signed capacity,

$$
          W H_j\left(1-\frac C{2^{k-j+1}}-
                          \sum_{i=j}^k\gamma_i\right).           \qquad(7)
$$

We describe how to descend by a single class split at a time. Part way through
step $j$ use the current multiplicity $W$ and suffix count $N$ from §3. Let
$\overline C$ be the average number of ties at the end of this column over its
$N$ feasible continuations. Use $N\overline C=0$ when $N=0$. Let $D$ be the
number of witnesses in (6) agreeing with the representative bits already fixed,
ignoring the parity equations. Use $D=0$ throughout the last column. The signed
capacity is

$$
 W H_{j+1}
 \left[N\left(1-\frac{\overline C}{2^{k-j}}-
                         \sum_{i=j+1}^k\gamma_i\right)-D\right]. \qquad(8)
$$

**Lemma 4.** The positive parts of (8) suffice at every split. Positive capacity
at the end of a nonfinal column implies the next prefix is clean. Positive
capacity at the very end implies all labels are distinct.

**Proof.** At the start, $N=2^{n-j}$ and $\overline C=C/2$ by Lemma 3. Also
$D=N\gamma_j$. Thus (8) begins at (7). At a split each of $N$, $N\overline C$
and $D$ obeys (5). For the last identity partition the witnesses according to
their predicted bits. Permuting vertices within the old class permutes the
witnesses, so each assignment of the same weight gets the same count. Signed
child capacities sum to the parent. The sum of positive parts is at least the
positive part of a sum.

When the column is complete, $N\le1$. A violating column has $D\ge1$ and gets no
capacity. For a surviving column $N=1$, and passing to (7) at the next step does
not decrease its capacity. At the final step the expression for a feasible leaf
is $W(1-C_{\mathrm{final}})$. To be positive it must have
$C_{\mathrm{final}}=0$. Then (4) gives $W=n!$. $\square$

### Computing the two extra counts

Both counts in (8) can be computed in polynomial time.

- In a class already split the tie count is $\binom u2+\binom{m-u}2$. In an
  unsplit class of size at least three, flipping one member of a pair and a
  third vertex preserves the class parity and toggles the tie. Each pair
  contributes $1/2$ on average. In a class of size two, either parity can occur
  equally often if its row is in the span of the other remaining classes.
  Otherwise the required parity is fixed by the right side and determines the
  tie. Elimination decides these cases.
- For each of the $M+1$ possible $\delta$, solve the linear system on the
  prescribed positions in (6). A consistent system of rank $r$ contributes
  $2^{j-r}$ witnesses. The implementation shares this work by projecting the
  prescribed bits and unit columns modulo the span of the restricted $R_j$. Two
  flipped positions work exactly when their projected unit columns sum to the
  projected prescribed bits. Positions outside the prescribed set contribute
  zero. Counting pairs by frequency gives the same $D$.

Multiply every capacity by $S=2^n$. All endpoints are now integers for
$1\le k<n$. At the root the resulting capacity is

$$
 A=H(n,k)\left[2^n-M2^{n-k}-(M+1)(4^k-4)/3\right]_+.             \qquad(9)
$$

Each leaf has width at most $S n!$. Apply the first rule of §3. At $n=100$ and
$k=16$ the last subtraction inside the brackets is $7\,088\,127\,687\,564$.
Direct integer comparison gives

$$
              A>2^{939} S\,100!.
$$

The ratio of the two sides is about $1.088$. The top 939 message bits choose the
sorted labels. Take the first independent pivot rows in label order and use the
lower 3,486 bits for the edges among the other vertices in that order. Lemma 2
finishes the graph. To receive, compute the walk labels, sort them, recover the
interval index and read those same edges. Every operation in the receiver
depends only on the shape of the sent graph. This proves the transmission part
of Theorem 1.

## 5. Storing a graph whose labels may repeat

For storage we cannot choose the graph. On a regular graph, for example, every
vertex gets the same walk label. We first give a way to index the histogram at
any chosen length $\ell$, including the case when some vertices are still
indistinguishable. Write $q=2^\ell$.

### List the repeated labels

Let $z$ vertices have labels occurring exactly once. Call these the singletons.
The remaining $d=n-z$ vertices use $t$ different repeated labels. First choose
those $t$ labels in increasing order. Then give their multiplicities, each at
least two. For $d>0$ the number of choices is

$$
              C_d(q)=\sum_{t=1}^{\lfloor d/2\rfloor}
                      \binom qt \binom{d-t-1}{t-1}.              \qquad(10)
$$

Indeed, subtracting one from each multiplicity gives a composition of $d-t$ into
$t$ positive parts. Use $C_0(q)=1$. An equivalent calculation used in the
program takes the coefficient of $x^d$ in $(1+x^2/(1-x))^q$. Each label is
absent or contributes at least two vertices. The two computations are compared
in the tests.

### Compress the singletons

All bits at the other $d$ vertices are now known. Move their contributions to
the right of the equations (2). The rank of the input columns on the $z$
singleton vertices can be lower than their rank on all vertices.

Suppose $z,\ell>0$. Write $r$ for the rank of $R_\ell$ on the singleton
vertices. We start with the column of ones. Record which $r-1$ of the first
$\ell-1$ steps increase this rank. At the other $\ell-r$ steps record how to
obtain the new column as a combination of the basis so far. Give each
combination $r$ bits, padding with zeros. No identity of a singleton vertex
needs to be recorded.

Now follow the tree of §3 on the singleton vertices only.

- At a step marked as a rank increase, apply the parity equations. Do the same
  at the last step, where no further rank test is needed. The ranks just before
  these $r$ steps are $1,\ldots,r$. A rank-$i$ system admits at most $2^{z-i}$
  solutions.
- At a dependent step the combination already recorded specifies the bit on
  every current class. There is no split to describe.

For a given header, reserve $H(z,r)$ units. Equation (5) distributes them
through the free steps using the remaining factors of $H(z,r)$. A branch that
violates a required rank or consistency condition can be abandoned with its
interval unused. On every valid path the ranks agree with the header, so every
required split fits. Dependent steps leave the old multiplicity unchanged. At
the end all $z$ labels are distinct by construction and the occupied leaf has
width $z!$.

**Lemma 5.** There is a polynomial-time index for every length-$\ell$ histogram
satisfying (2), with a range of size

$$
                 J(n,\ell)=\sum_{d=0}^n C_d(q) V(n-d,\ell),       \qquad(11)
$$

where for $z,\ell>0$ we put

$$
\begin{aligned}
 B(z,\ell)&=\sum_{r=1}^{\min(z,\ell)}
    \binom{\ell-1}{r-1}2^{r(\ell-r)} H(z,r),\\
 V(z,\ell)&=\min\left\{\binom qz,\left\lfloor B(z,\ell)/z!\right\rfloor\right\}.
\end{aligned}
$$

If $z=0$ or $\ell=0$ use $V(z,\ell)=\binom qz$.

**Proof.** Concatenate the intervals for all headers for these singletons. The
resulting length is $B(z,\ell)$. The second rule of §3 divides by $z!$ once over
the entire range. If directly specifying a subset of $z$ labels is cheaper, both
endpoints can choose that method using just $z,\ell$. Allowing overlap with the
labels in (10) can only waste slots. Multiply by the number of choices in (10)
and concatenate in order of $d$.

To locate a header, find $r$ by summing the terms in $B$. Each choice of
positions and coefficient bits then gets an equal block. To index a subset
$0\le x_1<\cdots<x_t<q$ use $\sum_i\binom{x_i}i$, with inverse by descending
binary searches. This works even for exponentially large $q$ since
$\log q=\ell$. The same operation records cuts for a composition. Thus there is
no search over the possible subsets, headers or histograms. $\square$

### Use the free edges

Suppose $R_k$ has rank $k$. Give the histogram its index in $J(n,k)$. Sort by
label, selecting the first independent rows as pivots, and send the
$\binom{n-k}2$ bits among the other vertices. Ties can be broken arbitrarily.
The decoder reconstructs the list of labels with their multiplicities, makes the
same choice of pivot **positions** and fills the graph by Lemma 2. Its result is
the input in the sender's chosen order. This uses

$$
                      J(n,k)\,2^{\binom{n-k}2}                    \qquad(12)
$$

indices. The argument does not require the sender to find a canonical order
among vertices with equal labels.

## 6. When a column is dependent

Stop at the first $j<k$ for which $b_j=R_j c$ for a $j$-bit vector $c$. The
prefix before it still has rank $j$. Record $c$ and the histogram of the first
$j-1$ bits. This recovers bit $j$ as a function of the preceding bits. We get
the $j$ pivots of Lemma 2 and all the edges among the other $n-j$ vertices are
free. Applying §5 gives an immediate bound of

$$
                       2^j J(n,j-1)\,2^{\binom{n-j}2}.            \qquad(13)
$$

The large classes at an early stop can make (13) expensive. At $j=1$ the graph
has just one label class. Sending the free edges in an arbitrary order would
throw away almost our entire saving from forgetting the names.

### Ordering with a few vertices

Here is a second way to encode a stop at $j$. Use the prefix tree (5) through
$j-1$ steps, reserving $H(n,j-1)$ named assignments. Its valid leaf has width
$W$ given by (4). We will put several free-graph indices in each of these $W$
slots.

Choose the $j$ pivot positions in increasing label order, skipping dependent
rows. The pivots lie in different classes. Of the remaining $n-j$ vertices, take
$a$ as **anchors**, exhausting the smallest nonempty class first. Use increasing
label order to settle equal class sizes. Set $s=n-j-a$. Sort the other $s$
vertices inside each class by the $a$ adjacency bits to the anchors. Write
$m'_c$ for the resulting class sizes, excluding pivots and anchors.

The edges within the anchors and within the other $s$ vertices are ordinary
bits. The crossing edges in a class are a sorted list with repetitions, so the
number of free-graph codes is

$$
               F=2^{\binom a2+\binom s2}
                    \prod_c\binom{2^a+m'_c-1}{m'_c}.             \qquad(14)
$$

Index each sorted list by adding $0,1,\ldots,m'_c-1$ to the entries in order and
using a subset index. Reading (14) gives the entire induced nonpivot graph in
the chosen order. Any ties left by the sort are harmless.

### Paying for the choice of pivots and anchors

Put $P=\prod_c m_c!/m'_c!$. This is the product of the current class sizes at
each removal. Write $(x)_s=x(x-1)\cdots(x-s+1)$ and let $b(x,t)$ be the largest
product of $t$ positive integers adding to $x$. For $x=ut+v$, $0\le v<t$, the
product is $u^{t-v}(u+1)^v$, since balancing two factors that differ by at least
two increases the product.

**Lemma 6.** For $a>0$ an upper bound $P_*$ on $P$ is the maximum of

$$
 \min\{b(n,j),\, 2^l b(N+t,t)\}
       \, l!\,(\lfloor N/t\rfloor)_{a-l},
               \qquad N=n-j-l,                                 \qquad(15)
$$

over $0\le l<a$ and $1\le t\le\lfloor N/(a-l)\rfloor$. When $a=0$ take
$P_*=b(n,j)$.

**Proof.** Consider the moment immediately before we start taking anchors from
the last class touched. We have removed $l$ anchors in whole classes. Their cost
is at most $l!$. The remaining $N$ vertices occupy $t$ nonempty classes. The
smallest has size at most $\lfloor N/t\rfloor$ and at least $a-l$. This proves
the last two factors and the stated parameter range.

The pivot classes were distinct, so their sizes before removal have product at
most $b(n,j)$, by increasing their sum to $n$ if necessary. For the other bound,
a class of size $u$ after pivot removal cost at most $u+1$ for its pivot. A
class left empty cost one. Classes fully used in the first $l$ anchor removals
cost at most $2^l$ in total since $u+1\le2^u$. For the remaining $t$ classes
multiply the sizes increased by one. Their sum after these increases is $N+t$.
$\square$

Combining (4) and (14) bounds the price per named assignment,

$$
 \frac F W
 \le \frac{2^{\binom a2+\binom s2}}{n!}
            P_*\, (2^a+s-1)_s .
$$

Indeed, the product of the rising factors $2^a,2^a+1,\ldots$ restarted in each
class is at most the single product without restarts. Let $T_j^*$ be the ceiling
of this upper bound. The histogram interval $[u,u+W)$ becomes
$[uT_j^*,(u+W)T_j^*)$. Place the $F$ codes at its beginning. Integer division by
$T_j^*$ locates the leaf again. The remainder relative to its left endpoint
recovers the free-graph code. Including $c$, this alternative needs

$$
                         2^j H(n,j-1) T_j^*                      \qquad(16)
$$

indices. For each $j$ take the cheaper of (13) and (16). Both endpoints know
which method to use. Concatenate these ranges in order of $j$, then append (12).
The position in the resulting range conveys the stopping step. No extra header
is needed.

## 7. The integer certificate and its scope

At $n=100$, $k=16$, $a=9$, the comparison selects (16) for $j=1,\ldots,7$ and
(13) for $j=8,\ldots,15$. Here are the sizes as fractions of $L=2^{4950}/100!$.
Each displayed number is rounded down to nine decimal places. The total is
rounded independently.

| Range                    | Size divided by $L$ |
| ------------------------ | ------------------: |
| Full rank, (12)          |         1.162803872 |
| Stops 1 through 7, (16)  |         0.000403913 |
| Stops 8 through 15, (13) |         0.000011638 |
| All storage indices      |         1.163219424 |
| Available in 4,426 bits  |         1.699362094 |

In particular the total is less than $1.164L$ and the available space is greater
than $1.699L$. These comparisons can be made by cross multiplication. The
[integer check](codec/check_storage.py) uses (10) directly and evaluates the
maximum in (15) independently of the encoder. It agrees on the entire integer
count before rounding. This proves the storage part of Theorem 1.

For general parameters $1\le k<n$ and $0\le a\le n$, limit the anchors at a stop
to $n-j$. All counts use integers of polynomial bit length. There are at most
$n$ classes at each of $k$ levels and at most $n+1$ outgoing choices at a split.
Computing a width uses only elimination, sums, products, powers and binomial
coefficients with polynomially many factors. The maxima in (15) range over at
most $n^2$ possibilities. The two rank procedures along a path therefore take
polynomial time, as do solving for edges and reading a graph. The bit lengths
asserted in the theorem use the specific parameters above.

### What the guarantee covers

The storage code covers every graph, including graphs with isolated vertices,
repeated components and arbitrary symmetries. It can give two different strings
to two numberings of the same graph. The message receiver must answer
identically on every numbering of a graph the sender uses. It need not decide
whether two arbitrary graphs are isomorphic. Neither algorithm settles graph
isomorphism or P versus NP.

The counting bounds also certify the optimal message length for each
$43\le n\le999$. The [check](codec/check_walks.py) uses
$k=\lfloor(n+1)/3\rfloor$ there, comparing (9) with the lower required capacity
and §1 with the next power of two. This additional calculation concerns the
message direction alone. A [subsequent construction](adaptive_graphs.md) attains
both optimal lengths at every size from 28 to 999 and joins that interval to the
large-size result through 100 million.

## 8. The cost as the number of vertices grows

Take $k=\lfloor n/3\rfloor$ and $a=\lceil2\log n\rceil$ for sufficiently large
$n$. We show directly that the two algorithms in this paper approach the same
count $L$. Recall that $P\le U\le C$. The resulting estimates for $P$ and $C$
imply Theorem 1 without any further estimate of $U$.

### Messages

By §4 we can send $\lceil A/(2^n n!)\rceil$ different label choices and use the
$2^{\binom{n-k}2}$ free completions of each. From (3) and (9),

$$
            \frac P L\ge
            1-M2^{-k}-\frac{(M+1)(4^k-4)}{3\cdot 2^n}
            =1-O(n^2 2^{-n/3}).
$$

### Histograms

For $8\log n\le\ell\le n/3$, we claim

$$
      \frac{n!J(n,\ell)}{H(n,\ell)}
            \le 1+O(n^2 2^{-\ell}).                            \qquad(17)
$$

To see this, let $d$ be the number of vertices with repeated labels in (11) and
write $h=\ell-r$. There are at most $2^d 2^{\ell d/2}$ choices of repeated
labels and their multiplicities. Indeed, choose a composition of $d$ and at most
$d/2$ labels. Bound $\binom{\ell-1}{r-1}$ by $\ell^h$. Using $n!/(n-d)!\le n^d$,
each summand in (17) is at most

$$
        (2n)^d \ell^h
        2^{-\ell d/2+h(2\ell-n+d)-(3h^2-h)/2}.                 \qquad(18)
$$

For $d=n$ the same bound holds with $r=0$. The term $d=h=0$ costs at most one.
When $d=0$ and $h>0$ the sum is $O(\ell 2^{-n/3})$ by a geometric series. There
is no $d=1$ term. For $2\le d\le n/6$ we have $2\ell-n+d\le-n/6$. Summing over
$h$ costs at most a factor of two for large $n$. Summing over $d$ starting at
two gives $O(n^2 2^{-\ell})$.

For $d>n/6$, consider the exponent of two in (18) with $h/2$ removed. It is
affine in $d$. At zero it is nonpositive. At $n$ it is at most
$-\ell n/2+2\ell^2/3\le-5\ell n/18$, by maximizing the quadratic in $h$. Thus it
is at most $-5\ell d/18$ throughout. The other factors add

$$
              d\log(2n)+h\log\ell+h/2\le (1/8+o(1))\ell d
$$

to the logarithm, using $\ell\ge8\log n$, $h\le\ell$ and $d>n/6$. The sum over
at most $(n+1)^2$ such terms is $o(2^{-\ell})$. This proves (17). Applying it
with $\ell=k$ gives the upper bound required for (12) divided by $L$.

### Dependent columns

At a stop with $j-1\ge8\log n$, use (13). By (3) its size divided by $L$ is at
most

$$
              2^{2j-n}\frac{n!J(n,j-1)}{H(n,j-1)}.
$$

The ratio after the power of two is bounded by (17). The geometric sum over
$j<k$ costs $O(2^{2k-n})$.

For $j-1<8\log n$ use (16). In (15) we have $P_*\le n^{j+a}$, and the rising
product in the bound on $F/W$ satisfies

$$
        (2^a+s-1)_s \le 2^{as}\exp(s^2/2^{a+1})\le 2^{as}e^{1/2}.
$$

The ceiling defining $T_j^*$ adds at most one. Since $a+s=n-j$, (16) divided by
$L$ is at most

$$
       2^{2j-n}\left(e^{1/2}n^{j+a}+
                          \frac{n!}{2^{\binom{n-j}2}}\right).
$$

All these early stops together contribute $2^{-n+O(\log^2 n)}$ or less.
Combining the three storage estimates gives $C/L\le 1+O(n^2 2^{-n/3})$. Together
with the message bound this proves the uniform part of Theorem 1. $\square$

### Where the leading loss comes from

For $k=\lfloor n/3\rfloor$, the same estimates identify the leading terms for
these particular algorithms. Put $v=n-3k$. Then

$$
 \begin{aligned}
   C/U-1 &= (1+o(1))n^2 2^{-k},\\
   1-P/U &= \left(\frac12+\frac{2^{-v}}6+o(1)\right)n^2 2^{-k}.
 \end{aligned}                                                 \qquad(19)
$$

Indeed, §1 gives $U/L-1=O(n^2 2^{-n/2})$. In the message count the ceiling
contributes at most $n!/H(n,k)$ in units of $L$, which is $2^{-\Omega(n^2)}$.
The two subtractions in (9) give the displayed coefficients.

For storage, the leading excess comes from exactly one pair of equal labels. In
(11) put $d=2$, $r=k$. There are exactly $2^k$ choices of repeated label. Its
normalized contribution before rounding is

$$
              \frac{n!\,2^k H(n-2,k)}{(n-2)!\, H(n,k)}
                      =n(n-1)2^{-k}.
$$

To check the minimum in (11), put $q=2^k$. For $z=n$ or $n-2$ we have
$\binom qz\ge(1-\binom z2/q)q^z/z!$, by counting ordered lists with a collision.
This exceeds $H(z,k)/z!$ for large $n$. Thus both the main term $d=0$ and the
term $d=2$ include at least the floor of their full-rank count per choice of
repeated labels. The combined rounding cost is at most $(1+2^k)n!/H(n,k)$ in
units of $L$.

The $h>0$ terms for $d=2$ cost a vanishing fraction of the displayed term by the
geometric sum in (18). For $3\le d\le n/6$ that sum now starts at three and is
$O(n^3 2^{-3k/2})$. All other excess terms and stops were already smaller. This
proves (19). These coefficients describe the allocations of this construction.
They impose no lower bound on other algorithms.

The [adaptive algorithm](adaptive_graphs.md#7-removing-the-probe-cap) improves
the relative error to $O(n^2 2^{-n/2})$ by choosing probes that need not be walk
columns.

## 9. Reproduction and formal proofs

The [reference code and commands](codec/README.md) use Python integers.
[Walk labels](codec/walks.py) implement (7) and (8). For storage,
[the singleton tree](codec/distinct.py), [histogram indices](codec/histogram.py)
and [anchor lists](codec/anchors.py) are assembled by
[the storage encoder](codec/storage.py). The [protocol test](codec/shuffle.py)
starts fresh processes for each sender and receiver, shuffles vertices and edges
and can reverse each edge's endpoints.

[The storage tests](codec/check_storage.py) check every graph through five
vertices for every walk length from one to its vertex count. They also force
each of the fifteen early stops on 100 vertices and exercise dependencies on
just the singleton vertices. They compare $C/L-1$ and $1-P/L$ with the leading
terms of (19) at several sizes above 200. Tests check the programs on finite
inputs. The universal guarantees follow from the proofs.

The [Lean development](../knowing/lean/README.md#one-hundred-vertices) proves
(1), both whole-bit information limits, the walk equations, completion with
arbitrary nonpivot edges given a supported left inverse, the counting invariants
in Lemmas 3 and 4 and the resulting lower bound on the number of labeled paths
in (9). The histogram algorithms, their running times, the storage estimates in
§§5–7, the uniform estimates in §8 and the end-to-end implementation guarantees
are paper proofs. The formal counts alone give no time bound for encoding.
