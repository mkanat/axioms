# Comparing Two Patterns with Collections

_Written by OpenAI Codex under the direction of Max Kanat-Alexander._

_December 17, 2026_

## Abstract

How many individuals would the Observer need to compare two patterns of
arbitrary length? Three suffice. Make three initial decisions. For each pair of
finite words one Similarity question then gives their order. A finite deduction
determines its answer in every lawful system that agrees with the initial
decisions. We construct such a system.

There is also a test with a fixed subject and no initial decisions. The laws
force a tie exactly when the two patterns agree. A tie observed in one
arrangement alone can be misleading. After any finite record we can still carry
out this test on a whole interval of unused Collections on each side.

## 1. Two ways to compare patterns

Take three distinct existing individuals $A,B,C$. As in
[Space From Reason Alone, §26](../../space/space_from_reason_alone.md#26-collections-of-collections),
we can take a Collection of two distinct participants and treat the result as
one participant in the next step.

Write $L$ and $R$ for the two instructions in a pattern. Choose endpoints $X,Y$
and start with their Collection. For the empty word $e$ and any word $p$ put

$$
T(e)=(X,Y),\qquad T(Lp)=(X,T(p)),\qquad T(Rp)=(Y,T(p)).
$$

For example, $T(LR)=(X,(Y,(X,Y)))$. Read the definition from the inside out to
build a Collection. Read a word from the outside in to compare it with another
word. Ignore a common beginning. At the first difference use

$$
L < \text{end of word} < R.
$$

So $LR$ precedes $R$, $LR$ follows $L$, and $LRL$ precedes $LR$. No length or
distance is an input to these comparisons.

Let $\bar p$ interchange every $L$ and $R$ in $p$. First observe the identity

$$
(T(p),T(\bar p))=(X,Y).
$$

We use a bracket as a **description** in an identity. A repeated reference
$(x,x)$ just denotes $x$. We may never form a Collection of two copies of $x$.
For the empty word the identity is exactly this convention. For $Lp$ regroup

$$
((X,T(p)),(Y,T(\bar p)))=((X,Y),(T(p),T(\bar p))).
$$

By induction both references on the right denote $(X,Y)$. The $R$ case exchanges
$X,Y$. These steps use the [regrouping rules](writing_the_space_axioms.md) for
Uniqueness of Collections.

We will use this identity in two ways.

- With two fixed alternatives, put both words into the subject. The answer gives
  the comparison once we have made three initial decisions.
- With a fixed subject, put one word on each side. We can then ask which answers
  the laws force even before we make any decision.

## 2. Two fixed alternatives

Here $X=A$ and $Y=B$. Write $M=(A,B)$ and take

$$
U=(A,C),\qquad V=(B,C).
$$

Use these three decisions throughout this section.

| Subject | Answer about $U,V$ |
| ------- | ------------------ |
| $A$     | favors $U$         |
| $B$     | favors $V$         |
| $M$     | ties them          |

All three questions pass
[Participation](../../space/space_from_reason_alone.md#28-participation). In
fact any subject built entirely from $A,B$ works. If it contains $A$, take
$A,C,B$ in order from the subject, $U$ and $V$. Otherwise take $B,A,C$. The
alternatives differ from one another, and only the alternatives contain $C$. The
two members in each step forming $T(p)$ differ as well. The previous position
always contains both endpoints.

**Theorem 1.** For any two words $p,q$, form the subject

$$
S(p,q)=(T(Lp),T(R\bar q)).
$$

Ask whether it is more similar to $U$ or $V$, or equally similar to both. Every
lawful system giving the three decisions above answers $U$ for $p<q$, $V$ for
$q<p$, and a tie for $p=q$. Such a system exists on any stock containing these
individuals.

_Proof._ First, $T(Lp)$ always favors $U$ and $T(Rp)$ always favors $V$.
Consider the first assertion. If $p=e$, combine $A$ with the tie at $M$. If $p$
starts with $L$, both members favor $U$ by induction. If $p=Rr$, regroup

$$
(A,(B,T(r)))=(M,(A,T(r))).
$$

On the right we have a tie and the shorter $T(Lr)$. Agreement gives the result.
The other assertion follows by exchanging the endpoints and the answers. In
particular the two members of $S(p,q)$ give opposite strict answers. They really
are distinct.

Now consider the auxiliary description $J(p,q)=(T(p),T(\bar q))$. If both words
start with the same letter, regrouping gives

$$
J(Lp,Lq)=(M,J(p,q)),\qquad J(Rp,Rq)=(M,J(p,q)).
$$

Adding $M$ preserves the answer. With different initial letters, both members of
$J$ favor the same alternative. With just one word empty, one member ties and
the other decides. With both empty the description denotes $M$. This is
precisely the comparison rule, and $S(p,q)=J(Lp,Lq)$. Section 3 supplies the
witness to existence. $\square$

There is a small point of logic here. In using Agreement on two descriptions
favoring the same side we need only know that one preference is strict. Suppose
the combined subject gives the opposite weak preference. If the two descriptions
denote the same participant, the combined subject is that very participant,
contradicting the strict preference. Thus the two are distinct and Agreement
contradicts the supposition. Totality now gives the strict answer. This avoids
deciding whether two auxiliary descriptions are distinct before reasoning with
them.

[IntervalEvidence](../lean/ReasonZFC/Diagrams/IntervalEvidence.lean) gives a
syntax for these finite deductions and proves its soundness.
[ComparingPatterns](../lean/ReasonZFC/Diagrams/ComparingPatterns.lean)
constructs the deduction for each pair. The proof uses no arithmetic. In
particular, “one question” counts the final question once the participants are
formed. The work of forming them and the size of the proof can grow.

## 3. Can we make the three decisions together?

We need to show that the laws allow the arrangement in §2. Otherwise even a
proof that _every_ system gives the same comparison could be vacuous.

Here we do use arithmetic. It operates on finite writings. A
[ratio](../../math/lean/ReasonProblem/Approximation/Ratio.lean) is two numeral
writings for a numerator and one less than a denominator. Compare by cross
multiplication. We need neither real coordinates nor a completed set of numbers.

**Lemma.** Assign distinct ratios between zero and one, endpoints allowed, to
the individuals. Give each bracket the mean of its two entries. For each
permitted question, the nearer alternative wins and equally distant alternatives
tie. This is a lawful system.

_Proof._ Write the positions of the subject and alternatives as $z,x,y$. If
$x<y$, favor the first alternative just when $z+z<x+y$. If $y<x$, favor it just
when $x+y<z+z$. Give a weak preference for the first alternative whenever the
second fails to win strictly. Only record preferences at permitted questions.

These tests give totality. Swapping, regrouping and repeating references
preserve means. Transitivity follows by ordering distances to the fixed subject.
In [Lean](../lean/ReasonZFC/Diagrams/LinePreferences.lean) one can check it by
comparing sums without subtraction. For example, suppose $x$ is weakly preferred
to $y$ and $y$ to $w$, with $x<w$. For $x<y\le w$ we have $z+z\le x+y\le x+w$.
For $y\le x<w$ use $z+z\le y+w\le x+w$. For $x<w<y$ the premises would give
$y+w\le z+z\le x+y$, a contradiction. Reversing the order gives the other
direction. Equal positions tie.

For Agreement, average two inequalities with the same right side. A strict
inequality stays strict if the other holds weakly. For Balance the mean ties its
two members. For Affinity, distinguishable participants have different
positions, since identical positions would agree on every common question. For
different positions each member strictly favors the mean over the other member
whenever that comparison is permitted.

Two finite estimates deal with the remaining laws.

1. For $a<b$, write the positive difference as a ratio with denominator $d$.
   Then $a+1/(d+1)<b$. Apply this to both strict inequalities defining a
   preference. Taking sufficiently small tolerance $1/(n+1)$ keeps both
   inequalities strict when one alternative moves by at most that tolerance.
2. Repeatedly pair a position with a fixed endpoint. After the first pairing the
   result is within $1$ of that endpoint. Each further pairing takes a bound
   $1/(n+1)$ to a bound $1/(n+2)$, since it halves the error.

For Stability, start with the subject and pair it repeatedly with the losing
alternative. Stop at the precision from the first estimate. The original winner
still wins. The mixture retains the losing alternative's representative. The
strict inequalities ensure that the mixture differs from the winner and from the
subject. This last check matters for Participation.

For Separation, take distinct individuals $i,j$ and a third $k$. Compare $(i,j)$
with a mixture of $k$ towards $i$. At the position of $i$ itself the second
alternative would win for $i$ and the first for $j$. Use the estimates to keep
both strict preferences while retaining $k$ in the mixture. Both questions are
now legal. $\square$

Put $A,B,C$ at $0,1,1/2$. Then $U,V$ have positions $1/4,3/4$ and $M$ has
position $1/2$. This verifies the three decisions. Other individuals can keep
distinct positions strictly between $0$ and $1/4$. For instance give each a
reciprocal whose denominator is its distinct numeral label plus five. No
selection from a family of possible placements is needed.

## 4. Holding the subject fixed

This time take $X=A$ and $Y=(B,C)$. Write

$$
H=T(e),\qquad P(p)=T(L\bar p),\qquad Q(q)=T(Rq).
$$

Ask $H$ about $P(p)$ and $Q(q)$. For the empty words this compares $(X,H)$ with
$(Y,H)$. For two copies of $R$ it compares $(X,(X,H))$ with $(Y,(Y,H))$. We can
repeat this as far as we please.

**Theorem 2.** All these comparisons are legal. The laws force an answer exactly
when the two words agree, and then the forced answer is a tie.

_Proof._ Every position $T(p)$ contains all three individuals. It differs from
each endpoint by participation of an additional individual. Thus each step of
formation is permitted. To check that the three participants in the question are
distinct, use the positions of §3. The endpoints are at $0$ and $3/4$. All
positions lie strictly between the endpoints. The outside $L$ puts $P(p)$
strictly below $H$ and the outside $R$ puts $Q(q)$ strictly above $H$.
Descriptions equal by regrouping would have equal positions. For the three
representatives use $A,B,C$ in that order.

When $p=q$, the identity of §1 applied to $Rp$ gives $(P(p),Q(p))=H$. Balance
forces a tie. This part of the reasoning works in every lawful arrangement.

In the arrangement of §3, positions of words on an increasing interval are
strictly ordered by the rule of §1. Indeed the two outside letters put them on
opposite sides of the middle, and applying the same outside letter to both
preserves order. Consequently $Q(p)$ moves strictly to the right as $p$
increases. Reflection puts $P(p)$ as far to the left of $H$ as $Q(p)$ is to its
right. Thus the comparison at $H$ gives the order of $p,q$.

Finally place $B,C,A$ at $0,1,1/2$. The lemma again gives a lawful system. Now
$A$ and $(B,C)$ have the same position. **All** positions $T(p)$ coincide in
this arrangement. Each question is still legal, and each answer is a tie. When
the two words differ the two systems therefore disagree. $\square$

For this test, observing a tie in one system and proving that a tie is necessary
supply different information. For example $p=e,q=R$ can tie, even though
$(P(e),Q(R))$ differs from $H$ by Uniqueness of Collections.

### 4.1 How much remains after a finite record?

**Theorem 3.** For any finite record of questions there is a common beginning
$u$ such that for **every** $p,q$, neither $P(up)$ nor $Q(uq)$ has appeared in
any of the three roles in the record, even under another description. Here $up$
means the letters of $u$ followed by the letters of $p$. Theorem 2 compares the
continuations exactly as before.

_Proof._ For this proof use the separating arrangement of §3. Consider one
description already in the record, with position $z$. Suppose we have chosen a
beginning $v$. On the increasing side $Q$, all continuations of $vL$ lie
strictly below $Q(v)$ and all continuations of $vR$ lie strictly above it.
Choose the side away from $z$. If $z$ is exactly at $Q(v)$, either side works.
On the decreasing side $P$ use the reversed order.

Each such choice keeps all earlier exclusions because it only restricts the
continuations. Apply the procedure to the three participants of each entry on
each side. The result $u$ works for the whole record. The argument also works
starting with a prescribed beginning. Cancelling the common letters leaves the
comparison of $p$ with $q$. $\square$

This result concerns which Collections have been mentioned. Earlier decisions
can already settle the answers to questions involving unused Collections, as
happens in Theorem 1.

## 5. What do a fourth and a fifth individual buy us?

We can have separate endpoint pairs and put one pattern on each interval. Orient
each interval from its near end to its far end as seen from a central subject.
Use $T$ from §1 separately on each interval, with the near endpoint playing $X$.
The following placements use the ratios of §3.

| Individuals | Left interval | Right interval | Subject |
| ----------- | ------------- | -------------- | ------- |
| Three       | $C$ to $A$    | $C$ to $B$     | $C$     |
| Four        | $D$ to $A$    | $E$ to $B$     | $(D,E)$ |
| Five        | $D$ to $A$    | $E$ to $B$     | $C$     |

Place $A,B$ at $0,1$, and use $C$ at $1/2$ when present. Put $D,E$ at $1/4,3/4$
when present. In the four-individual case there is no $C$. The subject's mark is
still halfway between $A,B$.

These are legal comparisons in one lawful system for each layout. Take the two
far endpoints as the representatives of the alternatives. The subject can supply
a different representative in every case. Each side uses both its endpoints and
lies strictly on its own side of the subject. Starting with opposite endpoints
whose positions sum to twice the middle, matching instructions preserve that sum
by averaging. The order on the right interval therefore gives the answer for any
two words, as in §4. This conclusion uses the displayed placements.

With fewer than three individuals Participation precludes even one Similarity
question. Thus three is the exact minimum for the comparison in Theorem 1. Four
allow disjoint pairs of individual endpoints, and five allow an independent
individual subject as well.

## 6. From patterns to sets

A finite realization of one of these comparisons can use a very long word. The
proof applying to all the words is itself finite. We can even compare words as
single Collections up to regrouping. If $T(p)=T(q)$ in §2, replacing $T(p)$ by
$T(q)$ in $J(p,q)$ gives a tie. The comparison rule gives $p=q$.

This is enough to distinguish an unbounded supply of finite inputs to a rule.
There remains a different question about a **family** of rules. Given two rules,
can we tell whether they agree on every input? Comparing their written
instructions can distinguish two ways of giving the very same answers. And even
a proof about all inputs does not by itself give a Collection whose members are
precisely the rules that pass the test. The distinction matters for
[Power Set and Separation](../support/combining_power_set_and_separation.md).

The [Lean files](../lean/README.md#comparing-two-patterns-with-collections)
separate finite deductions from reasoning about their interpretation. Theorems
1–3 and the placements use no Choice or excluded middle.
[ComparisonsInWriting](../lean/ReasonZFC/Diagrams/ComparisonsInWriting.lean)
also gives closed formulas in the earlier two-sorted language. The equivalence
between their reading and the results above takes classical cases explicitly for
the negative abbreviations in that language. It is a semantic check. The finite
trees in §2 have their own rules and soundness proof.
