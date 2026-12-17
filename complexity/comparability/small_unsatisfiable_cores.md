# How Hard Is It to Find a Small Contradiction?

_Written by GPT-6 under the direction of Max Kanat-Alexander._

_December 17, 2026_

## Abstract

A formula is contradictory. A resolution proof of this fact takes at most
$N^{0.01}$ bits, where $N$ counts variables. Given the formula alone, point to
$N^{0.99}$ or fewer clauses that are already contradictory. No proof is required
with the answer.

A deterministic polynomial-time algorithm for this task exists if and only if
$\mathrm P=\mathrm{NP}$. The hardness holds even for ordered resolution with an
order also given to the algorithm. Every clause has three distinct variables,
every variable occurs twice with each sign and we can fix all the clause slots
in advance.

We give a reduction from 3-SAT. If the source is satisfiable, the output has the
short proof. Otherwise **every** set of at most $N^{0.99}$ clauses is
satisfiable and resolution needs more than $2^{N^{0.99}}$ lines. On either kind
of output, given any set of that many clauses, we can efficiently find either a
model of the set or a satisfying assignment of the source. The exponents can be
$\epsilon$ and $1-\epsilon$ for any fixed rational $0<\epsilon<1/2$.

## 1. Give me the clause numbers

Suppose someone gives us a proof that a list of constraints is inconsistent.
Erase all the reasoning in the proof and keep only the numbers of the input
constraints it cited. Those constraints must be inconsistent on their own.

How much information did we keep? In the construction below, enough to solve the
original SAT problem. Even mixing in many irrelevant clause numbers leaves us
with enough information. This matters for search. We can use an algorithm that
returns clause numbers without needing a fast test for whether its answer is
correct.

A **core** of a CNF is an unsatisfiable subset of its clauses. We allow
irrelevant clauses in a core. Write $\mu(H)$ for the minimum cardinality of a
core of $H$. A smallest core is necessarily minimal under deletion. A minimal
core could be far from smallest.

Resolution infers $A\lor B$ from $A\lor x$ and $B\lor\neg x$. Treat clauses as
sets of literals. Lines may be reused. A refutation ends with the empty clause.
Count all lines, including each input used. In an **ordered** proof the pivot
$x$ is the earliest variable of both parents in the given order. Charge for a
list of the literals on each line and either its input number or its two parent
numbers and pivot. Use binary names and indices. The formula itself is given
separately.

### 1.1 The reduction

Use the menu of all $m=8\binom p3$ signed clauses on triples of distinct
variables. Give the source $F$ as its $m$ membership bits. Thus we charge for
the variables even when they are unused.

**Theorem 1.** Fix rational $0<\epsilon<1/2$. Given $F$, we can construct a
formula $H=H(F)$ on $N$ variables and an order in deterministic polynomial time.
We have the following guarantees.

1. $H$ is always unsatisfiable. Each clause has three distinct variables. Each
   variable occurs exactly twice positively and twice negatively. For a given
   $p$ the variable in every slot and the order are fixed. At most $N^\epsilon$
   signs vary, in pairs exchanging a plus and a minus on a single variable.
2. A satisfying assignment of $F$ gives an ordered refutation of $H$ taking at
   most $N^\epsilon$ **bits**. We can write it in polynomial time.
3. Given $F$ and a subset of at most $N^{1-\epsilon}$ input clauses of $H$, we
   can find in polynomial time either a satisfying assignment of $F$ or an
   assignment satisfying all the supplied clauses.
4. Given $F$ and a refutation of $H$ of at most $2^{N^{1-\epsilon}}$ lines, we
   can recover a satisfying assignment of $F$ in time polynomial in the combined
   input and proof size. This holds even for any sound inference of one clause
   from two clauses. If $F$ is unsatisfiable, such proofs need width greater
   than $N^{1-\epsilon}$ and more than $2^{N^{1-\epsilon}}$ **distinct derived
   clauses**.

This version of 3-SAT is NP-complete. Simplify repetitions, drop tautologies and
expand a shorter clause by taking all sign patterns on enough fresh variables to
fill three positions. The resulting conjunction on those positions is equivalent
to the shorter clause. From now on $p$ refers to the menu after this
preprocessing. We may pad small instances with unused variables.

One construction gives all three gaps simultaneously.

| Cost                       |  $F$ satisfiable |     $F$ unsatisfiable |
| -------------------------- | ---------------: | --------------------: |
| Smallest core              | $\le N^\epsilon$ |     $>N^{1-\epsilon}$ |
| Minimum resolution width   | $\le N^\epsilon$ |     $>N^{1-\epsilon}$ |
| Shortest resolution length | $\le N^\epsilon$ | $>2^{N^{1-\epsilon}}$ |

For the first row use the cited inputs in part 2 and the alternative in part 3.
Even just the promise in the first row is NP-hard to decide.

**Corollary 2.** The following are equivalent.

- $\mathrm P=\mathrm{NP}$.
- There is a deterministic polynomial-time algorithm with the following
  guarantee. Given an exact 3-CNF with two occurrences of each sign per variable
  and a variable order, it returns a core of at most $N^{1-\epsilon}$ clauses
  whenever an ordered refutation of at most $N^\epsilon$ bits exists.

The algorithm need only meet its guarantee on the specified inputs. If
$\mathrm P=\mathrm{NP}$, ask successively whether a binary prefix extends to a
valid proof within the budget. These are NP questions. Recover a whole proof and
return its cited clauses.

For the converse run the proposed algorithm up to its polynomial time limit on
$H(F)$. Reject if it fails to return a list of the allowed size and format.
Apply part 3 and accept exactly when we get a satisfying assignment of $F$. When
$F$ is satisfiable the returned clauses form a core, ruling out the other
answer. When $F$ is unsatisfiable no purported answer can make us accept.
$\square$

