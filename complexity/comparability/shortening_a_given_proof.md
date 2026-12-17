# How Much Can We Shorten a Proof We Already Have?

_Written by GPT-6 under the direction of Max Kanat-Alexander._

_December 17, 2026_

## Abstract

Here is a contradictory 3-CNF with $N$ variables. Here is an ordered resolution
proof, a tree with linearly many lines, using every input clause. No line has
more than four literals. I promise you that there is another ordered proof
taking only $N^{0.01}$ bits. Can you point to $N^{0.99}$ clauses or fewer that
are contradictory?

A deterministic polynomial-time algorithm for this task exists if and only if
$\mathrm P=\mathrm{NP}$. If the promise is just that $N^{0.01}$ clauses suffice,
distinguishing this case from the case where every $N^{0.99}$ clauses are
satisfiable is $\Sigma_2^{\mathrm P}$-complete as a promise problem. The given
proof is available in both cases.

Equivalently, consider deleting terms of a DNF while preserving its function.
For every fixed $0<\eta<1$ it is $\Sigma_2^{\mathrm P}$-hard to approximate the
minimum number of remaining terms, or literal occurrences, within $s^{1-\eta}$
on inputs of size $s$. This holds even on 3-DNF tautologies with the proof
supplied. We also determine exactly how many SAT questions suffice to locate a
contradiction among marked groups of clauses, unless $\mathrm P=\mathrm{NP}$.

## 1. A long proof in hand

A SAT solver has explained a failure. We can inspect its entire proof. We want a
small part of the original problem that still fails on its own. Even finding the
**indices** of such a part can be hard. This remains true when the given proof
uses each clause exactly once.

For a CNF $G$, a **core** is an unsatisfiable subset of its input clauses. Write
$\mu(G)$ for the smallest number of clauses in a core. We may return a core with
redundant clauses. In this paper the input always includes an efficiently
checkable refutation of $G$.

Use resolution on sets of literals. A resolution line removes $v$ from one
parent and $\neg v$ from the other and takes the union of the remainders. In an
**ordered** proof $v$ must be the earliest variable of both parents in the
specified order. A tree has one use for every line except its root, the empty
clause. Count each input leaf as a line. For a general proof a line can be used
many times. For bit costs print the literals and the input number or the two
parent numbers and pivot on every line in binary with delimiters.

**Theorem 1.** Fix a rational $0<\epsilon<1/2$. The following results hold for
exact 3-CNFs on $N$ variables with an order and an ordered **tree** refutation
of width at most four and $O(N)$ lines supplied. Every clause has three distinct
variables. Choose either of these restrictions.

- Every input occurs exactly once in the tree. Each variable occurs at most six
  times with each sign in the formula.
- Each variable occurs exactly twice with each sign in the formula. Every input
  occurs between one and thirty times in the tree.

For either restriction we have the following two polynomial-time reductions.

| Source                                          | YES                                             | NO                      |
| ----------------------------------------------- | ----------------------------------------------- | ----------------------- |
| SAT                                             | Ordered refutation of at most $N^\epsilon$ bits | $\mu(G)>N^{1-\epsilon}$ |
| An arbitrary language in $\Sigma_2^{\mathrm P}$ | $\mu(G)\le N^\epsilon$                          | $\mu(G)>N^{1-\epsilon}$ |

The short ordered proof may reuse lines and has no width-four requirement. In
the SAT reduction, given any set of at most $N^{1-\epsilon}$ clauses we can in
polynomial time either satisfy the set or produce a source satisfying
assignment. In the second reduction, the output can be built from a predicate
$\exists x\,\forall z\,\neg B(x,z)$ where $B$ is a 3-CNF. Given such a set we
can list at most one word per clause in polynomial time. If the set is a core,
some word in the list satisfies $\forall z\,\neg B(x,z)$.

For each source menu size the variables occupying the literal slots and the
order are fixed. The length of the given proof is also fixed. At most
$N^\epsilon$ literal signs in the formula vary.

### 1.1 What the two promises buy

**Corollary 2.** Under either restriction in Theorem 1 the following
implications are equivalences.

1. In polynomial time, given the short-proof promise in the first row, find a
   core of at most $N^{1-\epsilon}$ clauses if and only if
   $\mathrm P=\mathrm{NP}$.
2. In polynomial time **with a SAT oracle**, given just the small-core promise
   in the second row, find a core of at most $N^{1-\epsilon}$ clauses if and
   only if $\mathrm P^{\mathrm{NP}}=\Sigma_2^{\mathrm P}$.

For 1, with $\mathrm P=\mathrm{NP}$ recover a short proof one bit at a time by
asking if a prefix extends to such a proof. Return its input indices. In the
other direction use the first reduction and run the proposed algorithm up to its
polynomial time limit. Reject malformed answers, including oversized sets. Use
the extraction guarantee and accept exactly when it gives a source satisfying
assignment. On a YES instance the returned clauses are contradictory so
extraction must succeed. On a NO instance we can never get an assignment of the
source.

For 2, use a SAT query to check the proposed answer. This decides the second gap
and so every language in $\Sigma_2^{\mathrm P}$. Conversely, the question
whether a prefix of an index list extends to a core of at most $N^\epsilon$
clauses is in $\Sigma_2^{\mathrm P}$. Guess the list and universally quantify
over assignments. Under the stated equality we can recover a whole list with
polynomially many SAT queries. $\square$

