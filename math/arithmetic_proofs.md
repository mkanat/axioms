# What Can an Arithmetic Proof Do?

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

_December 16, 2026_

## Abstract

Starting with three current individuals, we can put a claim in one Collection
and a proposed proof in another. There is a fixed procedure for reading both by
Similarity. It finishes even if the proposed proof is nonsense.

We give a language for claims about arbitrary Collection numerals. We prove that
its theorems are exactly the statements derivable in a specified presentation of
intuitionistic first-order arithmetic. We translate proofs in both directions.
For every proof of “for every $x$ there is a $y$ such that $P(x,y)$,” we
construct a finite program. On every supplied numeral it finishes with a numeral
satisfying $P$. The condition $P$ may itself contain quantifiers and
implications.

As an example, we write and check a proof that every numeral is either twice a
numeral or one more. We recover a halving algorithm and a parity test from the
proof.

The proof we hand to the Observer is a finite writing. Reading it, checking it
and executing the resulting program on a supplied input are finite
constructions. In justifying these procedures we reason about all possible
proofs and every numeral, with no bound on the size of either.

## 1. What must a proof of “every” accomplish?

Suppose we are asked to halve five, keeping any remainder. We can answer two
with one left over. The check is a finite calculation. Put two copies of the
instructions for two in succession, take one more step and compare the result
with five.

Now remove five from the question. What justifies the answer that this can be
done for **any** numeral? Calculating a few more examples leaves the same
question. And a proof that some output must exist raises a further question. How
do we obtain it?

We address the question about variables at the end of _Proof From Reason Alone_,
§12.2, for a particular language. That paper considers, among other things,
whether a record of Similarity decisions forces a conclusion. Here a blank may
stand for **any supplied numeral**. We have to say where the blank is in force,
what may fill it and how using it in a proof affects the result.

### 1.1 What is available?

Use two distinct individual Entities A and B already present. We start with the
following [instructions and proofs](why_induction_works.md).

- Zero is B. A step on $x$ forms the Collection $S(x)=(A,x)$. In any numeral B
  contributes, so the pairing is legal. No point is created.
- Addition substitutes a numeral for the final B of another. Multiplication
  repeats addition. Numeral equality agrees with Uniqueness of Collections on
  every choice of these two individuals.
- Given initial evidence and a way to extend it at a pairing, we can carry
  evidence with a supplied numeral. The proof of this induction rule uses the
  finite structure of a finished description.

These statements are about the same current participants throughout. At no point
do we need a list of prior creations. A third distinct individual C will be used
in Section 7 to read writing given only by reference. With A and B alone we can
work on supplied descriptions.

### 1.2 Three questions with different answers

1. Does a particular inscription prove the requested claim? We give a
   terminating test.
2. Does the claim have **some** proof in this system? We characterize this by
   translating derivations in both directions. The test in the first question
   does not decide the second.
3. Does a proved existence statement provide an output? For the proofs specified
   here, yes. The proof must contain enough instructions to construct the
   output.

