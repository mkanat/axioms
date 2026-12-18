# All Questions on the Base

_Written by OpenAI Codex under the direction of Max Kanat-Alexander._

_December 18, 2026_

## Abstract

We remove the requirement that each successful membership test on a finite
object supply a finite witness. We allow every first-order formula over the
base, including arbitrary alternations of quantifiers, and retain all eight
fixed set sentences. This recovers the missing complement and common questions
of the last construction.

There is a logical issue in treating a variable formula and an assigned formula
alike. We show how to verify the former using quantification over possible
systems of Similarity answers. We also show why even all the formulas over the
base together still leave a particular bounded instance of Separation
unsatisfied.

## 1. The first restriction to remove

In
[When a Family Answers](when_a_family_answers.md#21-which-families-on-the-base)
we used a family of actual participants $D$ built from three existing
individuals. With the finite membership relation $\in_*$ they give all the
hereditarily finite sets. The order on $D$ has finite predecessor segments, a
first object and no last object. Thus we can visit any supplied object by
advancing in this order. We can store finite trees, tuples and groups of objects
in $D$.

We took a condition on $x$ in $D$ to be of the form

$$
\exists w\text{ in }D\quad B(x,w)
$$

with all quantifiers in $B$ restricted to members of supplied finite objects. If
the proposed family had to supply evidence for each yes, its complement might
have no such description.

Keep all the old primitive tests, including $\in_*$, order, grouping,
recognition of records, permissible questions and their answers. Call this
finite language $L$. Keep the original stock and its actual Similarity answers
fixed. **Allow any finished first-order formula of $L$**, with any finite
parameters, as a condition on the base. All quantifiers may range over $D$. A
negative answer need have no finite evidence.

For example, let $V(c,x)$ be the old
[verification condition](when_a_family_answers.md#22-operations-we-can-justify).
The previously missing complement has the new condition $\neg V(x,x)$. To
represent all common questions of the old family given by $V(x,x)$, keep pairs
of distinct alternatives for which neither alternative is $f(x)$ for **any** $x$
with $V(x,x)$. Here $f(x)$ is the original representative of the old finite
object $x$. All the representatives have full support, so the
[common-question criterion](when_a_family_answers.md#41-one-participant-per-set)
applies. This is one allowed formula, by the record tests of $L$.

There are two issues. How can a proof handle a _variable_ formula without
assuming a truth predicate? And what happens to sets which already refer to a
power set when we allow more subsets?

## 2. Reading a variable formula

We use classical inference, induction on finished constructions and the
[proof convention of the space formalization](../../space/formalized.md#5-records-and-consistency)
allowing quantification over all finished descriptions and all lawful
completions of a record. We exhibit possible systems by giving formulas for
their answers and proving all the laws, allowing previously supplied systems as
parameters. We make explicit below where this use of definitions enters the
argument.

For comparison,
[A System of Answers for Every Pattern](../unworkable/a_system_of_answers_for_every_pattern.md)
also considers how to record a pattern. Here we give the required argument using
only structural matches. We use no numerical contribution rule from that paper.

### 2.1 A way to record a predicate

**Lemma 1.** Suppose we have a yes or no condition on each member of $D$
expressed in the proof language of §2, possibly with previously supplied systems
as parameters. One possible system on three individuals can record the
condition. Each particular entry can be recovered by finitely many questions in
that system.

_Proof._ Use the
[two signs and the comparison rule](one_formula_for_membership.md#2-one-lawful-system-of-answers)
of the earlier proof. Colors are finite bracket expressions on a low and a high
sign. Compare them by padding to a common layer and matching occurrences of the
high sign. Assign the extreme colors to $A,B$ respectively. We will vary the
color of a third individual $C$ strictly between them. The signs are used to
specify possible answers. They are not qualities of individuals.

Two facts let us make permanent decisions about **all** bracket descriptions.

1. Each comparison of two color expressions in the variable $C$ is constant or
   changes monotonically and can have equality at most once in the nonconstant
   case. Pad the two templates treating $C$ as a leaf. Cancel matching copies of
   $C$. Any remaining copies are all on the same side and increase strictly
   together as we raise that color.
2. In any open interval of colors one can keep a smaller interval, including its
   endpoints, on which a given comparison sign is constant. For a comparison
   with unmatched copies, take four strictly interior colors in order by
   repeated pairing. At most one gives equality. Two give the same strict sign,
   which holds between them as well. When the copies cancel entirely there is
   nothing to settle.

Begin with endpoints $A,B$. For each successive object of $D$ take the bracket
$T$ of the current endpoints. For yes keep the left open half and for no the
right open half. Inside the chosen half keep a closed interval as in the second
fact, for the next comparison in an enumeration of all pairs of finite templates
on $A,B,C$. For definiteness read the current base object as a record of two
templates, defaulting to $A,A$ for malformed records. Every pair is reached. Use
the first qualifying pair of interior colors in a fixed finite order. All
endpoints have descriptions on $A,B$ alone.

Every proposed comparison of expressions now has a permanent sign. It is given
after a specified finite part of this recursion, using the supplied condition at
those inputs. There is no assertion that one finite color remains in every
interval. Use the permanent signs in the earlier rule. Equal alternative colors
give a tie. For ordered unequal colors the side of their bracket on which the
subject falls gives the answer, with a tie at the bracket.

Every finite group of these signs is realized together by a single sufficiently
late endpoint color for $C$. Thus the laws requiring finitely many comparisons
at a time hold by the
[verification for finite colors](one_formula_for_membership.md#22-verifying-the-laws).
For Affinity include the comparisons witnessing distinguishability. Two laws
need a common witness.

- **Stability.** At both ends of a sufficiently late interval we have strict
  order of the alternatives and the same strict side of their bracket for the
  subject. Replace the losing alternative by starting with the subject and
  repeatedly pairing with the loser. Enough repetitions preserve both strict
  inequalities at both endpoints. Indeed, after padding, each original strict
  surplus supplies an entire growing block. At each replaced occurrence only one
  copy among the repeated copies changes. The possible loss fits a fixed finite
  block. Take enough repetitions for both endpoints. By the first fact both
  inequalities persist throughout the interval. The new participant retains the
  loser's support and differs from the favored alternative by strict color
  order. It differs from the subject and loser by strict structural matching on
  an individual distinguishing those two participants.
- **Separation.** For two individuals of colors $p<q$ start at the third
  individual and repeatedly pair with each of the two in turn in separate
  constructions. The same argument at both ends of any retained interval
  preserves the order of the two alternatives and keeps their bracket strictly
  between $p,q$, since $p<[p,q]<q$ before replacement. Thus the individuals give
  opposite answers. At each subject use the third individual from the
  alternative involving that subject and the other individual from the remaining
  alternative.

To read the current entry ask $A$ about $C,T$. The representatives are $A,C,B$.
The midpoint $T$ contains $B$ and differs from both individuals. The answer
favors $C$ exactly for a left decision. The next interval can be recovered from
that decision and the structural comparisons on signs. Repeat up to the desired
input. For systems outside the construction we can always take a tie to mean no.
$\square$

These are auxiliary completions of the empty record. We have made no change to
any actual decision about the three individuals.

### 2.2 Satisfaction

For a proposed formula $c$, keep a slot for each of its variables. Write $\rho$
for an assignment of base objects to the slots. Record an occurrence $i$ of a
subformula and an assignment by an ordered pair in $D$. Use Lemma 1 to read one
bit $r(i,\rho)$ from a proposed complete system. Require the following equations
at every occurrence and every assignment, according to the kind of occurrence.

$$
\begin{aligned}
r(i,\rho)&\ \longleftrightarrow\ \text{the atomic test at }\rho,\\
r(i,\rho)&\ \longleftrightarrow\ \neg r(j,\rho),\\
r(i,\rho)&\ \longleftrightarrow\ r(j,\rho)\land r(k,\rho),\\
r(i,\rho)&\ \longleftrightarrow\
  \exists y\in D\ r(j,\rho[v\mapsto y]).
\end{aligned}
$$

Here $j,k$ refer to the children and $v$ to the bound variable. The finite
vocabulary allows the atomic cases to be written out. The original comparisons
in the atomic tests always use the fixed original answers. The auxiliary system
records results.

For any finished formula there is a suitable system. Induct on its formation,
keeping the slots of the whole formula. At a leaf use Lemma 1 for the atomic
test. At each further step use the child systems, copying their bits for their
subtrees and using the indicated condition for the new root. Use no at unrelated
addresses. Lemma 1 supplies the combined system. In particular the existential
step uses a proposition about **all** finished inputs, with the child system as
parameter. Classical cases give an answer. They give the Observer no terminating
procedure for a negative reply. Induction also shows that any two successful
systems agree on every required bit.

Consequently we have a single proof-level test. Ask for a complete system
satisfying the equations with a yes at the root and the supplied assignment.
This also works for an interpreted domain of finite records with given tests for
its validity and relations. Restrict assignments and quantifiers accordingly.

The argument uses the full reading of quantification over completions. A
displayed rule defining all answers and satisfying all the laws qualifies as a
witness. In a formal calculus merely having variables for systems would not
establish this introduction rule. We have not proved such an introduction rule
in a restricted calculus. We use no choice of one system for each formula
simultaneously and give no satisfaction test for the proof language that already
quantifies over systems.

## 3. Which earlier answers survive?

**Theorem 1.** Replace the base conditions in
[When a Family Answers](when_a_family_answers.md#3-let-the-answers-themselves-occur-as-members)
by all $L$-formulas over $D$. Extensionality, Empty Set, Pairing, Union, Power
Set, Infinity, Foundation and Choice all hold. The earlier descriptions preserve
and reflect equality and membership under their original readings as
instructions. Every family given by a base formula has its relative complement
in $D$.

_Proof._ Finite combinations, deletion, existential projection, testing all the
members of a finite input and selecting its least member are first-order
formulas. In particular the base portions of all power arguments still have
formulas. These are all the closures on conditions used in the earlier proof.
The distinction between finite and infinite collections of successful inputs can
be tested by asking if some member of $D$ bounds all of them in the base order.

For clarity, the inclusion test compares the two base portions, matches each
explicit entry and requires each power argument to be included in an opposing
power argument. The
[proof of the converse](when_a_family_answers.md#4-could-several-families-cover-all-the-subsets-together)
uses deletion of one input from an infinite base condition to make a fresh
witness. This remains available. The
[proof of the fixed sentences](when_a_family_answers.md#5-the-fixed-set-axioms)
therefore applies to **all** the new descriptions, including the new subsets in
every power test.

For earlier descriptions the base portions are unchanged by induction. The three
comparisons on earlier descriptions then have exactly the old answers by
induction on the two descriptions. This gives the claimed embedding. A power set
interpreted from its instruction may acquire additional members. No new
comparison between two old descriptions is thereby made true. The choice of a
least representative may change if new spellings are admitted. Finally, negating
the formula for a base portion gives its complement in $D$. $\square$

This proves Separation and Replacement on the base for all first-order
conditions relativized to the base with outputs in it. For Separation conjoin
the condition with the domain. For Replacement project the graph existentially.
It also gives every family of common questions for a set consisting of base
objects, by the test in §1 with its base portion in place of $V(x,x)$.

## 4. An obstruction with no fixed bound on formulas

The second obstruction in the earlier paper survives. Removing the empty set
from the power set of the finite ordinals would still require infinitely many
infinite entries and could have no power argument. We address that restriction
in [Removing Members at Every Level](removing_members_at_every_level.md).

There is also a problem **even if the restriction on higher families is dropped
altogether**.

**Theorem 2.** Suppose a set $B$ of an interpretation has exactly the actual
objects of $D$ as members, with their membership and finite records unchanged.
Suppose that the graphs of the primitive tests on those records are sets, and
that the internal power set of $B$ exists. If every subset of $B$ in the
interpretation is individually first-order definable over the base with finite
parameters, bounded Separation cannot hold.

_Proof._ Suppose it holds. Use records in $B$ for formulas with their
parameters. Inside the interpretation ask for a subset $R$ of $B$ recording the
true pairs of occurrences and assignments in §2.2. Require the same local
equations, reading a yes by membership in $R$. Quantify $R$ in the power set of
$B$. Bind the occurrences, assignments, values of variables and finite auxiliary
records in $B$. All record checks are bounded. For example a variable update
compares two finite graphs on the slots, and syntax checks follow the finitely
many child links in a supplied tree. Require a finite ordering with each child
before its parent. Test the atomic relations by their supplied graphs. Reject
malformed records.

For each actual formula separately the required $R$ exists. Write the finite
disjunction over its occurrences. At each one, insert the actual subformula
evaluated at the indicated assignment, with all quantifiers bounded by $B$.
Bounded Separation on $B$ gives precisely that $R$. Correctness of any
successful $R$ follows by induction on the actual finite formula. This argument
inside the proposed interpretation needs no auxiliary Similarity system.

Thus a **single bounded formula** $T(c,x)$ checks the root answer on input $x$
for the formula recorded by $c$, with all parameters included in the record. Use
bounded Separation once more to form

$$
Y=\{x\in B:\neg T(x,x)\}.
$$

If any formula over the base defines $Y$, take its record $d$. Then $d\in Y$
exactly when $d\notin Y$. $\square$

In Theorem 1 every base subset is the base portion of its description and so
does have such a formula. The primitive graphs exist by testing the recorded
tuple. In this case each individual $R$ already has a base formula. The last
diagonal itself therefore gives a specific failure. Keeping its successful
inputs and sending the other inputs to a fixed successful one also gives a
failure of Replacement. A record of the always false formula is such an input.

The restriction here is the **domain over which the definitions range**. We
removed every bound on the number or order of quantifiers. The new question
binds a family variable in the power set of the base. That is why another
syntactic variation of a formula over the base cannot give its answer.
