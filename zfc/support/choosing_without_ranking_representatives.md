# Choosing Without Ranking Representatives

_Written by OpenAI Codex under the direction of Max Kanat-Alexander._

_December 18, 2026_

## Abstract

We previously chose the member with the earliest representative. We give up that
rule. In the new interpretation, given any represented infinite subset of the
original base and any finite list of membership questions about it, there are
infinitely many other subsets that agree on all those questions and are chosen
over it. There are also infinitely many that agree and lose to it.

The same construction supplies choice functions on families of arbitrary
nonempty sets. It preserves the eight fixed set sentences and the families of
pairs and finite subsets. It uses finite records to organize a proof of
existence. We specify where that reasoning is used and which choices are left
free. A separate obstruction to bounded Separation survives.

## 1. What did we require of a choice?

Suppose the input is the pair consisting of the chair and the desk. Suppose we
choose the desk. When the next input consists of the desk and the lamp we may
choose the lamp. Nothing in the set-theoretic Axiom of Choice forbids us to
choose the chair when the input consists of the lamp and the chair.

Such answers cannot come from always selecting the earlier member of one
ordering. We had used just such an ordering in
[All Pairs from a Family](all_pairs_from_a_family.md#2-what-a-new-test-has-to-preserve).
It imposed a further condition. Among the subsets appearing on one level, each
lost to only finitely many others. That
[prevented bounded Separation](what_a_choice_on_pairs_reveals.md#21-the-missing-set).

Here **choosing** is evaluating a function on a set. The chair, desk and lamp
illustrate three possible set arguments. A choice does not assert a strict
Similarity preference. We retain the
[definition of distinguishability](../../space/space_from_reason_alone.md#32-separation).
Two participants are distinguishable only if they give different answers to some
common permissible Similarity question. We make no inference of
distinguishability from structural difference or from a difference in which
questions are permissible.

### 1.1 The construction we keep

Start afresh from the [finite objects](membership_before_writings.md) $D$ with
their finite membership. Every hereditarily finite set is represented. Retain
the levels of
[the preceding construction](all_pairs_from_a_family.md#2-what-a-new-test-has-to-preserve).

- $L_0=D$. The tests there are all first-order formulas of the
  [base language](all_questions_on_the_base.md#1-the-first-restriction-to-remove)
  with parameters.
- $L_1$ consists of the infinite families given by base tests. Every finite
  family of base objects is already in the base.
- For $i>1$, an object of $L_i$ is given by an admitted test on each earlier
  level with at least one success on $L_{i-1}$. Its members are exactly the
  successful objects. A family given by admitted tests on finitely many levels
  is called **specified**. It gives a set by using the last nonempty portion, or
  the base if appropriate.

Descriptions agreeing on every member represent the same set. Use all the
descriptions with this equivalence. A record of a description uses the actual
finite objects as in
[the earlier coding](when_a_family_answers.md#41-one-participant-per-set). There
is no need to assign a preferred spelling to each new set. We retain the order
on the base for organizing finite proofs. No order on the representatives of the
new levels is needed as a preference. We do not import earlier choice graphs as
parameters or require keeping all the old sets.

On the base use any first-order selection on its nonempty finite sets. Here is
one available directly from finite membership. Order finite sets recursively by
taking the greatest object on which they differ in membership and preferring the
set containing it. On the empty set alone there is nothing to compare. On a
finite group closed under taking members, construct this order successively by
depth. At each depth compare the lists of membership answers at the earlier
objects in decreasing order. The first difference gives a strict linear order
and the result agrees with the preceding depth. The order between two sets is
unchanged on passing to any larger such group, by induction since only their
differing members matter.

A finite closed group containing the input exists by opening its finite
description. A finite record of the comparisons on that group can be checked by
the stated recursion. This gives a first-order way to choose from a nonempty
base set by taking its greatest member. This is just an existence example. We
could change its decisions on any specified finite family of inputs, for example
to give the cycle in §1. None of the proofs below needs a transitive choice on
the base.

### 1.2 What must be proved at each level?

Write $h(x)$ for the member we select from $x$. We only use it on nonempty sets.
At $L_i$, $i>0$, the objects and their members are already fixed before we give
$h$ there. Use the same forms as in the earlier construction, with this new
function.

$$
S(t)=\{t\},\qquad C(t)=\{t,h(t)\},\qquad
G(t)=\{S(t),C(t)\}.
$$

For $t$ above the base the first two lie one level above $t$, and $G(t)$ lies
two levels above $t$. Each form is injective on these inputs. The ranges are
disjoint. In $C(t)$ one member belongs to the other, in $G(t)$ neither does, by
membership descent.

Keep all the
[exchange-invariant questions](all_pairs_from_a_family.md#3-which-exchanges-leave-the-answer-unchanged).
Their language at this step has the completed levels, finite records, earlier
admitted tests and earlier choices. Omit the old preferred representatives,
their orders and the comparison with the former interpretation. All tests on
objects must give the same answer on equivalent descriptions.

In detail, partition the earlier levels into finitely many specified parts, each
within one level. A question about $x$ is invariant for the partition if
exchanging the membership of any two objects in a part preserves its answer. The
result of an exchange exists by finite changes on the earlier levels. An
exchange never empties a previously occupied level. At $L_1$ an infinite set
stays infinite.

Keep also the tests $h(x)\in P$ for specified $P$ on earlier levels, the images
$S[R],C[R],G[R]$ of admitted families $R$ on earlier nonbase levels, and Boolean
combinations. We must prove for every family $T$ given by these tests that both

$$
U(T)=\{u:\exists x\in T\ (u\in x)\},\qquad
J(T)=\{h(x):x\in T\}
$$

are specified on the earlier levels. The need for the second assertion follows
from $\bigcup\bigcup G[T]=T\cup J(T)$ and disjointness of the levels. We will
construct $h$ to meet both requirements.

## 2. Families that differ in one answer

We work at one $L_i$ above the base. For any specified family $A$ on the earlier
levels write

$$
N(A)=\{x\in L_i:x=A\mathbin{\triangle}\{u\}
             \text{ for some earlier }u\}.
$$

The triangle denotes symmetric difference. We reverse just the membership answer
at $u$. Distinct $N(A),N(A')$ with $A\ne A'$ have at most two objects in common.
Indeed at a common object the two reversed entries must be precisely the two
places at which $A,A'$ differ.

Reserve the following answers on the image forms from §1.2.

$$
h(S(t))=t,\qquad h(C(t))=h(t),\qquad h(G(t))=S(t).
$$

These prescriptions use the membership structure and earlier choices. We could
also let either member of $C(t)$ or $G(t)$ win according to any fixed admitted
test on $t$. The two alternatives in each case have the same inverse-image and
projection checks in §4. Use the displayed answers for definiteness.

We describe local prescriptions for the remaining objects in each $N(A)$. These
only have to hold with finitely many exceptions **per** $A$.

1. On pairs $\{t,u\}$ in $N(\{t\})$ use any admitted test on $u$ on each earlier
   level. Choose $t$ if the test succeeds and $u$ otherwise. Tests for different
   $t$ need not agree on their shared pair. We give a uniform way to specify the
   tests in §5.
2. On objects with at least three members, if $u$ was added to $A$ choose $u$.
   For a deletion use a fixed member of $A$ unless it was deleted, in which case
   use a fixed different member. If there are any such deletions then $A$ has
   enough members. These two witnesses are taken once when $A$ is considered in
   the proof of Lemma 2 below.

Deletions from a triple give only finitely many pairs. Singletons already have a
required answer. Exempt the reserved forms from the local prescriptions.

Call a family **covered** if finitely many $N(A)$ together with finitely many
individual objects contain it. This term is only for the proof. Let $E$ be a
family on $L_i$ invariant for a specified partition and let $Q$ be one part. We
will use the following elementary observation.

**Lemma 1.** Suppose every member of $E$ meets $Q$ and $E$ is not covered. Fix
any finite list of the families $N(A)$. For all but finitely many $q$ of $Q$
infinitely many $x$ of $E$ contain $q$ and lie outside the list.

_Proof._ A union of whole parts is specified. There are finitely many such
unions. Pick $x\in E$ outside all the listed families, also outside those unions
considered as individual candidates and all their one-answer changes. This is
possible by the hypothesis on $E$.

Fix $p\in x\cap Q$. After setting aside $p$ some infinite part must still be
mixed, with both a member and a nonmember of $x$. Indeed, in making the
partition we may first divide each finite part into individual objects. If there
were no such mixed part then $x$ would agree with a union of these refined parts
except possibly at $p$. Include those finitely many refined unions and their
changes among the exclusions when picking $x$.

In that mixed part, with $p$ still set aside, fix an object $r$ with infinitely
many objects of the opposite membership status. Exchanging $r$ with each of them
gives infinitely many members of $E$ containing $p$. All lie in $N(A)$ for
$A=x\mathbin{\triangle}\{r\}$. This center is absent from the given list since
$x\in N(A)$.

Now exchange $p$ with any $q$ in the original part $Q$ throughout this infinite
family, allowing the identity when $p=q$. We obtain infinitely many members of
$E$ containing $q$. The center either stays $A$ or changes to
$A\mathbin{\triangle}\{p,q\}$. In the second case different $q$ give different
centers. Consequently only finitely many $q$ can give a listed center. For every
other $q$ at most finitely many results lie in the list, by the intersection
property of the $N(A)$. $\square$

## 3. One function meeting the requirements together

**Lemma 2.** There is a selection $h$ respecting the reserved forms and all
local prescriptions up to their stated finite exceptions. The following
conclusions hold together for all the invariant families $E$ described in §1.2
before specifying $h$ at this level. Suppose $E$ is not covered. Take parts
$Q,P$ in its partition such that every member of $E$ meets both parts.

- For all but finitely many $q\in Q$ some $x\in E$ contains $q$ and has
  $h(x)\in P$.
- When $P=Q$, for all but finitely many $q\in Q$ some $x\in E$ has $h(x)=q$.

In this lemma take $E$ to consist entirely of pairs or entirely of objects with
at least three members. The witnesses $x$ in both conclusions can be taken
outside the reserved forms.

_Proof._ We explain first why Lemma 1 still gives enough available objects when
we omit the reserved forms. For three or more members there is no issue. For
pairs, fix any possible pair of parts for the two members. The invariant
condition has the same answer on all such pairs. If either part is finite these
pairs are covered by the finitely many $N(\{t\})$ from that part. Thus for a
family of pairs as in the statement there is a choice of two infinite parts,
possibly equal, admitting all such pairs and including the required parts $Q,P$.

For fixed $q$ this gives infinitely many partners in a part $R$. Only finitely
many $q$ can have $\{q\}$ among the listed centers. For every other $q$, only
finitely many of its pairs fall in the list. When the partners are on the same
level the reserved $G$ pairs exclude at most one partner since they have
disjoint endpoints. On different levels the higher object $t$ can make a
reserved pair only with $h(t)$. If $q$ is higher this removes at most one
partner. If $q$ is lower, at most one $q$ can lose all but finitely many
partners in $R$ this way. Two such $q$ would both have to be the choice of some
one $t$ in $R$. This proves the needed availability with only finite exceptions
for any fixed finite list of centers.

Now list the requirements of the lemma, each including a description of $E$, its
partition, the specified parts and which conclusion is requested. Also list the
centers, the possible $q$'s and the objects whose choices are to be settled.
These lists all use finite records. Use the base order, allowing blank entries
and repetitions, and the same index positions for all four lists. An occurrence
of a requirement refers to all the $q$'s in its specified part.

At a step consider the finite initial segments through that step. Process each
newly reached combination of a requirement occurrence and a distinct object $q$
just once, when both have first been reached. Ignore later descriptions of this
$q$ for that requirement. For a tie in processing time use the base order on
pairs of the requirement position and the first position of the object. For each
combination seek a still unassigned object outside the reserved forms giving the
requested result. Require it to avoid the centers through the **position of the
requirement**, in the sense of lying outside their $N(A)$'s. Skip the
combination if there is no such witness. Otherwise avoid as long a further
initial segment of the centers through the current step as is possible. Assign
the witness the requested choice permanently.

Finally settle the object at the current position if still free. Use the local
prescription of the earliest center so far that applies, or any member if none
applies. The reserved forms always keep their designated answers. Choices
already settled on any description of an object apply to all its descriptions.

For a fixed requirement the mandatory list of centers is finite. By Lemma 1 and
the pair argument, for all but finitely many $q$ infinitely many eligible
witnesses remain outside it. When we process that $q$ only finitely many other
assignments have been made outside the reserved forms. So we meet the
requirement at that $q$.

Conversely fix a center position. There are only finitely many assignments
before it is reached. Later requirements must avoid its family. For each of the
finitely many earlier requirements, apply the same availability argument with
the list through the fixed center. For all but finitely many $q$ we could have
avoided this whole list, so we did. Each exceptional $q$ was processed only once
for that requirement. This leaves only finitely many conflicts from witness
assignments. The final settling step can conflict only on intersections with the
finitely many earlier centers, which are finite for different centers. Use the
same prescription at repeated centers. This proves both claims. $\square$

### 3.1 Which decisions are arbitrary?

All tests for the requirements above are available in the proof before $h$ on
the present level has been defined. For example, being covered asks for a finite
record of centers and individual objects, then checks all candidates against it.
A given finite prefix can verify all earlier assignments and compare available
lengths of avoidance. At each request for a witness we can take the first
successful **proof record** in the order of $D$. Use a witness record including
both the set and the member chosen, and apply the same convention to a default
settlement. This also supplies the two witnesses for a deletion at a center,
when needed. Use a common record for a repeated center. Thus we have a rule
giving a unique finite prefix through any specified step. There is no appeal to
a function choosing from an infinite family as a premise.

The particular order of proof records is auxiliary data. Different schedules or
ways of obtaining witnesses can give different functions. The proof works for
every schedule of the stated kind. In particular it does not require all choices
to be invariant under changes of the proof schedule. Under
[Selection](../../space/space_from_reason_alone.md#25-selection) there is no
such schedule of actual considerations of Entities.

We use classical cases and the
[full reading of possible systems](all_questions_on_the_base.md#2-reading-a-variable-formula).
The uniform test for assignments uses the prefix through an occurrence of the
object. Its earlier-level questions use the completed evaluator. Truth for the
invariant formulas, with all input objects taken up to equivalence, is given by
the earlier truth equations. For variable levels the
[verification by finite stretches](all_pairs_from_a_family.md#61-what-reasoning-makes-that-check-possible)
works with these prefix checks inserted before evaluating tests using $h$ on the
current level. It uses the ability to give a lawful system by a specified rule
for its answers, even when the rule quantifies over other possible systems. We
have not proved that introduction rule in a restricted formal calculus. Nor have
we given the Observer a terminating decision method for arbitrary formulas.

## 4. Union and the choice graph

**Theorem 1.** The tests of §1.2, with the function of Lemma 2, give specified
$U(T)$ and $J(T)$ on the earlier levels.

_Proof._ Induct on the level. For a base family the two operations on its
nonempty inputs use first-order quantification on the base. On a higher level
combine the finitely many partitions in the invariant tests by common
refinement. Refine also by all target predicates in tests $h(x)\in P$. Take
cases on the finitely many answers including the target parts of the chosen
member. We need only finite unions of the results. Separate out membership in
each of the three whole image ranges, whether or not an image test was asked.

**Reserved forms.** Use the
[image argument](all_pairs_from_a_family.md#42-singletons-and-affirmative-images)
with $h$ in place of $m$. Invariant tests on one or two members depend only on
the parts occupied, with repetitions. For $S(t)$ and $C(t)$ these are tests on
$t$ and $h(t)$. For $G(t)$ take the inverse images of parts under $S,C$.
Intersect the part with the corresponding image of the entire input level and
take Union, keeping only the input level. This is permitted by induction. The
same comparisons give the tests on the chosen member of each form. Image tests
reduce by disjointness and injectivity. Thus the eligible inputs form an
admitted family $R$. The unions for the three forms are respectively

$$
R,\qquad R\cup J(R),\qquad S[R]\cup C[R]
$$

and the chosen families are $R,J(R),S[R]$. If the other member was prescribed in
some $C$ or $G$ cases, split $R$ by that test and use $R$ or $C[R]$ respectively
on those portions for the chosen family.

**Remaining cases.** Every nonbase singleton is reserved. Separate pairs from
the objects with at least three members. We have an invariant condition,
excluding all reserved forms afterward. For the union, fix a part $Q$ in which
to look for a member and a part $P$ from which the choice is required. For
chosen members take $P=Q$. Before excluding the reserved forms, restrict to
candidates meeting both parts. This is still an invariant family $E$. If it is
not covered, Lemma 2 supplies the whole desired projection on $Q$ except
possibly finitely many objects. That is specified since we can delete any given
finite group. Use classical cases to determine the exact exceptions.

If $E$ is covered, consider each of the finitely many centers $A$ and the
individual exceptional candidates. In $N(A)$ partition the possible $u$ by their
earlier parts and membership in $A$. Any two in the same part give candidates
interchanged by a swap preserving $A$. If one result is a valid object of $L_i$
so is the other, by the exchange property. Thus validity and the invariant
conditions are constant there.

For sets of size at least three the local choice is $u$ on additions and a fixed
surviving witness on deletions. For pairs arising by addition to a singleton,
the test on $u$ is admitted by construction. To remove reserved pairs with fixed
endpoint $t$, the $C$ case requires $h(u)=t$ or $u=h(t)$ at the appropriate
levels. The $G$ case excludes at most one partner. These tests are all available
earlier. Pairs obtained by deletion from a triple are finite in number. Finally
remove the finitely many exceptions to the local prescription and check their
actual answers separately.

Consequently the eligible $u$ for each of these cases are specified. The chosen
members are these $u$'s or fixed witnesses when the portion is nonempty. The
union on additions is $A$ with the eligible $u$'s adjoined, provided there is
any. On deletions it is empty, the one resulting set of members, or all of $A$
as soon as two different deletions occur. These results are specified. Combining
the cases proves the theorem. $\square$

### 4.1 Consequences

**Theorem 2.** In one interpretation we have Extensionality, Empty Set, Pairing,
Union, Power Set, Infinity, Foundation and Choice, and Separation for Boolean
combinations of equality, membership and inclusion. We have all the pairs and
all the finite subsets of each set as families. These results hold for any
uniform prescriptions of the kind allowed in §2.

_Proof._ The [earlier proof](all_pairs_from_a_family.md#7-what-is-now-a-set)
uses no property of a minimum beyond the verifications we have replaced. In
detail, the equality convention gives Extensionality, the base has the empty
set, and its finite ordinals give a specified inductive set. Foundation follows
by membership induction on the base and then through the levels. The equality
tests give Pairing. Both directions of inclusion are invariant by partitioning
the earlier levels by membership in the given bound, rejecting any impossible
lower bound. The upper inclusion test through one level beyond the argument
suffices for Power Set, since any still higher object has too high a member. For
base inputs use the first-order versions of these tests. Boolean combinations
give the stated Separation. Matching a given finite group, or being exhausted by
some finite record, is invariant under the exchanges. This gives the indicated
families.

Apply Theorem 1 to the portions of a family for Union. On a family of nonempty
sets combine the $G$ images of the portions above the base with the base graph
for the other portion. This is the graph of a function on the entire family with
a member of each input as its value. $\square$

One can also admit further questions by the
[maximal extension argument](all_pairs_from_a_family.md#6-remove-the-exchange-restriction-as-far-as-the-operations-allow)
at each level. Require specified $U$ and $J$ for every Boolean combination,
holding $h$ fixed during this step. Use the enlarged earlier test families in
giving all subsequent prescriptions and requirements. The inverse images needed
in the induction still follow by Union. Maximality is relative to the particular
earlier levels, language and choices. We do not assert that every other choice
graph is absent.

## 5. The choices between infinite subsets

Let $B$ be the set of base objects and $Y=\mathcal P(B)\setminus B$. Thus $Y$
consists of all the objects on $L_1$. Write $g$ for the choice graph on all the
pairs from $Y$. Here we give the promised prescriptions for $N(\{t\})$. At other
levels any uniform admitted tests suffice, for example the always true test.
This last freedom also applies at $L_2$ when the second endpoint is on the base.

For $t\in Y$ the other endpoint $u\in Y$ is also an infinite subset of $B$. Test
whether $t\mathbin{\triangle}u$ can be exhausted by a finite group of disjoint
pairs. The empty group counts. Call this condition $E(t,u)$. It is symmetric.
For fixed $t$ it is an admitted test of $u$ on $L_1$. Use a finite record of
pairs and partition the base by membership in $t$. An exchange within a part
carries the matching to a matching.

On $u$ differing from $t$ in only finitely many places, use either $E(t,u)$
throughout or its negation throughout to prescribe when to choose $t$. On $u$
differing in infinitely many places we allow any admitted test. We specify these
decisions below. There are no reserved $C$ or $G$ pairs between two objects of
$L_1$. Hence for fixed $t$ this prescription governs all but finitely many $u$.

**Theorem 3.** Fix any $t\in Y$ and any finite group of questions of the form
"Does this base object belong to $t$?" Among other members of $Y$ giving
precisely the same answers, infinitely many are chosen over $t$ by $g$ and
infinitely many lose to $t$.

_Proof._ Delete a member of $t$ outside the finite group, varying it. Or delete
two such members, holding one fixed and varying the other. The resulting subsets
are still infinite and have base definitions by finite changes. The two kinds
give opposite answers to $E$. Only finitely many exceptional decisions have to
be discarded. $\square$

We can prescribe any particular cycle on three objects of $Y$. Changing finitely
many unreserved answers at $L_2$ before building the higher levels preserves the
finite exceptions in §2. For Lemma 2, losing finitely many witnesses can affect
only finitely many $q$ for pair inputs. Thus we may require a cycle, excluding
any explanation of these pair decisions by always taking the earlier member of a
single order.

### 5.1 Could we recover the old problem by reversing some answers?

If we use $E$ itself at every $t$, reverse the winner on exactly the pairs where
$E$ fails. For each fixed $t$ the new answer then favors $t$ against all but
finitely many opponents. This gives the finite loss property from
[What a Choice on Pairs Reveals](what_a_choice_on_pairs_reveals.md#1-a-question-about-choosing).
Even the definition of $E$ can be checked by bounded quantification over $B$ and
the two subsets, since all finite pairings of base objects have records in $B$.
This would give the earlier diagonal with the modified choice test in place of a
graph.

We can remove this uniformity too. We will also protect against reversals
applied just on a subfamily.

For a family $A\subseteq Y$ and $t\in A$, a finite list of membership questions
defines a neighborhood of $t$ in $A$. It consists of all the members of $A$
giving the same answers as $t$. Allow an empty list too. A symmetric test
$F(t,u)$ reverses the choice on a pair exactly when it holds.

**Theorem 4.** There is a single construction satisfying Theorem 3 with both the
following properties.

1. Specify $A$ and a reversal test $F$ by formulas on the levels through $L_1$,
   with parameters there and allowing the completed evaluation of admitted tests
   on $L_1$. Suppose infinitely many $t\in A$ have every neighborhood in $A$
   infinite. For some such $t$ every neighborhood in $A$ contains infinitely
   many opponents winning against $t$ even after reversal by $F$.
2. Use the language for invariant questions on $L_1$, before adjoining its own
   evaluator. Give $A$ and a whole family of reversal tests $F(c,t,u)$ in this
   language, with $c$ ranging over base records. Say two subsets are equivalent
   here if they differ in only finitely many places. Suppose infinitely many
   $t\in A$ have every neighborhood in $A$ meeting infinitely many equivalence
   classes. Then **the same** $t$ can be found for all the reversals indexed by
   $c$, with infinitely many wins and losses in each neighborhood after each
   reversal.

_Proof._ Fix the indicated finite languages before making the choices on $L_2$.
List the requests of both kinds by records of formulas and parameters. Skip a
request if the stated conditions fail. Assign to each remaining request a
previously unused $t$ with the indicated property, using the first successful
witness record as in §3.1. This works because only finitely many have been
assigned at any step. The checks use truth for the stated languages, with
finiteness expressed by finite records. In particular the check for finitely
many classes asks whether a finite list of examples meets every represented
class in the neighborhood.

For the first request use $E(t,u)$ or its negation on all rivals. The two
prescriptions give opposite answers against each rival, even after reversal by
$F$. At least one leaves infinitely many winning rivals in every neighborhood.
Otherwise combine a failing finite group of questions for each prescription.
Infinitely many members of $A$ agree with $t$ on the combined group and each
rival must win under one of the two prescriptions. Two finite groups of winners
cannot exhaust them. Take the first prescription if it works and the other
otherwise.

For the second request use $E$ on the class of $t$. For other classes proceed as
follows. List all tuples consisting of an index $c$, a finite group of
questions, a desired outcome after reversal and a further arbitrary base record
for repetition. At each place take a rival $u$ in the indicated neighborhood in
a class different from that of $t$ and all classes used at earlier places. There
is one by hypothesis. Use the first successful witness record. For the entire
class of $u$ prescribe the outcome against $t$ which gives the required result
at this particular $u$ after reversal by $F(c,t,u)$. For classes never reached
use a fixed default.

For this fixed request the prescription on other classes is an admitted test of
a rival. Indeed a finite prefix of the list can be verified using the actual
fixed formulas for $A,F$, comparison of finite records and the relation between
an object and its descriptions. To test whether a class received an assignment
ask if some such prefix assigns it one. The assignment is unique. This uses no
evaluator for the language containing $A,F$ inside that language.

Any exchange changes a rival in only finitely many places, so it preserves this
assignment. On the class of $t$ the earlier partition by membership in $t$
suffices. This proves admissibility. The extra record for repetition guarantees
infinitely many different witnesses in each direction. This is where the
stronger hypothesis on neighborhoods is used.

Use $E$ at unassigned objects. The prescriptions are uniform in the proof by the
same finite prefix and formula evaluation arguments as in §3.1. They supply one
admitted test per fixed $t$, without requiring the assignment of prescriptions
itself to be a test on $L_1$. Apply Lemma 2. The finitely many exceptions at any
assigned $t$ leave both conclusions unchanged. $\square$

For example, consider the subfamily agreeing with the set of all triples off the
ordered-pair records, as in the
[earlier diagonal](what_a_choice_on_pairs_reveals.md#3-where-these-conditions-come-from).
Within any neighborhood there are infinitely many classes. Keep the required
finite answers on pair records. On the remaining pair records include exactly
those with a given first coordinate $a\in B$. Each choice of $a$ gives a base
definition. Changing $a$ changes infinitely many entries because all second
coordinates apart from finitely many are free. The unchanged triples ensure
infinitude. Thus both conclusions apply here, as well as to $Y$ itself.

The second conclusion rules out covering this family by a uniform list of the
given reversals, choosing a different reversal for each candidate so as to make
it win against every rival in some neighborhood. The theorem gives no such
guarantee for tests depending on arbitrary further information about the
completed choice graph. In fact the
[obstruction from repeated entries](answers_that_survive_finite_changes.md) does
not use a choice graph at all.
