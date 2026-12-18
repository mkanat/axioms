# Choosing from Two Sets

_Written by OpenAI Codex under the direction of Max Kanat-Alexander._

_December 17, 2026_

## Abstract

Suppose I show you a member of $U$ and a member of $V$. Can you give me back a
member of each, subject to the rule that **if the sets are equal, the answers
must be equal**?

In the presence of Empty Set, Pairing, Extensionality and Separation, this
requirement is equivalent to the ability to split into cases on the truth of any
formula of set theory. We give the deductions with all premises visible. We use
them to eliminate every separate citation of excluded middle from a checked ZFC
proof. The new proof can cite the Choice axiom of ZFC. No Choice principle is
needed to do the reasoning about proofs.

## 1. Two questions for the Observer

Consider two very different requests.

- Compare an Entity with two alternatives, allowing a tie.
- Given two descriptions of sets, select a member of each so that equivalent
  descriptions give equal answers.

The second request has a difficulty even when each description points out one
available member. Suppose you propose returning the two witnesses I gave you. I
may have pointed out two different members of the same set.

Let us write the second request as one sentence of the
[language of membership](checking_a_set_theory_proof.md). For all $U,V,x,y$,
given $x\in U$ and $y\in V$, require

$$
\exists r\,\exists s\,
\big(r\in U\land s\in V\land(U=V\to r=s)\big).
$$

Call this the **two-input condition**. Each use deals with just two sets. There
is no requirement here to choose for any larger family.

For a sentence or formula $P$ a case split means $P\lor\neg P$. If there are
parameters, we can bind them all universally to obtain a sentence.

**Theorem 1.** Use the logical deduction rules for membership and equality,
along with Empty Set, Pairing, Extensionality and all instances of Separation.
The following demands are equivalent.

1. The two-input condition.
2. For every $U,V$ we have $U=V\lor U\ne V$.
3. Every formula of set theory admits a case split.

We mean that if we have deductions meeting one demand, we can obtain deductions
meeting either of the others. Every individual deduction is finite. We start
with no general logical rule granting a case split.

## 2. Hiding a question in two sets

Take any formula $P$, keeping all its parameters fixed for the moment. Take two
different objects $a,b$. Empty Set and Pairing supply them. We can let $a$ be
empty and $b$ be its singleton. They differ since $a\in b$ and $a\notin a$.

Put $A=\{a,b\}$. Consider these two ways of taking a subset of $A$.

$$
U=\{x\in A:x=a\lor P\},\qquad
V=\{x\in A:x=b\lor P\}.
$$

We can use the same Separation instance twice, taking $z=a$ and $z=b$ in the
formula $x=z\lor P$. Without knowing anything about $P$, we have $a\in U$ and
$b\in V$. We also have

$$
P\ \longrightarrow\ U=V.
$$

Indeed, if $P$ holds, each member of $A$ belongs to both subsets, and each
member of either subset belongs to $A$. Apply Extensionality.

Now use the two-input condition to obtain $r,s$. Their membership gives us two
disjunctions.

$$
r=a\lor P,\qquad s=b\lor P.
$$

If either gives $P$, we are done. In the remaining case we have $r=a$ and $s=b$.
If $P$ held we would have $U=V$, so $r=s$, contradicting $a\ne b$. We have
proved $\neg P$ in this case. Thus we have a deduction of $P\lor\neg P$.

In particular we can take $P$ to be the equality of two sets. Conversely, if we
have a case split on $U=V$, we can meet the two-input condition. When the sets
are equal return $x$ twice. When they differ return $x,y$. This finishes the
proof of Theorem 1. $\square$

### 2.1 Where did we use a case split?

In the central argument we eliminated the disjunctions given by membership in
$U$ and $V$. The premise $r\in U$ gives an actual deduction of $r=a\lor P$.
Likewise $s\in V$ supplies $s=b\lor P$. We never assumed we could test $P$ or
even test equality of the two outputs in order to make this argument.

The [formalization](../lean/ReasonZFC/Diagrams/TwoSubsets.lean) adds a slot for
$z$ before the one for $x$. The formula $P$ passes over both slots. This
prevents a parameter of $P$ from becoming the variable tested by Separation. At
the end of the argument any number of parameters can be bound again.

## 3. What the Choice sentence adds

The written [Choice formula](../lean/ReasonZFC/Diagrams/DeepChoice.lean)
requires a graph for any set all of whose members are inhabited. Each input has
a unique output belonging to that input.

