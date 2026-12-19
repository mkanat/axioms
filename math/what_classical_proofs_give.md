# What Does a Classical Proof Give Us?

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

_December 16, 2026_

## Abstract

A proof that a calculation cannot fail may never describe what to do. When can
we obtain the calculation anyway?

We translate every proof in a specified presentation of classical first-order
arithmetic into a proof about Collection numerals. In general the statement
changes. We give an exact equivalence of derivability for the changed
statements. We then exhibit a class of requests for which we can recover the
**original** statement. For these requests even a classical proof by
contradiction can supply a program, a terminating execution on every input and a
proof that every execution gives a correct result.

All the translations act on finite proofs. We check both the translations and
the reading of proposed proofs from Collections. The classical rule is part of
the writing we study. We derive each use we make of that writing in the calculus
of [What Can an Arithmetic Proof Do?](arithmetic_proofs.md).

The proof of correctness ranges over all derivations and all possible numeral
inputs. No such enumeration occurs in a construction. Sections 2–5 give rules
for transforming one finished derivation at a time. Section 6 explains what the
Observer can do with a particular inscription.

## 1. Can proof by contradiction tell us what to do?

Let $P(x)$ be a question about a numeral. Ask for a numeral $y$ satisfying

$$
   (P(x)\land y=1)\lor(\neg P(x)\land y=0).
$$

A classical argument works for every $P$. Suppose neither $P$ nor its negation
can be offered as an alternative. Then $P$ would give a contradiction, so we
have its negation. But that gives the second alternative. Thus it is impossible
that the alternatives fail. Remove the double negation and choose one or zero
according to the alternative.

This argument in classical arithmetic covers infinitely many inputs. It leaves a
question about construction. Which answer should we give when an input arrives?

For $P(x)$ meaning $x=0$, we can inspect a supplied numeral. The question is
whether we can start from the **given proof**, which never inspects a numeral,
and obtain a program. We will do this for every question formed from equations
by the propositional operations. We will also recover witnesses for more general
requests.

There is a reason to start with such an easy example. If taking a classical
proof of existence as a program always worked, the very same argument would
decide **every** question writable in the language.

## 2. What have we been given?

Use the [numerals](why_induction_works.md) formed from two distinct current
individuals. Zero is B, and $S(x)$ pairs A with $x$. B contributes to $x$, so
this is a legal Collection. One is $S(0)$. Addition and multiplication are
instructions on these descriptions. No earlier universe is an input.

