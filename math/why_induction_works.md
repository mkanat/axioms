# Why Does Induction Work?

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

_December 17, 2026_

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

The proof in Section 2 ranges over all finite descriptions, all their
regroupings and every proposed convention meeting the stated conditions. The
tests in Section 3 examine just the writing in hand. Section 4 shows when the
general argument gives the Observer a finite construction.

Why may we use induction on the descriptions themselves? Section 7 gives an
exact answer. If we admit every application of the formation rules, induction
holds precisely when every admission follows from those rules alone. We prove
this by considering all interpretations of the rules in the proof. There is no
search through interpretations in a construction.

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
writing a Collection (§26), Participation (§28) and Uniqueness of Collections
(§31). We use its [formalization, §§2–4](../space/formalized.md) to reason about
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

### 2.3 Do we have to know which individual differs from A?

There is a proof of both theorems that works directly with the
[regroupings of descriptions](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Foundations/Regrouping.lean).
It needs no test of equality on the individuals. We give it because the first
proof of Theorem 2 picked out a contributor other than A.

Say a spelling **shows** a contribution of at least $p$ from $i$ if we can
justify that lower bound as follows.

- At an individual we can always claim zero. With evidence that the name is $i$
  we can claim the whole.
- At a branch we can take the mean of the bounds for its two children.
- We may decrease a bound.

All the bounds are ratios of the finite spellings in Sections 4 and 5. To
calculate on these spellings, traverse each given expression from its inside
out. This uses structural induction on the writing. It requires neither Theorem
2 for an arbitrary designation nor the identification of these ratios with
conventional numbers.

The bounds survive every regrouping. Swapping two members and exchanging the
middle two in $((x,y),(u,v))$ preserve the mean. Repeating a reference preserves
every available bound. Conversely if two copies of the same reference supplied
bounds $p,q$, the greater of them is available from one copy and is at least
their mean. Comparing these two **bounds** uses the arithmetic of the spellings.

Every positive bound exhibits an occurrence. When a removed member omits $i$,
its bound can only be zero. Consequently any bound for $i$ before the removal
gives twice that bound afterwards. One cited occurrence gives the whole halved
once for each branch above it. This proves Theorem 1 by induction on that path
length, even if we ignore all other occurrences.

For Theorem 2 repeat written references until every place in a description of
$x$ is at the same depth $d$. To do this at a branch, first equalize the two
subtrees separately. If their depths are $r,s$, repeat the first subtree through
$s$ levels and the second through $r$. The two resulting depths agree. These are
repetitions in a description only.

Suppose $x$ could be written with $d+1$ successive outer A's. Take **any** name
$i$ in the equalized description. Transfer its bound from a single occurrence to
that new writing. At each outer A the evidence either exhibits A as $i$, or
supplies only a zero bound there, doubling the required contribution from the
rest. After $d$ doublings we require a whole. At the last A the zero alternative
would require more than a whole. Thus A equals $i$ in every case. If every place
names A, the description regroups to A itself.

An accepted $x$ cannot be A. In the step case, if the pair regrouped to A, every
name in the other member would be A too, contrary to legal pairing. Hence the
bound just proved applies to all possible predecessor choices at an accepted
$x$. At a step the bound remaining for the predecessor decreases by one.
Induction on that bound gives Theorem 2 without a preliminary search for a
contributor distinct from A.

[Bounds](lean/ReasonProblem/Rewriting/Evidence.lean), `Shows.respects` and
`contributes` · [Descent](lean/ReasonProblem/Rewriting/Descent.lean), `removal`,
`forced` and `stops` · [Induction](lean/ReasonProblem/Rewriting/Induction.lean),
`induction_rule`, `exact_range` and `realized` ·
[Dropping the restriction](lean/ReasonProblem/Rewriting/Limits.lean),
`omitting`.

## 3. Can we recognize a numeral?

We can now turn from reasoning about every possible predecessor to a finite
calculation. We first need to know what happens when we fill a blank in a rule.
A blank is a place where a description is to be supplied. A second occurrence of
the same blank asks for the same substitution. Filling a rule and then filling
the remaining blanks gives the same description as first filling the
replacements and then splicing them into the rule. Read the expression from the
individual references out to the pairs to verify this.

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

### 3.2 Why do equal rows suffice?

The individual regroupings preserve total contributions. We can also show the
converse using only finite spellings. Equalize the depths as in Section 2.3, now
using a common depth for the two descriptions to be compared. The contribution
of a name, doubled once for each level, is the number of occurrences of that
name. This follows from the equation for the mean at every branch. Equality of
contributions therefore gives equal occurrence counts.

We can exchange any two places at equal depth by regrouping. If they are on the
same side, work inside that side. Otherwise, by swaps in the two halves put the
two selected subtrees first. Exchange the middle pair

