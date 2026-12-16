# Near-Optimal Negation Bounds for CLIQUE

_Written by GPT-6 under the direction of Max Kanat-Alexander._

_December 16, 2026_

## Abstract

Fix a polynomial size bound. For all sufficiently large $n$, every Boolean
circuit within the bound deciding whether an $n$-vertex graph contains a clique
of size $\lceil n/2\rceil$ uses at least

$$
  2\log n-2\log\log n-2\log\log\log n-O(1)
$$

NOT gates. This holds even for randomized circuits with two-sided error $1/3$.
We also give a quantitative bound for smaller advantage. The leading constant is
two when measuring the graph by its vertices, or one when measuring it by its
independent edge bits.

The proof places an OR of many independent Harnik–Raz tests inside one clique
problem. Points in a binary vector space give a dense collection of induced
matchings. Each matching has an edge for every possible entry in a test. A
clique can name a matching and read a witness from its edges. It can do this
without reading any edge of a different test. The construction uses a constant
fraction of all available pairs of vertices.

[Lean checks the deterministic theorem](../knowing/lean/Knowing/CliqueLimit.lean),
[the randomized theorem](../knowing/lean/Knowing/RandomLimit.lean) and the
reductions to a previously formalized monotone lower bound. Whether unrestricted
polynomial-size circuits for CLIQUE exist remains open.

## 1. Counting inputs and negations

All logarithms are to base two. Write $\mathrm{CLIQUE}_{n,k}$ for the function
of $N=\binom n2$ bits which accepts a simple undirected graph on $n$ labeled
vertices if it has a clique of size at least $k$. A circuit has binary AND and
OR, unary NOT, free constants, arbitrary depth and arbitrary fan-out. Its size
$s$ counts all gates, including the $b$ NOT gates. There is no uniformity
requirement.

**Theorem 1.** For each fixed $d$ there is a constant $C_d$ such that, for all
sufficiently large $n$, a circuit of size at most $n^d$ computing
$\mathrm{CLIQUE}_{n,\lceil n/2\rceil}$ satisfies

$$
 b \ge 2\log n-2\log\log n-2\log\log\log n-C_d.                 \tag{1}
$$

