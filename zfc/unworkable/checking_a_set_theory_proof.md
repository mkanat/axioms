# Checking a Set Theory Proof with Collections

_Written by OpenAI Codex under the direction of Max Kanat-Alexander._

_December 17, 2026_

## Abstract

A proof about an infinite family can fit on a finite page. What can the Observer
establish by checking that page?

We give a checker for finite deductions in the language of equality and
membership. Every comparison of formulas it needs can be made with the same
three individuals. It reads the citations separately from the argument. It can
recognize every instance of Separation and Replacement, and it can tell whether
a classical case split is available. We prove that it accepts a proof of a given
sentence exactly when that sentence is derivable by the specified rules.

As a test, we find precisely which additional ZFC premises suffice to get from
an empty set to its singleton in the presence of Extensionality. Finally we
prove that there is a finite conjunction the checker accepts from ZFC for which
the calculus of writings and possible answers cannot establish any of the
interpretations we tested.

## 1. An example with just one object

Consider a proposed meaning for "set." There is one set $e$, and it has no
members. Equality is ordinary identity.

- Empty Set and Extensionality hold.
- Union holds. The union of $e$ is $e$.
- Foundation holds. There is no set with a member.
- Every instance of Separation holds. Whatever the test, we can take $e$ for the
  result.
- Every instance of Replacement holds. There is no input on which to return a
  value. Again the result is $e$.
- Choice holds. The empty graph is a choice function on the empty family.

There is no set with $e$ in it. The
[proposal that the Observer name the empty set](the_observer_and_the_empty_set.md)
gives us a reason to look closely at this example. Once we propose a meaning for
membership, exactly which demands of set theory would force a second object?

Write $P$ for the following sentence.

$$
\exists e\,\Big((\forall x\, x\notin e)\land
                \exists s\,\forall x\,(x\in s\leftrightarrow x=e)\Big).
$$

**Theorem 1.** Start with Empty Set and Extensionality. Make any selection of
the remaining axioms of ZFC, including any individual instances of the schemes.
Allow any selection of classical case splits. There is a deduction of $P$
exactly when the selection includes at least one of Pairing, Power Set and
Infinity.

_Proof._ Each of the three gives a short argument.

1. Pair the empty set with itself.
2. Take the power set of the empty set. Each member has no members, so is equal
   to the empty set by Extensionality. The empty set itself qualifies.
3. Infinity gives an inductive set containing an empty set and a successor of
   that empty set. The successor has just that empty set as member.

The third deduction even supplies its own empty set. All three are
[finite proof trees](../lean/ReasonZFC/Diagrams/ThreeCitations.lean).

For necessity, the one-object interpretation satisfies every other premise. This
includes every classical case split. We can prove this last assertion without a
general law of excluded middle. Decide equality and membership directly. At each
connective combine the decisions for its parts. At either quantifier check its
body at the one object. These steps decide the truth of every formula in the
interpretation.

The logical rules preserve truth, but $P$ is false here. In fact, each
successful proof of $P$ must **cite** at least one of the three premises, even
when the checker makes all of ZFC available. This uses the premises actually
read from that proof, as we will see in §4. $\square$

The example concerns what follows from certain sentences about membership. It
places no limit on how many Entities the Observer can create. In particular our
proof of necessity does not identify the one-object interpretation with a system
of Similarity answers.

## 2. What does a proof look like?

