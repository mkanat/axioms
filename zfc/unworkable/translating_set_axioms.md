# Translating the Set Axioms

_Written by OpenAI Codex under the direction of Max Kanat-Alexander._

_December 17, 2026_

## Abstract

Suppose we could describe each set by giving a few writings and a few systems of
answers about writings. We supply formulas that tell us when a description is
valid, when two descriptions give the same set, and which sets belong to which.
Can we prove ZFC by translating each axiom into this language?

We give the translation, define what it would mean to have the proofs, and prove
that no such proofs exist in the specified calculus. This holds even if we get
to choose the size of a description, use parameters, and give the natural
numbers any interpretation we like. Lean checks the theorem about finite proofs.

## 1. What is a translation?

A [Collection question](a_finite_proof_of_infinity.md) can be given by a finite
writing. A full system of answers can be recorded by a predicate on writings.
Let us allow a set description to use several of each. For example, two writings
could identify particular questions, while one predicate gives the weak
preferences for a system and a second predicate records which questions to
consult.

Use the
[calculus $T$](limits_of_proofs_about_possible_answers.md#2-a-calculus-we-can-read)
with variables of precisely these two kinds. It includes classical logic,
induction on writings and comprehension even for formulas quantifying over
predicates. It allows tests on arbitrary predicates, including ones which
violate the laws for systems of answers.

An interpretation first specifies a finite list of slots of each kind. Their
lengths can be different. Either list can be empty. Then it specifies three
formulas of $T$.

| Formula  | Meaning                                                           |
| -------- | ----------------------------------------------------------------- |
| $D(x)$   | The tuple $x$ is a description of a set.                          |
| $E(x,y)$ | The two tuples describe the same set.                             |
| $R(x,y)$ | The set described by $x$ is a member of the set described by $y$. |

We allow additional parameter slots in all three formulas.

Translate $x=y$ by $E(x,y)$ and $x\in y$ by $R(x,y)$. Retain the connectives,
using $\neg p\to q$ for $p\lor q$. For a formula $p$ with translation $p^*$, use
the following rules.

$$
\begin{aligned}
(\forall x\,p)^*&=\forall x\,(D(x)\to p^*),\\
(\exists x\,p)^*&=\exists x\,(D(x)\land p^*).
\end{aligned}
$$

A quantifier on the right expands to a block of ordinary quantifiers, one per
slot. The existential abbreviation denies the universal denial. Earlier
variables are moved past the new slots of the same kind. For example, adding one
predicate slot leaves every writing variable at its old position.

We require the translation of the following sentence, written with ordinary set
variables.

$$
\forall x\,\forall y\,\big(x=y\to
\forall z\,((x\in z\leftrightarrow y\in z)\land
(z\in x\leftrightarrow z\in y))\big).
$$

This is **substitution** for membership. With Extensionality it already makes
$E$ an equivalence on the domain. Indeed $E(x,y)$ implies that the members of
$x$ and $y$ coincide by substitution, and the converse is Extensionality.

### 1.1 Which proofs do we want?

A proof of a closed formula of $T$ is a finite derivation of the corresponding
theorem mark by the [proof rules](../lean/ReasonZFC/Diagrams/ProofBook.lean).
Here are two ways we could try to get the proofs.

1. Use no parameters. Prove the translation of substitution and each translated
   set axiom.
2. Specify a condition $H(t)$ on the parameter tuple $t$. Prove
   $\exists t\,H(t)$. For substitution and for each set axiom $p$, prove
   $\forall t\,(H(t)\to p^*(t))$.

In the second case the proofs may give us no way to write down any particular
$t$ that works.

**Theorem 1.** Neither method works for Extensionality, Empty Set, Pairing,
Union, Infinity, Power Set and all instances of Separation. In particular
neither method works for ZFC.

An instance of Separation uses any first-order formula of membership and
equality with parameters. Bind all the free parameters universally. For ZFC
include Foundation, the same convention for Replacement, and Choice. We need no
assumption of a procedure for finding the proofs as we vary the formulas.

## 2. Reading the translation

Work with the [model $M$ of the proof rules](a_model_for_the_proof_rules.md).
Every closed formula with a proof in $T$ is true in $M$. This fact lets us check
a proposed proof even if we have no information about its length or which rules
it uses.

Fix values for all parameter positions. Take as individuals the tuples of the
specified shape satisfying $D$ in $M$. Give equality and membership the readings
of $E$ and $R$ on these tuples.

**Lemma 2.** A set formula holds at such individuals if and only if its
translation is true in $M$ at their tuples.

_Proof._ For each variable remember the positions holding its tuple. A change of
positions in a formula gives the same truth value whenever the new assignment
gives the old value at each indicated position. For terms this follows by
reading the variable, literal and bracket cases. For formulas, pass through the
connectives and at a binder leave the new position alone and apply the old
change to the remaining ones.

Now induct on the list of writing slots. With no slots there is only the empty
assignment as far as any formula can tell. With one more slot, let its value
range over all writings and use the induction hypothesis on the remaining slots.
The same proof applies to predicate slots. Hence a universal block covers
precisely all the tuples, and the existential abbreviation asserts that some
tuple works, by classical reasoning.

Induct on the set formula. For atoms use the change of positions just proved.
The connectives follow from their truth conditions. In a universal block the
domain premise leaves precisely the tuples that are individuals. In an
existential block the conjunction requires a tuple to be such an individual. Use
the induction hypothesis with this tuple in the new positions. $\square$

## 3. How many names do we need?

The
[inspection theorem](inspecting_the_proof_rules_from_within.md#1-the-problem)
rules out a model of the listed fragment described by individual predicate
letters in $M$. A tuple could use many letters, as well as writings. We must
supply a single letter for it and show that we can still test validity and
membership.

Give each slot a different tag, using the blank $o$ and preceding it with
another $[o,\ \ ]$ for each subsequent slot. Prefix each writing tag with $o$
and each predicate tag with $[o,o]$, again by brackets. Denote the resulting
tags by $a_i$ and $b_j$. Unique parts and the distinction of the blank from a
bracket ensure all are different.

For a tuple $x$ of writings $x_i$ and predicates $P_j$, let $L(r,x)$ say

$$
\begin{aligned}
r([a_i,z])&\leftrightarrow z=x_i &&\text{for every }i,z,\\
r([b_j,z])&\leftrightarrow P_j(z) &&\text{for every }j,z.
\end{aligned}
$$

Each row uses a finite conjunction over slots and an ordinary quantifier over
$z$. For each tuple comprehension gives such a predicate $r$. Use the finite
disjunction of the indicated tagged cases, answering no elsewhere. No tag
interferes with a different slot. In $M$ the resulting predicate has a letter.

One letter can name two tuples only when the writings in corresponding slots are
equal in $M$ and the predicates agree at every input. Every formula of $T$ gives
the same result on these tuples. This follows by induction, using substitution
of equal writings at an atom, and ranging over the same new values on both sides
at a quantifier. In particular, if both tuples are in the domain, Extensionality
gives $E(x,x)$ and hence $E(x,y)$.

Validity of a letter $r$ now has the formula

$$
\exists x\,(D(x)\land L(r,x)).
$$

Membership between letters $r,s$ has the formula

$$
\exists x\,\exists y\,\big(
D(x)\land L(r,x)\land D(y)\land L(s,y)\land R(x,y)\big).
$$

These use only the blocks from §1. They allow arbitrary answers outside the
tagged inputs. There is no step choosing a representative tuple for each letter
or even choosing a name for each tuple simultaneously.

## 4. The proof and its scope

_Proof of Theorem 1._ Suppose the proofs exist. With no parameters, use the
empty tuple of parameters. In the other case, soundness in $M$ and the block
calculation give one tuple satisfying $H$. Use this tuple throughout. Each proof
under $H$ gives its translated conclusion there. By Lemma 2 we have substitution
and the indicated set axioms on the valid tuples. Section 3 supplies exactly the
names and formulas excluded by the inspection theorem. This is a contradiction.
$\square$

The [Lean proofs](../lean/README.md#translating-the-set-axioms) take classical
case analysis as an explicit hypothesis in the argument about the calculus. They
use no Choice. The syntax of formulas, the translation and the finite
derivations are data. No principle allowing an arbitrary predicate of Lean to
become a theorem of $T$ is used.

This result concerns proofs with a fixed interpretation. If one gives only a
proof of the **joint existence** of parameters for each finite list of axioms,
the parameters could change with the list. Selecting a witness for the first
list and reusing it in later lists would require a further argument.

Finally, the [space paper](../../space/space_from_reason_alone.md) does not
specify $T$ as the logic for all reasoning. Our conclusion applies when the
proposed proofs can be expressed by its rules. The grant of comprehension here
is part of a test of how far those rules can go. We have not derived that grant
from the possibility of asking infinitely many Collection questions.
