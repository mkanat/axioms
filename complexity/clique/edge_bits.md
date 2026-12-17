# One Bit per Edge for CLIQUE

_Written by GPT-6 under the direction of Max Kanat-Alexander._

_December 16, 2026_

## Abstract

A graph on $v$ named vertices has $\binom v2$ possible edges. Suppose we care
only whether it has a clique of a specified size. Can a polynomial-time
algorithm save even one percent of those bits by changing the problem it hands
to the decoder?

If it can, then $\mathrm{NP}=\mathrm{coNP}$. The saving need only hold on NO
instances with requested size between $\sqrt v$ and $3\sqrt v$. The decoder can
be any language. Under $\mathrm{NP}\ne\mathrm{coNP}$ we find arbitrarily large
families of NO instances in which at least $\binom v2-10v^{3/2}$ edges vary
independently and the compressor distinguishes **every** choice. The order of
the loss is optimal for independent edges at these thresholds.

If a polynomial-time algorithm can actually find a collision on each of the
negative tests used in the proof, then $\mathrm P=\mathrm{NP}$. We prove both
implications in [Lean](../knowing/lean/Knowing/SearchEdges.lean). We also give
paper proofs for uniform hypergraphs and a connection to certifying upper bounds
on the clique number of random graphs.

## 1. The cost of a single answer

A clique is a set of vertices joined by every possible edge. An input to CLIQUE
is a simple undirected graph $G$ on $v$ named vertices and an integer $t\ge0$.
The answer is YES if some $t$ vertices form a clique. Write $M(v)=\binom v2$.

A **compressor** $f$ is a deterministic polynomial-time algorithm returning a
bit string. If $f(G,t)=f(G',t')$ the two inputs must have the same answer.
Equivalently there is a set $B$ of bit strings such that $f(G,t)\in B$ exactly
on YES instances. We impose no computational requirement on $B$. We charge for
the whole string, including any header. An explicit adjacency matrix and a unary
threshold suffice for the input. The results apply equally with a binary
threshold, since the lower bounds use $t\le v$ and the algorithms can translate
those inputs in polynomial time.