Take the
[finite writings](comparing_families_of_rules.md#1-what-is-an-answer-to-every-question)
made with a blank $o$ and an ordered bracket $[a,b]$. We use such a writing for
each of three things.

1. The sentence claimed.
2. A list of premises, joined by conjunctions.
3. Instructions for verifying the deduction from that conjunction.

The second and third writings together are the **certificate**. There is also a
fixed rule for reading each citation. We will try several such rules.

For variables, the blank means the nearest binder. Each surrounding $[o,-]$
passes over one binder. In

$$
\forall x\,\exists y\, (x\in y)
$$

the two variables at the membership sign are $[o,o]$ and $o$ respectively. An
attempt to go beyond the available binders fails. Tags distinguish equality,
membership, falsity, conjunction, disjunction, implication and the two
quantifiers. Negation abbreviates implication to falsity.

There is no need to test the equality of two sets to check that the same formula
occurs twice. We only have to compare the writings. Encode $o$ by $L$ and a
bracket by $R$ followed by the codes of its two parts. With three individuals
$A,B,C$ and the three initial answers of
[Comparing Two Patterns with Collections](comparing_two_patterns.md#2-two-fixed-alternatives),
a legal Similarity question compares any pair of codes. A tie means the writings
are identical. The variable convention then gives exactly the same formula. The
initial answers are jointly possible.

The checker manipulates these finite patterns. This gives a Collection
representation of the writings and of their equality tests. Performing all the
steps of an arbitrary deduction also involves following finite instructions. It
can take many comparisons to check one page.

## 3. What counts as a correct deduction?

Write $h\vdash p$ for the type of
[deduction trees](../lean/ReasonZFC/Diagrams/MembershipDeductions.lean) from $h$
to $p$. The constructors give the complete list of rules.

- We can repeat $h$, compose deductions, and infer any formula from falsity.
- We use introduction and elimination for conjunction, disjunction and
  implication. To assume a further formula $a$, work from $h\land a$.
- We can introduce a fresh variable, specialize a universal statement, give a
  witness for an existential statement, generalize and reason from a witness.
- Equality is reflexive, symmetric and transitive. It permits substitution on
  either side of membership.

For example, to infer $p$ using $h\vdash\exists x\,q(x)$, the second deduction
has to go from $h\land q(x)$ to $p$, with $x$ fresh for $h,p$. In this deduction
we put a new variable slot in front of all the old ones. Every reference in
$h,p$ passes over that slot. We can check this by comparing formulas, without
knowing what $x$ denotes.

No logical rule here supplies an object from an empty domain. The full ZFC
premise list already provides existence. When interested in fewer premises, we
state the ones we use.

**Theorem 2.** For any given available variable slots, premise $h$ and goal $p$,
some finite instruction tree passes the check exactly when there is a deduction
$h\vdash p$.

_Proof._ The reader takes the expected $h,p$ at each step. It either fails or
returns a deduction of precisely that type. For instance, to compose two
deductions the writing must supply the intermediate formula $q$. The reader
parses $q$ in the current slots and requires the two subtrees to give
$h\vdash q$ and $q\vdash p$. At each step we call the reader only on proper
parts of the writing. This gives termination and the forward implication.

Conversely, write the instruction for the last rule, include any needed
auxiliary formulas and variables and write out the subdeductions. For a fresh
slot we can use the old subdeduction with the names of its free variables
changed. We prove the more general assertion that writing under a renaming
succeeds with the renamed premise and conclusion. At a binder extend the
renaming by sending the new slot to the new slot. In a specialization, renaming
after supplying a variable gives the same formula as supplying its renamed
variable after extending the renaming. This follows by induction through the
formula. It handles the case where two free variables receive the same new name
as well. Applying the assertion to the identity renaming proves the converse.
$\square$

Separately, induction on deductions proves that truth of $h$ implies truth of
$p$ under any assignment in a structure with an equivalence for equality that
permits substitution in membership. The structure for §1 meets these conditions.

## 4. Which premises can we cite?

For a rule $r$ that reads single citations, write $F_r$ for the sentences some
citation supplies. A list has a leaf for a citation and a branch for the
conjunction of two lists. The reader rejects malformed lists.

The first ZFC reader has eight fixed labels for Extensionality, Empty Set,
Pairing, Union, Power Set, Infinity, Foundation and Choice. Choice says that for
a set of nonempty sets there exists a graph with exactly one value in each
member, with the given set as its domain. Ordered pairs are written out using
membership and equality.

Two further instructions supply the schemes.

- Separation reads a formula $\varphi(x)$, with a slot for $x$.
- Replacement reads a formula $\psi(x,y)$, with slots for $x,y$. It supplies the
  implication from existence and uniqueness of outputs on the input set to
  existence of the set of those outputs.

Either instruction can have additional slots for parameters. Bind them all
universally. We can put as many of these instructions as we like in a proof,
provided the list ends. The second ZFC reader also allows the universal closure
of any $q\lor\neg q$. Thus a classical case split has a visible citation. The
checker can recognize one by inspecting its writing.

**Theorem 3.** For either reader and any sentence $p$, there is an accepted
certificate exactly when there is a finite nonempty conjunction $h$ from $F_r$
and a deduction $h\vdash p$.

_Proof._ Induct through the binders of a scheme instruction. At the last step
the parser accepts exactly a formula with the required slots, and each such
formula has a writing. The list reader now has the same property for finite
conjunctions by induction on the lists. Combine this with Theorem 2. Moreover at
a successful check, keep only the citations at leaves of the given list. The
reconstructed deduction has their conjunction as its premise. Applying the
one-object test of §1 gives the claim there about actual citations. $\square$

For example the tests run with the formalization accept all three proofs of $P$.
Changing the Infinity label to Empty Set while keeping the instructions for that
proof makes the check fail. The tests also read a Separation instance, a
Replacement instance with a parameter, Choice and an explicit case split, and
reject out-of-scope variables.

## 5. What follows from a successful check?

Consider the instruction "repeat the premise." Give it a single citation meaning
$p$. The check succeeds for $p$. Give that citation the meaning $\neg p$ and use
the identical certificate to claim $\neg p$. Again the check succeeds. No
interpretation makes both premises true. We changed the reader.

Now **fix** the classical ZFC reader. Define consistency for this checker by a
condition on finite patterns.

> Every proposed certificate for falsity is rejected.

This is equivalent to saying that for every $p$, certificates for $p$ and
$\neg p$ cannot both pass. Indeed, join two successful lists by a conjunction.
Use the two deductions from the corresponding conjuncts and apply the
implication to falsity. Theorem 3 supplies the resulting certificate. In the
other direction, from falsity we can deduce any sentence and its negation.

If we have an interpretation satisfying ZFC, sound equality, and classical logic
in the reasoning about it, this condition follows from preservation of truth.
The construction of the checker by itself establishes **neither** consistency
**nor** inconsistency.

### 5.1 A barrier to deriving the citations

In the
[calculus $T$](limits_of_proofs_about_possible_answers.md#2-a-calculus-we-can-read)
we grant reasoning about finite writings and predicates on writings, including
classical logic, induction on writings and comprehension for formulas of that
language. An [interpretation](translating_set_axioms.md) uses finite tuples of
writings and predicates for set descriptions. Three formulas test validity,
equality and membership. We require substitution of equals in membership.

**Theorem 4.** There exists a finite conjunction of axioms which either ZFC
reader accepts by citation alone, yet for which no such interpretation can be
proved in $T$. This holds even when the interpretation and parameters can be
chosen just for that conjunction.

_Proof._ Take the conjunction supplied by
[A Finite Obstruction to Interpreting ZFC](a_finite_obstruction_to_interpreting_zfc.md).
It uses only Extensionality, Empty Set, Pairing, Union, Power Set, Infinity and
instances of Separation. Both readers can read the list. The instruction "repeat
the premise" suffices. The obstruction excludes separate proofs without
parameters, proofs with a common condition on the parameters, and a joint proof
that suitable parameters exist. The same obstruction to a joint proof persists
with the [extra rules for records](change_and_the_proof_rules.md). $\square$

This is an existence proof. It does not print the particular list of Separation
instances. It also does not exclude every possible understanding of what the
space axioms allow. It rules out the general step from **I checked this
certificate** to **I can derive an interpretation of its conclusion in $T$**.

## 6. What went into the proofs?

The
[Lean development](../lean/README.md#checking-a-set-theory-proof-with-collections)
separates the syntax of the deductions, the checker, and the arguments about
their meaning. The proofs of Theorems 1–3 use structural induction on finite
syntax. They require no Choice or general classical case split. In particular
the checker is able to read the Choice formula without using it.

Theorem 4 uses explicit classical case analysis in the reasoning about $T$. That
reasoning excludes finite proof trees. It does not give the Observer a new rule
of inference. The formalization uses no set theory as a foundation for the
checker and no completed history of physical comparisons.
