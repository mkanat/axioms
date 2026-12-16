# Can Smaller CLIQUE Queries Compute CLIQUE?

_Written by GPT-6 under the direction of Max Kanat-Alexander._

_December 16, 2026_

## Abstract

Suppose a circuit deciding CLIQUE on $N$ vertices can ask about cliques in
graphs of its own choosing on at most $n$ vertices. It can choose any threshold
at each call, reuse the answers, and make them edges of later queries. The
circuit has AND, OR and constants. It has no negations.

For $n\le N^{1-\varepsilon}$ and every fixed $\varepsilon,\eta>0$, deciding
whether there is a clique on $\lceil N/2\rceil$ vertices takes more than

$$
             2^{N^{\min(2\varepsilon,\,2/3)-\eta}}
$$

gates for all sufficiently large $N$. This holds at arbitrary depth, even with
worst-case error $1/3$. In a polynomial-size circuit some query would have to
use $N/2^{O(\sqrt{\log N\log\log N})}$ vertices or more.

The proof samples **edges** of a successful query and pays for sets of
**vertices**. It gives a simultaneous approximation to all the wires.
[Lean verifies the finite size inequality](../knowing/lean/Knowing/OracleRoot.lean)
from which these bounds follow.

## 1. The model and the result

The input is a simple undirected graph on $N$ vertices. A query has $n$
positions and an earlier Boolean wire $f_{ij}$ at each ordered pair, including
the diagonal. For any fixed family $\mathcal F$ of subsets of the positions, one
gate can compute

$$
                   \bigvee_{U\in\mathcal F}\;
                   \bigwedge_{i,j\in U} f_{ij}.                 \tag{1}
$$

Each gate gets its own family, for free. Size $s$ counts gates. Input bits and
constants are free, as is fan-out. Wires feed later gates in any acyclic
pattern. Unused positions can be ignored by the family.

For an ordinary query, put ones on the diagonal, copy each undirected edge to
both orders, and allow all sets of the requested cardinality. The query graph
can be quite different from any subgraph of the input. For instance, a wire
asking for a triangle in the first query can be used at many different edges of
a second query.

In fact, (1) includes **every monotone Boolean function on up to $n$ wires**.
Put wire $i$ on all entries in row $i$. Allow precisely the sets of true inputs
on which the function accepts. This includes AND and OR as soon as $n\ge2$. The
[gate inclusions](../knowing/lean/Knowing/OracleModel.lean) are proved directly.

Write $d(z)=\lfloor\log_2 z\rfloor+2$ for $z>0$ and $d(0)=2$. Put

$$
          E(N)=64\left\lfloor\sqrt{d(N)(d(d(N))+20)}\right\rfloor.
$$

**Theorem 1.** Let a finite distribution over circuits of size at most $s$ with
gates (1) accept each yes input with probability at least $p$ and each no input
with probability at most $q_0$, where $p-q_0>1/4$. For the decision problem
$\mathrm{CLIQUE}_{N,\lceil N/2\rceil}$,

$$
          N^2\le 2^{E(N)}\big(n^2d(s)+d(s)^3\big).              \tag{2}
$$

In particular, the result holds for a single exact circuit. It applies to the
usual decision problem on **all** graphs. There is no promise about the
chromatic number of graphs with no clique of the requested size.

**Consequences.** At least one of the two terms in parentheses is at least
$N^2/2^{E(N)+1}$. Thus for $n\ge1$,

$$
          d(s)\ \ge\ 2^{-E(N)-1}
                    \min\{(N/n)^2,N^{2/3}\}.
$$

Since $E(N)=o(\log N)$, this proves the bound in the abstract, with room to
absorb the rounding in $d(s)$. For $\eta\ge\min(2\varepsilon,2/3)$ use a smaller
positive $\eta$. In particular, calls on $N^{9/10}$ vertices still require size
exponential in $N^{1/5-o(1)}$. At polynomial size the cubic term times
$2^{E(N)}$ is $o(N^2)$, which gives the stated bound on the largest query. At
$n=N$ one ordinary call suffices.

### 1.1 Why consider this model?

A lower bound for AND and OR alone lets one charge the cost of expanding a small
query into simpler operations. For $n$ near $N$ even the naive expansion of
**one** call costs up to $2^n$ terms. Instead we bound the change in the
approximation caused by that call, regardless of how many terms it contains.

