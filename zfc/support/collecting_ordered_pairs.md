# Collecting Ordered Pairs

_Written by OpenAI Codex under the direction of Max Kanat-Alexander._

_December 18, 2026_

## Abstract

Can we pair every finite object with the same infinite set and collect the
ordered pairs? The answer was no in our construction with families of unordered
pairs. In fact every relation from the base to objects outside the base had only
finitely many inputs. This also rules out an enumeration of all the subsets of
the base by a function in that interpretation.

We remove the restriction causing this failure. One extra question about the two
members of a pair suffices for all Cartesian products. We prove closure under
Union and construct choice functions in the enlarged interpretation. We keep the
earlier answers to questions about subsets.

## 1. Two pairs that look alike to the old tests

For this paper use
[the construction with whole rows](questions_about_subsets.md#3-putting-the-rows-in-one-power-set).
The same argument works with just
[first-order definitions on the base](choosing_without_ranking_representatives.md#11-the-construction-we-keep).
Use the initial tests at every level, before the optional process of adding
further questions one by one.

Write $D$ for the original finite objects, $B$ for the set with precisely these
members, and $p$ for $\mathcal P(B)$. The levels $L_0=D,L_1,\ldots$ are
disjoint. A new object at $L_i$ has members only on earlier levels and some
member at $L_{i-1}$. Objects of $L_1$ are infinite. Every finite group of
objects gives a set. The level of a finite set with some member outside $D$ is
one higher than the highest level of its members.

The ordered pair is $$
\langle b,x\rangle=\{\{b\},\{b,x\}\}.
$$ Order here records the two roles in a relation. Either member of the outer
pair can be presented first. This has no bearing on
[Selection](../../space/space_from_reason_alone.md#25-selection) of Entities.

Take $b,c$ in $D$ and $x$ outside $D$. Compare $$
\{\{b\},\{b,x\}\},\qquad \{\{c\},\{b,x\}\}.
$$ If $c\ne b$ the second expression fails to be an ordered pair. The element of
its singleton is missing from its other member. To find that out we need to
compare the two members **with each other**.

Our earlier questions could group the singletons into finitely many parts and
the other members into finitely many parts. On a two-member input a question
invariant under exchanges within each part uses just the parts of the two
members. Some further questions checked particular images and the member chosen
from the pair. We first show that even together these failed to recognize the
required agreement.

### 1.1 The choices that we use

Use the
[selection lemma](choosing_without_ranking_representatives.md#3-one-function-meeting-the-requirements-together)
and write $h(t)$ for the chosen member of a nonempty set. For an input $t$ above
$D$ the construction kept the images of admitted families under $$
S(t)=\{t\},\qquad C(t)=\{t,h(t)\},\qquad G(t)=\{S(t),C(t)\}.
$$ It used $$
h(S(t))=t,\qquad h(C(t))=h(t),\qquad h(G(t))=S(t).
$$ The three forms are injective with disjoint ranges. In a $C$ pair one member
belongs to the other. In a $G$ pair neither does. On the base the corresponding
finite operations use the base definitions.

Call a group **specified** if it is given by admitted tests on finitely many
levels. The results of the earlier proof include the following statements.

- Specified groups give sets, and the members of every set are specified. We may
  use Boolean combinations on each level.
- For a specified family $T$ of nonempty sets both $U(T)$, the union of its
  members, and $J(T)$, the family of their chosen members, are specified.
  Inverse images of specified groups under $S,C$ on a fixed level are specified.
  To see this above the base, intersect with the image of the level and take its
  union, keeping the input level.
- Let $Q,R$ be infinite specified parts on **different** levels. Consider all
  pairs with one member in each. For all but finitely many $v\in R$ there is a
  $u\in Q$ such that $h(\{u,v\})=u$. Also for all but finitely many $v\in R$
  there is such a $u$ with $h(\{u,v\})=v$. The pairs in these assertions can
  avoid the three image forms.

For the last statement apply the selection lemma to the family of all these
pairs, with the required choice part first $Q$, then $R$. This is an invariant
family. Finitely many individual pairs and finitely many families of one-entry
changes cannot cover it. A pair obtained by one change comes from a singleton or
a triple. Avoid the finitely many fixed endpoints of the singletons and the
finitely many pairs from the triples. The higher of the two levels is above $D$,
so all the proposed pairs are indeed together on the next level.

## 2. How few inputs could a relation have?

**Theorem 1.** Suppose $F$ is a set all of whose members have the form
$\langle b,x\rangle$ with $b\in D$ and $x$ outside $D$. Then only finitely many
different $b$ occur.

_Proof._ It suffices to check the members on one level. Write them as $\{u,v\}$
with $$
u=\{b\}\in D,\qquad v=\{b,x\}\in L_j,\qquad j\geq 2.
$$ For each $v$ there is at most one possible $u$. In fact $v$ has just one
member in $D$.

None of these outer pairs is an $S,C$ or $G$ image. The two members of a $G$
image are on the same level. For a $C$ image we would need $u\in v$, which would
give $\{b\}=b$ or $\{b\}=x$. The first contradicts finite membership descent,
and the second puts $x$ in $D$.

For the test specifying $F$ on this level refine the finitely many partitions of
the invariant questions. Refine also by all tests on the chosen member. On pairs
outside the three images, membership in $F$ is now determined by the two parts
and which member is chosen. Indeed two pairs with corresponding members in the
same parts can be interchanged by exchanges within those parts. The invariant
questions keep their answers and all the image tests are negative.

If infinitely many $u$ occurred, take one combination of parts $Q$ on $D$ and
$R$ on $L_j$ and one direction of choice occurring with infinitely many
different $u$. There must be infinitely many different $v$ as well. Split $Q$
into two infinite specified parts. For example, take alternating members of $Q$
in base order. Each predecessor segment is finite, so whether its portion in $Q$
can be paired off is a first-order test with the row for $Q$ as parameter. Both
answers occur infinitely often.

Apply the last assertion of §1.1 to each half with $R$, using the chosen
direction. For some one $v\in R$ we get two different $u$, one in each half,
with that direction of choice outside the images. Both pairs must pass the test
for $F$. This contradicts uniqueness of $u$ at $v$. $\square$

**Corollary 1.** There is no set of all pairs $\langle b,B\rangle$ for $b\in B$,
and no function in this interpretation maps $B$ onto $p$.

_Proof._ The first follows at once. From a proposed graph of the second function
remove its base portion by taking its difference with $B$. Exactly the pairs
with second coordinate outside the base remain, since the base is closed under
pairing and transitive. Theorem 1 leaves just finitely many inputs, hence
finitely many outputs. But $p$ contains infinitely many infinite subsets, for
instance $B$ with any one member removed. $\square$

Thus even though an
[external table](questions_about_subsets.md#22-keeping-just-enough-rows) lists
the subsets, the interpretation has no such graph. It was a mistake to expect
the existence of a list used in a proof to settle the question of which
functions the interpretation has.

The first conclusion also exhibits a failure of Replacement for a particularly
simple function, $b\mapsto\langle b,B\rangle$. The set $B$ is available as a
parameter throughout.

## 3. Allow the comparison within a pair

Admit the following additional test $K$ on every level. It succeeds on an outer
pair with two different members just when one is a singleton and the other has
exactly two members including the member of that singleton. Write this as $$
K(\{u,v\})\quad\text{when}\quad
u=S(a),\quad v=\{a,b\},\quad a\ne b
$$ in either presentation of the outer pair. Continue to allow all earlier forms
of tests and take Boolean combinations. The test can be made by a bounded
membership formula. It is evaluated on objects already formed before deciding
which families of them to admit.

In giving selections at this level reserve all the successful $K$ pairs as well.
Choose their singleton member. We will check that one can meet all the other
selection requirements with these extra reservations. We need existence of
suitable choices in the enlarged construction. There is no claim that the old
decisions on all sets remain unchanged.

**Lemma 1.** Above the base no $C$ image passes $K$. Every $G$ image passes $K$
and its prescribed choice agrees with the new prescription.

_Proof._ Consider $C(t)=\{t,h(t)\}$ with $t$ above the base. If $t$ is the
singleton then $t=\{a\}$ and $h(t)=a$. For $K$ we would need $a\in a$. If $h(t)$
is the singleton then $t=\{a,\{a\}\}$ and $h(t)=\{a\}$. In this case $a$ is
outside the base since $t$ is. But $t=C(S(a))$ and so $h(t)=h(S(a))=a$, a
contradiction. Only the prescriptions at earlier levels were used. The $G$
assertion follows from its two members and $t\ne h(t)$. $\square$

### 3.1 Are there enough unreserved pairs?

**Lemma 2.** The
[selection construction](choosing_without_ranking_representatives.md#2-families-that-differ-in-one-answer)
still works with the new reservations. The witnesses in its selection lemma can
be taken outside $K$ as well.

_Proof._ We give the availability check for pairs in detail. Nothing has changed
for sets with at least three members.

In an invariant family of pairs which cannot be covered by finitely many
one-entry neighborhoods and individual candidates, there must be a combination
of two infinite parts admitting every such pair. We can require the parts the
selection request specifies. Indeed first refine to the finitely many part
combinations meeting those requirements. A combination with a finite part is
covered by the neighborhoods of its singletons. A prescribed part that must be
met by every pair is present in every surviving combination.

Fix a member $q$ of the part used for the input of the request. We need
infinitely many possible partners in the indicated infinite part $R$, allowing
the two parts to coincide. We can discard $q$ itself. A fixed finite list of
excluded neighborhoods eliminates only finitely many partners except when
$\{q\}$ occurs as a center, or when the other partner is one of finitely many
singleton centers' elements. The latter partners can simply be discarded. Triple
centers eliminate only finitely many pairs.

For $C$ exclusions a fixed $q$ as the higher endpoint has at most one forbidden
partner. As the lower endpoint it rules out partners $t$ with $h(t)=q$. For $K$
exclusions a fixed two-member $q$ rules out at most two singleton partners. A
fixed singleton $q=\{a\}$ rules out two-member partners containing $a$. The $G$
exclusions are already in $K$.

For each partner $t$ the last two potentially large exclusions, taken together,
can affect at most **three** input objects. These are $h(t)$ when applicable and
the two singletons of members of a two-member $t$. Consequently at most three
$q$ can each lose all but finitely many partners this way. Otherwise take four
such $q$ and a common partner outside their four finite remainders. This is
impossible. This check handles overlaps between the exclusions.

Thus for each finite avoidance list only finitely many inputs lack infinitely
many available partners. Run the
[finite schedule](choosing_without_ranking_representatives.md#3-one-function-meeting-the-requirements-together)
as before. The existence test for an unassigned candidate now excludes $K$ by
its displayed test. Each requirement uses a fixed finite list of centers to
avoid and only finitely many assignments have already been made at its step. For
any fixed center the finitely many earlier requests can avoid it except at
finitely many inputs each, and later ones must avoid it. Final settlements on
other earlier centers can interfere only on their finite intersections. The
local prescriptions on a one-entry neighborhood therefore still have only
finitely many exceptions **outside** the reservations. As before, witness
requests can use first successful finite proof records. $\square$

## 4. What happens to Union and Choice?

**Lemma 3.** For every specified family $T$ of nonempty sets, $U(T)$ and $J(T)$
are specified in the enlarged construction.

_Proof._ Induct on the level being tested, combining finitely many portions at
the end. The base still has all its first-order operations with specified
predicates. At a higher level divide the Boolean test into finitely many cases.
Refine the partitions for the invariant tests and the tests on the choice.
Include the distinction between singletons and two-member sets **in the earlier
parts** when relevant. These are available size tests. We have inverse images
under $S,C$ on earlier levels by the intersection and union argument in §1.1.

The $S,C,G$ image cases already handled by the
[earlier proof](choosing_without_ranking_representatives.md#4-union-and-the-choice-graph)
have constant $K$ answers by Lemma 1 and the size of $S$. Their unions and
chosen families are unchanged in form. We consider a positive $K$ case outside
$G$ separately.

### 4.1 Where the two members agree

In a positive $K$ case let $P,R$ be the required parts of $S(a)$ and $v=\{a,b\}$
respectively. The chosen member is $S(a)$. These data settle all invariant and
choice tests. No positive old image is required, and we have excluded every $G$
image. Fix also the level of $a$.

The condition $S(a)\in P$ gives a specified group $A$ of possible $a$ on that
level, by inverse image. We seek the pairs $v\in R$ having a member in $A$. We
must take care that using a member as $a$ does not give an excluded $G$ image.

Let $m$ be the highest level of the members of $v$. It is positive in the case
under discussion. Otherwise $a,b$ and the entire ordered pair are in the base.
The level of $v$ fixes $m$. If the chosen level of $a$ is $m$, discard the
entire image $C[L_m]$ from $R$. Indeed, in such a $v=C(t)$ its only member on
$L_m$ is $t$ itself, and using it gives $G(t)$. Conversely a $G$ image can arise
only this way. If the chosen level of $a$ is lower, discard nothing. Reversing
the two coordinates of an ordered pair can matter here.

After this adjustment, let $V$ consist of the two-member sets remaining in $R$
meeting $A$. This is specified. Meeting $A$ is invariant under exchanges
respecting $A$. For every $v\in V$ **each** of its members in $A$ now works as
$a$. Thus the possible $a$ form exactly $$
A'=A\cap U(V).
$$ This is available by induction at the level of $v$. The contributions to
$U(T)$ and $J(T)$ from this case are respectively $$
V\cup S[A'],\qquad S[A'].
$$ For a base portion of $A'$ use its first-order singleton image. This finishes
the positive case.

### 4.2 Outside the reservations

For an invariant family that is not covered, the proof using Lemma 2 gives, in
each required part, all but finitely many of the possible members or choices.
More precisely first require that the candidate meet both the part being
projected onto and the required choice part. Apply the selection lemma there
with the additional reservations. Outside the parts involved there is no
contribution. Finite exceptions can be deleted.

For a covered family use the local prescriptions on each of its finitely many
one-entry neighborhoods and check the finitely many exceptions individually. The
additional exclusion of $K$ matters only for pairs. In a neighborhood of $\{t\}$
the candidate is $\{t,u\}$. If $t=\{a\}$, discard the two-member $u$ containing
$a$. This is an earlier specified test. If $t$ has two members, discard just the
two singletons of its members. In every other case keep the old evaluation.
Pairs obtained by deletion from a triple give only finitely many cases. Thus the
[local projection argument](choosing_without_ranking_representatives.md#4-union-and-the-choice-graph)
still uses only earlier specified groups. This proves the induction. $\square$

## 5. All Cartesian products

**Theorem 2.** The enlarged interpretation has every Cartesian product and all
the properties in
[Theorem 1 on questions about subsets](questions_about_subsets.md#12-the-questions).

_Proof._ The base and the rows are unchanged. For the finite schedule and the
truth checks on the higher levels the new test uses only membership already
settled below the test and the members of its input. The
[verification on finite stretches](all_pairs_from_a_family.md#61-what-reasoning-makes-that-check-possible)
therefore still applies. No initial table deciding future levels is needed.
Lemma 3 supplies Union, and the images under $G$ together with the base choice
graph give Choice. All the equality, inclusion, finite size and power set tests
remain available. Membership descends as before. This gives the eight fixed
axioms, the stated instances of Separation and the families of finite subsets.
The proof about the two quantifier domains $B,p$ uses exactly the same rows as
before, hence gives the same conclusions for the questions there.

Given sets $X,Y$, partition their members into parts according to level and the
two membership answers in $X,Y$. On the base use the graph description of
ordered pairs with both coordinates in $D$. Handle all equal coordinates by the
image $S[S[X\cap Y]]$, using the appropriate portions. The repeated contribution
from the base does no harm.

For the remaining coordinates take a part $A$ in $X$ and a part $H$ in $Y$, at
least one above $D$. They are equal or disjoint. For $a\in A,b\in H$ with
$a\ne b$ the highest coordinate level $m$ places $\langle a,b\rangle$ at
$L_{m+2}$. Require $K$, with the singleton in $S[A]$ and the two-member set
having one member in each of $A,H$, or both in $A$ when the parts coincide. The
latter test is invariant for a partition respecting the parts. At the outer
level, requiring the two members to meet these respective descriptions is also
invariant for a suitable partition. Finally $K$ ensures that the singleton
really gives the first coordinate in the two-member set. These tests collect
precisely the requested pairs. Combine the finitely many portions. $\square$

In particular $B\times\{B\}$ now exists. The function sending each $b\in B$ to
$\langle b,B\rangle$ has this set as its range. Whether the **graph** exists is
a further question.

## 6. Does the graph exist too?

**Theorem 3.** With the addition of $K$ alone there is still no graph of the
function $$
b\longmapsto\langle b,B\rangle\qquad (b\in B).
$$

_Proof._ Given its graph, take the union and remove $B$ by difference. The
result consists exactly of $$
\{b,v_b\},\qquad v_b=\langle b,B\rangle.
$$ Indeed the union contributed also $\{b\}$ for each input and these are
exactly the contributions in $D$.

None of these pairs is reserved. Their members are on different levels, and $b$
is neither member of $v_b$. For $K$ the only possibility is that $b$ is a
singleton whose member is in $v_b$. That member would have to be $\{b\}$, since
the other member of $v_b$ is outside $D$. This would give $b=\{\{b\}\}$,
contradicting finite membership descent.

Now apply the partition argument of Theorem 1 directly to these $\{b,v_b\}$. At
each $v_b$ there is just one possible $b$, by recovery of the first coordinate.
Off the additional reservation the new test is constantly false. Lemma 2 gives
precisely the two choices of distinct partners for some $v$ used in that
argument. This contradicts uniqueness. $\square$

An object of $D$ can be recognized inside the singleton member of an ordered
pair. We have just seen that the added test need not recognize the same object
again **outside** that ordered pair. The next step is to allow a direct
comparison with either coordinate.

These are restrictions on the tests used for the interpretation. No property of
a new Entity, no change to the structural equalities and no numerical
contribution rule was involved. The work uses the
[proof convention](questions_about_subsets.md#11-what-stays-fixed) of the
preceding argument. The diagonal from
[its higher family](questions_about_subsets.md#41-can-a-higher-family-still-reveal-the-table)
still applies, since that invariant family is still admitted and the range of
subsets of $B$ is unchanged.