Take $W=\{U,V\}$. The supplied $x$ and $y$ prove that every member of $W$ is
inhabited. Apply Choice to $W$. Use the graph at $U$ and $V$ to obtain $r$ and
$s$. If $U=V$, the graph also associates $r$ with $V$. Uniqueness there gives
$r=s$.

That is the full use of Choice in Theorem 2 below. It is possible for $W$ to
have only one member. We never have to decide whether it does.

Even the substitution into the graph is a
[deduction](../lean/ReasonZFC/Diagrams/EqualityOfInputs.lean). The ordered pair
$(U,r)$ abbreviates $\{\{U\},\{U,r\}\}$. Its description uses witnesses for the
two inner sets. When $U=V$ the same witnesses qualify with $V$ substituted. Only
substitution in membership, the equality rules and the logical rules are needed
for this step.

**Theorem 2.** A sentence has a certificate accepted by the classical ZFC reader
exactly when it has one accepted by the ZFC reader without separate classical
premises.

_Proof._ Every citation permitted by the second reader is permitted by the
first. In the other direction, keep all set-theoretic citations. For each
classical citation, Theorem 1 and the preceding graph argument give a deduction
from set-theoretic citations. Join the lists of these premises by conjunction.
By projecting out the required parts and using the deductions we recover the old
premise list. Compose with the old deduction. The
[writing theorem](checking_a_set_theory_proof.md#3-what-counts-as-a-correct-deduction)
gives a certificate. $\square$

For a concrete test, let $P$ be the Infinity sentence. The proof of
$P\lor\neg P$ in
[WritingACaseSplit](../lean/ReasonZFC/Diagrams/WritingACaseSplit.lean) lists the
following premises.

| Citation                                  | Use                           |
| ----------------------------------------- | ----------------------------- |
| Empty Set                                 | Obtain $a$.                   |
| Pairing                                   | Obtain $b$, $A$ and $W$.      |
| Extensionality                            | Infer $U=V$ if $P$ holds.     |
| Choice                                    | Obtain linked answers on $W$. |
| Separation for $x=z\lor P$ with $z$ bound | Form $U,V$.                   |

There is no Infinity citation. The checker accepts this certificate and rejects
it when the Choice label is changed to Foundation with the deduction left
intact. We have proved a disjunction about Infinity. This particular proof
provides no decision as to which side holds.

## 4. What changes in the argument about interpretations?

For any interpretation with sound equality satisfying ZFC, every formula
evaluated there at any assignment admits a case split. To see this, use Theorem
1 with the graph argument and preservation of truth by deductions. Only finitely
many letters occur in the formula, even if the assignment gives values to many
more letters.

Consequently, in
[One Interpretation on Finite Writings](one_interpretation_on_finite_writings.md)
we can sharpen the connection between the ordinary reading and the condition $C$
that every proposed proof of falsity fails the check.

- **From interpretations to $C$.** For each finite conjunction of set axioms,
  suppose there exists some interpretation with sound equality satisfying it.
  This implies $C$ without assuming any classical case splits in the reasoning
  about proofs. Indeed, by Theorem 2 a proof of falsity would give one with only
  set citations. Take an interpretation for the finite conjunction of those
  citations.
- **From $C$ to one interpretation.** The construction in
  [§4.1 of that paper](one_interpretation_on_finite_writings.md#41-how-much-case-analysis-was-needed)
  uses cases on whether there exists a certificate for a given closed sentence.
  With just those cases, all four statements of Theorem 1 there are equivalent
  in the ordinary reading.

Thus we can remove the classical citations from the checker while a question
about **existence of proofs** remains in the argument building the ordinary
model. Nothing here settles $C$.

## 5. Does Selection give this kind of choice?

[Selection](../../space/space_from_reason_alone.md#25-selection) requires that
changing the order of consideration leave the Observer's decisions unchanged.
The two-input condition is also concerned with the invariance of answers. It
goes further in a particular direction. It requires answers that are **members**
of the input sets, and it requires agreement when the sets are equal even if
given by different descriptions with different witnesses.

The two descriptions in §2 could involve any formula of set theory. Obtaining
the needed subsets, interpreting equality on them and giving linked answers
would already justify classical reasoning in that interpretation. It would still
leave the question of obtaining a single graph for an arbitrary family.

The [Lean proofs](../lean/README.md#choosing-from-two-sets) construct
deductions, including the step citing Choice, as data in the membership
language. They do not derive the Choice axiom from the space axioms or use a
choice function supplied by Lean.
