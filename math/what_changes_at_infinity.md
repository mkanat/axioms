# What Changes at Infinity?

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

_December 16, 2026_

## Abstract

Can one procedure decide a yes-or-no question in finitely many steps on each
input even though no procedure can do it in a bounded number of comparisons? We
give such a problem on three existing individuals. Repeatedly form a Collection
and ask one Similarity question per trial. Stability guarantees a first success.
Was the number of failures odd?

On this fixed triple we characterize every task whose answer depends only on
this number. A bounded adaptive comparison tree exists exactly when the required
answer is eventually constant. We also give an explicit rule for predicting
comparisons. A program on the same three individuals carries out the prediction.
A search finds a disagreement whenever there is one. No strategy that always
halts can decide whether a disagreement exists.

In §§1–2.4 the Observer uses finite instructions. The proof already ranges over
all lawful answers to questions of arbitrarily large finite depth. From §2.5 on,
we study whole families in the proof, including infinite ones. We identify where
full second-order arithmetic and completeness of the ordinary real line enter
that comparison. Sections 4.1 and 6.5 give a second reading using the possible
completions themselves. They distinguish the existence arguments from the finite
instructions for reading a supplied input.

## 1. Can three individuals require an unbounded search?

A, B and X are distinct individuals already present. A strictly favors X over B.
Here are two instructions for the Observer.

1. Start with A as the current participant and the answer _even_.
2. Consider the current participant together with B. Does A strictly favor X
   over this Collection? If so, return the current answer. Otherwise keep the
   Collection as the current participant, switch _even_ to _odd_ or _odd_ to
   _even_, and repeat this step.

A tie counts as a failure. Use two copies of the second instruction, one
returning even and one returning odd. A failure passes control to the other
copy. There is no running numerical counter. For example, if the first two
questions fail and the third succeeds, the answer is _even_.

| Trial  | Collection used | Answer on success |
| ------ | --------------- | ----------------- |
| First  | $(A,B)$         | Even              |
| Second | $((A,B),B)$     | Odd               |
| Third  | $(((A,B),B),B)$ | Even              |

The procedure keeps the same three individuals throughout. It uses Collection
and Similarity as specified in
[Space From Reason Alone](../space/space_from_reason_alone.md). It has no access
to earlier universes, coordinates, a ruler or a list of future answers.

### 1.1 Why every run ends

Write $T_0=A$ and $T_{k+1}=(T_k,B)$ in the proof. Each $T_k$ retains a positive
contribution from A, so it differs from B. Each $T_{k+1}$ also has a positive
contribution from B. In the question about A, X and $T_{k+1}$, the three
participants are distinct and can supply A, X and B respectively. This checks
both Collection and Participation, even on the first trial.

A **completion** specifies lawful answers to every permissible question on the
current individuals and their finite Collections. An input here is any such
completion satisfying the initial preference. This is how the proof states which
answers are possible. The rule itself receives only particular answers to the
questions it asks.

**Theorem 1.** Every input has a first successful trial. For every natural
number $n$ there is a lawful input with exactly $n$ failures before that
success.

_Proof._ Stability (§35 of the space paper) applied to the initial preference
says exactly that some positive trial succeeds. Take the first. Write $N$ for
the number of earlier failures.

For the second assertion we need to show that the specified finite answers are
consistent with **all** the laws. Use the converse representation theorem of the
space paper. For the proof only, represent A by 0, B by 1 and X by $-r$, where

$$
r = 1-\frac34\,2^{-n}.
$$

The three marks are distinct and $0<r<1$, so the premise holds. The mark for
$T_k$ is $1-2^{-k}$. For $1\le k\le n$ this is strictly smaller than $r$. The
mark for $T_{n+1}$ is strictly larger. Thus $N=n$, including the case of success
on the first trial. $\square$

The drawings certify inputs. The Observer never has to place X at a specified
fraction or reason from an individual that has yet to be created. See
[StabilitySearch](lean/ReasonProblem/StabilitySearch.lean), `formed`,
`permitted` and `terminates`, and
[FirstSuccess](lean/ReasonProblem/FirstSuccess.lean), `found`, `earlier` and
`exact_index`.

There is a consequence for reasoning from finite records. Require the initial
preference and require A to favor $T_k$ over X at every positive trial. Any
finite part of this specification admits a completion. Take $n$ at least as
large as all the listed indices. The whole specification admits none. This
illustrates the distinction in _Proof From Reason Alone_, §11.2, between
preserving an assertion at each finite step and proving termination.

### 1.2 Could a better choice of questions give a bound?

Theorem 1 alone leaves that possibility open. For example, to decide whether $N$
is zero, just ask the first question. To decide whether some trial succeeds, the
initial preference already suffices. We want to know when a bound is possible
even if the questions depart entirely from the displayed procedure.

Fix the three individuals and their labels. A strategy may choose **any**
permissible Similarity question on them and their finite Collections after each
answer. Its only information about the arrangement comes from those answers.
Choices can depend on the whole record. Three outcomes per question and a
uniform finite bound give a finite tree. We count the questions here, leaving
the work of preparing their arguments unrestricted. The result is about access
to a fixed input. It does not cover changing it or obtaining other information
about it.

**Theorem 2.** Let the required output be $f(N)$, with any fixed assignment of
answer labels to failure counts. A finite comparison tree gives the correct
answer on every input if and only if

