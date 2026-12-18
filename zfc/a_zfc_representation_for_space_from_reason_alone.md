# A ZFC Representation for Space From Reason Alone

_Written by OpenAI Codex under the direction of Max Kanat-Alexander._

_December 18, 2026_

## Abstract

We propose to represent **each set by a single Collection** and to use the same
membership relation for finite sets, infinite sets and sets of sets. Given two
such Collections, we want to determine whether the first represents a member of
the second by reasoning about which Similarity questions are permissible and how
the participants answer them.

One condition on permissible questions singles out exactly one Collection.
Another admits infinitely many. What remains to be proved is how the Collection
representing a set determines the condition its members satisfy.

We examine why the earlier membership test fails when the Observer may use any
Collection to complete a grouping. It counts even the former empty set as a
member of itself. We also show how the Observer can form different wholes for
any finite number of different groups of two or more distinct participants.

## 1. Could the empty set belong to itself?

In the
[construction on three individual Entities](support/every_other_collection.md#12-two-opposite-answers),
two Collections $R$ and $S$ give opposite answers to a permissible Similarity
question. Their Collection $X=(R,S)$ contains all three individuals and gives a
tie. Write

$$
I=(R,X),\qquad V=(S,X).
$$

Here we need only that $R$ and $S$ are distinct and $X=(R,S)$.

Our
[previous representation](https://github.com/mkanat/axioms/blob/8c10e7c69f2489a730378d5110b2eb7a51dad549/zfc/a_zfc_representation_for_space_from_reason_alone.md)
used $X$ for the empty set and $I$ for its singleton. To ask whether $X$
belonged to a proposed set $c$, we looked for a participant $b$ such that

$$
[I,b]=[X,c].
$$

The brackets mean the Collection of the two participants if they differ. For a
repeated reference $[X,X]$ we keep $X$ itself. The Observer never forms a
Collection of two copies of $X$.

Try $c=I$. Taking $b=X$ gives $[I,X]=[X,I]$, as we want. Now try $c=X$. The
space axioms permit the Observer to use $V$. Regrouping gives

$$
[I,V]=[[R,X],[S,X]]=[[R,S],[X,X]]=[X,X]=X.
$$

The test gives **yes** in both cases. Previously we permitted $I$ as a possible
part and excluded $V$ as the other part. Both are legal Collections. No
Similarity answer has changed.

Only the test assigns these meanings to $X$ and $I$. We will also examine what
happens when we let both assignments vary.

## 2. What remains when we remove the restrictions?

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

### 2.2 What we withdrew

In §§3–5 we examine what the earlier proofs depended on by withdrawing the
following restrictions. Sections 2.4–2.5 establish what the Observer can do in
choosing and grouping participants. Section 5.3 gives the current proposal and
§6.3 explains what it still requires.

- **Participants.** We fix no number of Entities for the representation. Any
  participant may be considered. No particular individuals have to occur inside
  every respondent. We prescribe no starting comparison, no preferred answer to
  it and no list of grouping operations for obtaining a participant.
- **Meaning.** We reserve no participant for the empty set. We require no
  correspondence between wholes and singletons. We impose no rule about how many
  descriptions may stand for a set, which one has priority or whether every set
  must have a record in a chosen family of Collections. We assume no
  identification of set equality with participant identity or of set membership
  with an opening, a part or an answer to a Similarity question.
- **Subsets and families.** We drop the table of retained membership patterns,
  the order of first definitions and witnesses, the named independent families,
  the joint assignment made by extending partial answers and the common formula
  for reading all families. We impose no preset bounds on nested searches,
  permitted parameters or substitutions.
- **Membership levels.** We require no starting domain of sets with fixed
  members, no division into successive levels, no requirement to have a member
  at the preceding level, and no bound on how many levels a set can meet.
  Persistence of the Observer's actual decisions still applies.
- **Further tests and choices.** We discard the requirement to build tests from
  exchanges within finite partitions, special tests on pairs and their
  coordinates, prescribed images and Boolean combinations. We require no
  particular choice of a member, schedule of choices or order of records.

Removing these conditions does not prohibit any particular legal grouping. For
instance we can still form $I$ and $V$. It also gives us no new axiom saying
that every condition we can express has a Collection representing exactly the
participants satisfying it. That question of existence is part of what we have
to prove.

The earlier argument used an additional
[proof convention about complete systems](support/all_questions_on_the_base.md#2-reading-a-variable-formula).
It supplied auxiliary systems of Similarity answers by rules that could
themselves quantify over other such systems. None of the arguments below
requires that convention, a choice principle, a pre-existing number system or a
history of the Observer's decisions.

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
This also verifies the pairings of §1. For instance, $I=V$ would give $R=S$ by
cancellation.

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
replacement in §2.1 preserves which individuals occur. Thus if we want to know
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
the exchange in §2.1. Keep that whole for the first group. For the second group,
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
They place no bound on how many members a represented set may have. The proof
specifies no general rule assigning a particular whole to each possible group.

## 3. What happens to the old membership answers?

### 3.1 The question we asked

Recall the three groupings in
[Membership Before Writings](support/membership_before_writings.md#2-a-question-about-a-whole).

$$
J(t)=[X,t],\qquad f(t)=[X,J(t)],\qquad g(t)=[R,J(t)].
$$

The earlier paper used $D$ for the participants obtainable from $X$ by finished
applications of $f$ and $g$, including $X$. We used these participants for the
finite sets. The same restriction entered a second time. For $a$ to be a
**part** of $c$ we required

$$
[a,b]=[X,c]\qquad\text{for some }b\text{ in }D.
$$

Why was $V$ excluded? Match the occurrences of an individual for which $R$ has
some left over against $S$. There is such an individual, since the descriptions
differ but fill the same layer. Then $V$ lies strictly between $S$ and $X$.
Starting at $X$ and grouping with $X$ or $R$ can only give $X$ or a participant
on the $R$ side of $X$. Thus $V$ lies outside $D$. By cancellation it is the
only possible answer to $[I,b]=[X,X]$.

Within $D$ we could recognize the
[parts that could not split](support/membership_before_writings.md#22-which-parts-cannot-split).
Such a participant $c$ differed from $X$ and every solution in $D$ had $a=X$ or
$b=X$. We called these participants **atoms**. They began with $I=g(X)$ and
continued by applying $f$. We assigned each $x$ in $D$ an atom $\eta(x)$ for its
[singleton](support/membership_before_writings.md#31-a-correspondence-using-the-same-two-operations).
We answered yes to “Does $x$ belong to $c$?” exactly when $\eta(x)$ was a part
of $c$. The
[Similarity version](support/membership_before_writings.md#23-asking-by-similarity)
tested the equation by a tie on specially prepared inputs. Its proof of
equivalence was for inputs in $D$. Here we examine the equation itself, so no
extension of that equivalence is assumed.

For example, $\eta(X)=I$ and $\eta(I)=f(I)$. We saw what happened to $X$ in §1.
Try $I$ as a member of itself. Put

$$
T=[X,I],\qquad U=[X,T]=f(I),\qquad W=[I,T].
$$

Now $W$ supplies the other part.

$$
[U,W]=[[X,I],[T,T]]=[T,T]=T=[X,I].
$$

So under the same test the former singleton also belongs to itself.

### 3.2 Every answer becomes yes

**Theorem 1.** For every $a,c$ in $D$ there is a participant $b$ with
$[a,b]=[X,c]$ if any participant may supply the other part.

_Proof._ Use induction on a finished construction of $a$, proving the claim for
every $c$ at once. For $a=X$, use $b=c$. Otherwise write

$$
a=[k,J(u)],\qquad c=[h,J(t)]
$$

where $k,h$ are each $X$ or $R$ and $u,t$ are in $D$. This also covers $c=X$
since $f(X)=X$. By induction there is a participant $v$ with $[u,v]=[X,t]$.

We need $[k,\ell]=[X,h]$. If $k=X$, take $\ell=h$. If $k=h=R$, take $\ell=X$.
The remaining case is $k=R$, $h=X$. Here we can use $\ell=S$, since
$[R,S]=X=[X,X]$.

Take $b=[\ell,J(v)]$. Exchange gives $[J(u),J(v)]=J([u,v])$. Therefore

$$
\begin{aligned}
{[a,b]}&=[[k,\ell],[J(u),J(v)]]\\
     &=[[X,h],J([X,t])]\\
     &=[[X,h],[J(X),J(t)]]\\
     &=[[X,J(X)],[h,J(t)]]=[X,c].
\end{aligned}
$$

Every step uses only existing participants and permitted groupings, with
repeated references read as in §1. $\square$

In particular, **every former singleton is now a part of every former finite
set**. Changing which of those participants represents which singleton would
leave every answer yes. The proof uses no special Similarity answers. It works
whenever $R,S$ are distinct and $X=[R,S]$.

### 3.3 Checking the set axioms on those answers

For this check alone, read the set sentences on the old inputs $D$, with the old
equality of participants and the answers of Theorem 1. There are at least two
distinct inputs, $X$ and $I$. Each has every input as a member.

- **Extensionality** fails. $X$ and $I$ have the same members.
- **Empty Set** fails. **Infinity** fails in the form requiring an inductive set
  with an empty member.
- **Pairing** fails on $X,X$. A singleton of $X$ would have to omit $I$.
  **Choice** in the form requiring a graph of ordered pairs also fails. Every
  family is nonempty and has only nonempty members. Yet no ordered pair
  $\{\{x\},\{x,y\}\}$ exists, since there is no singleton.
- **Foundation** fails. There is no member of $X$ disjoint from $X$, since all
  have $I$ as a member.
- **Separation** already fails on the condition $x\ne x$. **Replacement** fails
  for the constant output $X$ on the members of $X$. The exact range would be a
  singleton.
- **Union** and **Power Set** hold trivially in this check. Every input belongs
  to a member of every input, and every input is a subset of every input. Any
  input supplies either requested set.

These are consequences of changing which $b$ may answer one question. They show
why we cannot carry over even the old finite interpretation unchanged. We now
drop the restriction to $D$ on the other arguments too.

## 4. Could other Collections represent the singletons?

### 4.1 Every proposed atom splits

Forget $R,S,D$ and the assignment $\eta$. Let $X$ be **any** participant. For
any $c$ different from $X$, put

$$
t=[X,c],\qquad u=[X,t],\qquad v=[c,t].
$$

Then

$$
[u,v]=[[X,c],[t,t]]=t=[X,c].
$$

These are two distinct parts, both different from $X$ and $c$. Compare
occurrences of an individual that distinguishes the descriptions of $X$ and $c$
as in §2.3. Then $t$ lies strictly between them, $u$ lies strictly between $X$
and $t$, and $v$ lies strictly between $t$ and $c$.

**No atom survives this test.** This holds even if we insist on two genuinely
different participants in the displayed split.

The Collection $u$ has $t$ as a member and the very same $t$ has a description
with $u$ as a member. This
[short cycle](unworkable/the_observer_and_the_empty_set.md#2-could-we-read-membership-off-a-collection)
uses only legal groupings.

Suppose both Collections represent sets and both groupings give set membership.
To satisfy Pairing we would have to represent a set containing exactly those two
sets. If we cannot, Pairing fails. If we can, neither member is disjoint from
the resulting set, so Foundation fails. The space axioms let us form $(u,t)$.
Whether this Collection represents the set required by Pairing is a separate
question.

There is a second problem if $X$ is a Collection. Write $X=(P,Q)$. Choose an
individual $A$ whose occurrences differ in $P,Q$ and call the side with some
left over $P$. Then $P$ also has some left over when compared with $X$. Take a
different individual $B$ from $X$. Now $P$ is a part of $X$ since $[P,Q]=[X,X]$,
and $X$ is a part of $B$ by taking $B$ itself as the other part. Yet $P$ cannot
be a part of $B$. In

$$
[P,b]=[X,B]
$$

the right side has too few occurrences of $A$ to match even those in $P$. So
with a single Collection as reference, the test can fail even the transitivity
of inclusion.

### 4.2 What if different Collections represent the same set?

Perhaps both parts of a split represent the empty set or the whole set. Then a
split alone would not rule out a singleton. We can test this possibility without
assigning a singleton to any participant.

For this check, let every participant represent a set, with every set in the
interpretation represented. Allow any number of participants to represent the
same set. Even allow more than one reference $e$ in the role formerly reserved
for $X$. Use the same range of references in every comparison. We ask whether
the set represented by $a$ is a **subset** of the set represented by $c$ exactly
when

$$
[a,b]=[e,c]\quad\text{for some participant }b
\text{ and some permitted reference }e.
$$

**Theorem 2.** If this test gives inclusion exactly and an empty set exists, no
singleton exists.

_Proof._ At least one reference is needed even for a set to be a subset of
itself. Every reference $e$ represents an empty set. Indeed $e$ passes the test
as a subset of every $c$ by taking $b=c$.

First consider a participant made entirely of individuals each of which occurs
in some reference. **It represents an empty set.** To see this, take, for each
individual in its finished description, a reference containing that individual.
Only finitely many are needed. Bring those descriptions and the desired
description to a common final layer. Start with one of the references and change
one differing entry at a time until we have the desired description. Suppose we
are changing an occurrence of $A$ in $p$ to $B$ to get $p'$. Let $r$ be the
reference we took for $B$.

In $[p,r]$ exchange that occurrence of $A$ with an occurrence of $B$ in $r$.
Call the resulting other half $b$. Then

$$
[p',b]=[p,r]=[r,p].
$$

Thus the set represented by $p'$ is a subset of the one represented by $p$.
Starting with an empty set we stay empty. These are exchanges of references in a
finished proof. They impose no order of consideration on the Observer.

Now let $c$ represent a nonempty set. By the preceding argument some individual
$A$ of $c$ occurs in **no** reference. For any reference $e$ put $t=[e,c]$. The
identity $[t,t]=[e,c]$ makes $t$ a part of $c$. The set represented by $t$ is
nonempty. Otherwise it would be a subset of the empty set represented by $e$,
requiring

$$
[t,b]=[r,e]
$$

for some reference $r$. Only the left side contains $A$.

Finally $c$ cannot be a part of $t$. If $[c,b]=[r,t]$, we would have

$$
[[c,c],[b,b]]=[[r,r],[e,c]].
$$

Match one occurrence of the whole $c$ on each side as in §2.3. The remaining $c$
on the left still contains $A$. Neither $r$ nor $e$ on the right contains $A$.
This is impossible.

Thus every nonempty set would have a nonempty proper subset. Any nonempty subset
of a singleton already contains its sole member. $\square$

In particular **Empty Set and Pairing cannot both hold with this test of
inclusion**. Pairing applied to the empty set twice would give its singleton. If
every participant is allowed as $e$, the failure is immediate. Take $e=a$ and
$b=c$. Every proposed subset passes.

The theorem concerns an exact test of inclusion on arbitrary participants. It
places no requirement on a representation to use such a test.

### 4.3 Can we drop the claim about subsets too?

Return to $X$ from §1, which contains every individual in that example. Allow
every participant for all the other roles. In particular, drop the requirement
that a test for membership use one of the former atoms. What if a successful
test says only that **one member is present**?

**Theorem 3.** For any participant $X$ there is a finite list of participants
$c$ with the following property. For **every** $a$ made from individuals
occurring in $X$, some $c$ on the list and some participant $b$ satisfy
$[a,b]=[X,c]$.

For example, let $X$ be the Collection of the chair and the desk. The list
consisting of the chair, the desk and $X$ suffices for every grouping of the
chair and the desk, however deep. The lamp can exist without entering this
calculation.

_Proof._ Bring a description of $X$ to a common final layer. For the list take
every way to fill that same layer with the individuals occurring in $X$. This
list is finite because the description of $X$ is finished. Repetitions in the
list do no harm. We have specified the entire list before seeing $a$.

Now bring $a$ and $X$ to a common layer at least as deep as both descriptions.
Each of the earlier entries in $X$ now supplies a whole block of repeated
references to one individual. The same is true of the descriptions on the list.

Group the final occurrences in $a$ by individual. For each individual, take as
many whole blocks of its occurrences as possible. Any remainder for that
individual will fit in one block. We can therefore match all the occurrences of
$a$ as follows.

- Match its whole blocks with blocks of $c$ by filling the corresponding entries
  with those individuals. There is room because $a$ and $c$ have the same shape
  after padding. Fill unused entries arbitrarily. This $c$ is on our list.
- Match each remainder with part of a block of the same individual in $X$. There
  is at least one such block for each individual.

Regroup $[X,c]$ by §2.3. The matches give $a$ in one half and the unused entries
give $b$ in the other. $\square$

Apply this to membership. Suppose every participant represents a set and these
give all the sets in the interpretation. For each proposed member $x$, suppose
there is even one $a$ made from the individuals of $X$ for which the following
implication holds for all $b,c$.

$$
[a,b]=[X,c]\quad\Longrightarrow\quad
x\text{ belongs to the set represented by }c.
$$

We need no converse. The participant $a$ need never have been called a
singleton.

By Theorem 3 the sets represented on that finite list together contain every
set. Pairing and Union would give a set of the listed sets. Start with a
singleton and adjoin each further entry by taking the union of a pair consisting
of the set so far and the next singleton. Another Union would then give a set
$U$ containing every set, including itself. The singleton of $U$ violates
Foundation.

In particular, when $X$ contains every individual as in §1, allowing **any**
participant to serve as the test for $x$ cannot save that implication. If $X$
omits individuals, the argument only covers tests built from those present in
$X$. This finite list appears only in the proof. It places no limit on how
deeply the Observer may group the Entities.

## 5. Can we still tell who can answer a Similarity question?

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

### 5.2 Every respondent meeting a condition

Can we recover an entire family the same way? Ask which questions **every**
respondent meeting a given condition can answer. Compare these conditions in a
universe with a chair.

1. Consider any participant.
2. Consider any participant except the chair itself.

Take any two distinct alternatives. At least one is different from the chair.
That alternative is itself a respondent under both conditions. It cannot answer
with itself as an alternative. Thus **neither group has a single common
question**. The two results agree even though the conditions disagree about the
chair.

The
[earlier recovery argument](support/the_questions_about_a_collection.md#2-the-questions-they-can-all-answer)
considered, for example, respondents that each contained every individual in a
universe with at least three. It used an individual $A$ as one alternative. No
respondent could itself be $A$. With a possible respondent $x$ as the other
alternative, only $x$ could fail to answer. Every other respondent and $x$ could
supply two different individuals besides $A$. Removing the restriction removes
this guarantee.

With three or more individuals, no participant $r$ can have exactly the
questions common to two distinct respondents $p,q$. By §5.1 it would have to be
both $p$ and $q$. We can still form the Collection $(p,q)$ and ask it a
question. The questions it can answer differ from the questions both its members
can answer.

These arguments concern conditions on participants. They do not assume that a
set of all the participants meeting a condition exists.

### 5.3 One membership relation for all sets

**Each set is to be represented by a single Collection.** Given the Collections
representing a proposed member and a set, we ask one question.

**Does the proposed member satisfy the condition determined by the Collection
representing the set?**

We propose to use Similarity questions involving these Collections, other
participants and any further Collections the Observer can form with them. We can
reason about which questions are permissible and how the participants answer
them. A tie is an answer. An impermissible question has none.

We need never decide beforehand whether the set is finite. To ask whether the
set itself belongs to another, use its Collection as the proposed member and
apply the same rule again.

Equivalent descriptions of either Collection must give the same membership
answer. As in §5.1, a proof may cover arbitrarily many comparisons without
requiring the Observer to perform them all.

To prove Extensionality we will also have to show that for any two different
represented sets, some proposed member gets a yes from one and a no from the
other. A difference in the Similarity questions their Collections can answer
must still be connected to a difference in membership.

### 5.4 One successful Collection or infinitely many

Take the chair, the desk and the lamp as our three individual Entities. Consider
any finished Collection as a candidate.

**One.** Can the candidate answer every Similarity question that the Collection
of the chair and the desk can answer?

The Collection of the chair and the desk itself qualifies. By §5.1 any candidate
that qualifies must be that very Collection. We have singled out one participant
without recovering a particular grouping.

**Infinitely many.** Can the candidate answer a Similarity question about the
desk and the lamp?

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

**In both examples we supplied the condition ourselves.** The first identifies
one Collection. It leaves us to represent its singleton. The second identifies
infinitely many Collections. It leaves us to represent the set of exactly those
that qualify.

## 6. Where does the derivation of ZFC now stand?

### 6.1 Which earlier proofs depended on the restrictions?

The [earlier proofs](support/README.md) concern particular meanings of
membership. The strongest version gave eight fixed axioms together and some
instances of two schemes, under its stated use of Proof Reasoning. Here is where
those proofs used the choices in §2.2.

- **Empty Set and Pairing** already needed a way to tell an empty set from its
  singleton and to recover each proposed member. Sections 1–4 show what goes
  wrong with those tests.
- **Extensionality** used the identification of descriptions with the same
  members. We still know when two descriptions give the same Collection. We have
  lost the test that says which members a represented set has.
- **Infinity** used a question picking out the finite ordinals among the old
  finite sets, together with a set representing all its yes answers. The ability
  to form Collections to any finished depth survives. That proof of an inductive
  set depended on both steps.
- **Union and Power Set** used
  [tests on successive levels](support/removing_members_at_every_level.md#4-what-holds-in-one-interpretation).
  For instance, every possible subset had to be found by one level above the
  given set. Removing that limit also removes the proof that the test has
  covered every subset.
- **Foundation** used descent through those levels and then through the finite
  sets. The depth of one way of writing a Collection cannot take its place. In
  §4.1 each of two participants can occur immediately inside the other.
- **Choice** used a
  [consistent choice of members](support/choosing_without_ranking_representatives.md#3-one-function-meeting-the-requirements-together)
  across descriptions, together with tests representing the resulting graphs.
  Selection gives no priority among the Entities under consideration. It
  supplies no such graph.

### 6.2 What happened to the two counterexamples?

**Separation.** We asked for every group matching some member of a given family
after certain objects were left out of the comparison. The
[previous counterexample](support/leaving_out_a_column.md#51-which-restriction-is-responsible)
left out infinitely many objects and retained infinitely many. Its proof used
both a joint assignment of answers built by extending partial answers and one
formula that could read every represented family with that assignment. We have
removed both requirements. The proof of a missing family no longer applies.

**Replacement.** Starting with the set $B$ of all the earlier finite sets, we
asked for one set containing exactly

$$
B,\qquad \{B\},\qquad \{\{B\}\},\qquad\ldots
$$

Every successive singleton lay one level higher. The
[previous counterexample](support/removing_members_at_every_level.md#62-even-if-we-admitted-every-test-on-a-level)
used a bound on the levels met by the members of any one set. We no longer
impose that bound.

Removing the two arguments against existence supplies neither of the requested
sets. Even the interpretation of $B$ used the earlier test for membership.

### 6.3 The first unanswered question

**How does the Collection representing a set determine which membership
condition to apply?** Try the Collection of the chair and the lamp in §5.4. It
fails the first condition and passes the second. With the same candidate in both
cases, what about the Collection representing each set tells us which answer to
give? We cannot start by asking all its members. We would already have to know
who they were.

The Observer has the freedom of grouping proved in §2.5. The membership relation
of §5.3 should require neither a unique way of opening a Collection nor a memory
of an earlier selection.

Both groups in §2.5 use the chair, desk, lamp and book. Asking whether the chair
occurs gives the same answer for both. Suppose the four pairs represent four
distinct sets and we wish to represent the two groups of them. The set
represented by the **Collection of the chair and the desk** must belong to the
first group and be absent from the second. The reverse holds for the
**Collection of the chair and the lamp**.

Would it suffice to ask whether a proposed member can occur as one of the two
immediate participants in some description of the whole? Try any whole for the
first group. It must open with the chair and desk together on one side. It must
also open with the lamp and book together on one side, possibly in a different
description.

Match those two descriptions as in §2.3. Every occurrence in the half containing
only the chair and desk has to match the half opposite the lamp and book. This
fills that half, since both halves have the same shape after padding. The whole
must therefore equal the direct grouping of the first pair of Collections. By
exchange it opens with the chair and lamp together as well. The test gives an
unwanted yes, even with complete freedom to choose the whole.

Thus the Observer can form different wholes for the two groups. We still need a
way to obtain all the right membership answers from them.

Even the empty set and its singleton require different answers. The empty set
must belong to the singleton and must fail to belong to itself. Section 1 gives
the same answer in both cases under the old test. The freedom to choose
participants does not change that calculation. The results of §§4–5 likewise
concern particular tests for membership, inclusion or the questions common to a
group. None requires us to use those tests.

The
[earlier Similarity test](support/membership_before_writings.md#23-asking-by-similarity)
used a tie to check one equation on specially prepared participants. It still
needed a separate correspondence between wholes and singletons.
[Can One Formula Recognize Membership?](support/one_formula_for_membership.md#1-how-much-can-we-ask-in-a-single-formula)
gives lawful systems at a fixed finite stock of Entities where defining the
domain, equality and membership by fixed first-order formulas on participants
cannot give even Empty Set and Pairing together. The proposal leaves open Proof
Reasoning about finished repetitions.

We still have to derive which Collections represent sets and how their
Similarity relationships determine membership. **We have no derivation of ZFC
and no proof that every interpretation must fail.**
