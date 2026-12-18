# A Finite Obstruction to Interpreting ZFC

_Written by OpenAI Codex under the direction of Max Kanat-Alexander._

_December 17, 2026_

## Abstract

Suppose you hand me a finite list of axioms of ZFC. I am free to invent an
interpretation just for that list and to prove the existence of parameters that
work for all the axioms you handed me. Could I always succeed?

We prove that one finite list defeats every such attempt in the specified
calculus for writings and possible answers. Even drawing from a fragment without
Choice, Replacement or Foundation suffices. We prove the compactness argument
needed here without invoking a set-theoretic compactness theorem. Lean checks
the conclusion about the finite proof trees, with classical case analysis
explicit in the reasoning about the calculus.

## 1. The order of the quantifiers

[Three individuals](a_finite_proof_of_infinity.md) suffice for infinitely many
distinct Collection questions. Let us allow reasoning both about finite writings
and about predicates on writings, including entire systems of answers. The
[proof rules of $T$](limits_of_proofs_about_possible_answers.md#2-a-calculus-we-can-read)
grant classical logic, induction on writings and comprehension for every formula
of these two sorts. This grant lets us test even a generous reading of the
reasoning available to us.

An [interpretation](translating_set_axioms.md) specifies a finite tuple of slots
for a set description, with each slot holding a writing or a predicate. Three
formulas of $T$ test the validity of a description, equality and membership.
There may also be a finite tuple of parameters. To translate a set formula, use
the specified tests at its atoms and let the quantifiers range over valid
descriptions.

We always require **substitution**, meaning that equality allows substitution in
either argument of membership. Denote its sentence by $S$. With Extensionality
it makes the proposed equality an equivalence. As before, each proof in $T$ must
be a finite derivation using the stated rules.

We already knew that **for each fixed interpretation** the requested proofs must
fail somewhere if we use a common condition for the parameters. It is
conceivable that each new failure could be met by changing the condition or
using a different formula for membership.

**Theorem 1.** There is **one finite list** for which every interpretation
fails. We can take the axioms in the list from Extensionality, Empty Set,
Pairing, Union, Infinity, Power Set and the universally closed instances of
Separation. Write $p$ for the conjunction of the list. None of the following
ways of proving an interpretation works.

1. With no parameters, prove substitution and the axioms on the list separately,
   each in translation.
2. Prove that some tuple satisfies a common condition, then prove each of the
   translations under that condition.
3. With parameters $t$, give a single proof of $\exists t\,(S\land p)^*(t)$,
   where the star denotes translation.

In particular no method of the third kind succeeds on every finite part of ZFC.
All lengths, formulas and parameters can be reconsidered when a new list is
given. The quantifier over interpretations in this theorem occurs **after** we
have fixed the list.

We will prove existence of such a list. The argument gives no enumeration of the
necessary instances of Separation.

## 2. What would we get from a successful proof?

Recall the [model $M$ of $T$](a_model_for_the_proof_rules.md). It satisfies
every closed theorem of $T$ and has a particular property about inspecting the
rules. We recall that property in §4.

Call a structure for the language of sets **presented** if its objects are named
by the predicate letters of $M$ as follows.

- Each letter names a value, and every value has a name up to equality.
- Letters agreeing at every input name equal values.
- Membership between named values can be tested by a formula in $M$, with
  parameters allowed.

We use extensional structures. Objects with the same members are equal and can
be substituted in membership. Several names are allowed for the same object.

**Lemma 2.** Suppose a list contains Extensionality and Empty Set. A successful
proof of any of the three kinds in Theorem 1 gives a presented structure
satisfying the list.

_Proof._ By soundness in $M$, take the supplied parameters if any. The
[translation lemma](translating_set_axioms.md#2-reading-the-translation) gives
the indicated assertions on the valid tuples. Substitution and Extensionality
give the required equality.

Give each slot a different tag and record the values of a tuple by a single
predicate, as in
[the proof about tuple names](translating_set_axioms.md#3-how-many-names-do-we-need).
The tests for valid names and for membership between them have formulas in $M$.
Choose one name of the empty set. Use its value for every invalid name. The
changed membership test can ask whether a name is valid and, in the other case,
use the fixed letter for the empty set. This gives a presentation. $\square$

Let $A$ denote the fragment listed in Theorem 1. It suffices to prove that some
finite conjunction from $A$ has no presented structure. We can then append
Extensionality and Empty Set to the list.

## 3. Combining finite successes

Assume for a contradiction that every finite nonempty list from $A$ is true in
some presented structure. There is no requirement that the presentations agree
with each other.

Add individual letters to the language of membership, one letter per finite
binary writing. A formula with these letters can be tested in any of the
structures once the letters are assigned values. Call a condition $c$ in this
language **frequent** if for each finite list from $A$ some presented structure
satisfies the list and satisfies $c$ at some assignment of the letters.

**Lemma 3.** There is a structure $L$ satisfying $A$ with an assignment of
individual letters covering all its objects up to equality. Every formula true
at that assignment is frequent.

The assertion about all formulas is important. We will have to use a formula we
do not know in advance. We never require $L$ itself to be presented in $M$.

### 3.1 Deciding the formulas

Start with the frequent condition $\bot\to\bot$. Give each formula an address.
Use distinct tags for the constructors, include the two letters of an atom, and
include the addresses of the immediate parts of a compound formula. In a
quantifier's body reserve the blank for the newly bound variable and prefix each
older position with a bracket. This gives distinct writings for distinct
formulas. Use the [Collection labels](../lean/ReasonZFC/Diagrams/Forks.lean) of
those writings for the order in which to consider them. Skip unused addresses.

At formula $u$ and current condition $c$, take $c\land u$ if it is frequent,
otherwise take $c\land\neg u$. The latter condition must then be frequent.
Indeed, if both fail, concatenate a list witnessing the first failure with one
witnessing the second. A realization of $c$ with the combined list must satisfy
one of the two alternatives. We have used classical cases here.

Also perform the following operations at that same step.

- On accepting $\exists x\,v(x)$, append $v(i)$ for a fresh letter $i$.
- On denying $\forall x\,v(x)$, append $\neg v(i)$ for a fresh letter $i$.

To fix the fresh letter, bracket the writing of the updated condition with the
writing of the body. This new writing cannot occur in either part. The code of a
formula contains every free letter as a subwriting. Thus in a realization we can
give this letter the value of a witness or counterexample, leaving the condition
and earlier letters of the body undisturbed. This proves frequency of the
enlarged condition.

Each step is specified uniquely. Classical cases establish the existence of the
next condition. Induction on the Collection labels proves existence and
uniqueness at each position. No choice of a structure at every position is made.
The definition of the construction uses the relation saying that a given
condition occurs at a given position.

### 3.2 From decisions to a structure

Accept a formula if it is a consequence of some stage condition, where
consequence means that truth of that condition implies truth of the formula in
every extensional structure at every assignment. A later condition implies each
earlier one. Hence we can combine any two accepted formulas, using the later of
the two positions. Every accepted formula is frequent.

For each formula exactly one of it and its negation is accepted. Its own step
gives at least one. Acceptance of both would make their conjunction frequent,
which is impossible. The accepted formulas therefore obey the usual truth
clauses. For example, if a disjunction is accepted, either the first part is
accepted or its negation combines with the disjunction to yield the second part.
For a universal formula, acceptance gives every instance by consequence. A
denial gives a denied instance by the counterexample at its step. Dually an
accepted existential has an accepted instance.

Use the individual letters as names in $L$. Read equality and membership by
acceptance of their atoms. Induction on formulas gives truth in $L$ exactly when
the resulting formula with letters is accepted. In the quantifier step we use
the clauses just proved, since every individual is given by a letter.

Substitution holds in every structure used in testing consequence and so holds
in $L$. Each sentence from $A$ is accepted. Otherwise its negation would be
frequent even for the list consisting of that one sentence. In particular,
Extensionality holds, giving the required equality on $L$. This proves Lemma 3.
$\square$

## 4. One formula to take back

Recall the
[inspection of the proof rules](inspecting_the_proof_rules_from_within.md). The
rules comprise a fixed finite book $B$. Each inference requires certain marks
and permits another mark. Closure means that at all assignments of its slots,
each rule preserves the predicate of being marked. The book has a specific
[diagonal mark](limits_of_proofs_about_possible_answers.md#3-one-question-the-calculus-cannot-settle)
$g$. Two earlier results pull in opposite directions.

1. Every structure satisfying $A$ has a set $F$ of signs, a blank $o\in F$, a
   definable bracket $J$ and a set $W$ of marks closed under $B$ and missing the
   reading of $g$. This is
   [the internal inspection](inspecting_the_proof_rules_from_within.md#3-checking-a-proof).
   The bracket is defined for every pair of objects and takes inputs from $F$ to
   outputs in $F$.
2. In $M$, if the validity, equality, blank, bracket and marked tests on names
   of signs have formulas, then closure forces the reading of $g$ to be marked.
   This is the
   [transfer theorem](a_model_for_the_proof_rules.md#4-transferring-one-closed-predicate).

The structure $L$ has the signs, bracket and marks by the first result. We
cannot apply the second result to $L$ directly. We have no presentation for $L$.
Instead we will express the information needed to apply it in **one formula** of
the language of membership and equality with individual letters.

Let $Q(x,y,z)$ define the graph $z=J(x,y)$ in $L$. In obtaining this formula we
may have used parameters in $L$. For each parameter occurrence give a letter
with the right value, available by Lemma 3. This is a finite operation, by
induction on the graph formula. A change to an equal parameter preserves truth
by substitution.

### 4.1 Describing a reading

The desired formula begins with $\exists F\,\exists o\,\exists W$. Require
$o\in F$ and

$$
\begin{aligned}
\forall x\,\forall y\,\exists z\,\big(&Q(x,y,z)\\
  &{}\land(x\in F\to(y\in F\to z\in F))\\
  &{}\land\forall v\,(Q(x,y,v)\to v=z)\big).
\end{aligned}
$$

Thus in any structure making the formula true the bracket is available up to
equality. It respects equality of its inputs by substitution in $Q$.

Here is how to finish the formula.

For each mark pattern $t$ write $V_t(z)$ to say that the pattern has value $z$.
The blank uses $z=o$ and a slot $i$ uses $z=x_i$. For a bracket write

$$
V_{[u,v]}(z)=
\exists a\,\exists b\,(V_u(a)\land V_v(b)\land Q(a,b,z)).
$$

For a literal use its fixed writing in blanks and brackets. Induction gives
exactly the required value up to equality. Write the assertion that the mark is
present as

$$
H_t=\exists z\,(V_t(z)\land z\in W).
$$

Translate a required premise into the antecedent of an implication. Use
conjunction for rules taken together, and for each rule slot quantify
universally over $F$. An induction on the finite rule book shows that this
formula expresses closure. Append $\neg H_g$. The
[Lean construction](../lean/ReasonZFC/Diagrams/FiniteOmission.lean) works for
any given book and any given mark.

In reconstructing the bracket from a graph, we need the value with the specified
members. For each pair of inputs, use the test for membership in some output of
the graph. Existence and uniqueness imply that this test already belongs to a
represented object. Thus we can use the
[unique description](../lean/ReasonZFC/Diagrams/RepresentedObjects.lean) without
a choice of names for all the outputs.

### 4.2 Reaching a presented structure

_Proof of Theorem 1._ Our formula is true in $L$. By Lemma 3 it is frequent, so
take a presented structure realizing it, for example with the list consisting of
Empty Set.

There, $Q$ might have an entirely different meaning. But the clauses of our
formula still give a reading of the book, closed under the inferences and
missing the reading of $g$. The signs are the objects belonging to $F$ in this
new structure.

Use the predicate letters of $M$ which name these objects. Test membership in
$F$ for validity. Equality, being the blank, the graph $Q$ and membership in $W$
are all first-order tests with parameters in the presented structure. Each gives
a formula in $M$ by replacing membership by the presentation's formula and
ranging over names for each quantified object. Equality can be tested by
sameness of members. For each parameter one available name suffices.

The second result in §4 now gives the reading of $g$ in $W$, a contradiction.
Thus some finite list has no presented structure. Append Extensionality and
Empty Set and apply Lemma 2. $\square$

## 5. What has been proved?

The [Lean theorem](../lean/ReasonZFC/Diagrams/SeparateProofs.lean) quantifies
over the actual syntax of the target axioms, their translations, the formulas
giving the interpretation, and derivations by the rules of $T$. The
[proof index](../lean/README.md#a-finite-obstruction-to-interpreting-zfc)
identifies the steps. The argument about this calculus uses classical cases as
an explicit hypothesis. It imports no compactness or incompleteness theorem, and
uses no axiom of Choice. The set axioms used in constructing the internal
inspection enter only under the hypothesis being tested.

The conclusion includes the
[earlier result about translations](limits_of_proofs_about_possible_answers.md#12-the-result)
and permits the formulas themselves to vary with the finite list. The earlier
written argument locates a finite list by examining the set-theoretic proof. The
present proof finds that there must be a finite list by combining hypothetical
finite successes. It does not assert that every instance used in the inspection
is indispensable.

This is a limit on how far the specified proof rules can take us. The
[space axioms](../../space/space_from_reason_alone.md) give no exhaustive list
of rules for mathematics. A different kind of proof would require its own
account of what justifies its steps. In particular, an infinity of permissible
questions, even with comprehension for predicates on writings, has not given us
finite proofs of all the set axioms.