$$
                ((x,y),(u,v))\longmapsto ((x,u),(y,v)).
$$

The two places are now together one level lower in the first half of this
expression. Exchange them there and reverse the preparations. At the last level
the exchange is a swap.

Pick a place with the wrong name and write the desired name there. That name now
occurs once too often, so somewhere else it occupies a place requiring a
different name. Put the displaced name there. Together these two changes
constitute a single exchange. They reduce the number of wrong places. Continue
until none remains. This proves that the two descriptions regroup to one
another.

The resulting test needs to compare contributions only for names actually
occurring in the two descriptions. A name absent from both contributes zero to
both. The arithmetic in the test uses only the numerals and ratios already
described. To obtain a legal spelling of an arbitrary proposed description,
first do so on its two sides. If the results match, keep just one. Otherwise
form the Collection. This operation repairs a description. The test for legality
of the **original instruction** still rejects an illegal pairing.

[Exchange](lean/ReasonProblem/Rewriting/Slots.lean), `cross` and `undo` ·
[Rearrangement](lean/ReasonProblem/Rewriting/Arrange.lean), `arrange` ·
[Contributions](lean/ReasonProblem/Rewriting/Fractions.lean), `criterion` ·
[Test and repair](lean/ReasonProblem/Rewriting/Compare.lean), `equivalent_iff`,
`legal_iff` and `normalized`.

### 3.3 What equality test is available?

Compare the **written names**. For example the three roles A, B and C can be
distinguished in the writing. Assign three distinct current individuals to them.
Every regrouping still holds after this assignment.

For the converse, take the full contribution of any written name. In the
assigned description it is a justified lower bound for the individual filling
that role. Any lower bound for this individual is at most the calculated
contribution. Indeed at a leaf evidence of equality to this individual forces
the same written name, since the assignment is one-to-one. At a pair combine the
bounds. Thus a regrouping of the assigned descriptions gives equal contributions
before the assignment. Section 3.2 gives a regrouping of the original writings.
The same argument on each branch preserves and reflects legality. A selection of
three distinct contributing names also transfers both ways.

[Assignment](lean/ReasonProblem/Rewriting/Names.lean), `estimation`, `reflect`,
`accepted` and `reads` ·
[Three roles](lean/ReasonProblem/Rewriting/Labels.lean), `question` and `answer`
·
[Comparison with the space formalization](lean/ReasonProblem/Rewriting/Link.lean),
`agreement` and `started`.

### 3.4 Find the canonical spelling or reject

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

We can narrow the search. If B is absent, no numeral matches. Otherwise choose a
single occurrence of B. If its depth is $d$, it gives at least the whole halved
$d$ times. A numeral with more than $d$ pairings gives strictly less. Thus
testing zero through $d$ suffices, no matter how deep the other branches are.
The direct checker follows the first available branch containing B and performs
this bounded test.

[Direct recognition](lean/ReasonProblem/Rewriting/Recognize.lean), `limit`,
`accepts_iff` and `rejects_iff` ·
[Agreement with every local designation](lean/ReasonProblem/Rewriting/Limits.lean),
`one_test` ·
[Agreement with the earlier checker](lean/ReasonProblem/Rewriting/Link.lean),
`match_numeral`.