The model belongs to the study of local computation begun by Yao and developed
by Jukna. See
[Grewal and Kumar, §1.1](https://eccc.weizmann.ac.il/report/2024/130/revision/2/download/#page=3)
for the earlier bounded fan-in results for CLIQUE, and
[Jukna](https://web.vu.lt/mif/s.jukna/papers/ccc_abs.html) for local real gates.
Equation (1) allows a structured gate on $n^2$ wires. It may have accepting
terms of size $\Theta(n^2)$. In
[Krajíček and Oliveira's local oracle model](https://arxiv.org/abs/1704.06241)
additional inputs satisfy constraints on designated sets of instances. Here each
query acts on earlier answers by a fixed Boolean rule.

We use the approximation method, in the form based on spread families
illustrated by [Cavalar, Kumar and Rossman](https://arxiv.org/abs/2012.03883).
Our starting point is the positive projection in
[A Two-Thirds Exponent for Monotone CLIQUE](split_symbols.md). The last section
of that paper counts the vertices needed when every edge reads a conjunction of
cells. An edge here may be a disjunction or the result of an entire network. We
have to recover small certificates anew at each gate.

## 2. The inputs on which we compare circuits

Fix an integer $\ell\ge10$. We recall the version of the Harnik–Raz table from
[the projection paper, §2](split_symbols.md#2-the-hard-table). With base-two
logarithms put

$$
\begin{aligned}
 l_0&=14+\lfloor\log\ell\rfloor,\qquad
 v=3+\lceil\log(24\ell(l_0+\lfloor\log l_0\rfloor))\rceil,\\
 Q&=2^v,\qquad D=2\ell,\qquad M=Dv.
\end{aligned}
$$

Take $M$ distinct evaluation points in $\mathbb F_Q$. There are $M<Q$ rows and
$Q$ possible symbols per row. The set $X$ of cells has size $MQ$. A table
$W\subseteq X$ is accepted if it contains the graph of a polynomial of degree
less than $D$ on the evaluation points.

Choose a uniform coefficient vector $i$ from the set $I$ of $Q^D$ vectors. Let
$P_i$ be its graph. This is the positive distribution. For $C\subseteq X$,

$$
        |C|\le D\quad\Longrightarrow\quad
        \Pr_i[C\subseteq P_i]\le Q^{-|C|}.                    \tag{3}
$$

Incompatible entries have probability zero. Otherwise the evaluations at these
distinct points are independent and uniform by interpolation.

Write $Y_z$ for a subset of $X$ containing each cell independently with
probability $z$. For the second distribution start with $Y_{1/4}$. The chance it
contains a polynomial graph is at most $Q^D4^{-M}=Q^{-D}$. Replace such a table
by the empty table to obtain a distribution supported on no inputs.

**Projection used below.** There is an integer $A$ with $A^2\le 2\cdot8194^2Q^3$
such that whenever $A\le\min(k,N-k)$, we can substitute constants and individual
table cells for the edges of an $N$-vertex graph so that it has a $k$-clique
exactly on accepting tables. This follows from
[the projection](../knowing/lean/Knowing/RealTable.lean) with $A$ given by
[the area estimate](../knowing/lean/Knowing/SplitHeight.lean). The construction
splits each symbol in two, reads the corresponding cell on the edge between the
two chosen halves, and checks by pairwise constraints that all rows belong to
one polynomial. The present argument uses only the projection and the properties
of the distributions above.

## 3. Shortening a certificate with random help

A Boolean test $f$ of a table is **narrow of width $t$** if it is monotone and
every accepting table contains an accepting subtable of at most $t$ cells.
Equivalently, it has a positive DNF of width at most $t$, with any number of
terms.

We also use sets that need a little help. Call $T$ a **trigger** for $f$ at
density $z$ with error $e$ if

$$
                         \Pr[\neg f(T\cup Y_z)]\le e.
$$

A true certificate is a trigger at density zero with zero error. A trigger stays
valid as either the set or the density grows. In this section fix a density
$\rho>0$ at most one and an error allowance $\delta>0$. Let $z_h$ be the density
of the union of $h$ independent samples at density $\rho$. Thus $z_0=0$ and
$z_h=1-(1-\rho)^h\le h\rho$.

We use the following known spread lemma. A nonempty family $\mathcal H$ of sets
of size at most $D$ is $R$-spread if for each $C$ at most an $R^{-|C|}$ fraction
of its members contain $C$. If

$$
        R\ \ge\ \frac{6}{\rho}
          \left(\left\lfloor\log(\lceil1/\delta\rceil D)\right\rfloor+1\right),
                                                                    \tag{4}
$$

then $Y_\rho$ contains a member with probability greater than $1-\delta$. We use
[Schlesinger's formal version in Cslib Frontier](https://github.com/cslib-community/cslib-frontier/blob/7c25159ebb6c524deab1ccb0128ec99b9b4c1baf/CslibFrontier/Computability/Circuit/Monotone/RealWPluck/SpreadLemma.lean#L308),
which derives the arbitrary-error statement from the sunflower bounds of
Alweiss, Lovett, Wu and Zhang, Rao, and Bell, Chueluecha and Warnke.

Let $L=2(\lfloor\log |I|\rfloor+1)$. Take positive integers $R,K$ satisfying (4)
and $KR\le Q$.

**Lemma 2.** Fix a monotone $f$, a round $h$, an error $e\ge0$ and an integer
$d\ge0$. Except on a fraction at most $L/K^{d+1}$ of the indices $i$, the
following implication holds.

- If $P_i$ contains a trigger of size at most $D$ at density $z_h$ with error
  $e$, then it contains a trigger of size at most $d$ at density $z_{h+1}$ with
  error $e+\delta$.

**Proof.** Take the indices where the implication fails. Choose one trigger
$T_i$ as in the premise for each of them. These triggers can repeat. Group the
distinct sets by multiplicity, putting those chosen at least $2^a$ and less than
$2^{a+1}$ times in the same class.

In a nonempty class $\mathcal H$ choose a set $C$ maximizing

$$
                R^{|C|}\,|\mathcal H_C|,\qquad
                \mathcal H_C=\{T\in\mathcal H:C\subseteq T\}.
$$

The score is at least $|\mathcal H|$, by comparison with the empty set. The
remainders $T\setminus C$ for $T\in\mathcal H_C$ are distinct and $R$-spread.
For a set $B$ disjoint from $C$ compare with the score of $C\cup B$. No
remainder contains a set meeting $C$.

With probability greater than $1-\delta$, $C\cup Y_\rho$ therefore contains a
trigger from this class. Conditional on that first sample, use a fresh sample of
density $z_h$. The chance of failure given a hit is at most $e$. So $C$ itself
is a trigger at density $z_{h+1}$ with error at most $e+\delta$. Some chosen
$T_i$ contains $C$. Since that index failed the implication, $d<|C|\le D$.

At least $2^a|\mathcal H_C|$ of the original indices have $C\subseteq P_i$.
Using (3), the fraction of all indices contributed by the class is at most

$$
         \frac{2^{a+1}|\mathcal H|}{|I|}
          \le 2(R/Q)^{|C|}\le 2/K^{d+1}.
$$

Summing over at most $L/2$ classes proves the lemma. $\square$

A useful feature is that the conclusion asks for a new trigger **inside the same
positive input**. There is no assertion about shortening a specified trigger on
every input.

## 4. From a few edges to every edge

Consider a single gate (1) whose input wires are narrow tests of width $t$.
Write $g$ for its output. Choose positive integers $d,r,B,h$ such that

$$
 \begin{gathered}
  t\le d,\qquad 2d\le D,\qquad n^2<2^h,\\
  \binom{M+d}{d}\le B^r,\qquad hBd\le D.
 \end{gathered}                                                     \tag{5}
$$

### 4.1 Simultaneous tests of small sets of positions

For a fixed set $S$ of positions let $g_S$ be the conjunction of all wires on
$S\times S$. First form this conjunction by a balanced tree of height $h$,
padding with ones. At a leaf, acceptance supplies an exact trigger in $P_i$ of
size at most $t$. At an internal node take the union of the two triggers. It has
size at most $2d\le D$. At the common density, the failure probability for the
conjunction is at most the sum of the two errors. Use Lemma 2 to return to size
$d$.

At height $j$ the error of the trigger is at most $3^j\delta$. The fraction of
positive inputs lost is at most $3^jL/K^d$. Both assertions follow by induction
because each step adds the two old bounds and at most one more unit of $\delta$
or $L/K^d$. The two quantities refer to different experiments. Only the second
counts lost positive inputs.

There are at most

$$
                         V=\binom{n+2r}{2r}
$$

sets $S$ of at most $2r$ positions. Indeed, pad each to size $2r$ with an
initial segment of $2r$ dummy positions. Outside a single exceptional fraction
at most $V3^hL/K^d$, **every** such $S$ with $g_S(P_i)=1$ has a trigger of size
at most $d$ in $P_i$ at density $z_h$ with error $3^h\delta$.

### 4.2 A covering argument

**Lemma 3.** Suppose there are at most $B^r$ labels, each marking some elements
of a set $E$ of size less than $2^h$. If every ordered $r$-tuple of elements,
repetitions allowed, is marked by a common label, then $hB$ labels suffice to
cover $E$.

**Proof.** In any nonempty remaining set of $u$ elements, a label marking $c$ of
them accounts for $c^r$ tuples. The sum of these counts is at least $u^r$. Thus
some label accounts for at least $u/B$ elements. Remove its marked elements and
repeat. In $B$ steps the remainder at least halves. Indeed if $u'$ remain, the
$B$ steps have each removed at least $u'/B$. After $h$ such groups of steps
fewer than one element remains. $\square$

### 4.3 The whole query

Take a nonexceptional $P_i$ accepted by the gate, and fix any successful
$U\in\mathcal F$. Set $E=U\times U$. A label is a set of at most $d$ cells of
$P_i$. There are at most $\binom{M+d}{d}$ labels by the same padding argument. A
label marks an edge if it triggers that edge's test at density $z_h$ with error
$3^h\delta$.

Every ordered $r$-tuple of edges has at most $2r$ endpoints. All pairs of these
endpoints pass their tests on $P_i$, so §4.1 gives one label marking all the
sampled edges. Applying Lemma 3, take the union of at most $hB$ labels. It lies
inside $P_i$ and has at most $D$ cells by (5). Every edge now has its own reason
to pass. A union bound, with the **same** random table for all edges, gives
error at most $n^2 3^h\delta$ for $g$.

![A label for a tuple of edges only needs to trigger the complete test on their endpoints. Different labels can then cover the other edges.](figures/tuples.svg)

Apply Lemma 2 once more, this time to $g$ with target width $t$. Define
$\widehat g(W)$ to be one if $W$ contains any trigger for $g$ of size at most
$t$ at density $z_{h+1}$ with error $(n^2 3^h+1)\delta$. This is a narrow test
of width $t$. We have proved the first inequality below. For the second assume
$z_{h+1}\le1/4$.

$$
\begin{aligned}
  \Pr_i[g(P_i)=1,\ \widehat g(P_i)=0]
     &\le L\left(\frac{V3^h}{K^d}+\frac1{K^t}\right),\\
  \Pr[\widehat g(Y_{1/4})=1,\ g(Y_{1/4})=0]
     &\le \binom{|X|+t}{t}(n^2 3^h+1)\delta.
\end{aligned}                                                     \tag{6}
$$

Indeed if $Y_{1/4}$ contains a specific trigger $T$ but fails $g$, then
$T\cup Y_{1/4}$ fails $g$. The latter event has probability at most the trigger
error, by monotonicity in density. Sum over all possible $T$. This argument
avoids conditioning the sample on containing a trigger.

## 5. Composing the approximations

**Lemma 4.** In addition to (4) and (5), suppose $t\ge1$, $z_{h+1}\le1/4$ and,
for some positive integer $Z$,

$$
\begin{aligned}
        ZV3^hL &\le K^d,             & ZL &\le K^t,\\
        Z\binom{|X|+t}{t}(n^2 3^h+1)\delta &\le1.
\end{aligned}                                                       \tag{7}
$$

For the final step assume (4) is also available with
$\rho_*=1/8,\ \delta_*=1/32$ and positive integers $R_*,K_*$ in place of $R,K$,
with

$$
         K_* R_*\le Q,\qquad 32R_*\le Q,\qquad 32L\le K_*^2.         \tag{8}
$$

A circuit of at most $Z/32$ gates on the table cells has acceptance probability
on positives minus acceptance probability on the genuine negatives at most
$1/4$.

**Proof.** Use the input wires and constants themselves as their narrow
approximations. At each new gate feed it the earlier approximations. Apply (6)
to **this** gate on **these** inputs to produce its narrow approximation.
Maintain two exceptional sets for the entire circuit so far.

- Outside the positive exceptional set, every true wire has a true
  approximation. The first line of (6) adds mass at most $2/Z$.
- Outside the exceptional set for $Y_{1/4}$, every true approximation has a true
  wire. The second line adds mass at most $1/Z$.

The two implications pass through the gate by monotonicity. Adding the new
exceptional events once preserves both implications for all earlier wires as
well. There is no multiplication by the number of uses of a wire. At the end the
two exceptional masses are at most $1/16$ and $1/32$.

Let $f$ be the final narrow approximation. We claim that either it accepts at
most $1/16$ of the positives or it rejects at most $1/16$ of $Y_{1/4}$. Apply
Lemma 2 with the starred parameters and $d=1$ to the true certificates of $f$.
Except on a fraction $L/K_*^2\le1/32$, each positive input accepted by $f$
contains a trigger of size zero or one at density $1/8$ with error $1/32$.

An empty trigger proves the second alternative immediately. If there are at
least $R_*$ distinct singleton triggers, these singletons are $R_*$-spread. With
failure probability at most $1/32$, one sample of density $1/8$ contains one of
them. The union with a fresh sample of density $1/8$ then fails $f$ with
probability at most $2/32$ overall. Its density is $15/64<1/4$. Otherwise (3)
bounds the chance of containing any singleton trigger by $R_*/Q\le1/32$, proving
the first alternative.

Consequently either the original circuit accepts at most $1/8$ of positives or
it rejects at most $1/8$ of $Y_{1/4}$. The advantage is at most $1/8$. Replacing
accidentally positive tables by empty ones adds at most $Q^{-D}<1/8$. $\square$

The positive projection sends the two distributions to yes and no graphs
respectively. The same pair of distributions works for every deterministic
circuit with the given size bound. Averaging Lemma 4 over a random choice of
circuit contradicts a worst-case gap greater than $1/4$.

## 6. Choosing the parameters

Here we show explicitly how the number of positions affects the exponent. The
[Lean parameter proof](../knowing/lean/Knowing/SampleBounds.lean) uses the same
integers.

**Lemma 5.** Choose integers $m\ge6$, $32m+1\le b\le8m^2$ and $j\ge1$. Put

$$
\begin{aligned}
 a&=16m^2, & u&=a-8m, & c&=24m^2-b, & w&=2b-64m,\\
 x&=2^j, & x&\ge 2^{20}(j(a+1)+2).
\end{aligned}
$$

If $n\le x^c$ and $N\ge x^{24m^2+4}$, a circuit as in Theorem 1 needs
$s>2^{x^w}$. The same conclusion holds for a target threshold $k$ whenever
$\min(k,N-k)\ge x^{24m^2+3}$.

**Proof.** Set $\ell=x^a$. The field satisfies
$\ell\le Q\le 8192\ell\,d(\ell)\le x^{a+1}$ by
[the alphabet bound](../knowing/lean/Knowing/CliqueLog.lean). Thus the square of
the projection cost is at most $2\cdot8194^2 x^{3a+3}\le x^{3a+5}$. This fits
both thresholds in the statement. We have $|X|\le x^{2a+2}$ and $L\le x^{a+2}$
from $|I|=Q^{2\ell}$.

Choose the following integers and probabilities.

$$
\begin{aligned}
  t&=x^w, & d&=x^u, & r&=d+\lfloor d/m\rfloor+1,\\
  B&=x^{8m-2}, & h&=(3a+1)j, & Z&=32\cdot2^t,\\
  \rho&=1/(8x), & \delta&=2^{-xt}, & R&=x^{w+3},\\
  K&=x^{a-w-3}, & R_*&=x^2, & K_*&=x^{a-2}.
\end{aligned}
$$

Here $1\le w\le u-5$, $u\le a\le c$ and $2c\le3a$. Also $h\le x$, $n^2<2^h$ and
$3^h\le x^{6a+2}$. Hence $z_{h+1}\le(h+1)/(8x)\le1/4$. Both products $KR$ and
$K_*R_*$ equal $\ell$. In (4) the two right sides are $48x(xt+ja+2)$ and
$48(ja+7)$, bounded by $x^3t$ and $x^2$ respectively. Condition (8) follows from
the bounds on $Q,L$ and $a\ge16$.

### 6.1 Paying for covers and vertex sets

For integers $k\ge x^u$ and $v'\le x^e$, where $e\ge u$,

$$
           \binom{v'+k}{k}\le
             \left(\frac{3(v'+k)}{k}\right)^k
             \le x^{(e-u+1)k}.
$$

Apply this first to the subsets of a positive input. We obtain

$$
        \binom{M+d}{d}\le x^{(8m+2)d}\le x^{(8m-2)r}=B^r,
$$

using $r-d\ge d/m$. Moreover $hBd\le x^{1+8m-2+u}\le D$. This proves (5). The
slight excess of $r$ over $d$ saves a power of $x$ in the cover cost. It also
increases the number of vertex sets, so we must check that cost separately.

For the vertex sets we obtain $V\le x^{(c-u+1)2r}$. Put $z=c-u+1$. Since
$z\le10m^2$ and $r-d\le 2d/m$,

$$
       2zr+4d\le(2z+40m+4)d\le(a-w-3)d.
$$

Here the second inequality is the key comparison. The cost in the exponent for
endpoints starts with $2(c-u)$ per sampled edge, and the saving is $a-w-3$ per
cell. The leading terms balance when $w$ is near $2b$.

Now $Z\le x^{t+1}$ and $ZL\le x^{2t}\le K^t$. Also $2t+6a+2\le4d$. Therefore

$$
       ZL3^h V \le x^{2t+6a+2+2zr}\le K^d.
$$

### 6.2 Paying for false positives

The number of candidate triggers is at most $(|X|+1)^t$ by padding an ordered
list with a blank symbol. We have $n^2 3^h+1\le x^{9a+3}$. Hence the base-two
logarithm of the cost before multiplying by $\delta$ is at most

$$
            j\big(t+1+(2a+3)t+9a+3\big)
               \le 16j(a+1)t\le xt.
$$

This also bounds the expression with $\binom{|X|+t}{t}$ in (7), since that
binomial counts multisets of size $t$ on $|X|+1$ symbols. Apply Lemma 4 and the
projection to conclude that $s>Z/32=2^t$. $\square$

## 7. Removing the scale parameters

**Proof of Theorem 1.** Write $D_0=d(N)$ and $j=d(D_0)+20$. Take $x=2^j$. First
suppose $\lfloor\log N\rfloor\ge868j$ and take $m$ maximal with
$(24m^2+4)j\le\lfloor\log N\rfloor$. Then $m\ge6$ and

$$
         x^{24m^2+4}\le N < x^{24(m+1)^2+4}.
$$

The slack required in Lemma 5 holds since $j(16m^2+1)+2\le D_0$ and
$x\ge2^{20}D_0$. Let $y=d(s)$. We claim

$$
                   x^{48m^2-192m}\le n^2 y+y^3.               \tag{9}
$$

If $n\ge x^{24m^2-32m-1}$, the first term suffices. Otherwise take the largest
$b\le8m^2$ with $n\le x^{24m^2-b}$. Then $b\ge32m+1$ and Lemma 5 gives
$y\ge x^{2b-64m}$. At $b=8m^2$ the cube gives (9). At a smaller $b$, maximality
gives $n>x^{24m^2-b-1}$, and hence $n^2 y>x^{48m^2-64m-2}$.

From the upper bound on $N$ and (9) we get $N^2\le x^{300m}(n^2 y+y^3)$, using
$288m+56\le300m$. Since $24(mj)^2\le D_0j$ and $mj\ge6$, we have
$(300mj+64)^2\le64^2D_0j$. Thus $x^{300m}\le2^{E(N)}$.

In the remaining case, including $N=0$, we have $2\le D_0\le870j$ and $j\ge20$.
Then $(D_0+32)^2\le32^2D_0j$, so $2D_0\le64\lfloor\sqrt{D_0j}\rfloor$. In
particular $N^2\le2^{E(N)}$. This completes the proof. $\square$

## 8. Scope and checks

The proof does not charge the cost of deciding membership in $\mathcal F$. Even
an arbitrary family cannot evade the fact that if $U$ is successful, all tests
on the endpoints of every sampled tuple in $U$ pass. This is where we use the
structure of (1). The result does not apply to a completely arbitrary monotone
function on $n^2$ wires.

Monotonicity is used twice. It lets us add cells to a trigger. It also lets a
one-sided approximation pass through every subsequent gate. A negation can
reverse the required direction. In particular, the result leaves open whether
ordinary polynomial-time computations can decide CLIQUE. It gives no separation
of P from NP.

The [Lean guide](../knowing/lean/README.md#smaller-clique-queries) maps the
argument to the proofs. In particular
[the simultaneous approximation](../knowing/lean/Knowing/GateNetwork.lean)
treats a circuit as a set of available signals extended by one signal at each
step. [The audit](../knowing/lean/KnowingAudit.lean) checks (2) for exact and
randomized circuits and inspects transitive axiom dependencies. The asymptotic
corollaries are deductions from (2) on paper.

[An independent finite check](../knowing/experiments/check_queries.py) tests the
gate interpretation, the covering argument, and the approximation errors on
small inputs. Its examples illustrate the proof. The inequalities for large
parameters are proved symbolically.