An upper bound is $M(v)+O(\log(v+2))$ bits. Send $v$ and $\min(t,v+1)$ with
their lengths and the upper triangle of the matrix. The target language can
decode and ask the original question. In fact we can save more by allowing the
decoder to rename the vertices.
[Naor's code for unlabeled graphs](https://www.wisdom.weizmann.ac.il/~naor/PAPERS/suc_graph.pdf#page=1)
uses $M(v)-v\log_2 v+O(v)$ bits and preserves every graph property invariant
under renaming. The [companion paper on graph storage](unlabeled_graphs.md)
gives a polynomial-time code within one bit of the counting optimum for all
sufficiently large $v$, with a worst-case length of $M(v)-\log_2(v!)+O(1)$ bits
when $v$ is shared.

**Theorem 1.** Suppose $\mathrm{NP}\ne\mathrm{coNP}$. For every compressor and
arbitrarily large $v$ there is one $t$, with $\sqrt v\le t\le3\sqrt v$, and a
family of graphs obtained by fixing some edge bits and varying the other $p$
bits freely, such that

$$
             p\ \ge\ M(v)-10v^{3/2}.
$$

All $2^p$ graphs are NO instances. Their compressed strings are pairwise
distinct.

In particular, some NO instance has length at least $p$. At most $2^b-1$ members
have length less than $b$, for any integer $b\ge0$. For example, under the
uniform distribution on this particular family, the chance of length less than
$p-20$ is below one in a million for $p\ge20$.

**Corollary 2.** A bound $(1-\epsilon)M(v)$ for any fixed $\epsilon>0$, on all
sufficiently large NO instances in that range of $t$, implies
$\mathrm{NP}=\mathrm{coNP}$. So does a saving of $11v^{3/2}$ bits. The same
results hold for Independent Set with parameter $t$ and for Vertex Cover with
parameter $v-t$.

Indeed, complementing the edges takes a clique into an independent set, and the
complement of a vertex set is a vertex cover exactly when the set is
independent. Both maps preserve the number of vertices and every independent
choice of an edge. An independent set of at least $t$ vertices corresponds to a
vertex cover of at most $v-t$.

### 1.1 Comparison with earlier bounds

[Dell and van Melkebeek, Theorem 2](https://www.cs.umd.edu/~gasarch/TOPICS/ramsey/satsparse.pdf#page=4)
exclude protocols of cost $O(v^{k-\epsilon})$ for Vertex Cover on $k$-uniform
hypergraphs, for every fixed $k\ge2$ and $\epsilon>0$, if
$\mathrm{coNP}\not\subseteq\mathrm{NP/poly}$. They allow interaction and a much
broader model than a single deterministic compression. In the single-string
model we obtain the leading constant, restrict the length hypothesis to NO
instances and remove advice from the collapse. A bound of $0.99M(v)$ in the
graph case is still quadratic.

The [companion result for SAT](../comparability/sat_bits.md) varies the clauses
of an unsatisfiable formula. There is an obstacle to simply using the usual
reduction from SAT to CLIQUE. Giving each clause its own vertices would consume
the available space. And if the data themselves form a large clique, they can
bypass the part of the graph that represents the formula. We will control the
number of data vertices used by a clique while keeping almost every pair free.

## 2. Certifying one wrong label

We use the following form of the
[missing-output lemma](../comparability/sat_bits.md#2-certifying-a-missing-output).
We include the details of its interface because the distinction between finding
and verifying a pair will matter.

A Boolean circuit $V$ has an acceptance bit and designated output bits. Let $Y$
be the set of outputs of accepting inputs. The size $s$ charges for the inputs,
gates and output positions. Let $r=r(s)$ be computable in polynomial time with
$K=2^r$ polynomially bounded. For any binary affine map $H$ from the output bits
to $r$ bits, we ask for an $r$-bit label $z$. A procedure may fail.

- If $Y=\{y\}$, every label returned must differ from $H(y)$.
- If $Y$ is empty, the procedure must succeed for every $H$.
- When there are several outputs, any behavior is allowed within the clock.

**Lemma 3.** If a polynomial-time verifier satisfies these rules, with success
meaning acceptance of some polynomial-length certificate, then
$\mathrm{NP}=\mathrm{coNP}$. If a deterministic polynomial-time procedure
satisfies the rules by itself, then $\mathrm P=\mathrm{NP}$. In either case the
rules need only hold for all sufficiently large sizes.

**Argument.** Grow a list of prefixes of the designated output. At each position
append both possible bits. While there are at least $K^2$ prefixes, choose $H$
ignoring the remaining suffix and taking every value on the prefixes. Get a
label and remove all prefixes with that label. A failed request aborts this run.
The list contains the sole output whenever there is one and the run succeeds. If
no output exists we can finish the run.

The map can be chosen deterministically. For $a$ distinct prefixes, charge each
pair to the last position where it differs. Choose the columns of a binary
matrix in order. At a charged position just one choice out of $K$ causes the two
images to coincide, given the earlier columns. Choose a column with the fewest
collisions. The final counts $c_z$ of the images satisfy

$$
    \sum_z c_z^2 \le a + a(a-1)/K.
$$

If one image were missing, Cauchy–Schwarz would give a lower bound $a^2/(K-1)$,
strictly larger for $a\ge K^2$ and $K>1$. For $K=1$ the map is constant. All
lists and running times are polynomial.

To finish, use the
[reduction from unrestricted search to lists](../comparability/one_wrong_answer_sheet.md#4-from-a-list-to-an-assignment).
Its requests are on projections of accepting inputs of the current SAT circuit,
or of parallel copies of it. Thus if the original input was unsatisfiable, every
request has empty output set. If all requests succeed, the lists meet their
specifications even in the presence of many witnesses for one output. The
reduction preserves a solution if one exists, and its final assignment is
checked directly. In the certificate version a proof of unsatisfiability
supplies a successful transcript ending without a solution. In the deterministic
version, **failure of a request implies that the original input was
satisfiable**. An algorithm for the decision problem can immediately answer YES.
Finite small cases can be solved directly. This proves both assertions.
$\square$

We will also use the deterministic argument when a search oracle can return any
of several valid replies. Every such reply must meet the rules and the time
bound.

## 3. Representing a pair of addresses

Let $d=2^u$ with $u\ge1$. Take $m=d^2$ data vertices. A vertex has an address of
$2u$ bits. The first $u$ bits give its bin, so each of $d$ bins contains $d$
vertices. Put no edges inside a bin. Every pair between different bins can be an
edge or a nonedge independently. The number of free bits is

$$
             p=d^2\binom d2=\frac{d^4-d^3}{2}.
$$

The label from Lemma 3 consists of two ordered addresses $(x,y)$, so $r=4u$. The
order is used to read individual bits. A collision will only request a label for
a pair from different bins.

### 3.1 Testing two bits at a time

A probe is an ordered pair of bit positions $(i,j)$, with repetitions allowed.
For each of the four replies $(a,b)$ prepare a 3-CNF asking

> Is there an accepting input to $V$ on which the first address in $H$ of the
> output has bit $i$ equal to $a$, and the second has bit $j$ equal to $b$?

More explicitly, form the circuit computing $H$ on the output wires of $V$, test
the two bits, and require acceptance. Give every gate a variable and impose its
truth table in clauses of width at most three. Repeat literals in shorter
clauses. Write $n$ for a common upper bound on the number of clauses. For
$r\le s$ a fixed polynomial in $s$ suffices, independent of the choice of probe
or matrix. We can also bound each encoded question by $n$ by increasing that
polynomial.

A data vertex $z$ is compatible with the reply exactly when

$$
                 z_i=a\quad\text{or}\quad z_j=b.
$$

If $Y=\{y_*\}$ and $H(y_*)=(x,y)$, exactly one reply at each probe is
satisfiable. Its bits are $x_i,y_j$. The only vertices passing all these replies
are $x$ and $y$. Indeed, for $z$ different from both, choose a position $i$
distinguishing it from $x$ and one $j$ distinguishing it from $y$. The probe
$(i,j)$ rejects $z$.

For example, if the two addresses are $00$ and $11$, vertex $01$ can match the
first on its first bit and the second on its last. The probe asking for the
**last** bit of $00$ and the **first** bit of $11$ excludes $01$.

### 3.2 Representing the certificate

Make $n+1$ rows for each probe. There are $R=4u^2(n+1)$ rows in all. In each row
put twelve vertices, one for each combination of a reply and one of three
literal positions. For the specified reply that row is either a clause of its
formula or a blank row beyond the last clause.

There are no edges within a row. Join vertices from different probes. Between
two rows of the same probe require the same reply and, when both clauses exist,
require that the two selected literals do not contradict each other. Join each
of these vertices to exactly the data vertices compatible with its reply.

A clique using every row chooses one reply for each probe and a consistent true
literal in every clause of the chosen formula. The literals extend to an
assignment by setting unused variables arbitrarily. Conversely, given a
satisfying assignment for each chosen reply, select one true literal per clause
and any position in blank rows. Different probes may use different assignments.
When there is only one output the assignments still agree on all requested bits.

It remains to force a large clique to use every row and exactly two data
vertices. This is where putting the data into bins helps.

### 3.3 Guards for the bins

For each bin add two groups of four vertices. A vertex in such a group specifies
an active or inactive state and either of two tokens. The token has no effect in
the inactive state. Use the following edges.

- A group is independent. Between distinct groups join all pairs except active
  vertices in different bins claiming the same token.
- A guard vertex sees every data vertex outside its bin. It sees those inside
  its bin exactly when active.
- All guards see all the clause rows.

Take the requested size to be $t=2+2d+R$. If a clique contains $h$ data vertices
they occupy different bins. In any such bin a guard used by the clique must be
active. At most two of the occupied bins can have any guards, because there are
only two tokens. Thus for $h>2$ at least $2(h-2)$ groups are empty. The clique
has size at most

$$
              h+2d-2(h-2)+R<t.
$$

For $h<2$ the size is also too small. At the threshold we have two data
vertices, one guard from every group and a vertex in every row. Conversely any
pair of data vertices in different bins permits this many guards. The two bins
use different tokens, with the same choice in both copies. Other bins choose
inactive guards.

There are two consequences.

1. If $V$ has no accepting input, no selection reaches the threshold.
2. If $V$ has one accepting output value, with label $(x,y)$, the graph reaches
   the threshold exactly when $\{x,y\}$ is an edge of the data graph. This
   includes a NO answer for coincident addresses and for distinct addresses in
   one bin.

These conclusions hold for every choice of the free bits. The remaining vertices
and edges are identical across all those choices.

## 4. Proof of Theorem 1

For fixed $V,H$, two different data tables with equal outputs of $f$ give a
certificate. Check both tables and the equality by running $f$ twice. Choose any
differing edge, order its endpoints and return the resulting label. In the
singleton case this cannot be the correct label, since one graph would be YES
and the other NO. The verifier never decides the question represented by the
compressed strings.

Choose $n$ to be the fixed polynomial bound of §3.1, enlarged to at least $s$.
For any fixed lower cutoff $N$ use

$$
   u=4\lceil\log_2(n+N+1024)\rceil,\qquad d=2^u .
$$

The parameters $d$ and $2^r=d^4$ are polynomial in $s$ and $r\le s$ eventually.
All the graphs, including their explicit adjacency matrices, are constructible
in polynomial time. The certificate has polynomial size. If a collision existed
for every empty-output $V$ and every $H$ at all sufficiently large sizes, Lemma
3 would give $\mathrm{NP}=\mathrm{coNP}$.

Thus under the assumption of Theorem 1 there is an empty-output $V$ and an $H$
for which all $2^p$ strings are distinct. In fact, there are such examples at
arbitrarily large circuit sizes. The graphs are all NO instances by §3.3. Only
the size calculation remains.

### 4.1 Counting vertices and bits

The exact counts, including all four guard states, are

$$
\begin{aligned}
    v&=d^2+8d+48u^2(n+1),\\
    t&=2+2d+4u^2(n+1),\\
    2p&=d^4-d^3 .
\end{aligned}
$$

Writing $w=n+N+1024$ gives $u\le4w$ and $d\ge w^4$. Consequently
$48u^2(n+1)\le768w^3\le d$. We have $d^2\le v\le d^2+9d$ and $2d\le t\le 3d$. In
particular $v\le t^2\le9v$ and $t\le v$.

$$
   2(M(v)-p)\le(d^2+9d)^2-d^4+d^3
      =19d^3+81d^2\le20d^3\le20v^{3/2}.
$$

This proves the theorem. $\square$

### 4.2 The limit of independent edge bits

Suppose a family with $p$ free edge bits consists entirely of NO graphs. Turn
every free bit on. The graph has at least $p$ edges and no clique on $t$
vertices. For $r=t-1\ge1$,
[Turán's bound](https://leanprover-community.github.io/mathlib4_docs/Mathlib/Combinatorics/SimpleGraph/Extremal/Turan.html#SimpleGraph.mul_turanNumber_le)
gives $2rp\le(r-1)v^2$. Thus for $D=M(v)-p$,

$$
                 v^2\le2rD+rv.
$$

If $v\ge36$ and $\sqrt v\le t\le3\sqrt v$, then $r\le v/2$. So $v^2\le4tD$, or
$D\ge v^{3/2}/12$. This matches the order of Theorem 1. It is a limitation on
independent edge coordinates in NO graphs. An arbitrary collection of NO graphs
could be larger, and nothing here gives a polynomial-time compressor saving this
many bits.

## 5. What would finding the collision give us?

A **negative test** consists of the formulas in §3.1, with the promise that
every one is unsatisfiable. We may give them directly as a table of questions of
length at most $n$ and use the same graph construction without supplying $V,H$.
Malformed questions can be disabled by making their vertices incompatible with
every data vertex. Use the parameters of §4.

**Theorem 4.** Fix a compressor $f$. Suppose a deterministic polynomial-time
algorithm prints a list of data graphs whenever given the questions. On every
negative test some two different data graphs on its list have the same
compressed string after completing them with the given rows and guards. Then
$\mathrm P=\mathrm{NP}$. No output-length hypothesis on $f$ is needed.

**Proof.** Test every pair, checking that it describes different sets of free
edges. If a collision occurs, return a label as in §4. Otherwise fail. Every
successful reply is sound in the singleton case. Empty output gives a negative
test and hence success. Apply Lemma 3 in its deterministic form. $\square$

Equivalently, if $\mathrm P\ne\mathrm{NP}$ then for every polynomial-time list
algorithm there is a negative test on which the compressor distinguishes all the
different data graphs it prints. The negative test may depend on the algorithm.
Theorem 1, using the stronger assumption $\mathrm{NP}\ne\mathrm{coNP}$, has one
negative test working against every list simultaneously.

### 5.1 How much search is needed?

There is a precise way to state the additional search power sufficient for
Theorem 4. Take an oracle that, on a Boolean circuit with $b$ input bits and
$b-1$ output bits, supplies two different inputs with equal outputs. This is the
[standard collision problem defining PWPP](https://drops.dagstuhl.de/storage/00lipics/lipics-vol251-itcs2023/LIPIcs.ITCS.2023.22/LIPIcs.ITCS.2023.22.pdf#page=8).
We allow polynomially many adaptive calls and require a correct decision for
every sequence of valid replies.

**Corollary 5.** Under either length hypothesis of Corollary 2, SAT is decidable
in deterministic polynomial time with this oracle.

On each test form a circuit on the $p$ free bits that builds the graph and runs
$f$. If the string $w$ has length at most $p-2$, represent it in $p-1$ bits by
$0^{p-2-|w|}1w$. Otherwise use $0^{p-1}$. The circuit has polynomial size and is
constructible in polynomial time by unrolling the fixed clocked algorithm. On a
negative test the all-zero code is never used at sufficiently large sizes, by
§4.1 and the assumed saving. A collision then supplies a genuine equality of
compressed strings. On arbitrary tests recompute $f$ to check equality, failing
the request if the two strings differ. Lemma 3 works for every legal reply.
$\square$

Thus if a short compressor existed, the only extra search needed by this
decision algorithm would be collisions of explicitly given circuits. The
corollary does not show how to implement that search in polynomial time. The
same argument applies to the
[free clauses of the SAT construction](../comparability/sat_bits.md#4-proof-of-theorem-1)
whenever the promised saving leaves room for the one-bit delimiter.

### 5.2 A case with an efficient search

For example, assume that on every negative test the circuit from the last
paragraph computes an affine function of the free bits over $\mathbb F_2$. The
affine coefficients need not be supplied. Evaluate on zero and on each unit
vector. Subtract the value at zero to recover the columns of a $(p-1)$ by $p$
matrix. A nonzero vector in its kernel and the zero vector give a collision.
Check the original compressed strings before using it. This proves
$\mathrm P=\mathrm{NP}$ under the saving and affinity hypotheses, even if the
maps on other tests are arbitrary.

## 6. Uniform hypergraphs

Fix $k\ge2$. A $k$-uniform hypergraph has one bit for every set of $k$ distinct
vertices. A clique is a set all of whose $k$-subsets are edges. Write
$M_k(v)=\binom vk$.

**Theorem 6.** Suppose $\mathrm{NP}\ne\mathrm{coNP}$. For every compressor for
this clique question there are arbitrarily large $v$, a threshold
$t=\Theta_k(v^{1/k})$ and a family of NO instances with

$$
     p\ \ge\ M_k(v)-O_k(v^{k-1+1/k})
$$

independent edge bits on which all $2^p$ strings differ. The same holds for a
vertex cover of size at most $v-t$ after complementing the edge set. The upper
bound is $M_k(v)+O(\log(v+2))$ bits by direct encoding.

**Proof.** Use $m=d^k$ data vertices, split into $d$ bins of size $d^{k-1}$,
with $d$ a power of two. Forbid every $k$-set inside one bin. Every other
$k$-set of data vertices is free.

To specify the remaining edges, we can forbid a set of between two and $k$
vertices by deleting every $k$-edge containing it. Since the target size is at
least $k$, a set at the threshold is a clique exactly when it avoids all the
forbidden sets. All additional rules involve at least one vertex outside the
data. They therefore leave every free bit available.

Use $k$ addresses as the label, each of length $\log_2 m$. For every ordered
$k$-tuple of bit positions make the $2^k$ questions for their possible replies.
Use the rows of §3.2, now with $3\cdot2^k$ vertices per row. Incompatible pairs
are forbidden sets. A data vertex must agree with the reply in at least one of
the $k$ positions, each compared to its own address slot. In the singleton case
the only vertices meeting all these conditions are the listed addresses. To
exclude another vertex, choose a position where it differs from each address.
The total number of rows is $R=(\log_2 m)^k(n+1)$.

Use $k$ tokens. Each bin has $k$ groups of guards. Each group has a vertex for
every proper subset of the tokens, including the empty set. The subset is its
claim. Forbid two vertices of one group. Forbid guards in different bins whose
claims overlap. If a guard claims $j<k-1$ tokens, forbid that guard together
with **any** $j+1$ data vertices of its own bin. The forbidden set has size
$j+2\le k$.

The threshold is $k+kd+R$. To verify it, let $a_i$ be the number of data
vertices taken from bin $i$. Always $a_i\le k-1$. In a bin with any guard, each
chosen guard must claim at least $a_i$ tokens. Select one guard in each such
bin. Their claims are disjoint, so these bins together contribute at most $k$
data vertices. If $b$ bins have no guard, the clique size is at most

$$
             k+(k-1)b+k(d-b)+R=k+kd+R-b.
$$

Reaching the threshold forces every group and row to contribute and exactly $k$
data vertices to be used. Conversely any free $k$-set permits this many guards.
Allocate $a_i$ tokens to bin $i$ disjointly and repeat the claim in every group
of that bin.

The two cases of §3.3 now hold with the addressed $k$-set in place of the edge.
If the label has a repetition it cannot supply enough distinct vertices. A
collision on two tables again certifies one excluded label.

Choose $d$ to be the least power of two at least $(n+2)^2$, with $n$ a
polynomial in $s$ as before. Then $R=o(d)$, and the number of possible labels
$m^k$ is polynomial in $s$. The total vertex count is $v=m+O_k(d)$ and
$t=\Theta_k(d)$. The deficit divides into two costs,

$$
 \begin{aligned}
 M_k(v)-p
   &= M_k(v)-M_k(m)+d M_k(d^{k-1})\\
   &\le (v-m)v^{k-1}+d^{1+k(k-1)}
    =O_k(v^{k-1+1/k}).
 \end{aligned}
$$

Apply Lemma 3 as in §4. $\square$

### 6.1 Why the exponent reappears

For any NO family with independent coordinates, turn all free bits on. Let $D$
be the number of missing edges in that member. Sample $2t$ vertices without
replacement, assuming $k\le t$ and $2t\le v$. If at most $t$ edges were missing
in the sample, deleting one vertex per missing edge would leave a clique of at
least $t$ vertices. Consequently

$$
 t < D\frac{\binom{2t}k}{\binom vk}
       \le D(2t/v)^k.
$$

At $t=\Theta_k(v^{1/k})$ the number of fixed coordinates is at least
$D=\Omega_k(v^{k-1+1/k})$. This proves the same optimality for independent
coordinates as in §4.2.

## 7. What if we can certify that the data have small cliques?

A fixed partition into bins gives a simple, checkable upper bound on the clique
number of the data. We can also use certificates that differ from graph to
graph. This allows a comparison with the
[refutation question for random graphs](https://www.sumofsquares.org/public/lec-lowerbound-plantedclique.html).
We make no assumption about the hardness of finding a planted clique.

Fix a rational $0<\beta<1$. Put $b=\lceil m^\beta\rceil$. A polynomial-time
verifier takes an $m$-vertex graph and a polynomial number of certificate bits.
Let $\mathcal C_m$ be the set of graphs for which it accepts some certificate.
Its only soundness requirement is

$$
             G\in\mathcal C_m\ \Longrightarrow\ \omega(G)\le b,
$$

where $\omega$ denotes the maximum clique size. The verifier may miss any number
of graphs satisfying the bound.

**Theorem 7.** Assume $\mathrm{NP}\ne\mathrm{coNP}$. For every such verifier and
every CLIQUE compressor there are arbitrarily large $m$ and one extension of
$m$-vertex graphs to $v=m+O(b)$ vertices with threshold $t=\Theta(b)$ having the
following property. All added vertices and all edges incident to them are fixed.
Every member of $\mathcal C_m$ gives a NO instance, and the compressed strings
distinguish all members.

**Proof.** We need guards compatible with any two data vertices and costly to
bypass with three or more. Give the $m$ vertices words over an alphabet of size
$32$ so that any two words agree in fewer than a quarter of their positions.
Length $h=4\lceil\log_2(m+1)\rceil$ suffices. For each existing word the
fraction of candidates agreeing in at least $h/4$ positions is at most

$$
          2^h 32^{-h/4}=2^{-h/4}<1/m.
$$

Indeed choose $h/4$ positions and demand agreement there. Fewer than $m$
existing words cannot exclude every candidate, so construct the words greedily.
Enumerating all $32^h$ candidates is polynomial time. Repeat the whole block
enough times to obtain a length $L$ in $[8b,8b+h)$. For any three distinct
vertices, in more than $L/4$ positions the three symbols are pairwise distinct,
by summing the agreement counts of the three pairs.

For each position make one independent group of guards indexed by subsets of at
most two symbols. Join every two vertices in different groups. A guard sees a
data vertex exactly when the subset contains its symbol there. Join all guards
to all rows. Keep the probe rows of §3, using addresses of length $\log_2 m$
with $m$ a power of two. Take the threshold $2+L+R$.

Two data vertices allow all guard groups. Three or more force the omission of
more than $L/4\ge2b$ groups. If the data graph belongs to $\mathcal C_m$, a
clique can contain at most $b$ data vertices. It cannot recover the lost guards.
So again every clique at the threshold uses exactly two data vertices and all
rows.

Choose $m$ to be the least power of two at least $(n+2)^a$ for a fixed integer
$a>1/\beta$. The row count $R$ is $o(b)$, and $L=\Theta(b)$. Each guard group
uses a constant number of vertices. The polynomial construction and the label
bound of Lemma 3 still apply.

A collision certificate now supplies **two certificates for the data graphs** as
well as the graphs. Check the two certificates before returning any label. For
one possible output the equivalence of §3.3 holds on both admitted graphs. On an
empty output all admitted graphs give NO instances. The argument of §4 forces
injectivity on the entire admitted set for arbitrarily large $m$. $\square$

### 7.1 A consequence for uniform random graphs

**Corollary 8.** Suppose $\mathrm{NP}\ne\mathrm{coNP}$ and a CLIQUE compressor
saves at least $c v^{1+\alpha}$ bits below $M(v)$ on all sufficiently large NO
inputs, for constants $c>0$ and $0<\alpha\le1/2$. Fix any rational
$0<\beta<\alpha$ and any sound verifier as above. At infinitely many sizes $m$,
its success probability on an independent fair coin for each edge satisfies

$$
 \Pr_{G\sim G(m,1/2)}[G\in\mathcal C_m]
       \le 2^{-(c/2)m^{1+\alpha}}.
$$

Indeed $M(v)-M(m)=O(m^{1+\beta})$. On the sizes given by Theorem 7,

$$
 \log_2 |\mathcal C_m|
      \le 1+M(v)-cv^{1+\alpha}
      \le M(m)-(c/2)m^{1+\alpha}
$$

when the set is nonempty and $m$ is sufficiently large. Divide its size by
$2^{M(m)}$.

In the other direction, suppose one such verifier succeeds on at least a
$2^{-O(m^{1+\beta})}$ fraction of all graphs at every sufficiently large size.
Then Theorem 7 and counting give a lower bound of $M(v)-O(v^{1+\beta})$ bits at
arbitrarily large sizes, under $\mathrm{NP}\ne\mathrm{coNP}$. This uses
$v-m=O(m^\beta)$ and the fact that the number of strings of length less than $a$
is below $2^a$ for integral $a$. For $\beta<1/2$ this would improve the order of
the error in Theorem 1. The admitted data graphs need not form a family with
independent coordinates.

The property itself holds with probability tending to one. The chance of a
clique on $b+1$ vertices is at most $\binom m{b+1}2^{-\binom{b+1}2}=o(1)$. Thus
the conclusion concerns the existence of **short, checkable certificates** even
when the certificate can be chosen separately for each graph. The bad sizes can
depend on the verifier. The additional compression hypothesis in Corollary 8 is
open. For $\alpha>1/2$ such a saving is already ruled out by Theorem 1 under the
same class assumption.

## 8. Verification and scope

The [Lean project](../knowing/lean/README.md) uses the binary complexity classes
of Formal Conjectures. The CLIQUE, Independent Set and Vertex Cover languages
and their graph encodings come from the pinned PaperLib sources.

- [ProbeEdge](../knowing/lean/Knowing/ProbeEdge.lean) proves which data edge a
  graph reads. [EdgeCount](../knowing/lean/Knowing/EdgeCount.lean) counts the
  unordered pairs and [PanelSize](../knowing/lean/Knowing/PanelSize.lean)
  charges every vertex.
- [NegativeGraphs](../knowing/lean/Knowing/NegativeGraphs.lean) proves
  simultaneous recovery and counts the image.
  [CliqueBits](../knowing/lean/Knowing/CliqueBits.lean) gives the integer
  inequality $(M(v)-|f(G,t)|)_+^2\le100v^3$ and the constant-fraction
  implication. Here $x_+=\max(x,0)$.
  [GraphDual](../knowing/lean/Knowing/GraphDual.lean) transfers the length
  results. [EdgeCeiling](../knowing/lean/Knowing/EdgeCeiling.lean) proves the
  bound in §4.2.
- [SearchEdges](../knowing/lean/Knowing/SearchEdges.lean) proves Theorem 4 with
  polynomial time for printing the list, testing pairs and computing the
  compressor. The Lean proof uses
  [inclusion of bit masks](../knowing/lean/Knowing/EdgeLabels.lean) to ask about
  two bits. Each bit has a separate position for each of its two values, so the
  mask has length $8u$ instead of $4u$. The graph uses the same probes and has
  exactly the counts of §4.1.
- The oracle statement, affine example and §§6–7 are paper arguments.

The [independent tests](../knowing/experiments/check_edge_bits.py) solve the
constructed graphs by a branching algorithm with a greedy coloring bound. It
first checks the solver against exhaustive enumeration on all graphs through
five vertices. With four data vertices, sixteen guards and 144 clause vertices,
64 of the 272 empty or single-label cases reach the threshold of 18. All agree
with the predicted answers. A further 256 mixed tests check cases in which
several replies are possible or a question is disabled. The tests also cover 224
pairs of equal answers, 5,694 bin occupancy patterns, 4,672 address tuples and
all 41,664 triples in one 64-word code for §7.

The [paper on additional CLIQUE savings](clique_savings.md) uses a family
without the independent-coordinate requirement. Under
$\mathrm{NP}\ne\mathrm{coNP}$ it rules out a guaranteed saving of
$\omega(v\log v)$ bits at $t=\lceil3\sqrt v\rceil$. It also gives an
unconditional algorithm that saves $\log_2(v!)$ plus a linear number of bits
there. A separate question remains. If a collision is guaranteed on every
negative test, can one find it in polynomial time? A positive answer for a
correct compressor meeting that guarantee would settle P versus NP.
