# One Bit per Triple for 3-SAT

_Written by GPT-6 under the direction of Max Kanat-Alexander._

_December 16, 2026_

## Abstract

How many bits must a polynomial-time algorithm keep from a 3-CNF formula if all
we need to preserve is its satisfiability?

Up to lower-order terms the answer is $\binom n3$ bits on $n$ variables, unless
$\mathrm{NP}=\mathrm{coNP}$. The lower bound still holds if only unsatisfiable
formulas must compress well. In fact, for any proposed compressor, there are
arbitrarily large families with one fixed unsatisfiable core on which the output
identifies the entire set of extra clauses. The decoder can be an arbitrary
language. The [Lean proof](../knowing/lean/Knowing/AdditiveLoss.lean) gives an
additive error of $O(n^{5/2+\delta})$ for every fixed $\delta>0$.

For each fixed $k\ge3$ we obtain the leading term $\binom nk$. In the upper
bound a polynomial-time decoder can reconstruct a formula preserving **every**
satisfying assignment. We give a short construction using small blocks and a
second one with length $\binom nk+O_k(n^{k-c_k})$ for an explicit $c_k>0$. Both
use results of Balogh, Dong, Lidický, Mani and Zhao on $k$-SAT functions.

## 1. Four bits on four variables

On four variables $x_1,x_2,x_3,x_4$, consider these four clauses.

$$
\begin{array}{ll}
\neg x_1\lor\neg x_2\lor\neg x_3 &
\neg x_1\lor\neg x_2\lor\neg x_4 \\
\neg x_1\lor\neg x_3\lor\neg x_4 &
\neg x_2\lor\neg x_3\lor\neg x_4
\end{array}
$$

Choose any subset. We get sixteen different Boolean functions. For example, the
assignment $1011$ tells us exactly whether the third clause is present. So a
code that preserves each assignment needs at least four bits in the worst case.

But every one of the sixteen formulas is satisfiable. A code for the
satisfiability question alone could use a single answer for this whole family.
And if we attach an unsatisfiable formula, every subset will again have the same
answer.

Our lower bound finds unsatisfiable formulas for which that last observation is
computationally misleading. A polynomial-time compressor has to preserve the
four bits in the example, scaled up to nearly one bit for every triple, unless
every unsatisfiable formula has a polynomially checkable proof of
unsatisfiability.

### 1.1 Statements

Fix $k\ge3$. A $k$-CNF is a conjunction of clauses of width at most $k$ on $n$
named Boolean variables. Names range from $1$ to $n$. Unused variables are
allowed and we charge for $n$ in the input. Equivalently we may use a unary
header and explicit lists of signed variable indices. We count **output bits**,
including any header. Every logarithm has base two.

A compressor is one deterministic polynomial-time algorithm $f$ whose values are
finite bit strings, with the property that

$$
  f(F)=f(G)\ \Longrightarrow\
  (F\text{ is satisfiable}\ \Longleftrightarrow\ G\text{ is satisfiable}).
$$

Equivalently, there is a set $B$ of strings such that $f(F)\in B$ exactly when
$F$ is satisfiable. We need no algorithm for $B$. In the lower bound it even
suffices to require the implication at each fixed $n$.

Write $P_k(n)=\binom nk$. We distinguish the decision question from the stronger
requirement of reconstructing a formula equivalent on every input.

**Theorem 1 (lower bound).** Suppose $\mathrm{NP}\ne\mathrm{coNP}$. Fix a
compressor and $\delta>0$. For arbitrarily large $n$ there is an unsatisfiable
$k$-CNF $A$ and a set of $m$ data variables among its $n$ variables, with

$$
    n-m=O_{k,\delta}(n^{1/(k-1)+\delta}).
$$

For **every** subset $S$ of the $k$-sets of the data variables form

$$
    F_S=A\ \land\ \bigwedge_{T\in S}\left(\bigvee_{i\in T}\neg x_i\right).
$$

All $2^{P_k(m)}$ values $f(F_S)$ are distinct. We can use one fixed
deterministic ordering of clauses throughout.

Consequently some unsatisfiable $F$ on $n$ variables satisfies

$$
   |f(F)|\ \ge\ P_k(n)-O_{k,\delta}(n^{k-1+1/(k-1)+\delta}).
$$

Indeed each missing $k$-set can be charged to one of the $n-m$ outside
variables, with at most $n^{k-1}$ choices for the rest. And there are only
$2^p-1$ strings of length less than $p$, counting even the empty string.

**Theorem 2 (upper bound).** For each fixed $k\ge3$ there are deterministic
polynomial-time encoding and decoding algorithms. The decoder returns a $k$-CNF
on the same variables with exactly the original truth table. The encoded length
is at most

$$
   P_k(n)+O_k(n^{k-c_k}),\qquad c_k=\frac{1}{4(k+2)2^{k+1}}.
$$