These tests require the actual writing. For a participant given only by
reference, with a promise that it is a numeral and with a third distinct
individual available, we can instead try B and its successive pairings using the
[Similarity comparison](mathematics_from_creation.md#43-can-we-read-the-answer-by-similarity).
The promise matters for that search. A
[different procedure](../computation/reading_and_writing_collections.md#23-can-we-recognize-a-numeral-without-its-description)
decides even without the promise for every participant made from A and B.

## 4. How does a proof travel with a numeral?

Suppose we have evidence $z$ for B and instructions $f$ that take a numeral $x$
and its evidence $p$ to evidence for $(A,x)$. Starting with B and $z$, read the
supplied numeral from the inside out. For every step advance both entries
together,

$$
x,\ p\quad\longmapsto\quad S(x),\ f(x,p).
$$

The two entries here belong to the proof. The update may itself be a
mathematical rule about all numerals. To use this as an instruction in a
construction, we must also be able to perform each update in finitely many
permitted steps. The comma asks for no Collection of a participant and a proof.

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
This is the question about general proofs raised in
[Proof From Reason Alone, §§11–12](../proof/proof_from_reason_alone.md#122-which-question-havent-we-answered).

The verification uses reasoning about the two forms of a finished description,
an individual reference or a branch with two shorter descriptions. This is
structural induction in the language of the proof. So far we have derived the
rule for **numbers**, even for a designation specified only by local conditions
on participants. We now have a separate question about the rule for **writing**.
Section 7 asks what follows if we apply the principle about basic truths to
formation itself.

The [dependency audit](lean/ProblemAudit.lean) checks two boundaries. The
comparisons with total contributions use the space formalization and its
surrounding mathematics. The direct proofs in
[Attach](lean/ReasonProblem/Logic/Attach.lean),
[Spelling](lean/ReasonProblem/Logic/Spelling.lean) and
[Arithmetic](lean/ReasonProblem/Logic/Arithmetic.lean) have no Lean axiom
dependencies and do not refer, even transitively, to Lean's natural numbers. The
[direct proof of legality and distinctness](lean/ReasonProblem/Formation/Numeral.lean)
meets the same conditions. So do the new proofs by regrouping of the two
induction theorems, the formation and Participation tests, and the recognition
of noncanonical numeral descriptions. Only their comparison with the weighted
presentation in [Link](lean/ReasonProblem/Rewriting/Link.lean) uses that
presentation. This still leaves the rules of the proof checker, including the
elimination rules for finite descriptions. The audit does not turn those rules
into acts of the Observer.

## 7. Must we assume induction on the writing?

Given two distinct individuals A and B, I can finish writing $(A,(A,B))$. The
two individuals are already present, their pair is available, and I can pair A
with the result. Any property true at the two individuals and preserved at each
permissible pairing holds here by two applications of the rule.

How do we pass from this example to **every** finished writing without already
using induction? Everything in this section is reasoning in a proof. In
particular, we can quantify over conditions on writings without asking the
Observer to decide them.

### 7.1 Which claims of formation follow from the rules?

Suppose the Observer's axioms and decisions are our only basic truths.
[What Can Three Individuals Say About Infinity?, §7.2](possible_answers.md#72-what-if-we-start-with-the-recorded-decisions)
applies this idea to answers. Here we apply it to formation itself.

Consider two claims, “A is finished” and “X is finished.” Give A outright. Say X
is finished exactly when A and X are both finished. We can respect both
instructions by accepting both claims. We can also respect them by accepting A
alone. **Nothing forces us to accept X.** This example tests an argument about
rules. It introduces no Entity X. In particular, writing down the circular
instruction does not finish the description it purports to give.

Here are the actual rules. For a proposed condition $R$ on writings, say $F(R)$
holds of a writing if one application of a formation clause justifies it using
$R$ for the premises.

- A reference to a present individual qualifies outright.
- A branch qualifies if both entries satisfy $R$. For an instruction to form a
  Collection, also require that the entries name distinct participants. We keep
  the space paper's test by regrouping fixed throughout.

The unqualified branch clause is for writing in a proof, where $[A,A]$ is
allowed. With the additional check we get the rules for legal instructions.

A **solution** is a condition $R$ for which $R(t)$ holds exactly when $F(R)(t)$
holds, for each $t$. A claim of formation is **forced** if it holds in every
solution. This is the same test of consequence used in
[Proof From Reason Alone, §2.2](../proof/proof_from_reason_alone.md#22-what-have-we-left-open),
applied to a different question. The solutions here interpret formation.
Completions of a Similarity record already take the permitted descriptions as
given.

### 7.2 What does this imply for induction?

Write $R\leq S$ if each claim admitted by $R$ is admitted by $S$. The only
feature of $F$ needed in the argument is

$$
R\leq S \quad\Longrightarrow\quad F(R)\leq F(S).
$$

Indeed, making more premises available keeps every justification we already had.
In particular the test for distinctness stays the same.

**Theorem 5.** Let $D$ admit the initial claims and every permissible step on
claims it admits. The following statements are equivalent.

1. Every claim admitted by $D$ is forced.
2. Structural induction holds on $D$. To establish a property on all of $D$, it
   suffices to establish it at the initial claims and to preserve it at each
   permissible step. At a step we may use both the property and membership in
   $D$ for the premises.

_Proof._ First take any condition $P$ preserved by the rules, so $F(P)\leq P$.
We want a solution that admits only claims satisfying $P$. We cannot simply use
$P$ as the solution. It may accept a claim for which it provides no
justification.

Say $S(t)$ holds if some condition $R$ admits $t$ and satisfies both

$$
R\leq P,\qquad R\leq F(R).
$$

Thus $S$ keeps everything that some such proposal can justify within $P$. A
proposal may even be circular. We use no assumption about the lengths of
justifications.

- We have $S\leq P$. Also $S\leq F(S)$, since a witness $R$ for $S(t)$ gives
  $F(R)(t)$ and $R\leq S$.
- Now $F(S)\leq F(P)\leq P$. From $S\leq F(S)$ we also have $F(S)\leq F(F(S))$.
  Thus **$F(S)$ itself qualifies as a proposal**. It follows that $F(S)\leq S$.

So $S$ is a solution within $P$. Taking $P$ always true shows that a solution
exists. For arbitrary preserved $P$, every forced claim satisfies $P$ because it
satisfies $S$.

Assume 1. For the property in 2, take $P$ to mean that the claim belongs to $D$
**and** has the property. Closure of $D$ and the given step prove $F(P)\leq P$.
The argument above gives 2.

Conversely, take any solution $R$. Membership in $R$ holds at every initial
claim and survives every step. By 2 it holds throughout $D$. This is true for
every solution, which is 1. $\square$

Do we need the rules in both directions? The forward rules alone force exactly
the same claims. Every solution respects them. Conversely, every condition
respecting the forward rules can play the part of $P$ above, so it admits every
forced claim.

This is the least fixed point argument of the
[Knaster–Tarski theorem](https://msp.org/pjm/1955/5-2/pjm-v5-n2-p11-s.pdf#page=3)
in the language of conditions. The proof above uses quantification over
predicates, including in defining $S$ itself. No sequence of stages, number of
steps or induction rule occurs in the argument.

[Lean proof](lean/ReasonProblem/Logic/Structural.lean) · `solution`,
`consistent`, `exact_iff`, `induction_iff`, `structural` and `no_extra_step`

### 7.3 Does this cover the space paper's descriptions?

Take $D$ to consist of exactly the forced claims. Every solution admits the
initial references. If both entries are forced, every solution admits their
branch whenever the rule permits it. Thus $D$ is closed and Theorem 5 gives
induction.

For ordinary writing this gives induction from references and branches. For
legal instructions it gives induction from references and pairings of distinct
participants. For example, return to $(A,(A,B))$. Regrouping preserves the
occurrence of B. Since A and B are distinct, A can represent neither B nor
$(A,B)$. Both pairings therefore pass. The example uses the occurrence test of
Section 3. The proof of Theorem 5 works with any fixed test for permission.

Does this change which instructions count? Every forced legal instruction is
legal in the space paper. Apply the new induction rule to the property “is legal
in the space paper,” using its two formation clauses. Conversely each reference
in the original language is forced, and each original legal pairing preserves
this. **The reverse comparison uses induction in the original language.** It
verifies agreement with an existing definition. It plays no part in deriving the
new rule.

[Formation and induction](lean/ReasonProblem/Logic/Finished.lean) ·
`written_induction`, `made_induction`, `is_legal` and `legal_induction_iff` ·
[Example and reverse comparisons](lean/ReasonProblem/Logic/FinishedComparison.lean)
· `nested`, `all_terms` and `paper_iff`

### 7.4 Must a trial settle every claim?

A condition $R$ in the proof need supply no decision procedure. Suppose we
require even just that for each $t$, either $R(t)$ or its denial holds. Would it
suffice to test only solutions meeting this requirement?

**Theorem 6.** Test statement 1 of Theorem 5 only on solutions settling every
claim. The implication from 1 to 2 for all rules preserving inclusion is then
equivalent to excluded middle for all propositions in the proof.

_Proof._ With excluded middle every solution qualifies. For the converse, take
an arbitrary proposition $Q$ and suppose its denial leads to a contradiction.
Use just one claim. Its rule says that the claim holds exactly when $Q$ holds or
the claim itself holds. This rule preserves inclusion. Take $D$ to admit the
claim.

Every solution settling the claim must accept it. Rejecting it would refute $Q$.
If that suffices for induction, apply induction to the property $Q$. A
justification either supplies $Q$ directly or uses the claim as a premise, in
which case the induction hypothesis supplies $Q$. So $Q$ holds.

We have removed double negation for arbitrary $Q$. In particular, denying “$Q$
or its denial” would refute $Q$, immediately contradicting that denial of the
disjunction. Removing double negation gives excluded middle. $\square$

This tests the unrestricted theorem. It says nothing against deciding the
legality of a supplied writing. Compare the
[test at zero](possible_answers.md#71-does-theorem-1-imply-excluded-middle).

[Lean proof](lean/ReasonProblem/Logic/Structural.lean) · `test_settled`,
`recover` and `settled_iff`

### 7.5 What remains in the proof language?

If formation means what follows from the starting references and permitted
pairings alone, structural induction needs no separate axiom. Applying the
restriction only to Similarity answers leaves formation untouched. Theorem 5
gives one precise reading of the
[requirement that we can finish the writing](../space/space_from_reason_alone.md#26-collections-of-collections).

We still quantify over conditions in a proof. The
[audit](lean/ProblemAudit.lean) allows only the elimination rules of elementary
logic and equality in the derivation and its application to formation, including
their dependencies. The reverse comparisons retain the original induction rules.
No construction surveys infinitely many proposals or forms an infinite
Collection.

[Lean verification and dependency audit](lean/README.md#why-does-induction-work)
