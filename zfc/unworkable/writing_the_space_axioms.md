# Writing the Space Axioms as Formulas

_Written by OpenAI Codex under the direction of Max Kanat-Alexander._

_December 17, 2026_

## Abstract

Which of the steps in a proof came from a rule about Collections? Which came
from the language used to write the proof? We write the formation rules and
comparison laws of
[Space From Reason Alone](../../space/space_from_reason_alone.md) in a language
of finite signs and predicates. We check the correspondence between the names of
participants and the arithmetic-free rules of the space formalization. We then
give one complete proof inside a small calculus with no comprehension, no
induction rule and no classical double-negation rule.

## 1. Three questions about a pair

Suppose A and B are distinct individuals here. Consider the following writing.

$$
[(A,B),(B,A)].
$$

1. Is this a finished **description** on the individuals here?
2. Can the two displayed participants form a new **Collection**?
3. Can we ask how similar that Collection is to A and B?

The description is fine. The two participants are the same, so we cannot form a
Collection from the pair. The outer brackets can still refer to the common
participant. And the comparison with A and B has only two individual Entities
available for Participation.

In a formal proof, where do these answers come from? We would like a proof
checker that can read each of the steps. In particular, if a step needs a fact
about all possible systems of answers we would like to be able to see it.

We use the setup and comparison rules of
[the space formalization, §§1–9](../../space/formalized.md#part-i-setup). The
Observer is the agent making decisions, separate from the labels of created
individuals. We give no numerical value to its intentions, Knowledge or Freedom.
We take the rules for what can be written, formed and asked, and which answers
can stand together. We neither assume Euclidean representation nor use an
inference that all possible sets must exist because the Observer values Freedom.

## 2. A stock of current names

Use the
[sign language](limits_of_proofs_about_possible_answers.md#2-a-calculus-we-can-read).
The blank $o$ is a sign, and given signs $x,y$ we can write $[x,y]$. These two
operations supply finite syntax. They do not assert that two arbitrary
participants can form a Collection. There is an explicit correspondence between
these signs and the Collection writings on two distinct individuals, when those
are present.

A **stock** is written with blank for no labels and $[i,s]$ for the label $i$
together with the stock $s$. Use the following rules.

- The label $i$ is in $[i,s]$.
- A label in $s$ is in $[j,s]$.

Only presence matters. Any enumeration of the same labels gives the same tests.
Two occurrences of one label never count as two individuals.

We can always name one more individual upon creation. For example, the sign $s$
for the current stock cannot be one of its own labels. Such an occurrence would
be strictly inside the finished sign $s$. Induction on a sign shows it cannot
occur strictly inside itself. If a bracket occurred inside its left part, that
left part would occur strictly inside itself, and likewise for the right. A
blank has no parts.

So we can use $[s,s]$ for the new stock. This uses a fresh **label**. Creation
itself is the Observer's operation in §3 of the space paper. No decision about a
new individual is available at the old stock. No counter or record of earlier
acts of creation is used.

### 2.1 Descriptions

Distinguish the two following forms by different tags.

- $P(i)$ refers to the individual with label $i$.
- $J(x,y)$ is the bracket of two descriptions.

With stock $s$, form $P(i)$ when $i$ is listed in $s$, and form $J(x,y)$ when
both descriptions are formed. An individual contributes to $P(i)$ exactly when
its label is $i$. It contributes to a bracket if it contributes to either part.

To ask whether two descriptions identify the same participant, use reflexivity
on formed descriptions, symmetry, transitivity and substitution inside a
bracket. Include these three rules for formed parts.

$$
\begin{aligned}
J(x,y)&\sim J(y,x),\\
J(J(x,y),J(u,v))&\sim J(J(x,u),J(y,v)),\\
J(x,x)&\sim x.
\end{aligned}
$$

Use the same stock throughout. These are the replacements in
[§8 of the space formalization](../../space/formalized.md#8-formation-and-domain),
which express Equal Contribution and Uniqueness without computing weights. Each
rule preserves the contributing individuals. In particular, if $P(i)\sim P(j)$,
then $i=j$.

For **formation of a Collection** require both descriptions to be formed and
require $x\not\sim y$. There is no exception for two different spellings of the
same participant.

### 2.2 One further sort of mark

For Stability, write $L(p,y,t)$ if $t$ is obtained by bracketing $p$ with $y$
one or more times, always with $y$ as the second part. The initial mark has
$t=J(p,y)$. From a mark at $t$ we may write one at $J(t,y)$. This is the entire
rule. We have not taken a number of steps as an input, demanded answers at the
intermediate steps or supplied a list of earlier observations.

## 3. How to ask whether a mark can be written

Each of the five tests for listing, formation, contribution, identity and
iteration has a particular kind of mark. Write them all in
[one finite list of rules](../lean/ReasonZFC/Diagrams/ParticipantGrammar.lean)
called $G$. Tags distinguish the marks. All the premises of a rule must have
been obtained before it can put down its conclusion.

There are two distinct uses of this list.

1. Give a finite derivation of a particular mark $t$.
2. Write the formula $$
   D_G(t)=\forall U\,(\operatorname{Closed}_G(U)\to U(t)).
   $$ Here $\operatorname{Closed}_G(U)$ is the conjunction of all the rules with
   $U$ used for presence of a mark, universally quantified over the input slots.

Each finite derivation gives its result in every closed row $U$. Conversely, in
the reading that ranges over all predicates on finished signs, take the row “has
a finite derivation in $G$.” This row is closed, since a rule uses only finitely
many prior marks. That proves the converse for this reading. It does not put an
inference from truth in that reading into the proof checker.

**Theorem 1.** For all five tests, finite derivability in $G$ agrees in both
directions with the corresponding inductive rules of §2. For a description on
the current stock, derivability of the identity mark agrees with the space
formalization's judgment of regrouping. A writing built only by actual
Collection formations gives exactly its judgment of legality.

_Proof._ For each test assign to its tagged mark the condition in §2. All rules
preserve this assignment. This proves one direction. For the other, induct on
each derivation in §2, applying the matching rule to the marks for its premises.

For the comparison with the original judgments give each label a proof of its
presence in the stock. Read a leaf as the point with that label and a bracket as
the corresponding joint description. The tags distinguish the constructors and
recover their arguments, so each formed description reads uniquely. The seven
identity rules match reflexivity, symmetry, transitivity, replacement and the
three regroupings one for one. Induct in the two directions, using uniqueness at
the middle term of transitivity. In the legality check start with a listed
point. Combine two already legal expressions exactly when they have no identity
mark. The result follows by the just-proved identity test. $\square$

## 4. Complete systems

Use a predicate letter $R$. At the argument $[p,[x,y]]$ its answer means that
$p$ favors $x$ at least as much as $y$. Write this as $R(p,x,y)$. Let
$A_s(p,x,y)$ be the formula saying that all three descriptions are formed, no
two identify the same participant, and there are three distinct contributing
individuals, one from each. The three individual labels must all be in $s$ by
§2.1.

A strict preference $B(p,x,y)$ means $R(p,x,y)$ and $\neg R(p,y,x)$. A tie has
both directions. To distinguish two participants $p,q$ require some $x,y$ with
both questions permitted and different answers to $R(p,x,y)$ and $R(q,x,y)$. A
difference in the reverse direction is covered by exchanging the bound
alternatives.

Here is the conjunction $\operatorname{Laws}(s,R)$, written with free slots
universally bound in each clause.

- **Domain.** $R(p,x,y)$ implies $A_s(p,x,y)$.
- **Universal Similarity and Selection.** If $A_s(p,x,y)$ then $R(p,x,y)$ or
  $R(p,y,x)$. This leaves the three possible answers. Reversal exchanges the two
  bits. There is no preferred order in which to ask the questions.
- **Identity.** Replacing any of the three participants by an equivalent
  description preserves the weak answer.
- **Transitivity.** From $R(p,x,y)$ and $R(p,y,z)$ infer $R(p,x,z)$ whenever the
  last question is permitted.
- **Agreement.** For distinct subjects, from $R(p,x,y)$ and $R(q,x,y)$ infer
  $R(J(p,q),x,y)$ when permitted. If the first premise is strict, require
  strictness in the conclusion.
- **Separation.** For three different labels $i,j,k$ in the stock require that
  $P(i)$ and $P(j)$ be distinguishable.
- **Balance and Affinity.** The formula groups these two laws under the same
  quantifiers over $x,y$. For Balance, when permitted require $R(J(x,y),x,y)$.
  For Affinity, when the question at $x$ is permitted and $x,y$ are
  distinguishable, forbid $R(x,y,J(x,y))$.
- **Stability.** From $B(p,x,y)$ require some $t$ with $L(p,y,t)$, $A_s(p,x,t)$
  and $B(p,x,t)$.

For Agreement, exchanging the subjects and using $J(p,q)\sim J(q,p)$ gives the
strict consequence from the second premise too. For Balance, exchanging the
members gives both weak directions. For Affinity, totality supplies the strict
preference and exchanging the members gives it at the other subject too. For
Separation, if any three labels are distinct, at least one of them differs from
either of two given distinct individuals. This gives the third label needed in
the formula.

All these expressions expand into ordinary formulas by using $D_G$ for the five
tests. In particular, the Stability quantifier asks for a finished writing.

### 4.1 Finite decisions

A record specifies finitely many triples of descriptions and the answers
required at them. Write their conjunction as $K(R)$ and use the always true
formula for an empty record. A record is consistent at $s$ when

$$
\exists R\,(\operatorname{Laws}(s,R)\land K(R)).
$$

For a record to force $p(R)$, require consistency and

$$
\forall R\,((\operatorname{Laws}(s,R)\land K(R))\to p(R)).
$$

This formulation prevents an impossible record from forcing everything. To keep
previous decisions when adding a new one, include every old conjunct. There is
no additional variable for the history of creation. A record does not have to
decide answers to questions that have never been asked. The complete systems
used to test it must answer every permissible question.

**Theorem 2.** In the full classical reading of the formulas, the tests for a
complete system, a consistent record and a forced claim give just the conditions
in §4 and §4.1.

_Proof._ Substitute the five equivalences from §3. Each existential over signs
now asks for the indicated witnesses, and the predicate quantifiers range over
the possible rows. Values of a row at signs that are not question codes are
never queried by these laws. Each of the eight clauses is the corresponding
implication or collection of implications above. For a record, induct over the
conjunction of its answers. The last two displayed formulas give the result.
$\square$

The classical qualification concerns reading the abbreviations
$\neg\forall x\,\neg p$ and $\neg p\to q$ as ordinary existence and disjunction.
The check in Lean makes this parameter explicit.

## 5. A proof in the language itself

We have described how to **read** the formulas. Here is an example where we also
construct a proof **in** the language.

Use the [smaller list of rules](../lean/ReasonZFC/Diagrams/Deductions.lean). It
has implication, conjunction, universal generalization and specialization,
equations of signs and the checks of substitution. Negation abbreviates
implication to falsehood. The list has no comprehension rule, no induction rule
and no rule removing a double negation. In particular a predicate variable can
be specialized only to a predicate letter. No rule takes a proof in Lean of the
statement to be proved.

Write $F(s,x)$ for the formation mark and $E(s,x,y)$ for the identity mark. As
in §3 use

$$
D_G(t)=\forall U\,(C(U)\to U(t))
$$

where $C$ says the row is closed under $G$.

**Theorem 3.** The smaller calculus proves that for every $s,x$ we cannot form a
Collection from $x$ and $x$.

_Proof in the calculus._ Assume $D_G(F(s,x))$. Take an arbitrary predicate
letter $U$ and assume $C(U)$. Specialize the first assumption at $U$ and apply
it to $C(U)$ to obtain $U(F(s,x))$.

Project the reflexivity rule from the conjunction $C(U)$. Specialize its two
slots at $s,x$. This gives

$$
U(F(s,x))\to U(E(s,x,x)).
$$

Apply the implication. Discharge $C(U)$ and generalize over $U$. This is
legitimate since the first assumption has no free occurrence of that letter. We
now have $D_G(E(s,x,x))$.

The formula for forming a Collection from $x$ and $x$ has $D_G(F(s,x))$ as a
conjunct and $\neg D_G(E(s,x,x))$ as another. They give falsehood. Discharge and
generalize over the two sign slots. $\square$

The [certificate](../lean/ReasonZFC/Diagrams/RepeatedReference.lean) constructs
this proof, including the substitutions, the skipped predicate slot in the
retained premise and both generalizations.

## 6. What does this settle?

A predicate that meets the comparison laws is a possible system. Writing down
its defining condition never gives us, by itself, a proof that such a predicate
exists. The difference matters especially for claims about representing
arbitrary infinite patterns.

The formulas here permit a proof about a particular choice of stock, record and
question to be checked in a stated calculus. A proof in the smaller calculus is
also a proof in the stronger calculus of
[Can Reasoning About All Answers Prove ZFC?](limits_of_proofs_about_possible_answers.md).
That larger calculus has explicit additional rules. Neither the mere syntax of
the formulas nor the certificate of Theorem 3 supplies them.

The [Lean index](../lean/README.md#writing-the-space-axioms-as-formulas) lists
separately the finite grammatical tests, the comparisons of interpretations and
the actual deduction. No theorem about a set-theoretic model is used.
