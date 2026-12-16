# Linear Advice from Membership Comparability

_Written by GPT-6 under the direction of Max Kanat-Alexander._

_December 16, 2026_

## Abstract

Suppose an algorithm takes $k$ strings and rules out one of the $2^k$ possible
vectors of membership bits. For every fixed $k$ we show how to verify either
answer on an individual $n$-bit string with $O_k(n+1)$ advice bits, $O_k(n+1)$
witness bits and $O_k(1)$ calls to the algorithm. The same advice works for
every string of length $n$ and both proposed answers. In particular,

$$
 k\text{-}\mathrm{mc}\ \subseteq\
 \mathrm{NP}/O_k(n)\ \cap\ \mathrm{coNP}/O_k(n).
$$

The proof works when an exclusion itself needs a witness. A small set of labeled
examples either reduces the number of questions needed for the next exclusion,
or a short list of sets of examples gives a reliable majority on every input. To
prove the majority claim we use a counting argument that recovers a missing
pattern by changing one row of a binary matrix.

The advice uses $(n+1)2^{O(k)}$ bits. The witness length and verification time
are bounded by $2^{O(k^3)}$ times the corresponding costs of naming strings and
checking exclusions. A counting lower bound requires at least $(k-1)n-O_k(1)$
advice bits in the worst case. The finite construction and the local certificate
rules are [formalized in Lean](../knowing/lean/Knowing/AdviceProgram.lean).

## 1. A little information about every group

Consider a list of names. Some names are in a particular set. Each time we point
to three distinct names, someone tells us one answer that would be wrong. For
example, ruling out $101$ says that if the first and third names belong, the
second does too. A different triple might give us $000$, telling us that at
least one belongs. We are promised that the statements are sound.

One solution is to store the entire list of correct answers. We ask how few
labeled names we can store if someone else can supply a short proof for the
particular name we ask about. Both a yes and a no must be provable when true,
and neither can be provable when false.

**Definition 1.** A language $A$ is $k$-membership comparable, written
$A\in k\text{-}\mathrm{mc}$, if a deterministic polynomial-time procedure
returns, on every ordered $k$-tuple $(x_1,\ldots,x_k)$, a vector different from
$(A(x_1),\ldots,A(x_k))$. Here $A(x)$ denotes the membership bit. Repetitions
and different input lengths are allowed. The upper bound only uses tuples of
distinct strings of the same length, ordered lexicographically.

**Theorem 1.** Fix $k\ge 1$. If $A$ has such a comparator of running time $T(n)$
on $n$-bit strings, there are one deterministic verifier $V$ and advice strings
$a_n$ such that, simultaneously for all $x\in\{0,1\}^n$ and $b\in\{0,1\}$,

$$
       A(x)=b\quad\Longleftrightarrow\quad
       \exists w,\ V(x,b,a_n,w)=1.
$$

The lengths of $a_n$ and $w$ are $O_k(n+1)$. The verifier uses $O_k(1)$
comparator calls and takes time $O_k(T(n)+n+1)$ on a multitape machine. Only the
designated advice has to give correct answers. The verifier checks format and
length bounds on every input. No algorithm for finding $a_n$ is assumed.

For $k=1$, flipping the answer solves the problem directly. Even for $k=2$ we
cannot generally drop the witness and get deterministic polynomial time with
linear advice by the argument here.

### 1.1 What changes from earlier bounds?

