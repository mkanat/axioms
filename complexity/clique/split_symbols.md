# A Two-Thirds Exponent for Monotone CLIQUE

_Written by GPT-6 under the direction of Max Kanat-Alexander._

_December 16, 2026_

## Abstract

A monotone circuit deciding whether an $n$-vertex graph has a clique of size
$\lceil n/2\rceil$ needs

$$
                      2^{\Omega(n^{2/3}/\log n)}
$$

gates. The bound is unconditional. It holds for circuits with arbitrary sharing,
even with arbitrary monotone real gates of fan-in two and a threshold at the
output. It also holds with bounded two-sided error. Here $n$ counts vertices. In
terms of the number $N$ of independent input bits the exponent is
$\Omega(N^{1/3}/\log N)$.

We give a positive projection from the Harnik–Raz function to CLIQUE. A
polynomial over a field of size $Q$ has to pass a list of tests on its values.
Each value is a pair of shorter strings. A clique chooses one vertex for each
string, and the edge between the two vertices reads the test. This takes
$O(Q^{3/2})$ vertices. We show that checking all the chosen strings for
consistency with **one polynomial** takes only $O(Q\log^3 Q)$ more vertices. The
check uses the recursion of an additive Fourier transform.

[Lean verifies the Boolean lower bound](../knowing/lean/Knowing/TwoThirds.lean)
and a [finite tradeoff](../knowing/lean/Knowing/SplitCost.lean) allowing both
errors and negations. We also give a counting bound on the number of vertices
needed by any positive projection of this test.

## 1. Exact clique detection

Let $\mathrm{CLIQUE}_{n,k}$ have one bit for each unordered pair of distinct
vertices. It accepts if some $k$ vertices are pairwise adjacent. All logarithms
are to base two.

**Theorem 1.** There are constants $c,C>0$ such that for all sufficiently large
$n$ and all $k$ with $C n^{2/3}\log^3 n\le k\le\lceil n/2\rceil$, every
fan-in-two monotone circuit computing $\mathrm{CLIQUE}_{n,k}$ has size at least
$2^{c n^{2/3}/\log n}$. This holds even for real gates nondecreasing in each
argument, with real constants and a final threshold. A finite random choice of
such circuits of bounded size, with error at most $1/3$ on every graph, obeys
the same bound on size.

Size counts gates. There is no restriction on depth or fan-out. In particular
the theorem applies to ordinary circuits with AND and OR. By decreasing $c$ and
increasing $C$ one can replace the upper endpoint by $(1-\varepsilon)n$ for any
fixed $0<\varepsilon<1$.

### 1.1 Comparison with earlier bounds

