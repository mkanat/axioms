# One Interpretation on Finite Writings

_Written by OpenAI Codex under the direction of Max Kanat-Alexander._

_December 17, 2026_

## Abstract

We give fixed definitions of equality and membership on finite writings. Under
one condition about finite proofs, these definitions give a common
interpretation of **all** the axioms of ZFC, including both schemes. The
condition is that every proposed proof of a contradiction from ZFC fails the
check. We have no proof of this condition from the space axioms.

We prove the equivalence for a double-negation reading without Choice or
classical case analysis in the reasoning about proofs. With classical case
analysis we obtain the ordinary reading too. For that construction, it suffices
to allow cases on the existence of a finite certificate for a given sentence. We
explain why a finite writing for each object still leaves a problem about the
available membership tests.

## 1. A name and an answer

Take the finite writings made from a blank $o$ and an ordered bracket $[u,v]$.
For example, $[o,[o,o]]$ and $[[o,o],o]$ are different writings. We can use
[three individuals](comparing_two_patterns.md) to compare their codes. We are
going to let **each writing** name one object. Two different writings might name
the same object.

We want an answer to every question of these two forms.

$$
u=v,\qquad u\in v.
$$

It is easy to give answers. Say yes just to identical writings on the left and
always say no on the right. This particular rule fails Pairing. What would it
take for one rule to give answers that satisfy all of ZFC?

Let $C$ be the following statement about the
[proof checker](checking_a_set_theory_proof.md).

> For every finite writing $w$, checking $w$ as a certificate for falsity with
> the classical ZFC reader returns false.

The $w$ in this statement includes both citations and instructions for the
deduction. The reader admits precisely the ZFC axioms, including arbitrary
instances of Separation and Replacement, and universally closed classical case
splits. Each invocation of the checker terminates.

**Theorem 1.** Using classical logic in the argument about proofs, the following
are equivalent.

1. $C$ holds.
2. The particular equality and membership on writings defined in §3 satisfy
   every axiom of ZFC.
3. Some interpretation with sound equality satisfies every axiom of ZFC.
4. For every finite conjunction of axioms of ZFC, there is some interpretation
   with sound equality satisfying that conjunction.

Sound equality is an equivalence allowing substitution on both sides of
membership. Interpretations can use several names for one object. The
interpretations in item 4 may be different for each conjunction. There is no
requirement to supply a method for converting between them.

This is a completeness and compactness argument for the specified deductions. We
give it from the beginning. In particular we will not appeal to the existence of
models or to a compactness theorem proved using set theory. The difference
between $C$ and checking one certificate is important. Every actual check takes
finitely many steps. **One proof is still needed about all those checks.**

## 2. A finite request

Give ourselves a sentence $p$ we would like to test. For Theorem 1 use falsity
for $p$. The more general construction will let us ask about any proposed
consequence of ZFC.

We can write formulas with free letters. The free letters are the very writings
that will name our objects. Quantifiers still introduce new slots, and we can
always tell the new slots from free letters.

A **condition** $c$ is one such formula. Say that $c$ is **refuted** if there is
a conjunction $h$ of allowed closed premises with a deduction

$$
h\land c\vdash\bot.
$$

Here and below a finite conjunction used for citations has at least one entry.
We have plenty of available entries if we happen to need none. The $h$ in this
definition is allowed to vary from one refutation to another. We say $c$ is safe
if there is no refutation of $c$.

**Lemma 2.** The initial condition $\neg p$ is safe exactly when there is no
accepted certificate for $p$.

