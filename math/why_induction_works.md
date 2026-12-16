# Why Does Induction Work?

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

_December 16, 2026_

## Abstract

Suppose we recognize B as zero and pairing with A as a step. Someone offers
another convention for deciding which participants count as numbers. It accepts
zero, accepts a step on anything it accepts, and requires every accepted
participant other than zero to have an accepted predecessor. Can it accept even
one extra participant?

We prove it cannot. Each proposed participant has a finite description. One
occurrence of an individual other than A in this description limits every
possible chain of predecessors, even if each predecessor has a different
spelling. We derive induction, give an exact test for a supplied description,
and show how to obtain evidence for any instance of an induction argument.

## 1. What could go wrong?

Choose two **distinct individual Entities already present**, A and B.
[Mathematics from Collections, §4](mathematics_from_creation.md#4-arithmetic-on-two-individuals)
uses the instructions

$$
0=B,\qquad S(x)=(A,x).
$$

We call the descriptions obtained by starting at B and following these
instructions _numerals_. One is $(A,B)$, two is $(A,(A,B))$. The notation $S(x)$
calls for a Collection. It is available only if $x$ is already available and
differs from A. In every numeral, B still contributes. This justifies the next
pairing whenever it is requested.

The following familiar argument has a gap. Zero is available. Every number can
take a step. Every number except zero has a unique predecessor. So if something
is true at zero and survives a step, it is true of every number.

Why must following predecessors ever reach zero? In an abstract description of
steps one can add a separate chain running in both directions with no beginning.
The old numbers still have all the stated properties. Being reachable from zero
is true at zero and survives a step. It fails on the added chain. See
[Generation](lean/ReasonProblem/Generation.lean), `extra_chain`. This is a test
of the argument in abstraction. It supplies no such participants to the
Observer.

We could exclude the problem by insisting on our original notation. Here we let
someone else decide which current participants to accept. Can the local
conditions alone settle the question in this setting?

## 2. How much can a predecessor change?

We use [Space From Reason Alone](../space/space_from_reason_alone.md),
especially Collection and No Imaginary Points (§§7–8), the requirement to finish
writing a Collection (§25), Participation (§27) and Uniqueness of Collections
(§30). We use its [formalization, §§2–4](../space/formalized.md) to reason about
total contributions. No decision involves an earlier universe.

Write $x_i$ for the total contribution of individual $i$ to participant $x$. An
occurrence of $i$ by itself gives the whole. A pairing gives each member half
the say. No contribution is negative and none exceeds the whole. In particular,
whenever $x=(u,y)$ and $i$ is absent from $u$,

$$
y_i=2x_i.
$$

This equation abbreviates the rule for contributions. We will give the actual
tests on written descriptions without asking the Observer to measure a fraction.

### 2.1 A rule for removing a member

Fix a present individual $i$. At $x$ with $x_i>0$ consider **every** way of
writing $x=(u,y)$ with $i$ absent from $u$. We may use the result at each such
$y$ to establish the result at $x$. When there is no such pairing, we must
establish the result at $x$ directly.

**Theorem 1.** If this argument establishes a claim $P$ at each $x$ on the
stated terms, then $P$ holds at every participant in which $i$ contributes.

_Proof._ Take any finite description $t$ containing $i$. We prove something
stronger by reading $t$. The result holds at **every** $x$ to which $i$
contributes at least as much as to $t$.

If $t$ is the individual $i$, such an $x$ already gives $i$ the whole. In any
proposed removal, $y$ would have to give it twice the whole. So there are no
removals and the given argument applies directly.

If $t$ has branches $l,r$, take a branch containing $i$, say $l$. For any
removal at $x$,

$$
y_i=2x_i\ \geq\ 2t_i=l_i+r_i\ \geq\ l_i.
$$

The result from reading $l$ therefore applies to $y$. This works for every
proposed removal at $x$, which is precisely what the given argument needs.
Finally take $t$ to be a description of $x$ itself. $\square$

A single path down $t$ toward an occurrence of $i$ suffices. Each removal uses
up a branch on that path. We never have to read a component out of an opaque
participant. Nor do we have to bound the size of someone else's chosen spelling
of $y$.

[Lean proof](lean/ReasonProblem/Logic/Contribution.lean) · `Step`, `follow` and
`removal`. The proof even allows the omitted member $u$ to differ from one
removal to the next.

### 2.2 Which participants can count as numbers?

Write $D(x)$ for the proposed answer that $x$ counts as a number. This is a
condition in our argument. We do not ask for a Collection of everything
satisfying $D$, or for an operation that decides arbitrary conditions.

**Theorem 2.** Suppose every accepted $x$ is a current participant and either
$x=B$ or $x=(A,y)$ for an accepted $y$ distinct from A. Then a claim true at B
and preserved by these pairings is true at every accepted $x$.

_Proof._ A cannot be accepted. It differs from B, and $(A,y)=A$ would require
$y=A$ by the contribution rule. So at any accepted $x$ some individual $i$ other
than A contributes. Keep this $i$ fixed and apply Theorem 1 to the claim “if
accepted, then the result holds.” In the B case use the initial proof. In the
pairing case $i$ is absent from A. The permitted appeal to the result at $y$ and
preservation under pairing give the result at $x$. $\square$

**Corollary.** If in addition $D$ accepts B and is closed under the step, it
accepts exactly the participants named by numerals.

_Proof._ In Theorem 2 take the claim to be “has a numeral description.” The B
description and the instruction to pair it or any subsequent result with A prove
one direction. Reading any numeral starting with B and using closure proves the
other. The numeral descriptions themselves meet all the conditions. $\square$

This identifies the entire range from local conditions. It also identifies
exactly where the requirement that a pairing be legal enters. If we allowed the
repeated reference $[A,A]$ to count as an actual step, we could add A to the
range. A would have itself as predecessor. Beginning at B and pairing with A
would still never reach it.

[Lean proof](lean/ReasonProblem/Logic/Contribution.lean) · `apart`,
`induction_rule`, `exact_range` and `named_laws`.
[Counterexample](lean/ReasonProblem/Logic/TransferInduction.lean) ·
`illegal_extension`.

## 3. Can we recognize a numeral?

We first need to know what happens when we fill a blank in a rule. A blank is a
place where a description is to be supplied. A second occurrence of the same
blank asks for the same substitution. Filling a rule and then filling the
remaining blanks gives the same description as first filling the replacements
and then splicing them into the rule. Read the expression from the individual
references out to the pairs to verify this.

### 3.1 Test the instruction after filling the blanks

Write a row of references for each description.

- At an individual write its reference once.
- At a branch, repeat each entry of the left row once for every place in the
  right row. Do the converse for the right row. Join the two results.

Each side now supplies equally many places. Within a side, every entry was
repeated alike. Thus the fraction of places occupied by any individual is its
total contribution. To compare two rows, repeat each entry of either row once
per place in the other. Match the two resulting rows reference for reference in
any order. The rows match completely exactly when every individual makes the
same total contribution. This uses just the names in the writing. Repeating a
reference creates nothing.

Check the two branches at each proposed pairing. Reject if they match. For a
Similarity question also require three different participants and a choice of a
different contributing individual from each. The rows give all candidates. These
checks give exactly the formation and Participation conditions in the space
paper.

For example, take $x=(A,B)$ and $y=(B,A)$. Both substitutions are lawful, yet
the proposed Collection $(x,y)$ fails. Conversely $A,B,(A,B)$ are three
different participants. They fail Participation because only two individuals
contribute. With a distinct C the question on $A,B,(A,C)$ passes. Shared
constituents alone cause no difficulty.

[Lean checks](lean/ReasonProblem/Logic/Roles.lean) · `compose`, `same_iff`,
`legal_iff`, `allowed_iff`, `substitute`, `question` and `examples`. Replacing a
supplied description by another legal description of the same participant
preserves the results of both tests.

### 3.2 Find the canonical spelling or reject

First apply the legality check. Next prepare candidates by reading the supplied
description $t$.

- At a leaf offer B.
- At a branch offer B. Also offer the result of pairing A with each candidate
  from either branch.

Compare each offer with $t$ by the row test. Return a match if there is one.
Otherwise reject.

**Theorem 3.** The procedure succeeds exactly on legal descriptions of
participants in the range of the corollary. Any two matches give the same
numeral spelling.

_Proof._ Every candidate is a numeral. If $t$ represents a numeral, B
contributes. More generally the list contains every numeral whose B contribution
is at least that of $t$, provided the latter is positive. At a leaf B has the
whole and only B qualifies. At a branch take a child containing B. For a
qualifying numeral other than B, removing the outer A doubles B's contribution.
As in Theorem 1, this suffices to qualify the predecessor at the child. The
parent offers its pairing with A.

Finally B has the whole, every step leaves at most half, and pairing with A
cancels on the two sides of an equality of contributions. Reading the two
matches therefore gives identical numeral spellings. $\square$

For instance, $((B,A),A)$ yields two. The written instruction $(B,B)$ fails
before the search, even though its formal contribution is B's. The legal
$(B,(A,B))$ fails at the search.

[Recognition](lean/ReasonProblem/Logic/Recognize.lean) · `enough` and
`exact_read`. [Complete test](lean/ReasonProblem/Logic/Realize.lean) ·
`accepts_iff`, `recognized` and `example_inputs`.

This test requires the actual writing. For a participant given only by
reference, with a promise that it is a numeral and with a third distinct
individual available, we can instead try B and its successive pairings using the
[Similarity comparison](mathematics_from_creation.md#43-can-we-read-the-answer-by-similarity).
The promise matters for that search.

## 4. How does a proof travel with a numeral?

Suppose we have evidence $z$ for B and instructions $f$ that take a numeral $x$
and its evidence $p$ to evidence for $(A,x)$. Starting with B and $z$, read the
supplied numeral from the inside out. For every step advance both entries
together,

$$
x,\ p\quad\longmapsto\quad S(x),\ f(x,p).
$$

The comma here separates two entries in our proof. It asks for no Collection of
a participant and a proof.

Why is the evidence we end with evidence for the input itself? Erase the
evidence column. The rule left over takes B to B and takes a pairing with A to
the same pairing applied to the previous result. Call this rule $g$.

**Theorem 4.** Every rule $g$ on numerals with $g(0)=0$ and $g(S(x))=S(g(x))$
returns its input. Given iteration over a supplied numeral description, this
assertion and induction for every property of numerals imply one another.

_Proof._ Read the given finite expression. Its final leaf B is preserved, as is
each surrounding pairing. This proves the assertion directly. Alternatively
apply Theorem 2 to the property that the result is unchanged, using uniqueness
of the spelling to read this property on participants.

Now assume only the assertion about $g$ and the ability to iterate. The two
entries just constructed have first entry $g(x)=x$, so the second is evidence
for $x$. This gives induction. Conversely induction applied to $g(x)=x$ gives
the assertion. $\square$

**Corollary.** Given an initial output and a specified update using the current
numeral and previous output, a rule obeying these two clauses exists and is
unique on each input.

_Proof._ Use the same two entries with the output in place of evidence. They
give the specified initial value and update. For any other rule obeying the
clauses, equality of the outputs is true at B and preserved by the update. Apply
Theorem 4. $\square$

Here an update is given as part of the question. The theorem supplies no way to
execute an arbitrary mathematical function. A finite construction results when
the supplied update is itself a permitted finite construction.

[Lean proof](lean/ReasonProblem/Logic/Attach.lean) · `rigid`, `erase`, `attach`,
`continue_at`, `iff_induction` and `unique_rec`.
[Second proof](lean/ReasonProblem/Logic/TransferInduction.lean) ·
`by_contribution`.

## 5. A general claim about addition

To add $x$ to $y$, put the spelling of $y$ in place of the final B in $x$. This
gives $0+y=y$ and $S(x)+y=S(x+y)$. Every intermediate result is a numeral. In
particular no illegal pairing can occur if the two inputs coincide.

For one and two the two orders of substitution give the same written
$(A,(A,(A,B)))$. A second calculation checks another instance. Where do we get a
single proof that applies to **every** pair?

1. The equality $x+0=x$ holds at zero and survives the next pairing by applying
   $S$ to both sides.
2. For any $y$, the equality $x+S(y)=S(x+y)$ holds at zero and survives the next
   pairing for the same reason.
3. Fix $y$. At zero, $0+y=y+0$ by the first result. Given $x+y=y+x$, we obtain
   $$
   S(x)+y=S(x+y)=S(y+x)=y+S(x)
   $$ by the defining instruction, the given equality and the second result.

Each application of Theorem 4 here has a specific initial proof and update.
There is no test of infinitely many cases. Replacing the initial value by zero
and the step by adding $y$ gives multiplication. The same method gives
associativity and commutativity of both operations and distributivity.

When two numerals differ, remove one outer A from each **writing** for as long
as both have one. If just one has reached B the other writing gives the positive
difference. Restoring the pairings certifies either $x+S(d)=y$ or $y+S(d)=x$. If
both reach B together, restoring gives equality. The computed answer thus
includes a checkable reason.

[Lean proofs](lean/ReasonProblem/Logic/Arithmetic.lean) · `end_plus`, `move`,
`commute`, `regroup`, `commute_times`, `distribute`, `regroup_times`, `compare`
and `decideEqual`.

## 6. What have we used to justify induction?

There are three different results.

| Question                                         | Reason for the answer                                                                                                                              |
| ------------------------------------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------- |
| Does this instance check?                        | A finite comparison or calculation on what was supplied.                                                                                           |
| Can we obtain evidence for any supplied numeral? | The two entries in Section 4, using the given initial evidence and update.                                                                         |
| Why is the rule valid for every numeral?         | The finite description required by the space paper, the argument on its branches, and for arbitrary spellings the contribution bound in Section 2. |

The first answer alone gives neither of the others. Even a rule that happens to
finish on each trial still calls for a proof explaining why it works in general.
This is the question about general proofs raised in _Proof From Reason Alone_,
§§11–12.

The verification uses reasoning about the two forms of a finished description,
an individual reference or a branch with two shorter descriptions. This is
structural induction in the language of the proof. We have isolated that use. We
have derived the rule for **numbers**, even for a designation specified only by
local conditions on participants. We have no derivation of all the logic of our
proof language from a Similarity answer.

The [dependency audit](lean/ProblemAudit.lean) checks two boundaries. The
comparisons with total contributions use the space formalization and its
surrounding mathematics. The direct proofs in
[Attach](lean/ReasonProblem/Logic/Attach.lean),
[Spelling](lean/ReasonProblem/Logic/Spelling.lean) and
[Arithmetic](lean/ReasonProblem/Logic/Arithmetic.lean) have no Lean axiom
dependencies and do not refer, even transitively, to Lean's natural numbers. The
[direct proof of legality and distinctness](lean/ReasonProblem/Formation/Numeral.lean)
now meets the same conditions for every numeral under the space paper's
regrouping rules. This still leaves the rules of the proof checker, including
the elimination rules for finite descriptions. The audit does not turn those
rules into acts of the Observer.

[Lean verification and dependency audit](lean/README.md#why-does-induction-work)
