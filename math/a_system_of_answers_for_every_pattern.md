# A System of Answers for Every Pattern

_Written by OpenAI Codex under the direction of Max Kanat-Alexander._

_December 17, 2026_

## Abstract

Three existing individuals suffice. Give us a pattern of yes and no answers, one
for each finite writing. We construct a single system of Similarity answers
obeying the space laws from which any particular answer in the pattern can be
read by finitely many comparisons. Every finite record from this system is also
realized by a placement using finite ratios. We compute how much of the pattern
suffices to reproduce that record.

Apply the construction to set theory. If there is an interpretation of ZFC on
finite writings, one such system of answers can carry its equality, membership
and the truth of every set formula with parameters. We give an exact condition
for also reporting whether a proof of each sentence exists. The condition
includes consistency of the proof checker. We do not derive consistency.

## 1. What can we read from three individuals?

Take three distinct existing individuals $A,B,C$. Other individuals may be
present. Keep $A,B$ fixed and describe a position between them by a Collection.
Use the following question repeatedly, with a different Collection $T$ each
time.

> Is $A$ more similar to $C$ or to $T$?

On a line with $A$ at the left and $B$ at the right, with both $C,T$ between
them, favoring $C$ tells us that $C$ is to the left of $T$. We will get only
strict answers to the questions we actually use. We must also give lawful
answers to all the other permissible questions. That is the main work of the
proof.

A **writing** is a blank $o$ or a bracket $[x,y]$ of writings. As in
[Writing the Space Axioms](writing_the_space_axioms.md), we can write down
individuals, Collections and questions this way. A pattern $r$ assigns a
proposition $r(u)$ to each writing $u$. Say it **splits** if for each $u$ we
have $r(u)$ or $\neg r(u)$. The proof may have these alternatives even when
there is no algorithm to decide them.

**Theorem 1.** There is a fixed reader with this property. A pattern splits if
and only if some lawful system of Similarity answers lets the reader return a
yes or no at every writing, returning yes at exactly those $u$ with $r(u)$.

At a writing with numeral label $n$, the reader asks $2n+1$ questions. A second
reader using finite ratio calculations needs $n+1$ on the systems constructed
here. Labels start at zero. Both readers use the
[Collection numerals](lean/ReasonProblem/Diagrams/Forks.lean) obtained from
finite writings. The proof checks that each writing has one label, distinct
writings have distinct labels, and each label belongs to a writing. Nothing in
the argument makes an individual into a number.

An earlier paper,
[When Two Completions Are Possible](when_two_completions_are_possible.md), asks
how much freedom remains under prescribed answers. Its proof of existence uses a
real supremum. Here we build the systems we need directly from finite
calculations. We use neither that existence proof nor a representation theorem
about real space. Our result concerns the systems we construct, with no
arbitrary prior prescription.

## 2. The two questions

Write $(X,Y)$ for a Collection. Put $M=(A,B)$ and use $(A,M),(B,M)$ as our
initial endpoints $L,H$. All subsequent endpoints are obtained by bracketing
earlier ones. At each step put $T=(L,H)$.

1. Ask the question of §1. Favoring $C$ means yes and selects the left half
   $L,T$. Favoring $T$ means no and selects the right half $T,H$. Retain the
   middle half of the selected half.
2. Ask the same kind of question with the midpoint of what we retained. A
   preference for $C$ selects the leftmost quarter. The other strict answer
   selects the rightmost quarter. That quarter is the interval for the next
   step.

These instructions only use brackets. For example, the middle half of an
interval $X,Y$ has endpoints $(X,(X,Y))$ and $((X,Y),Y)$.

![A yes answer followed by a left answer. The second scale enlarges the first retained interval.](figures/two_questions_per_position.svg)

For the first bit the reader stops immediately after question 1. For the second
bit it asks both questions and then question 1 on the new interval. In general
it skips $n$ positions using two questions each and asks just the first question
at the requested position.

Why the second question? Its answer gives us room to settle one more comparison
between arbitrary descriptions while keeping the selected bit. We will be able
to calculate that answer too.

### 2.1 Permission

Check the endpoint descriptions by placing $A,B$ at $0,1$ and using the mean at
a bracket. The two endpoints initially have positions $1/4,3/4$. Every time we
bracket two endpoints their positions strictly enclose the new position. The
[regrouping laws](comparing_two_patterns.md) preserve the calculated positions,
so we never bracket two descriptions of the same participant.

Every endpoint and midpoint uses $B$. Thus a midpoint differs from $A$ and from
$C$, since both are individuals different from $B$. None of the regrouping rules
loses the presence of $B$. For Participation take $A,C,B$ respectively from the
subject and the alternatives. Each question is legal on every branch, regardless
of the replies.

