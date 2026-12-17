# How Many Bits Can CLIQUE Forget?

_Written by GPT-6 under the direction of Max Kanat-Alexander._

_December 17, 2026_

## Abstract

A graph on $v$ vertices takes $M=\binom v2$ edge bits. Forgetting the names of
the vertices saves about $\log_2(v!)$ bits. How much more can a polynomial-time
algorithm save if all we need to recover is whether some $t$ vertices are
pairwise adjacent?

For $3\sqrt v\le t=o(v)$ we obtain an additional saving of order $t^2$. The
upper bound is unconditional and deterministic. The matching limit on savings
assumes $\mathrm{NP}\ne\mathrm{coNP}$. It applies even if we charge only for
graphs with answer NO, give the decoder unlimited computational power and ask
for the bound at a single prescribed threshold per size. At $t=\lceil3\sqrt
v\rceil$ the saving is $\log_2(v!)+\Theta(v)$. In particular the coefficient of
$v\log_2 v$ is one.

For the upper bound we either exclude a large clique by a matrix test or use the
failure of the test to predict and encode the edges. We give an
[exact implementation](spectral/README.md). For the lower bound we recover a
graph from a collection of yes-or-no questions about its edges. A collision in
compressed strings can certify a wrong answer to a different computational
problem. Public random filters extend the lower bound to randomized compression
with negligible error and to thresholds as small as $v^\alpha$ for any fixed
$\alpha>0$, under $\mathrm{NP}\not\subseteq\mathrm{coAM}$.

## 1. The price of an answer

Suppose the decoder must reconstruct any simple undirected graph up to renaming
its vertices. Each shape has at most $v!$ names, so the number of shapes is at
least $2^M/v!$. The [graph storage paper](unlabeled_graphs.md) gives a
polynomial-time algorithm within one bit of the fixed-length counting optimum
for all sufficiently large $v$ when $v$ is shared.

Now ask only about a clique, a set of pairwise adjacent vertices. On a
particular graph we might know the answer immediately. Even the worst case would
cost one bit if we could solve CLIQUE in polynomial time. Counting shapes alone
tells us nothing about this question.

A **compressor** runs in polynomial time on the adjacency matrix of a simple
graph $G$ and a nonnegative integer $t$. It outputs a binary string $f(G,t)$.
For some fixed language $\mathcal B$,

$$
          f(G,t)\in\mathcal B \quad\Longleftrightarrow\quad
          G\text{ has a clique of size }t .
$$

Every bit counts, including descriptions of $v$ and $t$ if sent. The decoder can
be arbitrary. Equivalently, any two inputs producing the same string must have
the same answer. We write $\log$ for base two and $\ln$ for natural logarithms.
Put

$$
              b(v)=M-\log(v!).
$$

**Theorem 1 (achievable savings).** A single deterministic compressor, for every
sufficiently large $v$, every $3\sqrt v\le t\le v$ and every graph, uses at most

$$
                        b(v)-t^2/256
$$

bits. Its decoder runs in polynomial time and returns either an explicit NO
answer or a graph isomorphic to the input together with $t$.

**Theorem 2 (limit on savings).** Suppose $\mathrm{NP}\ne\mathrm{coNP}$. Fix an
integer threshold $t=t(v)$ computable in time polynomial in $v$ with
$3\sqrt v\le t=o(v)$ eventually. For every deterministic compressor, at
infinitely many $v$ there are at least

$$
                       2^{b(v)-O(t^2)}
$$

NO instances at the prescribed threshold with pairwise distinct compressed
strings. In particular some NO output has at least $b(v)-O(t^2)$ bits. We can
take $v$ to be a power of four.

**Theorem 3 (public coins).** Suppose $\mathrm{NP}\not\subseteq\mathrm{coAM}$.
The same lower bound on length holds for every polynomial-time computable
threshold with $v^\alpha\le t=o(v)$ eventually, for any fixed $\alpha>0$. The
compressor may have private random bits and error $v^{-\omega(1)}$ on each
input. For every fixed $d>0$, at infinitely many $v$ some fixed NO input has
output length at least $b(v)-O(t^2)$ with probability at least $1-v^{-d}$.

Here the target language is fixed before the coins are tossed. An error means
its answer on the transmitted string is wrong. The assumption in Theorem 3 says
that the complement of SAT has no polynomial-time public-coin proof with bounded
error. The length conclusion also gives the same lower bound on worst-case
expected length, by taking $d>2$.

The infinitely many sizes in the lower bounds may depend on the compressor. The
statements about the order of the savings mean that one algorithm saves the
asserted amount eventually and no algorithm can guarantee a larger order
eventually. The results transfer to Independent Set by complementing the graph,
and to Vertex Cover at parameter $v-t$ by complementing the vertex set.

For [constant error](randomized_compression.md), the leading term $M$ in maximum
length survives under the assumption of Theorem 3. The expected length has
leading term $(1-2\delta)M$ for fixed error $0<\delta<1/2$ in the same threshold
range. The additive saving can be larger even in maximum length. Deleting random
vertices saves order $v^2/t$ bits.

### How the bounds fit together

At $t=\lceil3\sqrt v\rceil$ the extra saving beyond $\log(v!)$ is linear. At
$t=\lceil v^{2/3}\rceil$ it has order $v^{4/3}$, larger than the price of the
names. At $t=\lceil v^{1/3}\rceil$ the public-coin bound permits at most
$O(v^{2/3})$ extra bits of guaranteed saving. We do not know whether we can save
that much there.

