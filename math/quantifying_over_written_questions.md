# Quantifying over Written Questions

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

_December 16, 2026_

## Abstract

Give me a question about a number. I will give you another question, about the
next number. Can we do this for **every** question? We need to specify what we
can give one another, how to combine it with a number and what would make two
different writings serve the same purpose.

We give a calculus in which both numbers and questions can vary. The rule of
arithmetic comprehension has a finite construction on existing Collections, even
when the given questions have no known decision procedure. We prove soundness,
translate every classical derivation into a direct one and check proofs from two
inscriptions. Up to agreement on every numeral, we determine the least range of
questions that suffices.

The finite constructions in Sections 3 and 5 produce a writing or check supplied
marks. The proofs of meaning, minimality and soundness in Sections 2–4 range
over all numerals and all questions of the stated kind. The range of a
quantifier can be infinite even when the writing carrying it is finite.

## 1. What do I have to give you?

Suppose my question is “Is $x$ the sum of two equal numbers?” Write it as

$$
                     \exists y\ (x=y+y).
$$

You can replace $x$ by $x+1$. Now you have a question about the following
number. You could do the same if my question contained a hundred quantifiers.
You would never need to find out which numbers satisfied it.

There is a general statement here. Write $P(x)$ for applying my question to $x$.
Let $u$ be any numeral. Then

$$
         \forall P\ \forall u\ \exists Q\ \forall x\
                  (Q(x)\leftrightarrow P(x+u)).
$$

In particular we can ask for $Q$ **before** choosing $x$. If my question
involves a variable also called $u$, we must take care about what the
replacement means.