- [Hemaspaandra, Nasipak and Parkins](https://www.jucs.org/jucs_4_8/a_note_on_linear/Hemaspaandra_L_A.pdf)
  obtained linear advice and linear nondeterminism for P-selective sets. A
  selector chooses one of two inputs and must choose a member if it can.
- [Nickelsen](https://link.springer.com/chapter/10.1007/BFb0029987) gave a
  linear-advice deterministic decision procedure in exponential time for
  constant-arity comparability, also called polynomial-time verbosity.
- [Amir, Beigel and Gasarch, Theorem 4.4](https://www.cs.umd.edu/~gasarch/papers/nonuniform.pdf#page=28)
  used a relation of sound exclusions for possibly growing arity.
  [Ben Daniel, Appendix A](https://arxiv.org/pdf/2609.34952#page=47) gives a
  version using only positive relation checks, with common advice for both
  answers. Its construction uses $O((n+1)^2 k^2)$ advice bits in addition to the
  advice for checking the relation.
- [Ben Daniel, Theorem 3.1](https://arxiv.org/pdf/2609.31053#page=6) proved the
  binary comparator case with $3n+5$ advice bits, $5n+12$ witness bits and at
  most six calls. His proof uses short paths of implications between individual
  literals. A ternary exclusion such as $101$ can require two premises before it
  implies one literal.

Theorem 1 extends the **linear** advice and witness bounds to every fixed arity.
The binary bounds just cited have much better constants. For large growing arity
the polynomial bounds of Amir, Beigel and Gasarch are useful well beyond the
range of our verification time.

### 1.2 Relation to SAT

Here $A$ is arbitrary. We cannot manufacture inputs to $A$ asking whether other
inputs have a particular property. For SAT that ability changes the conclusion.
The [companion paper](one_wrong_answer_sheet.md) proves that even
logarithmic-arity comparability of SAT would give deterministic polynomial-time
search without advice. The present theorem neither constructs a SAT comparator
nor removes the advice for arbitrary languages.

## 2. A finite form

Let $X$ be any finite set and $c:X\to\{0,1\}$ the true labeling. A word on
$U\subseteq X$ is a function $U\to\{0,1\}$. An **exclusion** $(U,b)$ asserts
$c|_U\ne b$. We start with a relation $R$ of sound exclusions on $k$-element
sets, with at least one exclusion on each. The comparator in Theorem 1 supplies
one such relation. There can be many exclusions on the same set.

A word on $Y$ is **legal** if it avoids all exclusions in $R$ whose domains lie
in $Y$. Write $\mathcal A_R(Y)$ for these words. A restriction of a legal word
is legal and $c|_Y$ is legal. A legal word need not extend to a legal word on a
larger set. This last distinction drives the proof.

**Theorem 2.** There is a list of at most $2^{O(k)}$ labeled positions, with
$2^{O(k)}$ bits of additional information, from which both values of a proposed
bit can be checked with the correctness guarantee of Theorem 1. Each certificate
uses at most $2^{O(k^3)}$ further position names, bits of auxiliary data and
positive checks of membership in $R$. There is no dependence on $|X|$ in these
counts.

The proof uses no order on $X$. On strings, a name has length $n$, and we can
sort any fixed number of them in linear time. In particular if the base
exclusions have witnesses, the verifier can include one such witness for each
required check. It never has to prove that a particular pair is absent from $R$.

### 2.1 Counting legal words

If $R$ excludes a word on every $h$-element set then

$$
 |\mathcal A_R(Y)|\le
       \sum_{i=0}^{h-1}\binom{|Y|}{i}\le (|Y|+1)^h.                 \tag{1}
$$

Indeed, a family shatters a set if its restrictions realize every word on that
set. No $h$-element set is shattered. Apply the Sauer–Shelah lemma in the form
that the number of words is at most the number of shattered sets. For the last
bound encode a small subset by its ordered elements followed by padding. We use
the
[shattering inequality in mathlib](https://leanprover-community.github.io/mathlib4_docs/Mathlib/Combinatorics/SetFamily/Shatter.html).

Define $r_s=\lceil(4/3)^s\rceil$. At a stage of arity $h$ we maintain

$$
             |\mathcal A_R(Y)|<r_h\qquad (|Y|=h).                  \tag{2}
$$

We can start at $h=12k$. On each such $Y$ exclude every word violating one
original rule. By (1) there are at most $11^k(12/11)^{12k}$ surviving words. To
see this, weight a subset $S$ by $11^{12k-|S|}$. The total weight is $12^{12k}$,
and sets of size less than $k$ each have weight at least $11^{12k-k}$. The
strict inequality needed in (2) is

$$
                  11\cdot12^{12}\cdot 3^{12}<4^{12}\cdot11^{12}.
$$

There is no need for $X$ to contain $12k$ positions. If $|X|<12k$ one may simply
advise every position and label. The finite proof also works with a vacuous
condition at the large arities.

## 3. The choice at one stage

Suppose (2) holds at $h=s+1$ and put $r=r_s$. There are at most $4r/3$ legal
words on any $h$ positions. We give the parameters explicitly so the dependence
on $k$ can be checked. Set

$$
\begin{aligned}
 L&=32^{h+1}, & m&=2L\,2^h, & K&=2Lm,\\
 q&=16(h+1)^2, & a&=8Krq, & B&=ah .
\end{aligned}                                                     \tag{3}
$$

The two outcomes are as follows.

1. **Reduce the arity.** Advise the true labels on at most $B$ positions. Using
   them we can certify a new family of exclusions satisfying (2) at arity $s$.
2. **Finish by voting.** Advise at most $m$ sets of $s$ positions and the true
   labels there. For every $x$, strictly more than half of these sets allow a
   certificate for $c(x)$ and no certificate for $1-c(x)$.

At $h=1$ the first outcome would leave fewer than $r_0=1$ legal words on the
empty set, contradicting the existence of the truth. Thus the process
terminates.

### 3.1 Exclusions using examples

Fix $S\subseteq X$ with $|S|\le B$. Exclude an $s$-word $b$ on $U$ if there is a
set $D$ of at most $2B$ positions for which **no** legal word on $U\cup S\cup D$
has both restrictions

$$
                 z|_U=b,\qquad z|_S=c|_S.                         \tag{4}
$$

The new exclusion is sound, since the true labeling extends to every such set.
Section 6 explains how to verify the nonexistence in (4) using positive evidence
alone.

If one $S$ makes the number of survivors less than $r$ on every $U$, we have the
first outcome. Assume henceforth that none does. Then for **every** such $S$
there are $s$ positions $U$ and $r$ distinct words $b_1,\ldots,b_r$ there such
that **for each** $i$ and **every** $D$ of size at most $2B$, the extension in
(4) exists with $b=b_i$. Call the data $(U,b_1,\ldots,b_r)$ a panel. It may
depend on $S$. The extensions may depend on both $i$ and $D$.

### 3.2 What a panel can tell us

Say word $b_i$ is forced to disagree at $x$ if no legal word on $U\cup\{x\}$
both extends $b_i$ and agrees with $c(x)$. Call a panel **bad at $x$** if at
least $r/4$ of its words are forced to disagree there.

When $x\in U$, the vote uses the advised bit. Otherwise the vote for a proposed
answer $v$ requires evidence that

$$
 \#\{z\in\mathcal A_R(U\cup\{x\}):z(x)=1-v\}\ \le\ 2r/3.           \tag{5}
$$

On a panel that is good at $x$, more than $3r/4$ distinct legal words have the
true bit. At most $4r/3-3r/4=7r/12$ have the other bit. Hence (5) holds exactly
for the true answer. This test needs the sites $U$ and their labels. The panel's
$r$ words play no part in the advice.

It remains to choose at most $m$ panels that are good in strict majority for
every $x$. We first obtain a distribution on panels and then a small list.

## 4. Finding a distribution on panels

A test is a set $W$ of at most $h$ positions. A panel **fails** the test if
there exist one of its words $b_i$ and a set $D$ of at most $h$ additional
positions such that no legal coloring of $U\cup W\cup D$ extends $b_i$ while
agreeing with $c$ on $W$. Passing the test guarantees an extension for every
word and every such extra set.

**Lemma 3.** If reduction of the arity in §3.1 fails, there is a finite multiset
of panels such that for each test $W$ the fraction failing $W$ is less than
$1/K$.

### 4.1 Against any distribution on tests

Take an arbitrary finite nonempty multiset of tests, sampled uniformly with
replacement. We claim some panel has failure probability at most $1/(4K)$.
Suppose every panel does worse.

Draw two independent lists of $a$ tests each. Let $S$ be the union of the first
list, with $|S|\le ah=B$. Choose one panel given by §3.1 for this $S$, using
only the first list. Conditional on that choice, the expected number of failures
on the second list is greater than $a/(4K)$. The probability of at least
$rq=a/(8K)$ failures is therefore at least $1/(8K)$. Indeed, the count is
bounded by $a$ on this event and by $a/(8K)$ on its complement.

On this event choose one offending word and an extra set for every failure. At
least $q$ failures use the same word $b_i$. Combine all second-list tests and
the extra sets chosen for these failures into one set of size at most $2ah=2B$.
The property of the panel gives a **single** legal coloring extending $b_i$
there and agreeing with $c$ on $S$, with the panel sites included. On each of
the $q$ tests it must disagree with $c$ somewhere. Otherwise restricting this
coloring gives the extension that the failure forbids.

Restrict the coloring to the union $Y$ of the two lists of tests. The following
event has probability at least $1/(8K)$.

> Some legal coloring of $Y$ agrees on the entire first list and disagrees
> somewhere on each of at least $q$ tests of the second list.

Independently swap the two tests at every paired position with probability
$1/2$. This preserves the distribution and leaves $Y$ fixed. For a fixed
coloring to witness the event, at least $q$ pairs must have a test with a
disagreement. In each such pair that test must go second. A pair with two
disagreeing tests makes success impossible. Thus the conditional probability for
a fixed coloring is at most $2^{-q}$. The panel and extra sets are gone from
this count. By (1) there are at most $(2B+1)^h$ possible colorings.

The resulting upper bound contradicts the lower bound, since

$$
                   8K(2B+1)^h < 2^q.                             \tag{6}
$$

For the arithmetic, $8K=2^{11h+15}$, $r\le 2^h$, and $q\le 2^{4+2h}$. Hence
$B\le 2^{15h+19}$ and $2B+1\le2^{15h+21}$. The exponent on the left is at most
$15h^2+32h+15$, strictly below $16(h+1)^2$.

### 4.2 One distribution for every test

For completeness, here is the finite game argument with integer weights. Start
every test at weight one. At each step choose a panel failing at most $1/(4K)$
of the total weight, as just proved by taking repeated copies. Double the weight
of each failed test. The total weight grows at each step by a factor at most
$1+1/(4K)$.

Let $d$ be any positive integer with the number of tests less than $2^d$. Run
$2Kd$ steps. Since $(1+1/(4K))^{2K}\le 2$, the total weight is less than
$2^{2d}$. No test has failed on $2d$ panels in the list. This proves Lemma 3.
The multiset can be very large. The next step is what makes the advice
independent of its size.

## 5. Getting a small simultaneous majority

**Lemma 4.** Under the conclusion of Lemma 3, some nonempty list of at most $m$
panels has fewer than half bad at every position.

Suppose otherwise. Draw $m$ panels independently from the multiset, with
replacement. Index them by rows $j\in\{1,\ldots,m\}$. For each mask
$u\in\{0,1\}^m$ select a position $x(u)$ where at least half the rows with
$u_j=1$ are bad. Such a position exists by applying the supposition to the
indicated sublist. Fix a rule that uses **only those rows**, with arbitrary
fixed choices for ties and for the empty mask. We can assume $X$ nonempty, since
otherwise the assertion is immediate.

### 5.1 A count of patterns

First fix all the sampled panels. In a mask $u$, mark the pair $(j,b)$ of a row
and one of its $r$ word indices if $u_j=1$ and that word is forced to disagree
at $x(u)$. There are at least $r|\{j:u_j=1\}|/8$ marks. For a uniform random
mask the mean fraction of marked pairs is at least $1/16$.

At least $1/32$ of the pairs have marking probability at least $1/32$. Otherwise
even assigning probability one to that fraction would leave the mean below
$1/16$. Draw $h$ independent masks as columns of a binary matrix $M$. The
expected number of pairs marked in **every** column is therefore at least

$$
                       mr/32^{h+1}=mr/L.                         \tag{7}
$$

For a proposed pattern of disagreements $P\subseteq\{1,\ldots,h\}$, a pair
$(j,b)$ is eligible if

- it is marked in each column in $P$, and
- row $j$ is zero in each column outside $P$.

Call the matrix complete if every $P$ has an eligible pair, allowing the pair to
depend on $P$. We show that a random matrix is complete with probability at
least $1/(2L)$.

**The row count.** Fix $P$. Consider all pairs of data consisting of a matrix
missing $P$ and a row-word pair $(j,b)$ marked in every column. Clear the
entries of row $j$ outside $P$. Record the resulting matrix and $b$.

![An all-one row becomes the only row with the requested pattern after two entries are cleared.](figures/erase_row.svg)

_Figure 1. For $P=\{1,3\}$, assume the same word in row 2 is marked in all four
columns on the left. The new row 2 is eligible on the right. A one elsewhere in
the matrix need not be a mark._

This map is injective. All columns in $P$ are unchanged, including their marks.
Outside $P$ only absence of a row is tested. Although changing a column can
change $x(u)$ and every mark in that column, those marks are irrelevant. Row $j$
is eligible now and no other row can be eligible. Thus $j$ is recoverable. Its
original entries were all ones, since its word was marked everywhere.

There are $2^{mh}$ matrices. The number of recorded outputs is at most $2^{mh}r$
for each fixed $P$. Summing over $2^h$ patterns, the contribution of incomplete
matrices to the expectation in (7) is at most $2^h r=mr/(2L)$. Since a complete
matrix contributes at most $mr$, its probability is at least $1/(2L)$.

### 5.2 A test that does not see its own row

Now let both the panels and the masks be random. The probability estimate for
completeness holds for each fixed panel draw. For each row $j$ form the test

$$
 W_j=\{x(u_i):1\le i\le h,\ (u_i)_j=0\},
$$

where $u_i$ is column $i$. Conditional on the masks and all the other panels,
$W_j$ is fixed. The choice of each of its positions ignored panel $j$. The
conditional probability that panel $j$ fails $W_j$ is therefore less than $1/K$.
By a union bound the probability that any such failure occurs is less than
$m/K=1/(2L)$.

Consequently some outcome has a complete matrix and no failed row test. There is
no need for these two events to be independent.

Take any pattern $P$ and an eligible pair $(j,b)$. Since $W_j$ passed, extend
word $b$ of panel $j$ while agreeing with $c$ throughout $W_j$. As the extra set
use **all** the positions $x(u_i)$, at most $h$ in number. In columns outside
$P$ this coloring agrees with $c$. In columns in $P$ the marks force
disagreement, because the coloring restricts to a legal word on the panel sites
and that position.

We can therefore realize every pattern of disagreements on the $h$ chosen
positions. The positions must be distinct, since we can prescribe opposite
disagreement bits on any two columns. Flipping bits relative to $c$ is a
bijection, so every word on those $h$ positions is legal. This contradicts (2)
and proves Lemma 4.

The two uses of sampling are related to the primal and dual sampling in
[Moran and Yehudayoff's compression theorem](https://arxiv.org/abs/1503.06960).
Here we have no procedure for obtaining a globally consistent hypothesis. The
local extensions, the omission of a row from its own test and the row count are
what allow verification with only the exclusions at hand.

## 6. Checking certificates and counting their cost

Here is the local operation used at every level of the verifier. On a named set
$Y$ ask for a table of exclusions. Each entry specifies $h$ distinct positions
of $Y$ and one forbidden word there. Reject duplicates. Check that every
$h$-element subset is represented at least once and require a certificate of
every entry. At the original arity $k$ simply compare the word to the comparator
output. For a relation of certified exclusions, use its verifier instead.

Compute the legal words on $Y$ for this supplied table. Start with the empty
word and insert the positions one by one. Try both extensions of each surviving
word and discard any that violate an entry whose positions have all been
inserted. At each prefix (1) bounds the list by $(|Y|+1)^h$, since the coverage
check applies to every prefix. This bound holds even when the proposed table is
wrong. One can check coverage and all format bounds before making any recursive
calls.

There are three uses of a table.

- **Initial step.** For a proposed exclusion on $12k$ sites, supply the table of
  original exclusions on those sites and check that the proposed word is absent
  from the computed list.
- **Reduction.** For an exclusion of $b$ on $U$ as in (4), give $D$ and a table
  from the preceding stage on $Y=U\cup S\cup D$. Check that the computed list
  contains no word with both specified restrictions.
- **Vote.** On $U\cup\{x\}$ give a table at the current stage and check (5)
  using its list. On an advised site use its label directly. Accept the proposed
  bit if strictly more than half the indicated rows vote for it.

In each case omitting exclusions can only **enlarge** the list. A certificate
cannot establish impossibility by hiding a possible extension. Nor can it lower
the count in (5) by withholding exclusions. Conversely every true exclusion
defined in the construction has a certificate. Use the appropriate extra set and
the table of all exclusions at the preceding stage on the named positions. The
same argument supplies evidence for an affirmative vote. Induction proves the
local verification rules exact. Lemma 4 and §3.2 now give completeness and
soundness for both answers.

For a concrete example of the direction of this monotonicity, suppose the table
on $x,y,z$ excludes $11$ on each pair and also $10$ on $y,z$. Advising $z=0$
rules out $y=1$ by this last exclusion. Removing it allows $010$ and defeats
that proof while still covering every pair. It cannot produce a new proof that
$y=0$ is impossible.

**Advice.** For each $h$ we can use a tag and fixed slots for $B$ labeled
positions in a reduction, or $m$ rows of $h-1$ labeled positions and a bit per
row indicating whether to use it. Slots have presence bits. By (3) and (6),
$m=2^{6h+6}$ and $B\le2^{15h+19}$. Summing through $12k$ gives $(n+1)2^{O(k)}$
bits. This format permits repeated rows and empty training sets.

**Witness and time.** Each named set has size $N\le 2^{O(k)}$ since $N\le h+3B$
for a reduction, $N\le h$ for a vote, and $N=12k$ initially. There are at most
$(N+1)^h 2^h=2^{O(k^2)}$ entries in a table. The prefix procedure takes
polynomial time in $N$, $2^h$ and $(N+1)^h$ using local indices. The verifier
can translate indices and check equality of position names by scanning pairs of
$n$-bit strings. Even using repeated scans of all local lists takes at most
$(n+1)2^{O(k^2)}$ time at one node, excluding its children.

Require one child certificate per entry. There are at most $12k+1$ levels and at
most $2^{O(k)}$ vote tables at the root. The total number of nodes is at most
$2^{O(k^3)}$. Parse certificates in depth first order with explicit size limits.
At a leaf the comparator runs on the named strings. This proves Theorem 2 and
gives time

$$
                 (T(n)+n+1)\,2^{O(k^3)}
$$

and witness length $(n+1)2^{O(k^3)}$ for Theorem 1. In particular the verifier
is polynomial time for every fixed $k$. If the base relation instead needs a
witness of length $w(n)$, the corresponding length bound is
$(w(n)+n+1)2^{O(k^3)}$. A common base advice string can be stored once.

**Corollary 5.** For $k(n)=O((\log(n+2))^{1/3})$ and a polynomial-time
comparator, the same proof gives polynomial-time verification with common advice
of length $(n+1)2^{O(k(n))}=n^{1+o(1)}$. Include $k(n)$ in the advice and check
an upper bound before allocating space.

**Corollary 6.** Every step relativizes. Given any oracle, a polynomial-time
comparator using that oracle gives the two linear bounds for constant arity with
a verifier using the same oracle. Also, assuming deterministic polynomial time
for the promise of zero or one satisfying assignment of a circuit, every
constant-arity membership-comparable language belongs to $\mathrm P/O(n)$. Apply
[Ben Daniel's advice-preserving isolation theorem](https://arxiv.org/pdf/2609.31053#page=15)
to the common verifier, padding both advice and witnesses to their fixed linear
bounds. This last implication uses the additional promise solver.

## 7. How much advice is necessary?

Let $d=k-1\ge1$ and

$$
                     M(n,d)=\sum_{i=0}^d\binom{2^n}{i}.
$$

For a fixed comparator on one length, (1) gives at most $M(n,d)$ possible truth
tables. This is exact. A comparator returning all ones on every $k$-element set
permits precisely the sets of at most $d$ members. Consequently a decoder that
works for every permitted truth table must have at least $M(n,d)$ possible
advice values. This holds even with unlimited computation and witnesses. A fixed
advice value specifies just one accepted set.

There is also an elementary matching upper bound on the number of advice values
if exponential decoding time is allowed. Run the prefix procedure of §6 over all
$2^n$ positions using the comparator on each $k$-subset. Advise the rank of the
true table in the resulting list. For fixed $k$ this takes $2^{O_k(n)}$ time. It
is the scale of
[Nickelsen's bound](https://link.springer.com/chapter/10.1007/BFb0029987).

A one-length count alone might let each language use a different decoder. We
give the diagonal step to obtain a single language, including comparisons
between different lengths.

**Theorem 7.** For each $k\ge2$ there is a recursive $k$-membership comparable
language $A$ such that no nondeterministic polynomial-time machine decides $A$
with advice of length at most $\lfloor\log_2 M(n,d)\rfloor-1$ for all
sufficiently large $n$. The same holds for its complement.

**Proof.** Enumerate all clocked nondeterministic polynomial-time machines
paired with a choice of side, repeating every pair infinitely often. At stage
$i$ of length $n_i$ take the indicated machine. For each advice string of length
at most $\lfloor\log_2 M(n_i,d)\rfloor-1$, compute its accepted subset of that
length by finite exhaustive simulation. If the side is the complement,
complement the computed subset. There are at most

$$
            2^{\lfloor\log_2 M(n_i,d)\rfloor}-1<M(n_i,d)
$$

such subsets. Choose the first set of at most $d$ members not among them. This
determines $A$ on the slice. Leave every other length empty except for
subsequent stages.

Use a fixed total deterministic computation for the stage, given $(i,n_i)$,
including enumeration of the designated machine and output of the chosen set.
Let $t_i$ be its actual number of steps. Start at $n_0=1$ and set
$n_{i+1}=n_i+1+t_i$. This defines a recursive language.

Given a comparison with maximum input length $n$, simulate the stages in order
as long as $n_i\le n$, allowing at most $n-n_i$ steps of the fixed computation
at stage $i$. A finished simulation supplies the chosen set and the next stage
length. If it fails to finish, the next stage length exceeds $n$, so at most one
slice below or at $n$ is unresolved. This whole simulation is polynomial time in
$n+1$.

If one queried string has known membership, flip that bit of the output and fill
the rest arbitrarily. If there is a repetition, assign the two copies different
bits. Otherwise all $k$ strings are distinct and on the unresolved slice. Return
all ones. At most $d$ of them belong. Thus the comparator works even on mixed
lengths. Each candidate machine fails at infinitely many stages for its
designated side. $\square$

For fixed $d$, $\log_2 M(n,d)=dn-\log_2(d!)+o(1)$. Thus linear growth in $n$ is
necessary. The coefficient gap between $k-1$ and our $2^{O(k)}$ upper bound
remains open here. The binary case already has stronger lower bounds on the
P-selective subclass, as discussed by
[Ben Daniel, §3.2](https://arxiv.org/pdf/2609.31053#page=8).

## 8. What has been checked?

The Lean development uses a finite type of positions. A set encodes the
positions whose bit is one. The theorem
[`common_advice`](../knowing/lean/Knowing/AdviceProgram.lean) takes a relation
of exclusions of arity $k$, coverage of every $k$-set and legality of the true
labeling. It returns one program of the specified bounded shape, valid at every
position and every proposed bit.
[`KnowingAudit.lean`](../knowing/lean/KnowingAudit.lean) checks the statement
and its axiom dependencies.

| Argument                                   | Lean files                                                                                                                 |
| ------------------------------------------ | -------------------------------------------------------------------------------------------------------------------------- |
| Weighted count and the explicit parameters | [AdviceProfile](../knowing/lean/Knowing/AdviceProfile.lean), [AdviceSize](../knowing/lean/Knowing/AdviceSize.lean)         |
| Paired samples and extensions              | [DoubleSample](../knowing/lean/Knowing/DoubleSample.lean), [PanelTests](../knowing/lean/Knowing/PanelTests.lean)           |
| Integer weights and product distributions  | [TestWeights](../knowing/lean/Knowing/TestWeights.lean), [IndependentTests](../knowing/lean/Knowing/IndependentTests.lean) |
| Simultaneous marks and the row count       | [MarkedRows](../knowing/lean/Knowing/MarkedRows.lean), [MaskInjection](../knowing/lean/Knowing/MaskInjection.lean)         |
| Omitted rows and the majority              | [HiddenTests](../knowing/lean/Knowing/HiddenTests.lean), [PanelErrors](../knowing/lean/Knowing/PanelErrors.lean)           |
| Voting and reduction                       | [MajorityAdvice](../knowing/lean/Knowing/MajorityAdvice.lean), [AdviceDescent](../knowing/lean/Knowing/AdviceDescent.lean) |
| Positive evidence and table sizes          | [AdviceTables](../knowing/lean/Knowing/AdviceTables.lean)                                                                  |
| Exact number of possible labelings         | [AdviceLower](../knowing/lean/Knowing/AdviceLower.lean)                                                                    |

The machine encodings and running-time estimates in §6, the application of the
promise isolation theorem and the infinite diagonal construction in §7 are paper
proofs. The finite result does not require a source of randomness at
verification time.

[Independent small tests](../knowing/experiments/check_advice.py) checked all
4,096 choices of one excluded word on each triple of four positions. The maximum
number of legal colorings was 11, attaining (1). On three positions, 84,672
comparisons tested the effect of deleting a rule while preserving pair coverage.
On two rows, two words per row and three columns the program checked all 131,072
combinations of permitted marking rules, matrices and requested patterns. It
reconstructed all 16,256 erased rows in the domain of the injection.