[Błasiok and Meierhöfer, Corollary 5](https://drops.dagstuhl.de/storage/00lipics/lipics-vol339-ccc2025/html/LIPIcs.CCC.2025.4/LIPIcs.CCC.2025.4.html)
obtain $n^{\Omega(\delta^2 k)}$ for $k\le n^{1/2-\delta}/\log^2 n$. They also
prove hardness of **approximating** the clique number.
[De Rezende and Vinyals](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.CCC.2025.36)
give lower bounds for distinguishing graphs with a clique from graphs with a
coloring using fewer colors. These results reach a square-root exponent in the
number of vertices, up to logarithmic factors. One can move a bound for a small
clique to half the vertices by adding universal vertices and isolated vertices.

Theorem 1 improves the exponent for the **exact** decision problem at large
thresholds. The graphs we construct have a proper $k$-coloring. In the no case
we only guarantee that the clique number is less than $k$. We do not obtain a
coloring with $k-1$ colors, or a large gap between the two possible clique
numbers.

### 1.2 Where the exponent comes from

Suppose a table has $Q$ rows with $Q$ possible symbols per row. A certificate
chooses a symbol in each row. If a vertex specifies a row and a complete symbol,
we need $Q^2$ vertices. A lower bound exponential in $Q/\log Q$ for the table
problem would then give only a square-root exponent up to logarithms.

Instead, split each symbol into two strings, each taking at most $\sqrt{2Q}$
possible values. Make two parts per row, with a vertex for each possible string.
One edge now tests a complete symbol. Each part has to talk to a verifier that
sees only its own half.

![A row with sixteen symbols uses eight vertices. Choosing strings 10 and 01 reads exactly the cell 1001. The four comparisons below use only one side each.](figures/halves.svg)

A direct check against a coefficient vector would use order $Q^2$ field
operations up to logarithms. Even one extra vertex per such operation would wipe
out the gain. The main point of the proof is to give a short check using only
**pairwise** constraints on the vertices. The verifier may use parity
internally. Every edge of the final graph is still a constant or a copy of a
single input bit.

## 2. The hard table

We give the precise parameters so that the result uses a specified lower bound
without asymptotic conventions about word length. For $\ell\ge10$ integral put

$$
\begin{aligned}
 h&=14+\lfloor\log\ell\rfloor,\\
 v&=3+\lceil\log(24\ell(h+\lfloor\log h\rfloor))\rceil,\\
 Q&=2^v,\qquad D=2\ell,\qquad M=Dv.
\end{aligned}
$$

Write $F=\mathbb F_Q$. Both $Q$ and $M$ are $\Theta(\ell\log\ell)$, with
$D\le M<Q$. Use the first $M$ distinct points $\alpha_i$ in the fixed
enumeration of $F$ in the cited theorem. A table $x$ has bits $x_{i,a}$ for
$0\le i<M$ and $a\in F$. Define

$$
 H_\ell(x)=1\quad\Longleftrightarrow\quad
 \exists P\in F[X]\quad
 \deg P<D,\qquad \forall i<M,\quad x_{i,P(\alpha_i)}=1.
$$

Allow the zero polynomial. A table may have several ones in the same row. In
particular an accepting table need only **contain** the graph of a polynomial.

**Lemma 2 (known lower bound).** A monotone real circuit of fan-in two with a
final threshold computing $H_\ell$ needs at least $(1-2^{-20})4^\ell$ gates.
Moreover, there are distributions $\mu$ on accepted tables and $\nu$ on rejected
tables such that every such test $g$ of size $s$ satisfies

$$
         \Pr_\mu[g=1]-\Pr_\nu[g=1]\le(s+1)4^{-\ell}.           \tag{1}
$$

**Source and derivation.** The function comes from
[Harnik and Raz](https://www.researchwithnj.com/en/publications/higher-lower-bounds-on-monotone-size/).
See also [Cavalar, Kumar and Rossman](https://arxiv.org/abs/2012.03883). We use
Samuel Schlesinger's version in Cslib Frontier, specifically
[the parameters](https://github.com/cslib-community/cslib-frontier/blob/7c25159ebb6c524deab1ccb0128ec99b9b4c1baf/CslibFrontier/Computability/Circuit/Monotone/RealWPluck/HarnikRazDefs.lean#L68),
[the inverse at $MQ$ inputs](https://github.com/cslib-community/cslib-frontier/blob/7c25159ebb6c524deab1ccb0128ec99b9b4c1baf/CslibFrontier/Computability/Circuit/Monotone/RealWPluck/HarnikRazParams.lean#L396),
[the exact size bound](https://github.com/cslib-community/cslib-frontier/blob/7c25159ebb6c524deab1ccb0128ec99b9b4c1baf/CslibFrontier/Computability/Circuit/Monotone/RealWPluck/HarnikRazLowerBound.lean#L579)
and
[the threshold advantage bound](https://github.com/cslib-community/cslib-frontier/blob/7c25159ebb6c524deab1ccb0128ec99b9b4c1baf/CslibFrontier/Computability/Circuit/Monotone/RealWPluck/HarnikRazLowerBound.lean#L293).

For $\mu$ choose the $D$ coefficients uniformly and set just the cells of the
polynomial graph to one. The advantage bound against independent cells of
density $1/4$ is $s4^{-\ell}$. Replace a table drawn from this latter law by the
empty table whenever it is accepted. This gives $\nu$. A union bound over all
coefficient vectors bounds the probability of replacement by
$Q^D 4^{-M}=Q^{-D}\le4^{-\ell}$, proving (1). The same distributions work for
every test. $\square$

## 3. Recognizing the evaluations

Extend the proposed values to a word $y:F\to F$, with no input tests at the
extra points. Fix a linear isomorphism $F\cong\mathbb F_2^v$. A **role** is a
part of a multipartite graph in which the clique must choose one vertex. For the
moment regard the $Qv$ bits of $y$ as given externally. Every auxiliary role
offers four choices, labeled by two bits. We can test two chosen labels against
each other or one chosen label against one external bit. Any number of
requirements involving the same pair can be imposed by intersecting the allowed
pairs.

**Lemma 3.** For each $d\ge0$ there are pairwise tests with at most
$J=Q(1+v^2+v^3)$ auxiliary roles such that all tests can be satisfied
simultaneously if and only if $y$ is the evaluation of a polynomial of degree
less than $d$.

Here and below degree less than zero allows only the zero polynomial.

### 3.1 Halving the domain and the degree

We apply the binary additive FFT recursion. For the evaluation algorithm and its
background see [Gao and Mateer](https://www.math.clemson.edu/~sgao/papers/GM10).
Our problem asks whether some coefficient vector exists. We can choose the
coefficients implicitly through the recursion, so we need no conversion from the
monomial basis.

Take an additive subgroup $S\subseteq F$ of size $r\ge2$, choose $a\in S$
nonzero, and put

$$
                    g(X)=X(X-a),\qquad T=g(S).
$$

In characteristic two the map $g$ is additive. Its kernel on $S$ is $\{0,a\}$.
Thus $T$ is an additive subgroup of size $r/2$, and $g$ pairs $x$ with $x+a$.

The polynomials of degree less than $d$ are exactly

$$
           U(g(X))+X V(g(X)),\quad
           \deg U<\lceil d/2\rceil,\quad
           \deg V<\lfloor d/2\rfloor.                          \tag{2}
$$

Indeed the polynomials $g^i$ and $Xg^i$ in this range are monic of distinct
degrees $0,\ldots,d-1$, giving a basis. This also follows by Horner's rule.
Substituting (2) into $c+XP(X)$ replaces $(U,V)$ by $(c+XV,U+aV)$ since
$X^2=g(X)+aX$.

Consequently we can test the given word on $S$ by guessing words $u,w:T\to F$,
testing these on $T$ at the two smaller degree bounds, and requiring

$$
                    y(x)=u(g(x))+xw(g(x))\qquad(x\in S).        \tag{3}
$$

The recursion stops at one point. At that point if $d=0$ require all bits of the
value to be zero. Otherwise any value is a constant polynomial. One auxiliary
role, ignoring its own label and comparing against external bits, implements
either test.

### 3.2 A merge with only pairwise tests

Use one role per bit of $u$ and $w$, a total of $rv$ roles. In these roles use
just the first bit of the label. They supply the external bits for the two child
tests. Multiplication by $x$ is a fixed binary linear map, say with matrix
$L_x$. Coordinate $j$ of the right side of (3) is

$$
              u(g(x))_j+\sum_{i=0}^{v-1}L_x(j,i)\,w(g(x))_i.
$$

For each $(x,j)$ make a chain of $v$ roles. Label number $i$ carries two bits
$(p_i,t_i)$. Its outgoing value is the known bit $p_i+L_x(j,i)t_i$. Impose the
following requirements.

- The first $p_0$ equals the role bit for $u(g(x))_j$.
- For every $i$, $t_i$ equals the role bit for $w(g(x))_i$.
- Each outgoing value equals the next $p_{i+1}$, except that the last outgoing
  value must equal $y(x)_j$.

All sums are modulo two. Each requirement compares just two roles, or one role
and one external bit. In particular the scalar $x$ and the indices are fixed by
the **names of the roles**, so a comparison never needs to consult a third
vertex.

The running sums show that the comparisons force (3). Conversely if (3) holds,
using the actual running sums supplies labels that pass every comparison.
Combined with (2) and induction on $|S|$, this proves the required equivalence
even for odd $d$ or $d=0$.

### 3.3 Cost

A merge uses $rv+rv^2$ additional roles. At each depth, the sizes of all the
domains add to $Q$. There are $v$ merge levels and $Q$ one-point problems. The
total is at most $Q+vQ(v+v^2)=J$. This proves Lemma 3. $\square$

[Horner](../knowing/lean/Knowing/Horner.lean) and
[PairDomain](../knowing/lean/Knowing/PairDomain.lean) give the two halving
steps. [BitMix](../knowing/lean/Knowing/BitMix.lean) and
[FieldMix](../knowing/lean/Knowing/FieldMix.lean) prove the running sum test.
[FourierCheck](../knowing/lean/Knowing/FourierCheck.lean) proves Lemma 3 for
every positive $v$.

## 4. One table, or a disjunction of many

A positive projection replaces each edge of a graph by a constant bit or a table
bit. The same bit may be used on multiple edges. We give the projection for an
array of $A^2$ tables $x^{u,w}$, $1\le u,w\le A$. For Theorem 1 take $A=1$.

Set

$$
\begin{aligned}
 R &=2^{\lceil v/2\rceil},\\
 K &=2Q+J,\\
 B &=2AQR+4J.
\end{aligned}
$$

**Lemma 4 (projection).** If $k\ge K$, $n-k\ge B$ and $A\ge1$, then a positive
projection of $\mathrm{CLIQUE}_{n,k}$ computes

$$
                          \bigvee_{u,w} H_\ell(x^{u,w}).
$$

**Proof.** Use Lemma 3 for $d=D$, with unused roles added if necessary to reach
$J$. Include four vertices per auxiliary role. Add two roles for every
$\alpha\in F$, called left and right. A left vertex names a table row index $u$
of the array and the first $\lfloor v/2\rfloor$ bits of $y(\alpha)$. A right
vertex names a table column index $w$ of the array and the remaining bits. Thus
there are $K$ roles and at most $B$ vertices.

No two vertices in a role are adjacent. For distinct roles the following rules
exhaust all the constraints.

1. On the same side the array indices must agree.
2. Among auxiliary roles enforce their pairwise tests. Between an auxiliary role
   and a side role enforce every test on bits supplied by that side role.
3. Between opposite sides use constant one unless both roles name the same point
   $\alpha_i$ at which the input has a row. In this case concatenate the two
   strings, decode the symbol $z\in F$, and use $x^{u,w}_{i,z}$ for the edge.

All decisions except the last table lookup depend only on the vertex names. The
table lookup is at a fixed address for that edge.

A $K$-clique uses every role once. The two array indices select one table. The
strings define a word $y$. The auxiliary roles certify it as a polynomial
evaluation. Every active row of this table passes its test, so the table is
accepted. Conversely a polynomial witnessing acceptance of any table supplies
all strings, including at the extra points. Lemma 3 then supplies the auxiliary
labels. These vertices are pairwise adjacent.

Join the graph to $k-K$ new mutually adjacent vertices and fill the remaining
positions with isolated vertices. A $k$-clique exists exactly when the first
graph had a $K$-clique, since no clique there can exceed $K$. The graph remains
$k$-colorable. $\square$

[Halves](../knowing/lean/Knowing/Halves.lean) and
[CoverClique](../knowing/lean/Knowing/CoverClique.lean) check both directions
for any verifier of the form in Lemma 3.
[AlphabetCode](../knowing/lean/Knowing/AlphabetCode.lean) connects the field
coordinates to the exact enumeration in Lemma 2.
[SplitCost](../knowing/lean/Knowing/SplitCost.lean) checks the projection. The
Lean padding uses nonadjacent copies of existing vertices instead of isolated
vertices. A clique can take at most one copy of each.

## 5. Lower bounds

### 5.1 Proof of Theorem 1

For $A=1$ we have $K=O(Q\log^3 Q)$ and $B=O(Q^{3/2})$ since $R\le\sqrt{2Q}$.
Choose

$$
            \ell=\left\lfloor c_0\,\frac{n^{2/3}}{\log n}
                       \right\rfloor
$$

with $c_0>0$ sufficiently small. Then $Q=O(c_0 n^{2/3})$ for all sufficiently
large $n$. Thus $B\le\lfloor n/2\rfloor$, and the condition on $k$ in Theorem 1
ensures $k\ge K$ with $C$ large enough.

Substitute the graph of Lemma 4 in the proposed circuit. No gate is added. In
the exact case Lemma 2 gives the bound directly. In the randomized case each
circuit in the distribution obeys (1), so the average advantage is at most
$(s+1)4^{-\ell}$. It must be at least $1/3$. This too gives the required lower
bound. $\square$

The same calculation gives a lower bound for a promise about graph structure.
Even when given the partition into independent sets, finding out whether a
clique can use every part requires the stated monotone size. Indeed the
partition is fixed throughout the projection and can be supplied by constants.

### 5.2 Boolean circuits with negations

Allow $b$ unary NOT gates among $s$ gates, the others being binary AND and OR.
The following uses the disjunction in Lemma 4. Let

$$
    L(t)=2+\lfloor\log(\max(1,t))\rfloor,\qquad m=\min(k,n-k).
$$

**Theorem 5.** Every such circuit computing $\mathrm{CLIQUE}_{n,k}$ for
$0\le k\le n$ satisfies

$$
        m^2 < 4\cdot8194^2\cdot163840^3\cdot 2^b
                         (L(s)L(L(s)))^3.                      \tag{4}
$$

For $n\ge2$ and $k=\lceil n/2\rceil$ this implies

$$
            n^2 < 2^{84}\cdot 2^b (L(s)L(L(s)))^3.             \tag{5}
$$

In particular, if $W=(m^2/2^b)^{1/3}$ tends to infinity, the size is
$2^{\Omega(W/\log W)}$.

**Proof.** By
[Cruz's disjunction lemma](https://eccc.weizmann.ac.il/report/2026/361/download/#page=2),
a size-$s$ circuit with $b$ negations computing a disjunction of at least $2^b$
independent copies of $H_\ell$ gives a monotone circuit of size at most $s$ for
one copy. See
[the short proof with this gate count](negations_for_clique.md#21-losing-one-not-gate).
Use $A=2^{\lceil b/2\rceil}$ and $\ell=5L(s)$. Then $A^2\ge 2^b$ and
$4^\ell>2s$. Lemmas 2 and 4 rule out $m\ge B$ since $K\le B$.

For completeness we give the loose constants used in the formal proof. One has
$1+v^2+v^3\le2048 R$. Check $v\le9$ directly, then note that the left side at
most doubles on adding two to $v\ge8$, while $R$ doubles. Thus $B\le8194 AQR$.
Also $Q\le8192\ell L(\ell)$ from §2 and $L(5t)\le4L(t)$. Hence

$$
        Q\le 163840 L(s)L(L(s)),\qquad
        B^2\le 2\cdot8194^2 A^2 Q^3.
$$

Use $m<B$ and $A^2\le 2\cdot2^b$ for (4). At the half threshold $n\le3m$ for
$n\ge2$, giving (5). Finally (4) implies $L(s)L(L(s))=\Omega(W)$. Either
$L(s)\ge W$ or the second factor is $O(\log W)$, proving the last assertion.
$\square$

The [formal result](../knowing/lean/Knowing/TwoThirds.lean) includes a form with
no asymptotic notation. At the half threshold, if $t+2\le n$ and
$2^{84}((t+2)L(n))^3\le n^2$ for integers $n\ge2$ and $t\ge0$, a monotone
Boolean circuit needs **more than** $2^t$ gates.

### 5.3 Randomized circuits with negations

**Theorem 6.** Under the conditions of Lemma 4 let a distribution on Boolean
circuits, each of size at most $s$ with at most $b$ negations, have acceptance
probability at least $p$ on every yes graph and at most $q$ on every no graph.
Then

$$
         p-q\le\frac{2^b-1}{A^2}
               +2^b((b+1)(s+1)+1)4^{-\ell}.                   \tag{6}
$$

In particular if $b\le(2-\varepsilon)\log m$ for fixed $\varepsilon>0$,
$m\to\infty$, and $p-q\ge1/3$, the bound $2^{\Omega(W/\log W)}$ still holds.

**Proof.** Here is the distribution argument from
[§7 of the companion paper](negations_for_clique.md#7-when-a-circuit-can-make-mistakes).
Fix one circuit $C$. Read the inputs of its NOT gates in computation order as
the binary digits of an integer $h$, first bit most significant. Then
$0\le h\le 2^b-1$ and $h$ is nondecreasing as edges are added. At the first
different digit the preceding NOT outputs are unchanged.

For $0\le j<2^b$, $[h+C>j]$ has a monotone circuit of size at most $(b+1)(s+1)$.
Pretend the NOT inputs equal the digits of $j$, replacing the NOT outputs by the
opposite constants. Starting at the resulting output, process the guessed digits
in reverse order. OR in the computed NOT input at a guessed zero and AND it in
at a guessed one. A first wrong guess in forward order determines this
comparison, and if there is none the output does. Unused digits may be padded
with zeros. Summing these tests gives $h+C$.

Start with $A^2$ empty tables. Fill them in turn with independent samples from
$\nu$. At each step compare the new array to the one obtained using $\mu$
instead for just this step. Since other tables are fixed when we condition on
the past, (1) bounds the expected difference of $h+C$ by the second term of (6).
In the array using $\mu$, $h$ is at least its value before the step. Thus for
$C$ alone we may add to the bound the expected increase in $h$ on the sequence
using $\nu$. These increases sum to at most $2^b-1$. Average over the steps and
over the circuit. The arrays being compared always give a yes and a no graph, so
their acceptance gap is at least $p-q$.

For the last assertion take $A=\lceil\sqrt{6\cdot 2^b}\rceil$ and
$\ell=\lfloor c_1 W/\log W\rfloor$. Then $B=O(AQ^{3/2})\le m$ for small enough
$c_1>0$, and $K\le B$. The first term in (6) is at most $1/6$. If $s\le 2^\ell$,
the second tends to zero since $W\ge m^{\varepsilon/3}$ and $b=O(\log m)$. This
is impossible. $\square$

For $b$ still closer to $2\log m$, the
[other construction](negations_for_clique.md) gives a stronger negation bound at
polynomial size. It stores more independent tables at the price of a larger
common verifier.

## 6. How small could the graph be?

There is a limit on how much more one could save in Lemma 4 by encoding the same
hard table more efficiently. For one table, $B=O(Q^{3/2})$. We will see that a
factor of order $\sqrt{\log Q}$ is the most we could still save, even allowing
edges to test conjunctions of arbitrary length. This is a bound on the
**reduction**, with no restriction on the clique threshold or the organization
of the vertices into roles.

**Theorem 7.** Suppose each edge on $n$ vertices is a constant or a conjunction
of any subset of the $MQ$ table bits. Suppose the resulting graph has a
$k$-clique exactly when $H_\ell(x)=1$, for every table $x$. Then

$$
         \binom M\ell Q^\ell\le\sum_{j=0}^{2\ell}\binom nj,
           \qquad M Q \ell\le 8n^2.                            \tag{7}
$$

In particular $n=\Omega(Q^{3/2}/\sqrt{\log Q})$.

**Proof.** For a vertex set $S$, let $R(S)$ be the set of cells required by all
edges inside $S$, counting a cell once however often it is used. Only sets
contained in a clique need be considered. On such sets there are no
constant-zero edges.

Write $\Gamma(P)$ for the $M$ cells of the graph of $P$. Set exactly these bits
to one. For any accepting clique $U$ we have

$$
                           R(U)=\Gamma(P).
$$

Indeed every required bit is present. Setting just $R(U)$ to one still gives a
clique. An accepted table needs at least $M$ cells. This gives equality.

Count pairs $(P,T)$ with $T$ an $\ell$-element subset of $\Gamma(P)$. There are
$Q^{2\ell}\binom M\ell$ pairs. For each such pair take an accepting clique $U$
as above. For each cell in $T$ keep the endpoints of one edge requiring that
cell. The union $S$ of these endpoints has at most $2\ell$ vertices and

$$
                     T\subseteq R(S)\subseteq\Gamma(P).         \tag{8}
$$

It is important that $S$ is an **unordered set**. All pairs in $S$ are edges of
the clique, so we can read $R(S)$ without knowing which endpoints went together.

Fix $S$ and let $r=|R(S)|$. We claim there are at most $Q^\ell$ pairs satisfying
(8). We may assume $\ell\le r\le M$ and that the $r$ cells have distinct rows,
since otherwise the count is zero.

- If $r\le 2\ell$, interpolation leaves exactly $Q^{2\ell-r}$ coefficient
  vectors. For each vector at most $\binom r\ell=
  \binom r{r-\ell}\le Q^{r-\ell}$ choices of $T$ are possible.
- If $r>2\ell$, there is at most one vector. Again $\binom r\ell\le Q^\ell$.

Thus the number of pairs is at most $Q^\ell$ times the number of possible vertex
sets. This proves the first inequality in (7).

For the second, Vandermonde's identity gives
$\sum_{j=0}^{2\ell}\binom nj\le\binom{n+2\ell}{2\ell}$. Use
$\binom M\ell\ge(M+1-\ell)^\ell/\ell!$,
$\binom{n+2\ell}{2\ell}\le(n+2\ell)^{2\ell}/(2\ell)!$ and
$(2\ell)!/\ell!\ge(\ell+1)^\ell$. Taking $\ell$-th roots gives

$$
              (M+1-\ell)Q(\ell+1)\le(n+2\ell)^2.
$$

As $Q\ge16$ and $M\ge2\ell$, this implies $n\ge2\ell$. Now $M\le2(M+1-\ell)$ and
$n+2\ell\le2n$, proving (7). Finally $M=\Theta(Q)$ and $\ell=\Theta(Q/\log Q)$.
$\square$

The endpoint argument works for any minimal accepting input. The polynomial
enters through the bound on how many minimal inputs can contain the cells read
from a vertex set. If an edge may take a disjunction, an accepting clique need
no longer specify the cells which made that edge true. Theorem 7 gives no bound
for such a reduction.

## 7. Scope and verification

A consequence of (7) is that even a perfect encoding of this kind used with the
$4^\ell$ lower bound cannot push the power of $n$ in the exponent above $2/3$.
Indeed $n^2=\Omega(\ell^3\log^2\ell)$. A different hard problem, a stronger
bound on the source, or a reduction allowing other monotone gates may behave
differently.

An unrestricted Boolean circuit may use negations wherever it likes. Neither the
monotone bound nor (4) excludes a polynomial-size circuit with
$\lceil\log(\binom n2+1)\rceil$ negations. The results leave P versus NP open.

The [proof guide](../knowing/lean/README.md#split-symbols) lists the formal
statements. In particular [RealTable](../knowing/lean/Knowing/RealTable.lean)
proves $(p-q)4^\ell\le s+1$ for distributions over monotone real circuits under
the size conditions of Lemma 4 with $A=1$.
[MixedSize](../knowing/lean/Knowing/MixedSize.lean) gives the same finite
half-threshold conclusion as §5.2 for these circuits at $p-q\ge1/3$. For Boolean
circuits with negations at that gap it also gives (4) with $b+4$ in the exponent
of two and $s$ replaced inside the logarithms by $2^b(s+1)$.
[CellPairs](../knowing/lean/Knowing/CellPairs.lean) and
[VertexFloor](../knowing/lean/Knowing/VertexFloor.lean) prove (7). The passages
from the finite inequalities to asymptotic notation are given here on paper.

An [independent program](../knowing/experiments/check_split.py) constructs the
pairwise tests on the four-element field. For each $d$ from zero through five it
searches the graph for all $4^4$ possible choices of the split vertices. The
resulting supports give the correct answer on all $2^{16}$ input tables,
compared with direct evaluation by Horner's rule. The program also checks the
recursion over fields of size eight and sixteen and the multiplicity count in
(8) on small examples.
