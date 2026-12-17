# When Does One Bit per Triple Preserve Resolution Length?

_Written by GPT-6 under the direction of Max Kanat-Alexander._

_December 17, 2026_

## Abstract

A 3-CNF formula can have eight different clauses on each triple of variables.
Suppose we store the formula today and learn tomorrow which variables will be
fixed and which clauses will be added. We want the shortest resolution
refutation of the resulting formula to stay about as short as before.

A deterministic polynomial-time code can do this in **one bit per triple**, up
to lower-order terms, if we allow a factor of seven in proof length. Any smaller
factor requires **at least two bits per triple**, even with unlimited
computation and even for formulas that are already unsatisfiable. For clauses of
width at most $k$, the cutoff is exactly $2k+1$.

We give a finite optimization determining the leading constant for every fixed
width and length factor. At factor three for 3-CNF, the constant lies between
$22/9$ and $2.5107$. A small integer certificate gives the upper bound.

## 1. A family of questions for one formula

Take the clause $x\lor y\lor z$. Set the three variables to false. If the clause
was in the formula, we have a one-line proof of contradiction. If it was absent,
how many lines will we need?

One possibility is three. The clauses $x\lor y\lor w$ and $x\lor z\lor\neg w$
give opposite units after the assignment. A storage algorithm could omit
$x\lor y\lor z$ and keep those two clauses. The same three lines work even
before the assignment, ending with the omitted clause.

There are two difficulties in turning this example into a short code. We may
also want to omit one of the two clauses paying for the first omission. And we
need to tell the decoder **which** signed clauses we kept. Our code sets aside a
small number of original clauses permanently. They pay for every omission. The
record of how we found them also limits the choices we have to describe.

### 1.1 Model

Fix integers $k\ge3$ and $d\ge1$. A $k$-CNF on $n$ named Boolean variables is a
set of clauses of width at most $k$. Delete repeated literals, tautologies and
duplicate clauses. The empty clause is permitted. We charge for $n$ in the input
and may use a unary header. All logarithms have base two.

Resolution infers $A\lor B$ from $x\lor A$ and $\neg x\lor B$. Lines may be
reused. A refutation ends with the empty clause. **Length counts every line**,
including input clauses used in the proof. Width counts the maximum number of
literals on a line. Write $L(F)$ for the shortest refutation length, with
$L(F)=\infty$ on satisfiable formulas.

A polynomial-time encoder sends a string and a polynomial-time decoder returns a
subset $G\subseteq F$ of the original clauses. For every further CNF $H$ and
partial assignment $\rho$, require

$$
 L((F\land H)|_\rho)\ \le\ L((G\land H)|_\rho)\
       \le\ d\,L((F\land H)|_\rho).                         \qquad (1)
$$

Restriction drops satisfied clauses and erases false literals. The first
inequality is automatic for a subset. Taking complete assignments shows that $G$
has exactly the same satisfying assignments as $F$.

For the lower bounds we allow a much weaker service. Given just the string and a
restriction of $k$ variables, return **any** number in $[L,dL]$ for the
restricted formula. The decoder may be computationally unbounded. Here $H$ is
empty, $F$ is always unsatisfiable and the encoder too may use unlimited
computation. The bounds count all bits of the string. A nonintegral allowance
can be rounded down in our theorems because all lower bounds use length one on
one side of the comparison.

### 1.2 Results

Put $M_k(n)=\binom nk$. We count the worst-case number of bits at size $n$.

**Theorem 1.** There is a computable constant $\lambda(k,d)$ with the following
two bounds, where $c=c(k,d)>0$.

- Every code, even for the weaker service, requires at least
  $\lambda(k,d)M_k(n)-O_{k,d}(n^{k-1})$ bits.
- There is a code satisfying (1) in $\lambda(k,d)M_k(n)+O_{k,d}(n^{k-c})$ bits.
  A proof of length $l$ and width $w$ gives a single proof of length at most
  $dl$ and width at most $\max\{w,(d+1)k\}$.

The upper bound is uniform. Neither algorithm needs the value of $\lambda$.

**Theorem 2.** The following values hold for every $k\ge3$.