$$
\exists K, y\quad \forall n\ge K,\quad f(n)=y.
$$

_Proof of sufficiency._ Ask up to $K$ of the original questions. After $i$
failures, a success returns the prescribed label $f(i)$. If all $K$ fail, return
$y$. For $K=0$ just return $y$. This uses only a finite table of labels.

_Proof of necessity._ Test any proposed tree on the inputs of Theorem 1. Their
parameters $r$ approach 1 from below. Each individual has a mark of the form
$a+br$ with rational coefficients. Pairing averages coefficients, so every
participant in a fixed question has this form too.

Let $u$ and $v$ be the signed differences from the subject to the two
alternatives. The first is at least as similar as the second exactly when

$$
|u|\le |v|\quad\Longleftrightarrow\quad (u+v)(u-v)\le 0.
$$

Each factor is affine in $r$. Its sign eventually stays fixed along the inputs.
A factor vanishing at 1 has the same sign all the way up to 1 from the left,
including the possibility of being identically zero. The argument covers both
weak directions, hence ties as well.

It follows that each question eventually gives a fixed answer. A finite tree
contains only finitely many questions, including all those on branches chosen in
response to earlier answers. Beyond some index the tree therefore gives the same
output on every input in this sequence. Their failure counts run through every
successive natural number. Hence $f$ is eventually constant. $\square$

[LineTests](lean/ReasonProblem/LineTests.lean) checks `weak_ok`, `left_sign` and
`settles` for arbitrary legal questions.
[Bounded](lean/ReasonProblem/Bounded.lean) proves `stable_tree`, `check_ok` and
`bounded_iff`. The theorem compares the existence of trees. It supplies no
procedure to decide from a description of $f$ whether a suitable $K$ exists.

### 1.3 A yes-or-no task with no uniform bound

Parity keeps changing. By Theorem 2 no finite tree suffices. Yet the two
instructions at the start always give the answer. The control starts at even,
switches once per failure and stops at the first success. The Lean rule `Run`
has just the current participant and the choice of control as its varying state.
Theorems `ready_at`, `parity` and `unbounded` check legality, the exact output
and the impossibility of a finite comparison tree.

More generally, the record through the first success determines $N$. It
therefore settles the value of **any** specified predicate of $N$ on that input
(`same_prefix` and `local_result` in FirstSuccess). Knowing that the record
determines a truth value gives no general method to compute an arbitrary
predicate. Parity has the additional virtue of an explicit rule.

We have used induction on finite descriptions and ordinary mathematics to prove
these results. The construction uses no completed infinity. The unboundedness is
in the quantifiers. Each input admits a finite run, and each proposed bound
fails on some input.

## 2. How much can finite evidence settle?

Drop the initial preference. We now ask about all lawful completions of a fixed
finite stock.

### 2.1 Which implication does finite evidence give us?

Say a statement $P$ has **finite evidence** at a completion $s$ if some finite
list of answers there forces $P$ in every agreeing completion. Write $E(P)$ for
the assertion that such evidence exists. Call $P$ **observable** if it has
finite evidence wherever it is true. This is a semantic condition. As in _Proof
From Reason Alone_, §§2.2–2.3 and 12.2, it matters whether we can also supply a
certificate or a program for finding one.

$E(P)$ implies $P$ since $s$ agrees with itself. It is observable since the same
list works at each agreeing completion. And if an observable $R$ implies $P$,
evidence for $R$ also establishes $P$. Thus $E(P)$ is the weakest observable
statement sufficient for $P$.

An answer to one permissible question is observable. For a conjunction combine
the two lists. For a disjunction use the list for a true alternative. The same
reasoning gives existence over any family of observable statements by using the
list for one witness. For a universal assertion we must ask whether **one** list
forces every instance.

Write $R\vdash T$ for truth of $T$ wherever $R$ holds. Among observable
statements there is exactly one meaning of implication satisfying the deduction
rule

$$
R\vdash (P\Rightarrow Q)
\quad\Longleftrightarrow\quad
R\land P\vdash Q
$$

for every observable $R$. Take $E(P\to Q)$, using ordinary implication inside
$E$. The property just proved gives the equivalence. Two proposed solutions
imply one another by taking each in turn for $R$.