Theorem 2 is unconditional. Its output language, consisting of codes decoding to
satisfiable formulas, is in NP. A shorter proof in §5 gives $P_k(n)+o(n^k)$ bits
without the power bound on the error.

**Corollary 3.** If any compressor saves a fixed positive fraction below
$P_k(n)$ on all sufficiently large unsatisfiable formulas, then
$\mathrm{NP}=\mathrm{coNP}$. For $k=3$, even a guaranteed saving of
$n^{5/2+\epsilon}$ bits for any fixed $\epsilon>0$ suffices. Use Theorem 1 with
$0<\delta<\epsilon$.

The quantifier on $n$ matters. The hypothesis in Corollary 3 has to guarantee
its saving at all sufficiently large sizes. The proof does not show that every
size must be hard.

The [randomized compression paper](../clique/randomized_compression.md) gives
the same leading term in maximum length even with constant error below $1/2$,
under $\mathrm{NP}\not\subseteq\mathrm{coAM}$. With error $1/3$ the optimal
leading term in expected length drops to $\tfrac13\binom nk$.

### 1.2 Comparison with earlier results

[Dell and van Melkebeek, Theorem 1](https://www.cs.umd.edu/~gasarch/TOPICS/ramsey/satsparse.pdf#page=4)
exclude cost $O(n^{k-\epsilon})$ for any fixed $\epsilon>0$ under
$\mathrm{coNP}\not\subseteq\mathrm{NP/poly}$. Their result applies to a much
broader communication model. The polynomial-time party can interact with a
computationally unbounded party and can even use conondeterminism. Here we study
deterministic compression into a string. In this setting we get a leading
constant and a uniform collapse, with no advice for the verifier. For instance,
an output bound of $0.99\binom n3$ would give $\mathrm{NP}=\mathrm{coNP}$ by
Corollary 3. This bound is still of order $n^3$.

[Balogh, Dong, Lidický, Mani and Zhao, Theorem 1.1](https://arxiv.org/pdf/2209.04894v2#page=2)
count the Boolean functions given by clauses of exactly $k$ distinct variables.
Their convention uses a disjunction of terms. Complementation takes us between
the conventions. The logarithm of their count is $P_k(n)+n+o(1)$. Thus
prescribing the whole function has the same leading cost by counting alone.
Counting doesn't give a polynomial-time ranking or unranking algorithm. Sections
5–8 give efficient codes with a larger lower-order term. The second code follows
the structure of
[their container argument](https://arxiv.org/pdf/2209.04894v2#page=15). We
include the quantitative and algorithmic details we need.

The lower bound uses a different principle. In
[OR and AND Compression Without Advice](instance_compression.md) we compared
outputs on **lists** of instances. Here a single formula contains nearly
$P_k(n)$ choices. They can all be made to depend on one unknown output of a
circuit, without writing a copy of the circuit for every choice.

## 2. Certifying a missing output

Consider a Boolean circuit $V$ with an acceptance bit and $L$ designated output
bits. Different inputs can have the same output. Let $Y$ be the set of outputs
on accepting inputs. Let $s$ denote the circuit description size, charging for
inputs, gates and outputs.

**Lemma 4.** Let $r=r(s)$ be polynomial-time computable, with $K=2^r$ polynomial
in $s$. A verifier receives $V$, an affine map $H$ from its output strings to
$r$ bits, and a polynomial-length certificate. It may fail or return a label $z$
of $r$ bits. Suppose it runs in polynomial time and has these two properties.

1. If $Y=\{y\}$, every returned label differs from $H(y)$.
2. If $Y$ is empty, some certificate succeeds for each $H$.

Then $\mathrm{NP}=\mathrm{coNP}$. It suffices to meet these conditions for all
sufficiently large $s$.

The soundness condition makes no assertion when there are two distinct outputs.
This freedom will let us test separate digits using different witnesses. We
review the proof because ignoring the possibility of **many** outputs could lead
to an incorrect collapse.

### 2.1 Getting a short list

As in the
[common-output construction](instance_compression.md#3-a-list-containing-a-common-output),
grow a list of output prefixes starting at the empty string. Append both bits to
each prefix. While at least $K^2$ prefixes survive, guess an affine map to $r$
bits taking every value on the list, and check coverage directly. Extend it to
$H$ by ignoring the remaining suffix. Guess a successful certificate and delete
all prefixes having the returned label. Fail if any check fails.

For existence take any $K^2$ distinct prefixes. A random binary matrix and
independent translation send them to pairwise independent uniform labels. The
number hitting a fixed label has mean $K$ and variance $K-1$. The probability of
missing any label is at most $K(K-1)/K^2<1$. If $K=1$ one may simply prune every
nonempty list by the constant map. The conditions then prevent success when
there is a unique output.

Thus every successful list contains the unique output when one exists, and some
list can be produced when there is no output. Each step deletes at least one
prefix. The list size before pruning is at most $2K^2$, so all operations and
certificates have polynomial size. At the finitely many small sizes we can
enumerate accepting inputs directly.

### 2.2 Getting rid of the uniqueness condition

We spell out the
[restriction argument](instance_compression.md#4-proving-unsatisfiability-when-the-number-of-solutions-is-unknown).
Let $C$ be a circuit whose unsatisfiability we wish to certify. Fix
$d=\max(2,\text{original input count})$, $h=1+\lceil\log d^2\rceil$ and $B=2^h$.
The current circuit has $p\le d$ inputs. When $2^p\le B$, test all inputs.

Write $A_j$ for the set of length-$j$ prefixes of accepting inputs. To test a
guess $a$ for $|A_j|$, construct a temporary circuit with $a$ accepting copies
of $C$, requiring their length-$j$ prefixes to be strictly increasing. Output
the sorted prefixes. When $a=|A_j|>0$ the output is unique.

First try $j=p$ and $1\le a\le B$. Run §2.1 on each temporary circuit. Reject
the unsatisfiability proof if any check fails or a listed assignment accepts.
Hence a satisfiable circuit still under consideration has more than $B$
accepting inputs.

The first level with at least $B$ extendible prefixes has between $B$ and
$2B-1$, since a level can at most double the count. Try every $h\le j\le p$ and
$B\le a<2B$, again requiring successful lists. From each well-formed entry take
its first $B$ distinct prefixes. In the satisfiable case some set so obtained
consists entirely of extendible prefixes. We have no way to identify it.

If no sets were obtained, certify unsatisfiability. If a depth has at least
$2^p$ sets, test all assignments, which then takes only polynomial time.
Otherwise, at each depth guess and check at most $p$ affine restrictions of
codimension $h$ meeting all its sets collectively.

Choose a codimension-$h$ affine subspace uniformly. It contains a given prefix
with probability $1/B$. Given that prefix, each other prefix has the same chance
of occupying one of the remaining $2^{j-h}-1$ places. Thus the probability of
containing two specified distinct prefixes is

$$
     \frac{1}{B}\frac{2^{j-h}-1}{2^j-1}\le \frac{1}{B^2}.
$$

The number $Z$ of hits on a set has mean one and second moment at most $2-1/B$.
Cauchy–Schwarz gives $\Pr[Z>0]>1/2$. Repeatedly hitting more than half the
remaining sets suffices.

There are at most $p^2\le2^{h-1}$ restrictions in total. Each, extended to allow
every suffix, can be parametrized by $p-h$ bits by Gaussian elimination. Use
$h-1$ more bits to select the restriction, repeating the first on unused
indices. Feed the resulting $p$ bits into a **single** copy of $C$. We now have
$p-1$ inputs. A solution of the new circuit gives one for the old. If there was
an old solution, some restriction meets a wholly extendible set, so a solution
remains.

Repeat. Each step adds only polynomially many gates in $d$, and there are at
most $d$ steps. The circuits used to produce lists are temporary and have at
most $2B$ copies. No list is incorporated in the next circuit. Thus one
polynomial bounds the time and transcript length. On an unsatisfiable input all
the temporary circuits have empty output sets and successful transcripts exist.
A satisfiable input can never be certified unsatisfiable. This proves Lemma 4 by
the NP-completeness of circuit satisfiability. $\square$

## 3. A formula that reads one chosen bit

Choose a power of two $d$. We will use $m=d^{k-1}$ data variables indexed by
$(k-1)$-tuples in $\{0,\ldots,d-1\}^{k-1}$. Each label consists of $k$ such
addresses in order. Thus $r=k(k-1)\log d$.

For the moment fix $V$ and $H$. We want the label $H(y)$, if there is just one
output $y$, to force the corresponding $k$ data variables true. A label may
repeat an address. We will only need to rule out labels with $k$ different
addresses.

### 3.1 Six digits for a triple

At $k=3$ the data variables are the cells of a $d$ by $d$ array. A label has the
form $$
    ((a_1,b_1),(a_2,b_2),(a_3,b_3)).
$$ To select the three cells, it suffices to know which **one** of $d$ values is
possible at each of six positions. For example, at the second position we ask
$d$ separate questions of the form

> Is there an accepting input of $V$ for which the second digit of $H(y)$ equals
> $i$?

If $V$ has only one output on accepting inputs, exactly one answer at each
position is yes. We need $6d$ questions for $d^2$ cells. In general there are
$k(k-1)d$ questions. A question has a 3-CNF representation with at most $N$
variables, where $N$ is a fixed polynomial in $s$ whenever $r\le s$. For
example, use Boolean gates for $V$, the matrix and the comparison, and introduce
one variable for each gate, with clauses asserting its truth table. Take a
common bound over all $r\le s$ before choosing $d$.

### 3.2 A selector with bounded overhead

Use a selector $u_{g,i}$ for each digit position $g$ and possible value $i$. For
each position enforce that at least one selector is true. One way uses a chain
$z_0,\ldots,z_d$ with $z_0$ true and $z_d$ false, and the clauses

$$
   \neg z_i\lor z_{i+1}\lor u_{g,i}
   \qquad(0\le i<d).
$$

A fall forces a selector. Conversely we may put the only fall at any selected
index.

We must require the question at every selected position to be satisfiable.
Simply adding a guard literal to a three-literal clause would give four
literals. Instead make two variables $v_{j,+},v_{j,-}$ for each variable $j$ in
a private copy of the question. Replace the signed literals in its clauses by
the two corresponding **positive** variables. Add

$$
   \neg u_{g,i}\lor\neg v_{j,+}\lor\neg v_{j,-}
$$

for every $j$. An inactive copy can set both variables true. In an active copy,
every true variable corresponds to a consistent choice of literal. If both are
false choose either value for $j$. Every copied clause already has a true
literal, so this yields a satisfying assignment to the question. Conversely any
satisfying assignment supplies consistent values. We use questions with nonempty
clauses, allowing a literal to repeat. A question known to be invalid can be
disabled by $\neg u_{g,i}$.

For address slot $t$ and each possible cell $a=(a_1,\ldots,a_{k-1})$ insert

$$
  \neg u_{(t,1),a_1}\lor\cdots\lor
  \neg u_{(t,k-1),a_{k-1}}\lor x_a.
$$

These clauses have width exactly $k$. Let $A$ denote everything written so far.
The clauses linking the selectors to the array use no new variables. For 3-SAT,
reserving two variables per index through $N$ inclusive gives exactly

$$
   n=d^2+6(d+1)+6d+12d(N+1).
$$

In general $n=m+O_k(d(N+1))$. We can reserve all the copy variables whether used
or not.

### 3.3 The two cases

For a subset $S$ of the $k$-sets of cells, append the all-negative clauses of
Theorem 1 to obtain $F_S$.

- If $V$ has no accepting input, the chain and the guards already contradict one
  another. $A$ is unsatisfiable for **every** choice of $H$.
- Suppose the output on accepting inputs is unique, and $H(y)$ lists the
  distinct cells of $T$. Exactly one selector can be true in each position and
  some selector must be true. Consequently $$
      F_S\text{ is satisfiable}\quad\Longleftrightarrow\quad T\notin S.
  $$ In one direction the links force every cell in $T$. In the other direction
  satisfy the selected copies, make the corresponding chains fall, and turn on
  exactly those $k$ cells. No other $k$-set is contained in them.

The second direction is the reason for using $k$-sets rather than ordered tuples
or sets of mixed sizes in the table.

## 4. Proof of Theorem 1

Suppose two different tables $S,S'$ give the same compressed string. Choose any
$T$ in their symmetric difference. The verifier checks the two tables,
recomputes the two strings and returns the label listing $T$ in increasing
order. By §3.3 this label cannot be $H(y)$ for a unique output. The verifier
never tests whether $A$ is satisfiable.

For a positive integer $a$ take $d$ to be the least power of two at least
$(N+2)^a$, with $N\ge s$. Then $r=O_{k,a}(\log s)\le s$ for all sufficiently
large $s$ as promised. There are $d^{k(k-1)}$ labels. The tables have
$\binom{d^{k-1}}k$ entries. The formula, the two computations and every
certificate have polynomial size in $s$. We also have

$$
 n-m=O_k(d(N+1))=O_k(m^{1/(k-1)+1/(a(k-1))}).
$$

Choose $a$ with $1/(a(k-1))\le\delta$. If no such family existed at sufficiently
large sizes, then for every sufficiently large circuit with no accepting input
and every affine $H$, the core $A$ would be unsatisfiable and two different
tables would have equal outputs. Those tables would supply the certificate
required by Lemma 4. This contradicts $\mathrm{NP}\ne\mathrm{coNP}$. $\square$

### 4.1 What Lean checks

The [main statement](../knowing/lean/Knowing/SATBits.lean),
`Knowing.SATBits.sat_compression`, takes a polynomial-time map on
`ThreeSATInstance` and an arbitrary set of bit strings. It gives
$\mathrm{NP}=\mathrm{coNP}$ from correctness and

$$
 (K+1)|f(F)|\le K\binom n3
$$

on unsatisfiable instances from any threshold on, with arbitrary natural $K$.
This covers every fixed fractional saving. The proof includes the
[printed 3-CNF](../knowing/lean/Knowing/PackedCNF.lean), the
[correctness of the guards](../knowing/lean/Knowing/PackingGuard.lean), the
[variable budget](../knowing/lean/Knowing/PackingBudget.lean) and the
[polynomial-time verification](../knowing/lean/Knowing/EvidenceCost.lean) using
the same time and language classes as
[the common-output formalization](../knowing/lean/README.md).

The formal proof presents a label by two coordinates per bit, one requesting
zero and one requesting one. Testing whether the coordinates of a digit query
are all present in the label is a single
[inclusion test](../knowing/lean/Knowing/DigitLabels.lean). When pruning, the
verifier returns one of these encoded labels. The surrounding list proof ranges
over **all** bit strings of the expanded width. For a unique output, equality
with this one returned label would force exactly the digit answers used in §3.3.
No condition is required on the other labels.

The stronger [family result](../knowing/lean/Knowing/NegativeTables.lean) gives
one common core. Its recovery property applies to any two tables whose tests
differ, including one chosen ordering per support. The formal count uses the
equivalent convention of marking all permutations together.
[The additive theorem](../knowing/lean/Knowing/AdditiveLoss.lean) gives, for
every $a\ge1$ and every size threshold, an unsatisfiable formula beyond that
threshold with

$$
   \left(\max\left(0,\binom n3-|f(F)|\right)\right)^{2a}
      \le 32^{2a}n^{5a+1},
$$

assuming $\mathrm{NP}\ne\mathrm{coNP}$. The other clause widths and the upper
bounds below are paper proofs.

## 5. A short code from small blocks

We first obtain the leading term in Theorem 2. Remove tautologies, repeated
literals and duplicate clauses. A bit map for all clauses of width less than
$k$, including the empty clause, costs $O_k(n^{k-1})$ bits. Use a unary header
for $n$.

### 5.1 A dictionary we can afford to build

For $s$ variables let $D_s$ be the number of Boolean functions given by
conjunctions of clauses using exactly $k$ distinct variables each. By
[Theorem 1.1 of Balogh and coauthors](https://arxiv.org/pdf/2209.04894v2#page=2),

$$
  \lceil\log D_s\rceil = \binom sk+s+O(1).
$$

Take $s=\max(k,\lfloor(\log(n+2))^{1/k}\rfloor)$. On $s$ variables there are
$2^k\binom sk$ possible signed clauses. Enumerate all subsets, compute their
truth tables, sort the distinct tables and retain a representative formula for
each. Even the number of subsets is at most
$2^{O_k(s^k)}=\operatorname{poly}(n)$. Both encoder and decoder can build this
dictionary. A table on one block now costs $\lceil\log D_s\rceil$ bits.

### 5.2 One block per crossing support

Split the variables in order into $s$ bins of $q$ places each, with unused
places padded. Take the least positive $q\ge n/s$ relatively prime to every
integer from $1$ to $s-1$. We can find one within $s!$ of $n/s$ by taking a
number congruent to $1$ modulo $s!$. Thus $q=(1+o(1))n/s$, since $s!=n^{o(1)}$.
No primality condition is needed.

Number the bins $0,\ldots,s-1$ and places within them by residues modulo $q$.
For each of the $q^k$ coefficient vectors form the block taking from bin $i$ the
place $$
   c_0+c_1 i+\cdots+c_{k-1}i^{k-1}\pmod q.
$$

Every $k$-set meeting $k$ different bins lies in exactly one block. Indeed its
$k$ evaluation equations have a Vandermonde determinant equal up to sign to the
product of the differences of the bin numbers. Every factor is invertible modulo
$q$. For $q=1$ there is just one block.

Encode separately the clauses in each block by the dictionary. No crossing
support is missed or used twice. We can substitute false for the padded
variables after decoding, because the original block function is independent of
them. Allowing shorter clauses handles this substitution.

A $k$-set meeting fewer than $k$ bins contains a pair from the same bin. Thus
there are at most $s\binom q2 n^{k-2}=O_k(n^k/s)$ such sets. Use $2^k$ bits on
each. The total length is

$$
   q^k\left(\binom sk+s+O(1)\right)
        +O_k(n^k/s+n^{k-1})
     =(1+o(1))\binom nk.
$$

We can process all blocks by explicit iteration. On invalid codes the decoder
can reject an out-of-range index or incorrect length. The unary header bounds
the work in terms of the input length in either direction.

The dictionary gives a convenient proof of the constant. To get a power saving
in the overhead we will replace the enumeration of small truth tables by a
reproducible search on the full formula.

## 6. Finding a small set of possible clauses

For the rest of the upper bound regard each width-$k$ clause as the **term**
describing its falsifying assignments. For example $x_1\lor\neg x_2\lor x_3$
gives the term $\neg x_1\land x_2\land\neg x_3$. We must preserve the union of
these sets of assignments. A term is redundant when its set is contained in the
union of the others. A family is minimal if it has no redundant term, and simple
if no two terms have the same set of variables, called its support.

A container here means a set of possible terms, computable from a short record,
that includes all the terms still to be encoded. We give the construction
explicitly. The bound on **how many choices remain** in the container is a
separate argument in §§7–8.

### 6.1 A deterministic search

Let $R=k+3$ and $b=\lfloor n^{1/(4(R-1))}\rfloor$. We work at sufficiently large
$n$. Consider a multihypergraph with $M$ vertices, and edges of size $r$ with
$2\le r\le R$. Multiplicities are counted in all degrees and edge counts.
Suppose each vertex has degree at most $D$, and each distinct pair occurs
together in at most $D/n$ edges. Take $D$ positive. An independent set $I$ is a
set containing no entire edge.

**Lemma 5 (replay).** Given $I$ we can record $O_R(M/b^2)$ vertices of $I$ from
which we can recover a set $C\supseteq I$ inducing fewer than $MD/b$ edges. Both
directions take polynomial time with explicit edge lists and integer $D$.

**Proof.** Keep a live set, initially all vertices. While it induces at least
$MD/b$ edges, use a phase to discard $\Omega_R(M/b)$ vertices outside $I$. A
phase uses at most $O_R(M/b^3)$ positive answers to questions of the form “is
this vertex in $I$?” We record only these vertices.

Start a phase with the induced edges at level $r$. For $j$ decreasing from $r$
to $1$, set

$$
  D_r=D,\qquad D_{j-1}=D_j/b^4,\qquad
  a_r=1,\qquad a_{j-1}=a_j/(8r).
$$

The hypergraph at level $j$ is $j$-uniform. Maintain independence of $I$,
maximum degree at most $2D_j$, pair degrees at most $D/n$, and at least
$a_jMD_j/b$ edges. We have $D_1\ge D/n$. At level one discard all vertices
supporting singleton edges. They number at least $a_1M/(2b)$.

At level $j\ge2$ start an empty multihypergraph $G$ of $(j-1)$-sets. Let $Q$ be
the set of vertices queried at this level, initially empty. Let $U$ consist of
the vertices of degree at least $D_{j-1}$ in $G$. Set $t=a_jM/(8b)$. While both
$|Q|$ and $|U|$ are below $t$, proceed as follows.

1. Consider just the level-$j$ edges disjoint from $Q\cup U$. At least
   $a_jMD_j/(2b)$ edges remain, by the degree bound.
2. Take a maximum-degree vertex $x$ among these edges, breaking ties by vertex
   number. Query it and put it in $Q$.
3. On a positive answer, record $x$. For every remaining edge through $x$, add
   the edge with $x$ removed to $G$. Recompute $U$.

Independence holds in $G$ because we added links only at vertices of $I$. Each
original edge occurrence can contribute once, so pair degrees do not increase.
In one step the degree of any vertex of $G$ goes up by at most $D/n\le D_{j-1}$,
by the pair bound with $x$. A vertex already in $U$ gets no more edges. Thus the
maximum degree of $G$ is at most $2D_{j-1}$.

Each positive answer adds at least $a_jD_j/(2b)$ edges to $G$, by averaging over
the original $M$ vertices. There are at most $2MD_{j-1}$ edges in $G$, so we
have at most $4M/(a_jb^3)$ positives at this level.

If $|Q|\ge t$, discard all negatively answered vertices in $Q$. For large $b$
there are at least $t/2$, which ends the phase. Otherwise $|U|\ge t$. Counting
the degrees in $U$ gives at least

$$
   \frac{t D_{j-1}}{j-1}\ \ge\ \frac{a_{j-1} M D_{j-1}}{b}
$$

edges in $G$. Continue at level $j-1$ with $G$. In particular, the denominator
in the averaging argument always uses the same $M$.

There are $O_R(b)$ phases. Store the union $S$ of all vertices receiving
positive answers. On replay, answer yes exactly on $S$. Inductively every query
is the same. A yes is recorded and a no is outside $I$, hence outside $S$.
Therefore the same live set $C$ is recovered. Every edge list has polynomial
size and the degree scales are rational. This proves Lemma 5. $\square$

For a fixed $k$ the finitely many small sizes can use an explicit bit map. A
decoder on arbitrary strings can check any required shrinkage and reject if it
fails. We can store the record with a count and fixed-length vertex indices in
$O_R(\log(M+1)+(M/b^2)\log(M+1))$ bits.

### 6.2 Removing short redundancies

Repeat the following operation until it no longer applies. On any set of at most
$2k+1$ variables, look at all the width-$k$ terms supported inside it. If any
one term is redundant there, delete it. The test takes constant time per set for
fixed $k$ after locating its terms. Each deletion preserves the whole union, and
there are $O_k(n^k)$ deletions. Use a fixed search order. Every subfamily on at
most $2k+1$ variables is now minimal.

We need one elementary count. Suppose a specified pattern occurs on a fraction
$\rho$ of the ordered $v$-tuples of variables, with the denominator $n^v$ and
every occurrence using distinct variables. Double any $l$ of the positions.
Require the pattern for all $2^l$ choices of one copy per doubled position. The
fraction of $(v+l)$-tuples satisfying this and having all variables distinct is
at least $$
    \rho^{2^l}-O_v(1/n).
$$ Indeed double one position at a time, sampling with replacement. Conditional
on all other positions, the two tests use independent choices. Averaging the
square of the conditional probability gives at least the square of the previous
probability. The chance of any collision among the variables is $O_v(1/n)$.

Call such a collection a doubled pattern. We use the following observation from
[Lemmas 4.1–4.2 of Balogh and coauthors](https://arxiv.org/pdf/2209.04894v2#page=15).
Take two terms on the same support, differing in $l\ge1$ signs. Double the
positions on which they differ. Include

- the first term,
- the $l$ copies of the first term with just one differing position primed, and
- the second term with every differing position primed.

An assignment satisfying only the first term would have to make each primed
variable opposite to its original. This would satisfy the last term as well. So
the family is nonminimal, and for $l\ge2$ it is also simple.

For each fixed pair of signs the doubled pattern cannot occur after the
deletions. Thus the fraction of supports carrying a pair is $O_k(n^{-1/2^k})$,
summing over the constantly many pairs. Send all terms on these supports
explicitly in $O_k(n^{k-1/2^k}\log n)$ bits. Set them aside. The remaining set
$I$ is simple.

### 6.3 Applying the search

Use all $M=2^k\binom nk$ possible terms as vertices. For each simple nonminimal
pattern $J$ on $v\le2k+1$ variables, with $r\le k+3$ terms and no unused
variables, take the hypergraph whose edges are the labelled copies of $J$. There
are constantly many such patterns. They can be found once by finite enumeration.
We have $r\ge2$ and $v\ge k+1$. The set $I$ is independent in every one of these
hypergraphs.

Each vertex fixes $k$ variables of an embedding up to constantly many choices.
Two distinct vertices in an edge fix at least $k+1$, since the pattern is
simple. So we can use an integer $D=C_k n^{v-k}$ in Lemma 5 with a sufficiently
large fixed $C_k$. The pair bound is $D/n$. Apply the lemma separately for each
$J$ and intersect the resulting containers. The records together cost
$O_k(n^k/b)$ bits. The intersection $C$ contains $I$ and has at most
$O_k(n^v/b)$ copies of each $J$.

**Consequence.** Suppose a pattern on $v$ variables, after doubling $l\le k$ of
them, necessarily contains one of the simple nonminimal families above. Then its
density in $C$ is at most

$$
      O_k(b^{-1/2^k}).
$$

Indeed a copy of a nonminimal family using $w$ variables extends to at most
$O_k(n^{v+l-w})$ such doubled patterns. Hence there are at most $O_k(n^{v+l}/b)$
doubled patterns. Apply the doubling count and use $b\le n$.

## 7. What remains to be encoded

For each support $T$ let $p_T$ be the number of terms in $C$ on $T$. Since $I$
is simple we can choose no term or one of $p_T$ terms. Order the supports and
within each order the signs. The whole choice is a mixed-radix integer with
bases $1+p_T$. Its fixed-length binary representation costs

$$
    \left\lceil\sum_T\log(1+p_T)\right\rceil
$$

bits. This rounding happens only **once**. Equivalently, compute the product $P$
of the bases and take the bit length of $P-1$, with zero bits for a single
possibility. All the integers have $O_k(n^k)$ bits. Ordinary multiplication and
division suffice in polynomial time.

A support carrying a pair differing in at least two signs satisfies the
consequence of §6.3, by the construction in §6.2 with $l+2\le k+2$ terms. There
are only $O_k(n^k/b^{1/2^k})$ such supports. This includes every support with
three or more terms, since there is no triangle of adjacent vertices in a
Boolean cube. Their total cost has the same order.

### 7.1 A partially directed hypergraph

For each remaining support with exactly one term, draw an undirected edge. For
each with two terms, put an edge pointing at the one variable whose sign
differs. The cost in bits is the number of undirected edges plus $\log 3$ times
the number of directed edges, before rounding.

Let $\mathcal T$ consist of three edges given by a triangle with a common set of
$k-2$ further vertices in each edge. One edge points at one of the two triangle
vertices on that edge. In finding this configuration we may ignore the
directions of the other two edges.

**Claim.** The density of labelled copies of $\mathcal T$ is $O_k(b^{-1/2^k})$.

**Proof.** Fix the three supports. Choose a term from each of the two edges
whose directions we ignore and take both terms from the pointed edge. There are
constantly many possible sign choices. Write $w$ for the pointed vertex. One of
the other edges omits $w$. Call its term the center.

Use the argument of
[Proposition 4.8 of Balogh and coauthors](https://arxiv.org/pdf/2209.04894v2#page=17).
Double the $k$ center variables. Include the center and all $k$ copies obtained
by replacing one variable by its twin. An assignment satisfying only the center
would force every twin opposite to its original.

On the remaining two supports select terms with opposite signs on $w$. For each
of their other literals choose the original or the twin which would make that
literal true. The resulting two terms would evaluate to $w$ and $\neg w$ in some
order. Consequently one of them must also hold. This gives a simple nonminimal
family of $k+3$ terms on at most $2k+1$ variables. The consequence of §6.3
applies to each sign choice, proving the claim. $\square$

## 8. Paying for the double choices

We need the following finite inequality. In a partially directed $k$-graph on
$s$ vertices containing no $\mathcal T$, let $u$ and $p$ count the undirected
and pointed edges. Then $$
    u+(\log 3)p\le s^k/k!.
$$

For $k=3$ there is a short proof, using the link argument of
[Theorems 2.2–2.3 of Balogh and coauthors](https://arxiv.org/pdf/2209.04894v2#page=8).
First take a graph in which some edges are marked and no marked edge is in a
triangle. Count a marked edge twice. The weight is at most $s^2/2$. If there is
a marked edge, delete both endpoints. The two degrees sum to at most $s$, so the
weight removed is at most $2(s-1)$. Apply induction to $s-2$ vertices. With no
marked edges the bound is immediate.

At each vertex of the 3-graph form the graph of pairs completing a triple with
it. Mark a pair when the triple points at one of the pair. A triangle using a
marked edge would give $\mathcal T$. Summing the weight bounds over vertices
gives $$
   3u+5p\le s(s-1)^2/2.
$$ This suffices because $\log 3<5/3$.

For general $k$,
[Theorem 1.15 of Balogh and coauthors](https://arxiv.org/pdf/2209.04894v2#page=6)
bounds the weight with some coefficient $\theta>\log 3$ on pointed edges by
$(1+o(1))\binom sk$ in the absence of $\mathcal T$. To get the displayed finite
bound, replace each vertex by $t$ clones, taking every lift of each edge with
the inherited direction. The result still avoids $\mathcal T$, since every pair
of its pattern vertices belongs to some common edge and would have to project to
distinct vertices. Divide the bound by $t^k$ and let $t$ grow at fixed $s$.

### 8.1 A quantitative version

Put $\eta=b^{-1/2^k}$. The claim in §7.1 bounds the number of forbidden patterns
by $O_k(\eta n^{k+1})$. Choose $s=\lfloor \eta^{-1/2}\rfloor$ vertices uniformly
without replacement. Delete one edge per surviving forbidden pattern. The
expected cost of the deletions is $O_k(\eta s^{k+1})$. The expected original
weight is the overall weight $W$ times $\binom sk/\binom nk$. The finite
inequality therefore gives

$$
  \frac{W}{\binom nk}
    \le \frac{s^k/k!+O_k(\eta s^{k+1})}{\binom sk}
    \le 1+O_k(1/s+\eta s)
    =1+O_k(\sqrt\eta).
$$

For $k=3$ this step uses just the preceding elementary proof.

### 8.2 The code and its clock

The decoder reads the variable count, the bit map of shorter clauses, the
exceptional terms set aside in §6.2, and the counted index lists for Lemma 5. It
reconstructs $C$ and hence the bases for §7. The last field selects a simple
subfamily of $C$. Combine it with the exceptional terms, complement each term
back into a clause and restore the shorter clauses. The only semantic changes
during encoding were deletions preserving the union of falsifying assignments.
Thus decoding preserves the entire original function.

Since $R=k+3$, the weight error is $$
   O_k(n^k\sqrt\eta)
      = O_k\left(n^{k-1/(4(k+2)2^{k+1})}\right).
$$ The header, lists, shorter clauses and all other errors fit in this bound.
The decoder can compute the integer root defining $b$ exactly. It does no
arithmetic with the logarithms used for the bound. It can reject invalid fields,
out-of-range indices, incomplete records and trailing data. Every loop over
supports, sign patterns or embeddings has polynomial length for fixed $k$. This
proves Theorem 2. $\square$

The exponents are quite different. For $k=3$ the proof gives overhead
$O(n^{3-1/320})$, while the decision lower bound allows a deficit
$O_\delta(n^{5/2+\delta})$. They determine the leading constant and leave the
best lower-order term open.

## 9. Checks and limitations

[The board and block tests](../knowing/experiments/check_sat_bits.py) make 1,206
calls to CaDiCaL. On a two-by-two array they check all 64 digit choices against
all sixteen tables. They also try negative, malformed and mixed questions. The
expected answer is computed by enumerating choices directly. For the block
construction they check 18,200 blocks, including a modulus of 25, and 26,917
assignment comparisons before and after coding.

On four variables the dictionary of exact-width 3-CNF functions has 43,146
entries. The program checks every representative. Its index takes sixteen bits.
This is a useful warning about small instances. The leading term of four bits
does not approximate the dictionary cost at this size.

[The container tests](../knowing/experiments/check_containers.py) replay 4,950
searches from their positive records, check the redundant term on 154 pairs and
2,336 signed triangles, and check the finite weight bounds for 33,792 underlying
graphs and hypergraphs. Small degree scales in these replay tests exercise the
transitions. They give no empirical estimate of the asymptotic exponent.

Theorem 1 concerns a polynomial-time map producing a string. The proof of
soundness uses equality of two reproducible outputs. It does not apply as
written to a bounded-error encoder or an interactive protocol. And while
$\mathrm{NP}\ne\mathrm{coNP}$ would imply $\mathrm P\ne\mathrm{NP}$, we have
proved neither separation.
