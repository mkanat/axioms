# What Do the Axioms Supply?

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

_December 17, 2026_

## Abstract

Can we say what an arithmetic sentence means before we have a separate system of
numbers? We give a reading directly on the individuals and Collections of
[Space From Reason Alone](../space/space_from_reason_alone.md). It works even
for sentences with alternating quantifiers over numbers and written questions.
Every choice of two distinct individuals gives the same answers. We prove that
two are necessary for the specified task, characterize the changes of notation
that preserve meaning, and give procedures for reading both kinds of input. We
then trace which results about proofs, computation and analysis have a finite
construction and what goes into their justification.

Three individuals suffice for a further interpretation in the proof. The
possible Similarity answers on those individuals represent every predicate on
the numerals in the surrounding proof. This claim implies excluded middle. For a
language with bounded number quantifiers we can answer questions about all those
systems by trying finite writings. We also distinguish proving the existence of
a limit without a rate from finding it by finite work.

A proof may quantify over all finite expressions and every lawful completion of
a record. That freedom applies throughout this paper, including when we justify
a single construction. The Observer's actions and the reasoning used to choose
them must always finish in finitely many steps.

## 1. What is this Collection?

Take two distinct individuals A and B. Form

$$
                     (A,(A,(A,B))).
$$

What is it?

Under the convention of
[Mathematics from Collections](mathematics_from_creation.md) it is three. Start
at B for zero. Each time we pair A with what we have, we get the next numeral.

Now start with $(A,B)$ and use A and B as two marks we can attach. We have
attached A twice. In
[Quantifying over Written Questions](quantifying_over_written_questions.md)
these two marks are the entire spelling of the question that always answers no.

![The numeral starts at B. The empty writing starts one pairing later. At three the writing has two A marks.](figures/two_readings.svg)

_Figure 1. Each arrow pairs the current participant with A. The two readings
start one pairing apart._

Suppose we put this participant in both places of $P(x)$. The question says no
about three. Put it in both places of $x=y$ and the answer is yes. We have made
no change to the Collection or to any Similarity judgment.

A procedure that returned just “three” would be right about the numeral. It
would also have missed a whole question. The example raises three issues.

1. Where does the distinction between a number and a question come from?
2. How can we tell whether any of our conclusions depend on this peculiar choice
   of spelling?
3. When a proof says we can have an answer, what exactly can we give the
   Observer to do?

### 1.1 The starting point

