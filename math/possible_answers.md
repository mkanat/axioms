# What Can Three Individuals Say About Infinity?

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

_December 17, 2026_

## Abstract

Choose three individuals. There is one finite rule for asking a yes-or-no
question at any Collection numeral. For every predicate on the numerals in the
surrounding proof, **one lawful system of Similarity answers** makes that rule
agree with the predicate at every numeral. Three individuals are necessary.
Reading the answer at position $n$, starting at zero, takes exactly $2n+1$
comparisons.

In particular a possible system answers every closed arithmetic sentence
correctly. Any finite observations of the system we exhibit also fit a system
that answers a genuine arithmetic sentence incorrectly. The distinction between
what is possible and what a finite record forces is essential.

_Construction and proof._ Section 1 gives the finite instructions. Sections 2–5
use infinite reasoning over possible answers. We check the laws using rational
samples without assuming there is a real number at the end of a limiting
process. Section 6 compares the result with finite writings and the limits of a
terminating test. The proof can describe all the required replies at once. The
Observer can ask for any one of them and has no instruction for arranging the
whole pattern.

## 1. The same question at every step

### 1.1 Finite instructions

Let $A,B,X$ be three distinct individuals already present. We can even require
that $A$ strictly favors $X$ over $B$. The input is a numeral description using
$B$ for zero and pairing with $A$ for each successor, as in
[Mathematics from Collections](mathematics_from_creation.md).

Keep two expressions $L,R$. Call $(L,R)$ their middle, written $M$. To **trim**,
replace the two expressions by $(L,M)$ and $(M,R)$. To **choose a side**, ask

> Does $A$ strictly favor the middle $M$ over $X$?

On yes retain $M,R$ and call this _right_. Otherwise retain $L,M$ and call this
_left_. A tie goes left. All assignments of new endpoints use the old endpoints
for that instruction.

Start by trimming $A,B$. Now do the following.

1. Choose a side. If the numeral is $B$, return this answer.
2. Otherwise choose a side again using the pair just retained. Trim the result.
3. Remove one outer wrapper from the numeral description and repeat.

The first question of a round supplies the answer for that position. The second
determines which expressions to use next. The Observer need never calculate a
coordinate, a fraction, the length of the numeral or the reason for the second
answer.

### 1.2 Why the instructions work on every input

Switch to **proof about finite constructions**. Record the contribution of $B$
to each expression. Initially these contributions are 0 and 1. The middle has
their average. Each side and each trim therefore preserves strict order. All the
pairings use distinct members, even when their supports overlap.

A middle used as an alternative has positive contribution from $B$ and none from
$X$. It differs from $A$ and from $X$. The subject and the alternatives can
supply $A,X,B$ respectively. This verifies Participation on **every** branch.
Each wrapper costs two questions and the final $B$ costs one. For a numeral with
$n$ wrappers the count is $2n+1$. The claim concerns Similarity questions.
Forming and keeping the expressions also takes work.

[Finite rule](lean/ReasonProblem/Possibility/Reader.lean), `walk` and `read` ·
[Legality on all branches](lean/ReasonProblem/Possibility/Legal.lean),
`Describes.question` and `ready` ·
[Exact count](lean/ReasonProblem/Possibility/Decode.lean), `cost`

## 2. Can every pattern occur?