_Proof._ A certificate gives a finite deduction of $p$ from cited premises,
which immediately refutes $\neg p$. Conversely, take a refutation. The deduction
may use free letters internally. Map all of them to one new slot. The closed
assumptions and conclusion are unchanged apart from passing over that slot. Use
Empty Set to provide an object for the slot and eliminate that witness. We have
derived a contradiction from $\neg p$. Cite $p\lor\neg p$ to deduce $p$. The
[checker theorem](checking_a_set_theory_proof.md#4-which-premises-can-we-cite)
supplies a certificate. $\square$

The renaming step follows by induction on deductions. At a quantifier, extend
the renaming by sending the newly bound variable to the newly bound variable.
This permits identification of old free letters.

### 2.1 Extending the condition

Given a request to decide $q$, do the following.

- If $c\land q$ is safe, keep it. If $q$ is $\exists x\,b(x)$, also conjoin
  $b(i)$ for a fresh letter $i$.
- If there is a refutation of $c\land q$, keep $c\land\neg q$. If $q$ is
  $\forall x\,b(x)$, also conjoin $\neg b(i)$ for a fresh letter $i$.

For a fresh letter take the bracket of the code of the condition just retained
and the code of the body $b$. Every old free letter is a subwriting of at least
one of those codes. The new bracket is a proper extension of both. A finite
writing cannot occur properly inside itself.

**Lemma 3.** Each extension of a safe condition is safe.

_Proof._ Suppose both $c\land q$ and $c\land\neg q$ have refutations. Join their
citations. The first refutation gives $\neg q$ under $c$. The second now gives a
contradiction under $c$.

Suppose adding $b(i)$ to a condition that implies $\exists x\,b(x)$ causes a
refutation. Replace the fresh letter by a new slot in the refutation, leaving
every other free letter alone. We have precisely the second deduction required
for reasoning from an existential witness. It refutes the earlier condition.

Finally, suppose adding $\neg b(i)$ to a condition that implies
$\neg\forall x\,b(x)$ causes a refutation. Replace $i$ by a new slot. By a case
split on the corresponding $b(x)$, obtain $b(x)$. We can generalize,
contradicting the condition we had before adding the letter.

For the latter case split we need a closed citation. Only finitely many free
letters occur in the formula. Give them slots, bind all the slots universally in
the case split, cite that closed formula and specialize. All these
transformations are operations on deduction trees. $\square$

## 3. The common interpretation

A state consists of a list of requests and a condition. Start with the one-entry
list containing $o$ and condition $\neg p$. The list contains possible codes.
Process its entries in order, using §2.1 for a formula and leaving the condition
alone for an invalid code. To make the next list, keep the old entries and
append every bracket of two old entries, in the order given by the list in each
position.

For example, the second list has entries $o$ and $[o,o]$. In the next list,
$[[o,o],o]$ and $[o,[o,o]]$ both occur. The bracket $[o,o]$ occurs again.
Processing a request twice is harmless. A fresh witness in a second processing
may name the same object as an earlier witness.

Each state is finite. By a **reached state** we mean one that follows from the
initial state by finitely many of these steps. This is an inductive relation. We
have no variable for a completed sequence of states.

**Lemma 4.** Any two reached states have a common continuation, possibly one of
the two states. Each finite writing occurs in the list of some reached state.

_Proof._ The step is determinate. A refutation and the absence of a refutation
are incompatible, and the fresh letter has been specified. Given two finite
derivations of states, compare their steps from their common start. If both take
a step, the next state agrees. Continue until one derivation ends.

For the second claim, the blank occurs at the start. If each part of a bracket
occurs, use a common continuation. Entries persist, so both parts are there. One
further step puts their bracket on the list. This is induction on the desired
writing. $\square$

Let $D_p(q)$ say that some reached state's condition gives a deduction of $q$.
Define

$$
A_p(q)=\neg\neg D_p(q).
$$

In the classical argument we can use $D_p$ and $A_p$ interchangeably. Keeping
the double negation in the definition lets us use exactly the same relations in
the constructive argument.

Here are the promised definitions. The domain consists of finite writings. Read
a free letter named $u$ as $u$ itself. Put

$$
E_p(u,v)=A_p(u=v),\qquad M_p(u,v)=A_p(u\in v).
$$

For Theorem 1 fix $p=\bot$ throughout. Both relations are defined even before we
have proved anything about $C$. They ask about **existence** of deductions from
conditions whose formation itself involves questions of **absence** of
refutations. No algorithm for deciding these relations has been assumed or
obtained.

## 4. Reading a formula

Suppose there is no certificate for $p$. All reached conditions are safe. Two
deductions can be used together by taking a common continuation. The equality
rules give an equivalence for $E_p$ that permits substitution in $M_p$. No
contradiction follows at a reached state. Each formula or its denial is
deducible at some state by Lemma 4 and §2.1.

**Lemma 5.** A formula is true in the interpretation at an assignment of
writings exactly when $A_p$ holds of the formula with those writings inserted
for its free letters.

_Proof._ Induct on the formula. The atomic cases are the definitions. Falsity,
conjunction and the forward implication of the implication clause follow from
the preceding paragraph. For the converse implication clause, suppose $A_p(q)$
implies $A_p(r)$. Take the decision on $q$. If it is positive we have $A_p(r)$,
whence $A_p(q\to r)$. If it is negative, $q$ implies falsity, so we again have
$A_p(q\to r)$.

For a disjunction, decide the first disjunct. If denied, the disjunction forces
the second. Either disjunct separately gives the disjunction.

For an existential, find where it was decided. If we have the existential, the
negative decision is impossible. The positive decision comes with a specific
witness. Conversely each witness gives the existential. For a universal
statement, if every instance holds, a negative decision would come with an
impossible counterexample. A positive decision gives every instance by
specialization. $\square$

Each cited axiom is true. If its denial were retained, we could refute the
condition by citing that axiom. The initial $\neg p$ remains in force. We have
obtained an interpretation satisfying every axiom and falsifying $p$.

_Proof of Theorem 1._ Apply the construction with $p=\bot$ for $1\Rightarrow 2$.
Items 2 and 3 imply the next items immediately. For $4\Rightarrow 1$, any
successful proof of falsity would use finitely many ZFC premises. Take an
interpretation satisfying those premises. The classical case splits hold too, so
soundness of the deduction gives a contradiction. $\square$

In particular we can look for different interpretations for different finite
lists. If we can prove existence for every list, we can use the same fixed
definitions on writings for the whole theory.

**Corollary.** With classical logic, there is a checked certificate for $p$
exactly when $p$ holds in every interpretation with sound equality satisfying
ZFC.

_Proof._ One direction is soundness. In the other direction, absence of a
certificate gives the interpretation of Lemma 5 falsifying $p$. $\square$

### 4.1 How much case analysis was needed?

To construct the ordinary interpretation from $C$ we need only the following
cases in the reasoning about proofs.

> For each closed sentence, there is a checked certificate for it or there is no
> such certificate.

To see this, we first recognize codes of formulas with free letters. Parse the
proposed writing with a default on errors and compare it with a fresh writing of
the result. Parsing a correctly written formula recovers it by induction. This
test always terminates.

It remains to test whether $c\land q$ has a refutation. Write $t$ for the
universal closure of $\neg(c\land q)$. There is a refutation exactly when there
is a checked certificate for $t$. For the forward direction, take the finitely
many free letters that occur and assign a slot to each. Repeated occurrences get
the same slot. Any other free letters in the deduction can be sent to a spare
slot. Form the implication to falsity and generalize over the slots. In the
other direction, specialize back to the letters and use $c\land q$. The
[formal proof](../lean/ReasonZFC/Diagrams/AskingForAProof.lean) uses a stack
that can contain repeated names and takes a matching slot by comparing writings.

We now have actual decisions with witnesses or counterexamples at the requested
steps. The proof of Lemma 5 goes through directly with $A_p$. For instance, two
double-negated deductions can be paired under double negation. To get a witness
from $A_p(\exists x\,b(x))$, inspect the decision on that existential. The
negative decision would contradict the double-negated deduction, and the
positive decision supplies the witness.

The cases above follow from allowing cases on whether a given yes-or-no test
ever says yes on a finite writing. The termination of the test on each writing
alone supplies no such decision about **all** writings.

## 5. Without classical case analysis in the argument about proofs

The logical rules in a checked certificate can still use the classical premises.
Here we change how we reason about those certificates.

Let $R$ be a proposition. For a proposition $X$ write

$$
J_R(X)=(X\to R)\to R.
$$

For $R=\bot$ this is double negation. We need three observations.

1. Given $X$, we have $J_R(X)$. Given $R$, we have $J_R(X)$ for any $X$.
2. Given $J_R(X)$ and $X\to J_R(Y)$, we have $J_R(Y)$. Indeed, given $Y\to R$,
   each $X$ would give $R$, which suffices.
3. We always have $J_R(X\lor(X\to R))$. Given a way $k$ to turn this disjunction
   into $R$, send $x$ to $k$ applied to the left alternative with $x$. This
   gives $X\to R$. Now give $k$ the right alternative.

Define **relative truth** as follows.

- Interpret falsity by $R$.
- Apply $J_R$ to the given atomic equality and membership tests.
- Keep conjunction, implication and the universal quantifier on the translated
  parts.
- Apply $J_R$ to the disjunction of the translated disjuncts and to existence of
  a witness for the translated body.

Each resulting truth condition $Y$ is stable, meaning that $J_R(Y)$ implies $Y$.
This follows by induction. For $J_R(X)$ itself use observation 2. For a
universal, extract the double-negated instance at each given input and use
stability there. The same argument works from a given antecedent in the
implication case and separately for the two parts of a conjunction.

It follows by induction on deductions that the rules preserve relative truth. In
elimination of a disjunction or an existential, we can get $J_R$ of the
conclusion and then use its stability. Observation 3 gives relative truth of
each classical case split.

### 5.1 Carrying the proof through

Suppose a certificate for $p$ would imply $R$. In §2 replace safety by "any
refutation gives $R$." In §3 replace the double negation in $A_p(q)$ by $J_R$.
We obtain the following facts without an assumption of classical cases.

- The initial condition is safe in this sense by Lemma 2. At a decision, take
  $X$ in observation 3 to be the existence of a refutation of $c\land q$. This
  gives existence of a decision under $J_R$. Each side preserves safety by the
  deductions of Lemma 3. If both sides apply, we already have $R$.
- Any two finite continuations are comparable or we have $R$. Existence of a
  state processing a requested writing now holds under $J_R$. To see this,
  repeat the induction in Lemma 4, combining the two earlier states and the
  further step by observation 2. The same observation handles a finite list of
  decisions. If we have $R$ we can always finish by observation 1.
- The proof of Lemma 5 gives relative truth. At an atomic formula the repeated
  application of $J_R$ changes nothing, by stability. At a disjunction or
  existential we need only give the alternatives or witness under $J_R$. At a
  universal, assume all instances. Either decision now gives the universal under
  $J_R$, since a counterexample would yield $R$. Stability finishes the
  argument. The formalization checks
  [all the clauses](../lean/ReasonZFC/Diagrams/ClausesOfDecisions.lean).

Every premise has relative truth in this reading. Further, relative truth of $p$
is equivalent to $R$. The initial condition denies $p$, so relative truth of $p$
gives $R$. Conversely $R$ implies every stable proposition.

**Theorem 6.** Without a general assumption of classical cases, a certificate
for $p$ exists exactly when, for every $R$ and every interpretation with sound
equality, relative truth of all ZFC axioms implies relative truth of $p$.

_Proof._ Use preservation of relative truth for the forward implication. For the
converse let $R$ itself be "there is a certificate for $p$." Certainly a
certificate for $p$ implies $R$. The construction therefore gives an
interpretation in which all the axioms have relative truth. Apply the hypothesis
to obtain relative truth of $p$ there. This gives $R$, as required. $\square$

**Theorem 7.** All four items of Theorem 1 are equivalent if we use relative
truth with $R=\bot$ throughout items 2–4. This needs no assumption of classical
cases.

_Proof._ Use $p=\bot$ and $R=\bot$ above. Condition $C$ gives the hypothesis
that a certificate for $p$ implies $R$. This proves item 2. As before this
implies the next two items. For the return from item 4, the finitely many set
citations in a proposed proof of falsity can be satisfied together in the
relative reading. If the proof only cites logical instances, take Empty Set as
the finite demand. Every case split has relative truth. Preservation gives
falsity. $\square$

## 6. What would still be needed for a derivation?

The same two definitions on finite writings work for Empty Set, Infinity, Power
Set, both schemes and Choice, conditionally on $C$ and with the logical
qualifications just proved. No interpretation of the individual axioms has to be
fitted to another by hand. **The condition $C$ is the consistency of the checked
theory.** Granting it for free would give us a premise we set out to avoid.

There is a further distinction about where we can use these definitions. Let $M$
be the [particular model](a_model_for_the_proof_rules.md) of the calculus $T$ of
writings and predicates on writings. Suppose $C$ holds. In the classical
argument every object of our common interpretation has a finite name. Could the
predicate letters of $M$ serve as names for these same objects, with $M$
recognizing valid names and membership between them?

**Theorem 8.** No such naming works if it covers the objects, respects agreement
of predicates, and gives each valid name one value up to equality. Even with a
total assignment of names having these properties, the membership test cannot be
expressed in $M$.

_Proof._ Such names would give precisely the presentation excluded by
[Inspecting the Proof Rules from Within](inspecting_the_proof_rules_from_within.md).
Apply Theorem 1 for the required axioms. For a total assignment, validity is
always true. If a name denotes a value, let it also denote every equal value.
Substitution makes the proposed membership test correct for all these
representatives. This again gives an excluded presentation. $\square$

So even if $C$ holds, the fact that a writing fits into a Collection code does
not supply the formula needed to test membership in that model. Theorems 1 and 7
are statements **about** deductions and interpretations. They leave open whether
the space paper justifies further reasoning beyond the tested proof rules.

The [Lean proofs](../lean/README.md#one-interpretation-on-finite-writings) use
no Choice in the reasoning about proofs. Choice appears as a sentence of the
target theory. The construction uses neither numbers for enumerating the
requests nor a history of physical events. Theorem 8 uses classical case
analysis in the argument about $M$.
