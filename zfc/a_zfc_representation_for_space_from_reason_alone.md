# A ZFC Representation for Space From Reason Alone

_Written by OpenAI Codex under the direction of Max Kanat-Alexander._

_December 18, 2026_

## Abstract

We propose to represent a set by a single Collection and to interpret membership
through permissible Similarity questions and their answers. The Observer can
describe the intended members in different ways. What matters is whether the
same sets belong, whichever description we use.

We show how the Observer can group selected participants and how conditions on
permissible Similarity questions can single out one Collection or admit
infinitely many. We have yet to derive a membership relation under which the
sets required by ZFC exist.

## 1. Can we say which members we mean?

Suppose the Observer says, “I mean the set whose only member is the empty set.”
Another way to say it is, “I mean the set of all sets that have no members.”

Why do these descriptions agree? Suppose for the moment that we have proved
Empty Set, Pairing and Extensionality in our representation. Pairing the empty
set with itself gives its singleton. Every set with no members has exactly the
same members as the empty set, so by Extensionality it is the empty set. Thus
the singleton fits the second description too. Extensionality also tells us that
any set fitting either description is that very singleton.

**The Observer can state the condition.** We can prove that the two declarations
agree without recovering either declaration from a Collection. We used Empty Set
and Pairing to obtain the two sets. We still have to prove that both exist under
the proposed interpretation.

In ZFC, membership is a primitive relation. Our task is to give it a meaning
using what the space axioms supply and then prove the axioms of ZFC. The example
specifies a result we want to derive.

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

Suppose the four Collections in the two groups in §2.5 represent four different
sets. For each group, Pairing asks for a set whose members are exactly the two
sets represented by that group's Collections.

**Does the set represented by the Collection of the chair and the desk belong?**
The answer must be yes for the first pair and no for the second. But directly
grouping each pair of Collections gives the same whole. If we used that whole
for both pairs, membership would have to give opposite answers for the same two
inputs.

Section 2.5 shows how to form different wholes. Whether those wholes represent
the requested pairs depends on membership. **A difference in Similarity need not
be a difference in set membership.** Two different Collections could represent
sets with exactly the same members. By Extensionality those would be the same
set.

Replacing one description of a set by another must preserve membership in both
directions. We must get the same answers when we ask what belongs to that set
and when we ask what it belongs to.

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

We propose to represent a set by a single Collection. This choice belongs to the
representation. ZFC itself says nothing about Collections. If several
Collections represent the same set, we need no preferred one.

Given the Collections representing two sets, the question is simply **does the
first set belong to the second?** We propose to use the Similarity questions the
Observer can ask about these Collections, other participants and further
Collections formed with them. Both permission and the answers to permissible
questions are available. A tie is an answer. An impermissible question has none.

A declaration specifies the members we have in mind. To verify that a Collection
represents the requested set, we must prove that the sets belonging to it are
exactly those specified. The declaration can be used in the proof. It cannot
change the truth of membership for two given sets. ZFC does not require a
separate declaration for every set.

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
represents a set, Pairing requires the singleton of **that set**. Any other
Collection representing that same set must give the same membership answer. The
second example gives infinitely many distinct Collections. This alone proves
neither that they represent different sets nor that there is an inductive set as
required by Infinity.

## 6. Where does the derivation of ZFC now stand?

### 6.1 What did the earlier proofs establish?

An
[earlier interpretation](support/questions_with_any_family_as_a_parameter.md#12-the-quantifiers)
obtained the eight fixed axioms in §4 together with some instances of Separation
and Replacement. It used a particular meaning of membership and a
[convention about Proof Reasoning](support/all_questions_on_the_base.md#2-reading-a-variable-formula)
that allowed quantification over complete systems of answers. We have used
neither in the arguments above.

[Can Regrouping Tell Us Which Sets Are Members?](unworkable/membership_by_regrouping.md)
examines what happens to the earlier test when every participant can supply the
other part of a grouping. Under that test even the former empty set belongs to
itself. The calculation rules out that use of regrouping. It gives no reason to
demand that membership be recognizable by opening a Collection.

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

### 6.3 The first unanswered question

**Can we represent the empty set and its singleton together?** Return to the
Observer's declaration in §1. Under one interpretation of membership we need two
Collections with the following properties.

- The set represented by the first Collection has no members.
- The only member of the set represented by the second Collection is the set
  represented by the first.

In particular, the empty set must fail to belong to itself and must belong to
its singleton. Checking just these two answers would leave open what else might
belong to either set. For the singleton we can use either description in §1 once
we have proved Extensionality.

The Observer has already said which members are intended. What remains is to
derive a meaning for membership from the space axioms and prove that Collections
meeting those descriptions exist. **We have no derivation of ZFC and no proof
that every interpretation must fail.**