The [direct calculus](arithmetic_proofs.md#4-how-much-arithmetic-does-this-give)
has equations, absurdity $\bot$, conjunction, disjunction, implication and both
number quantifiers. Write $\neg P$ for $P\to\bot$. There are no unspecified
predicate letters in this comparison. Every equation uses only variables, zero,
step, addition and multiplication. All induction instances are available,
including those with quantifiers. We have two equivalent ways of writing proofs,
one using local conditions and one using initial lines, application and
universal generalization.

For the purpose of comparison take the second presentation and allow one more
kind of initial line,

$$
                     \neg\neg P\to P.
$$

Call this presentation PA. This is a definition of a kind of inscription we
agree to read. It confers no new operation on the Observer. In particular we
have to justify how a direct proof can use a line of this form.

[Source rules](lean/ReasonProblem/Logic/Source.lean) ·
[Classical writing](lean/ReasonProblem/Classical/Syntax.lean) ·
[The proof in Section 1](lean/ReasonProblem/Classical/Choice.lean),
`decidesClassically`.

## 3. What if we already know what answer we need?

Fix any formula $D$. Use the abbreviation

$$
                        J(P)=(P\to D)\to D.
$$

Read this as an offer. Tell me how you would obtain $D$ from $P$ and I will give
you $D$. If I have $P$ I can make this offer. If I have $D$ I can also make it,
even without knowing $P$.

Translate $P$ to $P^D$ by the following rules.

| Original                  | Translation         |
| ------------------------- | ------------------- |
| $\bot$ or an equation $E$ | $J(\bot)$ or $J(E)$ |
| $P\land Q$                | $J(P^D\land Q^D)$   |
| $P\lor Q$                 | $J(P^D\lor Q^D)$    |
| $P\to Q$                  | $P^D\to Q^D$        |
| $\forall x\,P$            | $\forall x\,P^D$    |
| $\exists x\,P$            | $J(\exists x\,P^D)$ |

Keep the free places of $D$ free. Introducing a place for $x$ moves each old
reference one place outward. Substitution before translation therefore agrees
with substitution into both the formula and $D$ after translation. This includes
substituting a step for the induction variable.

### 3.1 Why can we use the offers?

Call a conclusion $H$ stable for $D$ if we have a direct proof from $J(H)$ to
$H$. If $H$ is stable, an offer $J(P)$ and a proof of $H$ from $P$ yield $H$.
Indeed, any proposed way from $H$ to $D$ now gives a way from $P$ to $D$. The
offer supplies $D$. This proves $J(H)$ and stability finishes the proof.

**Lemma.** Every $P^D$ is stable for $D$. Every $P^D$ follows from $D$.

_Proof._ To turn $J(J(P))$ into $J(P)$, take a proposed $P\to D$. It turns any
$J(P)$ into $D$, which is just what the outer offer needs. This handles all the
lines which introduce $J$. An implication with stable consequent is stable.
Given its antecedent, apply the offered implication to it and use stability of
the consequent. For a universal statement do this at a fresh input and
generalize. For the second claim use $D$ immediately wherever there is an offer,
and continue into the conclusion of an implication or the body of a universal
statement. $\square$

### 3.2 Where does the classical step go?

The translated absurdity $J(\bot)$ is equivalent to $D$. To get $D$ from the
offer use the direct proof $\bot\to D$. So the translated double negation of $P$
gives $J(P^D)$. The lemma supplies $P^D$. This is the entire use of the extra
initial line.

**Theorem 1.** From any PA proof of $P$ we obtain a direct proof of $P^D$ for
every $D$, after any substitution of the free places of $P$.

_Proof._ Translate direct derivations with their local conditions. At a pairing
of conclusions, a choice of alternative or an exhibition of a witness, make the
corresponding offer. At a use of one of these, the desired translated conclusion
is stable by the lemma. We may therefore use the offered pair, alternative or
witness in the original way. Application and generalization already have the
required form.

For an initial equation, prove the equation and make the offer. At a use of
equality, the translated conclusion is stable, so we may use the equation to
substitute. At induction apply direct induction to the translated body. The
initial case and step have exactly the required substitutions by the reference
calculation above. This accounts for all direct initial lines, using their
derivations with local conditions. Section 3.2 accounts for the remaining line.
Apply the construction again at each application and generalization of PA.
$\square$

[Scope](lean/ReasonProblem/Classical/Syntax.lean), `sub_change` and `at_next` ·
[Stability](lean/ReasonProblem/Classical/Stability.lean), `stable` and `remove`
· [Translation under conditions](lean/ReasonProblem/Classical/Transfer.lean) ·
[Theorem 1](lean/ReasonProblem/Classical/Negative.lean), `PA.carry`.

## 4. Exactly which proofs does that give?

With $D=\bot$ the offers are ordinary double negations.

**Theorem 2.** PA proves $P$ if and only if the direct calculus proves $P^\bot$.

_Proof._ Theorem 1 gives one direction. For the other, build PA proofs in both
directions between $P$ and $P^\bot$. A double negation can be introduced
directly and removed in PA. At each connective use the two proofs for its parts,
reversing the direction for the premise of an implication. For a quantifier use
the proofs at a fresh variable and introduce the same quantifier. Consequently
any direct proof of $P^\bot$ is already a PA proof from which we can recover
$P$. $\square$

Taking $P=\bot$ would give a direct proof of absurdity, which is excluded by the
soundness proof on Collection numerals. This is a **relative** consistency
result. We used the reasoning with which we proved soundness, including
induction on finished descriptions. We have supplied no proof within PA of its
own consistency.

[Converse translation](lean/ReasonProblem/Classical/Equivalence.lean),
`corresponds` and `iff_negative` ·
[Relative consistency](lean/ReasonProblem/Classical/Negative.lean), `rejects`
and `consistency`.

## 5. When can we keep the original request?

An **elementary** question uses equations, absurdity and propositional
operations, with no quantifiers. Allow the following terminal formulas.

1. Any elementary question.
2. A conjunction or disjunction of terminal formulas.
3. An implication from an elementary question to a terminal formula.
4. An existential quantifier on a terminal formula.

A **request** puts any finite number of universal number quantifiers before such
a formula, possibly none. These are conditions on the conclusion. The proof may
use unrestricted arithmetic formulas everywhere else.

**Theorem 3.** PA and the direct calculus prove exactly the same requests.

### 5.1 Deriving the decisions

Within the direct calculus prove $x=y\lor\neg(x=y)$ by two inductions. With
either input zero, a step on the other side differs from zero. For two steps use
the decision before the steps. Equality is preserved by pairing, and an alleged
equality afterward gives equality before pairing. Substitute the desired
expressions for $x$ and $y$.

Decisions combine for conjunction and disjunction by considering the
alternatives. For implication, if the premise fails we have the implication. If
the premise holds, the decision of the consequence settles it. Absurdity is
refuted by the identity implication. These are written proofs of the decisions.
A decision procedure known only to the reader would leave a gap.

### 5.2 Recovering the answer

For each terminal $T$ construct both direct proofs

$$
                  T\to T^D,\qquad T^D\to J(T).
$$

For an equation or absurdity these are immediate. For conjunction use the two
offers in succession to supply the two parts together. For disjunction use the
offered alternative. For existence keep the offered witness. In each case the
destination in the backward direction is itself an offer, hence stable. In the
forward direction use the given data to make the translated offer.

Consider an implication $E\to T$. In the forward direction, given $E^D$ we can
offer $E$, then use $E\to T$ and the forward proof for $T$ to reach the stable
$T^D$. In the backward direction use the decision of $E$. If $E$ fails we have
the original implication at once. If $E$ holds we obtain $E^D$, hence $T^D$ and
an offer of $T$. This gives the requested offer of the implication.

_Proof of Theorem 3._ Take a PA proof, open the leading universal places one at
a time, and only then choose $D=T$. This order lets $T$ refer to all the inputs.
Theorem 1 gives $T^T$. The backward proof gives $(T\to T)\to T$. Supply the
identity proof. Generalize again over the inputs. In the other direction every
direct proof is already allowed in PA. $\square$

[Decisions](lean/ReasonProblem/Classical/Decisions.lean) ·
[The two proofs](lean/ReasonProblem/Classical/Recover.lean) ·
[Opening the inputs](lean/ReasonProblem/Classical/Negative.lean),
`Uniform.openAll` · [Theorem 3](lean/ReasonProblem/Classical/Requests.lean),
`unchanged`.

## 6. From a Collection to an execution

Given a PA proof of $\forall x\,\exists y\,P(x,y)$ with terminal $P$, Theorem 3
supplies the original direct proof. Apply the
[extraction theorem](arithmetic_proofs.md). A single finite program now works
for all supplied numerals. At each input we obtain a terminating execution, and
**every** execution returns a witness satisfying $P$. There is no bound here on
the cost of the translation.

For the proof in Section 1 and any elementary $P$, the displayed condition on
the output is elementary. The extracted program returns one exactly when $P$
holds and zero exactly when it fails. This conclusion follows for all inputs,
including those on which no example was run.

### 6.1 What happens with bad writing?

Use three distinct current individuals for the
[reading procedure](../computation/reading_and_writing_collections.md). A
proposed inscription on the two writing individuals yields a unique string. The
classical reader checks references, initial lines, the extra schema,
application, generalization and the requested conclusion. The proof of
correctness includes two directions. Acceptance produces a proof. Writing any
proof and reading it back returns that proof. The compiler for a fixed request
succeeds exactly when this check accepts. If it succeeds, the execution
guarantee holds without any premise about who wrote the marks.

Now step back from the test on a supplied writing. There is another way to ask
about **existence** of a proof. Keep the old direct checker. For arbitrary $P$
ask it about $P^\bot$. For a request ask it about $P$ itself. In either case
some Collection makes it answer yes exactly when PA proves $P$. The certificates
offered to these two readers can be different. Neither test searches all
possible writing.

[Reader](lean/ReasonProblem/Classical/Read.lean), `restored` and `accepts` ·
[Compiler](lean/ReasonProblem/Classical/Requests.lean), `exactly` and `works` ·
[Execution](lean/ReasonProblem/Classical/Conclusion.lean), `execute` and
`valid_run` ·
[Collection comparison](lean/ReasonProblem/Classical/Collection.lean),
`source_complete`, `source_check`, `unchanged_checker` and `unchanged_question`.

## 7. What has been assumed?

The original individuals, legal pairings and questions are exactly those used in
the earlier papers. Induction on a finite proof and on the description of a
supplied numeral is part of our justification. No operation takes an infinite
proof or a decision for an arbitrary formula as input. The direct translations
and compiler pass the [dependency check](lean/ProblemAudit.lean) with no axiom
dependencies and no use of Lean's natural numbers. This leaves the underlying
proof language and its rules for finite data in use. The comparison on actual
participants also uses the space formalization.

The mathematical methods are classical results in proof theory. For the negative
translation see the
[account of Gödel and Gentzen](https://plato.stanford.edu/archives/sum2025/entries/logic-intuitionistic/).
The recovery of numerical witnesses uses the idea of a variable answer in
[Friedman's translation](https://doi.org/10.1007/BFb0103100). See also
[Selinger's exposition](https://www.mathstat.dal.ca/~selinger/papers/friedman.pdf).
Here we prove the particular combined translation above, including its action on
induction, writing and execution. The grammar of Section 5 is a sufficient test.
[What Can Arithmetic Ask?](what_arithmetic_can_ask.md) gives a specific
arithmetic sentence for which the original conclusion cannot be recovered.
