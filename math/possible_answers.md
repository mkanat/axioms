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

Representing every predicate in the surrounding proof already implies the law of
excluded middle. What if we begin instead with decisions the Observer has made?
For a language with bounded number quantifiers we can settle questions about all
possible systems by writing down finitely many alternatives as Collections.

_Construction and proof._ Section 1 gives the finite instructions. Sections 2–5
use infinite reasoning over possible answers. We check the laws using rational
samples without assuming there is a real number at the end of a limiting
process. Section 6 compares the result with finite writings and the limits of a
terminating test. Section 7 separates the logic of the proof from the finite
work of writing and testing alternatives. The Observer can ask for any one reply
and has no instruction for arranging the whole pattern.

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

For existence, first take a supplied **pattern** $p$ giving a yes or no at each
position $i$. We will prescribe two choices per round and have to show that they
can all be answers of one lawful system. To apply this to $P$ we use classical
reasoning in the proof to take $p_i$ to be yes exactly when $P(i)$ holds.
[Section 7.1](#71-does-theorem-1-imply-excluded-middle) examines that step. We
have no algorithm for finding these values in general.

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
checks the laws with finitely many premises. Its two tests give Separation once
we have established Stability. We can apply the midpoint identity directly to
the samples in those tests.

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

## 7. Which truths do we start with?

### 7.1 Does Theorem 1 imply excluded middle?

Yes. Let $Q$ be **any** statement in the surrounding proof. Use the same
condition at every numeral. By Theorem 1 there is a system in which the reader
says yes exactly when $Q$ holds. Consider its reply at zero.

- If it says yes, $Q$ holds.
- If it says no, $Q$ would imply that it says yes. Hence $\neg Q$.

Thus $Q\lor\neg Q$. We used just one position. The argument takes place in the
proof. It gives the Observer no way to obtain the system for $Q$.

For constant predicates the converse is equally short. Given $Q\lor\neg Q$, use
the all-yes pattern in the first case and the all-no pattern in the second.
Sections 2–3 give a system in either case.

What happens when the condition varies with the numeral?

**Theorem 6.** Fix any yes-or-no reader on the numerals and any specified range
of systems. The reader represents every predicate in the surrounding proof if
and only if all three statements hold.

1. Every supplied yes-or-no pattern is read on some system in the range.
2. Excluded middle holds for statements in the proof.
3. Whenever at least one of yes and no is permitted at each numeral, there
   exists one function choosing a permitted reply at every numeral. The
   condition for permission can be any relation in the proof.

_Proof._ Suppose every predicate is represented. For a given pattern $p$,
represent the condition “$p_n$ is yes.” This gives 1. The argument at zero
gives 2. For 3 represent “yes is permitted at $n$.” Use the reader's replies as
the function. Wherever the reader says no, yes is forbidden and at least one
reply is permitted, so no is permitted.

Conversely, for a predicate $P$ permit yes when $P(n)$ holds and no when
$\neg P(n)$ holds. By 2 there is a permitted reply at each numeral. By 3 there
is one pattern of permitted replies. By 1 a single system gives that pattern.
$\square$

For our reader the first statement is the result about Similarity proved in
§§2–3. The last two describe the passage from predicates to patterns. We make no
claim that these principles are independent. The third concerns just two
possible replies. It supplies no selection algorithm. Compare the
[finite result for the singleton of zero](finite_membership.md#51-can-we-keep-just-the-entries-satisfying-an-arbitrary-statement).

The logical equivalence has no axiom dependencies in Lean. Applying it to
Theorem 1 retains the assumptions of that theorem. In particular the
formalization uses classical logic both to read a yes or no from a
[preference stated as a proposition](lean/ReasonProblem/Possibility/Decode.lean)
and to assign a pattern to an arbitrary predicate. The argument at zero shows
why deriving excluded middle from Theorem 1 would be circular as a justification
of that logic.

[Logical implications](lean/ReasonProblem/Possibility/Representation.lean),
`excluded_middle`, `constant_iff`, `selection` and `all_iff` ·
[Application to Theorem 1](lean/ReasonProblem/Possibility/Predicates.lean),
`realizes_patterns`, `representation_iff` and `logical_consequences`

### 7.2 What if we start with the recorded decisions?

Take the Observer's axioms and the decisions actually made as the only premises
about the present universe. A proof can establish a consequence of those
premises. A possible way of answering the remaining questions adds no decision
to them. This is the use of a record in
[Proof From Reason Alone, §2](../proof/proof_from_reason_alone.md#22-what-have-we-left-open).

Consider just the initial preference of §1 and a record of **final replies of
the reader**. Suppose we are given the record as two Collection numerals, using
[finite membership](finite_membership.md). The members of $D$ are the positions
with recorded replies. At those positions membership in $Y$ says the recorded
reply was yes.

“Is yes written at zero?” has a definite answer. Test whether zero belongs to
both numerals. If zero is absent from $D$, the answer is no. “Is no written at
zero?” also has the answer no in that case. Excluded middle for the first
question gives no reason to treat a blank as a recorded no. Nor does a blank
tell us whether the Observer ever asked for that reply.

**Theorem 7.** For these records a particular reply at a position follows from
the record exactly when that reply is recorded.

_Construction._ Suppose position $i$ is open. Write a numeral whose members are
the positions in both $D$ and $Y$. For a second numeral insert $i$ as well. Read
membership as yes and absence as no **in each trial**. Both trials keep the
recorded answers and they disagree at $i$. For example, suppose the only
recorded reply is yes at zero. The numeral 1 has just zero as a member. The
numeral 3 has zero and one. These two writings therefore give opposite replies
at position 1. The Observer can form both on the same individuals. Writing
either one leaves the supplied numerals unchanged.

_Proof over possible systems._ Each numeral $a$ describes one pattern by
membership. Apply §§2–3 to this pattern. The result is a lawful system answering
every permissible Similarity question, including those outside the reader. Thus
both trials are possible. A recorded answer is preserved in every completion by
definition. $\square$

The restriction to final replies matters. A record of the intermediate
comparisons or other Similarity decisions can force further facts. In general we
must distinguish a missing entry from a refutation and from a proof that the
question remains open.

[Writing and interpreting the trials](lean/ReasonProblem/Possibility/Symbolic.lean),
`Writing.recorded_or_not`, `Writing.no_entry`, `Writing.written`,
`Symbolic.both_possible` and `Symbolic.forced_iff_recorded`

### 7.3 Can we reason about other possible universes here?

We have just used a present Collection as a symbolic description of a possible
system of answers on the same three individuals. How far can we take this? For
example, given any system and a positive numeral $n$, is there another system
that disagrees with it at every position below $n$? We can write the positions
below $n$ where the first reader says no. The trial described by this numeral
answers yes at exactly those positions.

Use the language of
[How Far Must a Rule Look?, §5](../computation/how_far_must_a_rule_look.md#5-can-we-ask-about-every-predicate).
A formula can ask for the reader's reply at a numeral, compare arithmetic
expressions, combine answers by logical connectives and quantify over numbers
below a specified bound. It can also quantify over whole systems of answers with
the initial preference. These quantifiers can alternate to any finite depth. A
system enters the formula only through the reader.

**Theorem 8.** For every such formula, keeping the free inputs fixed, we get the
same truth value by ranging over all those systems or just over the trial
numerals of §7.2. With written inputs there is a finite program for the answer.
For an outer existential quantifier over systems, an affirmative answer also
gives a trial numeral witnessing it.

_Construction._ Use the finite search from the cited paper. Starting with the
innermost quantifier, bound how much of a proposed row of replies its test can
inspect. Try all initial rows of that length, answering no beyond the row. Keep
a successful numeral when asked for a witness. Repeating this for the enclosing
quantifiers gives the required program.

_Proof over all systems._ Every trial numeral has a lawful interpretation by
§7.2. Conversely, for any proposed system, copying its replies through the bound
gives a trial with the same test result. This is exactly the hypothesis and
argument of
[the finite search theorem](../computation/how_far_must_a_rule_look.md#52-removing-a-predicate-quantifier).
It works for both “some” and “every.” $\square$

We now get excluded middle for these formulas by inspecting the result of a
finite test. Leave a numeral free and the test gives us a program for the
predicate defined by the formula, with the remaining inputs written down. In the
**proof**, take the pattern given by this program at each numeral and use §§2–3.
One lawful system then gives the same replies as the program. Neither argument
requires the premise that every predicate in the surrounding logic has a system.

Remove one numerical bound and the two ranges can differ. Is there a system that
says yes at **every** numeral? The all-yes pattern gives one. A trial numeral
$a$ always says no at $a$ itself. This particular limitation belongs to our
choice of writing. A finite program can say yes everywhere.

There is also a limit independent of that choice. Suppose each numeral names a
whole pattern by some rule. At position $i$ reverse the reply of name $i$ at
that same position. Sections 2–3 give a lawful system with the resulting
pattern. Every name disagrees with it somewhere. This
[diagonal argument](what_changes_at_infinity.md#35-can-all-patterns-have-finite-names)
uses a supplied rule and reversal of an answer. Thus finite trials can settle
every question in Theorem 8 even though no such list names all the
possibilities.

[Bounded formulas and the unbounded example](lean/ReasonProblem/Possibility/Symbolic.lean),
`Writing.cases_on_rows`, `Symbolic.same_truth`, `Symbolic.bounded_cases`,
`Symbolic.decides`, `Symbolic.witness`, `Symbolic.written_definition`,
`Symbolic.unbounded` and `Symbolic.omitted`

### 7.4 Which predicates can we justify from decisions alone?

**Open question.** Start with the Observer's decisions and let predicate
variables range over what can be read on lawful systems. Which rules for forming
new predicates can we justify directly, without first assigning a yes-or-no
pattern to every predicate in the surrounding mathematics? In particular, can we
recover the comprehension result of §5.2 this way when number quantifiers are
unbounded?

Section 7.3 gives a positive answer with bounds. Section 7.1 gives a necessary
test for any proposed unrestricted answer. If we allow an arbitrary outside
assertion as a constant condition, even the reply at zero must already settle
it. Allowing infinite reasoning in a proof leaves open which assertions that
proof can settle.
