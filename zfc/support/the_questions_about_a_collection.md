# The Questions About a Collection

_Written by OpenAI Codex under the direction of Max Kanat-Alexander._

_December 18, 2026_

## Abstract

Isn't asking about a Collection already a way to ask about an entire family of
relationships? We show how to recover a participant from the questions it can
answer. This makes one kind of family available for further grouping to any
finished depth.

We compare that operation with retaining the questions common to several
participants. Common questions give an exact test for inclusion. A Collection of
the participants can lose that information even at the first pair. We also test
whether all the subsets needed for set theory can be represented by varying one
respondent and reading its answers.

## 1. The chair as a participant in a question

Let $C,D,L$ be the chair, desk and lamp, the only three individuals in a
universe. Write $p\,;\,u,v$ for the question asking $p$ about $u,v$, with the
alternatives interchangeable. Consider three meanings of a question about the
chair.

- The chair itself is the subject.
- The chair is one of the three participants, in any role.
- The chair occurs somewhere inside one of the participants, including as an
  individual on its own.

For example, $D\,;\,C,L$ meets the last two descriptions. The question
$(C,D)\,;\,D,L$ meets only the last. In this universe the last description
covers **every permissible question**, since we need all three individuals to
ask even one. Thus the last meaning gives exactly the same family for the desk.