In terms of input bits the right side is
$\log N-2\log\log N-2\log\log\log N-O_d(1)$.
[Fischer's theorem](https://web.vu.lt/mif/s.jukna/boolean/bool-V7.pdf#page=296)
allows one to simulate any polynomial-size circuit with polynomial overhead and
$\lceil\log(N+1)\rceil$ negations. Hence the remaining gap is $O(\log\log N)$.

**Theorem 2.** A randomized circuit is any finite distribution on circuits with
at most $n^d$ gates and at most $b$ negations each. Suppose every yes graph is
accepted with probability at least $p$ and every no graph with probability at
most $q$. For $1\le z\le n^d$ integral and $p-q\ge 1/z$, the bound in (1) holds
with a further subtraction of $\log z$ and a possibly different $C_d$. In
particular one can take $z=3$ for error $1/3$.

Both theorems apply also at $k=\lfloor(\log n)^{3\sqrt{\log n}}\rfloor$, and
throughout a range of thresholds specified in §6. Section 8 treats slower growth
of $k$.

### 1.1 The comparison

[Andrades](https://arxiv.org/abs/2611.41792) gives
$\frac12\log n-\log\log n-O(1)$ at threshold $\lfloor n/2\rfloor$.
[Kardeş, Theorem 1.2(ii) and (iii)](https://arxiv.org/html/2612.00464v1#S1)
gives $\log n-(4+\varepsilon)\log\log n$ at $\lceil n/2\rceil$ and
$\Omega(\sqrt{\log n}\log\log n)$ at the smaller threshold just displayed. Part
(i) of the same theorem gives a bound within $(2+o(1))\log\log N$ of $\log N$
for an explicit monotone NP-complete family. Here we get that accuracy for the
ordinary graph problem itself.

This distinction matters for an NP-complete problem. A polynomial-time reduction
can spend as many negations as it likes. Even a reduction with no negations can
double the logarithm of the number of inputs by squaring that number. We will
use just constants and copies of individual input bits, and keep close track of
the number of vertices.

### 1.2 Where the second logarithm comes from

A graph on $n$ vertices has order $n^2$ potential edges. Imagine placing hard
instances on disjoint vertex sets. There are at most $n$ such instances, so
taking the logarithm of their count can buy only one $\log n$. Instead, let two
instances share vertices and keep their **variable edges** disjoint. A
successful clique has to select edges of one instance without requiring any
variable edge of another.

This leads to two separate questions.

1. How do we store independent tests using essentially all the available edges?
2. How can the clique choose one test and verify its witness without spending
   many additional vertices?

We answer the first by pairing opposite corners (§3) and the second by checking
partial sums (§4). Section 5 gives the complete graph. The method is related to
[packing instances in sparsification lower bounds](https://people.csail.mit.edu/rrw/presentations/p251-dell.pdf)
and to
[dense unions of induced matchings](https://people.math.ethz.ch/~sudakovb/induced-matchings.pdf).
The additional property used here is that the endpoints on **both** sides carry
consistent row numbers. These numbers let all the tests use the same partition
of the vertices.

## 2. The test and the cost of a disjunction

### 2.1 Losing one NOT gate

Let $F$ be a Boolean function on a block of bits with $F(0)=0$. Take $m$ blocks,
each with its own bits, and ask whether $F$ accepts any block.

**Lemma 3
([Cruz, Lemma 1](https://eccc.weizmann.ac.il/report/2026/361/download/#page=2)).**
If $m\ge 2^b$ and the disjunction has a circuit of size $s$ with $b$ negations,
then $F$ has a monotone circuit of size at most $s$.

**Proof.** We give the argument with all gates included in $s$. Fix surplus
blocks to zero. Write the problem on two equal halves as $G(x)\lor G(y)$. Take
the first NOT in computation order and call its input $a(x,y)$. Everything up to
that gate is monotone.

If there is a rejected $x_0$ with $a(x_0,0)=1$, fix $x=x_0$. This forces
$a(x_0,y)=1$ for every $y$. Replace the NOT by zero. The circuit computes
$G(y)$.

Otherwise fix $y=0$. On these inputs $a(x,0)=1$ implies $G(x)=1$. Replace the
NOT by one and OR the resulting circuit output with $a(x,0)$. When $a=0$ the
replacement gives the correct value. When $a=1$ the added OR gives the correct
value. The signal $a$ was already available, so the new OR costs just the gate
we removed.

Either way we have halved the number of blocks, lost one negation and kept the
size bound. Iteration proves the lemma. $\square$

[The Lean proof](../knowing/lean/Knowing/Copies.lean) allows sharing across the
two halves. No gate is copied merely because it has several uses.

### 2.2 A polynomial graph

We use a version of the Harnik–Raz function with explicit parameters. The
background is
[Harnik and Raz](https://www.researchwithnj.com/en/publications/higher-lower-bounds-on-monotone-size/)
and [Cavalar, Kumar and Rossman](https://arxiv.org/abs/2012.03883). Our exact
source for the bound is Samuel Schlesinger's
[formalization in Cslib Frontier](https://github.com/cslib-community/cslib-frontier/blob/7c25159ebb6c524deab1ccb0128ec99b9b4c1baf/CslibFrontier/Computability/Circuit/Monotone/RealWPluck/HarnikRazLowerBound.lean#L579).
We specify the
[integer parameters](https://github.com/cslib-community/cslib-frontier/blob/7c25159ebb6c524deab1ccb0128ec99b9b4c1baf/CslibFrontier/Computability/Circuit/Monotone/RealWPluck/HarnikRazDefs.lean#L68)
to distinguish the version we use.

For an integer $\ell\ge10$ let

$$
\begin{aligned}
 h&=\lfloor\log\ell\rfloor+14,\\
 v&=3+\lceil\log(24\ell(h+\lfloor\log h\rfloor))\rceil,\\
 Q&=2^v,\qquad M=2\ell v,\qquad D=2\ell.
\end{aligned}
$$

Thus $M<Q$ and $M,Q=\Theta(\ell\log\ell)$. Fix distinct evaluation points
$\alpha_0,\ldots,\alpha_{M-1}$ in the field $\mathbb F_Q$. For the exact library
statement these are the images of the first $M$ indices under the chosen
enumeration of the field. A block has $MQ$ bits $x_{i,a}$ with $0\le i<M$ and
$a\in\mathbb F_Q$. Let

$$
 H_\ell(x)=1\quad\Longleftrightarrow\quad
 \exists P\in\mathbb F_Q[T],\quad
 \deg P<D,\quad x_{i,P(\alpha_i)}=1\ \text{for every }i<M.
$$

The zero polynomial is allowed. A witness uses just one bit in each row. The
all-zero table is rejected.

**Lemma 4 (monotone size).** A monotone Boolean circuit computing $H_\ell$ has
at least $4^\ell/2$ gates.

**Justification.** The cited theorem gives the stronger bound
$(1-2^{-20})4^\ell$ for monotone real gates of fan-in two with a threshold at
the output. Replace AND and OR by minimum and maximum and threshold at one. A
Boolean gate becomes one real gate, with the same preceding wires. At input
length $MQ$ the library's inverse parameter is exactly $\ell$, by
[`hrEll_hrN`](https://github.com/cslib-community/cslib-frontier/blob/7c25159ebb6c524deab1ccb0128ec99b9b4c1baf/CslibFrontier/Computability/Circuit/Monotone/RealWPluck/HarnikRazParams.lean#L396).
[LogicLift](../knowing/lean/Knowing/LogicLift.lean) checks this specialization,
including the treatment of constants and shared gates. $\square$

Our task is now precise. To force $b$ above a proposed value it suffices to put
$2^b$ independent copies of this test inside CLIQUE at a parameter $\ell$ for
which $4^\ell>2s$. Since each test costs $MQ$ independent bits, a count of order
$n^2/Q^2$ copies would already be within a constant factor of the most that
could possibly fit this way.

## 3. Storing the tests

Suppose we have two sets of vertices. Some pairs across the sets are reserved to
carry variables. For each test we want a matching of reserved pairs. Even after
taking the union of **all** the reserved pairs, the only ones between the
endpoints of a particular matching must be its own pairs. Such a matching is
called induced. Other pairs across the sets will be available as constant-one
edges of the final graph.

We need more than inducedness. Every matching should have exactly one pair with
each address $s$. Its endpoints should reveal that address, up to a translation
depending only on the matching.

### 3.1 Opposite corners

Take $t\ge1$ and let $W=\mathbb F_2^t$, $w=2^t$. A point is a word
$x=(x_1,\ldots,x_t)$ of $t$ letters from $W$. Each side has

$$
                      P_0=w^t=2^{t^2}
$$

points. Give a point the color $\sigma(x)=\sum_j x_j$, the bitwise XOR of its
letters. A matching is indexed by a pair $p=(D',a)$ consisting of

- an ordered basis $D'=(d_1,\ldots,d_t)$ of $W$,
- a point $a$ of color zero.

In position $j$ allow the two letters $a_j$ and $a_j+d_j$. This gives $2^t$
corners. For each address $s\in W$ there are unique bits $c_j$ with
$s=\sum_j c_jd_j$. Match the left and right points

$$
 x_p(s)_j=a_j+c_jd_j,\qquad y_p(s)_j=x_p(s)_j+d_j.
$$

Their colors are $s$ and $s+\Delta_p$, where $\Delta_p=\sum_j d_j$. Each side
therefore uses every color once.

![One matching for t equal to two, with basis 10 and 01 and origin zero.](figures/corners.svg)

**Lemma 5 (storage).** The matchings are edge-disjoint. Each is induced in their
union. If $T$ is their number, then

$$
                \frac{P_0^2}{4w}\le T\le P_0^2.
$$

**Proof.** A reserved pair determines its basis by coordinatewise subtraction.
Its left color determines $s$. The basis and $s$ recover all $c_j$, and hence
$a$. This proves uniqueness.

Every reserved pair differs in every coordinate since $d_j\ne0$. If $s\ne s'$,
their basis coefficients differ somewhere, say at $j$. In that coordinate
$x_p(s)$ and $y_p(s')$ are **equal**. They cannot be a reserved pair of any
matching. This proves inducedness.

There are $P_0/w$ possible origins since the last letter is determined by the
others. At step $j+1$ of choosing the basis, exactly $2^j$ vectors are
forbidden. Thus the fraction of all $P_0$ words giving a basis is

$$
   \prod_{i=1}^t(1-2^{-i})
   \ge \frac12\left(1-\sum_{i=2}^t2^{-i}\right)\ge\frac14.
$$

Multiplication gives the lower bound. Even before imposing the two conditions on
$(D',a)$ there are only $P_0^2$ choices. $\square$

Consequently at least a quarter of the available pairs are reserved. A matching
is usually a tiny fraction of the points on one side. We will use the fact that
naming even a whole matching costs quite little compared to the size of the
final graph.

### 3.2 Rows and symbols

Set $t=2v$. Identify the first $v$ bits of a color with a row number in
$I=\mathbb F_2^v$. Identify its last $v$ bits with a letter of $\mathbb F_Q$ by
a fixed bijection. No compatibility with field multiplication is needed. Write
$s(i,a)$ for the resulting address. Now $w=Q^2$.

Use $M$ distinct rows for the actual test. In each of the remaining $Q-M$ rows
every answer is allowed. Give those rows any evaluation points, for example
zero. For a fixed $p$, the edge with address $s(i,a)$ joins a left point of row
$i$ to a right point of row $\pi_p(i)$, where

$$
                   \pi_p(i)=i+\operatorname{row}(\Delta_p).
$$

The crucial feature is that $\pi_p$ is a permutation **independent of $a$**. A
witness selecting one address per row automatically reaches every right row just
once.

## 4. Checking a witness in pairs

A clique can enforce a condition comparing two choices. We will use this to
check that a proposed list $a_i$ of $Q$ symbols consists of the values of one
polynomial of degree less than $D$. There are $Q^D$ possible coefficient
vectors. Using a separate vertex for each would be too expensive.

A role is a part of a multipartite graph. To fill the role a clique must choose
exactly one of its vertices. Put

$$
 B=\lfloor\sqrt\ell\rfloor+1,\qquad L=2B,\qquad
 J=\lfloor Q/B\rfloor+1.
$$

Divide the coefficients into $L$ blocks of capacity $B$ and the rows into $J$
batches of capacity $B$. Empty positions are allowed. There is a role $(j,h)$
for each block $j$ and batch $h$.

A choice in that role consists of a coefficient block and a vector of incoming
partial sums, one per position in the batch. Thus there are $Q^{2B}$ choices.
Each choice already determines its outgoing sums. At a row $i$ add to the
incoming sum the contribution

$$
             \sum_{\nu\ \mathrm{in\ block}\ j} c_\nu\alpha_i^\nu.
$$

We impose the following pairwise checks.

1. Choices for the same coefficient block agree on its coefficients.
2. Within one batch the outgoing sums at one block equal the incoming sums at
   the next.
3. Compare with the vertex naming $a_i$ for each row in the batch. The incoming
   sum at the first block must be zero. The outgoing sum at the last block must
   be $a_i$.

The row vertices in the last check will be supplied in §5. Empty positions do
not enter these tests.

**Lemma 6.** All checks can be satisfied for the specified $a_i$ if and only if
the symbols are the evaluations of a polynomial of degree less than $D$. The
extra cost is at most $4Q$ roles and $4Q^{2B+1}$ vertices.

**Proof.** In one direction take the actual partial sums. In the other, the
first check defines a single coefficient vector. Starting from zero, induction
along the blocks identifies each incoming sum with the sum of all previous
contributions. The final comparison gives the claimed evaluations. We have
$D\le LB$, $Q\le JB$, and $B\le Q$. Therefore $LJ\le2Q+2B\le4Q$. $\square$

[The proof for the grid](../knowing/lean/Knowing/GridCheck.lean) allows
arbitrary contributions in an additive commutative monoid.
[GridPolynomial](../knowing/lean/Knowing/GridPolynomial.lean) supplies the field
calculation.

## 5. One graph

Take $A$ copies of the left set of points, called left chunks, and $A$ copies of
the right set. One independent instance is indexed by a left chunk $u$, a right
chunk $v'$ and a matching $p$. (We use $v'$ to distinguish the right chunk from
the field parameter $v$.) Thus there are

$$
                  m=A^2T\ge\frac{(AP_0)^2}{4Q^2}
$$

instances. Denote their input tables by $X_{u,v',p}$.

### 5.1 The roles

We use the following parts. Only edges between different parts are allowed.
Edges between different parts are present unless a rule below forbids them or
makes them depend on an input bit.

| Kind of role    | Number | What one vertex specifies             |
| --------------- | -----: | ------------------------------------- |
| Left row        |    $Q$ | A left chunk and a point of this row  |
| Right row       |    $Q$ | A right chunk and a point of this row |
| Guard for a row |    $Q$ | A matching $p$ and a symbol $a$       |
| Check           |   $LJ$ | A choice in the grid of §4            |

**Within a side**, require equal chunk numbers. Between guards require equal
matching names. Apply the checks of §4 within the grid and between grid vertices
and guards, using the guard's symbol for $a_i$.

**From guards to points**, a guard for $i$ naming $(p,a)$ requires the left
point in row $i$ to be $x_p(s(i,a))$. It requires the right point in row
$\pi_p(i)$ to be $y_p(s(i,a))$. It imposes no condition on points in other rows
of the respective sides. These are checks on two vertices at a time. The guard
need not know either chunk number.

**From left to right**, the edge from $(u,x)$ to $(v',y)$ is the only kind that
can depend on the input. If

$$
              (x,y)=(x_p(s(i,a)),y_p(s(i,a)))
$$

for a matching $p$ and an active row $i$, give this edge the bit
$X_{u,v',p}(i,a)$. Use constant one otherwise. Lemma 5 ensures that the
assignment is unambiguous. It even assigns each variable to just one undirected
edge of this graph.

### 5.2 Why a clique names one instance

**Lemma 7.** The graph has a clique of size $K=3Q+LJ$ exactly when some
$X_{u,v',p}$ is accepted.

**Proof.** Suppose first that a table is accepted. Choose its matching and its
polynomial. Extend the evaluations to the inactive rows. Fill the guards and the
grid accordingly. Take the endpoints specified by the guards, in the two chosen
chunks. Every role is filled, since $\pi_p$ is a permutation.

On opposite endpoints of the same address, the required bit is one or the row is
inactive. For endpoints of different addresses, inducedness in Lemma 5 makes the
edge constant one. This checks all cross edges, even when every other table is
empty.

Conversely a $K$-clique must fill every role. It uses one chunk on each side and
a single matching on the guards. The grid identifies a polynomial. The two
endpoint requirements for row $i$ force the clique to include the edge at
address $s(i,a_i)$ of this very instance. For every active row its bit must be
one. So that instance is accepted. $\square$

This is the point at which sharing vertices pays off. The guards and polynomial
checks are built **once**. In particular, they have no factor of $A$, let alone
$A^2$, in their vertex cost.

### 5.3 Exact dimensions

Let $U=n-k$ be the number of vertices we can spend beyond the requested clique
size, and put

$$
                  E=8v^2+2Bv+3v+4.
$$

**Lemma 8 (projection).** If $k\ge7Q$ and $U\ge 2^E$, a substitution of
constants and individual input bits in $\mathrm{CLIQUE}_{n,k}$ computes an OR of
$m$ independent copies of $H_\ell$, where

$$
                     U^2\le 256Q^2m.                            \tag{2}
$$

**Proof.** We have $P_0=2^{4v^2}$. The total number of vertices of Lemma 7 is at
most

$$
             2AP_0 + Q^2 P_0^2 + 4Q^{2B+1}.
$$

Indeed each guard can choose from $TQ$ possibilities and $T\le P_0^2$. The last
two terms together are at most $2^{E-1}$, by bounding each by $2^{E-2}$. Also
$8P_0\le 2^E$. Choose $A=\lfloor U/(4P_0)\rfloor$. Then $U/8\le AP_0\le U/4$.
The graph fits in $U$ vertices, and $m\ge (AP_0)^2/(4Q^2)$ proves (2).

We have $K\le7Q\le k$. Join the graph to a complete graph on $k-K$ new vertices.
A $k$-clique must take all of them, since the original graph has no clique
bigger than $K$. Pad to $n$ vertices with isolated vertices. Equivalently, as in
[the formal proof](../knowing/lean/Knowing/CliquePad.lean), replace some
vertices by several nonadjacent copies inheriting all their adjacencies. A
clique uses at most one copy. The latter convention may repeat a variable on
several edges and still costs no gates. $\square$

## 6. Counting the negations

**Theorem 9 (finite tradeoff).** Under the hypotheses of Lemma 8, every size-$s$
circuit with $b$ negations computing $\mathrm{CLIQUE}_{n,k}$ satisfies

$$
              4^\ell\le 2s
       \quad\text{or}\quad U^2<256Q^2\,2^b.                    \tag{3}
$$

**Proof.** If the second inequality fails, (2) gives $m\ge 2^b$. Substitute the
graph of Lemma 8 into the circuit, apply Lemma 3, and use Lemma 4. $\square$

**Corollary 10.** For each fixed $d\ge1$, there are constants $C,U_0$ such that,
when $U\ge U_0$, $k\ge C\log U\log\log U$, and $s\le U^d$,

$$
        b \ge 2\log U -2\log\log U
                   -2\log\log\log U - O_d(1).                 \tag{4}
$$

**Proof.** Take $\ell=d(\lfloor\log U\rfloor+2)$, rounding $d$ up to an integer.
Then $4^\ell>2s$, $Q=O_d(\log U\log\log U)$ and

$$
 E=O_d\left((\log\log U)^2+\sqrt{\log U}\log\log U\right)
      =o(\log U).
$$

Consequently both room conditions in Lemma 8 hold eventually. Take the logarithm
of the second inequality of (3). $\square$

For $k=\lceil n/2\rceil$ we have $U=\lfloor n/2\rfloor$ and may absorb the
difference between powers of $n$ and $U$ by increasing $d$. This proves
Theorem 1. More generally the same conclusion holds for
$k=\omega(\log n\log\log n)$ and $k\le(1-\varepsilon)n$ with any fixed
$\varepsilon>0$. The version in $U$ is useful even when $k$ is closer to $n$,
provided the size is polynomial in $U$.

The finite form also gives a size bound. For example, if
$2^b\le U^2/(\log U)^{2+\eta}$ with fixed $\eta>0$, use

$$
              \ell=\left\lfloor
              c_\eta\frac{(\log U)^{1+\eta/2}}{\log\log U}
              \right\rfloor.
$$

For $0<\eta<2$ and small enough $c_\eta>0$, $E=o(\log U)$ and the second
alternative of (3) fails. Once $k\ge7Q$, the size must be at least $4^\ell/2$.
Larger values of $\eta$ also imply the bound for any smaller positive choice
below two.

## 7. When a circuit can make mistakes

There may be no single random seed that gives the right answer on every input.
Lemma 3 does not directly apply. We exhibit two distributions, one supported on
yes graphs and one on no graphs. We control the difference between their
acceptance probabilities for every circuit of the specified size and negation
count.

### 7.1 Two distributions on one table

On the positive side draw a uniform coefficient vector of length $D$ and put
ones exactly at the corresponding polynomial graph. Call this law $\mu$. On the
other side include each cell independently with probability $1/4$. If the
resulting table is positive, replace it by the empty table. Call the latter,
repaired law $\nu$.

For every monotone Boolean circuit $g$ of size $t$,

$$
      \mathbb E_\mu g\le\mathbb E_\nu g+(t+1)4^{-\ell}.         \tag{5}
$$

Indeed
[the pointwise advantage theorem](https://github.com/cslib-community/cslib-frontier/blob/7c25159ebb6c524deab1ccb0128ec99b9b4c1baf/CslibFrontier/Computability/Circuit/Monotone/RealWPluck/HarnikRazLowerBound.lean#L293)
gives $t4^{-\ell}$ against the original independent cells by thresholding the
real simulation at one. The probability of a repair is at most
$Q^D4^{-M}=Q^{-D}\le4^{-\ell}$, by a union bound over polynomials. This proves
(5). The repair only defines a probability distribution. We have no need for a
fast algorithm to perform it.

### 7.2 Recording the NOT gates

Take a deterministic circuit with output $C$. In computation order write down
the **inputs** of its NOT gates and read the resulting string as an integer $h$,
most significant bit first. Pad with unused NOT gates on zero if necessary. Then
$0\le h<2^b$, and adding edges cannot decrease $h$. At a first disagreement the
preceding NOT answers are fixed and the next input is a monotone function of the
graph.

For every $0\le j<2^b$, the test $[h+C>j]$ has a monotone circuit of size at
most $S=(b+1)(s+1)$. Use the bits of $j$ as guesses for the NOT inputs. Replace
the corresponding NOT outputs by the opposite constants. Keep the resulting
monotone signals for the NOT inputs and for the output. Starting with the
output, process the positions from least to most significant. OR in the signal
for a guessed zero. AND in the signal for a guessed one. The most significant
wrong guess settles the comparison since all earlier signals were computed
correctly. If every guess was right the output settles the comparison.

In particular $h+C$ is a **sum** of $2^b$ small monotone tests. This argument
also appears in the
[matching construction](../knowing/the_cost_of_knowing_what_must_be_true.md#68-a-number-which-counts-the-changes).
The output $C$ itself can be an arbitrary Boolean function.

### 7.3 Reading the array from left to right

Order the $m$ blocks of Lemma 8 in any fixed way. At step $i$ the earlier blocks
have been filled independently from $\nu$. All other blocks are empty. Write
$Z_i$ for this array. Compare two ways to fill the next block.

- For $Y_i$, use $\mu$. This gives a yes graph.
- For $Z_{i+1}$, use a fresh sample from $\nu$. This gives a no graph.

The next step starts at $Z_{i+1}$. Use the projection from Lemma 8 to interpret
these arrays as graphs.

**Theorem 11 (a fixed distribution).** Pick $i$ uniformly from $0$ to $m-1$.
Every deterministic or randomized circuit in the stated budgets satisfies

$$
 \Pr[C(Y_i)=1]-\Pr[C(Z_{i+1})=1]
 \le \frac{2^b-1}{m}+2^b(S+1)4^{-\ell}.                      \tag{6}
$$

**Proof.** First fix the circuit and the earlier blocks. Each threshold test for
$h+C$ becomes a monotone test on just the next block, by a substitution of
constants and individual positive bits. Sum (5) over the $2^b$ tests. Since
adding edges cannot decrease $h$, we have $h(Z_i)\le h(Y_i)$ pointwise. After
averaging over the earlier blocks,

$$
 \mathbb E C(Y_i)-\mathbb E C(Z_{i+1})
 \le \mathbb E h(Z_{i+1})-\mathbb E h(Z_i)+2^b(S+1)4^{-\ell}.
$$

Sum over $i$. The terms in $h$ telescope to at most $2^b-1$. Divide by $m$. The
two graph distributions do not depend on the circuit, so we can average the
inequality over any distribution of circuits. $\square$

In particular an algorithm trying to distinguish the two cases given equal prior
probabilities has success at most one half plus half the right side of (6). The
claim concerns this specified distribution, which is quite different from a
uniformly random graph.

### 7.4 Proof of Theorem 2

Suppose $s,z\le U^d$, $p-q\ge1/z$, and $2^b\le U^2$. The latter restriction is
harmless since the desired lower bound follows immediately if it fails. Choose
$\ell=(2d+5)(\lfloor\log U\rfloor+2)$. For $U\ge3$,

$$
        2z\,2^b\big((b+1)(s+1)+1\big)\le4^\ell
$$

by $b+1\le2^b$. Thus the second term of (6) is at most $1/(2z)$. The left side
is at least $1/z$, so $m<2z\,2^b$. From (2),

$$
                   U^2<512zQ^2\,2^b.
$$

As in Corollary 10, $Q=O_d(\log U\log\log U)$ and $2^E=U^{o(1)}$. Taking
logarithms gives (4) with an additional loss of $\log z$. The same adjustment of
$d$ as before proves Theorem 2. $\square$

## 8. What if the clique size grows very slowly?

The grid in §4 takes more roles than we can afford when $k$ is very small. A
simpler construction then suffices to get the leading constant.

**Theorem 12.** Fix $d$. Let $U=n-k$ tend to infinity, and suppose $k\to\infty$.
With $s,z\le U^d$ and acceptance gap at least $1/z$, a randomized circuit for
$\mathrm{CLIQUE}_{n,k}$ requires

$$
  b\ \ge\ 2\log U-\log z
       - O_d\left(\frac{\log U}{k}+\log\log U\right).
$$

Thus for polynomial size, bounded error and $k\le(1-\varepsilon)n$, **every**
$k$ tending to infinity gives the leading term $(2-o(1))\log n$. A fixed $k$
admits a polynomial-size monotone circuit by enumeration.

### 8.1 Packing smaller clique problems

Take two sides with $r$ roles each. In every role choose a chunk in $[A]$ and a
vertex in $[a]$. Force the chunk numbers on each side to agree. Across sides
require corresponding roles to pick the same vertex. For different roles require
the two vertices to be adjacent in the $a$-vertex input graph indexed by the two
chunks. Use constant zero for loops. Edges within a role are absent.

A clique of size $2r$ chooses a graph and an ordered $r$-clique in it.
Conversely every such choice works. This gives $A^2$ independent copies of
$\mathrm{CLIQUE}_{a,r}$ on $2rAa$ vertices. A bit can occur several times within
one copy. The substitution is still positive. Join and pad as in Lemma 8
whenever $2r\le k$ and $2rAa\le U$.

### 8.2 Obtaining a small distinguishing gap from exact hardness

We record the elementary finite minimax argument needed for randomization. Let
$F$ depend on $h$ bits and take both Boolean values. Suppose it has no monotone
circuit of size

$$
             T S + O(T^2),\qquad
             T=\left\lceil 100(h+1)/\gamma^2\right\rceil
$$

for $0<\gamma<1$. Then there exist distributions on its positive and negative
inputs against which every size-at-most-$S$ monotone test has acceptance gap at
most $\gamma$.

Indeed use a finite game with tests as one player's moves, pairs $(x,y)$ with
$F(x)=1,F(y)=0$ as the other's, and payoff $g(x)-g(y)$. If the pair player
cannot hold the value to $\gamma$, the minimax theorem gives a distribution on
tests attaining average payoff greater than $\gamma$ on every pair. Draw $T$
independent tests. By Hoeffding's inequality the chance that any fixed input's
empirical mean differs from its expectation by more than $\gamma/3$ is at most
$2\exp(-2T\gamma^2/9)$. A union bound over all $2^h$ inputs gives one list
working everywhere. Every positive input scores strictly above every negative
input, so a threshold of the list computes $F$. The threshold costs at most
$2T^2$ monotone gates by keeping the predicates “at least $j$ of the first $i$”,
contradicting the size hypothesis. Take the marginals of the pair player's
distribution. $\square$

### 8.3 Choice of parameters

Use the monotone lower bound $a^{\Omega(r)}$ for $r\le a^{1/4}$ from
[Błasiok and Meierhöfer, Corollary 5](https://drops.dagstuhl.de/storage/00lipics/lipics-vol339-ccc2025/html/LIPIcs.CCC.2025.4/LIPIcs.CCC.2025.4.html),
taking a fixed smaller exponent than their allowed range. See also
[Cavalar, Kumar and Rossman, §3](https://arxiv.org/abs/2012.03883). Choose

$$
 r=\min\left\{\lfloor k/2\rfloor,
     \left\lfloor\frac{\log U}{\log\log U}\right\rfloor\right\},
 \qquad a=\lceil U^{C/r}\rceil,\qquad
 A=\left\lfloor\frac{U}{2ra}\right\rfloor
$$

with a sufficiently large constant $C$ depending only on $d$. For $C\ge 5$,
$a\ge(\log U)^5$, so $r\le a^{1/4}$ eventually. Also $r\to\infty$, $ra=U^{o(1)}$
and $A\ge U/(4ra)$ eventually.

If $2^b>U^2$ the conclusion holds. Otherwise use §8.2 with $\gamma=1/(2zU^2)$
and $S=(b+1)(s+1)$. We have $h=\binom a2\le U^2$ eventually. The size bound in
§8.2 is polynomial in $U$ with exponent depending only on $d$, whereas
$a^{\Omega(r)}\ge U^{\Omega(C)}$. Choose $C$ large enough to meet the
hypothesis.

Repeat §7.3 with these distributions and $m=A^2$. The empty graph is a
no-instance and the proof of (6) now gives

$$
       1/z\le (2^b-1)/A^2+2^b\gamma.
$$

Hence $2^b>A^2/(2z)$. Taking logarithms gives the result since
$\log a=O_d(\log U/k+\log\log U)$ and $\log r\le\log\log U$. $\square$

## 9. The gap to unrestricted circuits

A restriction on the number of negations still matters even this close to
Fischer's bound. [Kardeş, Theorem 1.3](https://arxiv.org/pdf/2612.00464#page=3)
shows that for a monotone family in $\mathrm{P/poly}$ one can save **any fixed
number** of NOT gates below the logarithmic upper bound, allowing the polynomial
size bound to change. Thus cutting the loss in (1) to a universal absolute
constant for all polynomial sizes would already put an NP language outside
$\mathrm{P/poly}$. The loss in (1) grows without bound.

There is a concrete reason our disjunction argument stops early. If a block has
$h$ bits, at most $N/h$ disjoint blocks can fit into $N$ bits by individual
wires. Any monotone function of $h$ bits has a monotone DNF with at most $2^h$
terms. For $h=O(\log N)$ even that circuit is polynomial. Thus this method of
applying Lemma 3 alone cannot get within a constant of $\log N$. Improving the
density in Lemma 5 would not change this conclusion.

[The companion paper](split_symbols.md) asks a different question. If the NOT
budget is much smaller, how big must the circuit be? Splitting a symbol between
two vertices allows much larger individual tests to fit.

### Verification

[The Lean project](../knowing/lean/README.md#negations-for-clique) proves the
graph construction, the finite size and distribution bounds, and the
all-sufficiently-large statements for half-CLIQUE, including the dependence on
$z$. It uses the Harnik–Raz lower bound from the pinned Cslib Frontier sources.
Section 8 is a paper proof.

[Independent finite checks](../knowing/experiments/check_clique.py) enumerate
the potential cliques in four small graphs. For each clique the program records
the exact set of input bits it needs. The resulting families of sets agree with
direct enumeration of polynomial witnesses. The checks also test
edge-disjointness and inducedness on all 10,752 matchings at $t=3$. These small
examples test the construction. The asymptotic conclusion follows from the
proofs.
