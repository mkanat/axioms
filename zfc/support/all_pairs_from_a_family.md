# All Pairs from a Family

_Written by OpenAI Codex under the direction of Max Kanat-Alexander._

_December 18, 2026_

## Abstract

We could form any pair from a family but sometimes could not collect all such
pairs. The obstruction came from our list of admitted tests. We remove it. The
new interpretation has the family of all pairs from any set, the family of all
its finite subsets together, and a choice function on all its pairs. It retains
all eight fixed set sentences, every previous set with its members unchanged,
and Separation for Boolean combinations of equality, membership and inclusion.

We then consider every first-order test on each completed level. We give a
procedure in the proof for accepting a maximal compatible collection of these
tests, and show by a specific example why accepting all of them unconditionally
would lose Union.

## 1. Start with a group of participants

Take any family $A$ in the interpretation. Ask for every way to take two
different members of $A$ together, with neither distinguished from the other. If
we fix the chair as one of the two, we may also ask for all the pairs containing
the chair.

[Collection](../../space/space_from_reason_alone.md#7-collection) allows us to
take two distinct participants together. It was our
[earlier representation](removing_members_at_every_level.md#61-collecting-all-the-pairs)
that sometimes failed to supply the **family** of all these choices. We will
solve that problem in the set interpretation.

One distinction matters. The unordered pair $\{u,v\}$ in the interpretation has
exactly $u,v$ as its members. We do not identify its representative with the raw
bracket of the representatives of $u,v$. A raw bracket may have different
decompositions by
[structural exchange](membership_before_writings.md#11-any-depth). For example,
grouping the chair with the desk and the lamp with the book, then grouping those
results, gives the same participant as grouping the chair with the lamp and the
desk with the book, then grouping those results. Recovering **which** two groups
were supplied requires more than that participant.

## 2. What a new test has to preserve

Use the [levels](removing_members_at_every_level.md#2-the-levels-of-membership)
of the earlier construction. Here are the conventions we need.

- The base $L_0=M$ consists initially of the participants $D$ with the
  [finite set interpretation](membership_before_writings.md). It contains every
  hereditarily finite set. A test on the base is any first-order formula of the
  [base language](all_questions_on_the_base.md#1-the-first-restriction-to-remove)
  with parameters. We also allow a larger $M$ satisfying the
  [previous base requirements](removing_members_at_every_level.md#11-what-can-serve-as-a-base)
  and closed under finite additions and deletions of members. Both the original
  base and the expanded domains of the
  [preceding construction](when_the_whole_domain_becomes_the_base.md#1-one-more-round-of-questions)
  have this closure.
- A family on a finite initial stretch of levels is **specified** if an admitted
  test on each level picks out its portion there. This gives a set. On $M$ keep
  an existing object when it already has exactly the indicated members.
  Otherwise the family is an object of $L_1$. Therefore every object of $L_1$ is
  infinite. After that, if $L_j$ is the highest level on which a family has a
  member, the family gives an object of $L_{j+1}$. The empty set is in the base.
  Two descriptions at any level with the same members give the same object.
- Order the levels with earlier ones first. Use the order of representatives
  **within** each level, with the adjustment below. In its own level each object
  has just finitely many predecessors. Write $m(x)$ for the least member of a
  nonempty $x$. This serves to construct a choice graph. This order of
  descriptions gives no order of consideration to individual Entities under
  [Selection](../../space/space_from_reason_alone.md#25-selection).
- Given the admitted tests through $L_{i-1}$ we have the domain of $L_i$, its
  membership and equality and its order. Only **then** do we decide what tests
  to allow on $L_i$. These will determine the next level.

As before, for a nonempty $t$ put

$$
S(t)=\{t\},\qquad C(t)=\{t,m(t)\},\qquad
G(t)=\{S(t),C(t)\}.
$$

Use $S$ also at the empty set. For $t$ above the base the first two results are
one level higher and $G(t)$ is two levels higher. Interchange the places of
$S(t),C(t)$ within their common level when needed to put $S(t)$ first. These are
disjoint pairs of places by
[the earlier argument](removing_members_at_every_level.md#21-a-least-member).
Thus for nonbase $t$ the respective minima are $t,m(t),S(t)$.

For an admitted family $T$ on one nonbase level, retain the tests for belonging
to the three images $S[T],C[T],G[T]$ on their respective levels. Retain also the
test $m(x)\in A$ for every specified family $A$ on earlier levels. We allow
Boolean combinations everywhere.

For any family $T$ on $L_i$, $i>0$, define

$$
U(T)=\{u:\exists x\in T\ (u\in x)\},\qquad
J(T)=\{m(x):x\in T\}.
$$

**Lemma 1.** For any proposed additional family $T$ on $L_i$ both $U(T)$ and
$J(T)$ must be specified on the earlier levels if we keep Union, differences and
the choice graph $G[T]$.

_Proof._ The first is Union. For the second observe that

$$
\bigcup\bigcup G[T]=T\cup J(T).
$$

All the chosen members lie strictly below $L_i$. Deleting $T$ therefore leaves
exactly $J(T)$. Each set with only earlier members has a specification on those
levels by the level construction. $\square$

**Lemma 2.** Suppose every admitted family on a nonbase level has specified
union on earlier levels. Suppose also that the tests on that level include the
relevant images and are closed under conjunction. The inverse image of any
admitted family there under $S$ or $C$ on a fixed nonbase level is specified.

_Proof._ Intersect with the image of the whole input level and take Union. For
$S$ this gives the desired inputs. For $C$ the only additional objects are the
chosen members, on strictly lower levels than the inputs. Keep the portion at
the input level. $\square$

This gives us a test of the cost of an addition. We will first admit a large
collection of tests together and prove that both results exist. In §6 we will
use Lemma 1 to go further.

## 3. Which exchanges leave the answer unchanged?

Allow any first-order question about a proposed object $x$ of $L_i$ in the
following language of the completed levels. Quantify over the objects through
$L_i$ and their finite records. We have membership, levels, the orders, codes
and the base tests. We can check the validity and answers of earlier test
descriptions. We can use any given parameters from these domains. These are
relations already determined before we ask which tests to admit on $L_i$. In §5
we specify also how to refer to the earlier construction in this language.

Partition the earlier levels into finitely many parts, each within one level and
given there by an admitted test. Take two objects of a single part. If exactly
one of them belongs to $x$, replace it in $x$ by the other. Otherwise leave $x$
alone. This is an exchange of **membership in a proposed set**. It makes no
change to the individuals or to any Similarity answer.

**Lemma 3.** The result of each exchange is available in $L_i$, provided the
tests on earlier levels include equality and are closed under Boolean
combinations.

_Proof._ Change the pertinent portion by deleting one specified object and
including another. These tests are available on earlier levels by equality and
Boolean combinations. Within a level the exchange preserves whether that portion
is empty, so it preserves the requirement on the last portion. At $L_1$ an
exchange giving a base object would, on reversal, give a base object again by
the finite changes allowed in $M$. $\square$

Admit **every** question in the language above for which there is such a
partition and every exchange within a part preserves the answer. Supply the
partition as part of the description. This includes the following questions.

- Is $x$ equal to a particular object $a$? Partition by membership in $a$. An
  exchange on a part fixes $a$, and is reversible.
- Does $x$ contain a particular $b$? Make $b$ a part by itself. Is $x$ contained
  in $A$, or does it include $A$? Partition by membership in $A$.
- Does $x$ have exactly two distinct members? Does it contain members on both
  sides of some specified division? Can its members on one side be matched in
  pairs with those on the other side by a finite record? In each case divide by
  the indicated sides and levels. An exchange carries each match to a match.
- Does a finite group suffice to give all the members of $x$? A finite record of
  codes can list exactly these members, a first-order condition by quantifying
  over the earlier levels. An exchange simply changes the relevant entry.

In particular, there is no bound on the size of the last group. We can also use
any finite group of distinct objects as a pattern to be matched exactly, with no
prior number objects required.

Allow these questions together with the minimum and image tests of §2 and close
under finite Boolean combinations. Call these the **initial tests** at the
level. Some image tests deliberately keep track of relationships between
different objects. They need not be invariant under the exchanges.

## 4. Why Union and the chosen members are still available

**Theorem 1.** For every family $T$ given by the initial tests, $U(T)$ and
$J(T)$ are specified on earlier levels, provided this conclusion holds for the
admitted families on earlier nonbase levels.

_Proof._ Expand into a finite disjunction of conjunctions by taking cases on the
answers to the component tests. The two operations preserve finite unions, so
consider a single conjunction. For every exchange-invariant test keep its
supplied partition. Refine all of them to one finite partition. Include the
answers of every specified question on $m(x)$ in the refinement, so that an
exchange moving the minimum within its part keeps these answers if the new
minimum is in that same part.

### 4.1 At least three members

All three image forms have at most two members. Accordingly this case
contributes nothing when an image is required, and ignores all excluded images
otherwise.

In a given part $P$, the possible minima form an initial segment of $P$. Indeed,
take a successful $x$ with minimum $q\in P$. Every earlier $p$ of $P$ is absent
from $x$. Exchange $p$ and $q$. This preserves success and gives minimum $p$. A
proper initial segment of $P$ is finite since some member of $P$ lies beyond it
and $P$ is in one level. Consequently each such segment is specified, either by
the whole part or by a finite list. This gives $J$ for this case.

For the union include the minima. For each part $P$ also consider the successful
$x$ having a member of $P$ strictly above the minimum. If there is any such $x$,
take the least of their minima $q$. Every object of $P$ above $q$ can occur.
Pick a witness $x$ with that minimum. Keep the desired member if present,
otherwise exchange it for a member of $P$ above $q$ in $x$. This leaves the
minimum alone. Conversely no nonminimum contribution in $P$ can be at or below
$q$. The portion above $q$ is specified since we keep a whole part, discard it,
or delete only a finite segment. This gives $U$.

### 4.2 Singletons and affirmative images

Every singleton above the base has the form $S(t)$ for a nonbase $t$. Thus for
the singleton case require that image of the whole corresponding level. If a
positive image test occurs for any size, substitute the indicated form
$S(t),C(t)$ or $G(t)$. They are injective with disjoint ranges. In a $C$ pair
one member belongs to the other. In a $G$ pair neither does, by descent.

A singleton or pair with prescribed parts for its members can be changed into
any other with the same parts, including multiplicities, by finitely many
exchanges. Within each part exchange each excess member with a missing one. Thus
on these forms every invariant test depends only on those parts. There are
finitely many possibilities. For each realized possibility the answer on one
representative gives the answer throughout.

For clarity, testing a part on the members of each form requires only the
following objects.

| Form   | Members to test | Minimum |
| ------ | --------------- | ------- |
| $S(t)$ | $t$             | $t$     |
| $C(t)$ | $t,m(t)$        | $m(t)$  |
| $G(t)$ | $S(t),C(t)$     | $S(t)$  |

For the last row, testing those two members in an arbitrary **admitted** part
uses the inverse images of that part under $S$ and $C$. Lemma 2 gives them on
that earlier level by the induction hypothesis. A minimum test reduces by the
same table. A further image test either checks its domain on the same input or
has disjoint range.

Thus the qualifying inputs form an admitted family $T'$ on an earlier level. For
$S,C,G$ respectively the unions are

$$
T',\qquad T'\cup J(T'),\qquad S[T']\cup C[T'].
$$

The minimum families are respectively $T',J(T'),S[T']$. They are all specified
by the hypothesis and the image tests.

### 4.3 Pairs with no required image

Write the pair as $\{q,t\}$ with $q<t$. Fix the parts of $q,t$. The invariant
and minimum tests are settled. The larger member $t$ must be on $L_{i-1}$ and
$i>1$. Write $Q,R$ for the parts permitted for $q,t$ in this case. Combine the
excluded images of each kind by taking the union of their domains.

If $q$ is on a lower level than $t$, only a $C$ exclusion matters. It forbids
$q=m(t)$ when $t$ lies in a specified family $H$. For each $t$ we exclude at
most one $q$. With two or more candidates in $Q$ all of $R$ qualifies. With one,
use the test on $t$ for that exclusion. With none there is no contribution.
Conversely if $R$ is nonempty, at most one $q$ can fail to get any partner,
since it would have to be forbidden by **every** $t$ in $R$. Deleting at most
one object gives a specified family. An empty $R$ gives no pairs.

If $q,t$ are on the same level, only a $G$ exclusion matters. It forbids some
pairs $S(v),C(v)$, with $S(v)$ earlier. These pairs have no endpoints in common.
If $R$ is infinite, every $q$ in $Q$ has infinitely many later possibilities, so
all of $Q$ qualifies. If $R$ is finite, there are only finitely many possible
earlier $q$'s to check.

For the projection in the other direction a $t$ needs an earlier $q$ from $Q$.
When there are at least two earlier ones, it always qualifies. When there is
just one it is the first of $Q$, and only its one possible forbidden partner
must be deleted. The tests for reaching the first and second objects of $Q$ use
only finite initial segments, with missing endpoints handled by the empty test.
This gives both projections.

The $q$ projection gives the minima. The two projections together give the
union. This completes the proof. $\square$

## 5. Keeping all earlier sets

We can make the earlier interpretation of
[Removing Members at Every Level](removing_members_at_every_level.md) a part of
this one, with the members of each of its sets unchanged. This includes the
earlier choice graphs. Here are the details, since simply repeating a power set
instruction in a larger domain can give a different set.

**Lemma 4.** With the same base, the old objects can be kept on their original
levels. On each level the old objects form an admitted family. The order on them
can be preserved. Every old test restricted to these objects has an admitted
translation.

_Proof._ Work through the levels. On the base there is nothing to change.
Suppose the conclusions hold below $L_i$. Every old object on $L_i$ has a
description in the enlarged interpretation. Take the translations of the old
tests for its members and require the members to be old. No new object enters.
The exception for the base and the last nonempty portion are unchanged.

To recognize the resulting old part of $L_i$ use the records of the previous
construction. More precisely, include the previously defined validity and
membership on old records through the current level, and the already established
matches between old records and present objects below this level, in the
language of §3. They are available by the
[verification on finite records](when_the_whole_domain_becomes_the_base.md#2-can-we-speak-about-every-finite-expansion-at-once).
Ask whether some old record at this level specifies exactly the members of the
given object, using those matches. This comparison also gives the match at this
level.

This is an invariant test. Separate old and new within each lower level.
Swapping two old objects in the membership of an old set gives another old set
by the earlier finite additions and deletions. Swapping two new objects leaves
the old set unchanged. Reversibility gives the converse. Thus the old part is
admitted.

Before the order adjustment of §2, merge the old list in its original unadjusted
order with the new descriptions, taking the least description of each new
object. For example use the old least code for an old object and the new least
code for a new one. Compare in the base order and break an equal code in favor
of the old object. There are finitely many earlier places in each list before
any given code. This uses the order on $D$ of §2, including for records of a
larger base.

Every exchanged pair of places $S(t),C(t)$ has either two old objects or two new
ones. Indeed an old $t$ has the same $m(t)$ by induction, and both pair
constructions on it were available before. An old $S(t)$ or $C(t)$ can contain
only an old $t$. Thus the adjustment reproduces the earlier order on old
objects.

On this old part translate the earlier tests directly. Equality, membership of a
specified object, both inclusions and the minimum condition use the translated
arguments. For each image use the translation of its input family. The three
forms on those inputs are unchanged. Conjoin with being old after any negation.
This completes the induction. $\square$

The old objects keep exactly their members. The old power set of a given object
is still present. If additional subsets have become available, a different
object now gives the power set.

## 6. Remove the exchange restriction as far as the operations allow

We can stop using invariance as a requirement on **additional** tests. At $L_i$
consider all first-order questions of §3 with parameters, including the record
comparisons allowed in §5. Equality of answers on all inputs identifies
equivalent questions. We need not choose representatives of questions.

**Theorem 2.** On each completed level we can extend the initial tests to a
maximal family among these questions closed under Boolean combinations and
giving specified $U$ and $J$ on the earlier levels. Maximality is relative to
the language of §3, the fixed earlier levels and the fixed least-member
operation. It says nothing against changing earlier and later levels together.
For any question still missing there is a finite Boolean combination with
admitted questions whose union or family of chosen members is absent on the
earlier levels.

_Proof._ Consider the finite formula records with their parameters in the order
of $D$. Use a default false question for a malformed record. At a given record
try adjoining its question. Check every finite Boolean combination of that
question, the earlier accepted additions and the initial tests, including all
the parameter choices in those initial tests. Require earlier specifications for
both $U$ and $J$ of each combination. Accept the question exactly when this
holds.

The initial tests pass by Theorem 1. Any given finite combination of accepted
tests involves just finitely many additions. At the last of those records it was
already checked, unless there were none. Thus the Boolean closure of the
resulting family works. All those combinations themselves have first-order
descriptions. For a rejected question there was already a failing combination
when it was tried. The earlier levels stay fixed, so the failure persists. This
proves maximality. $\square$

The order in this argument is a choice of representation. It need not give a
unique maximal family. The argument works for any listing by finite records in
the specified base order that reaches every question. For the original $M=D$, no
listing can include **all** questions, as §8 will show.

### 6.1 What reasoning makes that check possible?

This is a proof about the domain of expressions. It gives the Observer no finite
decision procedure. Use the classical reasoning and the full reading of possible
systems in
[All Questions on the Base](all_questions_on_the_base.md#2-reading-a-variable-formula).
Here is how to make the test uniform for variable descriptions.

- At a completed level, formula evaluation with parameters is available by the
  [truth equations](all_questions_on_the_base.md#22-satisfaction) over the coded
  structure. Before evaluating a proposed test, the domain, orders, and answers
  of earlier levels are already given. A formula does not have a predicate for
  its own evaluator or for acceptance at the present level.
- A partition uses a finite list of earlier tests. Coverage, disjointness and
  invariance can be checked on all records using that evaluator. Swapping two
  elements requires comparing the members of the original and proposed resulting
  objects. Lemma 3 supplies the latter. Image and minimum tests have first-order
  descriptions. For any combination in Theorem 2 ask for earlier descriptions
  whose answers agree everywhere with the defining formulas of $U,J$. With the
  completed evaluator given, these quantifiers range over finite records,
  including the quantifier over combinations. Obtaining the evaluator itself
  uses the quantifiers over systems.
- For any given candidate the preceding decisions form a finite record. Require
  the specified equivalence at each place in that record in order. Existence and
  agreement follow by finite induction and classical cases. All initial tests
  remain available throughout by their uniform check, regardless of their own
  codes.
- For a variable level use the same
  [finite stretch argument](when_the_whole_domain_becomes_the_base.md#2-can-we-speak-about-every-finite-expansion-at-once)
  as before. The added step at a level consists of the truth equations just
  described and the test of finite decision records. The
  [pattern construction](all_questions_on_the_base.md#21-a-way-to-record-a-predicate)
  records the specified answers in a possible system. A longer stretch agrees
  with a shorter one by induction. No simultaneous selection of witnesses for
  every question is needed.

As before, this uses the proof convention that a specified system whose laws
have been proved supplies a witness when quantifying over possible systems. We
have no derivation of this convention in a weaker formal calculus. No numerical
contribution rule is used. The original Similarity answers remain fixed.

## 7. What is now a set?

**Theorem 3.** In one interpretation we have Extensionality, Empty Set, Pairing,
Union, Power Set, Infinity, Foundation and Choice. We have Separation for
Boolean combinations of identity, membership and inclusion. For every set $A$ we
also have

- the family of all its two-member subsets,
- all its subsets matching any given finite group in size,
- all its finite subsets together,
- the family of its infinite subsets, and
- for each $a$, the image of $A$ under $u\mapsto\{a,u\}$.

_Proof._ Use Theorems 1 and 2 level by level. This is the
[fixed sentence proof](removing_members_at_every_level.md#4-what-holds-in-one-interpretation)
with the following verifications. Equality of membership answers gives
Extensionality. The base keeps the empty set and its finite ordinals. The test
for those ordinals gives an inductive set. Equality tests give all finite
groups. Membership induction holds in the base and then on successive levels,
giving Foundation.

For Power Set use $x\subseteq A$ on the levels through one beyond the level of
$A$. Any still higher object has a member too high to belong to $A$. On a
nonbase level use the relevant earlier portions of $A$ as a bound. On the base
quantify over the members of $x$ and use the base portion of $A$. The reverse
inclusion uses the lower bound, failing if any member of $A$ lies too high. The
other atomic tests are available as well, giving the indicated Separation by
Boolean combinations.

For Union combine the specified $U$ on the nonbase portions with the base union
given by first-order existential quantification. For Choice combine the
specified $G$ images with the graph of selection by least member on the base
portion. As before this is a set of ordered pairs giving a choice function on
each supplied family of nonempty sets. No choice axiom is used to construct it.

Now restrict the power set of $A$ by the tests of §3. On the original base every
input is finite. On a larger base finiteness of a base input asks whether its
members are bounded in the base code order. Matching two finite groups is
checked by a finite bijection. On nonbase levels the corresponding finite
records exist in $D$ and the tests are invariant as proved above. Negation gives
the infinite subsets. These checks give the first four families.

For the last family take the pairs from $A\cup\{a\}$ which contain $a$. Include
$\{a\}$ too exactly when $a\in A$. This is precisely the stated image. $\square$

In particular take $B$ to be the set of all original base objects and let
$Y=\mathcal P(B)\setminus B$. The original objects are hereditarily finite, so
$Y$ consists of the represented infinite subsets of $B$. We have every pair from
$Y$, the whole family of those pairs and a choice function on that family. This
example does not require naming a single number.

For the chair example we can fix a representative $a$ for the chair, take every
pair from $A$ containing $a$ and use the resulting family itself as a member in
further pairs. The
[earlier failure](removing_members_at_every_level.md#61-collecting-all-the-pairs)
of both Separation and Replacement on pairs is repaired.

## 8. What if we admit every question immediately?

**Theorem 4.** For $M=D$, with the base portions unchanged, admitting all
first-order questions on $L_1$ even with quantifiers only over the base would
contradict Union. This conclusion is independent of the rule used to choose
members.

_Proof._ The proposed question may use $z\in x$ on a varying base object $z$,
where $x$ is the candidate in $L_1$. Choose three distinct tags $a,b,d$ from the
base. A proposed $x$ must have exactly the following entries, using the finite
ordered-pair records of $D$.

1. Include $\langle a,z\rangle$ for every base object $z$.
2. Include exactly one $\langle b,c\rangle$, where $c$ records a valid
   first-order formula in the original base language with its parameters and one
   input.
3. Include $\langle d,\langle i,\rho\rangle\rangle$ according to the
   [local truth equations](all_questions_on_the_base.md#22-satisfaction) for
   occurrences $i$ of that formula and assignments $\rho$. Require a negative
   answer at the root when the input is $c$ itself.

To check the equations simply look for an entry with the required tag in $x$.
Every variable other than the candidate itself can range over the base. This is
one first-order test.

For any particular formula false on its own record the required $x$ actually
exists on $L_1$. The first part makes it infinite. For the last part take the
finite disjunction over the occurrences, inserting the corresponding actual
subformula at each occurrence and reading its inputs from the assignment. That
is a first-order base definition for this particular $x$. Conversely the
equations force correctness by induction through the formula.

If the successful candidates formed a set $T$, its union would consist entirely
of base objects. Hence it would have a first-order base definition, by the
construction of $L_1$ and the base membership test. The condition

$$
\langle b,c\rangle\in\bigcup T
$$

would then have a first-order base definition with input $c$. At a record of
that very definition, this says exactly that the definition fails there. This is
a contradiction. $\square$

Thus §6 must reject at least this test on the first new level, even after we
drop the exchange condition. One might enlarge the base as well. The
[iterated singleton argument](removing_members_at_every_level.md#62-even-if-we-admitted-every-test-on-a-level)
also still excludes full Replacement above any fixed base with only these finite
levels. But there is now a separate issue that survives changing the formulas
and the number of levels. It arises from the very choice graph on pairs just
constructed. We examine it in
[What a Choice on Pairs Reveals](what_a_choice_on_pairs_reveals.md).