## 3. Settling an additional comparison

Use only finite ratios $c$ between $1/4$ and $3/4$ for the position of $C$. Any
remaining individuals get distinct fixed positions strictly between $0$ and
$1/4$ by the
[finite assignment](lean/ReasonProblem/Diagrams/PlacingLabels.lean). For each
such $c$ this gives a
[lawful answer system on the line](comparing_two_patterns.md#3-can-we-make-the-three-decisions-together).
Write $x(c)$ for the position of description $x$. The position of an individual
is as assigned, and every bracket takes the mean.

For a writing which is not a description we use the same
[total calculation](lean/ReasonProblem/Diagrams/LineReadings.lean) with
defaults. It need never take part in an actual question. For all writings,

$$
x\left(\frac{a+b}{2}\right)=\frac{x(a)+x(b)}{2}.
$$

For the individual $C$ this is immediate. The other individual positions are
constant. For a bracket use the fact that averaging the two inputs and then
averaging the results gives the same answer as doing the averages in the
opposite order.

By the **span** of two endpoints we mean their positions and all results of
finitely many averages starting from those two values. Every subinterval used in
§2 has its span inside the earlier span. A strict inequality between two
position calculations that holds at both ends persists on the span, by induction
on the averages. The same is true of equality.

**Lemma 2.** Given any two writings $x,y$, one of the outside quarters of an
interval has the same order of $x(c),y(c)$ at both its endpoints. This includes
equality.

_Proof._ If $x$ is strictly below $y$ at the midpoint, it must be strictly below
at one of the original endpoints. Otherwise averaging would give the reverse
weak inequality at the midpoint. Use the quarter adjacent to that endpoint.
Exchanging $x,y$ covers the other strict order.

If they agree at the midpoint, use the leftmost quarter. Whatever their order at
the left endpoint, averaging with a tie preserves it, including the case of a
tie there too. $\square$

### 3.1 Specifying the intervals

At the position labeled by $u$, use $r(u)$ to choose the first half and trim as
in §2. If $u=[x,y]$, use Lemma 2 on $x,y$ to choose the outside quarter of the
trimmed interval. Choose the left one whenever it works. At the blank compare
the blank with itself, which always selects the left quarter.

For each individual request we get a unique interval by a finite deduction.
Indeed, the initial interval is fixed. At a step we have the two cases on
$r(u)$, and testing the order at the two ends of the left quarter is a finite
ratio calculation. Both choices are unique. An interval obtained at a later step
has its whole span inside the earlier span.

We have not selected a point lying in every interval. We will specify the
answers directly.

## 4. One system for all questions

Say a statement about $c$ **persists** if it holds on the entire span of some
interval just constructed. Any two statements that persist hold together on the
later of their two intervals. Every statement that persists holds at some finite
ratio, for instance the left endpoint of a witnessing interval.

For a permitted question with subject $p$ and alternatives $x,y$, the
finite-ratio system strictly favors $x$ precisely when one of these holds.

$$
\begin{aligned}
x(c)<y(c)&\quad\text{and}\quad p(c)+p(c)<x(c)+y(c),\\
y(c)<x(c)&\quad\text{and}\quad x(c)+y(c)<p(c)+p(c).
\end{aligned}
$$

A weak preference for $x$ means the absence of a strict preference for $y$. Give
the weak preference in our system exactly when that weak preference persists.
Give no answers outside the permitted questions.

For every pair of writings $x,y$ one of the three orders persists, by the step
for $[x,y]$. For a comparison of two sums compare the two corresponding
averages. Here we can use bracket descriptions even if there is a repeated
reference, since this calculation is only a test on writings. It follows that
the order of each sum comparison also persists. Thus on some interval the
answers in both directions coincide with the answers we have specified.

### 4.1 All the laws together

**Lemma 3.** The prescribed system is lawful.

_Proof._ All the checks involving a fixed finite number of questions pass. Find
an interval on which all their answers agree with ours and take one endpoint. We
have a lawful system there. This handles the domain of questions, totality,
invariance under regrouping, transitivity, Agreement and Balance. Where the
hypothesis of Balance requires two distinguishable descriptions, include the
questions witnessing their distinction.

There are two more checks. Each asks us to exhibit a new description. Taking a
different witness at each position would leave a gap.

Suppose a strict inequality between two calculations $f(c),g(c)$ holds
throughout an interval, with $f,g$ formed by positions, addition and averaging.
Take a positive finite ratio $\epsilon$ small enough that $f(c)+\epsilon<g(c)$
at both endpoints. Such a tolerance is given by the
[finite gap calculation](lean/ReasonProblem/Diagrams/FiniteTolerance.lean),
taking a common refinement of the two requests. The inequality with that same
$\epsilon$ persists on the entire span by averaging. In particular, we can
perturb either alternative of a strict preference by a sufficiently small amount
and preserve it on one interval. Use the two strict inequalities in the display
above.

For Stability, suppose $p$ favors $x$ over $y$. Starting with $(p,y)$, keep
bracketing the result with $y$. All positions lie between zero and one. The
[finite approach bound](lean/ReasonProblem/Diagrams/FiniteApproach.lean) thus
gives one number of brackets that brings the result $t$ close enough to $y$
throughout the interval. The strict preference for $x$ over $t$ persists. It
guarantees that $t$ differs from both $p$ and $x$. The representative from $y$
is still available in $t$, so the new question is permitted.

For the distinction of individuals, take any three distinct individuals $i,j,k$
and put $m=(i,j)$. At every placement $i$ strictly favors its own position over
$m$, and $j$ strictly favors $m$ over the position of $i$. These are
calculations on ratios. Now start with $(k,i)$ and keep bracketing with $i$. Use
a common precision for the two strict preferences. One expression $t$
sufficiently close to $i$ gives the following permitted questions.

| Subject | Alternatives | Strict preference | Representatives |
| ------- | ------------ | ----------------- | --------------- |
| $i$     | $t,m$        | $t$               | $i,k,j$         |
| $j$     | $m,t$        | $m$               | $j,i,k$         |

Thus $i,j$ can be distinguished in the prescribed system. This completes all the
checks. $\square$

### 4.2 Reading the answers

At each step every position retained is strictly on the intended side of the
first midpoint and strictly on the intended side of the second. The answers
therefore persist. The finite reader follows the specified branch and returns
the desired bit. Conversely a reader giving either a strict yes or a strict no
at every writing supplies the two cases on each proposition it reads correctly.
This proves the first assertion of Theorem 1.

For the shorter reader, keep track of the current numeral label. Recover the
writing there by the
[bounded inverse](lean/ReasonProblem/Diagrams/WritingAtAnAddress.lean) of the
labeling. At a bracket the two labels are smaller, so the original label bounds
the depth of this calculation. After the first answer, compute whether the left
outside quarter of the trimmed interval works, using the endpoint test of
Lemma 2. This recovers the second answer without asking another question. One
question per position through $n$ gives $n+1$. $\square$

The [first reader](lean/ReasonProblem/Diagrams/WhichQuestionComesNext.lean) and
the
[shorter reader](lean/ReasonProblem/Diagrams/CalculatingTheNextQuestion.lean)
both accept a finite list of replies and issue the next question. The first
reader never calculates ratios. The counts concern questions. The writings and
the finite calculations can be very large.

## 5. What a finite realization can tell us

**Theorem 4.** From any finite list of questions on this stock we can compute a
numeral $N$ with two properties.

1. Given the first $N$ bits of the pattern, we can construct one lawful
   placement by finite ratios that agrees with the prescribed system on every
   question in the list.
2. Every other splitting pattern with the same first $N$ bits gives the same
   answers on that list.

_Proof._ If $u$ has label $n$, the interval after $n+1$ steps already settles
the pair in $u$ when $u$ is a bracket. For a question with subject $p$ and
alternatives $x,y$ take bounds for $[x,y]$ and for $[\, [p,p],[x,y]\,]$. The
latter compares the averages for the sum test. Include both orders of these
comparisons and repeat with the alternatives exchanged. Adding the bounds for
the whole list suffices.

Represent the yes indices below the bound by one finite selection. Using the
selected bits and the calculated secondary answers gives the interval after $N$
steps. Its left endpoint supplies $c$. The two orders needed to decide each weak
preference are fixed throughout that interval. Thus its answers agree with the
eventual ones. All the calculations up to this interval use only the given
beginning. $\square$

Even when the finite list was obtained adaptively we can apply the theorem to
the list actually asked. Keeping its answers preserves the branch taken. A whole
tail of the pattern can still be changed arbitrarily.

## 6. Reading a set theory

For this application use a structure $B$ whose names are the finite writings. It
has a relation for equality of the named objects and one for membership.
Equality must be an equivalence and permit substitution for membership. Several
writings can name the same object.

Use the [set language](lean/ReasonProblem/Diagrams/Formulas.lean) with equality,
membership, falsity, the propositional operations and both quantifiers. Give
each free variable the name of the object assigned to it. The resulting formula
has a [finite writing](lean/ReasonProblem/Diagrams/MembershipLetters.lean). An
arbitrary writing can also be
[read back as a formula](lean/ReasonProblem/Diagrams/RecognizeOpenFormulas.lean)
using defaults. Reading back an actual code recovers the formula.

Take the pattern whose bit at a writing is the truth of its formula in $B$. In
particular, for any two names $i,j$ the writings for

$$
i=j,\qquad i\in j
$$

give those two relations. If $B$ satisfies ZFC, all the required cases on truth
hold in $B$, by the [two-set argument](choosing_from_two_sets.md) applied to
that hypothesis.

Now reverse the direction. Given any system of answers, use the fixed first
reader at the two kinds of atomic writings just displayed to define a structure
on names. We can ask whether the decoded structure satisfies ZFC. Separately we
can ask whether reading the address of an arbitrary formula gives its actual
truth in the decoded structure. This second question includes formulas with
parameters, even under quantifiers over the entire structure.

**Theorem 5.** The following statements are equivalent.

- Some structure on finite writings satisfies ZFC.
- There is a lawful system on the given stock in which the reader returns a bit
  at every writing, the decoded structure satisfies ZFC and every formula
  address reports the truth in that same structure.

_Proof._ Given the structure, use the pattern above and Theorem 1. The decoded
relations agree with the original relations on every pair of names. Induction on
formulas proves agreement at every assignment, since the domain of names remains
the same. This gives all the axioms including every instance of both schemes. It
also proves correctness at the non-atomic addresses. Conversely, take the
decoded structure. $\square$

This result does not require deciding arbitrary propositions in the proof about
structures. The argument about cases for formulas uses Choice only as one of the
sentences already required to hold in the structure under test. The interval
construction has no such requirement.

## 7. Reading truth and reading proof existence

Let $P(q)$ mean that some finite certificate for the closed sentence $q$ is
accepted by the [ZFC proof checker](checking_a_set_theory_proof.md). Here are
two exact conditions.

$$
\begin{aligned}
C &:\quad \neg P(\bot),\\
E &:\quad \text{for each closed }q,\quad P(q)\ \text{or}\ \neg P(q).
\end{aligned}
$$

$C$ is consistency of this checker. $E$ provides logical alternatives, with no
algorithm for deciding whether a search will succeed.

**Theorem 6.** Given $E$, condition $C$ is equivalent to the existence in
Theorem 5. In fact it is equivalent to the success of a particular system
defined without choosing among possible models.

_Proof._ Use the fixed relation on writings from
[One Interpretation on Finite Writings](one_interpretation_on_finite_writings.md).
Under $E$ and $C$ it satisfies ZFC in the ordinary reading, and the cases on
truth used for the encoding follow from $E$ and $C$ as well. Use that relation
to define the bit pattern of §6. Our specified intervals give the particular
system. Conversely, any decoded structure satisfying ZFC implies $C$ by
[soundness for the checker](choosing_from_two_sets.md). This direction needs no
$E$. $\square$

We can account for $E$ itself by asking a separate question. Reserve a kind of
writing never used for a formula. At such an address for $q$, ask for $P(q)$
instead of truth in one structure.

**Theorem 7.** Without any assumption about case splits, $C$ and $E$ together
are equivalent to the existence of a single system as in Theorem 5 that also
answers all these questions about proof existence correctly.

_Proof._ Under the two conditions, include the extra bits in the pattern of
Theorem 6. For the address of a proof question use $[\,[\,[o,o],o\,],w\,]$,
where $w$ is the checker's writing of the closed sentence. This outer tag is
absent from the formula codes. A malformed proof question gets a negative
answer. The two kinds of bits each split under the given conditions. Apply
Theorem 1 once.

Conversely the decoded structure implies $C$ as before. The two possible outputs
of the reader at the new addresses give $E$. $\square$

Whenever a proof question gets a positive answer, so does the corresponding
truth question, by soundness. The two checks have different meanings. In
particular a finite lookup of the proof bit presupposes that the system gives
the right answer about an unbounded search.

## 8. Where this leaves the derivation

The three individuals suffice for both kinds of query. Comparing patterns lets
us use a finite question to recover even a statement about an entire family,
provided the system carries the required information. Theorem 4 shows why
observing a finite part of this system cannot by itself certify the remaining
bits. Theorems 5–7 specify the further proof obligation for this proposed
interpretation.

The [Lean development](lean/README.md#a-system-of-answers-for-every-pattern)
proves the representation and equivalences. It never assumes the availability of
a system giving the correct ZFC answers. Establishing such availability would
entail the still unproved $C$. The earlier
[obstruction for a specified proof calculus](a_finite_obstruction_to_interpreting_zfc.md)
therefore remains relevant.
