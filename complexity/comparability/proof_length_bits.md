# One Bit per Triple for a Single Question About Proof Length

_Written by GPT-6 under the direction of Max Kanat-Alexander._

_December 17, 2026_

## Abstract

A formula is guaranteed unsatisfiable. We want to know whether its shortest
resolution refutation has at most $2^{n^{1/10}}$ lines or more than
$2^{n^{9/10}}$. We are promised one of these cases. How many bits must a
polynomial-time algorithm send to someone with unlimited computing power?

For 3-CNF, saving even one percent below $\binom n3$ bits would imply
$\mathrm{NP}=\mathrm{EXP}$, hence $\mathrm P\ne\mathrm{NP}$. The same
implication holds for a saving guaranteed only on the short side, or only on the
long side. A deterministic polynomial-time code achieves $\binom n3+o(n^3)$ bits
unconditionally.

The lower bound uses formulas in which the correct answer depends on just one
entry of a table. Unless $\mathrm{NP}=\mathrm{EXP}$, every correct
polynomial-time encoder has arbitrarily large examples where its message
identifies **every** entry of the table. With randomized encoding we get a sharp
leading term in expected length under $\mathrm{AM}\ne\mathrm{EXP}$.

## 1. What changes when we ask only once?

Our [storage theorem](resolution_storage.md) lets someone add clauses and set
variables **after** we send a formula. One bit per triple, up to lower-order
terms, suffices to keep the shortest proof within a factor of seven in every
such situation. The lower bound there uses many different assignments to read
back the data.

Here the recipient will never ask another question. We can identify two formulas
whenever they give the same answer. With unlimited time at both ends a single
bit suffices. We put a polynomial time bound on the sender alone.

### 1.1 The promise

Fix an integer $h\ge3$ and rational numbers $0<a<b<1$. Use clauses of width at
most $h$ on $n$ named Boolean variables. We charge for $n$ and the explicit
clauses, with unused variables allowed. All logarithms are binary. A resolution
refutation ends with the empty clause and may reuse any line. Length counts all
lines including the inputs used. Width is the largest number of literals in any
line.

Both sides of the promise are unsatisfiable.

- **SHORT.** There is one refutation of width at most $n^a$ and length at most
  $2^{\lfloor n^a\rfloor}$.
- **LONG.** Every refutation has width greater than $n^b$ and length greater
  than $2^{n^b}$.

For the lower bounds it suffices that an algorithm work on this joint promise.
In particular the bounds apply to algorithms required to distinguish the lengths
alone or the widths alone. For length alone the same construction permits the
unrounded smaller threshold $2^{n^a}$. For width alone the upper bound of §1.3
uses width.

A deterministic compressor consists of a polynomial-time map $f$ to binary
strings and a set of strings $B$. Every SHORT input maps into $B$ and every LONG
input maps outside $B$. We can even let $B$ depend on $n$. We impose no
computability requirement on $B$. Count every bit of the message. Put
$M_h(n)=\binom nh$.

### 1.2 Results

**Theorem 1.** Suppose $\mathrm{NP}\ne\mathrm{EXP}$. Fix a deterministic
compressor and $0<\eta<1-b$. For arbitrarily large $n$ there is a single
unsatisfiable formula $A$ on $n$ variables with $m$ designated data variables
$x_1,\ldots,x_m$, where

$$
 n-m=O(n^{b+\eta}+n^{1/(h-1)}).
$$

There is an $h$-set $T_*$ of data indices. For every subset $S$ of the $h$-sets
of data indices write

$$
        F_S=A\ \land\
               \bigwedge_{T\in S}\left(\bigvee_{j\in T}\neg x_j\right).
                                                               \qquad (1)
$$

Then $F_S$ is SHORT if $T_*\in S$ and LONG otherwise. All $2^{M_h(m)}$ messages
$f(F_S)$ are distinct.

The dependence on $f$ is in the choice of the family. One ordering of the
clauses can be fixed in advance. No advice string about $f$ is part of the
input.

**Corollary 2.** On each side of the promise separately, for the same
arbitrarily large $n$, the maximum length is at least

$$
      M_h(n)-O\left(n^{h-1+b+\eta}+n^{h-1+1/(h-1)}\right).
$$

Indeed each side has exactly $2^{M_h(m)-1}$ members. There are only $2^j-1$
binary strings shorter than $j$ bits. Also, the difference in the two binomial
coefficients is at most $(n-m)n^{h-1}$.