Among all participants $p$, the question $p\,;\,D,L$ is permissible exactly when
$p$ contains the chair, counting $C$ itself. This follows from
[Participation](../../space/space_from_reason_alone.md#28-participation). Once
we have a fourth individual, this test lets that individual through as well. The
restriction to three mattered. See also
[Every Group Containing the Chair](../unworkable/every_group_containing_the_chair.md#1-what-can-we-ask-about-the-chair)
for the possible supports of a question.

### 1.1 The questions a participant can answer

Work now at any fixed finite stock with at least three individuals. For a
participant $p$ let $Q(p)$ mean the following test on proposed alternatives.

$$
Q(p)(u,v)\quad\Longleftrightarrow\quad
p\,;\,u,v\text{ is permissible}.
$$

We speak of this as a family of questions, with the subject understood. For now
a family means a condition we can apply to proposed arguments. We are not
assuming a set of all the successful arguments.
[Universal Similarity](../../space/space_from_reason_alone.md#6-universal-similarity)
supplies an answer wherever the test holds.

Use the
[structural formulation](../../space/formalized.md#8-formation-and-domain) of
Equal Contribution and Uniqueness, in both directions. We write $[x,y]$ for
grouping, using $[x,x]=x$ for a repeated reference. Reversal and exchange
preserve the participant.

$$
[[x,y],[u,v]]=[[x,u],[y,v]].
$$

We use induction on finished constructions and the
[matching test](the_greatest_member_under_selection.md#11-the-structural-test-we-use)
without numerical contributions. In particular there are as many different
participants containing the whole stock as any finite argument requests. Start
by grouping all the individuals. Repeatedly pair with one fixed individual.
Marking a different individual in the matching test proves strict descent at
every step, and no individual is lost.

**Proposition 1.** If every question permissible at $p$ is permissible at $q$,
then $p=q$.

_Proof._ Suppose $p\ne q$. Take a participant $t$ containing the whole stock and
different from both. Use $q,t$ as alternatives. We can take different individual
representatives of $p,q$. Otherwise both would be the same single individual,
since every description using only one individual reduces to it. Take a third
individual from $t$. Thus $p$ can answer, whereas $q$ cannot answer with itself
as an alternative. $\square$

Consequently $p$ is the unique participant that never occurs as an alternative
in $Q(p)$. We can recover the subject even if we had erased its name from every
question.

### 1.2 Grouping whole families

There is now an operation on these families determined by Collection. For two
different families put

$$
Q(p)\star Q(q)=Q((p,q)).
$$

This is unambiguous by Proposition 1. It uses a legal pairing and gives another
family of exactly the same kind. One can therefore repeat the operation.
Renaming the individuals consistently preserves the construction. There is no
table assigning families to Entities.

What is this operation doing? Take $p=C$ and $q=D$. The question about $D,L$ is
available at $C$ and unavailable at $D$. It is available at $(C,D)$. Conversely,
for a fresh participant $t$ containing the whole stock, both $C,D$ can answer
about $(C,D),t$. Their Collection cannot. The grouping has lost a question
available to both members and gained one unavailable to one member.

In fact $Q((p,q))$ can never be the intersection or the union of $Q(p),Q(q)$ for
distinct $p,q$. The Collection differs from each member by strict matching on an
individual whose occurrences differ between $p,q$. Either equality would give an
inclusion between the families of two distinct participants, contrary to
Proposition 1.

## 2. The questions they can all answer

For a supplied condition $S$ on participants, write $K(S)(u,v)$ when every $p$
satisfying $S$ can answer about $u,v$. If there is no such $p$, every
requirement passes. Here we consider only distinct alternatives.

First restrict respondents to participants containing all the individuals. Two
distinct alternatives have different individual representatives, as in §1.1, and
the subject can supply a third. Thus for such respondents

$$
Q(p)(u,v)\quad\Longleftrightarrow\quad p\ne u\ \land\ p\ne v.
$$

Use any individual $A$ as one alternative. For a candidate $x$ of full support,
we have the exact recovery test

$$
S(x)\quad\Longleftrightarrow\quad \neg K(S)(x,A).
$$

Indeed $x$ itself is the only possible failing respondent. We use ordinary
classical logic for conditions on supplied participants. In particular for any
two such families

$$
S\subseteq T\quad\Longleftrightarrow\quad K(T)\subseteq K(S).
$$

Here inclusion means implication on every input. The forward direction restricts
a universal assertion. For the converse use the recovery test.

The same reversal works for **all** respondents if we restrict the families to
omit one fixed participant $t$ of full support and use $t$ in place of $A$. For
$x\ne t$, every $p$ different from $x,t$ can answer about $x,t$, using different
representatives for $p,x$ and a third from $t$.

If $S$ contains two distinct participants, $K(S)$ cannot equal $Q(r)$ for any
participant $r$. Otherwise $Q(r)$ would be included in both of their families,
violating Proposition 1. We can compare families precisely by their common
questions, but we will need a different way to carry this comparison into
another question.

## 3. What if we use the answers too?

Choose distinct participants $L,H$. Consider every participant we can form with
those two alone, including $L,H$. Call this the line between them for this
proof. Use the order obtained by matching occurrences of $H$ in descriptions on
the two references, after padding to a common depth. Matched descriptions give
the same participant by the
[permutation of final occurrences](repeating_collections_without_arithmetic.md#21-a-fact-about-brackets).
A strict comparison survives substitution of the actual references. Choose an
individual whose occurrences distinguish $L,H$ and use the strict matching test
on that individual, reversing the test if needed. Every unmatched change of $L$
to $H$ is strict in the same direction. Thus the order is well defined and a
pairing lies between its two members.

**Theorem 1.** Fix two alternatives for which every subject in an interval of
this line can answer. If two subjects there give the same answer, every subject
between them gives that answer.

_Proof._ Suppose $P<T<Q$ with the endpoints in agreement and $T$ giving a
different answer. Pad the three descriptions on $L,H$ to a common layer. Put all
occurrences of $H$ first in each. Change the differing occurrences of $L$ in $P$
to $H$ one at a time until we have $Q$. This finite ordered row includes $T$.

Pick a strict preference that distinguishes $T$ from the endpoints. There is
always one. If the endpoints tie, take the preference at $T$. Otherwise take the
preference at the endpoints. Divide the row by whether that strict preference
holds.

**Both sides of this division are preserved by grouping two subjects on the same
side.** For the yes side this is
[Agreement](../../space/space_from_reason_alone.md#29-agreement). On the no side
both answers are ties or preferences for the other alternative. Agreement again
keeps the result on that side. The grouping stays in the interval, so the
question is legal at it.

Take a shortest stretch of the row whose ends are on the same side with an entry
of the other side between. Every interior entry is on that other side, since an
intervening entry on the ends' side would give a shorter example. Call the ends
$a,d$. Let $b$ be the next entry after $a$ and $c$ the entry just before $d$,
allowing $b=c$. Then

$$
[a,d]=[b,c].
$$

Indeed, to pass from $a$ to $b$ one final reference changes from $L$ to $H$. To
pass from $d$ to $c$ one changes from $H$ to $L$. Exchanging these two
occurrences in the full tree proves the identity. But grouping the ends must
give one side, and grouping the inner entries must give the other. If $b=c$,
simply retain that participant. This contradiction proves the theorem. $\square$

For instance four consecutive entries cannot favor the desk, lamp, lamp and desk
respectively. Even if their common middle grouping does not appear in the row,
it is one Collection whose answer would have to satisfy both requirements.

**Corollary.** Across this interval, $m$ questions legal throughout give at most
$2m+1$ different patterns of answers.

_Proof._ On any finite increasing row each answer occupies a single consecutive
stretch if it occurs. Thus each question changes at most twice. A change of the
whole pattern requires at least one such change. If there were more patterns in
the interval, take a finite row witnessing the excess. $\square$

Suppose we wanted one respondent on this line to represent a subset of three
objects. For each object fix its own pair of alternatives and read membership
from the answer, in any way we like. Assume the questions are legal throughout.
There are eight subsets, including the empty and full ones. The three questions
give at most seven answer patterns. **Even these three membership decisions
cannot be made independently** by moving the respondent. This conclusion holds
in every lawful system under the stated conditions.

## 4. Can more intricate questions remove the bound?

We now let a proposed family have one participant $p$ as its representative,
chosen anywhere in the stock's universe of Collections. For each prospective
member separately, design a test with up to $k$ questions. In each question we
may put $p$ in **any** positions in three bracket expressions and use any fixed
participants as well. Each expression may be as deep as desired. Allow a
distinct result for an impermissible question. The choice of each next question
can depend on the preceding outcomes.

The bound $k$ is common to all the membership tests. The tests need not be given
by a common formula or even by a common method for designing them. They inspect
$p$ only through those questions.

**Theorem 2.** At every fixed finite stock with at least three individuals there
are lawful answers for which these tests cannot represent all the subsets of
arbitrarily large finite groups.

_Proof._ Use the
[lawful system of two-color comparisons](one_formula_for_membership.md#2-one-lawful-system-of-answers).
We use only the construction and verification in that section. Each individual
has a fixed color given by a bracket expression on two signs. Substituting into
a description gives the participant's color. Colors are ordered by matching
occurrences of the higher sign. For two distinct alternative colors the
subject's side of their bracket decides its answer, with a tie at the bracket.
Equal alternative colors give a tie.

Consider a comparison of the colors of two expressions $E(p),F(p)$. Pad their
templates to a common layer, treating $p$ as a leaf. Cancel matching copies of
$p$ on opposite sides. If there are none left, the order is fixed. If only one
side retains copies, increasing the color of $p$ increases that side strictly
relative to the other. This follows by matching the unchanged blocks directly
and using the strict change in each remaining copy. Thus on any row in color
order the comparison sign changes at most twice.

Each question needs only two such signs, one comparing the alternatives and one
comparing the subject with their bracket. Hence $m$ specified questions have at
most $4m+1$ joint patterns before checking legality.

Within any one support of $p$ the supports of the three expressions are fixed.
It remains to test whether any two expressions coincide as participants. When
the copies of $p$ cancel completely, identity is constant by matching all
individual occurrences. Otherwise identity can hold for at most one $p$. If it
held for two different inputs, choose an individual distinguishing them. After
cancellation, replacing one input with the other would change the matching on
just one side strictly for this individual. So each question adds at most three
exceptional inputs.

With $b$ possible nonempty supports, the number of different patterns including
legality is therefore at most

$$
b(4m+1)+3m .
$$

These finite counts concern the proof alone. No numerical contribution of an
Entity has been used.

For each of $n$ proposed members unfold its questions into all the possible
continuations. There is a fixed bound $c$ on the number of questions in such a
tree, since there are at most four outcomes at each step and at most $k$ steps.
Thus $m\leq cn$. The number of different membership patterns is bounded by a
fixed linear expression in $n$. But even the subsets with just two members
eventually exceed this bound. Split a group in two equally large parts and
choose one object from each. Doubling the size of each part quadruples the
number of these subsets. $\square$

For example, with three individuals, one question per proposed member and eight
proposed members, the bound is $7(4\cdot 8+1)+3\cdot 8=255$. There are $256$
subsets. This allows the question for each member to put the proposed family in
arbitrarily complicated groupings.

The [earlier result on first-order formulas](one_formula_for_membership.md)
allows arbitrary quantification over participants but requires fixed formulas.
Here even the designs of the tests can vary. The new result leaves open a
growing number of questions or a proof that reasons about an entire family at
once.

### 4.1 If there is no bound on the questions

Suppose we replace the bound by one finite procedure for testing membership. On
each positive input it may ask as many successive questions as necessary. It may
even run forever on a negative input. Which further assumption would rule this
out for ZFC?

**Corollary.** In the lawful system of Theorem 2 there is no interpretation of
ZFC in which both of the following are possible by finite programs on
descriptions.

- List representatives covering all the interpreted sets, allowing repetitions
  and different representatives for the same set.
- Given two listed representatives, eventually confirm membership exactly when
  it holds. The procedure may use grouping, identity, Participation and
  arbitrary Similarity questions at the stock.

_Proof._ All the allowed operations in this system can be performed on finite
descriptions. For each comparison substitute the fixed color descriptions, pad
to a common layer and match occurrences as in §2 of
[Can One Formula Recognize Membership?](one_formula_for_membership.md#2-one-lawful-system-of-answers).
Each individual question therefore costs only a finite calculation, however many
questions the program may go on to ask.

Use each finite writing as an index into the listing. For example order the
blank and binary bracket writings by length of their prefix spellings, breaking
ties by dictionary order. The index of any writing is obtainable by a finite
scan. The listing cannot end, since Empty Set and Pairing give arbitrarily many
distinct sets by iterating the singleton from the empty set. Their difference
follows by stripping common singleton operations until an empty and a nonempty
set remain. We have a name for every set, and a finite program that eventually
confirms exactly the true memberships between names. This contradicts
[Positive Evidence for Membership, Theorem 1](../unworkable/positive_evidence_for_membership.md#1-why-ask-only-for-a-yes).
That theorem uses set axioms only as hypotheses about the proposed
interpretation, discharged in the contradiction. It assumes no external model of
ZFC. $\square$

Even the listing assumption can be dispensed with if the procedure never
confirms membership on invalid descriptions. Run it for longer and longer finite
stretches on all pairs of descriptions of increasing size. List the first input
at each confirmation. Every set appears since it belongs to its singleton. If
the procedure is promised to work only on valid inputs, this last argument needs
a way to exclude spurious confirmations.

This restriction concerns a uniform program for finding positive answers. It
does not exclude proofs by logical reasoning about the entire domain, or settle
what can be done in a different system of Similarity answers.

## 5. Which form of recursion do we have?

We can group the families $Q(p)$ exactly, recovering the participant at every
stage. The common questions $K(S)$ also retain all of $S$ on the domain in §2.
Even for a pair there need not be a participant whose **own** questions are
those common questions.

In [When a Family Answers](when_a_family_answers.md) we use this distinction. We
let a participant carry a way to test membership, and use the common questions
to compare the families it recognizes. The number of steps in a verification can
then depend on its input.