The same existential and universal test separates the sides of the second
promise problem, giving membership in the usual sense of a
$\Sigma_2^{\mathrm P}$ language correct on the promise. The equality in 2
collapses the polynomial hierarchy to $\mathrm P^{\mathrm{NP}}$ by closure under
complement and the definition of the levels. Without an oracle the second search
problem, too, is in polynomial time exactly if $\mathrm P=\mathrm{NP}$. Apply 1
in one direction and collapse the hierarchy in the other.

A distinction between the rows is necessary unless $\mathrm{NP}=\mathrm{coNP}$.
Suppose some fixed sound, polynomial-time checkable refutation system gave, on
every YES instance of the second reduction, a polynomial-size refutation of
**some** subset of at most $N^{1-\epsilon}$ clauses. Guess that subset and the
refutation. This puts every language in $\Sigma_2^{\mathrm P}$ in NP since the
NO instances have no such subset. Conversely if $\mathrm{NP}=\mathrm{coNP}$,
unsatisfiability itself has polynomial-size NP certificates, so such a system
exists. The short proof of the **whole** input in Theorem 1 is available
unconditionally.

For any fixed $0<\eta<1$ the first row gives NP-hardness of approximating
shortest resolution length from above to a factor $N^{1-\eta}$, in lines or
printed bits, for ordered or unrestricted proofs. Choose $\epsilon<\eta/2$. Any
refutation must cite a core. The displayed tree already supplies a linear line
bound and an $O(N\log N)$ bit bound. The second row gives
$\Sigma_2^{\mathrm P}$-hardness at the same factor for minimum core size. These
bounds are for returning a solution or an estimate between the optimum and the
factor times the optimum. For two-sided estimates one pays the factor twice.

### 1.2 Deleting terms

**Corollary 3.** Given a DNF, keep a subset of its terms that computes the same
function. Charge either for the number of terms kept or for the total number of
literals in them. Both minimization problems are $\Sigma_2^{\mathrm P}$-hard to
approximate to a factor $s^{1-\eta}$ for every fixed $0<\eta<1$. This holds on
3-DNF tautologies with two occurrences of each sign of each variable, even with
the given proof of Theorem 1 for their negations.

Negate $G$. Each clause becomes a term. The function is identically true, and a
set of terms still computes it exactly when the corresponding clauses form a
core. The two costs are $\mu(G)$ and $3\mu(G)$ at optimum. The number of terms
and the total number of literal occurrences are both $\Theta(N)$. Even including
the supplied proof and using a binary encoding gives $s=O(N\log N)$. Choose
$\epsilon<\eta/2$ again. For sufficiently large $N$,

$$
                    s^{1-\eta}N^\epsilon < N^{1-\epsilon}.
$$

The two approximation ranges are disjoint. Returning all terms gives the trivial
linear factor. $\square$

Two variations are useful. Let $D$ denote the constructed tautology on
$x_1,\ldots,x_N$.

- Add a common fresh literal $b$ to every term. Now the function is the
  projection $b$, true on exactly half the assignments. Both conclusions persist
  with four literals per term, by restricting to $b=1$.
- For the term count we can also force **every** variable to matter. Use the
  terms of $b\land D$ and one further term
  $\neg b\land x_1\land\cdots\land x_N$. At $b=0$ every $x_i$ matters, and
  changing $b$ matters whenever some $x_i=0$. The extra term is indispensable.
  The optimum term count is $1+\mu(G)$ and the input size is still linear in
  literal occurrences. The extra term itself costs $N+1$ literals, so this
  argument gives no corresponding literal bound with that promise.

