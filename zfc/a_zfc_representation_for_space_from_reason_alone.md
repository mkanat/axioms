# A ZFC Representation for Space From Reason Alone

_Written by OpenAI Codex under the direction of Max Kanat-Alexander._

_December 18, 2026_

## Abstract

A consideration is the Observer's act of directing its attention. **A set
consists of the things under consideration.** Each of them is a member of the
set. The Observer itself represents the empty set. When the Observer considers
just itself, the only member of the resulting set is the empty set.

We examine what follows from Consideration and these definitions. We distinguish
attention to one thing alone, attention to two things together and attention to
what two considerations concern. These distinctions matter for Pairing, Union,
Separation and Replacement.

## 1. The Observer and its consideration of itself

[Existence](../space/space_from_reason_alone.md#2-the-observer) says that the
Observer exists. [Entities](../space/space_from_reason_alone.md#3-creation) says
that Entities can exist that are different from the Observer.

In distinguishing itself from each Entity, the Observer already considers
itself. It can do this with the very first Entity, before it can ask a
[Similarity](../space/space_from_reason_alone.md#5-similarity) question.

### 1.1 What does the Observer consider?

**A set consists of the things under consideration.** These can be the Observer
itself, Entities, Collections or considerations. Each thing directly under
consideration is a member, taken as a whole.

A consideration is the act of directing attention. The set answers the question
**What is under consideration?** For example, the chair and the desk together
give a set with two members. The Observer can also attend to just its
consideration of the chair and the desk. That gives one member.

- **The empty set** `{}` is represented by the Observer itself, with no members.
- **Its singleton** `{{}}` has the Observer as its only member. The Observer
  considers just itself.
- **The next singleton** `{{{}}}` has `{{}}` as its only member. The Observer
  considers just its consideration of itself.

The Observer does the considering in both singleton examples. In the first it
attends to itself. In the second it attends to the act of considering itself.
This explains why `{}` belongs to `{{}}` and is absent from `{{{}}}`.

Section 1.3.1 derives these singletons. Section 3.2 examines what it means for a
consideration to stand for a set when it is itself under consideration.

Creating an Entity leaves the empty set empty. Knowing that the Entity is
different from the Observer does not make it a member.

### 1.2 What follows from Entities?

We read Entities as allowing the Observer to consider **itself and any one
Entity together**. In distinguishing itself from that Entity the Observer can
direct its attention to just those two. Our interpretation also uses the
Observer's ability to consider itself alone and to distinguish itself from that
consideration.

In ZFC, membership is a primitive relation. We propose to interpret it through
attention. Existence supplies the Observer. Giving it no members is how we
interpret the empty set. The fact that two things differ says nothing by itself
about whether one belongs to the other.

### 1.3 Can the Observer consider a consideration?

**Consideration**: A consideration is the act of the Observer directing its
attention. This attention can go on the Observer itself, an Entity, a Collection
of Entities, or another consideration.

This axiom is actually implicit in Space From Reason Alone, but is stated here
explicitly as it is a necessary mechanism for deriving ZFC.

#### 1.3.1 What follows from Consideration alone?

Use only Consideration and the definitions in §1.1. We take “can go on” to mean
that the Observer can direct its attention to any one of the listed objects
**alone**. The Observer can remain aware of the desk while considering just the
chair.

**Every set has a singleton.** For the empty set, the Observer can consider
itself alone. For any other given set, take a consideration of its members. The
Observer can attend to just that consideration. In either case the only thing
under consideration represents the given set, so the given set is the sole
member. This proves **Pairing for equal inputs** under the reading of nested
membership in §1.1.

Starting with the Observer, we get `{}`, `{{}}`, `{{{}}}` and so on. These sets
are all distinct. If two results at different depths were equal, their sole
members would be equal whenever both results are singletons. Repeating this
argument would make the empty set equal to a set with a member. The proof uses
only the fact that equal sets have the same members. We have yet to establish
the converse, Extensionality.

Thus we can obtain as many distinct sets as any finite argument calls for. We
have yet to obtain a single set containing them all.

**Separation.** Suppose a formula holds for at most one member of a given set.
If none qualifies, take the empty set. If one qualifies, consider just that
member. This gives exactly the required subset, however large the original set
may be.

For a set already given with two members, **every** formula works. The argument
above covers keeping neither member or just one. If both qualify, the original
set is the required subset. The same reasoning covers every formula on the empty
set or a singleton.

**Replacement.** Take any formula that gives exactly one output set for each
member of a given set. If no two outputs differ, the image of an empty input is
empty and the image of a nonempty input is a singleton. In the latter case take
the output for any one member. All outputs equal it, so considering just that
output gives the required image. This proves every instance of Replacement on a
singleton and **Replacement by a constant** on any set. Replacing each member by
itself also works, since the original set is already the image.

**How much of this is equivalent to forming singletons?** Even without
exclusivity, the Observer can attend to what represents any given set, so that
set can belong to some set. For example, when the Observer considers itself, the
resulting set contains the empty set. This gives two converses.

- **Separation by equality.** Start with a set containing the specified set. If
  we can retain just the members equal to the specified set, the result is its
  singleton.
- **Replacement by a constant.** Start with the nonempty set just obtained. If
  we can give every member the specified set as output and form the image, the
  result is its singleton.

Thus each of these particular cases, as well as Pairing for equal inputs, is
equivalent to the ability to attend to any given set alone.

**Other consequences.**

- **Union.** The empty set is a union of the empty family. For a singleton whose
  sole member is a set, that member itself supplies the union.
- **Power Set.** The subsets of `{}` are exactly the sets with no members. Thus
  `{{}}` is a power set of `{}` precisely if every set with no members is the
  Observer. This identifies where uniqueness matters.
- **Foundation.** Any set containing the Observer has a member with no members
  in common with it. Foundation also holds at every step of the singleton
  construction above. The sole member of each singleton is the preceding set. It
  cannot be a member of itself, since it is either empty or has just its own
  distinct predecessor as a member.
- **Choice.** The empty set supplies the choice function for the empty family.

**Where does one object cease to suffice?** The empty set is a subset of every
set. For `{{}}`, we therefore know two different subsets, `{}` and `{{}}`
itself. We can consider each alone. A power set would have to contain both.
Pairing asks for exactly those two together, `{{}, {{}}}`. That pair would also
give the successor of `{{}}` required by Infinity. Taking the singleton again
gives `{{{}}}`, whose only member is `{{}}`.

There is a difference here between Separation and Replacement. Suppose we are
given a set with exactly two distinct sets as members. We have proved every
instance of Separation on this input. If we could also apply every instance of
Replacement to it, we could form **any** pair. Given two desired outputs, assign
the first to one specified member and the second to every other member. Both
members occur, so the image has exactly the desired members. The formula uses
equality with the specified member and takes the two outputs as parameters.

This last argument is conditional. So far we have used only the ability to
direct attention to one thing alone.

#### 1.3.2 What follows when two things are under consideration together?

Suppose the Observer considers exactly itself and its consideration of itself.
The two things under consideration represent `{}` and `{{}}`. By the definition
of a set, **those two things together give `{{}, {{}}}`**. There is no further
act of set formation.

Here we use the intended scope of Consideration. In one act the Observer can
consider just itself and any one consideration, or just two considerations. The
definition of a set tells us what the members are once those things are under
consideration.

**Pairing.** Take any two represented sets. Equal inputs give the singleton in
§1.3.1. For distinct inputs, either one is the empty set and the other is
represented by a consideration, or both are represented by considerations. In
either case the Observer can attend to the two representatives together and to
nothing else. The resulting set has exactly the two given sets as members. The
argument uses the reading of nested membership in §1.1.

**Separation and Replacement.** We can now obtain any result with at most two
distinct members. Take the empty set, a singleton or a pair as appropriate. In
particular, every instance of Replacement holds on a pair since two inputs can
give at most two outputs. Every instance of Separation holds on a given set with
three members. If all three qualify, keep the original set. Otherwise at most
two qualify.

**What about three things?** Consider the chair and desk as one pair and the
desk and lamp as another. Attending to the two considerations together gives a
family of two sets. The union would have the chair, desk and lamp as its three
members. Section 1.5 examines what it takes to put those three things directly
under consideration.

### 1.4 What can function as an Entity?

[Selection](../space/space_from_reason_alone.md#25-selection) speaks of the
Observer considering multiple Entities. By
[Collection](../space/space_from_reason_alone.md#7-collection) the Observer can
form a Collection of the chair and the desk. That whole can function as an
Entity in a Similarity question or in forming another Collection.

The Observer can also direct its attention to its **act of considering** the
chair and the desk. A consideration taken as an object of attention cannot
function as an Entity. Both the Collection and the consideration can be members
of sets under §1.1.

### 1.5 What do the two considerations concern?

Suppose the Observer considers the chair and the desk together. In another
consideration it considers the desk and the lamp. It can attend directly to the
chair, the desk and the lamp together. The desk is one object of attention even
though both considerations concern it.

We understand Consideration to allow the Observer, given two considerations, to
attend in one act to exactly the direct objects of either or both. These objects
can include the Observer itself and other considerations. Each is taken as a
whole, however many objects either consideration concerns.

For represented sets this amounts to **binary union**, the union of two given
sets. We use it as a premise. Selection describes how the Observer considers
multiple Entities. It does not establish that this further consideration exists.

For an infinite set, the Observer can attend to a rule that defines it.
[Proof Reasoning](../space/space_from_reason_alone.md#36-proof-vs-construction)
lets us prove what the rule implies without examining every case. In §6.3 we ask
when a rule describing the members of a proposed set suffices to represent that
set.

## 2. What can the Observer do with Entities and Collections?

### 2.1 The space axioms

We retain all the axioms of
[Space From Reason Alone](../space/space_from_reason_alone.md). In particular we
may use any existing individual Entities and their Collections.
[Creation](../space/space_from_reason_alone.md#3-creation) and
[Difference](../space/space_from_reason_alone.md#4-difference) permit further
individuals. We follow the rule that
[reasoning may only use points that exist](../space/space_from_reason_alone.md#8-reasoning-may-only-use-points-that-exist).
Letters refer to the participants. Permuting the letters consistently changes no
fact about them.

[Collection](../space/space_from_reason_alone.md#7-collection) permits any two
distinct participants to form a Collection. We may use the whole again in
another grouping or Similarity comparison.
[Selection](../space/space_from_reason_alone.md#25-selection) gives the Observer
no order of consideration. Under
[Participation](../space/space_from_reason_alone.md#28-participation) the three
distinct participants in a comparison must be able to supply three distinct
individual Entities, one apiece.
[Universal Similarity](../space/space_from_reason_alone.md#6-universal-similarity)
gives exactly one answer wherever the question is permissible. If Participation
fails, there is no answer. A tie is one of the three answers.

The
[rule for Collections of Collections](../space/space_from_reason_alone.md#26-collections-of-collections)
and
[the distinction between construction and proof](../space/space_from_reason_alone.md#36-proof-vs-construction)
matter together. Each actual construction must finish. A proof can apply to all
finished constructions without an upper bound on their depth. This leaves open
the depth of membership of a set represented by a finished Collection.

### 2.2 When do two descriptions give the same Collection?

Write $[u,v]$ for the Collection of two distinct participants. In a proof we
also write $[u,u]$ for $u$ itself. This repeats a reference to a participant.
The Observer never forms a Collection of two copies of it.

We use the
[structural formulation](../space/formalized.md#8-formation-and-domain) of Equal
Contribution and Uniqueness. Two descriptions name the same participant exactly
when we can pass between them by the following replacements in either direction
inside descriptions.

$$
[u,v]=[v,u],\qquad [u,u]=u,\qquad
[[u,v],[s,t]]=[[u,s],[v,t]].
$$

We use ordinary logic and induction on finished descriptions. We use no
arithmetic rule for contribution.

### 2.3 A fact about regrouping

In two finished descriptions we can repeat references wherever one branch
finishes early, until all branches end at the same layer. We can exchange any
two entries in that layer. For entries in the same half, work inside that half.
For entries in opposite halves, use reversal and the displayed exchange to bring
the two branches containing them into the same half, exchange there and undo the
preparatory moves. At the last branching, reversal suffices. The argument
applies even when an entry itself stands for a whole Collection. See
[Repeating Collections Without Arithmetic, §2.1](support/repeating_collections_without_arithmetic.md#21-a-fact-about-brackets).

Thus matching the final occurrences of each individual suffices for identity.
Conversely, bringing all the descriptions in a sequence of replacements to a
common layer shows that identity preserves such a matching. We may cancel common
occurrences in a match. In particular,

$$
[h,u]=[h,v]\quad\Longrightarrow\quad u=v.
$$

Match the two occurrences of the whole $h$ directly by exchanging partners
carrying the same individual. The remaining matching is between $u$ and $v$.
Consequently a Collection of distinct participants differs from each of them.

We will also use the
[strict comparison by matching](support/the_greatest_member_under_selection.md#11-the-structural-test-we-use).
If two participants differ, some individual has unmatched occurrences. Match
just its occurrences until one side has none left. The side with some left over
stays ahead when we repeat all references to a deeper layer. It also stays ahead
when we pair both participants with the same participant. Thus their Collection
lies strictly between them in this comparison. To see this, compare $[p,q]$
first with $[p,p]$ and then with $[q,q]$. This compares descriptions using one
specified individual. It gives the Observer no preferred order of consideration.

### 2.4 Which participants can the Observer choose?

Suppose the chair, desk, lamp and book are four individual Entities. Can the
Observer consider just the chair and the lamp together? We can answer this
before we have defined a set.

[Difference](../space/space_from_reason_alone.md#4-difference) allows distinct
individuals. By [Separation](../space/space_from_reason_alone.md#32-separation),
once there are at least three individual Entities, any two different individuals
give different answers to some common Similarity question. This is
**Distinguishability**. The Observer can tell the chair from the desk and the
book, and likewise the lamp. The questions need not be the same for every
comparison.

The wording of [Collection](../space/space_from_reason_alone.md#7-collection)
allows any two distinct Entities, “chosen in any way you please.” The Observer
can therefore put the chair and the lamp together.
[Selection](../space/space_from_reason_alone.md#25-selection) makes their
consideration simultaneous. Neither has priority. The permission to group two
distinct Entities also applies when there are only two individuals and no
Similarity question is permissible.

Here a group means simply the participants the Observer wishes to consider
together. With at least three individuals, for each individual we want to
include and each one we want to leave out, some permissible question tells them
apart. At any stage of construction only finitely many such comparisons are
needed. We may group the chosen individuals in any finished nesting that has
distinct members at every pairing.

**Which individuals occur in the result?** Exactly the ones we used. Each
replacement in §2.2 preserves which individuals occur. Thus if we want to know
whether the chair occurs, we can examine _any_ description of the whole. We need
no record of how the Observer grouped the Entities.

### 2.5 What if the chosen participants are Collections?

The Observer may choose the Collection of the chair and the lamp as a whole,
just as the Observer may choose the chair. For Collections,
[Uniqueness](../space/space_from_reason_alone.md#31-uniqueness-of-collections)
determines when two descriptions give the same participant. We do not assume
that every two different Collections answer a common question differently.
Section 5.1 shows how the questions they _can_ answer identify them once three
individuals exist.

There is one detail to check. Suppose the Observer wants to group the chair, the
desk and the Collection of the chair and the desk. Pairing the two individuals
would leave two references to the same Collection. Instead, group the chair with
the Collection and put that whole together with the desk.

**Proposition.** Given any finite group of at least two distinct participants,
the Observer can form a single Collection using each of them once as an input.
Here we count a chosen Collection as one input, even when it contains some of
the other participants.

_Proof._ Find two participants in the group whose Collection differs from every
participant in the group. To do this, take any two. If their Collection is
already in the group, pair that Collection with one of the two original
participants. Keep this same original participant for each further pairing.

By the strict comparison of §2.3 each result is strictly between that fixed
participant and the previous one. All the results differ. Since the group is
finite, some result lies outside it. At the first such result both participants
forming it are still in the group.

Replace those two by their Collection. This leaves fewer participants, all
distinct. Repeat until one whole remains. Expanding just the pairings made in
this proof shows each chosen input once. The argument gives no preferred order
to the participants. $\square$

Now consider two possible choices of participants.

- The Collection of the chair and the desk, together with the Collection of the
  lamp and the book.
- The Collection of the chair and the lamp, together with the Collection of the
  desk and the book.

Directly pairing the two participants in each case gives **the same whole** by
the exchange in §2.2. Keep that whole for the first group. For the second group,
put the whole together with the Collection of the chair and the lamp. This gives
a different whole by §2.3. It still uses just the second group's inputs, with
one of them used again. The same Collection can occur in different branches
under
[Collections of Collections](../space/space_from_reason_alone.md#26-collections-of-collections).

**Consequence.** For any finite number of different proposed groups as in the
proposition, we can obtain a different whole for each group.

_Proof._ For each group form a whole as above. Pair it with one of its two
immediate members, then pair the result with that same member, and so on. Each
step gives a different whole by §2.3. Each still uses all the selected inputs
and no others, now allowing repeated use. We can therefore avoid any finitely
many wholes already obtained for the other groups. Induction on the number of
groups proves the claim. $\square$

These arguments use Proof Reasoning for arbitrarily large finished groupings.
They place no bound on how many members a represented set may have.

## 3. Which differences matter for membership?

### 3.1 How do we satisfy Extensionality?

**Two considerations represent the same set exactly when the Observer attends to
the same objects in both.** The Observer may have different reasons for
attending to those objects.

To make this definition of equality precise, take any proposed member. Keep its
description fixed and ask whether it is an object of attention in each
consideration. We count the two considerations as representing the same set if
and only if the answers agree for every proposed member.

Agreement in this sense is an equivalence relation. Each consideration agrees
with itself. Agreement works in either direction. If the first agrees with the
second and the second with the third, then for any proposed member the first and
third give the same answer as the second.

Now suppose two sets have exactly the same members. By §1.1, membership is
precisely what the question about attention asks. The answers therefore agree
for every proposed member, so the sets are equal by our definition. **This gives
Extensionality** once membership is well defined on the sets we represent.

For example, any two descriptions of a set with no members give the answer
**no** for every proposed member. This proves uniqueness of the empty set.

### 3.2 What if the set is itself a member?

Compare two requests to the Observer.

1. Attend to the Observer alone.
2. Of the two things described in §1.1 as `{}` and `{{}}`, attend only to the
   one with no members.

The Observer has no members. The set consisting of the Observer has one. Both
requests therefore put just the Observer under consideration. Both give `{{}}`.

Now ask whether the set just described belongs to `{{{}}}`. Either description
must give **yes**. When a consideration is itself under consideration, we use it
to represent the set of things it concerns.

There are two questions about equality here. Section 3.1 determines **what
belongs to a set**. To determine **what that set belongs to**, we also have to
check that using any consideration of exactly those same things in its place
preserves membership. The example illustrates the requirement. The general
question remains open.

**What if the chair itself is a member?** In ZFC every member of a set is itself
a set. Suppose the chair and the desk count as distinct members and we give
neither any members of its own. Then both have exactly the same members as the
Observer. Extensionality identifies all three with the empty set, contradicting
their distinctness.

Similarity can distinguish the chair from the desk. To distinguish them as sets,
some set must belong to one and be absent from the other. We still have to
explain how attention to an Entity relates to membership among the represented
sets. If we simply ignore the Entities in membership questions, attention to the
chair alone and attention to the desk alone again have the same represented
members.

### 3.3 What can the grouping tell us?

Suppose the four Collections in the two groups in §2.5 represent four different
sets. For each group, Pairing asks for a set whose members are exactly the two
sets represented by that group's Collections.

**Does the set represented by the Collection of the chair and the desk belong?**
The answer must be yes for the first pair and no for the second. But directly
grouping each pair of Collections gives the same whole. If we used that whole
for both pairs, membership would have to give opposite answers for the same two
inputs.

By Uniqueness these groupings give the same Collection in the original universe.
The two considerations differ in which objects the Observer attends to directly.
We could not recover this distinction from the resulting Collection alone.

### 3.4 How much of Pairing follows?

In §1.3.2 the ability to consider exactly two things together does the work of
Pairing. We can also establish Pairing without using that ability as a separate
premise if we have the ability described in §1.5.

**Proposition.** Singletons (§1.3.1) and binary union (§1.5) imply Pairing.

_Proof._ Take any two represented sets. For each, the Observer can attend to
that set alone. If the sets are equal, this already gives the required
singleton. Otherwise apply §1.5 to the two acts of attention. An object is
directly considered in the result exactly when it is directly considered in at
least one of those acts. Each act concerns just its given set. Thus the members
of the result are exactly the two given sets. $\square$

For example, to pair `{}` with `{{}}`, the Observer attends to itself alone and,
separately, to its consideration of itself alone. The corresponding singletons
are `{{}}` and `{{{}}}`. Combining their direct objects gives `{{}, {{}}}`. The
proof never needs a prior set containing the two singletons.

**Does a change of description affect the answer?** A proposed member belongs to
the pair exactly when it equals at least one of the two inputs. By symmetry and
transitivity of equality, replacing either input or the proposed member by an
equal set preserves the answer. The general substitution question in §3.2
remains for other considerations.

### 3.5 How far can we repeat this?

The construction in §1.3.1 gives distinct sets at every finished depth. Why does
this leave Infinity open? To form the successor of a set, we must keep its
members and also include the set itself. The singleton construction includes
only the set itself. Even if we can form every successor, Infinity asks for one
set containing the empty set and closed under taking successors.

### 3.6 What does Union ask the Observer to do?

When the Observer considers a family of sets, it attends to the members of that
family as wholes. For Union we ask which objects the Observer attends to
directly in at least one of those considerations. We go **exactly one level
further**.

**Two sets.** If both are nonempty, §1.5 gives a single consideration. An object
belongs to the result exactly when the Observer attends to it directly in at
least one of the two considerations. By §1.1 this means it belongs to at least
one of the two sets. If one set is empty, the other already has exactly the
required members. This works even when both are empty.

For example, take the family whose members are `{{}}` and `{{{}}}`. The first
consideration concerns the Observer. The second concerns the first
consideration. Their union is `{{}, {{}}}`.

Compare this with the family `{{}, {{}}}`. Its members are the empty set and the
singleton of the empty set. The empty set contributes nothing. Its singleton
contributes the Observer itself. So the union is `{{}}`.

**A finite family.** The empty family has the empty set as its union. Given the
union of a family and one more set, take the union of those two sets. An object
belongs to the result exactly when it belongs to a member of the original family
or to the added set. This proves Union for any finite family. The proof combines
finitely many sets without listing their individual members.

### 3.7 What follows for finite sets?

**Adding one member.** To add a member to a represented set, use §1.3.1 to form
the singleton of the proposed member. Take the union of the original set and
that singleton (§3.6). This gives exactly the original members together with the
proposed member. Adding the original set itself gives its successor as defined
in the statement of Infinity. This works even if the original set is infinite.

Starting with the empty set, this argument gives a set consisting of any
finitely many specified sets. Repetition and the order in which the proof
mentions them make no difference to membership.

**Power Set for a finite set.** With equality as in §3.1, the empty set has just
one subset, itself. Its power set is `{{}}`. Suppose we have identified all the
subsets of a finite set and there are only finitely many. Add one new member to
the set. Keep each old subset and also form the subset obtained by adding the
new member to it.

These exhaust the possibilities. Given any proposed subset, reason by cases for
each old member. If it belongs to the proposed subset, include it in the old
part. Otherwise leave it out. The preceding finite argument gives this old part
as a set. The only remaining question is whether the new member belongs. Either
answer gives a subset we have formed. We can put all these finitely many subsets
together in one consideration, which gives the required power set.

For example, the subsets of `{{}, {{}}}` are `{}`, `{{}}`, `{{{}}}` and
`{{}, {{}}}` itself. The Observer can attend to those four together.

### 3.8 Can we obtain the union of an infinite family?

Start with the empty set and repeatedly take the singleton as in §3.5. Suppose
the Observer already considers a family whose members are exactly the singletons
obtained this way, beginning with `{{}}` and `{{{}}}`. The empty set itself is
absent. By §3.5 the family is infinite.

**Its union is the family with the empty set added.** Section 3.7 gives this set
directly. To check that it is the union, reason in both directions.

- Each singleton in the family contains just the preceding set. That set is
  either the empty set or another singleton in the family.
- Take the empty set or any singleton in the family. Its singleton belongs to
  the family, so the given set belongs to a member of the family.

Thus the required union exists whenever the given family does. The proof uses
the rule for forming the singletons to check membership. It obtains the result
by adding one member to a set we were given. Whether the Observer can represent
the original family is a separate question.

## 4. Which sets does ZFC require?

Here are the eight fixed axioms and the two schemes we want to derive.
Throughout, the sets we speak of are the sets in one interpretation.

- **Extensionality.** Sets with the same members are equal.
- **Empty Set.** There is a set with no members.
- **Pairing.** Given any two sets, there is a set whose members are exactly
  those sets. The two inputs may be equal.
- **Union.** For each set there is a set containing exactly the members of its
  members.
- **Power Set.** For each set there is a set containing exactly its subsets.
  These are all sets in the interpretation whose members belong to the given
  set.
- **Infinity.** Some set contains the empty set and, with each member, also
  contains that member's successor. The members of a set's successor are exactly
  that set and all its members.
- **Foundation.** Every nonempty set has a member with which it has no member in
  common.
- **Choice.** For each set of nonempty sets there is a function on that family
  choosing one member of each. The function is itself represented as a set.
- **Separation.** For each formula of set theory and each given set, there is a
  subset containing exactly the members satisfying the formula.
- **Replacement.** For each formula of set theory that gives exactly one output
  for each member of a given set, there is a set of exactly those outputs.

Both schemes allow set parameters. For example, given a family of sets and a
particular set, Separation asks for the members of the family that contain that
particular set. For a power set and the empty set, this asks for exactly those
subsets that contain the empty set.

The qualification **of a given set** matters. Separation applies to a formula of
set theory on that domain. Merely stating a condition about Entities or
Collections supplies neither a domain of sets nor a formula in the language of
set theory. We have no obligation to collect every participant satisfying every
possible Similarity condition.

## 5. What can we learn from Similarity?

### 5.1 One participant

Once three individual Entities exist, we can
[recover any participant](support/the_questions_about_a_collection.md#11-the-questions-a-participant-can-answer)
from the pairs of alternatives it can consider.

**Proposition.** If $p$ can answer only questions that $q$ can also answer, then
$p=q$.

_Proof._ Suppose $p$ and $q$ differ. We can take different individuals from
them. Otherwise they would both be descriptions of just the same individual.
Take a third individual different from those two. We can form a participant $t$
containing all three and different from $p,q$. Group the three, then pair the
result repeatedly with the first individual. The comparison of §2.3 on the
second individual shows a strict change at every step. Among three such
participants at least one differs from both $p$ and $q$.

Now $p$ can answer about $q,t$. These three participants can supply our three
different individuals. But $q$ cannot answer about $q,t$. $\square$

With fewer than three individual Entities there are no permissible Similarity
questions. With at least three, this result identifies the respondent even if we
leave out the answers. The space axiom of
[Separation](../space/space_from_reason_alone.md#32-separation) concerns
different **answers to a common question** and applies to individual Entities.
Our argument about permission works for Collections too.

### 5.2 Two descriptions of the same participant

Take the chair, the desk and the lamp as our three individual Entities. The
Observer can describe a candidate Collection in either of two ways.

1. It can answer every Similarity question that the Collection of the chair and
   the desk can answer.
2. Every Similarity question it can answer can also be answered by the
   Collection of the chair and the desk.

The directions of the two comparisons are reversed. By §5.1 each condition
singles out exactly the Collection of the chair and the desk. If the Observer
tells us which Collection qualified, we have no way to infer which condition the
Observer used. The proofs give us the same participant either way.

### 5.3 One membership relation for all sets

Given two represented sets, **does the first belong to the second?** If the
second is the empty set, the answer is no. Otherwise we ask whether one of the
things directly under consideration in the second represents the first. As §1.1
illustrates, belonging to a member of a set does not by itself imply belonging
to the set.

The Observer can take a Collection as a single object. For Entities and
Collections we can use both the Similarity questions they can answer and the
answers they give. The examples in §1 require no Similarity comparison involving
the Observer and no Collection of a single Entity.

The Observer can state which members are intended. We must prove that a
representation has exactly those members and that we can substitute equal sets
in both uses of membership (§3.2). We need no way to recover the original
declaration.

The same relation applies whether a set is finite or infinite and when the set
itself occurs as a proposed member of another. A proof can cover arbitrarily
many cases. We need no procedure that decides every instance of membership or
lists all the members of a set.

### 5.4 One successful Collection or infinitely many

The conditions in §5.2 admit just one Collection. Now ask a different question.
**Can the candidate answer a Similarity question about the desk and the lamp?**

For example, the Collection of the chair and the lamp fails both conditions in
§5.2. It passes this one because it can supply the chair. We changed the
question the Observer asked.

Start with the Collection of the chair and the desk. Group the chair with that
Collection. Group the chair with the result, and continue to any finished depth.
Every result can supply the chair, leaving the desk and the lamp to supply
themselves. Thus Participation permits the question at every step.

Every result differs from all the earlier ones. Compare occurrences of the desk
as in §2.3. At each step the new Collection lies strictly between the previous
one and the chair. This proves the claim without forming an infinitely nested
Collection.

We can also ask for a particular **answer**. At least one of the three answers
about the desk and the lamp occurs infinitely often in this example. If each
occurred only finitely often, together they would account for only finitely many
of the distinct respondents.

These are results about participants. If the Collection singled out in §5.2
represents a set, §1.3.1 gives a singleton of **that set**. Any other Collection
representing that same set must give the same membership answer. The second
example gives infinitely many distinct Collections. This alone proves neither
that they represent different sets nor that there is an inductive set as
required by Infinity.

## 6. Where does the derivation of ZFC now stand?

**What comes from the space axioms?** Existence supplies the Observer.
Collection and the rules for regrouping explain why a Collection alone cannot
always tell us which two objects the Observer considered (§3.3).

**What comes from the interpretation?** The Observer represents the empty set.
We distinguish what is under consideration from the act of considering it.
Attention to one thing alone gives singletons (§1.3.1). Attention to exactly two
things together gives Pairing (§1.3.2). Binary union (§1.5) would also suffice
with singletons. The equality and membership questions in §§3.1–3.2 apply to
both arguments.

### 6.1 What did the earlier proofs establish?

[The Observer and the Empty Set](unworkable/the_observer_and_the_empty_set.md#11-the-second-entity)
used the first Entity for the singleton of the empty set. Its rule gave distinct
Entities the same sole member while counting them as different sets. Here the
Observer itself is the sole member of `{{}}`.

An
[earlier interpretation](support/questions_with_any_family_as_a_parameter.md#12-the-quantifiers)
obtained the eight fixed axioms and some instances of both schemes. We have
retained neither its membership relation nor its
[convention about Proof Reasoning](support/all_questions_on_the_base.md#2-reading-a-variable-formula)
allowing quantification over complete systems of answers.

[Can Regrouping Tell Us Which Sets Are Members?](unworkable/membership_by_regrouping.md)
shows that when every participant can supply the other part of a grouping, the
earlier membership test makes even its empty set belong to itself.

### 6.2 Which questions about families remain?

**Separation.** Take a set, a family of its subsets and another subset whose
members we wish to ignore. Within the power set, ask for all subsets agreeing
with some member of the family on everything outside the ignored subset. We can
say this using only set membership, equality and logic. Given the inputs and
Power Set, this is an instance of Separation.

The
[earlier counterexample](support/leaving_out_a_column.md#51-which-restriction-is-responsible)
used a particular way of assigning answers to families and reading them with one
formula. Its proof of failure depends on those choices.

**Replacement.** In the
[earlier construction](support/questions_with_any_family_as_a_parameter.md#42-what-about-taking-singletons-forever)
we could start with the set of all its base objects and repeatedly take the
singleton. The finite ordinals there formed a set, and a formula specified a
unique result for each of them by a finite sequence of steps. Replacement
therefore required the set of all those results. Every step raised the level of
the result, while the members of any one set had bounded levels. This excluded
the required set in that construction.

Neither counterexample applies without its hypotheses. The two schemes still
have to hold for every formula of set theory in the proposed interpretation.

### 6.3 When does a rule give the union?

Suppose the Observer already considers the family given by the first rule.

1. Start with `{{}}`. Repeatedly take the singleton twice.
2. Start with `{}`. Repeatedly take the singleton twice.

Each result of the first rule is the singleton of the corresponding result of
the second. This holds at the start and survives taking the singleton twice. So
the second rule describes exactly the members of the union. Adding the empty set
as in §3.8 would retain `{{}}`, which the second rule skips.

The Observer can attend to the second rule. **Can it thereby consider all the
objects the rule describes together?** Union requires a set containing exactly
the objects that belong to at least one member of the given family. We have to
show that this set exists for every represented family.

**We have no derivation of ZFC and no proof that every interpretation must
fail.**