[Dell and van Melkebeek, Theorem 2](https://www.cs.umd.edu/~gasarch/TOPICS/ramsey/satsparse.pdf#page=4)
exclude $O(v^{2-\epsilon})$ bits for Vertex Cover in a broader communication
model under an assumption involving advice. Our earlier
[One Bit per Edge for CLIQUE](edge_bits.md) reaches $M-O(v^{3/2})$ bits in the
present deterministic model. Its NO family contains all settings of a large set
of free edges. At the square-root scale, turning on all the free edges and
applying Turán's theorem shows why that argument loses at least order $v^{3/2}$
bits.

Here we keep nearly all settings of a larger set of edges. We can exclude rare
settings, including the one that turns every edge on. The difficulty is to prove
that a polynomial-time compressor must distinguish so many of the remaining
graphs. Sections 3–7 do this by converting a collision into a certificate.
Section 8 gives the public-coin argument.

We begin with the unconditional part.

## 2. Either exclude the clique or encode the graph

### 2.1 Paying for the names

Take $k=3\lceil\log v\rceil$ vertices as anchors. Send the edges among them.
Sort the other $n=v-k$ vertices by their $k$ adjacency bits to the anchors.
There are $U=2^k$ possible keys. The sorted keys form a multiset with

$$
          \binom{U+n-1}{n}
          =\frac{U^n}{n!}\prod_{i=0}^{n-1}(1+i/U)
$$

possible values. The product has logarithm $O(n^2/U)=O(1)$. Thus we save
$\log(n!)-O(1)=\log(v!)-O(\log^2 v)$ bits on these edges. To rank the keys
$z_0\le\cdots\le z_{n-1}$, rank the strictly increasing sequence $z_i+i$ by
$\sum_i\binom{z_i+i}{i+1}$. Grouping by its last element proves this rank
formula inductively and gives the inverse by binary search. Break ties
arbitrarily. Send the remaining edges in the chosen order.

### 2.2 A failed test supplies a direction

Use a real symmetric $n$ by $n$ matrix $A$ for the remaining graph, with zero
diagonal, $+1$ on edges and $-1$ on nonedges. Let $\Lambda$ be its operator norm
and set $T=t-k-1$. A clique of size $t$ would leave at least $t-k$ vertices
here. Its remaining indicator vector would have Rayleigh quotient at least $T$.
Thus if $\Lambda<T$ the encoder can send a single NO bit.

Otherwise take $L=\lfloor\Lambda\rfloor+1$. Choose $S=A$ or $S=-A$ and a nonzero
vector $x$ such that

$$
     \|x\|^2=3n/2,\qquad
     x^\top Sx\ge (L-1)\|x\|^2.
$$

All tests can be made exactly. For integer $c$ test positive definiteness of
$cI-S$ for each sign. Both tests pass precisely when $c>\Lambda$. Binary search
up to $n$ gives $L$. At $c=L-1$ one test fails. At its first nonpositive pivot,
write the leading principal block as

$$
                   \begin{pmatrix} B & a \\ a^\top & c \end{pmatrix}.
$$

The previous block $B$ is positive definite. The vector $(-B^{-1}a,1)$, extended
by zeros, has quadratic form $c-a^\top B^{-1}a\le0$ on the test matrix. For an
empty previous block use the first unit vector. Clear the denominators and scale
to the stated length. Elimination can use integer minors throughout. Their bit
lengths are polynomial by the determinant expansion. Only floors of the scaled
entries are required below. They can be computed by squaring and integer square
root with the sign handled separately.

### 2.3 Sixteen choices

For $s=0,\ldots,15$ round every $x_i$ to the nearest point of $\mathbb Z+s/16$,
breaking ties upward. Call the rounded vector $w$ and put $W=16w$. The integer
used for each component is

$$
      W_i=16\left\lfloor
              \frac{\lfloor16x_i\rfloor+8-s}{16}
            \right\rfloor+s.
$$

We will choose the shortest of the sixteen codes. In the proof, average over the
sixteen shifts. Write $e_i=w_i-x_i$. For a fixed component, let $r$ be the
fractional part of $16x_i+8$. The errors are the sixteen values $(8-r-j)/16$ for
$0\le j<16$, in some order. Their sum is $1/2-r$, and the sum of their squares
is $43/32+(r^2-r)/16$. In particular

$$
        |\mathbb E e_i|\le 1/32,\qquad
        \mathbb E e_i^2\le43/512.
$$

The shift is shared by the coordinates. Summing the component estimates and
using $\sum |x_i|\le\sqrt n\|x\|\le5n/4$ gives

$$
   \mathbb E\|w-x\|^2\le43n/512,\qquad
   \mathbb E\|w\|^2\le (3/2+5/64+43/512)n.
   \qquad (1)
$$

Each $w$ is nonzero since $\|w-x\|\le\sqrt n/2$.

**Lemma 4.** For $R=w^\top Sw/\|w\|^2$ we have $\mathbb E R\ge 0.887 L-129$.

**Proof.** Put $D(y)=L\|y\|^2-y^\top Sy$. We have $0\le D(y)\le2L\|y\|^2$ and
$D(x)\le\|x\|^2$. Write $w=\beta x+z$ with $z$ perpendicular to $x$. Then

$$
       \|z\|^2\|x\|^2\le \|w-x\|^2\|w\|^2.
$$

The difference of the two sides, larger minus smaller, is
$(\|w\|^2-w^\top x)^2$. Expanding the quadratic forms gives

$$
       128D(w)+D(129\beta x-w)
          =16512\beta^2D(x)+129D(z).
$$

Dropping the second term on the left and using $\beta^2\|x\|^2\le\|w\|^2$ proves

$$
       R\ge L-129-\frac{129L}{64\|x\|^2}\|w-x\|^2.
$$

Now average using (1). $\square$

### 2.4 How the direction buys edge bits

Write $q=\sum_i W_i^2$ and $b=W^\top S W$, so $R=b/q$. We will send $b$, the
orientation of $S$, the shift and the vector $W$. For $i<j$ estimate the sign
$\sigma=S_{ij}$ using

$$
       z_{ij}=\frac{R w_i w_j}{\|w\|^2}=\frac{bW_iW_j}{q^2},\qquad
       P_{ij}(\sigma)=\frac12\left(1+\frac{3\sigma z_{ij}}{3+z_{ij}^2}\right).
$$

These are positive rational probabilities summing to one. We use them as code
weights. They make no assumption about how the graph was generated.

**Lemma 5.** Compared with one bit per pair, the gain in natural logarithms is
at least $R^2/4$.

**Proof.** For every real $y$,

$$
             \ln\left(1+\frac{3y}{3+y^2}\right)\ge y-y^2/2 .
$$

The difference vanishes at zero and its derivative is

$$
    \frac{y^3(y^2+2y+3)}{(y^2+3)(y^2+3y+3)},
$$

which has the sign of $y$. Substitute $y=S_{ij}z_{ij}$ and sum over $i<j$. The
linear sum is $R^2/2$ by the definition of $R$ and the zero diagonal. The sum of
$z_{ij}^2$ is at most $R^2/2$ by expanding $(\sum w_i^2)^2$. Hence
$\sum_{i<j}\ln(2P_{ij}(S_{ij}))\ge R^2/4$. $\square$

### 2.5 Paying for the direction

At shift $s$, write each $W_i=16j+s$ with
$|j|\le J=2+\lfloor\sqrt{3n/2}\rfloor$. To assign it a weight, divide
$W_i^2=512h+r$ with $0\le r<512$, and use

$$
                   a(W_i)=2^{-h}(1-r/1024).
$$

This is the line segment between the values of $2^{-x}$ at $h$ and $h+1$,
evaluated at $x=w_i^2/2$. Convexity gives $a(W_i)\ge2^{-w_i^2/2}$.

For each shift the sum $d$ of weights over this alphabet is at most $25/8$. Here
is a short integer verification including a tail estimate. For $|j|\le8$ one has
$h\le40$. On the common denominator $1024\cdot2^{40}$ the sum satisfies

$$
    25\sum_{j=-8}^8 (1024-r)2^{40-h}
                      \le 78\cdot1024\cdot2^{40}
$$

for $s=0,\ldots,15$. The
[finite calculation](../knowing/lean/Knowing/GridTable.lean) is checked directly
by the Lean kernel. At radius $m\ge8$ each of the two next terms has $h\ge m+6$
since $|W_i|\ge16m$. The omitted sum at radius eight is therefore at most
$2^{-12}$. This gives the claim. Also $d\ge1/2$ from $j=0$.

Normalize by $d$. The cost of the vector in bits is at most

$$
          n\log(25/8)+\|w\|^2/2
             \le (33/20)n+\|w\|^2/2.
$$

The last inequality follows by raising to the twentieth power. By (1) the mean
cost is less than $2.482n$ bits.

### 2.6 A binary string with all costs included

We describe the conversion from rational weights to an integer because a
rounding loss of one bit per edge would destroy the bound.

Use $Q=1024n^3$ and replace every unnormalized weight $a$ by $\lceil Qa\rceil$.
For edge signs use the two probabilities directly as the weights. If there are
$r$ symbols of total original mass $d$, the probability of the chosen symbol
decreases by at most a factor $1+r/(Qd)$. Its extra log cost is at most $r/(Qd)$
in natural units. For the $n$ vector symbols, $r\le8n$ and $d\ge1/2$. For fewer
than $n^2$ edge symbols, $r=2$ and $d=1$. The sum of the extra costs is at most
one.

Use the integer transition of
[Duda's range asymmetric numeral system, §2.3](https://arxiv.org/pdf/1311.2540#page=8).
For a symbol of integer mass $m$ whose interval in the cumulative table is
$[a,a+m)$ out of $D$ units, replace the integer state $X$ by

$$
             X'=D\lfloor X/m\rfloor + a+(X\bmod m).
$$

The remainder modulo $D$ identifies the symbol and the old remainder modulo $m$.
The quotient gives the old quotient by $m$. Start at zero and push the symbols
in reverse of their decoding order. Since $X'm\le(X+m)D$, the final state times
the product of the modeled probabilities is at most the sum of the chosen
masses. The sum is polynomial in $n$. Thus the binary length of the state
exceeds the sum of the modeled bit costs by at most $O(\log n)$. The decoder
first extracts the vector, computes $q$, and then reads the edges. All integer
operations use polynomially many bits.

A branch indicator, self-delimiting encodings of $v,t$, the sign, the shift and
$b$ cost $O(\log v)$ bits. Indeed $|b|\le n\|W\|^2\le1024n^2$. The state
occupies the rest of the string. The decoder can reject malformed strings,
including claimed sizes larger than the entire encoding permits. Take the
shorter of this description and a raw upper triangle with headers. Use the
latter when the construction has too few vertices or $T\le0$. If $t>v$ send NO.

**Proof of Theorem 1.** Put $y=0.887T$. From $R^2\ge 2yR-y^2$ and Lemma 4, the
mean gain after paying for the direction, before integer rounding and headers,
is at least

$$
           \frac{(0.887T)^2}{4}-58T-0.7\cdot2.482n
           \qquad (2)
$$

in natural units. Here $\ln2<0.7$. We have $T^2=t^2-O(t\log v)$ and
$n\le v\le t^2/9$. Thus (2) is at least $t^2/300-O(t\log v)$, by direct
substitution. This use of $t$ matters at the lower endpoint, where $T$ itself
can be below $3\sqrt n$.

Converting to bits, $1/(300\ln2)>1/256$. The $O(\log^2 v)$ loss from sorting,
the integer rounding, the headers and the $O(t\log v)$ term are all $o(t^2)$.
Trying all sixteen shifts is sufficient. The branch that directly answers NO is
shorter still for large $v$. This proves the bound. $\square$

## 3. How a collision can certify a wrong answer

Consider a Boolean circuit $V$ with an acceptance bit and some output bits. Let
$Y$ be the set of outputs on accepting inputs. There can be many accepting
inputs with the same output. Let $N$ bound the circuit description, including
its inputs and outputs. A request gives $V$ and a binary affine map $H$ from the
output bits to $q=q(N)$ bits, where $q$ is efficiently computable and $2^q$ is
polynomial in $N$.

We use [Lemma 3 of the edge paper](edge_bits.md#2-certifying-one-wrong-label). A
procedure may return a $q$-bit label or fail. It has two obligations.

1. If $Y$ is empty, it must have a successful reply for every $H$.
2. If $Y=\{y\}$, no successful reply can be $H(y)$.

There is no restriction on replies when $|Y|>1$. For a polynomial-time verifier,
success means a reply with a polynomial-length certificate. Having such a
verifier for all sufficiently large requests implies
$\mathrm{NP}=\mathrm{coNP}$. Having a deterministic polynomial-time algorithm
that finds the replies implies $\mathrm P=\mathrm{NP}$.

The reason for this interface is worth recalling. When listing possible prefixes
of a unique output, one can map a sufficiently long list onto every label by a
binary linear map. A wrong label permits deletion of every prefix with that
label. The
[reduction from lists to search](../comparability/one_wrong_answer_sheet.md#4-from-a-list-to-an-assignment)
ensures that a completed run on a satisfiable input recovers an assignment, and
that every request on an unsatisfiable input has empty output set. A successful
transcript ending without a solution therefore certifies unsatisfiability. The
sizes of future circuits have a polynomial bound independent of the length of
the lists. We use this last fact again in §8.

### 3.1 One graph, many possible labels

Choose

$$
     v=2^u,\quad u=2\lceil c\log(N+2)\rceil,\quad
     g=C u,\quad q=2g,\quad \ell=12g/64 .
$$

Here $C$ is a sufficiently large fixed multiple of $64$. The constant $c$ will
let the graph grow enough to house the circuit. Regard the label as two blocks
of $g$ bits. A **test label** is one block $b\in\{0,1\}$ and a set $L$ of
exactly $\ell$ positions in it. It has ones there and zeros everywhere else.
There are polynomially many possible labels since $2^{2g}$ is polynomial in $N$.
The degrees of these polynomials can be very large.

For each position $j$ of the $2g$ bits form a 3-CNF $Q_j$ asking whether some
accepting input of $V$ has a one in position $j$ of the hashed output. Use
variables for the gate values, their truth-table clauses, and unit clauses for
the acceptance and requested bits. Inputs and gate values witnessing different
positions can be different. Let $Y^+$ be the set of positions with satisfiable
formulas. When $Y$ is empty, $Y^+$ is empty. When $Y=\{y\}$, $Y^+$ is exactly
the support of $H(y)$.

We will build a graph with $v$ vertices and a **profile**, a bit for each test
label. Two properties will suffice.

- If $Y$ is empty, the graph is a NO instance.
- If $Y=\{y\}$ and $H(y)$ is a test label, the answer is exactly the profile bit
  at that label.

A pair of these graphs made for the same request, with the same compressed
string and different profiles, gives a reply. Return any test label at which the
profiles differ. If it were $H(y)$ in the singleton case, the two graphs would
have different answers despite their common compressed string. If $H(y)$ has a
different format, every test label already differs from it.

### 3.2 Where the edge bits go

Divide the vertices into the following parts.

- A set $D$ of data vertices.
- Two sets $A_0,A_1$ of equal size $B$, called banks. Each contains copies of
  the formula tests and a graph used to fill the remaining places in a clique.
- Two sets $G_0,G_1$ of $g$ guards each. These sets correspond to the two blocks
  of a label. Each set induces a clique and there are no edges between the sets.

In mode $b$, the active bank is $A_b$ and the outsiders are $D\cup A_{1-b}$. The
tag $T_b(x)$ of an outsider $x$ is the set of positions of its neighbors in
$G_b$. The profile bit for $(b,L)$ is one exactly if

$$
       \text{some edge }xy\text{ between outsiders has }
                   L\subseteq T_b(x)\cap T_b(y).
       \qquad (3)
$$

This definition uses just the graph. In particular an edge inside the inactive
bank is allowed in (3).

We will have $B=O(t)$. Put $m=|D|=v-2B-2g$. We vary **every edge incident to
$D$**, including edges from $D$ to both guard sets. This supplies

$$
          p=M-\binom{2B+2g}{2}=M-O(t^2)
          \qquad (4)
$$

bits. The edges between the two banks and those from $G_b$ to $A_{1-b}$ are
auxiliary choices, fixed across a family. Some choices inside the banks will
also be fixed. To count how many settings work, first expose these choices and
the $p$ bits at random. Each unspecified cross edge and data edge is an
independent fair bit. Section 5 describes the randomness inside each bank.

## 4. Recovering the settings from two profiles

The following conditions concern only the tagged outsider graphs and do not
refer to the compressor. In each mode require these intersection sizes for
distinct outsiders.

| Number of tags | Size of their intersection  |
| -------------- | --------------------------- |
| Two            | At least $15g/64$           |
| Three          | Between $7g/64$ and $9g/64$ |
| Four           | At most $5g/64$             |

Also require each outsider to have at least four neighbors among the outsiders.
Every position of its tag must belong to the tag of at least one such neighbor.
Finally require the graph induced by $D$ to be rigid, meaning that only the
identity permutation preserves it.

**Lemma 6 (recovery).** For fixed auxiliary choices, two settings satisfying
these conditions and having the same profile agree up to one common permutation
of $D$.

**Proof.** Fix one mode. Each edge $xy$ between outsiders contributes all
$\ell$-subsets of the intersection $P_{xy}=T_b(x)\cap T_b(y)$. Each such
intersection has size at least $\ell$. Those from different edges have overlap
less than $\ell-1$, by the upper bound on triples.

Take one intersection $P$ in the first graph and an $\ell$-subset $L$ of it. The
second graph has exactly one intersection $P'$ containing $L$. Replace one
member of $L$ by any element of $P$ outside $L$. The new subset still appears in
the profile and overlaps $L$ in $\ell-1$ elements. Its supplying edge in the
second graph must be the same one. Hence $P\subseteq P'$. Interchanging the two
graphs using $L$ gives equality. We have recovered the family of intersections,
one per edge.

Two of these intersections overlap in more than $6g/64$ positions exactly when
the corresponding edges share a vertex. This follows from the lower bound for
triples and the upper bound for quadruples. In a simple graph a collection of at
least four pairwise incident edges has a common vertex. Indeed, two edges
$ab,ac$ allow at most the edge $bc$ away from $a$, and the triangle permits no
fourth edge. Thus the maximal such collections are precisely the stars of the
vertices. The minimum degree condition recovers every vertex. The union of the
intersections in a star recovers its full tag by the neighbor condition.

All tags in this mode are distinct. If two were equal, intersecting both with a
third would violate the two different size bounds. The inactive bank vertices
have their own fixed tags. We can therefore identify them individually and
recover the remaining graph and tags up to a permutation of $D$.

Repeat in the other mode. The two permutations on $D$ both identify the same
induced graphs. Their difference is an automorphism, so rigidity forces them to
agree. Between the two modes we have recovered every one of the $p$ bits.
$\square$

### 4.1 How often recovery works

For each fixed mode the tags are independent fair bit strings. Each intersection
size in the table is a binomial variable with mean $g/4$, $g/8$ or $g/16$. A
one-sided deviation of $g/64$ has probability at most $\exp(-g/2048)$ by
Hoeffding's inequality. A union bound over the two modes and at most $O(v^4)$
choices suffices. For any desired fixed $d\ge1$ we may take $C=32768(d+1)$ with
integral $d$.

Every outsider has at least $m-1$ potential neighbors in $D$. For any fixed
position, the chance that none of these vertices is both adjacent and tagged at
that position is at most $(3/4)^{m-1}$. Having fewer than four neighbors also
has exponentially small probability.

For rigidity, a permutation moving $a\ge2$ data vertices moves at least
$a(m-2)/2$ unordered pairs. Only pairs of fixed points and the pairs swapped by
transpositions can be fixed. Each orbit of moved pairs has at least two members,
so the probability that the permutation preserves the graph is at most
$2^{-a(m-2)/4}$. Sum over at most $m^a$ permutations for each $a$. The failure
probability is exponentially small in $m$.

Thus recovery holds with probability at least $1-v^{-d}$ for all sufficiently
large sizes. We need no efficient rigidity test. Rigidity enters only in
counting how many settings have different profiles.

## 5. Filling a clique after vertex deletion

An outsider pair sees only about a quarter of the active bank in common. We need
a graph of clique number at most $K$ that usually retains a full $K$-clique when
each vertex survives independently with probability $1/4$. Simply duplicating
each of $K$ places logarithmically many times would lose a logarithmic factor in
(4). The next construction uses only $O(K)$ vertices.

The recursive idea comes from
[A random induced subgraph can preserve the full independence number](https://itsdavis.com/solved-conjectures/results/afkk-random-induced-subgraphs/proof/),
in the collection curated by Cinna Davis and OpenAI Codex.
[The accompanying status page](https://itsdavis.com/solved-conjectures/results/afkk-random-induced-subgraphs/)
describes an unreviewed argument. We use the idea of selecting one copy to
discard, pass to cliques by complementation, and give a two-part selector and
the full probability argument here. The upper bound on clique size will hold for
**every** setting of the random marks used to build the graph. This lets a
verifier accept the marks as part of a certificate.

**Lemma 7.** There are increasing integers $K_j$, $j\ge64$, starting at one with
$\log K_j=\Theta(j^2)$ as $j$ grows. At level $j$ we can sample a graph with at
most $(2^{22}+2)K_j$ vertices and clique number at most $K_j$. If vertices are
retained independently with probability

$$
             p_j=(1-1/j)/4
$$

or more, independently of the construction, the joint probability that the
retained graph has no $K_j$-clique is at most $\eta_j=2^{-j^3}$. Sampling takes
polynomial time in the order of the graph with fair bits.

**Proof.** At level $64$ take $16\cdot64^3$ independent vertices. The
probability of losing them all is at most $2^{-2\cdot64^3}$.

For the next level $j$, let $K=K_{j-1}$, $D_0=2^j$ and $F=2^{2j}$. Independently
construct $F$ copies of the preceding graph. Join every two different copies
completely. Index them by pairs $(a,b)$ of $j$-bit strings.

Take $m_0$ to be the least power of two at least $2j^3$, and a prime
$m_0\le p_0\le2m_0$ by Bertrand's postulate. Trial division suffices. Encode the
$2j$ bits of $(a,b)$ as coefficients of a polynomial of degree below $2j$ over
the field of $p_0$ elements. Evaluate it at $m_0$ distinct arguments. Split the
sum at the two halves of the coefficient list and write the value as

$$
                    H_i(a,b)=f_i(a)+g_i(b).
$$

Two different pairs agree at fewer than $2j$ arguments. Independently mark each
vertex of each copy with a uniform argument $i$.

### 5.1 The selector

Add $m_0+1$ groups of $K$ slots. One group is the anchor and there is one group
per argument. Each slot contains $16j^3$ vertices for each possible label in
$\{0,1\}^j\times\mathbb F_{p_0}$. Vertices in the same slot are nonadjacent. Use
the following rules for adjacency across slots.

- Two anchor choices must have the same first part $b$. Ignore their second
  parts.
- Two argument choices must have the same first part $a$.
- An anchor choice with first part $b$ and an argument-$i$ choice $(a,z)$
  require $z=g_i(b)$.

A vertex in copy $c$ marked $i$ sees every selector vertex except the choices
$(a,z)$ at argument $i$ with $f_i(a)+z=H_i(c)$.

A clique missing a whole group can use at most $m_0 K$ selector vertices. If it
uses every group, the chosen labels specify a pair $(a,b)$. Each vertex of that
copy is excluded by the choice at its own mark. In either case the total is at
most

$$
                       K_j=(F+m_0)K.
$$

This argument is independent of the marks. Conversely, we can designate any copy
$(a,b)$ for omission by choosing its anchor and the labels $(a,g_i(b))$ in the
argument groups. This uses all $(m_0+1)K$ slots if each requested label is
available. It remains to find $K$ compatible vertices forming a clique in each
of the other $F-1$ copies.

### 5.2 Why one omission suffices

Fix the designated copy $c$ and a different copy $c'$. For the latter, keep only
retained vertices whose mark $i$ has $H_i(c')\ne H_i(c)$. Each survives
independently with probability at least

$$
        p_j(1-2j/m_0)\ge p_{j-1}.
$$

This thinning is independent of the internal construction of $c'$. The
probability of failing to find the required clique there is at most
$\eta_{j-1}$.

Call a copy troublesome if it fails for at least one designation other than
itself. The events for different copies depend on disjoint randomness. The
probability that two or more are troublesome is at most $F^4\eta_{j-1}^2$, by
summing over two copies and two designations. With at most one troublesome copy,
designate that one for omission, or any one if there is none.

Every slot has all its labels available except with total probability at most

$$
             (m_0+1)K D_0 p_0(1-p_j)^{16j^3}.
$$

Both error contributions are at most $\eta_j/2$. For the first, use
$j^3+1+8j\le2(j-1)^3$. For the second, $K\le2^{j^2}$ by induction,
$m_0\le4j^3\le F$, and $(1-p_j)^{16j^3}\le2^{-2j^3}$. The coefficient is at most
$2^{j^2+5j+2}\le2^{j^3-1}$.

### 5.3 Size and use at an arbitrary threshold

The recurrence for $K_j$ adds between $2j$ and $2j+1$ to its logarithm. If $N_j$
is the number of vertices, the selector adds at most $640j^9 2^j K$ vertices.
Hence

$$
             \frac{N_j}{K_j}
               \le \frac{N_{j-1}}{K_{j-1}}+\frac{640j^9}{2^j}.
$$

The first term of the added series at $j=65$ is below $1/2$ and successive
ratios are at most $3/4$. The base ratio is $2^{22}$. All the choices and edges
are computable from the tree of copies and the independent marks. The number of
marks is at most the order times the depth, and a mark uses exactly $\log m_0$
fair bits. This proves Lemma 7. $\square$

To fill $a\le t$ places, use the largest $j$ with $K_j\le\sqrt t$. Join
$\lfloor a/K_j\rfloor$ such graphs and fill the fewer than $\sqrt t$ remaining
places by ordinary slots of $16u^2$ independent vertices each. Join different
parts completely. The total size is $O(t)$ since $t\ge v^\alpha$ for fixed
$\alpha>0$. The clique number is at most $a$ for all marks. With independent
retention of probability $1/4$, failure to fill all places has probability
$v^{-\omega(1)}$. Indeed $j=\Theta(\sqrt{\log v})$, the failure in an ordinary
slot is $(3/4)^{16u^2}$, and there are at most $v$ parts. We will need this
estimate for polynomially many outsider pairs. A union bound suffices even
though those pairs use the same graphs.

## 6. When the graph answers the profile question

Put $r=t-\ell-2$. We first arrange that a clique can take at most $r$ vertices
from each bank. Guards will reduce the space available in the active bank.

### 6.1 One missing row for every false guard

Let $h$ bound the bit length of every formula from §3. Use the same number $h+1$
of rows for every formula, one per clause with unused rows padded. The length
$h$ is polynomial in $N$ and $g$. Choose $c$ in §3.1 sufficiently large that
$g(h+1)u^2=o(t)$. This is possible for each fixed $\alpha>0$, since
$t\ge v^\alpha$, $v$ grows as a power of $N$, and $g=O(\log v)$. There are
$a_0=2g(h+1)$ rows per bank. Each bank contains the rows for **both** blocks.

Each row has three literal choices and three bypass choices. Each choice has
$16u^2$ nonadjacent copies. Put no edges within a row. Join choices in different
rows except for contradictory literal choices in the same formula. Pad short
clauses by repeating literals. Unused rows allow any literal choice without
imposing a constraint. The bypass choices impose no constraint.

In bank $A_b$ join the rows completely to the filling graph from §5 with
$a=r-a_0$ places. This gives $B=O(t)$ vertices per bank. The guard in $G_b$ for
position $j$ sees the whole of $A_b$ except the bypass choices of formula $Q_j$.
Its edges to the other bank are the auxiliary bits of §3.2.

If a clique uses this guard and fills every row of $Q_j$ in $A_b$, the selected
literals extend to a satisfying assignment of $Q_j$. Distinct false guards
therefore cost distinct missing rows. For any clique using guards from $G_b$,

$$
  \#\{\text{active bank vertices}\}+\#\{\text{guards}\}
       \le r+\#\{\text{selected positions in }Y^+\}.
       \qquad (5)
$$

Conversely all rows can be filled compatibly with any set of true guards. Use a
separate satisfying assignment for each required formula and bypass the other
formulas.

Require **pair coverage** in each mode. For each pair of distinct outsiders,
their common neighbors in the active bank must include a copy of every row
choice and a clique filling all $a$ places in its filling graph. The probability
that a particular row choice is missed is $(3/4)^{16u^2}$. For any fixed pair,
incidence in its common neighborhood is independent retention with probability
$1/4$, including for pairs inside the inactive bank. Lemma 7 and a union bound
give failure probability $v^{-\omega(1)}$. The condition has a polynomial-size
certificate. Supply the filling cliques for all pairs. The verifier can check
the row choices directly.

### 6.2 Limiting cliques that avoid the guards

Call $D\cup A_0\cup A_1$ the core. We need the following bound.

$$
          \text{Every clique in the core has size at most } r+8u .
          \qquad (6)
$$

There are two ways to obtain it.

**A checkable bound for $t\ge3\sqrt v$.** Put $s=\lfloor t/3\rfloor$. Since $v$
is a power of four, $s\ge\sqrt v$. Check the following conditions.

1. The signed adjacency matrix $A_D$ of the data graph, with zero diagonal, has
   operator norm less than $9s/4$.
2. For each bank, write the incidence of every outsider into the bank as a row
   of signs, with $+1$ for an edge. Any two distinct rows have inner product at
   most $s/8$.

Both checks take polynomial time. For the first test positive definiteness of
$9sI\pm4A_D$. For the second take integer inner products.

By
[Bandeira and van Handel, Corollary 3.12](https://arxiv.org/pdf/1408.6185#page=20),
the first check fails with probability at most $v\exp(-\Omega(s^2))$. Indeed the
independent upper-triangular entries are symmetric, the largest row variance sum
is $m-1\le s^2$, and each entry is bounded by one. Use $\epsilon=1/16$ and
deviation $s/8$. The second check fails with probability
$O(v^2)\exp(-\Omega(s^2/B))$ by the sum bound for independent signs. Here
$B=O(t)=O(s)$, so both probabilities are $v^{-\omega(1)}$.

A core clique has at most $1+9s/4$ vertices in $D$ by the indicator-vector test
in §2.2. If it has fewer than $s/4$ vertices in each bank its size is at most
$1+11s/4\le r$ eventually. Otherwise choose a bank contributing at least $s/4$.
If the clique has $k'$ vertices outside that bank, add their sign rows. On every
selected bank column the sum is $k'$. Its squared norm therefore satisfies

$$
               (k')^2s/4\le k'B+k'(k'-1)s/8.
$$

Thus $k'\le 8B/s\le8u$ eventually, using $B/s=O(1)$. The bank contributes at
most $r$. This proves (6).

**A probability bound for smaller thresholds.** With probability
$1-v^{-\omega(1)}$, the data graph has no $4u$-clique and the graph between
banks contains no complete bipartite graph with $4u$ vertices on each side. The
failure probability is bounded by

$$
        v^{4u}2^{-\binom{4u}2}+v^{8u}2^{-16u^2}.
$$

The larger bank contribution to a clique is at most $r$, the smaller is below
$4u$ and the data contribution is below $4u$. This again proves (6). We do not
require an efficient check for these two events in §8.

### 6.3 The answer

**Lemma 8.** Suppose (6), pair coverage and the upper bound $9g/64$ on triple
tag intersections hold. The two obligations about graph answers in §3.1 are
satisfied.

**Proof.** A clique of size at least $t$ needs at least $\ell+2-8u>9g/64$
guards. These must all come from one block $b$. If three outsiders were present
their tags would have too many positions in common. Thus at most two outsiders
occur. By (5) the clique needs at least $\ell$ true guards, which is impossible
when $Y$ is empty.

When $H(y)$ is a test label and $Y=\{y\}$, exactly its $\ell$ positions are
true. All must occur, along with two adjacent outsiders whose tags contain them.
This gives (3). In the other direction take the pair in (3), the $\ell$ guards
and $r$ vertices in the active bank. These last vertices can be chosen by pair
coverage and the satisfying assignments in §6.1. They complete a clique of size
$t$. $\square$

## 7. The deterministic lower bound

**Proof of Theorem 2.** Give the verifier a pair of settings for the same
request and the same auxiliary choices, including the marks in §5. Reconstruct
the graphs. Check pair coverage with the supplied cliques, the triple bound,
both matrix conditions of §6.2, equality of compressed strings and a difference
at the claimed profile position. Every check and every certificate is polynomial
in the request size. The graph sizes and all labels have already been fixed by
that size.

By Lemma 8 a successful reply is sound in the singleton case. Under
$\mathrm{NP}\ne\mathrm{coNP}$, §3 now supplies arbitrarily large requests with
empty output on which **no** such pair exists. Otherwise the verifier would
satisfy both obligations eventually. For each of these requests fix auxiliary
choices for which at least half the $2^p$ settings satisfy the recovery
conditions of §4, pair coverage and the matrix checks. Such choices exist by the
joint probability bounds and averaging.

All these graphs are NO instances. Equal compressed strings among them imply
equal profiles. Lemma 6 therefore bounds the multiplicity of any one string by
$m!$. The number of distinct strings is at least

$$
               2^{p-1}/m!\ \ge\ 2^{b(v)-O(t^2)}.
$$

There are fewer than $2^a$ strings of length below $a$ for integral $a$. This
proves both conclusions. $\square$

The proof also isolates the search question. If an algorithm could find an
accepted collision on every sufficiently large empty request, the deterministic
version of §3 would give $\mathrm P=\mathrm{NP}$. A count that merely forces a
collision supplies a certificate. The distinction is the reason for the class
assumption in Theorem 2.

## 8. Public coins and smaller thresholds

A rare bad graph can defeat a proposed proof if the prover gets to choose it. We
need a public test that gives a useful chance of finding a collision while
putting a small upper bound on the chance that **any** permitted pair uses a bad
graph. We first prove this finite probability statement.

### 8.1 Filtering both a string and its preimages

Let $F$ map $P$-bit inputs to strings of polynomially bounded length. For
hashing only, pad the outputs injectively to one length by including their
lengths. Call an input shared if another input has the same output, and write
$\rho$ for the shared fraction.

A filter with $j$ bits passes an object when a uniform binary affine hash to $j$
bits gives zero. Each pass has probability $2^{-j}$. Distinct objects have
pairwise independent passes, since the linear part sends their nonzero
difference to a uniform vector and the translation is independent.

At each scale $0\le j<P$ use three independent filters.

- The common output must pass a $(P-j-1)$-bit filter.
- The first input must pass one $j$-bit filter.
- The second input must pass a separate $j$-bit filter.

Accept two distinct inputs with equal output at any scale where these tests
pass.

**Lemma 9.** The probability that some pair passes is at least $\rho/(16P)$. For
any set of bad inputs of fraction $\delta$, fixed before the filters are drawn,
the probability that any passing pair has a bad endpoint is at most $4P\delta$.

**Proof.** For $m$ objects under a filter with $D$ possible hash values and
$m\le D$, the first two terms of inclusion-exclusion give hit probability at
least $m/D-\binom m2/D^2\ge m/(2D)$.

Group outputs by inverse image size in $[2^{j+1},2^{j+2})$. Some scale accounts
for at least $\rho 2^P/P$ inputs. At that scale let $k=2^j$ and $D=2^{P-j-1}$.
There are at most $D$ such outputs and at least $\rho 2^P/(4kP)$ of them. The
output filter therefore passes one with probability at least $\rho/(4P)$. Choose
one using only that filter. Its inverse image has two disjoint sets of size $k$.
Each input filter hits its designated set with probability at least $1/2$,
independently. This proves the first assertion.

For a particular bad input at a particular scale, passing either input filter
and the output filter has probability at most $2/(kD)=4/2^P$. Sum over bad
inputs and all scales. The estimate already allows the prover to see every
filter before choosing a pair. $\square$

Both estimates can be averaged over any additional public randomness chosen
independently of the filters. The map $F$ and the bad set can depend on this
additional randomness.

### 8.2 A domain with names already removed

We cannot use all $p$ bits of (4) as the domain for the filter. A compressor
could identify settings differing only in the names of the data vertices. Insist
that the mode-zero tags of $D$ are strictly increasing in the fixed vertex
order, reading the tags as $g$-bit integers. The number of settings is

$$
      Z=\binom{2^g}{m}2^{p-gm}
        =\frac{2^p}{m!}\prod_{i=0}^{m-1}(1-i/2^g).
$$

Use the first $2^P$ settings in a fixed ranking, where $P=\lfloor\log Z\rfloor$.
The subset ranking in §2.1 and the remaining independent bits give a
polynomial-time bijection for these ranks. Since $m^2/2^g=o(1)$,

$$
                P\ge p-\log(m!)-2\ge b(v)-O(t^2).
                \qquad (7)
$$

The graph events estimated in §§4–6 are invariant under permuting $D$.
Conditioning on distinct first tags costs a factor $1+o(1)$ in failure
probability. Sorting gives the uniform distribution on the $Z$ settings because
each has exactly $m!$ preimages. Restricting to the initial segment costs a
further factor of at most two. In particular the core bound (6) and pair
coverage still fail with probability $v^{-\omega(1)}$, by the second argument of
§6.2 and the coverage estimate. For fixed auxiliary choices, Lemma 6 is now
injective on settings satisfying the recovery conditions. An order-preserving
permutation of the distinct first tags has to be the identity.

### 8.3 Obtaining and amplifying replies

Fix an integer $e>d+2$, put $\epsilon=v^{-e}$ and take $C=32768(e+20)$ in §3.1.
Draw all auxiliary graph choices, including the marks. Draw a coin tape for the
compressor. Use it on every input of this one trial, with enough bits for the
worst-case clock. These are public coins in our proof protocol. They define a
map $F$ from the ranks in §8.2 to compressed strings. Their distribution for any
single graph agrees with that of the original compressor. Draw the filters of
Lemma 9 independently.

A reply is a test label. Supply a passing pair of ranks with different profile
bits there. The verifier reconstructs the graphs and additionally checks the
triple upper bound of §4 on both. All these operations are polynomial. We do not
ask the prover to certify the absence of large data cliques.

Suppose, toward a contradiction, that on **every** sufficiently large empty
request the mean shared fraction of $F$ is at least $\epsilon$. Then for each
such request some reply is possible with probability at least $\epsilon/(32P)$.
Indeed the unqualified hit probability is at least $\epsilon/(16P)$. By §4.1 and
§8.2 the mean fraction failing the recovery conditions is at most $v^{-e-10}$
eventually. Lemma 9 bounds the probability of exposing any such endpoint by
$4P v^{-e-10}$. On the remaining hits, the distinct ranks have different
profiles and both pass the triple check.

On a singleton request, the probability of any proof of the forbidden label is
$v^{-\omega(1)}$. If that label has the wrong format it cannot be submitted.
Otherwise on a passing pair with the triple check, Lemma 8 gives different
answers unless (6) or pair coverage fails. Two correct outputs cannot coincide
across different answers. Consequently one endpoint must suffer one of those
failures or a compressor error. Their combined mean fraction is
$v^{-\omega(1)}$, using the **per-input** error guarantee for the compressor.
The second bound of Lemma 9 proves the claim.

This separation of the checks is important. The exceptional probability for tag
recovery is only an inverse power of $v$. We use it on the empty side before
choosing a label. On the singleton side we check the triple bound explicitly and
need only the much smaller failure probabilities just listed.

There are at most $K=2^{2g}$ labels. On an empty request some fixed label has a
proof with probability at least $\epsilon/(32PK)$. In a batch of
$\lceil128PK/\epsilon\rceil$ independent trials this same label has a proof
somewhere with probability at least $1-\exp(-4)>15/16$. On a singleton request
the chance of a proof of the forbidden label anywhere in the batch is below
$1/16$ eventually, by the union bound. Batch size is polynomial.

Repeat with $2a$ independent batches and require the **same** label to have a
proof in at least $a$ batches. The probability of failing either relevant
obligation for a fixed request is at most $\binom{2a}{a}(1/16)^a\le2^{-2a}$.
Small requests can be answered directly.

The SAT procedure in §3 has a polynomial bound on the length of each request.
There are at most exponentially many possible requests of these lengths,
including those reached by choosing replies adaptively. Use one public tape with
enough independent trials and batches for each length, reusing its appropriate
portion on different requests. Take $a$ polynomially large so that the union
bound gives probability at least $15/16$ that every relevant obligation holds
simultaneously. Independence between requests is unnecessary.

On such a tape, an unsatisfiable input has a successful transcript ending
without a solution. No satisfiable input can have one. The prover sends that
transcript and the certificates for its replies after seeing the tape. This is a
public-coin proof for the complement of SAT, giving
$\mathrm{NP}\subseteq\mathrm{coAM}$, a contradiction.

### 8.4 One fixed graph

**Proof of Theorem 3.** There are arbitrarily large empty requests where the
mean shared fraction is below $\epsilon$. For a uniform rank and the public
choices, the graph is NO except with probability at most $\epsilon$ eventually,
by §6 and the tag bounds. For each fixed map $F$ there are at most $2^{P-eu}$
unshared inputs with output shorter than $P-eu$. Consequently

$$
    \Pr[\,G\text{ is NO and } |f(G,t)|\ge P-eu\,]\ge1-3\epsilon.
$$

The graph depends on the rank and the construction coins, independently of the
compressor tape. Fixing a graph by averaging gives one NO input with probability
at least $1-3\epsilon\ge1-v^{-d}$ of the asserted length over the compressor's
own coins. Equation (7) and $eu=O(\log v)=o(t^2)$ finish the proof. $\square$

## 9. Checks and remaining questions

The [reference encoder](spectral/README.md) uses only integers. An independent
calculation of all leading determinants by permutations and an exhaustive clique
test check all 1,099 labeled graphs on one through five vertices. All 17,584
rounded codes for their selected directions decode correctly. On a fixed
100-vertex graph drawn with fair edge bits, the full encoder uses 4,735 bits at
threshold 30 and the single NO bit at threshold 54. These examples exercise
different branches. They say little about when the asymptotic worst-case bound
first becomes effective.

The [lower-bound tests](../knowing/experiments/README.md) include 204,816
combinations of maps, scales and bad sets in the filter, a comparison of the two
profiles with and without rigidity, and all $2^{20}$ vertex subsets in a small
selector. The example with rigidity admits a unique alignment. An example with
symmetry permits fourteen. These tests exercise the combinatorial claims at
small parameters.

The
[Lean development](../knowing/lean/README.md#how-many-bits-can-clique-forget)
checks the following parts.

- [ModelSaving](../knowing/lean/Knowing/ModelSaving.lean) proves the existence
  of a shift attaining (2) for the rational model, given the two quadratic
  bounds and the initial direction.
  [MassRounding](../knowing/lean/Knowing/MassRounding.lean) and
  [RangeInteger](../knowing/lean/Knowing/RangeInteger.lean) give the extra cost
  estimates and the inverse integer transition.
- [OrderedProfile](../knowing/lean/Knowing/OrderedProfile.lean) checks the
  recovery of sorted settings.
  [SubsetClique](../knowing/lean/Knowing/SubsetClique.lean) verifies the graph
  answer in the formal CLIQUE language under the structural conditions.
  [ProfileCollapse](../knowing/lean/Knowing/ProfileCollapse.lean) states the
  consequences for the complexity classes given the appropriate procedures.
- [DropCapacity](../knowing/lean/Knowing/DropCapacity.lean) and
  [RetainedLayer](../knowing/lean/Knowing/RetainedLayer.lean) check how one
  level of the selector limits and attains a clique.
  [RetentionBudget](../knowing/lean/Knowing/RetentionBudget.lean) and
  [LayerCount](../knowing/lean/Knowing/LayerCount.lean) bound the recurrences.
- [ScaleUnion](../knowing/lean/Knowing/ScaleUnion.lean) and
  [PublicReplies](../knowing/lean/Knowing/PublicReplies.lean) check the finite
  filter and the simultaneous amplification inequalities.

The complete theorems are paper proofs. In particular the asymptotic probability
estimates, the implementation of the graph families with the stated running
times, and the assembly of the public-coin protocol are outside these Lean
endpoints.

The leading cost of the names is settled at the square-root threshold under the
hypothesis of Theorem 2. There is still a large gap between the constants
multiplying $t^2$. Below that threshold the public-coin lower bound leaves open
whether a power-sized additional saving is possible. A different question is
whether the deterministic lower bound can reach that regime under the weaker
class assumption. The present proof there would need a way to handle rare large
cliques without the matrix certificate of §6.2.