The
[space formalization, §§3 and 8](../space/formalized.md#3-finite-expressions-and-contributions)
distinguishes a description $[X,Y]$ from an instruction to form $(X,Y)$. Write
$X\sim Y$ in this paper for sameness by regrouping. We may interchange the two
entries, replace $[X,X]$ by $X$, or exchange the middle two slots in

$$
                 [[X,Y],[U,V]]\sim[[X,U],[Y,V]].
$$

We may do this inside a larger description and use the equations in either
direction. These are the
[regrouping rules](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Foundations/Regrouping.lean).
A description is **legal** if every leaf names an existing individual and every
pair has legal, distinct members. In particular $[X,X]$ can occur in a proof of
an equation. It is never an instruction to make a Collection of X with itself.

The
[rule of Construction Reasoning](../space/space_from_reason_alone.md#36-proof-vs-construction)
applies to construction. We cannot find a numeral by first trying _all_
descriptions. In a proof we can ask what would follow for **any** finished
description. We can also consider
[all compatible answers at once](../space/formalized.md#5-records-and-consistency),
even when there are infinitely many permissible questions. This is the
distinction behind the
[question about general proofs](../proof/proof_from_reason_alone.md#122-which-question-havent-we-answered).

The proof below uses ordinary logical inference, reasoning by cases and
induction on finished expressions.
[Section 7.1](#71-objects-problems-and-proofs) explains how the meaning of
“finished” can justify this induction rule. We identify where we use earlier
theorems, including the stronger results about Similarity. We neither give the
Observer access to the logic of the verifier nor derive that logic from itself.

### 1.2 Where do A and B come from?

We can use any two distinct individuals already present. The proofs on
descriptions need no comparison among them. To read a participant whose
description we lack, we will also use a third distinct individual C.

We can supply all three roles. From any lawful finite stage, including the empty
one, the
[continuation theorem of the space paper](../space/formalized.md#34-proof-of-extension-while-preserving-earlier-answers-t8)
allows three successive Creations, preserving the earlier answers at each step.
We use the resulting individuals at the same stage. Nothing in a later
calculation needs to retrieve an earlier universe. The proof of continuation
uses the space laws. The calculations require no positions or dimensions.

## 2. Reading a statement without a number system

Here and in Section 3, reading a statement means specifying its meaning in the
proof. Section 4 asks what an Observer can recover from one actual input.

### 2.1 Which participants can fill the places?

Keep A and B fixed. Use the following two rules.

- A **numeral** is B or the result of pairing A with a numeral. A number place
  accepts any legal description that regroups to such a numeral.
- A **question** is a finite arithmetic formula with one available number place
  and no other free places. Inscribe its marks on $(A,B)$, attaching the last
  mark first. A question place accepts any legal description that regroups to
  such an inscription.

The word “question” here refers to a formula. A Similarity question is a
particular permitted act of the Observer. We will use those acts to read a
formula without necessarily answering it.

The two rules are definitions. For example, the axioms do not tell us to use B
for zero. Once we choose the first rule,
[Why Does Induction Work?](why_induction_works.md) shows that the following
local requirements already force exactly its range. Accept only legal
descriptions, accept equivalent legal descriptions together, start at B, allow
pairing with A, and require that every accepted participant be B or such a
pairing with another accepted participant. A chain of predecessors cannot
continue indefinitely in a finished expression. See
[Induction](lean/ReasonProblem/Rewriting/Induction.lean), `realized`, and
[Data](lean/ReasonProblem/Ground/Data.lean), `local_laws`.

Here we already have a finished description of each candidate. Even if we change
its spelling at every step, a single occurrence of B in the original writing
bounds the entire chain of predecessors. Before we choose which pairings mean
numbers, we can ask a more basic question. Why do the formation rules justify
induction on the writing itself?

### 2.2 How do we read an equation?

For each occurrence of a number variable, use a literal numeral to which its
assigned participant regroups. Read zero as B and successor as pairing with A.
Write $Sx=(A,x)$. Read the other two operations by the rules

$$
\begin{aligned}
 B+y &= y,       & Sx+y &= S(x+y),\\
 B\cdot y &= B,  & Sx\cdot y &= y+(x\cdot y).
\end{aligned}
$$

These are substitutions on the literal spelling of the first argument. At an
equation compare the two resulting descriptions by regrouping.

Why insist on the literal spelling? We can write one as $(B,A)$, but removing
its first entry would now remove B. The definition asks for a literal numeral
related to the given participant. Section 4 gives an actual way to find it.

**Lemma 1.** Every arithmetic expression with admissible number arguments has
exactly one literal result. Its formation is legal.

_Proof._ The [formation proofs](lean/ReasonProblem/Formation/Numeral.lean) show
that every literal numeral is legal and that two equivalent literal numerals
have the same spelling. Their argument starts with the two forms of a finite
spelling. A measure of the contribution of B is positive at every step and
decreases at each pairing. The calculation uses pairs of numeral descriptions
and their rules of arithmetic, proved first on the spellings. This is how we can
check that the distinctions survive regrouping without assuming the conclusion
about participants.

The variable case follows. At zero there is just B. At a successor the unique
preceding result can be paired with A. At a sum or product, apply the displayed
substitutions to the two unique results. Both substitutions produce literal
numerals. Induction on the expression finishes the proof. $\square$

See [Expressions](lean/ReasonProblem/Ground/Expressions.lean), `occurs`,
`formed` and `computes`. The proof of uniqueness for an expression only uses its
actual variable occurrences.

### 2.3 How do we read a quantifier?

Arithmetic formulas use equations, absurdity, the logical connectives and
quantification over number places. The larger language adds $P(t)$ and
quantification over question places. Either kind of quantifier can occur inside
the other.

Read $P(t)$ by taking a question inscribed at $P$ and reading its arithmetic
formula with the result for $t$ in its open place. The inscription determines a
unique formula. Different strings of marks give distinct participants by
[the inscription theorem](lean/ReasonProblem/Formation/Inscription.lean), and
[writing followed by reading](lean/ReasonProblem/Questions/Writing.lean) returns
the original formula. The formula itself only quantifies over numbers, so the
definition of application is already available when we read the larger language.

Read “for every” as requiring the body for each legal participant accepted in
that place. Read “there exists” as requiring such a participant satisfying the
body. Use the ordinary direct meanings of the connectives. These clauses give
the **direct reading**.

We also use the **negative reading** that verifies the classical proof rules.
Put double negation around absurdity, equations, conjunctions, disjunctions and
both kinds of existence. Leave implication and the two universal quantifiers as
they are, applying the translation inside them. At an application use the
negative reading of the arithmetic question. In particular, a proof of a
translated existence claim need not give a witness.

The [definitions](lean/ReasonProblem/Ground/Language.lean) through `Sentence`
use finite syntax, legality and regrouping. Even the type of numeral
descriptions used in our earlier arithmetic proofs is absent from the definition
of what a sentence means. Neither reading gives a procedure for deciding every
sentence.

## 3. What can we change?

### 3.1 Changing the individuals

**Theorem 1.** In either reading, every closed sentence has the same meaning on
any two distinct individuals as on any other such pair. The two pairs can even
belong to different systems. For a formula with parameters, the result holds
whenever the parameters carry the same numerals and questions.

_Proof._ Compare the reading on participants with the earlier reading on
writings. For this comparison we can bring back the two sorts of descriptions
used in the earlier proof. They are

- [literal numerals](lean/ReasonProblem/Current.lean) on two formal labels, and
- [finite inscriptions](lean/ReasonProblem/Questions/Writing.lean) of arithmetic
  questions.

Relate a participant to a description when the participant regroups to that
description written with A and B. On either side of either relation we can
supply the other side. For example, given a question, inscribe it. Given an
admissible question argument, take the formula it bears. We only need this for
the argument under consideration.

For equations, Lemma 1 gives exactly the earlier calculation on descriptions.
Regrouping the results is equivalent to equality of those descriptions. This
gives the comparison for arithmetic formulas by induction. At a universal
quantifier, take an argument on the side on which the answer is required. Obtain
its mate on the other side. Apply the hypothesis there and transfer the result
back. At an existential quantifier, transfer the given witness along with the
result. Equivalence is preserved by each connective, including double negation.

We can now compare applications. Use the arithmetic result for the question read
at $P$, with the two related values of $t$. Induct again, this time on formulas
of the larger language. The same quantifier argument works in both sorts. In
particular the conclusion for a sentence relates it to one reading on
descriptions that mentions neither A nor B. Apply the result for each of the two
pairs. $\square$

The general argument for a change of range is in
[Quantifiers](lean/ReasonProblem/Ground/Quantifiers.lean), `Range.all`,
`Range.some` and `evaluate`. See also
[Interpretation](lean/ReasonProblem/Ground/Interpretation.lean), `inner`,
`meaning`, `realized`, `regroup` and `independent`.

Two details matter here. First, the comparison works in both directions. A
participant cannot supply an extra numerical answer that the arithmetic missed.
Second, the proof requires no selection of representatives for an infinite
family. For an open formula with a finite list of free places we can obtain all
the mates by adjoining one place at a time. See
[Choice](lean/ReasonProblem/Foundations/Choice.lean), `finite`, and
[Data](lean/ReasonProblem/Ground/Data.lean), `assign`.

### 3.2 Changing the spelling

Suppose we invent a new way $F$ to write each arithmetic question as a legal
participant. Keep the numerals and the grammar fixed. A question place now
admits any legal description equivalent to some $F(P)$. When applying it at $x$,
ask whether it bears **some** question whose answer at $x$ holds. Could this
choice of “some” change the meaning?

**Theorem 2.** Fix either reading. The new spelling preserves the meaning of
every formula with its supplied arguments if and only if

$$
        F(P)\sim F(Q)
          \quad\Longrightarrow\quad
        \text{for every numeral }x,\quad P(x)\leftrightarrow Q(x).
$$

_Proof._ Suppose all meanings are preserved. Use the formula consisting of just
one application, with both places free. Put $F(P)$ in the question place. If
$F(P)\sim F(Q)$, this same argument may be supplied for $P$ or for $Q$. At each
numeral the one application must give both readings.

Conversely, the displayed condition makes the answer to an application
independent of which question its argument bears. Every question has an
admissible inscription because each $F(P)$ is legal. Every admitted argument has
a question by the definition of admission. These are exactly the two directions
and the application case needed for the second induction of Theorem 1. $\square$

This is a test of _meaning_. It does not decide whether two arbitrary questions
agree everywhere. Nor does it supply an algorithm for evaluating an arbitrary
proposed $F$. In particular the theorem says nothing about preserving the cost
of reading a writing. The necessity proof uses parameters. Agreement just on
closed sentences is a different requirement.

[Convention](lean/ReasonProblem/Ground/Convention.lean) gives the exact
statement, `criterion`. Here are three
[checked examples](lean/ReasonProblem/Ground/Examples.lean).

1. Prefix every inscription by B. This keeps all the questions distinct and
   separates them from every numeral.
2. In this new notation give absurdity the same inscription as the conjunction
   of absurdity with itself. The two formulas are different. The change
   preserves every meaning.
3. Give all questions one inscription. Absurdity now shares an inscription with
   $0=0$. Even one application fails the test.

### 3.3 How much overlap was there?

**Proposition 1.** In the original notation the only participant that can fill
both places is three, up to regrouping. The only question it bears answers no at
every numeral.

_Proof._ Follow the contribution of B. At B it is the whole. At any other
numeral it is at most half. In an inscription it is strictly between zero and
the whole. An outer B mark makes it strictly greater than half, so the
inscription cannot then be a numeral. An outer A mark lets us cancel a common
halving and continue with the remaining marks. Thus no mark in an inscription of
a numeral can be B.

Look at the [writing rules](lean/ReasonProblem/Reading/Layout.lean). Every
one-place arithmetic formula except absurdity has at least one joint in its
syntax tree. Recording a joint uses B. Absurdity has just the two A marks, which
give the example in Section 1. $\square$

See [Overlap](lean/ReasonProblem/Ground/Overlap.lean), `no_B`, `only_one`,
`overlap` and `always_no`. The same calculation proves the separation in example
1 above.

### 3.4 Are two individuals necessary?

**Theorem 3.** We can give every arithmetic question a legal participant so that
questions sharing a participant agree on every numeral if and only if there are
two distinct individuals.

_Proof._ With two individuals the prefixed spelling works. Conversely, the
question $0=0$ and absurdity need inequivalent legal participants. If both are
individuals we are done. Otherwise descend a finished legal grouping until we
find a pair of individual members. They are distinct by legality. $\square$

[Minimum](lean/ReasonProblem/Ground/Minimum.lean) proves `minimum`. On the
question side of that equivalence, agreement is tested on formal numeral
**descriptions**, so even the necessity argument makes sense before we have two
individuals. It would be circular to assume the existence of the numeral
participants to prove the lower bound.

The specified task is to convey the question by **one participant** with an
answer determined by it and the numeral. Additional information in the choice of
a role, an external description or a remembered instruction would change the
task.

## 4. Can we find out what we were given?

To use a proof about arbitrary admissible inputs we still have to distinguish
the inputs in a particular construction. Consider the two ways of giving someone
the example in Section 1.

### 4.1 Given the description

**Lemma 2.** Every description on two labels regroups to exactly one of A, B or
an inscription on $(A,B)$. There is a terminating calculation of this form.

_Proof._ Write $M=[A,B]$ and let the empty string denote M. A front mark $i$ on
a string $w$ denotes $[i,w]$. We use square brackets throughout the calculation
because its input may be malformed as a construction.

Pairing two endpoints gives an endpoint or M. Pairing an endpoint with a string
puts a mark at the front. To pair M with the empty string use $[M,M]\sim M$. To
pair M with a nonempty string, let $j$ be the mark other than $i$. Then

$$
        [M,[i,w]]\sim[[i,j],[i,w]]
          \sim [[i,i],[j,w]]\sim[i,[j,w]].
$$

This gives a string in each case. Finally, to pair two nonempty strings, use

$$
                 [[i,u],[k,v]]\sim[[i,k],[u,v]].
$$

First combine the two shorter strings $u,v$. If $i=k$, prefix the result with
$i$. Otherwise pair it with M by the preceding rule. The recursion terminates on
the tails. This gives the calculation for each branch of the input description.

A string uses both labels and cannot be an endpoint. Uniqueness among strings
follows from the inscription theorem. Thus the two calculated forms are
identical exactly when the two inputs regroup to each other. $\square$

[Normal](lean/ReasonProblem/Ground/Normal.lean) checks the calculation,
including `pair_middle`, `pair_text`, `canonical` and `criterion`.

For an instruction to construct something, we must still check the **original**
description for legality. For example $[M,M]$ normalizes to M and fails that
check. For numeral recognition use the
[finite search bound](lean/ReasonProblem/Rewriting/Recognize.lean) obtained from
an occurrence of B.

For a question, parse the calculated marks, then write the result back and
compare with the original participant. This last check also lets us handle a
larger alphabet. To obtain a candidate, temporarily read every label other than
A as B. A genuine inscription survives the substitution. A foreign label cannot
pass the final regrouping test on the **unchanged** description. Equality of
written labels suffices for all these steps.

[Reader](lean/ReasonProblem/Ground/Reader.lean) proves `recognizes`, `reject`
and `both_roles`. The
[transfer to individuals](lean/ReasonProblem/Ground/Labels.lean) requires
distinct labels to designate distinct individuals. It needs no operation that
tests the identity of two anonymous individuals.

### 4.2 Given the participant alone

Suppose we receive U made from A and B, possibly either individual itself. We
receive no description. A third distinct individual C is available.

**Theorem 4.** One procedure returns the numeral, if present, and the arithmetic
question, if present. It terminates on the whole stated domain and agrees with
the two tests on any legal description of U.

_Proof._ Use the
[endpoint test](../computation/reading_and_writing_collections.md#23-can-we-recognize-a-numeral-without-its-description).
Ask which of X and Y is more similar to D, where

$$
       D=((C,A),(A,B)),\qquad X=((C,U),B),\qquad Y=((C,A),A).
$$

The earlier proof checks the legality of all pairings, Participation and the
answer. A tie means U is A. Report neither in that case. It is now safe in every
remaining case to form $(A,U)$. It is an inscription. Read it by the
[Similarity procedure](../computation/reading_and_writing_collections.md#22-read-and-remove-a-mark).
Use the same recovered marks for two tests.

- If all the marks are A, start with B and attach A once per mark. This gives
  the requested numeral. In particular the empty string gives B. Otherwise
  reject the number role.
- If the first mark is A, remove it and test whether the rest is exactly the
  writing of an arithmetic question. Parse it and compare the entire string with
  the result of writing it back. In every other case reject the question role.

The extra pairing turns a numeral into precisely its tally of A marks and a
question inscription into precisely its old string prefixed by A. Conversely, a
match after this pairing implies a match before it by cancellation of the common
A. The two tests therefore have exactly the same successes, with the same
values, as the description tests. Each rejection agrees as well. $\square$

[Opaque](lean/ReasonProblem/Ground/Opaque.lean) proves `classify`, `exact_roles`
and `agreement_on_labels`. The test uses several Similarity questions in
general. The read is shared between the two roles. We have not presumed a way to
test whether an arbitrary anonymous input came from A and B.

In the example at the beginning of the paper, the read gives AAA. The first test
counts all three A marks. The second removes the first A and reads AA as
absurdity. If instead U is $(A,B)$, the read gives A. We return one and no
question, since the empty writing is no formula.

With only A and B, Participation forbids even the first Similarity question. A
deterministic procedure starting in a fixed state and learning about U only by
such questions would give the same answer on $(A,B)$ and on $(A,(A,B))$. One is
the empty writing and the other has one A mark. They require different numeral
replies as well. This is the
[obstruction for opaque inputs](../computation/lean/ReasonProblem/Storage/Minimum.lean).
Theorem 3 and Theorem 4 concern different tasks.

## 5. What can a proof supply?

### 5.1 A question in answer to a request

Give me a question P and a numeral U. Ask for one participant Q such that, for
every numeral X,

$$
                    Q(X)\leftrightarrow P(X+U).
$$

I can read P, substitute the expression $X+U$ for its available place, adjust
references inside binders and write back the result. I can give you Q before I
know which X you will supply. I have never had to decide P.

**Theorem 5.** For any formula with one open number place, any finite lists of
admissible number and question parameters and **no quantification over
questions**, there is a legal question participant agreeing with the formula at
every numeral. The same participant works in both readings.

_Proof._ Read the parameters. At each application, insert the arithmetic writing
supplied as the question parameter, substituting the argument for its open
place. Insert the numeral parameters, leaving the requested number place open.
The [substitution theorem](lean/ReasonProblem/Questions/Comprehension.lean),
`compiled`, proves that the resulting arithmetic writing has the required
meaning in each reading. Inscribe it. By Theorem 1, applying this participant at
any admissible numeral gives the required answer. All steps producing the
writing are independent of the reading. $\square$

This is **arithmetic comprehension**. See
[Scope](lean/ReasonProblem/Ground/Scope.lean), `represents` and `comprehension`.
The existence of a participant in the proof could by itself leave open how to
find it. The [assembler](lean/ReasonProblem/Questions/Arguments.lean) takes the
actual marks of a formula and its finite lists of parameters. It checks the
restriction and produces the writing. The
[stage proof](lean/ReasonProblem/Ground/Stage.lean), `output`, verifies the
result on participants.

### 5.2 A number in answer to a request

Suppose the request is for each $x$ to produce a $y$ satisfying $R(x,y)$. For
example, give me a $y$ with $x=y+y$ or $x=S(y+y)$.

[What Can an Arithmetic Proof Do?](arithmetic_proofs.md) extracts a program from
a direct arithmetic proof of the request.
[What Does a Classical Proof Give Us?](what_classical_proofs_give.md) also does
this for classical proofs when $R$ has the
[form specified in Section 5](what_classical_proofs_give.md#5-when-can-we-keep-the-original-request).
Start with quantifier-free formulas. Allow conjunction, disjunction, implication
from a quantifier-free premise and existential quantification. This condition on
$R$ suffices. The halving example above needs only equations and a disjunction.

**Theorem 6.** Given an accepted proof of either kind, the input test followed
by the extracted program succeeds on a written argument exactly when it is a
legal numeral input. On success the original condition $R$ holds in the direct
reading on the supplied participant and the output participant. With the input
supplied by reference on A and B, a single fixed table suffices for the
numerical execution after reading and extraction.

_Proof._ Read and check the proof marks. For an accepted proof the associated
extraction theorem guarantees the original arithmetic condition on the numeral
descriptions. Use the input test in Section 4. On success run the program and
form the literal numeral it returns. Lemma 1 and the arithmetic part of Theorem
1 transfer the condition to the given argument and that result, even if the
argument came in a different grouping. Rejection is exactly failure of the input
test.

For a participant supplied by reference, use Theorem 4. Supply the resulting
numeral description and the extracted instructions in the input format of
[Finite Evidence and Computation, Theorem 5](../computation/finite_evidence_and_computation.md).
Its fixed table has a terminating run and every final stack reads as the
required result. The same transfer of the condition applies. $\square$

[Execution](lean/ReasonProblem/Ground/Execution.lean) proves `direct` and
`classical_run`. [Labels](lean/ReasonProblem/Ground/Labels.lean) proves
`named_run`. The separate
[computer comparison](lean/ReasonProblem/Translation/Participants.lean),
`checked_direct` and `checked_classical`, starts with the specified proof
readers. It uses the conventional computability comparison of the earlier paper.
It gives no instruction to look up a function or to decide an arbitrary
mathematical condition by Similarity.

### 5.3 Can these results be used together?

There is a single choice of the table, its initial tag and its program index,
made **before** the initial stage or the mathematical request is given. From
every initial stage we can obtain the three roles of Section 1.2. At the
resulting stage we have all of the following.

- The two sorts of inputs can be read. We can assemble the writing of Theorem 5
  and check the proof of the example about $P(X+U)$.
- Theorem 6 applies to every accepted request in its scope. In particular, the
  halving example has actual proof inscriptions for both readers.
- The same table can answer the accuracy requests for the list of names in
  [Which Programs Name a Number?](../computation/which_programs_name_a_number.md)
  and calculate the predictions in
  [What Changes at Infinity?](what_changes_at_infinity.md).

These quantifiers are checked together in
[`Common` and `one_device`](lean/ReasonProblem/Translation/Participants.lean).
One fixed table can be used because the earlier simulation theorems hold for
**every** device implementing the specified interpreter, and
[`single`](../computation/lean/ReasonProblem/Translation/Single.lean) supplies
one. The statements distinguish the Observer's operations on the inscriptions
from the table's run on the prepared numerical input. A prediction still
requires a separate observation to tell whether it was correct.

## 6. Which questions can we answer in a proof?

We now reason about every candidate writing and every derivation in the
specified calculi. Theorem 5 excludes quantifiers over questions from the
formula we give to the construction. Could a change of notation remove that
restriction?

Take the particular formula $T(x)$ of
[Can We Write a Question about Truth?](a_question_about_truth.md). It asks
whether there is a question providing a correct table of arithmetic satisfaction
through the requested code, with an affirmative entry at the requested place.
Its body has only number quantifiers. The one outer existential quantifier
ranges over questions. At the code of each closed arithmetic sentence it gives
the meaning of that sentence in the chosen reading.

Write $E(T)$ for

$$
                 \exists Q\ \forall x\ (Q(x)\leftrightarrow T(x)).
$$

**Theorem 7.** On our participants $E(T)$ fails, and its denial holds. Neither
statement has a proof in either of the two specified calculi for written
questions. Every change of spelling satisfying Theorem 2 preserves the failure
of $E(T)$.

_Proof._ If a participant supplied the requested Q, read it. Theorem 1 would
give a single arithmetic question with the answers of $T$. The
[arithmetic truth obstruction](truth_and_proof.md) excludes it. This refutes
every possible witness, which also refutes double-negated existence.

The soundness theorem for proofs applies to these participants, so there can be
no proof of $E(T)$. For the other direction use the second range in the paper
about truth. It allows a fixed letter with the meaning of the already specified
$T$ on the first range. The earlier proof checks that the rules remain valid,
that the answers of $T$ are preserved and that the letter now supplies the
required representative. A proof of the denial would fail in that
interpretation. Finally apply Theorem 2 to the sentence $E(T)$. $\square$

See [Scope](lean/ReasonProblem/Ground/Scope.lean), `sound`, `truth_at`,
`missing`, `boundary` and `still_missing`, and the
[two interpretations](lean/ReasonProblem/Questions/Independent.lean). The extra
letter in the second interpretation changes the range of meanings. It gives no
decision procedure for arithmetic truth.

This distinction is visible to the proof reader. The denial holds in the
original interpretation just described. At the very same stage at which the
reader accepts the proof in Section 5.1, **no** proof inscription for that
denial can pass. See [Stage](lean/ReasonProblem/Ground/Stage.lean), `accepted`,
`missed`, `from_any` and `from_nothing`. Thus both a success and a specific
limitation hold on an attainable stage. The independence is a result about those
calculi. It would take a separate argument to make such a claim about every
possible formalization of the Observer.

## 7. What else follows from the same starting point?

A mathematical hypothesis can be useful even when we have no way to supply it to
a program. Sometimes we can determine exactly when a construction exists by
answering three questions.

1. What has to be in hand, and how is it obtained?
2. What can a finite rule do with it?
3. What did we use in the proof that the rule works?

### 7.1 Objects, problems and proofs

[The Requirements of a Mathematical Problem](the_requirements_of_a_mathematical_problem.md)
starts with a condition specifying acceptable results. Suppose several inputs
leave the same record and a request will arrive later. For each possible request
those inputs need a common acceptable answer. When a result is unique, this just
says that the record must distinguish different rows of answers. This is also
the test for preserving an object relative to chosen questions in
[Mathematics from Collections](mathematics_from_creation.md). The single
application in Theorem 2 is an instance.

An existence proof for a common answer to each request can leave us without a
_rule_ for answering requests. Requiring a function of the request and record in
this generality is equivalent to a choice principle, even with one record. To
see the difficulty, take any relation with an answer for each request and give
the same record in every case. The purported rule selects one answer for each
request. For finite lists of requests and records the assembly follows by
induction. See [Choice](lean/ReasonProblem/Foundations/Choice.lean), `one_iff`,
`choice_iff` and `finite_uniform`. Even a function in a proof need not be a
written program. In the geometric examples, compatible final configurations do
not by themselves give instructions for reaching them.

An analogous distinction affects reasoning by exclusion. For a finite yes-or-no
test, refuting every counterexample suffices to establish the required result.
The same step for _arbitrary_ assertions would allow double negation to be
removed from every assertion. Take the record with one possibility and a
constant assertion. See [Records](lean/ReasonProblem/Foundations/Records.lean),
`unrestricted` and `for_tests`. The completeness proof there for finite Boolean
formulas uses written letters and case analysis. Section 6 shows the danger of
transferring such a completeness claim to a richer language.

[Why Does Induction Work?](why_induction_works.md) distinguishes a check for one
numeral, a rule transforming proof data at a pairing and a justification
covering every finished numeral. The last uses induction on finite descriptions
in the surrounding reasoning. Both
[arithmetic proof translations](arithmetic_proofs.md) and the
[classical translation](what_classical_proofs_give.md) use induction on finite
derivations. Their verification explains the meanings of the rules we chose. The
choice of a calculus is no extra operation on individuals.

Must we assume induction on the writing? In
[§7 of the induction paper](why_induction_works.md#7-must-we-assume-induction-on-the-writing)
we ask what follows if the Observer's starting decisions and the formation rules
are the only grounds for admitting a description. For any convention that
accepts the initial references and every permitted pairing, structural induction
holds exactly when every admission follows from those rules. The proof
quantifies over conditions on descriptions. Restricting the basic truths about
Similarity alone would leave open which descriptions to admit.

### 7.2 Finite selections and arbitrary predicates

[Which Finite Selections Can We Make?](finite_membership.md) uses halving and
its remainder to read membership at successive places. The finite table
operations, including union, power, relations and functions, have programs on
numerals. There are three distinct results about keeping exactly the members
satisfying a condition.

- On one finite input, the selection exists exactly when the condition or its
  denial holds for each member.
- If we require existence on every finite input for _all_ conditions of the
  proof language, even the singleton of zero gives excluded middle. Ask it to
  retain zero when an arbitrary assertion holds.
- For a fixed condition, one program filtering **every** input exists exactly
  when one program decides the condition. Supply singleton inputs to recover the
  decision from the filter.

See [finite choice and separation](lean/ReasonProblem/Finite/Choice.lean) and
the
[uniform results](finite_membership.md#52-how-can-we-get-all-the-tables-from-one-program).
The earlier
[interpretation by finite sets](mathematics_from_creation.md#5-can-these-numerals-also-describe-sets)
uses ordinary mathematics to compare membership structures. No finite selection
in this interpretation contains every numeral.

[How Far Must a Rule Look?](../computation/how_far_must_a_rule_look.md) starts
with a finite program allowed to ask for individual binary replies. The program
text lets us compute the least uniform prefix length determining its answer at
the given numerical input. A bounded formula with alternating predicate
quantifiers has the same answer on finite rows, programmed predicates and
arbitrary binary patterns, when the free arguments agree. Here the number
quantifiers are bounded by expressions. The proof supplies a finite calculation
covering all relevant rows. One unbounded number quantifier can destroy the
agreement.

[What Can Arithmetic Ask?](what_arithmetic_can_ask.md) takes the next step. A
particular arithmetic question about execution prevents even the full range of
predicates with finite certificates for affirmative answers from supplying
arithmetic comprehension. Restricting the negative answers in the same way fails
too. The construction in
[Quantifying over Written Questions](quantifying_over_written_questions.md)
works because we can write a formula without being able to settle it.
[Truth and Proof on Collection Numerals](truth_and_proof.md) constructs the
arithmetic proof test, an independent sentence and the obstruction to expressing
arithmetic truth in arithmetic. The passage to the larger language in
[Can We Write a Question about Truth?](a_question_about_truth.md) then gives the
specific limit in Theorem 7.

### 7.3 Programs, limits and infinite families

[Computing with Three Individuals](../computation/reading_and_writing_collections.md)
derives the reading and rewriting operations for a table of finite rules.
[Finite Evidence and Computation](../computation/finite_evidence_and_computation.md)
constructs a finite check of numerical executions. A successful search ends with
evidence. A search without a successful candidate supplies no completed
construction. The comparison with ordinary partial recursive functions and the
table of [Computation on a Line](../computation/computation_on_a_line.md)
concerns the stated input and output conventions. It places no general upper
bound on all uses of Similarity.

[Analysis by Finite Requests](analysis_by_finite_requests.md) gives a number by
a written rule producing compatible rational bounds to requested accuracy.
[Signed Quantities](signed_quantities.md) uses two entries to describe a
difference. Addition, subtraction and multiplication have programs. Division
requires evidence separating the divisor from zero. For a sequence given in the
specified program format the following requirements are equivalent.

- A program gives a Cauchy rate, telling how far to go for the later terms to
  agree within the requested error.
- There is a name for a limit **and** a program giving a rate of convergence to
  it.

See the proofs for [nonnegative](lean/ReasonProblem/Approximation/Limit.lean)
and [signed](lean/ReasonProblem/Signed/Limit.lean) quantities. For a bounded
family of nonnegative names, a least upper bound among names exists exactly when
there is a written test which, given ratios $a<b$, establishes that $b$ bounds
the family or rules out $a$ as a bound. The construction takes a bound and this
test. It never reads the whole family.

[Limits of Increasing Sequences](limits_of_increasing_sequences.md) exhibits an
increasing sequence with least upper bound 1 for which no direct program gives
the rate. It also separates direct naming, naming by search for checked replies
and the conventional real line. The comparison with that line uses its
completeness.
[Which Programs Name a Number?](../computation/which_programs_name_a_number.md)
repairs any proposed rule of the specified type and preserves every reply of a
valid one. A separate example always returns zero, yet its stated validity
sentence is independent of both arithmetic calculi.

[What Changes at Infinity?](what_changes_at_infinity.md) shows why we must also
distinguish a finite calculation for each supplied input from a single bound on
all calculations. Fix three distinct individuals A, B and X. Allow any lawful
Similarity answers for which A strictly favors X over B. A loop asking one
Similarity question per trial terminates for every such input. No bounded
comparison tree can tell on all these inputs whether the number of failures
before the first success is odd. For another task there is a search for a
discrepancy but no total decision procedure in the specified model. The space
laws justify the comparisons and the examples. The predictions themselves use
the finite programs of Section 5.3.

The same paper gives a different kind of result when the **proof** ranges over
every coherent family of finite replies. Such families correspond to all
predicates on numerals. With that range we can interpret the stated two-sorted
language and reason about arbitrary bounded families of cuts. The range is part
of the comparison. Neither the finite constructions nor agreement on all
sentences of that language forces it. The paper gives a proper countable range
preserving the sentences in that comparison.

The [research note on counting](counting.md) compares histories of Creation and
finite records of them. Its subject requires a history as mathematical data. No
such record enters any of the constructions here.

### 7.4 How much does reasoning over possible answers give us?

Keep A, B and X with the one strict preference of Section 7.3. In a
**construction** the Observer may ask about these individuals and any finite
Collections legally formed from them. In the **proof** consider every way of
answering all such questions consistently with the laws. This is the same range
of completions that the space paper uses to ask whether a record forces an
answer.

[What Can Three Individuals Say About Infinity?](possible_answers.md) gives one
fixed finite rule for reading a yes or no at any numeral. The existence theorem
has the following order of quantifiers.

1. Take **any** predicate on the numerals in the surrounding proof.
2. There is **one** lawful system of answers on the three individuals.
3. At **every** numeral the reader in that system gives the specified answer.

There is a logical issue even in going from the first step to a pattern of
yes-or-no replies. Take any assertion $Q$ in the proof. Ask for a system that
says yes at each numeral exactly when $Q$ holds. Its answer at zero gives $Q$ or
$\neg Q$. Thus **unrestricted representation implies excluded middle**. For
varying conditions we can also recover the selection rule of §7.1 with numeral
requests and just two possible replies. Represent the condition “yes is
permitted here.” If at least one reply is permitted at each numeral, the
resulting pattern chooses a permitted reply everywhere. Together with the
ability to realize supplied patterns, these two principles suffice. See
[Theorem 6](possible_answers.md#71-does-theorem-1-imply-excluded-middle) and the
[logical equivalence](lean/ReasonProblem/Possibility/Representation.lean).

Given a pattern, we still have to prove that a single lawful system realizes it.
Showing only that every finite selection of answers fits would leave a gap.
[When Is Search Bounded?](when_is_search_bounded.md) shows why. For example, any
finite number of failures in Section 7.3 is possible, yet failure at every trial
violates Stability. Across finite selections we need compatible bounds on
Stability, one for each starting question. The direct proof for the reader uses
rational drawings on which each comparison settles and checks Stability on the
resulting answers.

Consequently we can let predicate variables range over the completions
themselves. This gives
[full second-order arithmetic](lean/ReasonProblem/Possibility/Predicates.lean)
for the language of numbers and predicates on numbers. In particular the
[truth question](lean/ReasonProblem/Possibility/Sentences.lean) whose
comprehension failed among the writings of Section 6 has a witness in this
range. The systems assigned to different variables can be different. No step of
a construction requires consulting another universe.

If our only premises about this universe are the Observer's axioms and
decisions, what does it mean to consider another? We can write alternatives as
Collections here. For example, record just the final replies of the reader. At
any missing position we can write two trials that keep every entry and give
opposite replies there. Each trial describes a lawful system. Writing it adds no
decision to the record. This freedom depends on the reader. Other Similarity
decisions can force further answers.

In the
[language with bounded number quantifiers](../computation/how_far_must_a_rule_look.md#5-can-we-ask-about-every-predicate),
even questions that alternate “some system” and “every system” have finite tests
on written inputs. We get excluded middle for these questions from the tests
themselves. The proof that the trials suffice uses the lawful interpretation of
each finite writing. It can dispense with unrestricted predicate representation.
See
[Theorems 7–8](possible_answers.md#72-what-if-we-start-with-the-recorded-decisions)
and the [Lean proofs](lean/ReasonProblem/Possibility/Symbolic.lean).

The result about realizing supplied patterns extends to the completions of any
prescription of individual answers, even an infinite prescription in the proof.
As long as
[two different completions remain](when_two_completions_are_possible.md), a
reader depending only on the prescription can read every binary pattern on some
completion. The qualification matters. A prescription can instead determine just
one system.

### 7.5 Does a limit require a rate?

For **existence in the proof**, no. Use the reader to give an answer to each
rational question “Is this rational strictly below the number?” Restrict the
systems by the cut conditions and identify values giving the same answers.
[The Real Line from Possible Answers](the_real_line_from_possible_answers.md)
establishes arithmetic and least upper bounds on these values. Every Cauchy
sequence has a limit, and every continuous function on a closed interval takes
each value between its endpoint values. Both conclusions supply a lawful system
for the value asserted to exist.

For a **finite calculation** the starting data matter. Given a system for the
limit, we can approximate the value to any requested accuracy. Given a program
for the terms, we still need a way to determine how far to go if we want a
certified tail bound. Section 7.3 proved an equivalence about programs giving
that information. A proof of existence leaves that equivalence intact.

### 7.6 How much can the Observer recover?

A possible system, a record forcing an answer, and a program returning an answer
on the supplied system have different uses.

- In the **proof** there exists a system on which the reader answers every
  closed arithmetic sentence correctly. Yet
  [every consistent finite record](finite_records.md) admits a completion whose
  answers can be calculated. No such record can force the reader to supply
  arithmetic truth.
- Given a system **prepared with a table** of information about the property, a
  [fixed search](what_one_system_can_describe.md) can recognize any property
  having finite evidence wherever true. Preparing that table in general uses
  infinite reasoning. The search on a positive input is finite.
- On the **original input**, a
  [program can find the evidence](../computation/searching_without_a_prepared_table.md)
  exactly when the accepting tests can be given by a computably specified list
  of finite rows. The same finite control table can calculate the instructions
  of every such program. The Observer forms the indicated Collections and
  obtains each actual answer in the supplied system.

We can go further in the **proof**. Ask whether one possible system meets every
requirement in a sequence, each with finite evidence of success.
[Quantifying over Possible Systems](quantifying_over_possible_systems.md) shows
that some such questions escape the closure of observations under negation and
countable alternatives. If both a property and its denial admit this form of
witness, the property belongs to that closure. Further alternations of
quantification over systems give a strict increase at every finite level, even
on the completions of any prescription leaving at least two possibilities.

## 8. What does the verification establish?

### 8.1 Checking the assumptions

The [Lean guide](lean/README.md) gives the files and declarations for each
paper. The [audit](lean/ProblemAudit.lean) checks every source module under
`ReasonProblem`. There are three different checks to make.

**What is in the definition?** For example, `Sentence` must actually use the
space expressions, legality, regrouping, numeral operations and the inscriptions
of formulas. The audit rejects a transitive reference from that definition to
our earlier type `Count` or to the earlier meanings of expressions, questions or
formulas. Theorem 1 compares two definitions.

**What is in the proof?** The strict part, including Theorems 1–3, the
calculation on descriptions in Section 4, and the proofs about arithmetic
writings in Sections 5–6, has no axiom dependencies in Lean. Its dependencies
exclude even Lean's natural numbers, integers, rationals, reals, sets and
quotients. The calculation of a contribution there uses our own arithmetic on
finite expressions. The [direct development](lean/ReasonProblem/Direct.lean) is
also checked for imports of the optional comparisons. These proofs still use
induction on finite expressions. The
[derivation of structural induction](lean/ReasonProblem/Logic/Structural.lean)
and its [application to formation](lean/ReasonProblem/Logic/Finished.lean) have
a further check that excludes induction even in their dependencies. The
[comparison back from the original definitions](lean/ReasonProblem/Logic/FinishedComparison.lean)
uses the original induction rules.

For actual Similarity answers and Creation we invoke the previously proved space
results. The proofs comparing our results with conventional sets, numbers and
computability use the corresponding conventional mathematics. Outside the strict
part, the permitted logical dependencies in Lean are propositional
extensionality, classical choice and quotient soundness. The history comparisons
are isolated. The computer comparison uses the literal controller and the new
operations on Collections. It does not import a supply of storage locations as a
premise.

A strict dependency check and the finite reasoning rule answer different
questions. For instance, the
[least upper bound argument](lean/ReasonProblem/Continuum/Order.lean) passes the
strict check and still quantifies over a whole family. The
[audit](lean/ProblemAudit.lean) separately checks that the field calculations,
convergence and intermediate value proofs do not depend on Lean's real numbers.
Their realization as Similarity answers uses the space formalization, which
employs real-valued notation for contributions. The proofs for general
prescriptions and for computable completions of finite records also use the
Euclidean Representation Theorem and ordinary real analysis.

**What data does the statement ask for?** A proof with no axiom dependencies
could still start with a hypothesis giving it every answer. We must inspect the
statement as well. Section 1.2 supplies the roles. Section 4 supplies the
readers. Section 5 supplies a construction for the restricted comprehension rule
and traces an accepted proof to an execution. A program for deciding arbitrary
formulas, a rate for an arbitrary convergent sequence and an unrestricted choice
of representatives are nowhere granted as operations. Where a theorem takes a
test or a rate as input, its conclusion is conditional on that input. Sections 6
and 7 give examples where dropping a restriction would change the result.

### 8.2 What have we founded?

We can give arithmetic and a language of questions about arithmetic a meaning
entirely on current participants. We can justify general rules for these
languages, carry and check proofs, extract programs in the specified cases and
do analysis by finite requests. The roles played by a participant come from the
questions we decide to ask. The answers must respect the laws governing that
participant.

The Collection at the beginning of this paper is three under one rule and a
question under another. We can remove that coincidence without changing a single
mathematical answer. We cannot remove the obstruction in Section 6 by a better
spelling of the same questions. Admitting the additional question in the second
interpretation supplies a missing witness. Changing the proof rules alone could
never supply that witness in the original interpretation.

Section 7.4 shows what the permission to reason about all possible answers adds.
It gives access in proof to more predicates than any list of finite writings can
contain. Which statements hold still depends on the range of the quantifiers.
One
[open question](possible_answers.md#74-which-predicates-can-we-justify-from-decisions-alone)
is how far we can derive rules for forming predicates directly from lawful
decisions. Can we justify comprehension with unbounded number quantifiers
without assuming that every predicate in the surrounding proof already has a
yes-or-no pattern?

The result is a foundation for the specified parts of mathematics. It leaves
open how far a stronger calculus of finite writings can go, including how much
of the space representation proof it can verify internally. We have no
derivation of all of mathematics or of the underlying rules of inference from
Collection.