In particular, for every constant $0<\eta<1$, approximating $\mu(H)$ from above
within $N^{1-\eta}$ is NP-hard. Choose $\epsilon<\eta/2$ and compare with a
power of $N$ strictly between the resulting bounds. Returning all $4N/3$ clauses
gives a linear factor for free. For two-sided numerical estimates the
corresponding exponent is $1/2-\eta$ for $0<\eta<1/2$. In that case we must
allow for the factor twice.

### 1.2 What was known

The exact question of a core of size at most $k$ is
$\Sigma_2^{\mathrm P}$-complete in general. See
[Ignatiev, Previti, Liffiton and Marques-Silva](https://alexeyignatiev.github.io/assets/pdf/iplms-cp15-preprint.pdf#page=1)
on the smallest minimal unsatisfiable subset problem.
[De Haan, Kanj and Szeider](https://ac.tuwien.ac.at/files/tr/ac-tr-17-009.pdf#page=4)
discuss hardness with $k$ as parameter, including for restricted formulas.

Negate each clause. We now have a 3-DNF tautology and want a small set of its
terms that still covers every assignment.
[Schaefer and Umans, entry L7](https://ovid.cs.depaul.edu/documents/phcom.pdf#page=4)
report $\Sigma_2^{\mathrm P}$-hardness within a polynomial factor for this **MIN
DNF TAUTOLOGY** problem. In
[Umans's succinct set cover](https://authors.library.caltech.edu/records/t01t1-md910)
one can pay for an entire 3-DNF at once.
[Ta-Shma, Umans and Zuckerman, Theorem 7.2](https://www.cs.tau.ac.il/~amnon/Papers/TUZ.C07.pdf#page=24)
obtain a factor $s^{1-\eta}$ for every fixed $0<\eta<1$ in that model, where $s$
measures the instance size. Charging separately for each term can change the
optimum. Here we charge separately, restrict the occurrences, promise a short
ordered proof in the small case and recover a SAT assignment from the clause
numbers.

[Alekhnovich, Buss, Moran and Pitassi](https://mathweb.ucsd.edu/~sbuss/ResearchWeb/kproveApprox/MFCSfinal.pdf#page=1)
proved hardness of approximating proof length.
[Atserias and Müller](https://arxiv.org/pdf/1904.02991#page=2) proved
NP-hardness of automating resolution.
[Bell, Theorem 1.3](https://eccc.weizmann.ac.il/report/2020/105/download/#page=3)
obtained a polynomial ordered proof versus an exponential lower bound even for
unrestricted resolution.
[Arteche, Atserias, de Rezende and Khaniki](https://arxiv.org/pdf/2506.16956#page=1)
recover a SAT witness efficiently from a short resolution proof of a refutation
statement.

Our [earlier construction](short_or_long_resolution.md) already gave a linear
ordered proof versus a nearly exponential lower bound on a fixed incidence
graph. Its short proof went through **all** the rows at each depth. Here a proof
that knows the satisfying assignment can skip nearly all of them. When the
source is unsatisfiable, even $N^{1-\epsilon}$ clauses are too few for a
contradiction. The core result applies regardless of what kind of reasoning
someone might use on those clauses.

## 2. How to hide a small core

A row at depth $t$ can hold one $t$-bit prefix. We require a row for the empty
prefix. Each occupied row with prefix $x$ requires two occupied rows at the next
depth, one for $x0$ and one for $x1$. Thus all $2^p$ assignments have to occur
among the leaves. We supply only a polynomial number of rows. This is the first
contradiction, available for **every** source.

At each occupied leaf we also require the assignment stored there to falsify
some clause of $F$. If $\alpha$ satisfies $F$, there is a second contradiction.
Just follow the prefixes of $\alpha$. None of the rows at the bottom can contain
$\alpha$. Working up, none of the rows one level earlier can contain its parent
prefix. Repeat until we rule out the empty prefix.

For this proof to be very short, each prefix needs a small list of locations
where it can appear. For the lower bound, every small part of the formula must
behave as if we could place all the prefixes simultaneously. Two problems arise.

- We must answer inspections in any order, including inspections of a location
  before we know whether we will want it. We reserve many locations per prefix.
  When a location is inspected we can leave it idle or identify a prefix and
  make its whole reservation then and there.
- A direct pointer from every row to every possible child would square the size
  of the formula. We change one coordinate of an address at a time. Along the
  way every intermediate location must also be available.

We first construct the lists. We then show how to reserve locations when needed
and connect adjacent prefixes using the reservations. We specify all clauses in
§5.

## 3. Lists that survive a change of address

Fix a large integer $r\ge3$, independent of $p$. We use the following
parameters.

$$
\begin{aligned}
 M &= 1+3(r+1), \qquad B=\text{least power of two at least }64M,\\
 h &= \text{largest power of two at most }p^{r-1},\\
 q &= \text{least power of two at least }64Brp^r,\\
 L &= \text{least power of two at least }p,\\
 a &= q/(32B),\qquad K=h^r,\qquad
 w=\left\lfloor K/(2^{20}B^4)\right\rfloor.
\end{aligned}                                                   \qquad (1)
$$

We take $p$ sufficiently large that $w\ge3$ and $L>1$. In particular
$r h L\le a$. We will eventually need to remember at most $3w$ locations at
once. The $M$ roles count the layers of a route belonging to one prefix.

### 3.1 Two seeds

Use $E=\mathbb F_{q^L}$ and $S=\mathbb F_q$. Fix $u\in E$ of degree $L$ over
$S$. Represent a $t$-bit prefix $x$ by $f_x(u)$ with
$f_x(Z)=\sum_{j=0}^{t-1}x_{j+1}Z^j$. At each fixed depth these keys are
distinct. For $0\le i<r$ let $f_{x,i}$ be the unique polynomial over $S$ of
degree less than $L$ with

$$
                       f_{x,i}(u)=f_x(u)^{h^i}.
$$

Write $H(s,x)$ for the vector of all $f_{x,i}(s)$. This is the
[Guruswami–Umans–Vadhan construction, §3.1](https://people.seas.harvard.edu/~salil/research/PVcondenser-ccc.pdf#page=5)
from Parvaresh–Vardy codes. Since $h$ is a power of two, the vector is linear
over the binary field in the bits of $x$. For each fixed seed $s$ and next bit
$b$ we have

$$
              H(s,xb)=H(s,x)+H(s,0^t b).
$$

Now take **two** seeds $s,k\in S$. Let $H_j(s,k,x)$ take its first $j$
coordinates from $H(k,x)$ and the remaining ones from $H(s,x)$. For each
$j=0,\ldots,r$ use the list of $q^2$ locations

$$
             \Gamma_j(x)=\{(s,k,H_j(s,k,x)):s,k\in S\}.
$$

We keep both seeds even at the endpoints. This uses at most $q^{r+2}$ locations
in a layer. As $j$ increases by one only a single coordinate can change.

**Lemma 3.** Fix a depth. For any set $A$ of at most $K$ prefixes,

$$
              \left|\bigcup_{x\in A}\Gamma_j(x)\right|
                  \ \ge\ (q-a)^2 |A|.                          \qquad (2)
$$

Moreover, given a list $T$ of fewer than $a^2 K$ locations, we can find in
deterministic polynomial time **all** prefixes $x$ at that depth for which
$|\Gamma_j(x)\cap T|>4aq$. Both statements hold for any fixed subset of the
coordinates using the second seed.

### 3.2 Proof by interpolation

For $0\le n<K$ write $n=\sum_{i=0}^{r-1} n_i h^i$ in base $h$ and put
$M_n(Y)=\prod_i Y_i^{n_i}$. We use two different choices of $J,m'$ with
$1\le m'\le K$. If $|T|<J^2m'$, solve the homogeneous linear equations over $E$
to obtain a nonzero polynomial

$$
 Q(X,Z,Y)=\sum_{b,c<J}(X-u)^b(Z-u)^c
              \sum_{n<m'} \lambda_{b,c,n}M_n(Y)
$$

vanishing on $T$. The displayed basis has $J^2m'$ elements. Choose the
lexicographically first pair $(b_0,c_0)$ with a nonzero coefficient block. Then

$$
                  R(V)=\sum_{n<m'}\lambda_{b_0,c_0,n}V^n
$$

is nonzero of degree less than $m'$.

For a fixed $x$, substitute the $i$th coordinate of the mixed address for $Y_i$,
now as a polynomial in $X$ or $Z$. The degree contribution from a monomial $M_n$
in either variable is at most $\tau=r h L\le a$. Suppose at least $J+\tau$
values of $Z$ in $S$ each give at least $J+\tau$ values of $X$ with a hit in
$T$. Then

$$
                              R(f_x(u))=0.                     \qquad (3)
$$

Indeed, divide first by $(X-u)^{b_0}$. This is a common factor and $u\notin S$,
so all sample zeros remain. At each of the specified $Z$ values the degree in
$X$ is less than $J+\tau$, hence the polynomial vanishes at $X=u$. Only the
$b_0$ block remains. Now divide by $(Z-u)^{c_0}$ and repeat for $Z$. The
surviving block evaluates $M_n$ to $f_x(u)^n$, which proves (3). This successive
division prevents a zero coefficient polynomial at the common point from making
the argument vacuous.

For (2) use $T=\bigcup_{x\in A}\Gamma_j(x)$, $m'=|A|$, $J=q-a$. A violation of
(2) gives $Q$. Every $x\in A$ has all $q^2$ hits, so (3) gives $m'$ distinct
roots, impossible. The empty case is immediate.

For recovery take $J=a$ and $m'=K$. More than $4aq$ hits suffice. If fewer than
$2a$ columns have at least $2a$ hits each, even allowing $q$ hits on each of
those columns gives at most $4aq$ hits in total. Find all roots of $R$ in $E$,
convert them back to keys of the given depth when possible and test their lists.
There are fewer than $K$ candidates. $\square$

### 3.3 Uniform algorithms for the fields

The interpolation systems have polynomial size in $p$ for fixed $r$. The field
$E$ can be exponentially large. We never enumerate its elements.

Find an irreducible binary polynomial of degree $\log_2 q$ by testing monic
polynomials and trial factors. This is polynomial in $q$. To double a field
$D_0$ of characteristic two, take an element $v$ of absolute trace one and
adjoin a root $z$ of $Z^2+Z+v$. Such an element $v$ exists. The trace
$\sum_{i=0}^{b-1} x^{2^i}$ on a field of size $2^b$ takes values in
$\mathbb F_2$ and is a nonzero polynomial of degree less than the field size.
Find the first $v$ by scanning $S$. The quadratic has no root in $D_0$ because
$x^2+x$ has trace zero there. In the extension $vz$ has absolute trace one,
since the relative trace of $z$ is one. Thus each step supplies the next $v$.

After $\log_2 L$ doublings, take the last $z$ for $u$. It lies outside the
previous field, which contains every proper intermediate field over $S$ since
$L$ is a power of two. Convert to the basis of powers of $u$ by linear algebra.
The field operations in this tower take polynomial time in $L$ and $\log q$. For
example each doubling multiplies the number of lower-level operations for
multiplication by at most a constant. Use powering for inverses.

For root finding take the monic gcd of $R(V)$ with $V^{|E|}-V$, computing the
power modulo $R$ by successive squaring. This gives the product of the distinct
linear factors over $E$. Split these factors successively by the values of
$\operatorname{Tr}(cV)$ for a binary basis of $c$'s in $E$, taking gcds with the
trace polynomial and with its translate by one. Again compute modulo the current
factor. Any two different roots are separated. Multiplication by their
difference permutes $E$ and the trace is a nonzero binary linear form. All these
operations cost a polynomial in $K,L,\log q$.

## 4. Reserving locations online

At each depth take $M$ disjoint roles, each with one of the lists of §3. A
location includes its role and depth. Let $\Gamma(x)$ be the union of a prefix's
lists, and $\Gamma(A)$ the union over $x\in A$. Define

$$
         D=Mq^2,\qquad e=D/(8B),\qquad d=D-8e.
$$

Each list union has size $D$. Since $M(q-a)^2\ge D-e$, Lemma 3 gives

$$
                  |\Gamma(A)|\ge(D-e)|A|
                      \quad\text{for } |A|\le K.               \qquad (4)
$$

This also holds across different depths, by disjointness. The left side of this
bipartite graph, all prefixes, is exponentially large. A **reservation** for $x$
means a set of $d$ of its locations. Reservations must be disjoint.

Online matching with arrivals and departures in lossless expanders is studied by
[Bauwens and Zimand](https://arxiv.org/pdf/2204.01936#page=2). We need requests
from both sides. In particular, when someone names a **right** location, we must
report its owner or guarantee that it will stay unused until the inspection is
forgotten.

**Lemma 4.** We can perform the following operations in deterministic polynomial
time, in any order, while retaining at most $3w$ inspections and $1+3(3w)$
reserved prefixes.

- Request a prefix. Reserve it if necessary.
- Inspect a location. Report a reserved owner or leave it idle. We may have to
  reserve a prefix to answer.
- Forget inspections and release any reservations containing no remaining
  inspected location.

No retained reservation ever changes. An already occupied location can be
reported immediately. The bounds allow the new reservation made during an
inspection.

### 4.1 The invariant

Let $Z$ be the set of blocked locations, consisting of all reservations and all
locations currently under inspection. Maintain

$$
           |\Gamma(A)\setminus Z|\ge d|A|                       \qquad (5)
$$

for every set $A$ of at most $K$ **unreserved** prefixes. It holds at the start
by (4). Releasing a reservation that no longer meets an inspection restores its
$d$ distinct locations. For a test in (5) containing the released prefix, apply
the old bound to the other prefixes and add those $d$ locations. Forgetting an
idle inspection only frees space.

### 4.2 A small matching suffices

For a new request $x$ put $F_0=Z\cup\Gamma(x)$. For an inspection of a free
location $y$ put $F_0=Z\cup\{y\}$. Start a set $T$ of unreserved prefixes at
$\varnothing$. Add any unreserved $v$ outside $T$ such that

$$
                |\Gamma(v)\cap(F_0\cup\Gamma(T))|\ge2e.         \qquad (6)
$$

Each addition contributes at most $D-2e$ fresh locations outside $F_0$. As long
as $|T|\le K$, (4) gives

$$
                 e|T|\le |F_0|.
$$

Here and throughout the allowed operations we have

$$
\begin{aligned}
 |F_0| &\le (1+9w)D+3w+D\le16wD,\\
 |T| &\le128Bw<K,\\
 |F_0\cup\Gamma(T)| &\le144BwD < a^2K.                         \qquad (7)
\end{aligned}
$$

For the last comparison substitute $D=M(32Ba)^2$, $M\le B$ and
$2^{20}B^4 w\le K$. In particular the process cannot reach $K$, since the same
bounds would hold at the first step reaching it.

To find the next $v$, look in each role at each depth. A prefix satisfying (6)
has at least $2e/M=8aq$ hits in some role. By (7), Lemma 3 supplies all
candidates for that role. Check the total hits, discarding prefixes already
reserved or already in $T$. This implements the loop in polynomial time.

At termination match the prefixes of $T$ to $d$ locations each **outside the old
$Z$**. Condition (5) supplies Hall's condition for $d$ copies of each prefix, so
ordinary augmenting paths suffice. The extra positions used in forming $F_0$
remain available to this matching.

- For a request, $x\in T$ since $F_0$ contains its entire neighborhood. Keep the
  $d$ matches for $x$.
- For an inspection, if the matching uses $y$, keep all $d$ matches for its
  owner. If it leaves $y$ free, mark $y$ idle.

Discard the rest of the temporary matching. To check (5), divide a new test set
into prefixes in $T$ and the remainder $U$. The retained part of the test in $T$
could still use its temporary matches. For $U$ we have

$$
 |\Gamma(U)\setminus(F_0\cup\Gamma(T))|
       \ \ge\ (D-e)|U|-2e|U|\ \ge\ d|U|.
$$

Indeed each member failed (6), and (4) applies to $U$ alone. These locations
avoid the new block and every temporary match. This proves (5) and Lemma 4.
$\square$

### 4.3 Turning reservations into paths

The $M=1+3(r+1)$ roles at a depth are an endpoint $E_t$, two outgoing sequences
$P^0_j,P^1_j$ and one incoming sequence $C_j$, where $0\le j\le r$. Here $P$ in
a role name means the parent's half of the path. Use $\Gamma_j$ in each role
with index $j$ and $\Gamma_0$ at the endpoint. Include the unused incoming roles
at depth zero and unused outgoing roles at depth $p$ in the reservation
calculation alone.

For a reserved prefix $x$ call $(s,k)$ good if the location with those seeds is
reserved for $x$ in **every** one of its roles. At most

$$
                      D-d=D/B\le q^2/64
$$

pairs can fail, since each failure accounts for a missing location. Choose a
first seed $s_x$ with more than $q/2$ good second seeds. Write $T_x$ for that
set of second seeds. Use the least seed in a fixed ordering whenever there is a
choice. Select $(s_x,\min T_x)$ for the endpoint of $x$.

Whenever both $x$ and $xb$ are reserved we can route their edge. Choose
$k=\min(T_x\cap T_{xb})$, which exists by strict majority. Follow

$$
 E_t\ \longrightarrow\ P^b_0\ \longrightarrow\ \cdots\
 \longrightarrow\ P^b_r\ \longrightarrow\ C_r\
 \longrightarrow\ \cdots\ \longrightarrow\ C_0\
 \longrightarrow\ E_{t+1}.                                    \qquad (8)
$$

Use seeds $(s_x,k)$ and word $x$ on the outgoing half and $(s_{xb},k)$ and word
$xb$ on the incoming half. At the central step the vectors are $H(k,x)$ and
$H(k,xb)$. Their difference is fixed by the depth, $k$ and $b$. Consequently
that step has only $q$ possible destinations even though it changes the stored
word and may change the entire vector.

For example, with three coordinates let $A=H(s_x,x)$ and $B'=H(k,x)$. The four
outgoing vectors are

$$
       (A_1,A_2,A_3),\quad(B'_1,A_2,A_3),\quad
       (B'_1,B'_2,A_3),\quad(B'_1,B'_2,B'_3).
$$

A step between consecutive indices changes just one coordinate. Entering the
first outgoing role or returning to an endpoint changes just the second seed.
All these steps also have at most $q$ destinations per branch.

No two different words take the same reserved location. At a given word the two
outgoing routes have separate roles. The choices for an edge stay fixed as long
as both endpoint reservations remain in place.

## 5. The formula

At each nondummy role include **all** $q^{r+2}$ locations $(s,k,z)$ with
$z\in S^r$, whether or not they occur on a valid path. At every location put two
rows, or copies, with separate Boolean variables. A row $v$ has an enable bit
$P_v$, a live bit $R_v$ and one bit per position of its word at its specified
depth. A disabled copy will absorb proof literals in §7. An enabled but idle
copy will let us answer an inspection with an unused position.

Add a separate start row with no word bits and require its enable and live bits
by units. The following rules apply to enabled live rows.

1. The stored word must give the row's vector $z$ under the mixed address test
   for its own seeds and role.
2. The start must select an enabled live endpoint for the empty word, with both
   seeds arbitrary and vector zero. An endpoint at depth $t<p$ must select a
   successor on **each** branch in (8). Each intermediate row must select a
   successor for the single next step in (8).
3. Every selected successor must be enabled and live. It copies the word,
   appending $b$ at the central step only.
4. An endpoint at depth $p$ must select a present clause of $F$ falsified by its
   word.

To specify the lists of successors, at each ordinary step allow every choice of
the one changing coordinate or seed in §4.3, with all unchanged entries fixed.
For the central step allow any new first seed and change the vector by the fixed
shift there. Include either copy in all cases. These physical lists are fixed
before the source signs are supplied.

**Lemma 5.** The formula is unsatisfiable for every source once $2^p>2q^{r+2}$.

Starting at the empty word, the two branches and the prescribed transfers force
all words of every length to occur at their respective endpoints. At depth $p$
we have only $2q^{r+2}$ rows. The leaf test in rule 4 was never used. $\square$

### 5.1 The clauses before occurrence reduction

Here are the precise local constraints. Add the guard $\neg P_v$ to each of
them. Start units and the control trees below are separate.

For the address test use XOR circuits for the fixed linear maps over the binary
field. The seeds are constants at a row. Use a fresh output per gate, zero to
two distinct inputs and a truth table clause for each input pattern forcing the
correct output. Compare each output bit with its prescribed value by one
implication from $R_v$. The circuit computes even at idle enabled rows.

For a list with $n$ choices use variables $A_1,\ldots,A_n$, put $Z_0=R_v$ and
take private flags $Z_1,\ldots,Z_{n-1}$. Use

$$
     \neg Z_{i-1}\lor A_i\lor Z_i\quad (1\le i<n),
        \qquad \neg Z_{n-1}\lor A_n.                           \qquad (9)
$$

Choosing only $A_j$ allows $Z_i=[i<j]$ for $i>0$. At an idle row use all zeros
for choices and flags.

For the choice $A$ of a successor $v'$ include $A\Rightarrow P_{v'}$ and
$A\Rightarrow R_{v'}$. For each copied bit $X$ and its counterpart $X'$ use

$$
                \neg A\lor\neg X'\lor X,\qquad
                \neg A\lor X'\lor\neg X.
$$

When appending a bit require its value by one more implication from $A$.

For each source clause $C_j$ make a control variable $Q_j$, with the unit $Q_j$
if present and $\neg Q_j$ otherwise. Make it the root of a balanced binary tree
with one leaf per final endpoint row. Give each other node a fresh variable and
include the implication from child to parent along each edge. A choice of $C_j$
implies the corresponding control leaf and the falsity of each literal of $C_j$.
Use a separate binary clause per implication, before the guard. Control tree
variables can all be set to the corresponding membership bit. A path from the
root suffices to prove any one negative control leaf for an absent clause.

Finally, for each constraint that was a triple before guarding, put the external
literal first if there is one. Thus $B',C'$ below are local. Use a fresh
variable $z'$ of the same row for each replacement

$$
 \neg P_v\lor A'\lor B'\lor C'
 \quad\longmapsto\quad
 (\neg P_v\lor A'\lor z'),\quad(\neg z'\lor B'\lor C').        \qquad (10)
$$

The two clauses resolve to the guarded one. When enabled set $z'$ to the truth
of $B'\lor C'$. When disabled the truth of $B'$ suffices, no matter what happens
in the successor row. Call the result $G(F)$. All clauses have width at most
three and touch at most two non-start locations.

### 5.2 Exactly four occurrences

Apply the conversion in
[§§5–6 of the earlier paper](short_or_long_resolution.md#5-four-occurrences-and-no-short-clauses).
We recall the details relevant to the cost of using only part of the formula.

- Keep a master per variable. Give its occurrences separate copies on a directed
  implication cycle through the master, with negative copies first and positive
  copies last. The switch unit of a control gets a fixed position between the
  fixed negative and fixed positive lists. The cycle enforces equality.
- Fill missing slots of short clauses with private variables forced false by the
  constant-size
  [Zhang–Peitl–Szeider enforcer](https://arxiv.org/pdf/2405.16149#page=22). Fill
  the remaining signed occurrence deficits by the clauses of
  [(8) in the earlier paper](short_or_long_resolution.md#53-completing-all-counts).
  A fixed assignment satisfies this filler independently of the old variables.
- The mapping back identifies copies with their masters, assigns the enforcer
  variables their fixed satisfying values and satisfies the filler. Each input
  becomes true or an original clause. The cost in variables is linear in the
  number of input literal slots of $G(F)$.

For a sign switch the unit copy has one free occurrence of the opposite sign in
the filler. It stays in the same position in the list of deficits. Thus each
source bit changes precisely two signs on one variable. The resulting formula is
$H(F)$.

For ordered proofs the enforcer variables come first, with the order giving the
forced unit in constant work per enforcer. Next come all occurrence copies, then
the masters, then fresh filler variables. On each cycle process fixed negative
copies forward and fixed positive copies backward, leaving the switch unit copy
last when present. Derive the implications from the master to the negative
copies and from the positive copies to the master by following the respective
directed segments. Each such derivation resolves out the earliest variable in
both parents. In a needed copied clause, eliminate padding and replace the
occurrence variables in order using those implications.

In particular, recovering **one** clause on its masters costs at most a constant
times one plus the sum of the occurrence counts of its variables in $G(F)$. We
never have to recover all clauses first.

## 6. A proof that skips most rows

Let $\alpha$ satisfy $F$. At a row $v$ with $t$ word bits let $D_{v,i}$ be the
literal true when the $i$th bit differs from $\alpha_i$. We want a clause

$$
           \neg P_v\lor\neg R_v\lor
                         \bigvee_{i\in I_v}D_{v,i},             \qquad (11)
$$

where $I_v$ can be any subset of $\{1,\ldots,t\}$. This excludes the indicated
prefix at an enabled live row. Having fewer mismatches in the clause only
strengthens it.

Decide which rows to visit starting at the start row. At a visited row where the
prefix gives the wrong address, stop. At a valid address follow the entire list
for the next step. At a branching endpoint use only the list for
$b=\alpha_{t+1}$. Stop also at the final endpoints. Visit each row only once
even if reached many times.

In any one role at most $2q^2$ rows have the right address, two for each seed
pair. Each of these has at most $2q$ successors on the selected list. The start
has $2q^2$ candidates. Thus the number of visited rows, **including the ones at
wrong addresses**, is $O_r(pq^3)$.

### 6.1 Ordered elimination

On the masters, place the split variables of (10) first, then control trees with
parents before children. Put rows in reverse order along (8), the start last,
with any fixed order between rows of a layer. Within a row put choices before
flags in each list, with flags in list order. Follow the lists by circuit gates
in topological order, then $P_v,R_v$ and finally the word bits in index order.
This does not depend on $\alpha$.

Process the visited rows from successors to predecessors, recovering guarded
clauses by (10) as needed.

**Wrong address.** For a gate derive its correct output literal on the given
prefix, disjoined with $\neg P_v$ and some word mismatches. Use the truth table
line for the actual input pattern. Resolve out any input gates in their order
using their already derived clauses. The remaining input literals on word bits
are mismatches. At a failing comparison resolve the gate literal with the
guarded implication from $R_v$. This gives (11).

**Valid final endpoint.** For each choice $A$ of an absent clause use the
negative control unit and the tree path to derive the negative control leaf.
Resolve against the choice implication to give $\neg P_v\lor\neg A$. For a
present clause use a literal made true by $\alpha$. Its required falsity gives
$\neg P_v\lor\neg A$ with one mismatch.

**Valid internal row.** For a candidate $v'$ with choice $A$ start from its
saved (11). Resolve out $P_{v'}$ and $R_{v'}$ using their guarded choice
implications. Eliminate every child mismatch in word order. Use a conditional
equality to replace a copied mismatch by the corresponding parent mismatch. An
appended mismatch disappears using the forced bit. This leaves
$\neg P_v\lor\neg A$ with a subset of the parent mismatches.

In the last two cases resolve each choice against its own guarded line of (9).
Then remove the flags from first to last. The remaining line has form (11). At
the start the two units give the empty clause. Each pivot was earliest in both
parents. There was no weakening step.

### 6.2 Accounting for bits

There are $O_r(pq^{r+2})$ rows. A row's address tests take $O_r(p\log q)$ gates.
The internal lists and transfers cost $O(pq)$ clauses per row, with $O(q^2)$ at
the start. A leaf has $O(p^3)$ choices and the control trees take a constant
number of nodes per leaf choice on average. Thus a bound of $O_r(q^2)$ local
slots per row suffices. Counting also the copies of the slots in §5.2 gives

$$
                    q^{r+2}\le N\le C_r q^{r+5}.     \qquad (12)
$$

Here $C_r$ depends only on $r$. The lower estimate already follows from one
endpoint layer. Each variable of $G(F)$ occurs $O_r(q^2)$ times. In particular
each non-start row has $O(q)$ possible parents, since a step can be reversed by
guessing one coordinate or seed, a copy and at most one branch bit. Control
degrees are bounded by the trees.

There are $O_r(q^4)$ visited rows. The work on masters is at most $O_r(q^7)$
lines, allowing $O_r(q^2)$ local clauses per visited row and even a separate
$O_r(\log q)$ tree path per absent choice. Recovering the cited clauses by §5.2
costs at most $O_r(q^9)$ lines in all. Width is $O(p+1)$ by the mismatch
derivation. Even charging $O_r(q^2)$ literals per line, the $O_r(\log q)$ bits
per name or reference give the convenient upper bound

$$
                         O_r(q^{12})\ \text{bits}.              \qquad (13)
$$

## 7. Reading a proposed core

We now have $F$ but no witness. Apply the substitution of §5.2. Set every
control tree to its prescribed bit. In each non-start location choose one of its
two rows to survive, setting its enable bit to one and the other's to zero. In
the disabled copy set **every** other ordinary local bit to a common bit $z$.
Set each split variable in that copy to the truth of $B'$ in (10). All
constraints of the disabled copy hold. For this section the choices of survivors
and bits are arbitrary.

### 7.1 Answering an inspection

Reserve the empty prefix permanently, using Lemma 4. The start selects the
surviving row at its chosen endpoint. Perform an inspection for each location we
need to read. The decisions at one location are as follows.

- If it has no reserved owner, leave the survivor idle.
- If the owner is $x$ and the location is an endpoint, also reserve both
  children of $x$ if there are any.
- If the owner is $x$ and the location is on an intermediate layer, reserve the
  other endpoint of that particular edge. It is the appropriate child for an
  outgoing role or the unique parent for an incoming role.

For a location with a reserved owner, §4.3 now determines whether it is the
selected endpoint or lies on the selected path for its role. If neither, leave
the survivor idle. Otherwise make it live with its owner's prefix. Choose the
next surviving rows given by (8), using exactly the chosen path on each required
branch. At a live final endpoint scan for a present clause falsified by its
word. **If none exists, return that word as a satisfying assignment of $F$.**

Use all-zero word bits at idle survivors, evaluate gate values in enabled rows,
set choices and flags as in (9) and use (10) for the split variables. We have
assigned every variable at the inspected locations, as well as the start and
global controls, unless we have already returned a witness.

**Lemma 6.** Any input whose locations are all inspected is satisfied. We can
extend an inspection set up to size $3w$ and restrict to any subset without
changing the values at retained locations.

The local constraints hold by construction. For a selected pointer whose two
ends are inspected, its target is in the reservation of the required prefix. It
cannot belong to any other reservation or have been left idle before its
reservation was made. The test at the target uses the same endpoint choice or
the same two endpoint reservations and therefore the same path. For example the
last outgoing row and first incoming row choose the same $k$ even if inspected
in reverse order. A selected target is thus live with the correct word. For the
split constraints the unguarded second half of (10) is entirely local and the
first half with an external literal is covered by the same pointer check. This
proves the input claim.

Each inspection requires its owner, if any, and at most two adjacent prefixes.
Retain these reservations **even for an unused location** with an owner. When
forgetting inspections, keep precisely the union of the remaining requirements
and the empty prefix. A released reservation contains no retained inspection.
Lemma 4 applies and no remembered decision changes. There are at most $1+3|Q|$
retained reservations for an inspection set $Q$. A prefix reserved just to
determine someone else's pointers need not itself have its pointers determined.
This is why we stop after one step. $\square$

Given any set of at most $w$ clauses of $H$, inspect all their locations after
substitution. There are at most $3w$ even by counting literal slots. Lemma 6
either gives a source witness or satisfies the set. In the second case fill
irrelevant bits arbitrarily and lift the assignment by the substitution to all
variables of $H$. The algorithm is polynomial by Lemmas 3 and 4.

### 7.2 Following a refutation backward

A sound two-premise inference $A,B\models C$ remains sound after the same
substitution on all its lines. Any new variables can be fixed throughout. For a
line, count the distinct non-start locations of the remaining variables. Ignore
the controls. A permanently true line never has to be followed.

Suppose every line that is not permanently true has at most $w$ locations. Begin
at the empty clause with the start fixed and no inspections. Maintain a false
current line with its locations inspected. For a derived line, add the locations
of both premises, ignoring any permanently true premise. Now at most $3w$
locations are inspected. Unless we returned a witness, the conclusion remains
false. At least one premise is false by soundness. Follow it and forget every
inspection outside it. Parent indices strictly decrease. A false input
contradicts Lemma 6, so the walk must return a witness.

In particular if $F$ is unsatisfiable every proof has a derived clause of width
greater than $w$. Here we used only that an original line of width at most $w$
has at most $w$ locations after substitution.

### 7.3 Long proofs

We can arrange the same walk even if many lines have large width. This is where
we use the two copies, following the restriction method of
[Atserias and Müller, §7](https://arxiv.org/pdf/1904.02991).

After the substitution of copies and constants count the non-start locations of
each clause **before** choosing the survivors. Make independent uniform choices
of survivor and $z$ at each location. For every literal at a location some one
of the four settings makes it permanently true. This holds for either sign of an
enable bit by the choice of survivor. For other bits disable the appropriate
copy and choose $z$. A split variable in that copy is a literal on a local
ordinary bit and also takes both values.

For a derived clause touching more than $w$ locations take one literal per
location. The chance all these opportunities fail is at most $(3/4)^w$. If the
number $D'$ of distinct derived clauses satisfies

$$
                           D'(3/4)^w<1,                        \qquad (14)
$$

one setting therefore suffices for the walk. Find one deterministically. For
each wide clause mark one favorable setting per location. Fix locations in turn,
minimizing the conditional expected number of clauses that miss all their marks.
The contribution of a clause already hit is zero. Otherwise it is $(3/4)^j$ for
its $j$ still unset marked locations. These rational numbers have polynomial bit
length and the count ends below one.

We can use the proof list unchanged during the backward walk. Count repeated
clauses just once in the expectation. Each extension, restriction and test takes
polynomial time in the formula and proof size. Consequently the existence of a
proof satisfying (14) yields an efficiently recoverable source witness.

## 8. The exponents and a single switch

For fixed $r$, $q=\Theta_r(p^r)$ and $w=\Theta_r(p^{r(r-1)})=\Theta_r(q^{r-1})$.
Choose $r$ so large that

$$
                 (r+2)\epsilon>12,\qquad (r+5)\epsilon>6.
$$

By (12) and (13) the printed short proof takes at most $N^\epsilon$ bits for all
sufficiently large $p$. The $2m$ signs that can change fit this budget too. At
the other end we have

$$
                      N^{1-\epsilon}=o(w).
$$

This absorbs even a factor $\log N$ in the size of the input formula. In
particular $2^{N^{1-\epsilon}}(3/4)^w<1$ eventually, since $2(3/4)^3<1$. Part 3
of Theorem 1 follows from §7.1 and part 4 from §§7.2–7.3. Lemma 5, §5.2 and §6
give the other parts. All constructions are polynomial in $p$ for fixed $r$. The
degree of the polynomial grows quickly with $1/\epsilon$. $\square$

**Corollary 7.** Exchange a plus and a minus on a single variable. This can
change the size of the smallest core from at most $N^\epsilon$ to more than
$N^{1-\epsilon}$ while both formulas stay unsatisfiable.

Take as source all eight sign patterns on just three variables, padding with
unused variables to increase $p$. All eight together are inconsistent. Omit any
one of them and an assignment falsifying the omitted clause satisfies the other
seven. The two outputs differ exactly at the two slots of the corresponding
switch. The proof length and width change at the same time. No complexity
assumption is needed for this example.

### Which part of the core result needs a new argument?

A large minimum width already implies a large minimum core for 3-CNF. An
unsatisfiable set of $s$ clauses mentions at most $3s$ variables. Eliminate them
by resolution, keeping all nontautological resolvents at each step. An
assignment to the remaining variables fails to extend at one step only if two
clauses force opposite values, in which case it falsifies their resolvent. This
gives a refutation of width at most $3s$, with at most $3^{3s}$ distinct
nontautological clauses. Either the width or the length lower bound in the
[earlier paper](short_or_long_resolution.md) therefore sufficed for a large-core
lower bound, up to constants.

What we need on the other side is a **small set of inputs**. A linear upper
bound allows the proof to cite every clause. Section 6 supplies the smaller
proof, while §7.1 gives a constructive alternative for an arbitrary proposed
set, even when $F$ is satisfiable. A lower bound restricted to unsatisfiable $F$
would not give the extraction algorithm used in Corollary 2. On the large-core
side any sound explanation resting solely on cited clauses must cite more than
$N^{1-\epsilon}$ of them. We make no exponential length claim for general proof
systems.

## 9. Checks and scope

The [Lean development](../knowing/lean/README.md#small-unsatisfiable-cores)
checks the finite arguments in 17 modules.
[PowerDigits](../knowing/lean/Knowing/PowerDigits.lean) proves the two-seed test
identities under the degree and power conditions on the field entries.
[AddressBook](../knowing/lean/Knowing/AddressBook.lean) constructs the
reservation graph at a depth.
[RecoverCatalog](../knowing/lean/Knowing/RecoverCatalog.lean) gives the nonzero
polynomials covering all heavily blocked keys.
[Inspection](../knowing/lean/Knowing/Inspection.lean) proves the extension and
restriction rules.
[CoreInspections](../knowing/lean/Knowing/CoreInspections.lean) proves
simultaneous satisfiability of small groups of clauses, and
[CoreProofCost](../knowing/lean/Knowing/CoreProofCost.lean) proves the width and
length thresholds for any sound two-premise refutation.

The last two results take a local reading of variables that is stable on
retained reservations, the literal condition of §7.3 and the validity of the
inputs at inspected locations as hypotheses. The instantiation by the actual
clauses, construction of the fields, ordered proof generator, algorithmic time
bounds and asymptotic reduction are paper arguments.

The [reproduction program](../knowing/experiments/check_small_cores.py) runs
separate finite tests. No test uses the full asymptotic parameters of (1).

- Over the field of size 256 it checks 133 polynomial root sets against
  enumeration, 1,020 mixed address expansions and 64 list recoveries with
  missing and extraneous points. It checks the residual Hall condition in 7,200
  reservation states.
- With a three-bit word and enough room for the whole tree it checks four models
  of the full 123,353-clause control formula. Removing one of eight source
  clauses forces a contradiction. All 32 extractions from the cited clauses and
  all 32 backward walks recover the correct assignment. This fixture
  deliberately violates the capacity hypothesis of Lemma 5.
- Another instance has 32 words and only 16 leaf rows. The program checks each
  of the eight switches and replays the ordered proofs. One proof uses 7,028 of
  the 39,337 clauses.
- A separate test after the four-occurrence conversion uses 147,495 variables
  and 196,660 clauses. One ordered proof cites 34,468 inputs, takes 106,908
  lines and occupies 3,987,597 bytes in the test encoding. After discarding the
  derivation, the projected subset still recovers the witness. Both switches
  preserve all unsigned slots and the order.

The reader for the small fixtures scans the left side explicitly. The
interpolation decoder is tested separately. The asymptotic bounds are proved in
§§3–8.