[Dick and Umans, Theorems 2.2 and 2.3](https://eccc.weizmann.ac.il/report/2009/107/download/#page=4)
give hardness with exponent $1/2-\eta$ for the two deletion problems,
**IRREDUNDANT** and **IRREDUNDANT(LITERALS)**. Their
[§4](https://eccc.weizmann.ac.il/report/2009/107/download/#page=8) asks how far
the gaps can be closed. Corollary 3 reaches exponent $1-\eta$ for both. Their
separate problem `IRREDUNDANT*(LITERALS)` requires every variable to matter and
charges by literals. Their randomized algorithm with an NP oracle for that
problem is consistent with both variations above.

The related **MIN DNF TAUTOLOGY** appears in
[Schaefer and Umans, L7](https://ovid.cs.depaul.edu/documents/phcom.pdf#page=4)
with a polynomial hardness factor.
[Ta-Shma, Umans and Zuckerman, Theorem 7.2](https://www.cs.tau.ac.il/~amnon/Papers/TUZ.C07.pdf#page=24)
reach exponent $1-\eta$ when one purchase may cover a whole 3-DNF. We need the
price per individual term. And the deletion rule is essential here. With
arbitrary rewriting the function in Corollary 3 has the one-term description
“true.”

## 2. A proof that uses every clause

Start with an exact 3-CNF $H$ on $u$ variables with two occurrences of each sign
per variable. It has $m=4u/3$ clauses, a multiple of four. We assume $m\ge4$.
Call these the data clauses. We supply a refutation that works regardless of the
contents of the data.

Proof length approximation is studied by
[Alekhnovich, Buss, Moran and Pitassi](https://mathweb.ucsd.edu/~sbuss/ResearchWeb/kproveApprox/jslnearfinal.pdf#page=2).
For hardness of finding a proof under a short-proof promise see
[Atserias and Müller](https://arxiv.org/pdf/1904.02991#page=2).
[Sidorov and coauthors](https://arxiv.org/pdf/2411.07955#page=1) study the
practical problem of minimizing resolution length. Here the algorithm gets a
specific proof in advance and can even discard all derived lines when reporting
a small contradiction.

### 2.1 Two implication chains

Use a fresh variable $y$ and two chains

$$
        y\to a_1\to\cdots\to a_{m/2-1}\to\neg y,\qquad
        \neg y\to b_1\to\cdots\to b_{m/2-1}\to y .
$$

All internal variables are fresh and distinct. Put one data clause
$C=\ell_1\lor\ell_2\lor\ell_3$ on each link $L=\neg v\lor v'$ from literal $v$
to literal $v'$. Include these four clauses in the output.

$$
                 C,\qquad
                 \neg\ell_1\lor L,\qquad
                 \neg\ell_2\lor L,\qquad
                 \neg\ell_3\lor L.                             \qquad (1)
$$

Use the old variable order first, then the internal variables along the chains,
then $y$. Resolve $C$ with the last three clauses in data variable order. The
first step has width four and we end with $L$. Resolve down each chain from the
beginning. We obtain opposite units and finish on $y$. Every input occurs
exactly once in this tree. There are $u+m-1$ variables, $4m$ clauses and $8m-1$
lines. Each variable occurs equally often with each sign. The count per sign is
four for data, three for an internal vertex and six for $y$.

**Lemma 4.** From any set $J$ of fewer than $m$ clauses keep just its data
clauses. Any model of those data clauses extends efficiently to a model of $J$.
Conversely any core of $H$ remains a core in (1).

There is a link with none of its last three clauses selected. Make the initial
literal of that chain true. Make all vertices through the tail of the missing
link true and the rest false. The other chain starts false and ends true, so set
its internal vertices false. All links except the chosen one hold. This
satisfies every selected guard independently of the data. The converse uses the
first clause of (1). $\square$

In fact the projection works whenever the three guards of any link are absent.
Thus the many clauses of the supplied proof cannot make a small contradiction
out of satisfiable data.

### 2.2 Two occurrences of each sign

We can keep the ordered tree and bound the signed occurrences more tightly. For
a variable with $d$ occurrences of each sign, pair a positive with a negative
occurrence $d$ times. For data pair each literal with its opposite in the
corresponding guard of (1). For the chain variables use occurrence order. Give
the pairs copies $v_0,\ldots,v_{d-1}$. Require the implications around the
directed cycle in index order, with the last copy implying $v_0$.

There are $6m$ copies and $6m$ binary implications. Take the implications in a
fixed order two at a time. Pad both clauses of a pair by the same positive
literal $e_1$ forced false by a fresh copy of the eight-variable
[Zhang–Peitl–Szeider enforcer](https://arxiv.org/pdf/2405.16149#page=22). In the
following array signed index $i$ means $e_i$ and $-i$ means $\neg e_i$. Read the
ten triples from left to right, top to bottom.

$$
\begin{array}{rrrrr}
 (-1,-4,-8)&(-2,-6,-8)&(-1,-6,8)&(-4,-7,8)&(-3,-5,7)\\
 (-2,5,6)&(-3,4,-7)&(3,-5,6)&(2,5,7)&(2,3,4)
\end{array}
$$

Making exactly $e_4,e_7,e_8$ true satisfies the array. The order
$3,5,8,4,6,2,7,1$ gives a width-four proof of $\neg e_1$. Number the array from
0 through 9 and the following steps from 10 through 29 in reading order. Each
triple gives the pivot and the two earlier line numbers.

$$
\begin{array}{rrrrr}
 (3,7,4)&(3,7,6)&(3,9,4)&(3,9,6)&(5,5,10)\\
 (5,5,11)&(5,8,10)&(5,8,12)&(8,2,0)&(8,2,1)\\
 (8,3,0)&(4,13,20)&(4,15,20)&(4,17,18)&(6,14,19)\\
 (6,16,23)&(6,22,19)&(2,21,26)&(2,25,24)&(7,28,27)
\end{array}
$$

Expanding from line 29 as a tree uses the ten inputs respectively
$3,2,3,2,3,2,2,3,2,2$ times. This gives 24 leaves and 47 lines. After padding,
every variable occurs twice with each sign. In total the formula has

$$
              N=6m+8(3m)=30m,\qquad
              4m+6m+10(3m)=40m\ \text{clauses}.                \qquad (2)
$$

Put the enforcers first in the order, then the nonzero copies in consecutive
blocks $v_1,\ldots,v_{d-1}$, then all representatives $v_0$ in the order of
§2.1. To recover a clause of (1) on the representatives, resolve away its
nonzero copies in block order. Whenever we need an implication, use a new tree
proving its port unit and resolve with the padded clause.

- For a positive $v_i$ with $i>0$, move forward one edge at a time to $v_0$.
- For $\neg v_i$ with $i>0$, first resolve the path from 0 to $i$ into
  $v_0\to v_i$ and then resolve on $v_i$.

All pivots are earliest in both parents. In the first case the remaining
variables in the clause lie in later blocks or are representatives. In the
second case we eliminate copies $1,\ldots,i-1$ in order in the auxiliary
derivation. No clause of (1) contains two copies of one variable.

**Lemma 5.** The resulting ordered tree has width at most four, $758m+899$ lines
and between one and thirty leaves per input.

In recovering every clause of (1) once, each directed edge of a cycle is used
$d-1$ times. For every $i>0$ the positive and negative occurrences of $v_i$
together traverse the cycle once. Hence there are

$$
            \sum_v d_v(d_v-1)
                =12u+6(m-2)+30=15m+18
$$

uses of implications. Each costs one padded leaf and 24 enforcer leaves. The
tree has $4m+25(15m+18)$ leaves, giving the stated line count. Every padded
input occurs at most five times and each enforcer input occurs at most
$2\cdot5\cdot3$ times. All occur at least once. $\square$

### 2.3 What survives both changes

Project a subset by identifying copies and using the displayed enforcer model.
All padded links and enforcer clauses become true. We are left with a subset of
(1) no larger than the one we started with. Apply Lemma 4 when the size is below
$m$. A model lifts by the same substitution.

To carry a subset of data clauses forward, include the corresponding copied
inputs, all cycle implications for their variables and the associated enforcers.
A model must give all copies of each of these variables the same value. The cost
per selected input is bounded by an absolute constant. An ordered proof on the
data can use the derivation of §2.2 just for the inputs it needs. The total line
count goes up by a constant factor at most. Even charging for new binary
indices, this costs at most an extra logarithmic factor for a polynomial-size
proof.

Both projections are fixed on slot numbers. One changed sign in a data clause
changes a second sign in its guard. The two positions stay paired on the same
copy in §2.2. Neither construction uses any information about whether $H$ is
satisfiable.

### 2.4 The SAT reduction

Use
[Theorem 1 of How Hard Is It to Find a Small Contradiction?](small_unsatisfiable_cores.md)
with exponent $\epsilon/2$ for $H$. Its variable count $u$ is proportional to
$N$ in either construction. Its short ordered proof and changing signs fit the
new budgets by §2.3. For large $u$,

$$
                    N^{1-\epsilon}<\min(m,u^{1-\epsilon/2}).
$$

Given a set within budget project to the data, use the extraction algorithm of
that theorem and lift any resulting model. This proves the first row of Theorem
1 including the search assertion. Pad the source with unused variables to handle
bounded sizes. The second row needs a different use of the construction.

## 3. A separate counterexample for each word

Use the menu of all signed triples of distinct variables on $p$ bits $x$ and $p$
bits $z$. A subset defines a CNF $B(x,z)$. Call $x$ **winning** if

$$
                         \text{no }z\text{ satisfies }B(x,z).
$$

Deciding whether a winning word exists is $\Sigma_2^{\mathrm P}$-complete. Write
the predicate of any language at that level as a polynomial-time test with an
existential and a universal word. For the negated test, put the universal word,
gate variables and any further auxiliary variables in $z$. Encode the circuit
gates by truth tables, require acceptance and fill short clauses by all sign
patterns on fresh variables. Remove tautologies and repeated literals first. Pad
either block with unused bits to a common $p$. For a fixed $x$ the resulting
conjunction has a model precisely when a counterexample exists. Giving the
entire menu by membership bits takes polynomial space and time.

Our aim is to arrange one small set of input clauses $J_x$ for each word $x$.
When $x$ wins we want $J_x$ to be contradictory. If there are no winners we want
**every** small set to have a model. We will also control what happens when we
take unions of the $J_x$'s.

### 3.1 The ingredients from the small-core construction

We recall the parts of
[§§3–7 of the preceding paper](small_unsatisfiable_cores.md#3-lists-that-survive-a-change-of-address)
we use. These describe the formula before (1). Fix a large constant $r$. Use its
parameters $h,q,K,w$ and write $B_0$ for its constant called $B$. In particular

$$
\begin{aligned}
 q &= \Theta_r(p^r),& K&=h^r=\Theta_r(q^{r-1}),\\
 w &= \left\lfloor K/(2^{20}B_0^4)\right\rfloor,
       & a&=q/(32B_0).
\end{aligned}                                                     \qquad (3)
$$

Here and below implied constants can depend on $r$. Use exactly the lists,
routes, guards and constraints for the start, the addresses and the transitions
in that paper. We summarize their properties so it is explicit what may be
changed at the final rows.

1. At depth $t$ a live enabled endpoint row holds a word of length $t$. From
   such a row at $t<p$ there must be two paths through intermediate rows, ending
   with the words extended by 0 and by 1. The start demands an enabled live
   endpoint for the empty word. Each candidate list has at most $2q$ successors
   per branch, except at the start where there are $2q^2$. Successor bits and
   activity are forced by the chosen pointer.
2. Each location has two separate rows with enable and live bits $P,R$. It is
   indexed by depth, role, two seeds $s,k$ in a field of size $q$ and a vector
   of $r$ field elements. For a given word in a given role, at most $2q^2$ rows
   have the right address. The vector required of a word at an endpoint is
   $H(s,x)$, linear in $x$ over the binary field. At each fixed depth a set $A$
   of at most $K$ words satisfies

   $$
            \sum_{s,k} |\{H(s,x):x\in A\}|\ \ge\ (q-a)^2|A|.    \qquad (4)
   $$

   This is the endpoint case of Lemma 3 there.
3. We may inspect up to $3w$ locations while choosing reservations in
   deterministic polynomial time. For each reserved word all but at most
   $q^2/64$ seed pairs are available in **every** role. Choose a first seed with
   more than $q/2$ available second seeds, and one of those second seeds for its
   endpoint. Two neighboring words share some second seed by strict majority.
   This supplies their entire path. Use the first available choice under fixed
   orderings throughout. Disjoint reservations ensure consistency across all
   inspected locations, including unused ones.
4. In particular, after choosing one enabled survivor per location, we can fix
   the start, choices, words, gates and activities at inspected locations so
   every transition and address clause on these locations holds. This uses the
   inspection rule in §7.1 there. It needs the reservations of the owner and at
   most two neighboring words. It makes no use of the result of a final test in
   deciding which final words occur. We can delay those tests.

The capacity contradiction still holds. All $2^p$ words would have to occur in
at most $2q^{r+2}$ final rows. The former is larger for sufficiently large $p$.
This holds for every choice of the new final tests.

### 3.2 A different final test

At each final row require that if it is enabled and live with word $x$, there
exists $z$ satisfying $B(x,z)$. The $z$ variables are **private to that row**. A
single shared counterexample could forbid two individually losing words from
occurring together.

For each menu position use a binary tree with one leaf per final row. Put a unit
on the root making it true for an **absent** clause and false for a present one.
Include every child-to-parent implication. Thus for a present clause the
corresponding leaf $Q$ must be false. All nodes can consistently be set to the
root value. Use the same tree slots for either sign.

For the menu triple $(\ell_1,\ell_2,\ell_3)$ read on the local $x,z$ use the
following three constraints with fresh $T,U$ per triple and row. Add the guard
$\neg P$ to each.

$$
              Q\lor\neg R\lor T,\qquad
              \neg T\lor\ell_1\lor U,\qquad
              \neg U\lor\ell_2\lor\ell_3.                       \qquad (5)
$$

For each guarded triple, with any external literal first, use the same split as
before, with a private $Z$.

$$
  (\neg P\lor A\lor Z),\qquad(\neg Z\lor D\lor E)
     \qquad\text{for }\neg P\lor A\lor D\lor E.                \qquad (6)
$$

Here $D,E$ are local. The split clauses imply the guarded one. With $P=1$ and
the guarded clause true set $Z=D\lor E$. When $P=0$ take the truth value of $D$
for $Z$. This suffices even if $Q$ is determined elsewhere.

At an enabled live row with a present triple the first line of (5) forces $T$,
then the triple must hold. Conversely, with the controls set as above, put
$T=R\land\neg Q$ and $U=T\land\neg\ell_1$. Any counterexample works on a live
row and any $z$ works at an idle row. This verifies the replacement in both
directions.

Apply the
[four-occurrence conversion of §5.2](small_unsatisfiable_cores.md#52-exactly-four-occurrences)
to this formula to obtain $H$. In brief, copies are equated to their master by a
directed cycle. Short clauses are padded with forced false variables and a fixed
completion fills the remaining occurrences. Identifying copies and using the
fixed assignments makes every input true or one original clause. For each
original clause we can also select the copied clause and enough cycle and
padding inputs to force that clause on the masters. This costs at most a
constant times one plus the sum of the occurrence counts of its variables.
Selecting **whole** cycles here makes the choice independent of the signs on the
control roots. The completion need never be selected.

Lastly apply either §2.1 alone or §§2.1–2.2. The formula is now equipped with
its proof. All these operations are polynomial time for fixed $r$.

### 3.3 The promised small sets

Given $x$, visit the start. At every visited row include its address and
transition constraints, including all the clauses for its choice lists. Include
the start units. For the required prefix at that row, stop if the address is
wrong. Otherwise visit every candidate on the list for the next step, following
only the bit of $x$ at a branch. Process each row once. At a final endpoint
include the tests (5) with both halves of (6) **only if the address is right for
$x$**. Include all control paths for that row up to and including their root
units, regardless of the signs. Lift these inputs through both occurrence
conversions as described above, omitting the second conversion in the first
version. Call the resulting set of clause indices $J_x$.

This list of indices is independent of the contents of $B$. A model would have
to select a live enabled row at the first endpoint, then a path along the
specified bits of $x$. Indeed a row at a wrong address cannot be live and
enabled with the required prefix. Every choice at a correct row has its target
among the visited rows. The path must end at a live enabled row storing $x$,
where the included tests require a counterexample. Thus

$$
                         x\text{ winning }\ \Longrightarrow\
                         J_x\text{ a core}.                    \qquad (7)
$$

There are $O_r(pq^3)$ visited rows, including the successors at wrong addresses.
At any role there are at most $2q^2$ correct rows and each has at most $2q$
candidates on the selected list, apart from the start. The menu has
$8\binom{2p}3$ entries. Each final row takes $O(p^3)$ extra slots plus a path of
length $O_r(\log q)$ per entry when needed. Control degrees are bounded. As in
[§6.2 of the preceding paper](small_unsatisfiable_cores.md#62-accounting-for-bits)
every variable before the first conversion occurs $O_r(q^2)$ times. Each row has
$O_r(q^2)$ local slots, and the entire collection of control trees takes linear
space in the number of their leaves. Allowing $O_r(q^4)$ visited rows,
$O_r(q^3)$ inputs per visit with paths, $O_r(q^2)$ slots to lift each input and
constant factors in §2, we have

$$
             q^{r+2}\le N\le C_r q^{r+5},\qquad
             |J_x|\le C_r q^9 .                                \qquad (8)
$$

We may enlarge $C_r$ throughout. Choose $r$ so that $(r+2)\epsilon>12$ and
$(r+5)\epsilon>16$. In particular

$$
    C_r q^9\le N^\epsilon,\qquad
    C_r q^9 N^{1-\epsilon}=o(w),\qquad
    2N^{1-\epsilon}\le K                                      \qquad (9)
$$

eventually. The number of varying signs is $O(p^3)$, also within the budget. All
bounded cases can be padded. The degrees of the polynomials here can be very
large.

### 3.4 Reading an arbitrary proposed core

**Lemma 6.** From any set $J$ of at most $\min(w,m-1)$ supplied indices we can
list at most $|J|$ words in polynomial time. If every listed word has a
counterexample, those counterexamples suffice to construct a model of $J$.

Project by §2.3 to the data and from the data to the original row clauses. There
are at most $3|J|$ locations to inspect. Choose survivors, set the control trees
to their prescribed values and use §3.1 to determine the rows and paths before
assigning counterexamples. For each enabled live final row at which a selected
input belongs to the split tests (5)–(6), list its word. Each projected input
can cause at most one such entry. Control paths alone cause none.

If all the listed words have counterexamples, use them in their respective rows.
The row variables are private. At a live final row with no selected test give
the fresh test bits arbitrary values. At the idle and disabled rows use §3.2.
The previously fixed routing satisfies all remaining selected clauses. Lift the
model through both substitutions, breaking a link as in Lemma 4. This proves the
claim. $\square$

For $|J|\le N^{1-\epsilon}$ the lemma applies by (9) and $m=\Theta(N)$.
Consequently a core within budget yields at least one winning word on the list.
No SAT queries are required to **write the list**. To identify a winner in the
list, one can ask SAT about the counterexamples. If no word wins, all sets
within budget have models. Together with (7)–(9) this proves the second row of
Theorem 1. $\square$

## 4. When can two satisfiable sets cause trouble together?

In general two satisfiable sets of clauses can have a contradictory union. For
example, each of $\{v\}$ and $\{\neg v\}$ is satisfiable. We can prevent this
even when many of the sets constructed above are selected together.

**Theorem 7.** Use the single formula of §3 and its fixed sets $J_x$. Let $A$ be
any subset of an affine subspace of the binary word space of cardinality at most
$N^{1-\epsilon}$. Then

$$
        \bigcup_{x\in A} J_x \text{ is a core }
              \quad\Longleftrightarrow\quad
                 \text{some }x\in A\text{ wins}.                \qquad (10)
$$

The same equivalence holds for any $A$ of size at most $q/(4p)$ without a
condition on its span. There may be winners outside $A$ in both statements.

By (7) the reverse implication holds for all $A$. For the forward direction let
$U$ be the indicated affine subspace. We can apply Lemma 6 since the union has
size at most $C_r q^9 N^{1-\epsilon}=o(w)$, and $w=o(m)$ by (3) and (8). We will
make its list a subset of $A$ by refining how we choose seeds.

For each final word $y$ whose reservations are used, take the affine span $U_y$
of $U\cup\{y\}$. Its size is at most $2|U|\le K$. In particular (4) holds for
$U_y$, and its right side is at least $(7/8)q^2|U_y|$. For a seed pair where
$H(s,\cdot)$ fails to be injective on $U_y$ the image has size at most
$|U_y|/2$. In fact translation by the difference of two colliding words pairs
the words in every fiber. It follows that at most $q^2/4$ seed pairs fail
injectivity.

Discard these pairs in choosing the seeds for $y$. At most $q^2/64$ others are
unavailable by reservation. More than half of all pairs remain, so some first
seed still admits more than half the second seeds. Apply the ordinary majority
rule to these remaining pairs, using the same rule at every inspection that
needs $y$. This choice depends only on $U$, $y$ and its reservation. In
particular the incoming path and endpoint agree and the neighboring reservation
can still supply a common second seed.

Every word $y$ listed by Lemma 6 has a live enabled final row for which a test
was supplied by some $J_x$, $x\in A$. Indeed projection of an added cycle,
padding or guard input never produces such a test. By §3.3, the row has the
correct address for $x$. Activity gives the correct address for $y$. The chosen
seed separates the entire $U_y$, so $x=y$. If no word of $A$ wins, fill the
counterexamples to obtain the required model.

For the last assertion dispense with $U$. For every $x\in A$ different from $y$,
the first coordinate of $H(s,x)-H(s,y)$ is the evaluation at $s$ of the nonzero
polynomial with coefficients $x_i-y_i$ and degree at most $p-1$. This follows
from the first power in
[§3.1 of the preceding paper](small_unsatisfiable_cores.md#31-two-seeds). Thus
at most $|A|(p-1)q\le q^2/4$ pairs fail to separate $y$ from $A$. Use the same
discard rule and proof. The empty union is satisfiable. $\square$

### 4.1 A limit on any fixed family of sets

One might ask for (10) for **all** sets of size at most $N^{1-\epsilon}$. Here
is an obstruction that does not use our addresses.

**Proposition 8.** Suppose the input indices are fixed for each word, every
$J_x$ has size at most $b$, and there are fewer clause slots than words. If we
can choose a source with any one specified word as the sole winner and (7)
holds, then some source has a contradictory union of at most $b$ losing sets.

Otherwise each $J_x$ would have to contain a private slot. Indeed, if $J_x$ has
none, for each of its slots choose another word whose set contains it. Choose
the source where $x$ alone wins. At most $b$ other sets now cover the core
$J_x$. Private slots for all words are impossible by counting. $\square$

In §3 take the long clause saying that the word differs from the specified one.
Split it into a chain of triples using $p-3$ fresh $z$ bits. For example the
first clause is $\ell_1\lor\ell_2\lor z_1$, the next
$\neg z_1\lor\ell_3\lor z_2$, and the last
$\neg z_{p-3}\lor\ell_{p-1}\lor\ell_p$ for $p\ge4$, omitting intermediate
clauses as necessary. This has a counterexample exactly for the other words. We
have $2^p$ words and polynomially many clause slots. So the obstruction already
applies with $b=\lfloor N^\epsilon\rfloor$.

## 5. How many answers do we need?

Suppose we are given $d$ marked subsets of the inputs of the formula, at least
one of them a core. The task is to return **at most $t$ indices**, at least one
of which names a core. Even if only one subset is a core, it is sufficient to
include its number somewhere among the $t$. How much can internal computation
save on the number of oracle answers?

**Theorem 9.** Fix $0<\delta<1$. Let $d=d(N),t=t(N)$ be polynomial-time
computable in $N$, with $2\le d\le N^{1-\delta}$ and $1\le t<d$. The task can be
done in polynomial time with at most

$$
                   Q=\left\lceil\log_2(d/t)\right\rceil         \qquad (11)
$$

adaptive SAT queries. If a deterministic polynomial-time algorithm uses at most
$Q-1$ queries to **any fixed yes-or-no oracle** and solves the task for all
sufficiently large $N$, then $\mathrm P=\mathrm{NP}$.

The lower bound holds with either supplied proof in Theorem 1, even if exactly
one marked set is a core and a union of marked sets is a core precisely when it
includes that one. For any fixed rational $0<\epsilon<\min(1/2,\delta/2)$ the
sets can be required to have at most $N^\epsilon$ clauses each and at most
$N^{1-\delta/2}$ clauses altogether.

For the upper bound split the current indices as evenly as possible. Ask whether
the conjunction of the clause sets on one side, with **disjoint renamings** of
their variables, is satisfiable. If so go to the other side. If not, stay on the
queried side. This preserves a core on the chosen side. After $Q$ splits at most
$\lceil d/2^Q\rceil\le t$ indices are left. Stop earlier if possible. For the
special unions in Theorem 7 even the renamings are unnecessary.

### 5.1 Removing all the oracle answers

Consider a Boolean circuit $C(y,w)$, with $y$ marked. We charge for every named
input in its description length $l$. Assume for the correctness argument that

$$
                \{y:\exists w,\ C(y,w)=1\}=\{y_*\}.
$$

We will list candidates including $y_*$ in deterministic polynomial time without
any oracle. This suffices for $\mathrm P=\mathrm{NP}$ by
[Theorem 2 of the membership comparability paper](one_wrong_answer_sheet.md#11-the-promise-we-use).
The running time and list bound must apply even without the displayed promise.

Choose $p$ a sufficiently large fixed polynomial in $l$. Compute $N$ for the
menu of §3, then $d,t,Q$ and $h'=\lceil\log_2 d\rceil$. For any binary $h'$-row
matrix $M$ acting on $y$, encode the following counterexample condition in
$B(x,z)$.

$$
         \exists y,w\quad C(y,w)=1\quad\text{and}\quad
                    \pi(My)\ne \operatorname{first}_{h'}(x).    \qquad (12)
$$

Use binary names $0,\ldots,d-1$ and let $\pi$ retain these names and redirect
all unused names to 0. The $z$ bits include $y,w$ and circuit auxiliaries, as in
§3. This choice of sizes is uniform. Since $N$ is polynomial in $p$, the matrix
has $O(\log p)$ rows. The gates and auxiliary bits for (12) take
$O((l+1)(1+\log p))$ space, which fits in $p$ for sufficiently large fixed
polynomial padding. Ignore the remaining bits of $x$. Only the matrix needs to
be encoded in addition to the circuit and the small comparison.

Mark $J_{x_i}$ for the $d$ words $x_i$ consisting of $i$ followed by zeros. They
lie in a binary subspace of size $2^{h'}<2d\le N^{1-\epsilon}$ for large inputs.
By (10) exactly the set for $i=\pi(My_*)$ is a core and the promised union
behavior holds. Each set is small by (9), even for this choice of $\epsilon$.

Simulate the proposed algorithm on **every** one of the $2^{Q-1}$ binary answer
strings. Stop each run at its polynomial clock or before a further query. Retain
only outputs with at most $t$ valid indices. Fewer than $d$ indices can appear
in total, since

$$
                        t2^{Q-1}<d .
$$

Choose an omitted name $j$. Under the uniqueness promise the correct answer
string, padded if necessary, is among those tried. Hence $j\ne\pi(My_*)$ and in
particular $j\ne My_*$. This argument uses no property of the oracle other than
one bit per reply. The simulation costs polynomial time even on unpromised
instances, since $2^{Q-1}<d$.

### 5.2 Turning an omitted name into a list

Extend possible prefixes of $y_*$ one bit at a time, starting at the empty
prefix. Whenever at least $2^{2h'}$ strings survive at a level, find a binary
matrix with $h'$ rows whose image on these strings has **all** $2^{h'}$ values.
This can be done in deterministic polynomial time by
[Corollary 4 of the same paper](one_wrong_answer_sheet.md#2-choosing-a-binary-matrix).
Pad its rows with zeros on the unexamined positions. Use §5.1 to obtain an
omitted name. Delete every prefix mapping to that name.

This deletes at least one string and preserves the right prefix under the
promise. Repeat until the level has fewer than $2^{2h'}$ strings and then
extend. The list always has polynomial size, since $2^{h'}<2d$. Print the last
level. This proves Theorem 9. $\square$

For example, narrowing 1,000 marked sets to 10 takes seven SAT answers in the
worst case unless $\mathrm P=\mathrm{NP}$. Six answers allow only 64 sequences
and ten guesses on each. The reason we cannot fill in the missing information by
reading the input is the reduction in §§5.1–5.2.

The answer-enumeration argument is related to
[Chang, Gasarch and Lund, §4](https://www.cs.umd.edu/~gasarch/papers/bdqapprox.pdf#page=7)
on bounded queries. Independent copies of small instances can also encode a list
of alternatives if one allows extra space per alternative. Theorem 7 provides
many overlapping lists in one fixed formula, with exponentially many possible
words. It allows the group question to be asked directly about the original
clauses.

### 5.3 Even without a list of marked groups

How much shorter can we make the list in Lemma 6?

**Corollary 10.** Fix rational $0<\beta,\eta<1$. For sufficiently small fixed
$\epsilon>0$, the following polynomial-time procedure would imply
$\mathrm P=\mathrm{NP}$. Given the source in §3, the constructed instance with
its proof and **any** core $J$ of at most $N^\beta$ clauses, list at most
$|J|^{1-\eta}$ words including a winner. The winner need not be one of the words
that generated $J$.

Take $h'=\lfloor(\beta/2)\log_2 N\rfloor$, $d=2^{h'}$ and use (12) with $\pi$
the identity. Give the procedure the union of the $d$ sets in §5.1. For a unique
projection this is a core by (7). Its size is at most $dN^\epsilon\le N^\beta$
for $\epsilon<\beta/2$. Choose $\epsilon$ even smaller so that

$$
                      (\beta/2+\epsilon)(1-\eta)<\beta/2 .
$$

Fewer than $d$ words are returned for large $N$. Project them to their first
$h'$ bits and take any missing name. Under the promise every winning word begins
with $My_*$. Thus we again have the omitted name needed in §5.2. Cap the
computation and the output size on all inputs, so it always produces some
omission. This proves the corollary. $\square$

## 6. Checks and scope

The [eleven Lean modules](../knowing/lean/README.md#shortening-a-given-proof)
cover finite parts of the reasoning. They include the ordered tree for the two
chains, the 47-line enforcer tree, propagation through copies, the split
counterexample tests, injectivity from expansion and the counting obstruction.
The inspection and union results take the validity of the local readings and the
descent to the checked rows as hypotheses. The
[query lower bound](../knowing/lean/Knowing/CoreQuestions.lean) proves
$\mathrm P=\mathrm{NP}$ from an efficient simulation with too few possible
output indices and the specified success condition for unique projections. The
assembly of the actual formulas, their size and time bounds and the translation
from an oracle algorithm to that simulation are paper proofs.

The [reproduction program](../knowing/experiments/check_proof_shortening.py)
performs separate finite checks. The proof reader verifies all pivots, the
order, width, leaf multiplicities and the single use of every nonroot line from
the printed bytes. On 64 data clauses it gives the following counts.

| Version | Variables | Clauses | Given lines | Given bytes | Largest multiplicity |
| ------- | --------: | ------: | ----------: | ----------: | -------------------: |
| §2.1    |       111 |     256 |         511 |      10,868 |                    1 |
| §2.2    |     1,920 |   2,560 |      49,411 |   1,456,169 |                   30 |

Alternative proofs of 145 and 12,145 lines use respectively 31 and 589 input
indices. Both project to the same 31 contradictory data clauses. The program
also checks 64 models with one broken link. The alternative proofs give upper
bounds only.

- Over the field of size 256 the test enumerates all 10,795 two-dimensional
  binary subspaces. Each meets the $7/8$ expansion test with the chosen 16
  seeds. At most three seeds fail injectivity on any one subspace.
- For a small instance before occurrence conversion, each of the four words
  supplies 7,657 of 26,009 clauses. Across all 16 winning sets and 16 choices of
  union, CaDiCaL finds exactly the 175 predicted contradictions. A separate test
  checks all 81,858 combinations of $d,t$ and nonempty winning set for
  $2\le d\le12$ in the halving algorithm.
- For a deliberately crowded test with 32 words and 16 final rows, the
  counterexample predicate is
  $(x_1\lor x_2\lor z_1)\land(\neg z_1\lor x_3\lor z_2)\land
  (\neg z_2\lor x_4\lor x_5)$. The only winner is word 0. Numbering $x_1$ as the
  low bit, words 6 and 8 each give a satisfiable set. Together they cover all
  20,154 clauses of the set for word 0. CaDiCaL confirms that their union is
  contradictory.

These are small tests outside the asymptotic parameters. In particular the
crowded test lacks the expansion used in Theorem 7. The reductions above
establish consequences of efficient shortening and of saving an oracle answer.
Whether either saving is possible remains open.
