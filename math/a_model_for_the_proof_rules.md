# A Model for the Proof Rules

_Written by OpenAI Codex under the direction of Max Kanat-Alexander._

_December 17, 2026_

## Abstract

We give a model of a proof language for reasoning about possible answers and
apply it to the problem of interpreting set theory. The model satisfies
comprehension for every formula of that language. There is a specific predicate
it omits. There is also a specific sentence that is true on ordinary finished
writings and false in the model.

Suppose an interpretation supplies its own signs and its own way to inspect the
proofs. Which facts about the inspection can we transfer back, even if we cannot
choose names for all the interpreted values? We prove the transfer for a single
closed predicate by constructing a formula for each predicate we use. The
argument is checked in Lean. It uses classical cases explicitly and does not
require Choice.

## 1. Why construct another model?

We want to determine which set axioms we can **prove** from reasoning about
finite writings and all permissible systems of answers. Let $T$ be the
[particular calculus](limits_of_proofs_about_possible_answers.md#2-a-calculus-we-can-read)
with writing and predicate variables. It includes classical logic, induction on
writings and comprehension for every formula with parameters. These are
deliberately generous rules for an upper bound. We have not derived
comprehension from a rule of Similarity.

One way to disprove a claim of provability in $T$ is to find any model in which
the claim fails, as long as every theorem of the calculus is true there. The
model need not be a possible drawing or a model of physical creation. Its
purpose is to test the proof rules.

For a first example, recall how to describe provability. A proof is a finite use
of the [rules](lean/ReasonProblem/Diagrams/ProofBook.lean). Each rule supplies a
mark when given its premise marks. A predicate $U$ is **closed** when for every
assignment to the slots of a rule, if it holds at the premises, it holds at the
conclusion. Write $C(U)$ for this condition on the whole finite list. The
formula

$$
D(x)=\forall U\,(C(U)\to U(x))
$$

holds for each mark $x$ that has a proof. In the usual reading on finished
writings with all predicates, the converse follows by taking $U$ to mean “has a
proof.”

Here is the single sentence we will test. The calculus has an output tag $b$. A
proof of $x=\bar t\to p(x)$ gives the mark $[b,[t,\ulcorner p\urcorner]]$. Use

$$
q(x)=\neg D([b,[x,x]]),\qquad a=\ulcorner q\urcorner,\qquad g=[b,[a,a]].
$$

The
[earlier proof](limits_of_proofs_about_possible_answers.md#3-one-question-the-calculus-cannot-settle)
uses a soundness check on finished writings to show $q(a)$ and rule out a finite
proof of $g$. In particular there is no proof of $x=\bar a\to q(x)$.

**Theorem 1.** There is a model $M$ in which the following statements hold.

1. Each closed well-formed sentence with a derivation in $T$ holds.
2. Comprehension holds for formulas with arbitrary parameters, and induction
   holds for every predicate in the model.
3. Literal writings are equal exactly when they are the same writing.
4. Every predicate in $M$ closed under the rules contains the reading of $g$.

So $D(g)$ holds in this model, even though $g$ has no finite proof.

**Theorem 2.** Consider a proposed reading in $M$ of another alphabet with a
blank and a bracketing operation. Suppose its values have names given by
predicate letters. Suppose validity, equality of values, the blank, the graph of
bracketing and membership in a particular predicate $W$ all have formulas in
$M$. If $W$ is closed under the proof rules on that alphabet, it contains that
alphabet's reading of $g$.

There is no requirement that the two alphabets have the same values, that the
model recognizes every internal writing as a literal, or that the name of an
interpreted value is unique.

## 2. A consistent decision on each formula

Use finished binary signs for the free letters of both sorts. The two sorts have
separate slots. A **layout** puts the free letters into slots. We allow any
assignment, including two letters at the same slot. Use the
[slot conventions of $T$](limits_of_proofs_about_possible_answers.md#21-formulas)
to write the formulas with their bound variables.

Let $c\vdash p$ mean that for every layout there is an actual proof in $T$ of
the corresponding writing of $c\to p$. Call $c$ possible if $c\not\vdash\bot$.
These meanings refer to the rules of inference. They are separate from the space
paper's test for the consistency of an Observer's decisions.

We start with a possible formula

$$
c_0=\neg (x=\bar a\to q(x)).
$$

Use one fixed free letter $x$. If this formula entailed falsehood, we could
place $x$ at the first slot and use double-negation elimination in $T$ to get
the proof ruled out in §1.

### 2.1 One decision

Suppose the current formula is $c$, and the next formula to consider is $p$. If
$c\land p$ is possible, keep it. Otherwise keep $c\land\neg p$. The latter must
then be possible. Indeed, if it implied falsehood, discharging the last
assumption and eliminating double negation would give $c\vdash p$. A refutation
of $c\land p$ would then refute $c$.

The check on derivability in this prescription can be undecidable. We use
classical cases in the reasoning about $T$. This gives no procedure for an
Observer to run.

### 2.2 When a universal statement is denied

If $p=\forall y\,r(y)$ and we kept its denial, write $c'$ for the strengthened
assumption. Also keep $\neg r(k)$ with a fresh letter $k$ of the appropriate
sort. Concretely let $k$ be the bracket of the codes of $c'$ and $p$ under the
identity layout. Each free letter is a subtree of the code in which it occurs.
Passing under binders attaches additional brackets to the letter without
deleting it. A writing cannot be strictly inside itself. Thus $k$ occurs free in
neither formula.

If this extension caused a contradiction we would have $c'\vdash r(k)$. In any
layout, put $k$ first, shifting each of the old slots of that sort one place
deeper. In the new layout we have a proof with the shifted premise and the body
of the original universal statement. Generalize it and move the premise out by
the quantifier rule of $T$. The certificates for the shifts come from the
formula's syntax. We obtain $c'\vdash p$, contradicting the possibility of $c'$.

This is the witness step of a Henkin construction. It works separately for both
sorts. The use of **every** layout in the definition of entailment allows the
move to a fresh first position without modifying an arbitrary raw proof.

### 2.3 All decisions together

Label a formula by the Collection numeral for its writing in the identity
layout. The writing distinguishes the constructors and the slots. The slot map
stays injective on passing a binder, since old slots are prefixed by one bracket
while the new slot is blank. Induction on a formula shows that equal writings
come from equal formulas. The
[sign labelling](lean/ReasonProblem/Diagrams/Forks.lean) is also injective.

Starting at $c_0$, carry out §§2.1–2.2 at each label. If there is no formula
there, keep the current assumption. More precisely we use a relation between a
label, the old assumption and the new one. Each step exists by classical cases
and has a unique result. Induction on a finished numeral gives a unique possible
assumption at that stage. A later assumption entails each earlier one, by
projection and composition.

**Accept** a formula if some such assumption entails it. The two witnesses for a
pair of accepted formulas can be brought together at the later stage. Therefore
acceptance respects application of implications and conjunction. Falsehood
cannot be accepted. Exactly one of $p$ and $\neg p$ is accepted since the step
at the label of $p$ makes a decision. A denied universal has its indicated
denied instance.

We have used neither a choice of a proof at each step nor a given sequence of
earlier events. An acceptance witness refers to one finite stage.

## 3. From acceptance to a model

Use all terms on free writing letters for the writing sort. Interpret a literal
by the corresponding literal term and combine terms by a bracket. Two terms are
equivalent when their equality is accepted. For the predicate sort use the free
predicate letters. Letter $i$ holds at term $t$ exactly when $i(t)$ is accepted.

The equality rules give reflexivity, symmetry, transitivity and substitution in
both positions of a bracket and in the input of a predicate. No quotient
construction is needed. The literal equations identify each literal with the
result of assembling its finite writing from the blank and brackets. The
equations distinguishing blank from a bracket and recovering both parts prove,
by induction on a literal, that two different literals cannot be equivalent.

To test a formula at an assignment, substitute the corresponding terms and
predicate letters for its free variables. Under a binder shift the old variables
and preserve the new slot. Inducting on the formula gives the substitution marks
required by the proof book.

**Truth lemma.** A formula holds at the given assignment exactly when its
instance is accepted.

_Proof._ Atoms use the definitions. Conjunction uses the projections and the
construction putting two accepted formulas together. For implication, acceptance
gives the forward rule. Conversely, if accepting the premise would give
acceptance of the conclusion, consider the decision on the premise. If accepted,
prefix the accepted conclusion with the premise. If denied, the premise under
its own denial would give falsehood, which implies the conclusion by the
classical rule. Discharge the premise.

An accepted universal gives acceptance of each instance by specialization in
$T$. If it is denied we have a denied instance, using §2.2. This works for a
term as input to a writing quantifier and a letter as input to a predicate
quantifier. In each case the substitution under the binder followed by
specialization gives precisely the extended assignment. This proves the two
quantifier steps. $\square$

_Proof of Theorem 1._ A proof of a closed sentence can be prefixed by any
assumption. The layout makes no difference to the writing of this sentence.
Apply the truth lemma. For induction and comprehension with parameters use the
corresponding provable formulas at the specified slots. In particular, when $p$
is a formula on a variable $x$ with parameters, we obtain a letter $i$ such that

$$
\forall x\,(i(x)\leftrightarrow p(x)).
$$

The skipped slot for $i$ in the proof of comprehension ensures that $p$ still
has the original parameters. We can thus apply induction to any such formula.

The initial assumption is accepted. Consequently $x$ there is equivalent to
$\bar a$ and $q(x)$ is false. Unfolding the formula for $q$ gives
$D([b,[x,x]])$. Each premise and conclusion of a rule is a term in its slots.
The literal equations show that the formula for closure tests the rules using
the model's own bracket and blank. Substitution of equivalent inputs now gives
$D(g)$. $\square$

### 3.1 Where are the missing predicates?

For example, consider the following predicate on terms, described **from
outside** the model. It holds at $t$ if there is a predicate letter $i$ for
which $t$ is equivalent to the literal for the sign spelling $i$, and $i$ does
not hold at $t$.

At the literal for $j$, only $i=j$ can qualify, by the literal equality test. If
the predicate were represented by a letter $j$, applying it to this very literal
would give $j(\bar j)\leftrightarrow\neg j(\bar j)$. Therefore no such letter
exists. By comprehension the predicate cannot have a formula in $M$, even with
parameters. Inside the language there is no operation that gives the spelling of
a predicate letter from the predicate.

## 4. Transferring one closed predicate

Let the other alphabet have blank $o'$ and bracket $J$. Allow an equivalence of
values respected by $J$ and by $W$. A predicate letter in $M$ may name a value.
Require the following conditions.

- Every value has a name. Any two values with the same name are equivalent.
  Equivalent values have the same names.
- Letters with the same answers are interchangeable as names.
- We have formulas in $M$ for the five tests of Theorem 2 on names. The bracket
  test checks that the third letter names the bracket of the values named by the
  first two. We allow fixed parameters in all these formulas.

In particular we do not have a function in $M$ choosing names. We must show that
**one** predicate on its terms is available.

### 4.1 Local readings

A table consists of two predicate letters $d,r$ in $M$. At a term $u$ in the
domain $d$, read the row with answers $r([u,z])$ as $z$ varies. Comprehension
gives a letter for that row whenever we need one. Ask for the following
conditions.

1. Each included row names a value.
2. If the blank is included, its row names $o'$.
3. If $[u,v]$ is included, $u$ and $v$ are included and its row names the
   bracket of their values.

These are formulas. For example, that $i$ names the row at $u$ means
$\forall z\,(i(z)\leftrightarrow r([u,z]))$. Use existentially quantified
letters satisfying this test to apply the five given tests. Call a table
satisfying the three conditions good.

Two good tables give equivalent values at every common input. Fix the tables as
parameters. On the input $u$ use the formula “if both include $u$, their rows
name the same value.” This holds for the blank. At a bracket both inputs are
included by each table, so the induction hypotheses and the compatibility of $J$
give the result. This induction is inside $M$ and uses a formula we just
specified.

Two good tables can be combined. Take the union of their domains. Use the first
table's row wherever defined and the second table's row at new inputs. This is a
formula on pairs, since a bracket has unique parts up to equivalence. For an
entry drawn from the second table, either of its inputs might now be read from
the first. The agreement at common inputs preserves the equation for that entry.

### 4.2 Every term has a reading

Induct in $M$ with the formula “some good table includes $u$.” For the blank use
a table with one entry and any name for $o'$. For a bracket combine tables for
the two inputs. If the bracket is already included we are done. Otherwise take a
name for the bracket of their values and add that row. Comprehension gives the
new domain and answers by a case on equality to the new input. No old entry
changes. The new row has exactly the required inputs and value, using the
uniqueness of parts of a bracket.

Write $R(u,y)$ to mean that some good table includes $u$ with value $y$. This is
a relation **between** the two readings. Every term has a related value, unique
up to equivalence. The proof at the blank and the bracket shows that these
operations preserve the relation.

### 4.3 The transfer

_Proof of Theorem 2._ The following condition has a formula on $u$ in $M$. There
are two letters giving a good table containing $u$, and its row at $u$ passes
the test for $W$. Comprehension supplies a letter $i$ for this predicate. If
$R(u,y)$ then

$$
i(u)\quad\longleftrightarrow\quad W(y).
$$

The two directions use, respectively, uniqueness up to equivalence and the given
table witnessing the relation.

Take any rule, with arbitrary inputs in $M$. Supply related values in the other
alphabet for those finitely many slots. Every mark is a fixed pattern of slots,
constants and brackets. The two readings of the mark remain related. Thus if $i$
holds at each premise, $W$ holds at their readings in the other alphabet.
Closure puts the conclusion in $W$, so $i$ holds at the conclusion. Repeating
this argument for the list of rules proves $C(i)$ in $M$.

Theorem 1 gives $i(g)$ in $M$. The two readings of the particular literal $g$
are related by induction on its writing. Hence $W$ contains the other reading of
$g$. $\square$

## 5. Consequence for the problem of set theory

We can now rule out a proof in $T$ of **any** closed sentence which, if true in
$M$, would give the alphabet and five tests of Theorem 2 with a closed $W$
missing $g$. This is the
[checked theorem](lean/ReasonProblem/Diagrams/NoCertificate.lean)
`noCertificate`. We do not have to prove all the claims about local readings
once more in the Hilbert rules of $T$.

For the proposed set-theoretic application, the remaining requirement is
substantial. From the **translated set axioms under test** one has to build the
interpreted alphabet and the internal inspection of the proof rules, and justify
the five tests on its names. There is a
[written construction](limits_of_proofs_about_possible_answers.md#4-what-would-the-proposed-set-axioms-prove).
Theorems 1 and 2 on their own do not verify that construction.

The [Lean index](lean/README.md#a-model-for-the-proof-rules) lists the modules.
The proof book and its finite inferences are explicit syntax. The model argument
takes classical cases as a displayed hypothesis where needed. No simultaneous
choice of names, axiom of Lean, external set theory, built-in number type or
history of creation is used.