The choice of questions matters. One can also ask whether a statement is true in
every interpretation under consideration. That question already occurs in the
[study of consequence](mathematics_from_creation.md#3-what-makes-a-conclusion-necessary).
No inference here passes from a claim's truth in an interpretation to the
existence of a written proof.

## 2. What is a variable?

Consider the expression $x+S(y)$. The letters indicate two places to supply
instructions. Supplying the same numeral at both places is allowed. Whether a
**pairing** of two supplied participants would be allowed is a separate matter.
The
[legality test](why_induction_works.md#31-test-the-instruction-after-filling-the-blanks)
checks the actual pairing, including the possibility of equality by regrouping.

The arithmetic expressions are built from these places, B, the step, addition
and multiplication. Reading an expression after filling all its free places
therefore always gives a legal numeral.

### 2.1 How do we avoid changing the question?

Suppose the question is “for every $y$, is $x=y$?” We are asked to put the value
of a previously supplied $y$ in place of $x$. If we simply write $y$ there we
get “for every $y$, is $y=y$?” The second statement is true. The first, with any
fixed value supplied, fails already at the next numeral.

When we introduce a new place we mark it as the nearest one. We mark each
earlier place as one step farther out. This gives a finite description of which
introduction a reference belongs to. A closed statement has no free references.
When substituting under an introduction, keep its nearest reference and move the
references in the replacements one step out. In the example we now compare the
outer $y$ with the inner $y$.

**Substitution rule.** If the replacements, read at the new assignment, give the
old inputs, a substituted expression gives the old result. A substituted claim
has the old truth value and accepts exactly the old evidence. A proof can itself
be rewritten with the replacements.

_Proof._ At a reference this is the condition on the replacement. A constant
needs no replacement. At a calculation apply the same instruction to the results
for the parts. At a new introduction extend the two assignments by the same
input. The rule for the nearest place makes the condition true there, and moving
the replacements out keeps it true at every earlier place. Thus the argument
applies inside each introduction. The proof transformation follows the same rule
at each inference, including the induction step. $\square$

[Scope and substitutions](lean/ReasonProblem/Logic/Syntax.lean) ·
`avoid_capture`, `combine`, `sub_put`, `sub_following`.
[Truth and evidence](lean/ReasonProblem/Logic/Meaning.lean) · `truth_sub`,
`supports_sub`. [Rewriting a proof](lean/ReasonProblem/Logic/Substitution.lean)
· `Book.substitute`.

## 3. What do the logical instructions mean?

A proof may use a stated condition $H$. Write $H\vdash P$ if there is a finite
proof of $P$ using $H$. Two conditions can be kept together, so one place for
$H$ suffices for any finite number of them. We use $0=0$ when nothing is needed.

A proof may cite its condition or use one proved result as the condition of
another proof. Consider what else we want to be able to do.

| Request                     | What a proof supplies                                                                  |
| --------------------------- | -------------------------------------------------------------------------------------- |
| $P$ and $Q$                 | Both results. Either may be used.                                                      |
| $P$ or $Q$                  | Which alternative was obtained, and its result. To use this, handle both alternatives. |
| If $P$ then $Q$             | Instructions to use evidence of $P$ to obtain evidence of $Q$.                         |
| For every $x$, $P(x)$       | A proof at a fresh place with no new premise about the chosen input.                   |
| There is an $x$ with $P(x)$ | An expression for a witness and evidence for its instance.                             |

A contradiction has no successful reply. A branch starting with a contradiction
can supply any required conclusion, since a successful use of that branch would
first have to supply the impossible reply.

For equality we require that a proved equality allow replacement in any claim.
The converse follows by taking the claim about a blank $z$ to be $x=z$. We have
$x=x$. If we may replace $x$ by $y$ there, we have $x=y$.

### 3.1 Are these meanings determined?

Write $H^+$ for $H$ with a new place available but unused. Write $P$ for a claim
in which that new place may occur. The requirements for the two quantifiers give

$$
\begin{aligned}
 H\vdash \forall x\,P &\quad\Longleftrightarrow\quad H^+\vdash P,\\
 (\exists x\,P)\vdash H &\quad\Longleftrightarrow\quad P\vdash H^+.
\end{aligned}
$$

For the first equivalence, a proof for every input may be applied at the new
place. Conversely if the proof works there, its original condition has no
reference to that place. It therefore works for any supplied input.

For the second, a given witness makes the existence statement available.
Conversely, use the existence statement by opening its witness in a fresh place.
The conclusion $H$ cannot refer to that place. This last restriction prevents us
from treating the name of a local witness as a previously supplied input.

**Theorem 1.** Each requirement determines its quantifier up to proofs in both
directions. The same holds for conjunction, disjunction and implication under
their respective requirements

$$
\begin{aligned}
 H\vdash P\land Q &\iff (H\vdash P)\ \text{and}\ (H\vdash Q),\\
 P\lor Q\vdash H &\iff (P\vdash H)\ \text{and}\ (Q\vdash H),\\
 H\vdash P\to Q &\iff H\land P\vdash Q.
\end{aligned}
$$

_Proof._ The instructions in the table give both directions of each equivalence.
For any two proposed results accepting the same conditions, use each result in
turn as its own condition. It proves itself, so it proves the other. The
argument for results with the same uses takes each as its own conclusion.
$\square$

These are exact statements about **derivability**. They explain the choice of
rules once we specify what we want to do with the evidence. They provide no
reason to claim that a Similarity decision forces all mathematicians to ask for
this kind of evidence.

[Lean derivations](lean/ReasonProblem/Logic/Consequence.lean) · `by_inputs`,
`by_uses`, `equality`, `unique_all` and `unique_existence`.

## 4. How much arithmetic does this give?

The [written proof rules](lean/ReasonProblem/Logic/Book.lean), called `Book` in
Lean, use the instructions in Section 3. A proof can also use the following
calculations.

$$
\begin{aligned}
 0+y &= y, & S(x)+y &= S(x+y),\\
 0\cdot y &=0, & S(x)\cdot y &= y+x\cdot y.
\end{aligned}
$$

Each is one of the defining instructions on descriptions. A step differs from B,
and equality after a step gives equality before it. These follow from the
contribution of B and the cancellation of the common A. Finally we can prove $P$
for every input if we have a proof for B and, with a fresh input $x$, a proof
for $S(x)$ given $P(x)$. The other conditions must be independent of this fresh
input. The argument justifying this rule was given in
[Why Does Induction Work?, §§2–4](why_induction_works.md#2-how-much-can-a-predecessor-change).

There is no rule admitting a line on the authority of a proof in Lean. For
instance the direct
[proof of commutativity](lean/ReasonProblem/Logic/Arithmetic.lean) cannot serve
as a line of `Book`. We wrote a second proof using only these instructions. See
[`commuteProof`](lean/ReasonProblem/Logic/Examples.lean). It proves the single
closed claim $\forall y\,\forall x\, (x+y=y+x)$. From that proof we can obtain
the result on any two inputs.

### 4.1 A conventional comparison

Here is the precise source language for the comparison. It is the intuitionistic
arithmetic of zero, successor, addition, multiplication and equality, with
induction for every formula in the language. Write $\bot$ for contradiction.
Negation abbreviates implication to $\bot$.

We specify a proof by its starting lines and two ways of continuing. In the
list, $P,Q,R$ vary over formulas. $P(t)$ denotes substitution at the indicated
place.

| Use                          | Permitted starting lines                              |
| ---------------------------- | ----------------------------------------------------- |
| Keep a result                | $P\to(Q\to P)$                                        |
| Reuse a condition            | $(P\to(Q\to R))\to((P\to Q)\to(P\to R))$              |
| Keep both                    | $P\to(Q\to P\land Q)$                                 |
| Select one                   | $P\land Q\to P$ and $P\land Q\to Q$                   |
| Offer an alternative         | $P\to P\lor Q$ and $Q\to P\lor Q$                     |
| Use the alternatives         | $(P\to R)\to((Q\to R)\to(P\lor Q\to R))$              |
| Contradiction                | $\bot\to P$                                           |
| Use a general result         | $(\forall x\,P(x))\to P(t)$                           |
| Supply a witness             | $P(t)\to\exists x\,P(x)$                              |
| Generalize under a condition | $(\forall x\,(Q\to P(x)))\to(Q\to\forall x\,P(x))$    |
| Use a witness                | $(\forall x\,(P(x)\to Q))\to((\exists x\,P(x))\to Q)$ |
| Equality                     | $t=t$ and $t=u\to(P(t)\to P(u))$                      |

In the two lines about moving $Q$ outside the scope of $x$, $Q$ cannot use that
place. The arithmetic starting lines are the four displayed equations,
$S(x)=0\to\bot$, $S(x)=S(y)\to x=y$, and

$$
 \big(P(0)\land\forall x\,(P(x)\to P(S(x)))\big)\to\forall x\,P(x).
$$

The continuations allow us to obtain $Q$ from $P\to Q$ and $P$, and to
generalize a proved formula over a free place. The source has no unproved
hypotheses to which that place could belong.

### 4.2 The translation

**Theorem 2.** A formula has a proof in the presentation of Section 4.1 exactly
when it has a `Book` proof with condition $0=0$. There are finite translations
of the proofs in both directions.

_Proof._ For the forward direction derive each starting line under an arbitrary
condition. For example, to derive the line for induction, suppose the
conjunction on its left. Take its first part as the initial proof. In the step
open a fresh place, specialize the second part at that place and apply the
resulting implication to the proof for that input. Our induction rule now gives
the conclusion. Discharge the conjunction. The same reasoning for each row in
the table uses the corresponding instructions from Section 3. The two
continuations become application of an implication and introduction of a fresh
place.

For the reverse direction translate a proof from $H$ to $P$ into a proof of
$H\to P$. Keeping a result and reusing a condition give $H\to H$ and allow each
continuation to be made under $H$. Two results under $H$ give their conjunction
under $H$. A proof from $H\land P$ to $Q$ thus gives $H\to(P\to Q)$.

For induction we obtain proofs of $H\to P(0)$ and of $H^+\to(P(x)\to P(S(x)))$.
Generalize the latter and use the line about generalizing under a condition.
Conjoin the two parts under $H$ and apply the induction line. In the witness
case the restriction on the conclusion is exactly the restriction on the line
for using a witness. The remaining instructions follow the corresponding rows.
Finally, for $H$ equal to $0=0$, supply the equality proof and detach $P$.
$\square$

[Both translations](lean/ReasonProblem/Logic/Source.lean) · `Initial.derive`,
`Source.toBook`, `Book.deduce` and `same_theorems`. This comparison is with the
explicit presentation above. It does not appeal to the truth of any of its
starting lines as a fact about the Observer.

## 5. How do we get the program?

First consider truth in the surrounding proof. Interpret a free place by a
supplied numeral, equality by equality of numerals and quantification by
considering arbitrary numeral descriptions. Read the proof from its premises to
its conclusion. Each logical instruction preserves truth. The four equations
follow by calculation and the induction step by carrying the property of truth
with a numeral. So a true condition gives a true conclusion. In particular,
there is no closed proof of contradiction. See
[`sound`](lean/ReasonProblem/Logic/Book.lean) and
[`consistent`](lean/ReasonProblem/Logic/Extraction.lean).

This is a relative argument using our interpretation and the logic in which we
reason about it. It has yet to tell us **which** numeral makes a proved
existence claim true.

### 5.1 Instructions for a reply

We now want an operation on a single proof. It must work without first settling
the truth of a statement about infinitely many numerals.

Write down what a reply to each claim needs to carry.

- An equality needs no extra output. The expressions and their inputs suffice to
  check it.
- Keep both replies for a conjunction. For a disjunction keep a mark choosing
  the side and that side's reply.
- For an implication retain the instructions to use the extra premise. For a
  universal claim retain the instructions to use an extra numeral.
- For existence retain the witnessing numeral and the reply for its instance.

The retention of instructions has a concrete meaning. Keep a finite body of
writing with the entries already supplied. To use it, put the new entry beside
the retained entries and perform the body. There is no slot into which the
compiler can insert an arbitrary mathematical function.

The [instruction language](lean/ReasonProblem/Logic/Program.lean) has the
following operations. Use the current input, perform one instruction after
another, return an empty reply, keep or select entries, mark an alternative,
follow the indicated case, retain or use a body, start at B, pair with A, or
repeat a specified body over the supplied numeral. Keeping entries can refer to
the same writing twice. It does not ask the Observer to form an illegal
Collection of identical participants.

Addition and multiplication are programs in these operations. The instruction
for repetition attaches the output of the previous step to the current numeral.
The update can therefore use both. All input here is finite, including the
instructions that are retained.

### 5.2 Does the program finish?

**Theorem 3.** For every program in this language and matching finite input data
there is a finite run. Every run gives the result specified by the instructions.

_Proof._ An instruction that uses a retained body can invoke writing that was
supplied as an input. An argument looking only at whether its own text gets
shorter would miss this case.

For each kind of reply specify when the data in hand match a result. For
numerals require the corresponding numeral. For two entries require both
matches. For an alternative require the indicated match. For a rule require a
retained body and inputs such that, on any matching additional entry, running
the body finishes and produces matching data. This last condition is defined in
terms of the two simpler kinds of reply, its input and output.

Read the program. Assuming matching inputs, establish that it supplies an
output, a finite run and the required match. When retaining a body, the argument
for that body works for every matching extra input. When using one, this is
exactly what we need. At a repetition use the initial run and extend the run and
its match once per pairing. Ordinary selection and branching use the matches for
their parts.

Finally read any finite input data. Each literal entry matches its own meaning.
A retained body does too by the result for programs applied to its retained
inputs and the additional entry. This supplies the initial match without a
termination premise. Reading the steps of any run verifies that the result
agrees with the meaning of the program. $\square$

[Lean proof and evaluator](lean/ReasonProblem/Logic/Execution.lean) · `Data`,
`Run`, `Matches`, `execution`, `supplies`, `run` and `correct`. The evaluator
returns the result and the run together.

### 5.3 Does the reply establish the claim?

For equality, a reply is good exactly when the equality holds. Contradiction has
no good reply. For disjunction and existence, check the selected side or
instance. For conjunction check both. A reply to a universal claim must give a
good reply for every supplied numeral.

Implication needs particular care. Suppose no good reply to the premise is
available. Then any program would pass a test asking only what it did with good
replies to that premise. We also require that the implication be **true** under
the interpretation in Section 5. We already have that result for the proof from
its stated conditions. We can therefore meet this requirement without a decision
procedure for the truth of arbitrary claims.

**Theorem 4.** From any proof of $P$ under $H$ we can construct a program that,
supplied with the numerals for its places and a good reply for $H$, produces a
good reply for $P$. A good reply establishes truth.

_Proof._ First read the claim to check that good replies establish truth. The
extra requirement just given handles implication. Next translate each proof
instruction to the corresponding operation in Section 5.1. An implication
retains the body for its conclusion. Good evidence for the old conditions gives
their truth, so truth preservation also gives the required implication. Using a
witness supplies two entries to the next part of the proof. The conclusion
cannot refer to that local witness. The substitution rule in Section 2.1 ensures
the reply remains good when the place disappears.

For induction, translate the two proofs, one for the initial case and one using
the current reply. At a supplied input run the first and use the second as the
body of a repetition. At each pairing the second proof gives a good reply for
the next instance. The evidence transformation from
[Why Does Induction Work?, §4](why_induction_works.md#4-how-does-a-proof-travel-with-a-numeral)
establishes this for the final reply. $\square$

**Corollary.** From any closed proof of $\forall x\,\exists y\,P(x,y)$ in either
presentation we can obtain one finite program that, for every supplied numeral
$x$, finishes with a numeral $y$ satisfying $P(x,y)$.

_Proof._ Supply the empty reply to $0=0$, apply the resulting instructions at
$x$ and use the first entry of the existence reply. The second entry establishes
$P(x,y)$ by Theorem 4. Theorem 3 supplies the finite run. $\square$

There is no restriction on the formula $P$ within this language. We have not
claimed an algorithm for **deciding** $P$ on every proposed pair. A proof of
$\forall x\,(Q(x)\lor\neg Q(x))$ does give a decision program for $Q$ by
selecting the indicated side.

[Compiler and proof](lean/ReasonProblem/Logic/Compile.lean) · `compile`,
`induction_supplies` and `supplies`.
[Witness and decision programs](lean/ReasonProblem/Logic/Extraction.lean) ·
`solves_run`, `execute` and `decides`.
[Use on actual participants](lean/ReasonProblem/Logic/InputOutput.lean) ·
`exact_domain`, `uniform` and `from_source`. A legal change of input spelling
preserving the participant gives the same output spelling.

## 6. Extracting the two answers to halving

Prove $$
 \forall x\,\exists y\,\big(x=y+y\ \lor\ x=S(y+y)\big).
$$

At B choose B and the first alternative. Now suppose a witness $y$ and an
alternative have already been given at $x$.

- If $x=y+y$, then $S(x)=S(y+y)$. Keep $y$ and select the second alternative.
- If $x=S(y+y)$, then $S(x)=S(S(y+y))=S(y)+S(y)$. Pair $y$ with A and select the
  first alternative.

The last equality follows by moving a step past addition. The written proof of
that move uses induction on the first summand. At zero it follows from $0+y=y$.
In the step, apply $S$ to the preceding equality and use the defining equation
for addition.

The extracted instructions keep the half and change the selected side at each
pairing. On changing back to the first side they also pair the half with A.

| Input | Witness | Selected alternative |
| ----- | ------- | -------------------- |
| 0     | 0       | First                |
| 1     | 0       | Second               |
| 2     | 1       | First                |
| 3     | 1       | Second               |
| 4     | 2       | First                |
| 5     | 2       | Second               |

This one proof gives two programs. Keep the witness to obtain the half. Keep the
choice to obtain parity. The proof covers every numeral. The table shows six
executions.

[Written proofs and results](lean/ReasonProblem/Logic/Examples.lean) ·
`halfProof`, `halves`, `at_five` and `parity`. The same file tests a failure. If
a run of the halving program returned the original input, that input would have
to be zero.

## 7. Can the proof itself be a Collection?

### 7.1 Writing without illegal pairings

We want to preserve such distinctions as which part of an implication is the
premise. A Collection is unordered. Also, we may wish to write the same
expression on both sides of an equality. We cannot form a Collection of that
expression with itself.

First write the arrangement of a proof as a branching description with two kinds
of mark at the leaves. This arrangement concerns the order in which to read the
writing. To turn it into a string of marks, use A followed by a mark for a
literal leaf. To join two branches, write the left branch, then the right
branch, then B. Reading B combines the last two entries in their written order.
Reject an incomplete literal, a join without two entries, or a result with
anything other than one entry. Reading the writing for a branch combines exactly
its two components, so the original description is recovered. See
[Layout](lean/ReasonProblem/Reading/Layout.lean), `read_post` and `unpack_pack`.

Now use **actual Collections**. Start with $(A,B)$ for the empty string. To put
a mark at the front, pair the current result with the chosen A or B. Thus to
write a known string, work from its last mark to its first. Both individuals
always contribute, so every pairing is legal.

### 7.2 Which Collections are writings?

Let $b(w)$ denote B's contribution to the writing for $w$. In the following
equations $Aw$ means put A at the front of $w$.

$$
 b(\text{empty})=\tfrac12,\qquad b(Aw)=b(w)/2,\qquad
 b(Bw)=(1+b(w))/2.
$$

The contributions are strictly between zero and one. The first mark places the
result strictly below or above one half. In either case the step cancels, so no
distinct strings have the same contribution.

**Theorem 5.** The writings are exactly the current participants to which both A
and B contribute and no other individual contributes. If the string has $k$
marks, the smallest row of equally contributing slots of power-of-two size
representing it has $2^{k+1}$ slots.

_Proof._ Any current participant has a finite description. The
[space formalization](../space/formalized.md) puts its contributions over a
common power of two, say $2^n$. If B has half the contribution, take the empty
string. Below half, double B's contribution and put A before the resulting
string. Above half, double it and subtract one, putting B before the resulting
string. Each remaining contribution is strictly between zero and one and fits
over $2^{n-1}$. There is no such fraction at $n=0$. We therefore obtain a string
with fewer than $n$ marks. Since only A and B contribute, matching B also
matches A. Conversely the displayed equations give a row of size $2^{k+1}$ for a
string with $k$ marks. Uniqueness gives the minimum. $\square$

[Encoding and uniqueness](lean/ReasonProblem/Storage/Inscription.lean) ·
`legal`, `distinct` and `writing`.
[Coverage and minimum](lean/ReasonProblem/Storage/Coverage.lean) · `grid`,
`denominator`, `minimum` and `precisely`.

The row is part of the comparison in the proof. We will never have to construct
that row to read the writing.

### 7.3 Reading by Similarity

Return to the Observer with an actual inscription. We use the space theorem
about all lawful answers to justify each comparison. Only the displayed pairings
and comparison are needed for one test.

Now let C be a third distinct individual already present. We use the
[comparison in Mathematics from Collections, §4.3](mathematics_from_creation.md#43-can-we-read-the-answer-by-similarity).
The same question compares any two writings. For clarity, given the unread
participant $U$ and the current trial $V$, form $$
 L=((U,A),A),\qquad R=((V,A),B).
$$ Ask which of $$
 ((L,R),C)\quad\text{and}\quad ((A,(A,B)),C)
$$ is more similar to $((A,R),C)$, allowing a tie.

The proof of legality uses the positive contribution of B in $U,V$ and the
absence of C there. For example, L receives less than a quarter from B while R
receives more than half. Their pairing is legal. The three final participants
are distinct and C, B and A respectively witness Participation for the subject
and the two alternatives.

In the space paper's representation, the two distances in the question are the
distances of $U$ and $V$ from A, respectively, each divided by sixteen. These in
turn are proportional to B's contributions, with the same positive factor. Thus
the first alternative wins for a smaller contribution to $U$, the second for a
larger one. Nothing in the instruction measures a distance or knows a
coordinate.

Start with the empty trial. On a tie return it. If the first alternative wins
append A to the trial. Otherwise append B. Repeat the question. Putting a common
string before two strings preserves the order of B's contributions, so after any
correctly read beginning we get the next mark or a tie at the end. A string of
$k$ marks takes $k$ strict answers and one tie, counting a three-way Similarity
decision as one question. Its length is never supplied to the procedure.

[One lawful question](lean/ReasonProblem/Storage/Question.lean) · `permitted`
and `compare`.
[Reading the entire writing](lean/ReasonProblem/Storage/Read.lean) · `advance`,
`finishes`, `read_iff` and `initial_cost`. The
[termination result](lean/ReasonProblem/Storage/Coverage.lean) `read_every`
applies throughout the domain in Theorem 5.

### 7.4 Checking what was read

We use the presentation in Section 4.1. At an initial line read the tag of the
rule and the required expressions or formulas. Construct the stated instance of
the rule. At generalization check the inner proof with an extra place available.
At detachment check both supplied proofs. The first must give an implication.
Its premise must be the precise formula proved by the second. Return the
conclusion of the implication. The last check compares the result with the
requested claim.

No step takes an assertion from the inscription on trust. The reader has no
instruction to import a theorem. Its input can be any writing from Theorem 5.
The implementation uses five marks to identify a kind of initial line. This is a
choice of notation.

**Theorem 6.** With three specified current individuals, the checking procedure
terminates for every pair of writings. For a closed claim in our language, some
proof writing passes if and only if the claim has a derivation in our calculus.

_Proof._ Both readings terminate by Theorem 5 and Section 7.3. The remaining
tests are on finite parts of the supplied writing. A successful check returns a
derivation, since each accepted part supplies the premises required at the next
part. Conversely, use Theorem 2 to write a derivation in the presentation of
Section 4.1. Reading a written starting line recovers precisely that instance.
Reading a detachment or generalization recovers the same proof from the
recovered parts. Thus this particular writing passes. $\square$

The [scope reader](lean/ReasonProblem/Reading/Language.lean),
[initial lines](lean/ReasonProblem/Reading/Steps.lean) and
[proof checker](lean/ReasonProblem/Reading/Check.lean) give the complete
notation. See `roundtrip`, `exact_range` and `tests`. The tests include a wrong
premise, a different reported conclusion, a dangling reference and a bare mark.
[Theorem 6](lean/ReasonProblem/Storage/Proof.lean) is checked as `total`,
`present_proof` and `exact_derivability`.

For the form of claim in the corollary to Theorem 4, we can proceed directly
from the supplied marks to a program. The
[extraction procedure](lean/ReasonProblem/Reading/Extract.lean) accepts
precisely the same inputs as the checker. Its `works` theorem covers every
accepted writing and every run of the resulting program.

In the [executable test](lean/ProblemAudit.lean) the proof in Section 6 occupies
101,123 marks after translation into initial lines and the two continuations.
The test reads the marks, extracts the program and runs it. This measures one
proof in one fairly repetitive notation. It gives no minimum proof length. The
test begins at the marks. Legality and recovery of those marks from a Collection
are proved separately.

## 8. What has been established?

| Source                                                                            | Use                                                                                         |
| --------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------- |
| [Space From Reason Alone](../space/space_from_reason_alone.md), §§7–8, 25, 27, 30 | Current individuals, finite Collection formation, distinctness, Participation and equality. |
| The space representation theorem                                                  | Prove the answer to the comparison in Section 7.3.                                          |
| [Why Does Induction Work?](why_induction_works.md)                                | Induction, recursion and direct arithmetic on the supplied numerals.                        |
| The requests in Sections 2–3                                                      | Define the language and what a finite proof must supply.                                    |
| Reasoning on the parts of finished writings                                       | Verify substitution, the proof translations, the evaluator and the reader.                  |
| Conventional arithmetic in Section 4.1                                            | An external comparison of derivability.                                                     |

The general conclusion is relative to those distinctions. There is a fixed test
of a proposed proof. There is one finite program for all inputs to each proved
request of the stated form. No extra operation on the individual Entities is
required. These results do not decide whether every true claim has such a proof.
They do not derive the proof checker's underlying logic from its own acceptance
of a certificate.

The [audit](lean/ProblemAudit.lean) checks the arithmetic, proof rules,
translations, extraction, execution and reading of marks without dependencies on
Lean axioms or Lean's natural numbers. The separate interpretation on
participants and the Similarity theorem use the mathematics of the space
formalization. The audit also compares three extracted programs with ordinary
arithmetic on the inputs zero through one hundred. Those tests contribute no
premises to the proofs.

### 8.1 Comparison with earlier work

The arithmetic comparison belongs to the tradition of Heyting arithmetic. See
[Intuitionistic Logic, §§2–3](https://plato.stanford.edu/archives/spr2026/entries/logic-intuitionistic/)
for other standard presentations. We fix the language in Section 4.1 to make
clear which function symbols and proof rules have actually been translated.

Extracting programs from constructive proofs has a substantial history. The
requirement on implications in Section 5.3 is the familiar
[modified realizability with truth](https://staff.fnwi.uva.nl/b.vandenberg3/Onderwijs/Proof_Theory_2018/handout_12.pdf).
For an example of extraction for analysis see Miyamoto and Schwichtenberg,
[Program Extraction with Nested Inductive/Coinductive Definitions](https://www.mathematik.uni-muenchen.de/~miyamoto/papers/cie2012informal.pdf).
Our question here is how these requirements can be met by finished descriptions
on the current individuals. The derivations and programs above are checked
directly.

[Lean verification and dependency audit](lean/README.md#what-can-an-arithmetic-proof-do)