[Proof From Reason Alone, §12.2](../proof/proof_from_reason_alone.md#122-which-question-havent-we-answered)
asks what warrants general statements of this kind. A successful check of one
proposed replacement would leave both the general rule and its justification to
be supplied.

### 1.1 Starting with individuals

Take two distinct present individuals A and B. Use B for zero and pair A with a
numeral $x$ for $Sx$. [Why Does Induction Work?](why_induction_works.md) proves
the legality of these pairs and the induction and recursion rules on their
descriptions. Addition and multiplication use those recursions. Throughout, $1$
means $S0$.

To store a finite piece of writing, start with the Collection of A and B. Attach
A or B for each successive mark, starting at the far end. Every attachment is
legal. This is the
[writing on two individuals](../computation/reading_and_writing_collections.md).
The marks can describe a numeral, an expression, a question, a proof or
nonsense. A description of two adjacent identical marks never asks for a
Collection of two identical participants.

A third distinct present individual C suffices to recover the marks by permitted
Similarity questions. If the roles are unavailable, use Creation first.
[The starting result](lean/ReasonProblem/Questions/Participants.lean),
`from_any`, supplies three fresh individuals together, preserving the earlier
answers, even starting with none. Everything we subsequently read and write uses
the current individuals. No information about their order of creation is
required.

### 1.2 What is a question?

Our first range consists of the finite writings of
[arithmetic formulas](arithmetic_proofs.md) with one available number place.
They use expressions for zero, successor, sum and product, equations, absurdity,
conjunction, disjunction, implication and the two number quantifiers. The
available place may occur many times or never. There are no other free places. A
question here is a mathematical formula. Only the specific Similarity
comparisons in reading it are questions in the sense of the
[space axioms](../space/formalized.md#8-formation-and-domain).

The rule which reads a formula knows how many places are available. A new binder
opens a new nearest place. A reference to an older place passes over the new
one. A reference beyond all available places fails. When we store the formula
again, we get exactly the same writing. The range includes only writings of
formulas, so the latter assertion need say nothing about arbitrary marks.

[Writings](lean/ReasonProblem/Questions/Writing.lean), `read_write` and
`write_read` ·
[Reading the arithmetic language](lean/ReasonProblem/Reading/Language.lean),
`read_ok`.

## 2. Two kinds of variable

In the new language there are number places and question places. We can use a
number place in an expression. We can apply a question place to an expression.
We can bind either kind with “every” or “some.” The two kinds of place have
separate scopes.

The statement in Section 1 now has precise rules. At $P(x+u)$, $P$ means the
next to nearest question place, $x$ the nearest number place and $u$ the next to
nearest number place. The binding of $Q$ has no effect on the references to
numbers.

### 2.1 What can an application observe?

In direct reasoning, $P(t)$ means the arithmetic question supplied at $P$, with
the value of $t$ at its open place. The remaining connectives and quantifiers
have their ordinary direct readings. A universal statement about questions must
hold for each permitted writing. A particular writing and a proof of the
resulting statement suffice for an existential statement.

**Theorem 1.** Replacing a question argument by any other question with
equivalent answers at every numeral preserves the meaning of every formula in
the new language.

_Proof._ More generally substitute number expressions whose values agree with
the old number arguments, and question places whose supplied questions agree
with the old ones. For an equation use the substitution rule for arithmetic
expressions. For an application use that rule and agreement at the resulting
numeral. The logical connectives preserve equivalence. At a number binder,
supply the same new numeral on both sides and shift the old number references.
At a question binder, supply the same question on both sides and shift only the
question references. Both substitutions still satisfy their conditions, so the
argument continues inside the binder. $\square$

No operation in the language asks for the spelling of a question argument.
Someone preparing a new writing may of course read its spelling.

[Language](lean/ReasonProblem/Questions/Formula.lean) ·
[Substitution](lean/ReasonProblem/Questions/Substitution.lean), `substitute` and
`extensional`.

## 3. Which questions can we form?

Call a formula **arithmetic** when it binds only numbers. It can still contain
any finite number of free question places. The quantifiers over numbers need
have no bounds.

For an arithmetic formula $F(x)$ with additional arguments supplied, we ask for

$$
             \exists Q\ \forall x\ (Q(x)\leftrightarrow F(x)).
$$

The place $Q$ is fresh. The rule giving this conclusion is called **arithmetic
comprehension**. We must justify the word “giving.”

**Theorem 2.** One finite procedure on marks takes the formula and two finite
rows of arguments, one of numerals and one of question writings, and constructs
a writing for $Q$. It accepts exactly the prescribed requests. Its result agrees
with $F$ at every numeral.

_Proof._ Read the two rows. They provide the two scopes. Read $F$ with one more
number place open for $x$. Reject an out-of-scope reference or any binder over
questions. Check by writing back that the input has the prescribed form.

At an occurrence $P(t)$, read the formula for $P$ and put $t$ at its available
place. Whenever a number binder in that formula is passed, shift the references
in $t$ past it. For example, the replacement in our opening example gives

$$
                      \exists y\ (x+u=y+y).
$$

The $x$ and $u$ here still refer to the outer places. This treatment would work
just as well had we used the name $x$ for the variable of the existential
quantifier.

Copy the other clauses, carrying out the same operation inside them. No supplied
formula can call for another replacement of a question place. We have an
arithmetic formula with only number places left. Put the supplied numeral
expressions at the parameter places, leaving the one for $x$ available, and
write out the result.

The substitution lemma proves agreement at each application. Induction over the
remaining clauses proves agreement for the whole expression. Substitution of the
numeral expressions preserves their values. The reader restores the rows and the
formula from each well-formed request. Conversely every success has passed the
check that the supplied marks are exactly the marks for the parsed request.
$\square$

In particular our procedure can produce a question of the form “Does this
computation ever finish?” See
[What Can Arithmetic Ask?](what_arithmetic_can_ask.md) for the arithmetic
expression and the obstruction to always answering it.

[Construction](lean/ReasonProblem/Questions/Comprehension.lean), `compile` and
`compiled` · [Finite parameters](lean/ReasonProblem/Questions/Arguments.lean),
`exactly`, `completed` and `rejects` ·
[Current participants](lean/ReasonProblem/Questions/Participants.lean),
`decide`, `outputs` and `produced`.

### 3.1 Is this range arbitrary?

We have just produced one particular writing from supplied writings. Now we
reason about what any proposed interpretation would have to contain.

Compare two ranges of questions by their answers. Say one **covers** the other
if each question of the latter has some question in the former agreeing at every
numeral. The two writings may be quite different.

**Theorem 3.** The arithmetic writings form a least range closed under
arithmetic comprehension, up to coverage.

_Proof._ Theorem 2 gives closure. Now take any range in which the indicated
question exists for every arithmetic formula with given arguments. Take an
arithmetic writing from Section 1.2. The very same formula in the new language,
using no question arguments, is an instance of the closure requirement. Its
interpretation is unchanged by the inclusion. Thus the range covers our writing.
The argument applies separately to each writing. $\square$

We have justified the closure condition by constructing one range satisfying it.
The comparison with any other range requires no operation choosing all the
representatives together.

[Inclusion](lean/ReasonProblem/Questions/Arithmetic.lean), `included` ·
[Coverage](lean/ReasonProblem/Questions/Boundary.lean), `inherits` ·
[Least range](lean/ReasonProblem/Questions/Least.lean), `least`.

## 4. What counts as a proof?

The [direct arithmetic calculus](arithmetic_proofs.md) supplies the logical
rules, equality, the equations for arithmetic and induction. The new rules for
question variables follow those for number variables.

- We may generalize from a fresh place which has no occurrence in the premises.
  Given a universal statement, we may use it at a question place.
- To establish existence we may exhibit a question place with the required
  property. Given existence, we may reason with such a question at a fresh
  place, provided the conclusion and earlier premises do not use that place.
- For any arithmetic body we may use the comprehension conclusion of Section 3.
  This supplies questions with which to instantiate other rules.

Induction applies to **every** formula of the new language. To prove
$\forall x\,G(x)$ supply $G(0)$ and a deduction of $G(Sx)$ from $G(x)$ in a
fresh number place. Here $G$ may quantify over questions. This is stronger
syntax than the body permitted for comprehension.

For example, use comprehension at $P(x+u)$, then generalize over $u$ and $P$.
This proves the displayed statement in Section 1 all at once.

### 4.1 Why trust the rules?

**Theorem 4.** Every direct proof preserves truth under every assignment of the
two kinds of variable in the range of arithmetic writings.

_Proof._ Check the proof from its premises. Theorem 1 and the substitution lemma
justify changing an expression by an equal one and instantiating a quantifier.
Generalization works because the earlier premises still hold under every choice
at the fresh place. When using an existential premise, the conclusion is
independent of the choice at the fresh place. For comprehension use Theorem 2.

For induction fix the other arguments. At B the first proof applies. At a pair
of A with a numeral, use the result for the inside numeral in the second proof.
This uses only the structure of the numeral, whatever $G$ says. The other rules
follow the readings of the logical operations and the proved equations for the
numerals. $\square$

We can also transform the **proof** under substitutions. For example a
substitution of number expressions and a renaming of question places preserve
every rule. On entering a binder, carry each old reference past the new place
and leave that place free for the deduction inside. A comprehension body still
binds only numbers.

[Rules and soundness](lean/ReasonProblem/Questions/Deduction.lean),
`Proof.sound`, `proven` and `consistent` ·
[Substitution in proofs](lean/ReasonProblem/Questions/Transform.lean),
`specializeAt` ·
[Arithmetic proofs](lean/ReasonProblem/Questions/Arithmetic.lean), `fromBook`.

### 4.2 Can we use classical reasoning?

Define the classical calculus by permitting the removal of two negations. We
give two checks on this extension.

First, interpret the arithmetic writings by the
[negative reading](what_classical_proofs_give.md) with absurdity as the fixed
conclusion. In the larger language also put two negations around absurdity,
equations, conjunctions, disjunctions and existentials after interpreting their
parts. Keep implication and universal quantification. For an application use the
interpreted arithmetic writing.

Every result of this reading is **stable**. A proof of its double negation
suffices to prove it. For the marked clauses cancel two of four negations. For
implication use stability of its conclusion. For universality use stability
separately at the given argument. For a question argument this holds by the
arithmetic translation. Thus the extra rule preserves the new reading. In using
an existential or disjunctive premise it suffices to reach a stable conclusion.
If its denial were given, either witness or either alternative leading to that
conclusion could be ruled out, contrary to the premise. The soundness proof of
Section 4.1 now works with this reading. The construction in Theorem 2 gives an
actual writing with this interpretation too.

Second, translate a classical **proof** into a direct proof. For this
translation put two negations around equations, applications, disjunctions and
both kinds of existential after translating their parts. Keep the other clauses,
including conjunction and absurdity. Write $F^*$ for the result. This syntactic
prescription works with direct question arguments, whose answers have no assumed
stability.

**Theorem 5.** From any classical proof of $F$ with premise $H$ we can construct
a direct proof of $F^*$ with premise $H^*$. In particular, a classical theorem
gives a direct theorem of the translated formula.

_Proof._ Construct a direct proof of stability for each translated formula by
the preceding argument, taking conjunction component by component. Translation
commutes with substitution in both sorts. When a rule would remove a disjunction
or an existential, use stability of the translated conclusion. Equality
substitution similarly works under the double negation on the equation. The
induction rule uses exactly the translated body. Stability accounts for each
classical removal of two negations.

Consider comprehension. $F^*$ still binds only numbers when $F$ does. By direct
comprehension obtain $Q$ satisfying $Q(x)\leftrightarrow F^*(x)$. Then

$$
                     \neg\neg Q(x)\leftrightarrow F^*(x).
$$

For the forward implication use stability of $F^*(x)$. For the reverse
implication use $Q(x)$ itself. Generalize over $x$, supply this $Q$ and
introduce the double negation on existence. This is exactly the required
translated conclusion. $\square$

A translation of a derivation and an interpretation of the meanings of the
question arguments are different checks. Neither licenses a decision about the
answer to an arbitrary writing.

[Stability](lean/ReasonProblem/Questions/Negate.lean), `stable` ·
[Translation](lean/ReasonProblem/Questions/Transfer.lean), `witnessOf`,
`translate` and `consequence` ·
[Earlier classical proofs](lean/ReasonProblem/Questions/Arithmetic.lean),
`fromPA`.

## 5. Can we check an actual inscription?

For this construction supply two writings, a proposed conclusion and a proposed
proof. Specify which calculus to use. We check those marks without settling any
quantifier in the conclusion by trying its possible arguments.

**Theorem 6.** The check always returns a unique answer on these inputs. For
each closed formula $F$ an accepting proof inscription exists exactly when the
specified calculus derives $F$.

_Proof._ Use a second presentation of proofs. A proof begins with a permitted
initial line, combines a proof of an implication with a proof of its premise, or
closes a fresh place of either sort universally.

Each initial line has a derivation by the rules of Section 4. Conversely
translate a deduction from $H$ of $F$ to a proof of $H\to F$. For example two
proofs under $H$ of $U\to F$ and $U$ use the initial line

$$
       (H\to(U\to F))\to((H\to U)\to(H\to F)).
$$

For generalization first close the fresh place over the implication. Move the
universal binder past $H$ using the line for this purpose. In that line $H$ has
been shifted past the new place. The same construction works for either sort.
For a deduction without premises use $0=0$ as $H$ and supply its proof. The
formalization gives the transformations for every rule.

Write out the tree of this second proof using the
[two-mark layout](arithmetic_proofs.md#7-can-the-proof-itself-be-a-collection).
At a leaf the reader uses the rule tag and its arguments to reconstruct the
line. For comprehension it checks the absence of question binders. For double
negation elimination it checks the selected calculus. At an implication step it
compares the required premise with the actual conclusion of the second proof. At
the end it checks the requested goal. All these tests examine finite writings.
Every acceptance carries the reconstructed derivation and each proof survives
writing and reading. The earlier Similarity reader recovers exactly one finite
writing for each input participant on the two ends with both ends contributing.
$\square$

The checker is a terminating calculation on recovered marks. The Lean proof
includes the Similarity readings and the calculation on the marks. It gives no
instruction count or particular fixed computer table for that calculation.
Existence of a proof, where no candidate is supplied, is a separate question.

[Two presentations](lean/ReasonProblem/Questions/Lines.lean), `same_theorems` ·
[Initial lines](lean/ReasonProblem/Questions/Steps.lean), `inscribe_ok` ·
[Checker](lean/ReasonProblem/Questions/Verify.lean), `recovered` and
`exact_range` · [Participants](lean/ReasonProblem/Questions/Participants.lean),
`total` and `exactly` · [Tests](lean/ReasonProblem/Questions/Tests.lean).

## 6. How much have we assumed?

The constructions need current individuals, lawful Collections and, to read
opaque participants, the derived Similarity reader. The descriptions, their uses
and the proof format are definitions. The general justifications use reasoning
on the form of a completed expression, including a completed proof. The
verification of soundness takes place in the surrounding logic. The
[Lean audit](lean/README.md#running-the-checks) separates the results on
writings from the use of the space paper's comparison theorems.

For comparison, the restriction on comprehension is the one in
[Simpson, _Subsystems of Second Order Arithmetic_, Definitions I.3.1–2](https://assets.cambridge.org/97805218/84396/excerpt/9780521884396_excerpt.pdf#page=6).
We allow the full induction scheme. The system usually denoted $\mathsf{ACA}_0$
uses a more limited induction requirement. Theorems 4 and 5 concern the explicit
rules above. We make no identification of all their consequences with those of
another formal system.

What about a body $F$ with even **one** quantifier over questions?
[Can We Write a Question about Truth?](a_question_about_truth.md) constructs
such a body, shows precisely why the old writings do not suffice and exhibits a
larger range using the same individuals.