These are familiar operations on open propositions. See
[Vickers on observation](https://pages.jh.edu/rrynasi1/FoundationsOFMath/Literature/Topology/Vickers1989TopologyViaLogic.pdf#page=22)
and
[Swan on intuitionistic logic](https://awswan.github.io/files/intuitionisticlogicnotes.pdf#page=26).
[Evidence](lean/ReasonProblem/Evidence.lean) proves `greatest`, `meet`, `join`,
`exists_open`, `unique_implication` and `every`. The conclusion depends on
requiring finite evidence. The proof itself uses ordinary logic.

### 2.2 Can a finite rule make a claim that no finite record can confirm?

Here is a rule on written comparisons of the three individuals A, B and X. It
predicts the weak answer “the first alternative is at least as similar as the
second.” To obtain a full prediction, also run it with the alternatives
reversed.

Assign the following pairs of rational coefficients to the names.

| Name | Coefficients |
| ---- | ------------ |
| A    | $(0,0)$      |
| B    | $(1,0)$      |
| X    | $(0,-1)$     |

For a Collection take the componentwise average. These pairs describe a
calculation on the written question. They are never presented as individuals.

For a coefficient pair $(a,b)$ compute a Boolean test $D$.

- If $b\ge 0$, return yes when $a\le 0$ and $b^2\le 2a^2$.
- If $b<0$, return yes when $a\le 0$ or $2a^2\le b^2$.

Let $u$ and $v$ be the subject's pair minus each alternative's pair in turn.
Predict yes if

$$
[D(-(u+v))\land D(u-v)]\quad\text{or}\quad
[D(u+v)\land D(-(u-v))].
$$

This rule always finishes on a finite expression. For example, it predicts that
A strictly favors X over B. We can ask whether the prediction ever disagrees
with the actual answer. Call this statement $P$.

**Theorem 3.** A disagreement has a witness consisting of one permissible
question. There is a lawful completion where the prediction is always right, yet
every finite list of its answers also occurs in a completion with a
disagreement.

_Proof._ For the proof alone, use the drawing from Section 1 with
$r=\sqrt{2}/2$. A pair $(a,b)$ represents the mark $a+br$. The two cases of $D$
test $a+br\le 0$ by comparing squares after checking signs. The prediction then
tests the sign of the product in Section 1.2. Thus it gives all the answers of
this particular completion. Every valid participant has a legal written
description by the space paper's
[regrouping theorem](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Foundations/Regrouping.lean).
Agreement in both weak directions on every permissible question determines the
whole system. A different completion therefore has a discrepancy.

Now fix any finite record there. A nonzero rational affine expression cannot
vanish at $\sqrt{2}/2$, since a root would be rational. Consequently each factor
in the record either vanishes identically or keeps its strict sign for all
sufficiently small changes of $r$. One small decrease preserves the whole finite
record, including all ties. The new drawing is lawful and gives a different
system because the ratio AX to AB changes, and the space theorem makes that
ratio invariant for a given system. $\square$

The [Lean rule](lean/ReasonProblem/FiniteRule.lean) `predict` computes with
rationals on supplied terms. The proofs `predict_ok`, `meaning`, `keep_all` and
`finite_rule` establish the comparison with the drawing and the claim about
evidence. No irrational constant or completion is an input to the rule.

**Corollary.** No deterministic strategy whose only access to the input is
through permissible comparisons can always finish and decide whether there is a
discrepancy.

_Proof._ Allow an arbitrary state with a fixed start. Each step returns an
answer or selects a question and a next state for each response. Any run that
returns an answer supplies a finite list of questions. In a completion agreeing
on that list the same answers lead to exactly the same return, by induction on
the run. Apply this to a proposed decision on the completion with perfect
agreement. Theorem 3 supplies a completion with a discrepancy giving the same
return. $\square$

[Decision](lean/ReasonProblem/Decision.lean) checks `replay`, `necessary` and
`impossible`. This result allows arbitrary memory and imposes no uniform bound
on the number of questions. For parity a finite run suffices at every input.

In the notation of Section 2.1, finite refutation means $E(\neg P)$. Where $P$
is true it cannot be refuted. At perfect agreement Theorem 3 excludes a finite
refutation as well. The empty record therefore suffices to establish that no
finite refutation exists. This gives double refutation everywhere even though
$P$ is false at one completion.

### 2.3 How can three individuals calculate the prediction?

Suppose I tell you to check question 21. Where did the question come from? Write
the names A, B and X with indices 0, 1 and 2. These are indices of spellings.
The numeral 0 itself is still B, even when it tells us to use the name A. Use
the pairing rule from
[Which Finite Selections Can We Make?](finite_membership.md),

$$
K(i,j)=2^i(2j+1).
$$

Question 21 means $K(0,K(1,2))$. We are asking whether A finds B at least as
similar as X. The prediction is no. A yes, including a tie, gives a
disagreement. Checking 21 requires no record of the answers at 0 through 20.

Given the spellings numbered $i$ and $j$, write the proposed Collection as
$2+K(i,j)$. For instance $(A,B)$ is 5. Even the forbidden $(A,A)$ has a
spelling, 3. Writing the numeral 3 is legal. It does not require pairing A with
itself.

To split a positive $K$, halve while even, counting the halvings. The count is
$i$. Halving the final odd numeral and discarding the remainder gives $j$. Both
parts are smaller than $K$. Thus the three base cases and the pairing rule give
exactly one spelling for every numeral. Halving itself comes from
[the proof of division by two](arithmetic_proofs.md).

At each name record a yes for legality and one unit contributed by that name,
zero by the others. At each proposed pairing average the three contributions.
Enter yes for legality just when both immediate spellings are legal and their
three contributions differ in at least one place. As
[Why Does Induction Work?](why_induction_works.md) shows, two spellings are
equivalent by regrouping exactly when all three contributions agree.

For the question we need three legal, pairwise different participants. We also
need a different contributing name for each of the three roles. Check the
possible assignments of A, B and X, accepting an assignment when all three
selected contributions are positive. A failed check returns 0. For example the
three participants A, B and $(A,B)$ are legal and different but cannot supply
three different names. We ask no question about them.

The last two contributions, with the sign of the last reversed, are precisely
the coefficients of Section 2.2. Within each participant the three fractions
have a common positive denominator. They start at denominator 1 and a pairing
gives twice the product of the two denominators. Multiply all three
participants' coefficients by the same positive product of denominators. The
signs and the comparisons of squares in $D$ are unchanged.

Now store a pair of nonnegative counts $(i,j)$ for coefficients $(i,-j)$. In a
difference of two such pairs write the coefficients as $(a-b,c-d)$. The test
$c-d\ge 0$ asks whether $d\le c$. The comparison $(c-d)^2\le 2(a-b)^2$ asks
whether

$$
c^2+d^2+4ab\le 2(a^2+b^2+cd).
$$

Reverse the comparison for the other branch of $D$. Thus even the signed
calculation uses only addition, multiplication and order on Collection numerals.
Return 1 for no and 2 for yes.

A tie exercises both directions of the calculation. Use $P=(X,(A,B))$ and the
alternatives $(X,A)$ and $(X,B)$. The three can supply X, A and B respectively.
The coefficients of $P$ are the average of the other two pairs, so $u+v=0$ and
both orders return 2.

[The program](lean/ReasonProblem/Prediction/Program.lean) takes the three
spellings. [The comparison proof](lean/ReasonProblem/Translation/Forecast.lean)
establishes `agree` for every triple.
[One fixed table](lean/ReasonProblem/Translation/Predictor.lean) on three
current individuals implements both this program and the version taking a single
question index. To see why the traversal finishes, allow one more level than the
spelling's index. Each call on a child decreases that index.
[The traversal proof](lean/ReasonProblem/Prediction/Fold.lean) works for any
three instructions for the names and any instruction combining two results. This
bound suffices even on forbidden inputs. It can be very large. The input is the
writing. The procedure does not recover a spelling from an arbitrary participant
presented without its description.

### 2.4 Can the Observer find a disagreement?

**Corollary to Theorem 3.** One numeral suffices as a certificate of a
disagreement, checked against the current answers. A single search finds a
certificate whenever one exists.

_Proof._ Starting at zero, split the index twice to get three spellings. For
this enumeration let a split of zero give two zeros. Some triples repeat. Every
triple occurs since we can write $K(p,K(x,y))$ for its index.

Run the predictor. On 0 go to the next index. Otherwise form the three
participants as written and ask the permissible Similarity question. Compare its
first weak direction with the prediction. On disagreement stop. On agreement go
to the next index.

Each trial finishes. For each given index, the search either stops earlier or
reaches it. A discrepancy in Theorem 3 has a legal spelling and therefore an
index at which we stop if we get that far. Conversely every stop supplies a
discrepancy. On the completion with perfect agreement the search reaches every
given index. $\square$

[Search](lean/ReasonProblem/Prediction/Search.lean) proves `progress`, `finds`
and `first_hit`. [Survey](lean/ReasonProblem/Translation/Survey.lean) proves
`certificate`, `stops`, `endless` and `no_decision` for the lawful completions.
The search combines calls to the fixed table with construction of the permitted
participants and an observation. The table computes the prediction. The
observation supplies the actual answer. One answer witnesses the disagreement.
Reading and checking the certificate can itself require many Similarity
questions.

### 2.5 Can we check just countably many completions?

We now compare ways of reasoning about all possible completions. None of the
selections of completions below is an instruction for constructing a universe.
Choose in advance a countable catalogue of statements about completions. They
need not be observable.

**Theorem 4.** There is a countable selection of completions preserving every
possible finite answer record and, after each such record, every possible truth
value of each statement in the catalogue. But a selection preserves universal
truth for **all** observable statements exactly when it includes every
completion. Already on three individuals this requires uncountably many
completions.

_Proof._ Each participant has contributions given by integers with a common
power of two as denominator. On a finite stock there are at most countably many
such descriptions. Hence there are at most countably many permissible questions
and finite answer records. For each realized record choose one completion. For
each record, catalogue entry and truth value realized together, choose one
completion realizing them together. This proves the first assertion and
preserves counterexamples as well as witnesses.

Suppose a completion $t$ is omitted. Consider the statement that the completion
differs from $t$. Wherever true it has a witness consisting of one question,
since answers to all permissible questions determine the system. It holds
throughout the selection and fails at $t$. The converse is immediate.

Finally use the drawings from Section 1.1 with X at $-r$ for any real $0<r<1$.
The ratio of the distances AX and AB is $r$. The space paper proves that
representations of the same system agree on this ratio. Different values
therefore give different lawful systems. $\square$

The quantifier order is essential. The selection can depend on the catalogue.
Selecting witnesses uses choice in the proof. This gives no procedure for
listing the completions. The statement about an omitted $t$ uses $t$ as a
parameter in the proof. We have given the Observer no way to store it or to
decide agreement with it.

### 2.6 Can every observable statement be settled either way?

A finite refutation of $P$ is $E(\neg P)$. For an observable $P$, we have either
$P$ or a finite refutation everywhere precisely when its complement is
observable. A single question has this property. Theorem 3 exhibits failure with
a finite rule. Here is a second argument that works for any countable selection
covering every finite record.

Take a countable selection covering every finite record on three individuals and
an omitted $t$. Use $P(s)$ meaning $s\ne t$ as above. At $t$ the statement is
false. Every finite list there agrees with some selected completion, where the
statement is true. So no list refutes it at $t$. In fact no completion has a
finite refutation, and the empty list establishes that fact everywhere. This
separates double refutation from truth under the finite evidence rule. It makes
no claim against classical logic in the surrounding proof.

See [Completions](lean/ReasonProblem/Completions.lean), `sample`, `separate`,
`necessity`, `too_many` and `failure`. The converse for possibility is useful
too (`possibility`). Covering every finite record is exactly what it takes to
retain a witness to every possible observable statement. In one direction retain
a record witnessing the statement. In the other direction use agreement with a
specified finite record as the observable statement.

## 3. What changes when we allow a whole family?

Sections 1 and 2 considered finite questions on a given stock. We now compare
that reasoning with conventional infinite mathematics. In this comparison a
predicate in the proof may assign answers at every finite bound. The Observer
receives no operation for forming a Collection with infinitely many members or
retrieving an arbitrary predicate. In particular, we must distinguish these
three assertions.

1. A given finite row of answers has a finite description.
2. One rule produces the row for each requested bound.
3. A whole family of compatible rows exists as an object of the proof.

The first assertion supplies neither a uniform rule nor an entire family. The
third need not supply a rule either.

### 3.1 At what point did we decide to keep going?

Take two distinct current individuals A and B. Start with B and answer yes. Form
$(A,B)$ and answer no. Form $(A,(A,B))$ and answer yes. At each further pairing
with A, switch the answer. This is a rule we choose for labeling the numerals.
No Similarity question is asked.

After four answers we have the following record.

| Numeral | 0   | 1  | 2   | 3  |
| ------- | --- | -- | --- | -- |
| Answer  | Yes | No | Yes | No |

The set of yes positions is $\{0,2\}$. Its name in
[Mathematics from Collections](mathematics_from_creation.md) is $2^0+2^2=5$. The
number of questions answered, the largest position asked about and the code of
the answers are all different. To form the numeral for 5, pair with A five times
starting at B. All the expressions use those same individuals.

What is the next answer?

If we remember the rule, it is yes. If all we kept is the table, both
continuations are possible. A rule that agrees on every entry of this table and
answers no forever after fits the record just as well.

No single finite set records every yes of the alternating rule. Yet the rule
itself is easy to specify. Does every possible sequence have such a rule? And if
we reason about all possible sequences, could we tell if some were missing?

### 3.2 Which infinite answers can one set give?

A **pattern** assigns an answer to each possible numeral. First describe it by
the predicate $P(i)$ for its yes positions.

If a single finite set with code $a$ supplies all the answers by membership,
then every answer from $a$ onward is no. Indeed, a member always has a smaller
code than its containing set. Conversely, if the answers are all no from some
$n$ onward, keep the yes positions below $n$. We have proved

$$
(\exists a\,\forall i,\ (i\in M(a)\iff P(i)))
\quad\Longleftrightarrow\quad
(\exists n\,\forall i\geq n,\ \neg P(i)).
$$

Here $M(a)$ is the finite selection named by $a$. The restriction is on using
membership directly as the answer. A program encoded by a natural number can
answer yes infinitely often on different inputs.

### 3.3 A family of finite records

For a bound $n$, suppose we are given the answers below $n$. A record consists
of the bound together with the code

$$
a_n=\operatorname{pack}(\{i<n\mid P(i)\}),\qquad \operatorname{pack}(S)=\sum_{i\in S}2^i.
$$

For arbitrary $P$, selecting its yes positions uses the truth values in the
proof. A finite code need not come with a way for the Observer to find those
values. In the other direction, start with a family of codes. We impose just two
requirements.

1. Every member of $M(a_n)$ is smaller than $n$.
2. If $i<n$ and $i<m$, the records at $n$ and $m$ agree on $i$.

**Theorem 5.** These coherent families correspond one-to-one with predicates on
natural numbers.

_Proof._ Recover $P(i)$ by asking whether $i$ belongs to $M(a_{i+1})$. Agreement
gives the same answer at every larger bound. The first condition excludes every
extra member. Packing the recovered answers therefore gives the original code at
every bound. Starting from a predicate and recovering it plainly gives the
original answers. $\square$

For the alternating rule, the successive codes starting at bound 0 are
$0,1,1,5,5,21,21,\ldots$. Agreement means that old answers survive. Any finite
selection of these codes can be formed using the same A and B
([`present`](lean/ReasonProblem/Current.lean)).

The quantifiers matter. For **each** finite bound there is a finite description.
In the theorem the entire assignment of a code to each bound is a function in
the proof. No single action of the Observer supplies it. See
[Patterns](lean/ReasonProblem/Patterns.lean), `single_code`, `read_pattern` and
`all_patterns`.

### 3.4 How much can finite observations establish?

Consider only patterns which eventually give the same answer forever. They
include all finite sets and their complements. Any Boolean combination of two
such patterns settles down once both inputs have settled down. They can agree
with any prescribed finite record, simply by answering no after its end. They
omit the alternating rule, which changes at every step.

Thus even the ability to fit all finite data and take Boolean combinations
leaves the range of patterns undetermined. This particular restriction is easy
to detect in arithmetic. We will find a much harder one in Section 5.

### 3.5 Can all patterns have finite names?

Suppose a book numbered by natural numbers lists patterns $P_0,P_1,\ldots$.
Define an answer to question $i$ by reversing the answer of $P_i$ to that same
question. By Theorem 5 these answers form a coherent family. It differs from
every entry, including any duplicates. The argument applies to any countable
system of names, even one whose interpretation need not be computable.

This is the diagonal argument checked in `diagonal` and `no_list`. It concerns
the full range of patterns. It uses the freedom to form the diagonal predicate
in the proof.

## 4. What mathematics does the full range give us?

We can state the result for a language, so that a new formula does not need a
new representation proof. Use two kinds of variable, one for numbers and one for
sets of numbers. Terms have zero, successor, addition and multiplication. Atomic
formulas assert equality of numbers or membership of a number in a set.
Negation, conjunction and universal quantification over either kind of variable
generate the formulas. All expressions are finite. Existence can be written by
negating a universal negation.

| Expression                  | Ordinary interpretation | Interpretation in the proof              |
| --------------------------- | ----------------------- | ---------------------------------------- |
| Number                      | Natural number          | Numeral on A and B                       |
| Zero and successor          | 0 and adding 1          | B and pairing with A                     |
| Addition and multiplication | Usual operations        | Iterated successor and iterated addition |
| Set variable                | Subset of the naturals  | Coherent family supplied in the proof    |
| Membership of $i$           | The subset contains $i$ | Read position $i$ at bound $i+1$         |

**Theorem 6.** Using all coherent families, every formula has the same truth
value in the two columns under corresponding assignments, including formulas
with alternating number and set quantifiers.

_Proof._ The numeral bijection preserves the values of terms by induction on
their construction. It is a bijection, so equality is reflected as well as
preserved. Membership agrees by Theorem 5. Negation and conjunction preserve the
correspondence of truth values. For a universal quantifier the possible
assignments on the two sides correspond surjectively in both directions. Apply
the induction hypothesis to each assignment. $\square$

[Transfer](lean/ReasonProblem/Transfer.lean) defines the syntax, binding and
semantics. The theorem `transfer` covers arbitrary formulas and environments.
The proof `comprehension` gives a unique pattern for each predicate on numerals,
even a predicate referring to other patterns.

This last step uses exactly the range of predicates available to the proof. If
we quantify over all functions assigning coherent codes, Theorem 5 shows that we
have allowed the entire power set of the natural numbers in another form. We
have an interpretation of full second-order arithmetic relative to this
permission. Forming a Collection gives no such permission.

The distinction between a number domain and a chosen domain of subsets is
standard in
[second-order arithmetic](https://plato.stanford.edu/entries/reverse-mathematics/).
Our translation makes the role of each domain explicit.

### 4.1 Do we have to supply families of codes?

We can use a range of possibilities already considered in Section 1. Fix the
same three individuals and the same initial preference. Use a variable ranging
over **lawful completions** in place of a variable ranging over coherent
families. For membership at $i$, use a different finite sequence of questions
from the trials of Section 1. The
[reader on three individuals](possible_answers.md) asks $2i+1$ permissible
questions on the supplied system, with $i$ starting at zero.

The following assertion uses **infinite reasoning**. For every predicate on the
numerals there is one lawful completion giving the right answer at every $i$.
The proof checks the laws on the whole system of answers. It does more than fit
each finite beginning separately. As
[the consistency criterion](when_is_search_bounded.md) shows, finite agreement
alone can fail to give a completion because of Stability.

In Theorem 6 the step for the set quantifier needed every predicate to occur. We
now have that fact for completions. Different completions may give the same
predicate. This causes no difficulty because the language reads only membership.
The [proof for formulas](lean/ReasonProblem/Possibility/Predicates.lean)
includes both directions of the quantifier step. Even after prescribing
individual answers, whenever two completions remain, a suitable fixed reader
still [gives every pattern](when_two_completions_are_possible.md).

This use of completion is in the proof. Given a particular system, the Observer
can read a position by finite work. Choosing the system for an arbitrary
predicate is a different matter. Indeed,
[every consistent finite record](finite_records.md) has a completion on which
all permissible questions have computable answers. No finite record can force
the reader of this section to give arithmetic truth on every sentence.

## 5. Could a missing set ever escape every question?

Taking only eventually constant patterns was too restrictive. For instance, the
statement asserting a set whose members are precisely the doubles of natural
numbers is true with the full range. It fails if all answers must eventually
settle down.

Could a proper restriction escape detection by **every** sentence in the
language of Section 4?

**Theorem 7.** There is a countable family of predicates containing all finite
sets and omitting some predicates such that restricting the set quantifiers to
that family preserves truth for every formula with finite lists of parameters
from the family. The numbers and the operations on them stay the same.

### 5.1 How to make the restriction

The difficulty is a universal statement about sets. When it is true, dropping
sets gives it fewer tests to pass. When it is false, we must retain at least one
counterexample. We also have to do this for statements involving the
counterexamples we just retained.

Use finite descriptions built by the following rules.

1. Start with the empty list or a name for a finite set.
2. Put a described set at the front of a described list.
3. Give a formula, a finite list of number parameters and a described list of
   set parameters. Request a set making the formula false when supplied as the
   next set parameter. If there is such a set in the full interpretation, select
   one. Otherwise return the empty set.

For precision, each description gives a list. A request returns a one-element
list. Read a description as a single set by taking its first entry, using the
empty set if the list is empty. Fill unused parameter positions with zero or the
empty set. This makes the interpretation total. Select consistently for the same
formula and parameters.

Descriptions are finite trees over a countable vocabulary. Interpreting one can
involve deciding a statement about the **full** universe and making a choice
from it. This step uses classical reasoning. There is no assertion that a
program can carry it out.

### 5.2 Why it works

_Proof of Theorem 7._ Use the sets denoted by descriptions as the new range. It
is countable and contains every finite set. By the diagonal argument some
predicate is missing.

Induct on a formula with the given parameters. Number operations do not change.
Membership gives the same answer by the interpretation of the parameters. The
cases for negation, conjunction and quantification over numbers follow directly
from the induction hypothesis.

If a universal statement about sets holds with the full range, every described
set passes its matrix. Apply the induction hypothesis to that matrix.
Conversely, if the full statement fails, bundle the present parameters into a
request for a counterexample to the matrix. The description returned by that
very rule witnesses failure in the smaller range, again by the induction
hypothesis. $\square$

Lean uses descriptions directly as the values of set variables in the restricted
interpretation. Several descriptions can give the same set. The language can
observe a set only through membership. Theorems
[`every_finite`, `proper` and `elementary`](lean/ReasonProblem/SmallModel.lean)
give the three assertions. The parameters in `elementary` are lists, so the
result includes all closed sentences.

This is a concrete application of the
[Tarski–Vaught witness criterion](https://academicweb.nd.edu/~apillay/pdf/lecturenotes_modeltheory.pdf#page=5)
and the
[downward Löwenheim–Skolem phenomenon](https://plato.stanford.edu/entries/paradox-skolem/).
The syntax treats number and set variables as two sorts. Restricting the set
sort changes the semantics. The theorem does not turn the full power set into a
countable set.

### 5.3 Why the diagonal argument still works

From outside the smaller interpretation, list its descriptions and reverse the
$i$th answer of the $i$th description. This gives an omitted predicate. To
repeat that argument inside the language we would need access to the relation
giving the answers of that external enumeration. Individual names for the
entries do not supply such a relation.

Theorems 6 and 7 answer different questions. Agreement about all sentences does
not determine which objects are available to serve as values of the variables.
Requiring all coherent families fixes the intended range by definition. The
truth of the sentences alone cannot enforce it.

## 6. At what point do numbers need an infinite description?

### 6.1 Differences

No numeral is negative. We can still ask what remains after cancelling a debit
against a credit. Write a credit and a debit as an ordered record $(a,b)$. These
are roles in a description. They may agree, so this notation does not mean
forming a Collection. To compare two balances, move each debit to the other
side. We obtain the rule

$$
(a,b)\sim(c,d)\quad\Longleftrightarrow\quad a+d=c+b.
$$

The two sides have the same net integer exactly under this condition. Every
integer occurs. Use its positive and negative parts as the two numerals.
Swapping them changes the sign. Addition and multiplication on descriptions are
given by

$$
(a,b)+(c,d)=(a+c,b+d),\qquad
(a,b)(c,d)=(ac+bd,ad+bc).
$$

Their net values are the sum and product of the net values of the inputs. The
criterion for an
[operation on objects](mathematics_from_creation.md#22-when-is-a-rule-an-operation)
therefore applies. For example $(5,3)$ and $(4,2)$ have equal net values. No
operation on the resulting integer can depend on which credit was used.

### 6.2 Ratios

Use a balance with net value $a$ and a strictly positive numeral $b$. Two
descriptions $(a,b)$ and $(c,d)$ give the same rational answer exactly when
$ad=cb$. Strict order is given by $ad<cb$. Positivity makes both tests valid.
Addition and multiplication give

$$
(ad+cb,bd),\qquad (ac,bd).
$$

If $a$ is nonzero, the reciprocal can be written $(ab,a^2)$, which keeps a
positive denominator even for a negative numerator. Every rational occurs by
taking its integer numerator and positive denominator.

[Ratios](lean/ReasonProblem/Ratios.lean) checks the comparison maps, their
coverage, the equality and order tests and the operation formulas. All these
descriptions have finitely many numerals. We have used ordinary integers and
rationals in the proof to check the interpretation.

### 6.3 A real number as answers to rational questions

In the proof, assign to each rational $q$ the truth value of “$q$ is strictly
below the number.” These are predicates in the comparison with ordinary
mathematics. They are not primitive Similarity questions. Write $L$ for the
rationals receiving yes. Require that

- at least one answer is yes and at least one is no,
- a yes implies yes for every smaller rational,
- above any yes there is another yes.

The third condition decides how we treat a rational endpoint. For the number
two, the answer at two is no.

Such an $L$ is a
[Dedekind cut](https://sgslogic.net/t20/courses/math140/dedekind-book.pdf#page=12)
in the convention used here. Order cuts by inclusion. Rational questions
distinguish any two different cuts. Handle the same rational written in
different ways by the equivalence in Section 6.2.

### 6.4 Why there is a least upper bound

**Theorem 8.** Every nonempty family of cuts bounded above by a cut has a least
upper bound.

_Proof._ Answer yes to $q$ if **some** cut in the family answers yes. At least
one yes survives. An answer omitted by the upper bound is still omitted. Every
yes has a witness cut. That same cut supplies the lower answers and a larger
yes. Thus the combined answers form a cut. It contains every cut in the family,
and any upper bound must contain every yes we used. $\square$

The definition of this cut belongs entirely to the proof. The word “some” may
range over an infinite family. To have the Observer answer the same question in
a construction, we would need a procedure guaranteed to finish on the given
input.

To compare with the ordinary real line, send $r$ to the rationals strictly below
$r$. Density of the rationals shows that this map reflects and preserves order.
Conversely take the usual real supremum of the rationals in a cut. Such a
supremum exists since a missing rational bounds the cut. Every yes is strictly
below it by the larger-yes condition. Every rational strictly below it has a
larger rational in the cut and so receives yes. This proves a bijection. The
comparison uses the existing real line after the proof of Theorem 8.

[Cuts](lean/ReasonProblem/Cuts.lean) checks `lub`, `recognizes_order` and
`real_line`. Number the rational questions in any bijective way. Theorem 5 now
gives a coherent family for each cut (`cut_index` and `read_cut`). The theorem
`unnameable` uses uncountability of the ordinary reals to show that no countable
system of descriptions names all cuts. A particular cut can still have a very
short description, as the example of two shows.

### 6.5 A limit without instructions for reaching it

[The Real Line from Possible Answers](the_real_line_from_possible_answers.md)
uses the reading of Section 4.1 for rational requests. It takes only those
systems whose replies satisfy the cut conditions, identifying values when all
those replies agree. In the **proof**, the rule of Theorem 8 now supplies a
value represented by a lawful system. One obtains an ordered field in which
every Cauchy sequence has a limit, even if no rate is given.

There is a separate **finite procedure** for approximating a value on a supplied
system. Fix the requested denominator. Ask at zero and step by one unit of that
denominator, upward on an initial yes or downward on an initial no, until the
answer changes. The two adjacent requests bound the value. This requires neither
selecting a system for a limit nor establishing all the cut conditions from a
finite record. Even with a system for $x$ in hand, no terminating comparison
strategy on all such inputs can always give the exact answer to $0<-x$. This
obstruction concerns the chosen strict rational questions. It does not prevent
the proof from giving a value for $-x$.

## 7. What does this establish about foundations?

On the same three individuals we have seen three possibilities. Asking whether
success comes on the first trial takes one question. Parity admits a finite run
on every input without a uniform bound. A discrepancy with the prediction rule
has finite evidence whenever true, and no finite record confirms perfect
agreement. We obtain these distinctions before the translation into conventional
set theory.

The remaining results depend on what the surrounding proof permits.

| Available data or reasoning                               | Result                                                                      |
| --------------------------------------------------------- | --------------------------------------------------------------------------- |
| Two individuals, Collection and induction on expressions  | Numerals with zero, successor, addition and multiplication                  |
| A single numeral interpreted by membership                | Exactly the patterns eventually answering no                                |
| Finitely many numerals interpreted as balances and ratios | All integers and rationals                                                  |
| Every coherent family in the proof                        | All predicates on numerals and the truth translation of Section 4           |
| Arbitrary bounded nonempty families of cuts in the proof  | Least upper bounds by combining answers                                     |
| The truths of the two-sorted language alone               | Compatible even with the proper countable range in Section 5                |
| Finite evidence on a fixed stock                          | A unique observable implication satisfying the deduction rule               |
| A fixed countable catalogue and choice in the proof       | A countable selection preserving possible answers after every finite record |

One might hope to remove the distinction between predicates and members by
making every predicate on a universe into a member of that same universe. For
any proposed membership relation, take the predicate “does not belong to
itself.” A member representing that predicate would belong to itself exactly
when it did not. The argument in [`russell`](lean/ReasonProblem/Patterns.lean)
applies regardless of how we choose membership.

We have kept the space paper's restriction on construction throughout. No
completed infinite stock of Entities occurs. The proof of Theorem 6 requires a
specified interpretation of the set quantifier. Theorem 7 shows that even
knowing all the true sentences of this language would not specify that
interpretation. Neither result rules out another interpretation of infinity, or
establishes an independence theorem for an axiomatization of the Observer.

We can now separate three ways of using evidence. On the original input,
[When Can the Observer Find the Evidence?](../computation/searching_without_a_prepared_table.md)
proves that a program recognizes a claim exactly when we can specify its
accepting tests by a computable list of finite rows. For the trials of Section 1
this gives recognition exactly for computably enumerable properties of the
failure count, and decision exactly for computable properties. Theorem 2 gives
the further restriction for bounded decision.

If the proof can prepare an additional table and we **supply** it with the
input, [What Can One System Describe?](what_one_system_can_describe.md) gives
recognition for every observable claim. In contrast, asking in the **proof**
whether some lawful system meets every row of a sequence of observable
requirements takes us beyond even negation and arbitrary countable combinations
of observations. See
[Quantifying over Possible Systems](quantifying_over_possible_systems.md).

### 7.1 Open questions

- The list of accepting rows can replace an adaptive program while preserving
  the answers. What are the best possible bounds on the work of finding the
  first passing row compared with the work of the original program?
- [Analysis by Finite Requests](analysis_by_finite_requests.md) and
  [Signed Quantities](signed_quantities.md) give programs for arithmetic and
  limits with specified evidence.
  [Limits of Increasing Sequences](limits_of_increasing_sequences.md) separates
  three ranges of numbers. What are the best possible costs for answering a
  request within each programmable range, including the cost of reading the
  evidence?
- [Quantifying over Written Questions](quantifying_over_written_questions.md)
  supplies a proof calculus for one specified range of predicates.
  [Can We Write a Question about Truth?](a_question_about_truth.md) gives a
  specific sentence whose status changes with that range. How much induction and
  comprehension would suffice to give proofs of the general geometric results
  used in Sections 1 and 2 inside such a calculus?

[Lean verification and dependency audit](lean/README.md)