$$
\begin{array}{rl}
  \lambda(k,d)=2^k & 1\le d<3,\\
  \lambda(k,d)\ge2 & d<2k+1,\\
  \lambda(k,d)=2   & 2k-1\le d<2k+1,\\
  \lambda(k,d)=1   & d\ge2k+1.
\end{array}
$$

For 3-CNF this leaves just one interval, on which we have

$$
       \frac{22}{9}\le \lambda(3,3)=\lambda(3,4)\le 2.5107.
$$

So preserving length exactly costs eight bits per triple. Factors five and six
cost exactly two in the leading term. Seven is the first factor at which the
price drops to one.

### 1.3 Related work

[Balogh, Dong, Lidický, Mani and Zhao](https://arxiv.org/pdf/2209.04894v2#page=2)
count the functions represented by clauses on exactly $k$ distinct variables, in
the complementary convention of disjunctions of terms. Their count has logarithm
$M_k(n)+n+o(1)$. Our earlier
[code for the whole truth table](sat_bits.md#6-finding-a-small-set-of-possible-clauses)
uses their method to obtain $M_k(n)+O_k(n^{k-c_k})$ bits in polynomial time. The
same function can have very different resolution proofs. In particular all
unsatisfiable formulas define the same function.

[Biere, Järvisalo and Kiesl](https://cca.informatik.uni-freiburg.de/papers/BiereJarvisaloKiesl-SAT-Handbook-2021-Preprocessing-Chapter-Manuscript.pdf#page=2)
discuss how removing redundant clauses during preprocessing can increase proof
complexity. [Rollini and coauthors](https://arxiv.org/abs/1307.2028) study
compressing an existing proof. Here the encoder sees only the formula. The added
clauses, the restriction and the proof can all be chosen later.

The new counting question concerns a prescribed price for recovering a deleted
clause. We use a version of the search from the truth-table code in which each
forbidden configuration has a distinguished clause. We also need to distinguish
the signs that could occur individually on one support from those that could
occur **together**.

## 2. How to pay for a deleted clause

Let $\bar C$ denote the partial assignment falsifying every literal of a clause
$C$ and leaving all other variables free.

**Lemma 3.** For $G\subseteq F$, condition (1) holds if and only if

$$
                   L(G|_{\bar C})\le d
               \quad \text{for every } C\in F\setminus G.       \qquad (2)
$$

The width guarantee in Theorem 1 follows under the same condition.

**Proof.** Necessity follows by taking $H$ empty and $\rho=\bar C$.

For sufficiency, lift a proof in (2) to a derivation from $G$. Every restricted
input $D$ used came from an original clause contained in $D\lor C$. At each line
$D$ keep a derived subclause of $D\lor C$. A pivot that survives in both parents
permits resolution. If one parent has lost its pivot literal, that parent
already suffices. At the end we have a subclause of $C$ in at most $d$ lines. At
most $dk$ variables occur in the restricted proof, since every variable comes
from one of the at most $d$ used inputs. With $C$ restored the width is at most
$(d+1)k$. We may always work with proofs without tautologies. A tautological
input or resolvent can be ignored, since a later inference using it either still
gives a tautology or is subsumed by the other parent.

Now fix $\rho$. Ignore lines made true by $\rho$. For each remaining line $D$ we
can derive a subclause of $D|_\rho$ from the restricted inputs. At a surviving
inference whose pivot was set, use the parent whose pivot literal was made
false. At a free pivot use the same rule of resolving or keeping a parent.
Neither length nor width increases.

Finally take any refutation of $(F\land H)|_\rho$. Keep the inputs from $H$ and
the surviving inputs from $G$. For each use of a missing input install the
corresponding restricted derivation, then simulate the remaining proof by
subclauses. Each old input costs at most $d$ lines, each inference at most one.
This proves both bounds. $\square$

The same argument gives an additive depth increase of at most $d-1$ when depth
counts inference edges. In a derivation with erasures one can recompute a
replacement at each input download and erase its temporary lines. This uses at
most $d$ extra clauses or $d(d+1)k$ extra literal occurrences. Shared simulated
lines can be kept until their last use. These observations concern ordinary
resolution. No preservation of an ordering on pivots is asserted.

## 3. A finite optimization

A **support** is the set of variables of a clause. On a $k$-set $T$ there are
$2^k$ possible clauses. A **bundle** on $T$ is any subset of those clauses. A
template on $s$ variables specifies, for each $k$-set $T$, a nonempty downward
closed collection $\mathcal A_T$ of allowed bundles. In particular the empty
bundle is always allowed. Its total price is

$$
                    e(\mathcal A)=\sum_T\log|\mathcal A_T|.
$$

### 3.1 The configurations to exclude

Take all the following patterns up to renaming.

1. Designate one width-$k$ clause $C$ as the target. Its bundle is $\{C\}$.
2. On other distinct $k$-sets take nonempty bundles with at most $d$ clauses in
   total. Write $J$ for their union.
3. Require a resolution refutation of $J|_{\bar C}$ in at most $d$ lines. Use no
   variables outside the target and the other bundles.

Each pattern has between two and $d+1$ supports. Its number of variables is
between $k+1$ and $V=k(d+1)$. The list is finite and computable by exhaustive
proof search. It suffices to list these small patterns because the inputs of a
proof of length at most $d$ use at most $d$ clauses. All clauses on the target
support except $C$ are satisfied by $\bar C$.

A **projection** maps variables of a pattern to template variables. The map must
be injective on each support. Require each resulting bundle to be allowed on its
image support. Different supports may land on the same $T$. In this case we
require each bundle there separately, even when their union would be forbidden.

Call a template **safe** when it admits no projection of any listed pattern. For
example a template permitting just the empty bundle and the all-negative clause
on every support is safe. In any putative pattern, setting the remaining
variables false would satisfy the other negative clauses after the target was
falsified.

### 3.2 The limit and a way to compute it

Let $E(s)$ be the maximum price of a safe template on $s$ variables. Define

$$
      \lambda=\sup_{s\ge k}\frac{k!E(s)}{s^k}.
$$

For every $s\ge k$,

$$
       \lambda\binom sk\ \le\ E(s)\ \le\ \lambda\,s^k/k!.       \qquad (3)
$$

The right inequality is the definition. For the left, take any safe template on
$q$ variables. Replace each variable by $t$ copies. On a support using $k$
distinct original variables inherit the original collection, transporting signs
with the variables. On any other support allow only the empty bundle. A
projection in this enlarged template would compose to one in the original, so
the new template is safe. Its price is $t^k$ times the old price.

Choose $s$ of the $qt$ variables uniformly. Expected price scales by
$\binom sk/\binom{qt}k$. Send $t$ to infinity and take the supremum over $q$ and
the starting template. This proves (3).

Thus $k!E(s)/s^k$ and $E(s)/\binom sk$ bracket $\lambda$ within $O_k(1/s)$,
using $0\le\lambda\le 2^k$. This search compares products of integers. The
computation can be extremely large. It plays no part in the running time of the
encoder.

### 3.3 Why this costs at least that many bits

Choose one bundle independently at each support in a maximizing template. Two
choices that differ give a clause $C$ in one formula and absent in the other.
Falsify $C$. The first formula has length one. A proof of length at most $d$ in
the second would give a forbidden pattern, even using just the identity
projection.

To make every original formula unsatisfiable reserve $d+1$ more variables and
append the same contradiction to all formulas. Use the unit $y_1$, the
implications $y_i\to y_{i+1}$ for $1\le i\le d$, and $\neg y_{d+1}$. Every
proper subset is satisfiable. The contradiction is disjoint from the variables
being tested. A proof of length at most $d$ uses only a proper subset of its
clauses. Fix its variables to satisfy that subset and restrict the proof as in
Lemma 3. This leaves a proof no longer than $d$ on the other variables alone.

No two choices may therefore have the same message, even for the weaker service.
There are $2^{E(n-d-1)}$ choices and fewer than $2^p$ strings of length below an
integer $p$. Equation (3) proves the lower bound in Theorem 1, allowing a bit
for rounding.

## 4. Recording clauses that pay for the others

We give the algorithm for large $n$. For bounded $n$ a bit map suffices. Record
all clauses shorter than $k$ in a bit map at cost $O_k(n^{k-1})$. Let $I_T$ be
the original bundle on each $k$-set $T$.

Take a vertex $(T,B)$ for each **nonempty** bundle on each $T$. There are
$M=(2^{2^k}-1)M_k(n)$ vertices. We can ask of a vertex whether $B\subseteq I_T$.
A positive answer lets us record the whole bundle as original clauses we will
keep.

For each listed pattern with $r$ supports and $v$ variables, make an $r$-uniform
multihypergraph on these vertices. Each injective assignment of the $v$
variables gives one edge consisting of its target vertex and the $r-1$ other
vertices. Call the latter the donors. Count repeated edges with multiplicity
throughout. There is a constant integer $C_{k,d}$ such that, putting
$D=C_{k,d}n^{v-k}$,

- every degree is at most $D$, and
- every pair degree is at most $D/n$.

Indeed one vertex fixes at least $k$ variable images up to boundedly many
choices. Two vertices in the same edge have distinct supports and fix at least
$k+1$. For example $(d+1)^2(k!)^2$ suffices for the constant.

### 4.1 Search with a distinguished target

Put $b=\lfloor n^{1/(4d)}\rfloor$. The next lemma modifies the
[search in the truth-table code](sat_bits.md#61-a-deterministic-search). We
state the details because the original input may contain an entire forbidden
configuration, and its target may itself be queried elsewhere.

**Lemma 4.** For one pattern we can record $O_d(M/b^2)$ positive vertices and
recover from them a live set inducing fewer than $MD/b$ edges. A removed vertex
either had a negative answer or is a singleton target with all donors from one
witnessing edge recorded. Both algorithms take polynomial time.

**Proof.** Start with all vertices live. While at least $MD/b$ edges remain, run
a phase. Start the phase with those edges at level $r$. Set

$$
 D_r=D,\quad D_{j-1}=D_j/b^4,\qquad
 a_r=1,\quad a_{j-1}=a_j/(8r).
$$

At level $j$ we have $j$-element edges with one remaining target. Every removed
donor on the way to this edge has been recorded. We maintain at least
$a_jMD_j/b$ edges, maximum degree at most $2D_j$ and pair degrees at most $D/n$.
In particular $D_1\ge D/n$.

At level one remove all vertices supporting singleton edges and end the phase.
There are at least $a_1 M/(2b)$ of them. These vertices are targets. All donors
of each original witnessing edge have been recorded.

At level $j\ge2$ start an empty list of edges of size $j-1$. Let $Q$ be the
vertices queried at this level, initially empty, and $U$ the vertices of degree
at least $D_{j-1}$ in the new list. Set $t=a_j M/(8b)$. While both sets have
size less than $t$, do the following.

1. Consider only the level-$j$ edges avoiding $Q\cup U$. At least
   $a_j M D_j/(2b)$ remain by the maximum degree bound.
2. Select a vertex $x$ occurring most often **as a donor** in those edges, with
   ties broken by index. Query $x$ and add it to $Q$.
3. On a positive answer record $x$. For each considered edge using $x$ **as a
   donor**, add that edge minus $x$ to the new list with its target unchanged.
   Recompute $U$.

Each considered edge has at least one donor. Thus a positive answer adds at
least $a_jD_j/(2b)$ edges by averaging over all $M$ vertices. An edge occurrence
contributes at most once. Pair degrees cannot increase. The degree of any one
vertex in the new list goes up in one step by at most $D/n\le D_{j-1}$, using
the pair bound with $x$. Vertices in $U$ get no further edges. The new maximum
degree is at most $2D_{j-1}$, so at most $2MD_{j-1}$ edges are added altogether.
There are at most $4M/(a_jb^3)$ positive queries at the level.

If $|Q|\ge t$, remove all negatively answered vertices in $Q$ and end the phase.
At least $t/2$ such vertices exist for large $b$. Otherwise $|U|\ge t$, so the
new list has at least

$$
      tD_{j-1}/(j-1)\ \ge\ a_{j-1} M D_{j-1}/b
$$

edges. Continue with that list at level $j-1$.

Every phase removes $\Omega_d(M/b)$ vertices and records $O_d(M/b^3)$. Store the
union of all positives. Replaying with yes exactly for recorded vertices makes
the same decisions by induction. A negative answer was outside the original
family of positive vertices and can never be recorded. All edge lists have
polynomial size. The degree scales can be compared by integer arithmetic.
$\square$

### 4.2 Encoding what survives

Run Lemma 4 separately for each pattern, always answering from the **original**
input. Intersect the live sets to get $U_*$. Define $\mathcal A_T$ to consist of
all bundles $B$ such that $(T,B')\in U_*$ for every nonempty $B'\subseteq B$.

From $I_T$ take the bundle $E_T$ of clauses whose singleton vertices survive in
$U_*$. Then $E_T\in\mathcal A_T$. Indeed a nonsingleton subbundle has a positive
answer, and only singleton targets can be removed without a negative answer.

Use fixed orders on supports and on bundles. Record the indices of the $E_T$ as
a single mixed-radix integer with bases $|\mathcal A_T|$. Its length is
$\lceil e(\mathcal A)\rceil$ bits. There is only one rounding. The decoder
reconstructs the same template from the positive records, then reads the integer
and recovers each $E_T$. It keeps

- the shorter clauses,
- all clauses in the recorded positive bundles, and
- all clauses in the $E_T$.

These are all original clauses. Every omitted original clause lost its singleton
vertex in some search. It could never have received a negative answer. Lemma 4
therefore supplies an edge whose original donors were recorded. Their clauses
alone give (2). Even if one of those donors lost its own vertex in another
search, its clauses remain in the decoded formula. This is the point of keeping
the positives.

The positive records cost $O_{k,d}(M\log n/b^2)$ bits with a count and
fixed-length vertex indices per pattern. Both algorithms can construct the
finite pattern list for fixed $k,d$. They can enumerate embeddings and compute
all the bases and their product in polynomial time. The product has only
$O_k(n^k)$ bits. The decoder can reject if a phase fails to shrink as required,
fields are invalid or the integer exceeds the specified range. The unary header
keeps its time polynomial even on malformed strings.

## 5. Why the surviving price is small

What we know about $\mathcal A$ is a bound on **injective** copies. We need a
bound also for projections, including ones that put two incompatible bundles on
the same support.

Fix a pattern on $v$ variables. There are $O_{k,d}(n^v/b)$ injective copies
allowed by $\mathcal A$, since each contributes a surviving edge of its search.
Consider a way of identifying variables to obtain $u$ distinct variables,
injectively on each support. Keep all required bundles as separate tests. Let
$\alpha$ be the number of injective occurrences of this image divided by $n^u$.

Split one identified variable into two copies. Require the old tests for
**both** choices of its copy. For independent uniform variables sampled with
replacement, conditional on all the other variables, the success probability is
squared. Its expectation is at least the square of the old probability. Perform
$v-u$ such splittings, always requiring every former choice. This gives at least
$\alpha^{2^{v-u}}$ before insisting on distinctness of the final draws. The
probability of any repeated draw is $O_{k,d}(1/n)$. An injective success
contains the original pattern, by using a separate copy for each original
variable. We have proved

$$
 \alpha^{2^{v-u}}\le O_{k,d}(1/b+1/n),\qquad
 \alpha=O_{k,d}(\eta),\qquad \eta=b^{-1/2^{V-k}}.
$$

This repeated squaring also works if the image required several different
bundles on one support. Each requirement is a test of membership in the
collection there.

Choose $s=\lfloor\eta^{-1/(V-k+1)}\rfloor$ variables without replacement. Inside
this sample, for every surviving image, replace the collection on one of its
supports by the singleton collection containing only the empty bundle. This
destroys the image and cannot create one. The expected loss is
$O_{k,d}(\eta s^V)$, since there are constantly many image types and a loss of
at most $2^k$ bits apiece. The result is safe. By (3),

$$
   e(\mathcal A)\frac{\binom sk}{\binom nk}
       \le \lambda s^k/k!+O_{k,d}(\eta s^V).
$$

Dividing by $\binom sk$ gives at most $\lambda+O_{k,d}(1/s+\eta s^{V-k})$ on the
right. This proves Theorem 1, including the records and shorter clauses, with
for example

$$
                  c=\frac{1}{4d\,2^{V-k}(V-k+1)}.
$$

The exponent is a worst-case guarantee. This algorithm makes no claim to
practical performance at small $n$.

## 6. The threshold at $2k+1$ lines

### 6.1 What can be read back

A refutation of length $l$ uses at most $(l+1)/2$ distinct inputs. Keep only the
ancestors of the final line. With $a$ inputs and $b$ inferences, the connected
underlying graph has at least $a+b-1$ edges and at most $2b$. Hence $a\le b+1$.
This argument permits unrestricted reuse of lines.

For $d<3$ an absent clause cannot be replaced. After falsifying it there is no
empty input, and every refutation needs at least two inputs and one inference.
All bundles are permitted. This gives $2^k$ bits.

Now allow each support its all-positive and all-negative clauses, independently.
We claim this costs two bits per support for every $d\le 2k$. Suppose the
missing target is all positive. On setting its variables false the surviving
positive clauses are nonempty. Each remaining negative clause still has $k$
literals. Every collection of at most $k$ such inputs is satisfiable. If all are
positive set every variable true. Otherwise choose one variable per positive
clause to set true and set the rest false. Fewer than $k$ variables are true, so
every negative clause holds as well.

The same argument works with signs interchanged. It applies inside any pattern
whose projection uses only these two signs, since the projection is injective on
each support. A refutation needs at least $k+1$ inputs and hence $2k+1$ lines.
The template is safe. This proves the two-bit lower bound.

### 6.2 Sign changes on a single support

For a safe template let $P_T$ be the set of clauses on $T$ whose singleton
bundle is allowed. Write the target as $C=a_1\lor\cdots\lor a_k$ with signed
literals $a_i$.

Suppose $P_T$ has another clause differing from $C$ in $\ell\ge2$ signs. Replace
the variables in those positions by fresh copies, writing $a'_i$ for the copied
literal with the original sign. Take the following donors.

- For each changed position $i$, use a copy of $C$ with just $a_i$ replaced by
  $a'_i$.
- Use the other clause with all changed positions copied. It has $\neg a'_i$ at
  those positions.

The donors have distinct supports and all project to available singletons. On
falsifying $C$ they give $\ell$ units and the clause of their negations. The
refutation takes $2\ell+1$ lines. Hence for $d\ge 2\ell+1$ such a pair cannot be
available. This is the
[doubling argument of Balogh and coauthors, Lemmas 4.1–4.2](https://arxiv.org/pdf/2209.04894v2#page=15)
with a proof length assigned to it.

For $\ell=1$ the two donors have the **same** support. They can be used if the
two clauses occur in an allowed bundle together. Thus for $d\ge3$ no bundle
contains two signs at distance one. Separate availability remains possible.

At $d\ge2k-1$ distinct available signs must have distance one or $k$. There can
be at most two. Two different neighbors of a fixed sign are distance two apart,
and its antipode is distance $k-1$ from each neighbor. Both distances are
forbidden for $k\ge3$. Consequently $|\mathcal A_T|\le4$, proving the upper
bound of two bits.

### 6.3 Saving one inference

At $d\ge2k+1$, a pair of available signs can differ in just one position. Give a
support with a single available sign weight one. A support with two signs points
at the differing variable and has weight $\log 3$, since the pair cannot occur
together. Empty supports have weight zero.

Take three supports consisting of the pairs of a triangle together with a common
set $B$ of $k-2$ other variables. Suppose one of them points at a triangle
vertex. We show this is impossible in a safe template.

Call the supports $A=B\cup\{t,w\}$, $D=B\cup\{u,w\}$ and $C=B\cup\{t,u\}$.
Suppose $A$ points at $w$. Use the same letters for clauses on the supports.
Choose any available signs for $C,D$ and choose $A$ with its literal at $w$
opposite to that of $D$.

Try $C$ as target. For each of its variables where at least one of the other two
clauses disagrees with $C$, introduce one twin. Use a copy of $C$ with that one
variable replaced to force the corresponding twin literal after falsifying $C$.
In $A,D$ replace each disagreeing occurrence by the twin. After the restriction,
resolve the resulting two clauses on $w$ and eliminate the other literals with
the forced units. With $j$ twins this uses $2j+3$ lines. The two clauses
containing $w$ have different supports, and neither is a copy of the target. All
donors project to allowed singletons.

The direct use of this construction, as in
[Proposition 4.8 of Balogh and coauthors](https://arxiv.org/pdf/2209.04894v2#page=17),
could require $j=k$. We need $j\le k-1$. This already holds if either of the
signs at $t,u$ agrees with $C$ in its other occurrence. If **both** disagree,
change the target to $A$, choosing its sign at $w$ to **agree** with $D$. Use
$C,D$ as donors with opposite signs at $u$. Now $w$ needs no twin. In either
case $2j+3\le2k+1$, contradicting safety.

### 6.4 Summing the prices

This is precisely the forbidden partially directed triangle of
[Balogh and coauthors, Theorem 1.15](https://arxiv.org/pdf/2209.04894v2#page=6).
The directions on the other two supports can be ignored. Their theorem bounds
the total weight by $(1+o(1))\binom sk$, even with a coefficient strictly above
$\log 3$ on the pointed edges. Together with (3) this gives $\lambda\le1$.
All-negative clauses gave the other inequality.

For $k=3$ one can see this last step directly. In an ordinary graph on $p$
vertices in which no marked edge lies in a triangle, give marked edges weight
two and the rest weight one. The sum is at most $p^2/2$. If there is a marked
edge, remove its two endpoints. The degrees sum to at most $p$, so the weight
lost is at most $2(p-1)$. Induct on the remaining $p-2$ vertices. Without a
marked edge the claim is immediate.

At each variable of the triple system, make the graph of pairs completing a
triple with it. Mark a pair if the triple points at one of the pair. Our
forbidden configuration precludes any triangle on a marked edge. Summing, with
$a$ ordinary triples and $b$ pointed ones, gives $$
          3a+5b\le s(s-1)^2/2.
$$ Since $\log 3<5/3$, this suffices.

## 7. The remaining case for triples

A proof with at most four lines has at most two inputs. Unless one is empty, two
clauses alone are unsatisfiable precisely when they are opposite units. This
gives a three-line proof. Therefore the lists of obstructions for three and four
lines have the same effect.

The possible signs on a triple are the eight vertices of the Boolean cube. Call
the set of individually available signs its **color**. For a color $m$ let
$i(m)$ count its subsets containing no adjacent pair of cube vertices, including
the empty subset. There are $i(m)$ possible bundles after forbidding
simultaneous neighbors. The full cube has 35.

The only other obstruction consists of three triples on four variables, one
variable common to all three. Select one available sign pattern from each
triple. The signs agree on the common variable and disagree at **exactly one**
of the other three variables, each of which occurs twice.

Indeed to obtain opposite units after falsifying a target, the two witnesses
must each use two of its three variables and one outside variable. If they use
the same two they are simultaneous neighbors. Otherwise their signs on the
target must agree with it, and their outside signs differ. Conversely, take the
triple omitting the variable of disagreement as target. No projection of this
second configuration can identify any of its four variables, since every pair
occurs together.

### 7.1 A three-group construction

Split the variables as equally as possible into groups numbered $0,1,2$
cyclically. Represent the two signs by zero and one.

- On a triple from three groups allow the four patterns of even parity.
- On a triple from one group allow $000$ and $111$.
- On a triple with two variables in group $a$ and one in group $b$, give the two
  in $a$ a common bit $z$. Give the other variable bit $z$ if $b=a+1$ modulo
  three and zero otherwise. Allow both choices of $z$.

No two patterns in any one color are neighbors. To check the other obstruction,
fix a common variable in group $a$ with common sign $b$. Define $q$ on variables
to have value $b$ in group $a-1$ and zero elsewhere. In every allowed triple
containing this signed variable the other two signs satisfy $$
                    s_x\oplus s_y=q(x)\oplus q(y).
$$ Indeed if $x,y$ are in the same group both sides vanish. If one is in group
$a$, the other has sign $b$ in the next group and zero in the preceding group.
In the remaining case all groups differ, so both sides equal $b$ by even parity.

Xor the three equations for the three triples. Each $q$ occurs twice, so the
number of disagreements is even. Exactly one is impossible.

We may therefore take all subsets of each color. A fraction tending to $2/9$ of
supports meet all three groups. Their price is four, and every other price is
two, giving $2+2(2/9)=22/9$.

### 7.2 An upper bound by averaging over pairs

Here is a finite certificate for the upper bound. The method is a small instance
of the nonnegative square argument in
[Razborov's flag algebras, Theorem 3.14](https://www.ias.edu/sites/default/files/math/csdm/05-06/arazborov_flag_algebras.pdf#page=29).
We include both the averaging proof and the details of the finite verification.

Encode a color on an ordered triple as an eight-bit integer $m$. The bit at
position $s$ records availability of the sign pattern whose bit $j$ is the sign
in position $j$, with positions starting at zero. The
[table](../knowing/experiments/resolution_weights.py) gives a vector $f(m)$ of
two integers divided by $10^5$. Complementing the sign of the last variable
exchanges the two four-bit halves of $m$. Use the smaller of those two integers
as the key. There are 136 keys.

On four distinct positions, write $m_T$ for the color on triple $T$. For each
pair $P$ consider the two triples containing it. Order both with $P$ first, in
the same order, and change signs on $P$ the same way in both. Let $Q_P$ be the
dot product of their two vectors averaged over the two orders and the four sign
changes on $P$.

**Finite inequality.** For every coloring of the four triples avoiding the
second obstruction in §7,

$$
    \frac14\sum_T\log i(m_T)+\frac16\sum_P Q_P
                 \ \le\ \frac{25107}{10000}.                   \qquad (4)
$$

**Verification.** The [checker](../knowing/experiments/check_signed_triples.py)
uses the standard Python library. For each choice of three supports, tabulate
which patterns on the third complete the obstruction with any selected patterns
on the first two. This is a union over pairs of individual patterns. Use these
tables to enumerate four colors, eliminating exactly the forbidden choices.

Both sums in (4) are invariant under permutations of the four variables and
individual sign changes. The averaging over pair orders and flips and the rule
for the last sign ensure this for the second sum. We can therefore put in first
place a color smallest among all four colors under all signed permutations, in
its least orientation. Require the other three integers to be no smaller. The
checker visits 1,068,554 cases this way. For each color it substitutes the
following upper bound for the logarithm,

$$
       \frac{\text{bit length of }(i(m)^{100000}-1)}{100000},
$$

with zero bits for zero. After multiplication by $48\cdot10^{15}$, every
calculation uses integers. The maximum upper bound obtained is

$$
         \frac{120512771628800000}{48000000000000000}
                     < 2.5107 .
$$

Numerical optimization helped find the two columns. The verification uses only
the displayed scale, the integers in the table and the enumeration.

**Averaging.** Given a safe template on $s$ variables, sample four variables
independently, uniformly and with replacement. Use the original color on triples
with distinct variables and the empty color otherwise. This is a legitimate
four-position coloring. We could choose distinct copies of all four draws in the
enlarged template of §3.2. Their signs have exactly these possibilities.

For a fixed pair, condition on its two draws, order and sign changes. The two
remaining draws are independent and uniform. Their vectors are independent with
the same conditional mean. The expected dot product is the squared norm of that
mean, hence nonnegative. Thus the expected second sum in (4) is nonnegative.

A triple of independent draws gives each distinct support probability $6/s^3$. A
repeated draw has price zero, and each actual price is at most $\log i(m_T)$.
Taking expectations in (4) gives $6e(\mathcal A)/s^3\le 2.5107$. Taking the
supremum proves Theorem 2. $\square$

## 8. Verification and limitations

The
[Lean development](../knowing/lean/README.md#storing-formulas-for-later-proofs)
checks the input count with shared lines and the test for an absent all-positive
or all-negative clause.
[StoredProofs](../knowing/lean/Knowing/StoredProofs.lean) proves the simulation
for arbitrary extra clauses and restrictions given local proofs for the missing
clauses. [PairCertificate](../knowing/lean/Knowing/PairCertificate.lean) proves
the averaging implication given a pointwise inequality. The enumeration of (4)
is an independent integer computation. The template optimization, search,
asymptotic bounds and application of the partially directed hypergraph theorem
are paper proofs.

The [local tests](../knowing/experiments/check_stored_proofs.py) encode and
decode all 4,096 subsets of the two-variable clauses on three variables. In this
small test each level makes just one query per phase. The tests replay 3,612
three-line replacements. They also check 18,720 signed triangles for
$2\le k\le5$, including 4,680 changes of target in §6.3. The integer checker
additionally checks 4,896 sign choices for the three-group construction.

The leading constant for triples at factor three remains open within the stated
interval. Our lower bounds depend on the ability to ask questions after storage.
They do not apply to a compressor required only to preserve a single bit about
the original formula. In particular, they give no separation of complexity
classes.