From here through §5 we use **infinite reasoning in the proof**. A complete
system has the meaning in
[the space formalization, §5](../space/formalized.md#5-records-and-consistency).
It gives one lawful answer on every permissible triple of finite expressions on
the current labels. Only the three individuals are needed.

Write $R(s,n)$ for the answer of §1 in system $s$ on numeral $n$.

**Theorem 1.** Given any predicate $P$ on the numerals in the proof, there is a
complete system $s$ with the initial preference in §1 such that

$$
\forall n,\qquad R(s,n)=\text{yes}\quad\Longleftrightarrow\quad P(n).
$$

One and the same $s$ works for every $n$. With fewer than three individuals, no
reading that takes only a system and a numeral as arguments can do this.

For the last assertion, there are no permissible questions with fewer than three
labels. Hence any two systems agree on the entire domain. No reader can then
give both the constant yes and constant no patterns.

For existence, write $p_i$ for the desired yes or no at position $i$. These
values refer to truth in the proof. We have no algorithm for finding them in
general. We will prescribe two choices per round and have to show that they can
all be answers of one lawful system.

### 2.1 Why leave a second choice?

In a sample drawing put $A$ at 0, $B$ at 1 and $X$ at $-r$, where $r$ is
rational and between $1/4$ and $3/4$. The mark of a middle used in §1 is the
contribution of $B$ to it. Thus the answer is right just when $r$ exceeds that
middle. The starting trim gives the interval $[1/4,3/4]$.

One could now repeatedly take halves according to $p$. But some possible
questions use arbitrarily complicated Collections. Their comparisons might
approach a tie ever more closely while remaining strict. In
[When Is Search Bounded?](when_is_search_bounded.md#31-one-question-across-many-systems)
we saw exactly how such a prescription can fail Stability.

We use the second choice to keep away from **each rational threshold in turn**.
Fix a list $q_0,q_1,\ldots$ hitting every rational, with a known position for
each rational. For example, use finite codes for signed numerators and positive
denominators, returning zero for unused codes. Repetition does no harm.

### 2.2 The prescription

Let $I_0=[1/4,3/4]$. Given $I_i$,

1. Take the left half for no or the right half for yes, according to $p_i$.
2. Compare $q_i$ with the middle of that chosen half. If $q_i$ is at or below
   that middle take the right half of it. Otherwise take the left.
3. Keep the middle half of what remains. This is $I_{i+1}$.

This last trim places the entire closed interval strictly inside **both** chosen
sides. It excludes $q_i$ even if that rational was their shared endpoint. All
later intervals stay inside it.

For example, take $p_0=$ no and $q_0=0$. The first choice retains $[1/4,1/2]$
and the second retains $[3/8,1/2]$. The trim gives $[13/32,15/32]$.

![First round of the proof when the desired answer is no.](figures/one_answer.svg)

Use the rational middle of $I_j$ for sample $j$. Every sample with $j>i$ will
give both prescribed replies in round $i$ if the reader gets there. The first
$i$ prescribed values determine the whole of $I_i$. We never have to form an
infinite intersection.

[Intervals and exclusion](lean/ReasonProblem/Possibility/Intervals.lean),
`step_ok`, `within`, `same_band` and `excluded`

## 3. The other questions

A completion must answer every permissible question, including ones the reader
will never ask. We continue the **proof over all such questions**.

### 3.1 A finite bound for any particular answer

In a sample drawing the mark of **any** finite expression $E$ is

$$
w_B(E)-r\,w_X(E).
$$

Both coefficients are rational. Take the two differences from the subject's mark
to the alternatives' marks. They have the form $f(r)=a+br$ and $g(r)=c+dr$.
Comparing their absolute values reduces to the signs of

$$
g-f,\qquad g+f.
$$

A constant expression has a fixed sign, including zero. A nonconstant expression
has just one root and that root is rational. Once we have passed the two root
positions in the list, every nonconstant factor has a fixed strict sign
throughout the current closed interval. Its absolute value is bounded below by a
positive rational, obtained at an endpoint.

This gives a finite prescription for each answer. Take the later of the required
exclusion stages and compare at that interval's middle. The bound on the number
of required values of $p$ depends on the written question alone. It can be very
large. Every later sample gives the same answer.

There is a stronger conclusion. If $|f|<|g|$, both factors have the same strict
sign. The smaller of their two positive lower bounds gives a number $\delta>0$
such that, throughout the interval,

$$
|f(r)|+\delta\le |g(r)|.
$$

Computing with a supplied finite prefix here explains **dependence** on that
prefix. It supplies no access to arbitrary values of $p$.

[Rational proof](lean/ReasonProblem/Possibility/Signs.lean), `fixed`, `margin`
and `settles` ·
[Written expressions](lean/ReasonProblem/Possibility/Answers.lean),
`predict_ok`, `settled` and `strict`

### 3.2 Checking the laws

Each sample satisfies the laws by the
[converse representation theorem](../space/formalized.md#27-proof-of-the-converse-t1).
Take its eventual answers on each question separately. Section 2 of
[When Is Search Bounded?](when_is_search_bounded.md#2-which-answers-can-settle-together)
checks the laws with finitely many premises and gives the two fixed tests for
Separation. For those tests we apply the midpoint identity directly to the
samples. This leaves Stability.

Write $D$ for the greater distance in a strict comparison. Every mark in a
sample lies between $-1$ and $1$, so $D\le 2$. At trial $k$ of Stability the
distance to the new alternative is $(1-2^{-k})D$. Choose a single positive $k$
with $2\cdot2^{-k}<\delta$. The preference survives in every sufficiently late
sample by §3.1. The question is permissible. Strict inequalities keep the new
alternative distinct from the subject and the nearer alternative, and it retains
the representative of the original farther one.

So the eventual answers give a lawful system, which we call $s_p$. They preserve
the initial preference. Inducting over the finitely many rounds of any request
shows that the reader makes just the two choices of §2.2 at each completed round
and gives the prescribed answer on the last question. This proves Theorem 1.
$\square$

[Lawful systems](lean/ReasonProblem/Possibility/Systems.lean), `still_strict`,
`stable`, `separation` and `system` ·
[Decoding](lean/ReasonProblem/Possibility/Decode.lean), `threshold`, `block`,
`retrieve` and `recovered` ·
[Theorem 1 and minimality](lean/ReasonProblem/Possibility/Predicates.lean),
`realizes_all` and `least`

## 4. What does a finite record fix?

The next two results concern **whole families in the proof**. The conclusions
about terminating readers count only the questions in their finite runs.

### 4.1 An arbitrary remainder

**Theorem 2.** Take any finite record that holds in a system $s_p$ of §3. There
is a fixed numeral $m$ such that, among completions of that record, the replies
starting at $m$ can still realize every predicate.

_Proof._ For each question in the record take the bound of §3.1 for both weak
directions. Use their maximum, or zero for the empty record. Every pattern
agreeing with $p$ up to this length $m$ gives the same finite record. Follow
those $m$ values by any desired pattern. The reader applied to $m+n$ returns its
value at $n$. Addition here is the existing addition on numeral descriptions.
$\square$

Thus no finite record of $s_p$ determines $s_p$ uniquely. Conversely any one use
of the reader has finite evidence. Replay its actual questions. On receiving the
same answers it takes the same branches, forms the same expressions and returns
the same result.

[Dependence in both directions](lean/ReasonProblem/Possibility/Dependence.lean),
`finite_record`, `many`, `never_alone` and `evidence` ·
[Shifted reading](lean/ReasonProblem/Possibility/Predicates.lean),
`continuation`

### 4.2 A large family with bounded searches

**Theorem 3.** On just the family of systems $s_p$, each comparison strategy
that terminates everywhere has a uniform bound on its number of questions.

_Proof._ By
[the finite cover criterion](when_is_search_bounded.md#51-a-finite-cover) it
suffices to take any cover by observable properties and find a finite subcover.
Call a prefix bad if the systems with that prefix cannot be covered by finitely
many members. If a prefix is bad, one of its two one-step extensions is bad.
Otherwise combine the two finite covers.

If the empty prefix were bad, continue to a bad extension at every length,
choosing the left one when both work. The resulting pattern $p$ is covered at
$s_p$. Some finite list of replies there suffices to ensure that one covering
property. By §3.1 some prefix therefore gives a cover by that one member, a
contradiction. $\square$

Choosing a bad extension can itself involve reasoning over all continuations.
This is a proof argument. The larger family described just by the initial
preference admits unbounded searches. Both families will give exactly the same
range of predicates.

[Lean proof](lean/ReasonProblem/Possibility/Cover.lean), `Cover.finite`,
`covered`, `bounded` and `subfamily`

## 5. Quantifying over the possibilities

### 5.1 Second-order arithmetic

In this section the quantifiers belong to **the surrounding proof**. Recall the
language of
[What Changes at Infinity?, §4](what_changes_at_infinity.md#4-what-mathematics-does-the-full-range-give-us).
Numerical terms use zero, successor, addition and multiplication. Atomic
statements compare numbers for equality or apply a predicate to a number. We
allow negation, conjunction and universal quantification of either sort. The
other usual logical operations have their classical meanings.

Give numerical terms their reading as Collection numerals. Let predicate
variables range over the possible complete systems with $A$ favoring $X$ over
$B$. Read $P(n)$ by applying §1 to $n$ in the system assigned to $P$. A formula
can have more than one such variable. They range independently over possible
systems on the same labels. The Observer never has to realize different answers
simultaneously in one universe.

**Theorem 4.** Every formula, with any assignment, has the same truth value as
in ordinary full second-order arithmetic when each assigned system is replaced
by the set of positions where the reader says yes. This also holds when the
predicate range is restricted to the family of §3.

_Proof._ The ordinary number of wrappers gives a one-to-one correspondence on
the numeral grammar, respecting all four numerical operations. Induction on
terms gives the numerical comparison. Induct on formulas. The two atomic cases
follow from the numerical comparison and the definition of the reading. Negation
and conjunction preserve the equivalence. The numerical quantifier uses the
correspondence. At a predicate quantifier, each possible system gives one
predicate and Theorem 1 gives a system for every predicate. These are the two
directions required, even when the remaining formula contains further predicate
quantifiers. Uniqueness of the system is unnecessary. The language can compare
predicates by their replies at all numerals. It has no test for identity of the
systems themselves. $\square$

There is a difference from beginning with all coherent rows of answers. Here the
range is the one already used in asking what the space axioms force. The work of
§§2–3 was to prove that this range suffices. As with any semantic comparison,
“every predicate” means every predicate in the surrounding mathematics. We have
not derived a proof of the adequacy of that logic from itself.

[Interpretation and change of quantifiers](lean/ReasonProblem/Possibility/Predicates.lean),
`all_sets`, `change_range`, `all_completions` and `in_family`

### 5.2 The original language of written questions

We can also leave number variables on the actual legal descriptions, using
[the earlier rules for building each term](what_the_axioms_supply.md#22-how-do-we-read-an-equation).
A description that regroups to a numeral is allowed. Build the numeral for the
particular occurrence, then run the reader on that numeral. This avoids reading
an accidental feature of its spelling.

In [Quantifying over Written Questions](quantifying_over_written_questions.md)
predicate arguments were themselves finite arithmetic writings. Keep the same
formulas and let those arguments range instead over possible systems. Every
formula $\varphi(n)$ now has a predicate argument giving its answers, even if
the formula itself quantifies over predicates. For each assignment use Theorem 1
on the proposition that $\varphi$ holds at the given numeral. It produces a
system for that assignment. This is the **comprehension** assertion in this
interpretation. It applies to both readings of proofs in the earlier paper. It
gives no new inference rule for the earlier calculi.

[Direct interpretation on participants](lean/ReasonProblem/Possibility/Sentences.lean),
`interpret`, `agrees`, `full` and `in_terms`

## 6. Can the Observer obtain the answers to arithmetic?

### 6.1 Existence in a proof

Consider the exact formula in
[A Question about Truth](a_question_about_truth.md). Given the code of a closed
arithmetic sentence, it asks for a correct table through the required depth and
the affirmative answer in the relevant row. That paper proves the formula gives
the right answer on every such code. It also proves that no single arithmetic
writing gives all these answers, and that the specified proof rules derive
neither this instance of comprehension nor its denial.

Apply Theorem 1 to the truth question. **One possible system gives the right
answers for all closed arithmetic sentences.** The earlier assertion of
comprehension is true with the new predicate range, and false with the old one.
This supplies a concrete example of the consequence of changing ranges. There is
no assertion here about a truth predicate for the language that itself
quantifies over all the systems.

[The two readings](lean/ReasonProblem/Possibility/Sentences.lean),
`truth_clause` and `truth_system` ·
[Restriction to genuine sentence codes](lean/ReasonProblem/Possibility/Forcing.lean),
`possible` and `unwritten`

### 6.2 A limit on finite tests

Return to **what a finite construction can guarantee**. Could a test certify
that the Observer has received all the right answers? Allow arbitrary
permissible questions, including questions the reader never uses.

**Theorem 5.** No comparison strategy that terminates on the family of §3 can
decide there whether the reader answers all closed arithmetic sentences
correctly.

_Proof._ Run it on the correct system of §6.1. Its finite trace fixes only a
finite part of the pattern in the sense of Theorem 2. There are genuine sentence
codes beyond any specified position. For example, write a numeral with
successively more wrappers and assert its equality with itself. Each successor
code exceeds the previous term code and the equation code exceeds its term
codes, by the [pair coding inequalities](lean/ReasonProblem/Finite/Key.lean).

Change the answer at one such code beyond the required prefix. The resulting
system still agrees on the entire trace. It receives the same verdict despite a
wrong answer on a genuine sentence. $\square$

The finite operation we have is to **read** the answer at a supplied numeral. It
works on every input system. The proof of existence identifies a possibility
among those systems. It gives no instructions to select the complete system in
§6.1 by making finitely many decisions.

[Lean proof](lean/ReasonProblem/Possibility/Forcing.lean), `unbounded`,
`not_forced` and `no_test` ·
[Project and dependency checks](lean/README.md#what-can-three-individuals-say-about-infinity)

### 6.3 What enters the proof?

The selection of a pattern uses ordinary classical reasoning about the truth of
propositions. The argument uses induction on finite expressions and indices,
rational arithmetic and the space paper's laws. The space formalization stores
contributions in real-valued functions and states its drawing lemmas over the
reals. All positions in the samples of §2 are rational. The decisive estimates
are finite sign tests and a positive gap. No real supremum or real limit is
chosen to obtain $s_p$.

The [audit](lean/ProblemAudit.lean) checks the finite instructions separately in
the strict core. It checks that the decoding theorem passes through the rational
exclusion and Stability proofs, and has no dependency on forward representation
or the earlier theorem giving all coherent patterns. The comparison with
conventional full semantics in §5 uses ordinary numbers and sets in the proof.
None of these proof quantifiers forms an infinite Collection.
