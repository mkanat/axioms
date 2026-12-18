# Answers That Survive Finite Changes

_Written by OpenAI Codex under the direction of Max Kanat-Alexander._

_December 18, 2026_

## Abstract

A group of records can keep the same answer to a question after any finite
change of its members. We use this fact to give a single family that witnesses a
failure of bounded Separation in our interpretation without any choice function.
Only one bounded existential quantifier over this family is needed beyond the
questions on the original finite objects.

We then drop the restriction to formulas over the original base, first allowing
questions about the whole preceding domain, and then allowing any well-founded
system of definitions on the records. We identify the information that a
successful interpretation would have to keep out of its own membership tests.

## 1. Repeating an entry

Suppose we want to record that the chair belongs to a group. One possibility is
just to include the record of the chair. Then deleting that one entry loses the
answer.

Instead, for each available finite object $w$ include the ordered pair of the
chair's record with $w$. Ask whether the entries for the chair escape every
finite group of second coordinates. Now any finite group of additions and
deletions leaves the answer unchanged.

Each pair has different members or a different arrangement of members as an
**ordered-pair record**. We use no copies of an Entity within a Collection. The
chair example uses only a record for the chair. It does not assign a new
property to that Entity.

Write $B$ for the set of the actual hereditarily finite objects from
[Membership Before Writings](membership_before_writings.md). The objects have
the membership constructed there. The family $B$ itself is available by the
always true test in
[the enlarged construction](choosing_without_ranking_representatives.md#11-the-construction-we-keep).
For a subset $x$ of $B$ and $z\in B$ put

$$
R(x,z)\quad\longleftrightarrow\quad
\forall u\in B\ \exists w\in B\
   (w\notin u\land\langle z,w\rangle\in x).
$$

The pair lookup is bounded. Look for the appropriate pair record in $x$ and
check its two entries by bounded membership as in
[the earlier proof](what_a_choice_on_pairs_reveals.md#2-an-obstruction-with-no-assumed-order).

**Lemma 1.** Any finite change to $x$ leaves all answers $R(x,z)$ unchanged.
Every first-order condition $P$ of the
[base language](all_questions_on_the_base.md#1-the-first-restriction-to-remove)
holds on exactly the $z$ recovered by $R$ from some represented $x\subseteq B$.
If some $z$ qualifies we can take $x$ on the first level above the base.

_Proof._ If a finite group of second coordinates suffices to cover the entries
of $z$, adjoin the finitely many affected coordinates. This supplies a new
finite bound. Reversing the change gives the converse.

For the second assertion use the base formula specifying precisely the pairs
$\langle z,w\rangle$ with $P(z)$ true and $w$ arbitrary in $B$. For each
successful $z$ no finite group covers the second coordinates. For an
unsuccessful $z$ there are no entries at all. In the nonempty case the family of
pairs is infinite. $\square$

## 2. A family available without any choice rule

In the level construction, a family on $L_1$ is admitted if its defining
question is first-order over the completed levels and invariant under every
exchange within parts of a specified finite partition of $B$. By Lemma 1, any
base formula using the extra predicate $R(x,z)$ on $z$ passes the exchange check
with **one part**, the entire base. All quantifiers in that formula may range
over $B$. No order on the representatives of subsets is used.

Take a formula record $c$ with one input and all parameters included. The
[truth equations](all_questions_on_the_base.md#22-satisfaction) for its finite
tree of subformulas require a yes or no answer at each occurrence and each
assignment. At atomic occurrences use the given base tests. Negation reverses a
child's answer. Conjunction requires both child answers. An existential
occurrence requires a successful assignment of the quantified variable to the
child. These checks are one fixed first-order condition on the records once the
answer predicate is supplied.

Choose distinct tags $b,d$ in the base. Let $T$ consist of the $x$ on $L_1$
meeting the following conditions.

1. There is exactly one $c$ with $R(x,\langle b,c\rangle)$. It records a valid
   base formula with its parameters.
2. For the formula at $c$ take the answer at occurrence $i$ and assignment
   $\rho$ to be $R(x,\langle d,\langle i,\rho\rangle\rangle)$. Check every truth
   equation.
3. Require a negative answer at the root when the input is $c$ itself.

Thus $T$ is a set in the construction. In particular it does not depend on
adopting the optional maximal family of tests.

**Theorem 1.** The following instance of bounded Separation on $B$ fails.

$$
Z=\{c\in B:\exists x\in T\ R(x,\langle b,c\rangle)\}.
$$

_Proof._ For a successful $x$, induction through the actual finite formula shows
that all its indicated answers are correct. Consequently the input $c$ of the
displayed condition records a formula false at $c$.

Conversely fix any such formula. The intended answers for this one formula are
given by a base formula. Take a finite disjunction over its occurrences and use
the actual subformula at each occurrence, evaluated at the indicated assignment.
Include the one entry with tag $b$ recording $c$. Lemma 1 applied to this
nonempty condition gives an $x$ at the required level. It belongs to $T$ and
witnesses the displayed condition.

If $Z$ existed it would be a subset of the base. Every such subset in this
interpretation has a first-order base definition. For a finite set use its
finite membership. For any other use its defining test on the first level. No
higher object can have just base members. Let $e$ be a record of a definition of
$Z$. We have just proved

$$
e\in Z\quad\longleftrightarrow\quad e\notin Z.
$$

This proves the claim. $\square$

Replacement fails as well. Take a record of a formula always false. Return each
$c$ satisfying the displayed condition unchanged and return that fixed record on
all other inputs. This is a total single-valued bounded condition on $B$, by
classical cases. Its range would be $Z$.

The formula for $Z$ calls for no choice, ordering, truth test, or power set as a
parameter. The family $T$ already carries what it needs. A record applied to
itself here is a finite object used as an input to a formula. The proof never
equates that object with the family defined by the formula.

## 3. Remove the restriction to questions over finite objects

Let $M$ now be the **entire** preceding interpretation, with its membership
unchanged. Repeat the level construction over $M$ as in
[When the Whole Domain Becomes the Base](when_the_whole_domain_becomes_the_base.md#1-one-more-round-of-questions),
using the new selections in place of minima.

Here are the checks needed for the change.

- An earlier object has finite descriptions. Use the relation between objects
  and all their valid descriptions, allowing multiple names. Keep a predicate
  for the original finite objects and the primitive tests there. We can quantify
  over all of $M$ in the new base language and use any of its objects as
  parameters. The already specified selection $h$ on the whole earlier domain
  gives a further binary predicate, its evaluation at a given input. Its graph
  on the entire earlier domain need not have been a set there.
- The earlier interpretation has membership induction, all finite groups, and
  closure under finite changes by Pairing, Union and differences. Any exchange
  turning a first new object into an old one would therefore reverse to an old
  object too. None of the
  [availability or projection proofs](choosing_without_ranking_representatives.md#3-one-function-meeting-the-requirements-together)
  requires that the objects in a part be finite.
- In the new base, finiteness of an input is now tested by an actual finite
  record of names covering exactly its members. The old selection predicate
  supplies the formula for the base choice graphs. Use the same finite record
  arguments over the larger base. If desired the two families of opponents in
  [the pair construction](choosing_without_ranking_representatives.md#5-the-choices-between-infinite-subsets)
  can again be obtained by finite deletions. Every new subset is infinite and
  stays new under finite changes. For the further tests against reversals, use
  the same argument with their stated hypotheses on neighborhoods, recording the
  new base objects by their finite descriptions. None of the reversal
  conclusions is needed for the following obstruction.

Thus each supplied finite number of expansions still gives the eight fixed
sentences and the families of finite subsets. In the new interpretation the
previously missing $Z$ exists, by using the old $T$ as a parameter. Its defining
question has unchanged answers since all quantifiers are bounded by old sets.

**Theorem 2.** At every such expansion another instance of the same form fails,
even if the base contains infinite objects.

_Proof._ Let $B$ now be the set of all objects of $M$, available in the
expansion. Use the very same formula for $R$. It now asks whether the second
coordinates escape **every object of the base**. If some $u\in B$ covers them, a
finite addition can be absorbed by adjoining the extra coordinates to $u$ in
$M$. Reversing the change proves invariance.

All of $M$ escapes each $u\in M$, since $u\notin u$. For a nonempty condition
$P$ over $M$ use all pairs $\langle z,w\rangle$ with $P(z)$ and $w$ arbitrary in
$M$. If this family were an object $x$ in $M$, take a successful $z$ and $w=x$.
We would have

$$
x\in\{z,x\}\in\langle z,x\rangle\in x.
$$

This contradicts membership descent. Thus the family lies on the first new
level, and the proof of Lemma 1 goes through.

Repeat §2 with the syntax of the enlarged finite language. A formula tree is an
original finite record. Pair it with a finite tuple of parameters of $M$ to
obtain a record in $M$ itself. The assignments to finite lists of slots are
likewise in $M$. All these checks are first-order over $M$ with the specified
base predicates. The same family construction and the same contradiction now
apply. $\square$

### 3.1 Remove the last expansion

Take the union of the finite expansions, retaining each object with precisely
its members. We obtain all bounded Separation by moving past the stage of its
inputs. We lose Power Set even for the original set of finite objects. Here is a
direct proof allowing several descriptions of the same set.

Use $B_0$ for that original set. At any stage containing a proposed power set
$p$ of $B_0$, use the relation of objects to their finite descriptions in the
next expansion. A valid record describes just one object up to equality. Form
the subset

$$
A=\{c\in B_0:\text{no object of the preceding stage
 described by }c\text{ contains }c\}.
$$

This uses only a first-order test on that preceding stage. Each object there has
a description $c$ at which $A$ disagrees with it. So $A$ was not there and
cannot belong to $p$. It remains absent from $p$ throughout. The same proof
applies to any sequence without a last stage having these properties. The order
of the descriptions never occurred.

### 3.2 What if answers to old questions can change?

Drop the requirement of keeping the same membership lists too. For example allow
an earlier power set instruction to acquire every newly available subset. The
argument of §3.1 alone no longer excludes a final power set.

The
[partial table theorem](when_the_whole_domain_becomes_the_base.md#5-even-changing-the-answers-repeatedly)
still applies to the new constructions. Here are its hypotheses in this
application.

- Every subset of $B_0$ which is a set has a finite description. The primitive
  tests on finite records have their graphs, given by the corresponding base
  formulas.
- The answers on records are determined by earlier answers through fixed
  first-order rules with induction along their dependencies. In each expansion
  use the previous expansions first. Within it take the levels successively.
  Within a level evaluate the formulas on the already given data by syntax
  depth. The uniform requirements and the reversal tests use these evaluations.
  Checking a proposed finite prefix for the selection of
  [§3 of the choice construction](choosing_without_ranking_representatives.md#3-one-function-meeting-the-requirements-together)
  then uses only quantification on finite records with these answers. The chosen
  values supply the data for the new membership tests. If further tests are
  admitted by the maximal extension, check the finite prefix of those admission
  decisions last. The order here concerns logical dependence in the proof. It
  does not rank competing members of a set.

Suppose, more generally, that the resulting reading of membership of base
objects in the named subsets is first-order on the records with such answers
given. This even permits answers that change and eventually settle, using "from
some stage onward" as a formula on the records. The theorem does not require a
bound on the number of changes. It does require the stated reading in the final
interpretation, including the original finite objects and primitive graphs.

If both bounded Separation and the power set of $B_0$ were available, encode a
partial table of the answers by a subset of $B_0$. Mark the rows present and
their affirmative entries. Check that all earlier dependencies of each present
row are present and the given rules hold there. These tests are bounded using
$B_0$ and the primitive graphs. Quantify tables in the power set of $B_0$.
Induction along dependencies forces the correct answer wherever a row is
present.

Bounded Separation on $B_0$ now supplies all entries occurring in some passing
table, together with the marks of the rows present. This table passes by
agreement. Any row whose dependencies are present can be added by another
bounded Separation using the rule for that row. Hence it was already present.
Induction makes this table total.

This yields an internal bounded test $I(c,x)$ for the membership of the base
object $x$ in the subset described by $c$. Separating the $c$ for which $I(c,c)$
fails contradicts any description of the resulting subset. The test can do
anything at records which describe no subset. This proof uses neither a
particular choice function nor any bound on the heights of the represented sets.

## 4. What must change?

We removed the requirement of choosing the earlier representative. We also
allowed definitions over earlier infinite domains, multiple descriptions and, in
the last argument, changes of membership answers. The remaining difficulty for
these readings is that a hypothetical power set and bounded Separation together
would make the interpretation able to read too much of its own description
system.

Simply adding more descriptions with the same readable membership rules leaves
the contradiction intact. A successful construction retaining the actual finite
records would have to change what the interpretation itself can recover. In
particular it would need to avoid even one bounded test reading the members of
every represented subset from names in $B_0$. Finitely many questions about
distinct individual Entities, or even all their Similarity answers supplied as a
named graph, do not remove this difficulty.

If we give up this method of specifying the answers altogether, the
[unrestricted existence question](../unworkable/can_any_system_of_answers_work.md#42-drop-external-induction-and-the-requirement-of-an-exact-base)
remains. Its equivalence to the absence of a finite contradiction proof does not
supply a proof of that absence. These arguments locate a limit of our
interpretations. Whether the space axioms suffice for ZFC remains open.