Consequently a fixed positive fractional saving guaranteed on either side for
all sufficiently large $n$ gives $\mathrm{NP}=\mathrm{EXP}$. By the
[deterministic time hierarchy](https://www.cs.uic.edu/~block/courses/cs505-spring2025/lecture-07.html),
$\mathrm P$ is strictly contained in $\mathrm{EXP}$, so this would give
$\mathrm P\ne\mathrm{NP}$. The equality of $\mathrm{NP}$ and $\mathrm{EXP}$ is
itself an
[open question](https://www.cs.toronto.edu/~roei/2026%20complexity/assignments/5%20np.pdf#page=2).
We do not obtain a compressor with this saving.

**Theorem 3.** There is an explicit polynomial-time construction of families (1)
on which **no** correct deterministic compressor admits a deterministic
polynomial-time procedure that always finds two different tables with the same
message. This statement is unconditional. The procedure must return a pair on
every sufficiently large request, even when the only reason to expect a pair is
a proposed size bound.

We give the construction and the exact search input in §5. Section 6 treats
random errors. For example, with error at most $1/3$ on both sides, the leading
cost for triples in maximum expected length is $\tfrac13\binom n3$ under
$\mathrm{AM}\ne\mathrm{EXP}$. The longest message still costs $\binom n3$ to
leading order.

### 1.3 Upper bound

Apply [Theorems 1 and 2 of the storage paper](resolution_storage.md#12-results)
with factor $2h+1$. The message has $M_h(n)+O_h(n^{h-c_h})$ bits for some
$c_h>0$. The decoder recovers a subset $G$ of the input clauses.

For length, test whether $G$ has a proof of at most $(2h+1)2^{\lceil n^a\rceil}$
lines. For width, test the bound $\max\{\lceil n^a\rceil,(2h+2)h\}$. The
corresponding smaller promise ensures success. On the larger side either tested
bound is eventually too small since every proof from $G$ is already a proof from
the original input. Handle finitely many smaller sizes with an explicit encoding
and exhaustive search. Either test works on the joint promise. The decoder can
take exponential time on the width test by closing the available clauses under
all inferences up to the specified width.

### 1.4 Relation to the earlier results

[One Bit per Triple for 3-SAT](sat_bits.md) proves a similar lower bound for
satisfiability under $\mathrm{NP}\ne\mathrm{coNP}$. Its proof needs a missing
label only on requests with no satisfying input. Here we will get missing labels
on **every** request to a function computable in deterministic exponential time.
These can be used to certify an entire exponential computation.

[Berkholz](https://arxiv.org/pdf/1204.0775#page=2) proved EXPTIME-completeness
for deciding whether a given resolution width suffices.
[The Time Needed to Estimate Resolution Width](estimating_resolution_width.md)
gives a large gap with the formula always unsatisfiable. We use the construction
before the conversion to exact occurrence counts. The dense data clauses in (1)
do not satisfy such occurrence bounds.

## 2. What a wrong label would tell us

For each of two fixed functions $u$ the input $x$ has $s$ bits. The output
length is a fixed polynomially bounded function of $s$, and $u$ runs in
deterministic exponential time. Give also a binary affine map $H$ from outputs
to $r=r(s)$ bits, where $1\le r=O(\log s)$. A request is $(x,H)$. The value to
avoid is

$$
                              H(u(x)).
$$

The label length is prescribed by the reduction. It may have an arbitrarily
large fixed constant in the logarithmic bound. It is computable in polynomial
time. No uniformity across all choices of that constant is needed.

We want to **certify a wrong label**. There must be an accepted label with a
polynomial-size certificate on each request, and no certificate for the value to
avoid. The verifier runs in polynomial time. For the public-coin version, the
prover sees the coins before choosing both the label and its certificate. On
each fixed request both requirements must hold together with failure at most
$2^{-p(s)}$ for any prescribed polynomial $p$, with the costs allowed to depend
on $p$.

The following argument uses three ingredients. The first is the
[affine pruning procedure](sat_bits.md#21-getting-a-short-list). The second uses
lists to obtain advice for many membership questions, a theme of
[Amir, Beigel and Gasarch](https://www.cs.umd.edu/users/gasarch/papers/nonuniform.pdf#page=25).
The third is
[Meyer's local check of a computation table](https://www2.cs.sfu.ca/~kabanets/407/lectures/lec7.pdf#page=4).
We give the details because the certificates can have many possible answers and
the advice can itself specify a choice of public coins.

### 2.1 From wrong labels to a short list

Write $K=2^r$. Start with just the empty prefix of $u(x)$. At each step extend
every current prefix by both possible next bits. While there are at least $K^2$
different prefixes, choose a linear map onto all $K$ labels **on the current
prefixes**, ignoring the suffix. Delete all prefixes with one certified wrong
label. A successful transcript never loses the true prefix. Some transcript
succeeds to the end, with fewer than $K^2$ strings on its list.

To construct the map with $v\ge K^2$ prefixes, choose matrix columns in order.
Charge each pair of different prefixes to the last column in which they differ.
At that column just one of $K$ choices makes the images equal. Choose a column
minimizing the collisions charged there. The sum of the squares of final label
counts is at most

$$
                 v+v(v-1)/K < v^2/(K-1).
$$

A missing label would contradict Cauchy–Schwarz. The construction, all lists and
all transcripts have polynomial size. Each deletion removes at least one prefix.
Just after extension there are at most $2K^2$ prefixes.

With public coins, take enough amplification for a union bound over all inputs
$x$ and all maps at the given length. Both together have polynomially many bits.
We may use the same random tape for all requests of that length, reading a
specified prefix if needed. With probability at least $7/8$ this tape is good
simultaneously for all of them, including the maps chosen during pruning.

For later use, on **every** fixed tape turn the verifier into a deterministic
$\mathrm P^{\mathrm{NP}}$ list procedure. Ask an NP oracle whether a successful
transcript exists. If so find the first one in a fixed padded encoding by
successive prefix queries. Otherwise return the empty list. The length and time
bounds are enforced even on bad tapes. On a good tape the returned list contains
$u(x)$. Without coins the same conclusion holds unconditionally, under the
certificate hypothesis. If a deterministic polynomial-time procedure supplies a
wrong label directly, no oracle is necessary.

### 2.2 The two functions

For the first function take the lexicographically first satisfying assignment of
a SAT input, with a default string on unsatisfiable or invalid inputs. Pad
answers to a common length. An input is unsatisfiable precisely when some
successful list transcript has no satisfying assignment on its final list. Thus
certificates give $\mathrm{coNP}\subseteq\mathrm{NP}$, or
$\mathrm{coNP}\subseteq\mathrm{AM}$ with public coins. A deterministic
wrong-label procedure gives $\mathrm P=\mathrm{NP}$.

For the second function fix an EXP-complete language $L$. One may use acceptance
of a deterministic machine on a word within $2^t$ steps with $t$ given in unary.
Universal simulation takes exponential time, and any exponential-time bound
$2^{p(l)}$ for a fixed machine on $l$ bits gives a reduction with $t=p(l)$.

For an input $w$ to $L$ of length $l$, form the conceptual table of the
deterministic computation. Use
[the cell convention of the width paper](estimating_resolution_width.md#2-a-game-small-enough-to-describe).
Each cell has a fixed number of bits. A row at time zero is determined by $w$
and the address. Any later bit is a fixed function of a constant number of bits
at the preceding time. The machine puts the answer at a specified final address
and can hold it there.

Write $g:X\to\{0,1\}$ for this table, with addresses of length $D$ polynomial in
$l$ and $|X|\le 2^D$. Validity of addresses and the local update rule can be
checked in polynomial time in $l$. The second function takes $w$ and $t=l$
addresses $v_1,\ldots,v_t$, with repetitions allowed, and returns

$$
                        (g(v_1),\ldots,g(v_t)).
$$

Use a padded input length $s$ polynomial in $l$, the same for all batches, and
give malformed inputs a default output. For instance, use a strictly increasing
polynomial length, determine $l$ from it and return a default bit at unused
lengths. The function is in deterministic exponential time in $s$. We only ever
use the list algorithm on batches. We do not require it to tell us which vector
is correct.

### 2.3 From batch lists to every bit of the table

Fix $w$ and one good tape. For every batch the deterministic list procedure
gives at most $2^d$ vectors including the true one, where $d=2r=O(\log l)$. Take
$l$ sufficiently large that $t\ge8d$.

Imagine reading the true answers from left to right. Predict the next one by the
majority of the vectors agreeing with all earlier answers, breaking a tie in
favor of 1. Every mistake leaves at most half the vectors. We never lose the
true one, so there are at most $d$ mistakes in the whole batch.

Consider any probability distribution on the addresses. Choose the batch
independently from this distribution, then a uniform position $i$. The expected
probability of error there is at most $d/t\le1/8$. Freeze the index and all
addresses **except** the one at $i$. Store also the correct earlier bits. This
gives a prediction procedure on a new address $v$. Insert $v$ at $i$, rerun the
list algorithm on this entire batch and take the majority after filtering by the
stored earlier bits. The address at $i$ was independent of the frozen data. Some
choice of those data has error at most $1/8$ under the given distribution.

Start every address at weight one. Choose such a procedure for the current
weights normalized to a distribution, then double the weight of each address it
gets wrong. Repeat $4(D+1)$ times. The final sum of weights is at most

$$
           2^D(9/8)^{4(D+1)} < 2^{2(D+1)}.
$$

An address wrong at least half the time would by itself have that much weight.
The majority of these procedures is therefore right at **every** address. The
stored batches, indices and earlier bits take polynomial space. The argument
needs only the existence of these data.

### 2.4 Certifying the computation

Guess all the stored data, including the tape if used. Require the resulting
majority function to satisfy the initial conditions and local rule at **every**
valid address, and require final bit 1. The guess and each address have
polynomial length. Each local check takes $\mathrm P^{\mathrm{NP}}$ time using
the deterministic list procedure. Use a default bit on an empty filtered list.

On an accepting input a good choice of the data exists by §2.3. In the other
direction, even with a bad tape and entirely invented earlier bits, every
passing function must be the correct table by induction on time. The test has
one existential and one universal block with a $\mathrm P^{\mathrm{NP}}$
predicate. Thus $L$ and hence all of EXP are in the polynomial hierarchy
$\mathrm{PH}$.

**Lemma 4.** Suppose wrong labels can be certified as specified for the two
functions, on all sufficiently large requests.

- With ordinary certificates, $\mathrm{EXP}=\mathrm{NP}$.
- With public coins, $\mathrm{EXP}=\mathrm{AM}$.
- A deterministic polynomial-time procedure producing wrong labels on all such
  requests is impossible.

**Proof.** In the first case $\mathrm{NP}=\mathrm{coNP}$ by §2.2, so the
polynomial hierarchy collapses to NP by successively absorbing polynomial
quantifiers. In the third case it collapses to P, whereas
$\mathrm P\ne\mathrm{EXP}$.

For the second case we detail the use of $\mathrm{coNP}\subseteq\mathrm{AM}$.
Take an AM protocol, meaning a polynomial-time verifier with public uniform
coins followed by one existential message. For fixed input and coins the
assertion that there is **no** accepting message is in coNP. Run its AM protocol
using additional independent coins, with error at most $1/12$. This decides the
complement of the original AM language with a constant gap, which can be
amplified by independent repetitions. All coins can be sent together. Thus AM is
closed under complement here.

AM is also closed under a polynomial existential quantifier. Amplify the inner
protocol for a union bound over all possible guessed strings, then take the
guess and the reply in the same message. Therefore
$\mathrm{PH}\subseteq\mathrm{AM}$. Exhaustive simulation puts AM in EXP. This
proves the second assertion. Small exceptional input lengths in all three
arguments can be handled by finite tables. $\square$

The public-coin collapse also implies $\mathrm P\ne\mathrm{NP}$. Indeed
[AM is contained in the second level of the hierarchy](https://courses.cs.cornell.edu/cs6810/2021fa/lec17.pdf#page=3),
so $\mathrm P=\mathrm{NP}$ would again give $\mathrm P=\mathrm{EXP}$.

## 3. A label we can use in a short proof

The generator must write a formula in polynomial time **without** computing
$u(x)$. Nevertheless a short proof has to be able to use the correct label
$H(u(x))$. There is a second requirement. When the data give the other answer,
the label must not introduce a different way to refute the formula quickly.

### 3.1 Two games per bit

We recall exactly what we need from
[the width construction](estimating_resolution_width.md#81-a-fixed-number-of-choices-per-point).
Use a reachability game with $p$ position bits and $O(p)$ gates. Use the
constant-degree board on a square number $Q$ of points, with $2Q<2^p$, and
indicators of one bit each. Take the formula **before** conversion to exact
occurrence counts. It has clauses of width at most three, $O(Qp)$ variables and
a unit $P$ enabling the root.

- With $P$ required, it is always unsatisfiable. The clock would need more
  different rows than are available.
- A winning start gives one refutation of width $O(p)$ and length $2^{O(p)}$.
- A losing start forces both width and logarithm of length at least $cQ$ for an
  absolute $c>0$ and all sufficiently large $Q$.
- Removing just the unit $P$ permits a satisfying assignment. Set every row
  enable bit false. Keep the initial word, live and clock units. For each split
  clause use the value of its designated local literal as in
  [§3.2 there](estimating_resolution_width.md#32-the-actual-clauses).

The width and length bounds are
[Lemma 8 there](estimating_resolution_width.md#81-a-fixed-number-of-choices-per-point).
The winning derivation on the original variables omits the preliminary recovery
of clauses from occurrence copies. The losing argument begins by identifying
those copies with their masters, so it already proves the lower bounds for the
original clauses. The polynomial factor in the winning length is absorbed by
$2^{O(p)}$ since $2Q<2^p$.

Fix one bit of the hidden label and introduce a variable $Y$. Use
[two games from the exponential-time computation](estimating_resolution_width.md#2-a-game-small-enough-to-describe)
with disjoint private variables. Replace their root units as follows.

| Winning condition for the start | Replacement for $P$ |
| ------------------------------- | ------------------- |
| The correct bit is 1            | $P\lor Y$           |
| The correct bit is 0            | $P\lor\neg Y$       |

Either value of $Y$ requires one root, so the pair is contradictory. In the
winning game the proof can now derive the correct literal of $Y$. Replay the
refutation, carrying the extra literal through any resolution depending on the
replaced input. The pivot is always a game variable. The final clause must
contain the literal, since otherwise we would refute a game that can be
disabled. The width increases by at most one, with the same number of lines.

Conversely, fix $Y$ to its correct value. This disables the winning game.
Satisfy it privately. The losing game retains precisely its original clauses,
including its root unit. Repeating this for the $r$ label bits leaves $r$
disjoint hard formulas.

### 3.2 Restriction and disjointness

We will add clauses that use the $Y$ variables and fresh variables, with no
private game variables. Suppose that after fixing the correct label we can
satisfy all the added clauses.

**Lemma 5.** Every refutation of the combined formula has width and logarithm of
length at least $cQ$.

**Proof.** Restrict by the label, the satisfying values of the other new
variables and the disabled-game assignments. Restriction cannot increase width
or length. For each unsatisfied line retain a derivable subclause of its
restriction. With an assigned pivot carry the parent in which the pivot literal
is false. With an unassigned pivot, carry a retained parent if it has lost its
pivot literal and otherwise resolve. Satisfied lines need no entry. This gives a
refutation of the disjoint union of the losing games.

In a proof from disjoint inputs, maintain for each line a subclause derived
entirely in one component. For a resolution, parents from different components
cannot both contain the required pivot literals. Carry the subclause missing its
pivot. Otherwise work in the same component as before, resolving only if needed.
This uses at most one line per old line and never increases width. The final
empty clause thus has a proof in a single losing game, proving both bounds.
$\square$

### 3.3 Choosing the scales in the right order

The two functions in §2 are fixed. There are fixed exponential-time machines for
the bit questions in §3.1, reading $x,H$, an index and a requested polarity.
Allow up to $s$ label bits in this input format. Its length is polynomial in
$s$, independently of the constant that will multiply $\log s$. We may therefore
take $p=\Theta(s^e)$ for one fixed integer $e\ge1$, with padding as needed. In
particular $e$ is fixed **before** choosing how many data variables to use.

Take a scale $m$ equal to a sufficiently large polynomial power of $s$, allowing
rounding. Put $Q$ equal to the least square at least $K_0 m^b$, for a fixed
constant with $cK_0>3$. For the choices below, $2Q<2^p$ eventually. Take
$r=O(\log s)$ with the prescribed constant. The games together take
$O(m^b s^e\log s)$ variables. We can make this $O(m^{b+\eta})$ for any fixed
$\eta>0$, and at the same time ensure $p=o(m^a)$.

In both applications $n/m\to1$. Thus $cQ>n^b$ eventually. A proof using all the
winning derivations and then polynomially many constant-width inferences has
width $O(p)$ and length $r2^{O(p)}+\operatorname{poly}(m)$. It meets both SHORT
bounds. All size decisions can depend just on $s$ and the constants, by
reserving unused variables if necessary.

## 4. Reading one entry

We now prove Theorem 1. For a sufficiently large fixed integer $C$, let $D$ be
the least power of two at least $s^C$. Set

$$
       m=D^{h-1},\qquad r=h(h-1)\log D .
$$

The label gives $h$ addresses of $h-1$ digits each in base $D$. Identify the $m$
addresses with the data variables. For a tuple of distinct addresses take its
unordered $h$-set. Redirect a tuple with repetitions to the first $h$ distinct
addresses in a fixed order. Call this map $\pi$. It is onto, and a preimage of
any given set is easy to write by listing its members in order.

Use the paired games on the raw label. Calculate the possible redirection by
ordinary Boolean gates, with a fresh output for each bit to be used. For a gate
of fan-in at most two, forbid each assignment of its inputs and output that
violates the truth table. Given its inputs, unit propagation obtains the correct
output. For each digit position build a binary tree of prefix indicators. Begin
with a true root, and form each child by conjoining its parent with the next bit
or its negation. This uses $O(D)$ variables per position, and after propagation
exactly the correct leaf in each tree is true.

Write $U_{i,j,v}$ for the indicator of value $v$ at digit $j$ of address $i$.
For each address slot $i$ and each possible $v=(v_1,\ldots,v_{h-1})$ include

$$
          \neg U_{i,1,v_1}\lor\cdots\lor
          \neg U_{i,h-1,v_{h-1}}\lor x_v .
$$

These have width $h$. No new variable is needed per clause. The fixed core $A$
consists of everything so far, independent of $S$. Add the negative clauses of
(1). Use fixed slot and clause orders throughout. By §3.3 the total number of
variables is

$$
       n=m+O(m^{b+\eta}+D).
$$

In particular $n=m+o(m)$, since $b+\eta<1$ and $h\ge3$.

Let $T_*=\pi(H(u(x)))$. When $T_*\in S$, derive the correct label units by §3.1.
Propagate through the gates and derive the $h$ data units for $T_*$. Resolve
them against its negative clause. This is a SHORT proof. When $T_*\notin S$, fix
the true label, evaluate all gates and set exactly the data variables in $T_*$
true. Every added negative clause has a false variable, since no other $h$-set
is contained in $T_*$. All clauses outside the games are satisfied. Lemma 5
gives LONG.

**Finishing the proof.** Suppose the conclusion fails. Use the same sufficiently
large power $C$ for both functions of §2. For every sufficiently large $s$ and
every request for either function there must now be two different tables $S,S'$
with the same message. Otherwise an injective family would give the conclusion
at its own size $n$, and those sizes tend to infinity with $s$.

Use the two tables themselves as a certificate. The verifier writes the two
formulas, runs the encoder, checks equality and takes any $T$ in the symmetric
difference. Return a preimage of $T$ under $\pi$. If this were the correct
label, one formula would be SHORT and the other LONG. No single answer for their
common message could be correct. Thus the label is wrong.

All computations of this verifier take polynomial time in $s$, including writing
the two whole tables. It never has to compute $T_*$ or to test membership in
$B$. Lemma 4 gives $\mathrm{EXP}=\mathrm{NP}$, contrary to the hypothesis. This
proves Theorem 1. $\square$

## 5. Finding a collision

Take as search input a bit naming one of the two fixed functions of §2, a string
$x$ and the affine map $H$ with the dimensions in §4. The fixed generator uses
precisely those games, data variables and address clauses. Its output can
include the list of all possible data clauses. Both $A$ and every $F_S$ are
constructible without knowing the correct address.

Fix any correct deterministic compressor $f$. Suppose a deterministic
polynomial-time procedure always finds distinct $S,S'$ with $f(F_S)=f(F_{S'})$
on every sufficiently large search input. The symmetric difference argument now
supplies a deterministic procedure for wrong labels, contradicting the last part
of Lemma 4. This proves Theorem 3. $\square$

This distinction is particularly useful if a proposed compression bound forces a
collision by counting. Even then there cannot be a uniform efficient algorithm
exhibiting one on all these requests. We make no hardness claim about the
promise problem in which requests without a collision are left out. For example,
the identity encoder has no collision to find.

## 6. Randomized encoders

Use a polynomial-time randomized encoder with a polynomial clock even on its
worst tape. The receiver still tests membership in an arbitrary set $B$, which
may depend on $n$. Say the gap is at least $c=c(n)\in[0,1]$ if the acceptance
probability on every SHORT input exceeds that on every LONG input of the same
size by at least $c$. Take $c$ rational and polynomial-time computable in $n$.

**Theorem 6.** Assume $\mathrm{EXP}\ne\mathrm{AM}$. There is a constant
$\gamma>0$ depending only on $h,a,b$ such that the following holds for any such
encoder and any fixed $d_0>0$. At arbitrarily large sizes $n$ there is a family
of $2^P$ different formulas with a common unsatisfiable core and

$$
                     P\ge(1-O(n^{-2\gamma}))M_h(n).
$$

Exactly half are SHORT and half LONG. On each side separately, for all but an
$n^{-d_0}$ fraction of its members, the probability on that **fixed formula** of
sending at least $(1-O(n^{-2\gamma}))M_h(n)$ bits is at least
$c-O(n^{-\gamma})$.

**Corollary 7.** With constant rational error bounds $\epsilon_0$ on LONG and
$\epsilon_1$ on SHORT, put $c=1-\epsilon_0-\epsilon_1>0$. Under the same
assumption the sharp leading terms for eventual guarantees are

| Quantity                | Number of bits |
| ----------------------- | -------------: |
| Longest message         |       $M_h(n)$ |
| Maximum expected length |      $cM_h(n)$ |

One may take each maximum over just one specified side. The lower bounds follow
from the positive probability of the long message and multiplication by its
length. The upper bounds require no complexity assumption. Use the code of §1.3,
except with probability $\epsilon_0$ send a tagged answer SHORT and with
probability $\epsilon_1$ a tagged answer LONG. Charge the tags and round both
exception probabilities down to multiples of $2^{-\lceil3\log n\rceil}$. This
enforces the worst-tape bound and changes neither leading term.

### 6.1 Why a different table is needed

The deterministic construction asks for a single bit. If a sender drops a random
fraction of that table, there is a corresponding chance that the requested bit
survives. Random errors make this a real saving for a single-bit test.

We use the
[block tests for randomized SAT and CLIQUE compression](../clique/randomized_compression.md#5-sampling-around-one-center).
A test combines many bits of a table. We need to make each test balanced. We
also need the **true** test value to give either a short proof or a restriction
to disjoint hard formulas. Existence of a satisfying assignment for a circuit
that guesses the bits would not by itself give the needed short proof.

### 6.2 Parameters and block tests

For request size $s$ fix

$$
k=2^{8\lceil\log s\rceil},\qquad \delta=k^{-1/8},\qquad \rho=k^{-1/4},\qquad
n=k^C .
$$

We will choose the large fixed integer $C$ last. Use the scale $m=n$ in §3.3 for
the boards. Choose a rational $\beta$ with $\max\{1/2,b\}<\beta<1$. We reserve
$\lceil n^\beta\rceil$ variables for the games and the decoding circuits.

Here are the precise properties we use from
[§§5–7 of the randomized compression paper](../clique/randomized_compression.md#52-the-sampled-tuples).
We describe the changes to its parameters. Let $d=D\log k$ for a sufficiently
large constant multiple $D$ of 32 depending only on $h$. Use outer and inner
addresses of $d$ bits each, with

$$
v=\left\lfloor\frac{n-\lceil n^\beta\rceil}{2^{2d}}\right\rfloor
$$

copies per address pair. Use one data variable for each of the $2^{2d}v$
vertices. Call an $h$-set _available_ if it passes the two distance tests of
[§6 there](../clique/randomized_compression.md#6-encoding-and-reading-the-blocks).
Available sets are partitioned into $J$ blocks of $R=2^{d/32}$ rows. A row is
one $h$-set. In each block a word of $p_0=\lfloor\log\binom{R}{R/2}\rfloor$ bits
gives a subset of exactly half the rows by its lexicographic rank. These rows
are called present. The independent words form a data string $v'$ of length
$P=Jp_0$.

- The unavailable fraction is $O_h(k^{-8})$, and the loss for ranking in each
  block is $O(\log R/R)$ in relative terms. By increasing $D$ first and $C$
  last, the latter and the lost fraction of vertices are $O(k^{-3})$. In fact
  the number of vertices lost is at most $\lceil n^\beta\rceil+2^{2d}$. Thus
  $P\ge(1-O(k^{-3}))M_h(n)$.
- A label of $r=O(\log s)$ bits specifies a sample of $k$ blocks and a parity of
  their $kp_0$ bits. For a valid sample these blocks are distinct. Among the
  vertices of their present rows, **every available $h$-set is present**, by
  [Lemma 8 there](../clique/randomized_compression.md#62-reading-several-blocks).
  This also holds for a single block by the same crossed-row argument.
- Let $g_i(v')$ be the test for label $i$ and let $u_i(v')=2g_i(v')-1$. For any
  two data strings differing in more than $\rho J$ blocks,

  $$
       2^{-r}\sum_i u_i(v')u_i(v'')\le\delta^2.                \qquad(2)
  $$

  This is
  [equation (9) there](../clique/randomized_compression.md#63-a-label-and-its-test).
  The parameter called $a$ in that equation is our $\delta$. The change in
  reserved space affects only the number of copies per bin. The sampling
  estimates hold for every positive number of copies with $O(\log s)$ bits.
- The sample and parity coefficients can be computed in circuits of size
  polynomial in $s,2^d,\log n$ given the label. The coefficients of the finite
  fields may be chosen by the generator in polynomial time in $n$ and hardwired
  as in
  [§7 there](../clique/randomized_compression.md#7-making-a-single-instance). In
  particular the circuit need not scan $v$ copies.

On an invalid sample, or if all parity coefficients vanish, replace the test by
the first bit of the first block in a fixed ordering. Use that block in all $k$
slots with only its first bit in slot 1 given a nonzero coefficient. The
original test was constant in both cases. Its contribution to each pair product
was $+1$, so (2) still holds. The single-block observation gives the required
property of the selected vertices. Every new test is a nonzero linear function
on the $P$ independent bits. This proves exact balance for **each** label.

## 7. Making the parity determine proof length

Use the paired games of §3 on all bits of the label $H(u(x))$. For every
available row $T$ that is **absent** put in $\bigvee_{j\in T}\neg x_j$. These
negative clauses are the only part depending on the data string. Distinct data
strings give different sets of clauses.

### 7.1 Learning the contents of a block

For each of the $k$ block slots create $R$ variables $U_j$, one per row in the
block the label will select. They are intended to say that the rows are present.
The generator knows the circuit for listing their addresses from the label. It
need not know the label or evaluate a data-dependent lookup while writing the
core.

For each row require that $U_j$ implies all $h$ data variables at its computed
addresses. To do this economically, split each address into two binary halves of
nearly equal length. Use comparison gates to produce indicator vectors $A,B$ for
the two halves. Put $V_p=U_j\land A_p$ by a gate for each possible high half
$p$. For every data variable with halves $p,q$ include

$$
                   \neg V_p\lor\neg B_q\lor x_{p,q}.
$$

Use a separate set of these gates for each vertex position of each row. The
clause list can be large. The number of **extra variables** is
$O(\sqrt n\log n)$ per position.

Once the correct label is derived, an absent row gives a derivation of
$\neg U_j$. The two true indicators at each of its addresses give
$\neg U_j\lor x_{p,q}$ by the gate clauses and resolution. Resolve these against
the negative clause of the absent row. Width is at most $h+1$ throughout.

For every row $j$ add a circuit on the negative literals of all **other** $U$
variables in its block slot. If at least $R/2$ of those literals are true,
require $U_j$. Use a monotone threshold circuit. For instance take the
recurrence for at least $t$ true inputs among the first $i$,

$$
       B_{i,t}=B_{i-1,t}\lor (B_{i-1,t-1}\land\neg U_i)
$$

on the list omitting $j$, with the usual constant boundaries. Include the
forward implications for AND and OR, so true inputs suffice to propagate a true
result even with other inputs unknown. The implication from the threshold output
to $U_j$ is binary.

We have already derived a negative unit for every absent row. There are exactly
$R/2$ such rows in this slot. Every present row therefore gets a positive unit.
Evaluate the rank of this subset, recovering all $p_0$ bits, and compute the
selected parity of the words in the $k$ slots by gates. Require that parity to
be **zero**.

### 7.2 Both sides of the promise

If the true parity is one, the derivations just given lead to a conflict. Except
for the label games this costs polynomially many constant-width lines. If the
true parity is zero, set the correct label and evaluate all address circuits.
Set each $U_j$ to actual membership. The threshold implications hold, since for
an absent row there are just $R/2-1$ other absent rows. Set exactly the vertices
of the selected present rows true. All clauses outside the games are satisfied
by the available-set property of §6.2. Thus Lemma 5 applies.

The $kRh$ vertex positions and the gate work apart from the address indicators
cost a polynomial in $s,2^d,\log n$. This includes ranks, thresholds and the
test for zero coefficients. Together with the indicators their cost is at most
$\sqrt n$ times such a polynomial. The games cost $O(n^b s^e\log s)$ variables.
Since $\beta$ strictly exceeds $1/2$ and $b$, we can choose $C$ so large that
the total extra cost is $o(n^\beta)$ and the short proof bounds of §3.3 hold.
The label length in §6.2 is computable from $s$ alone and remains $O(\log s)$
after this choice. Leave all spare variables unused.

We have obtained, for each request, a family $I_{v'}$ whose answer is exactly
$g_i(v')$ for the one hidden label $i=H(u(x))$. The functions in §2 have fixed
algorithms. The exponent $C$ depends only on the problem parameters and these
two fixed algorithms, and is independent of the encoder.

## 8. From average length to most fixed formulas

### 8.1 A public certificate for an uninformative message

For one request allow the prover to specify a polynomial-size circuit sampling
the data string $v'$ from fair bits. Compress $I_{v'}$ with independent fresh
coins. Pad all tapes to fixed polynomial bounds. There are $N_0$ equally likely
pairs of tapes. Write $w$ for the message and $S_z$ for the set of tape pairs
with $w=z$. For label $i$ put

$$
       D_i=\sum_z\left|\sum_{\omega\in S_z}u_i(v'(\omega))\right|
                  +\left|\sum_{\omega}u_i(v'(\omega))\right|.
$$

The second term allows the prover to choose a biased sampler without endangering
soundness.

We use
[Lemmas 4–6 of the randomized compression paper](../clique/randomized_compression.md#3-certifying-ambiguity)
in the following form.

1. The true label has $D_i\ge cN_0$ for **every** sampler. Indeed let $p$ be
   minimum SHORT acceptance and $q$ maximum LONG acceptance. With $b(w)$ equal
   to 1 for acceptance and $-1$ for rejection, the conditional expectation of
   $u_i(b(w)-(p+q-1))$ on each data string is at least $p-q$. Summing and using
   $|p+q-1|\le1$ gives the bound.
2. There is a
   [public-coin test](../clique/randomized_compression.md#31-counting-without-a-decoder)
   with exponentially small error accepting some certificate when
   $D_i<(c-\delta)N_0$ and none when $D_i\ge cN_0$. It uses lower bounds on the
   counts of opposite signs producing the same message. All membership checks
   use just the sampler, the generator, the encoder and the candidate label. The
   test never runs the decoder.
3. Suppose each tape pair has at most $B_0$ near pairs, where the corresponding
   strings differ on at most $\rho J$ blocks. If $2^\ell B_0\le 2\delta^2 N_0$
   and all labels have $D_i\ge(c-\delta)N_0$, then

   $$
                   \Pr[|w|\ge\ell]\ge c-4\delta.              \qquad(3)
   $$

   This is the
   [finite message inequality](../clique/randomized_compression.md#4-a-finite-length-bound)
   with the correlation bound (2). If $c\le4\delta$ the conclusion is automatic.

### 8.2 One request for all samplers

Set

$$
           \Delta=\lceil\rho P\rceil,\qquad
           \ell=P-5\Delta,\qquad \gamma=1/(8C).
$$

Each data string has at most $2^J2^{\rho P}\le2^{2\Delta}$ near strings. Indeed
we can name the changed blocks and all their bits, and $J=P/p_0\le\rho P$
eventually. Restrict attention for the moment to samplers giving each string
probability at most $2^{-P+2\Delta}$. Then $B_0=N_0 2^{-P+4\Delta}$ is an upper
bound and $2^\ell B_0\le2^{-\Delta}N_0\le2\delta^2N_0$ eventually.

Fix any polynomial bound on the sampler description and tape lengths. There are
arbitrarily large requests for the two functions taken together such that (3)
holds for **every** sampler within these bounds meeting the point probability
condition.

Otherwise every sufficiently large request has a violating sampler. By part 3
some label then has $D_i<(c-\delta)N_0$. Supply the sampler, label and
certificate of part 2 to a public-coin verifier. For the true label part 1
applies even to samplers violating the probability condition. Amplify over all
permitted descriptions and labels, a union bound costing only polynomially many
repetitions, to obtain both wrong-label requirements of §2. There is no need to
verify the point probabilities. Lemma 4 would give $\mathrm{EXP}=\mathrm{AM}$.

### 8.3 Testing the encoder on fixed data

For fixed $v'$ write

$$
          r(v')=\Pr[\,|\text{message on }I_{v'}|\ge\ell\,],
$$

over the encoding coins alone. Take an integer $d_1>d_0+1$. Suppose more than a
fraction $n^{-d_1}$ of strings have $r(v')<c-8\delta$. Draw
$T=\lceil n^{d_1+2}\rceil$ uniform independent candidates. With probability at
least $1-\delta/2$ some such candidate occurs, since the miss probability is at
most $\exp(-n^2)$.

Using independent trial runs, estimate every candidate's $r$ to within $\delta$
simultaneously, with failure at most $\delta/2$. For instance use
$\lceil\delta^{-2}\log(4T/\delta)\rceil$ runs each and the bounded independent
trials inequality. Choose a minimum estimate with deterministic ties. With
probability at least $1-\delta$ this selects a string with $r(v')<c-6\delta$.
Even including failures the mean is then below $c-4\delta$.

Choose the polynomial sampler bound of §8.2 large enough for this procedure. Its
point probabilities are at most $T2^{-P}\le2^{-P+2\Delta}$ since the selected
string must appear among the candidates. With fresh final coins this contradicts
(3) on the requests obtained there. This is the
[selection argument of §8.1 in the earlier paper](../clique/randomized_compression.md#81-from-a-random-input-to-most-fixed-inputs).

Consequently on these requests the exceptional fraction on either side is at
most $2n^{-d_1}\le n^{-d_0}$ by exact balance. Now $\delta=n^{-\gamma}$,
$\rho=n^{-2\gamma}$ and $\ell\ge(1-O(\rho))M_h(n)$. This proves Theorem 6.
$\square$

### 8.4 What if the separation is unprovable?

Let $T^+$ denote PA with every true universal arithmetic sentence as in
[§5 of the independence paper](independent_proof_search.md#5-even-after-adding-all-true-universal-statements).

**Corollary 8.** If $T^+$ cannot prove $\mathrm P\ne\mathrm{NP}$, then the lower
bounds of both Theorem 1 and Theorem 6 hold.

**Proof.** If $\mathrm{EXP}=\mathrm{NP}$, the fixed EXP-complete language of
§2.2 has a particular polynomial-time NP verifier with a particular polynomial
witness bound. Correctness of that verifier on all inputs is a true universal
statement. At one input we can exhaust the witnesses and compare with the
bounded deterministic computation.

The same observation works if $\mathrm{EXP}=\mathrm{AM}$. Fix a verifier, time
and message bounds and the usual constant completeness and soundness parameters.
At one input count by exhaustive search the random tapes admitting an accepting
reply. Checking the required inequality against the true answer is again
primitive recursive.

In either case $T^+$ therefore proves that this language belongs to the
polynomial hierarchy. For AM use the finite covering argument for its inclusion
in the second level, cited in §2.4. The polynomial reductions to the fixed
language, the collapse of the hierarchy under $\mathrm P=\mathrm{NP}$ and
deterministic time diagonalization all use ordinary arithmetic. Thus $T^+$ would
prove $\mathrm P\ne\mathrm{NP}$. This contradicts the hypothesis. $\square$

This argument requires no formalization of the compression theorems inside
$T^+$. It uses the universal statement about a verifier for one bounded
computation problem. We have no proof of the hypothesis, and unprovability in PA
alone would not justify adding that statement.

## 9. Checks and limits

The [Lean project](../knowing/lean/README.md#one-question-about-proof-length)
checks the following arguments.

- [BatchErrors](../knowing/lean/Knowing/BatchErrors.lean) bounds the number of
  majority mistakes.
  [AdviceFromLists](../knowing/lean/Knowing/AdviceFromLists.lean) supplies a
  vote against any integer weights.
  [ExactVotes](../knowing/lean/Knowing/ExactVotes.lean) proves that $4(D+1)$
  votes suffice. [VerifiedTable](../knowing/lean/Knowing/VerifiedTable.lean)
  proves the equivalence with the local consistency test. It assumes a true
  table satisfying a rule depending only on earlier entries and at least one
  choice of the list routine that works on every batch.
- [RestrictedProof](../knowing/lean/Knowing/RestrictedProof.lean) projects a
  proof to one component after restriction.
  [HardPieces](../knowing/lean/Knowing/HardPieces.lean) gives the joint gap
  given the projection and the game hypotheses. The
  [wrong-label theorem](../knowing/lean/Knowing/HiddenSlot.lean) uses a family
  with the stated short proofs and hard restrictions. It imposes no algorithm on
  the recipient.

The [executable checks](../knowing/experiments/check_proof_codes.py) test both
polarities of the games and verify the restored clauses at the active start.
They cover 64 single-entry cases and 256 parity cases. On the 160 hits the
checker replays resolution refutations. On misses it checks satisfaction of the
clauses outside the remaining games. Both sides use small examples. The
asymptotic lower bound is not inferred from these computations.

The reductions, complexity class arguments, polynomial size estimates and
assembly of the randomized code are paper proofs. The result concerns arbitrary
polynomial-time senders. It does not exclude an algorithm that finds a proof in
time polynomial in the input and shortest proof length, which can itself be
exponential here. Neither $\mathrm{NP}\ne\mathrm{EXP}$ nor
$\mathrm{AM}\ne\mathrm{EXP}$ is established by this argument.
