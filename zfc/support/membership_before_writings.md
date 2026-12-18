# Membership Before Writings

_Written by OpenAI Codex under the direction of Max Kanat-Alexander._

_December 18, 2026_

## Abstract

Can we start with the participants themselves and ask what it would mean for one
to belong to another? We first try allowing the Observer to open a Collection in
every possible way. Even requiring the two sides to have no individual in common
gives a contradiction with Empty Set and Pairing.

We give a different construction. One equation on whole participants tests for a
part. We find all the parts that cannot be split any further. These are exactly
the candidates for singletons. Two operations on Collections then give a
correspondence between every whole and its singleton. We identify which features
of the correspondence we supplied and how much depends on them.

With ordinary reasoning about finished constructions this gives a single
membership relation satisfying every axiom of ZFC except Infinity. We examine
the difference between a procedure for each supplied input and one formula for
membership.

## 1. What can we get by opening a Collection?

When we ask whether the chair belongs to a group, it seems reasonable to ask
whether we can find the chair somewhere inside. But when the thing we seek is
itself a group, we need to be sure that we have found **that group**. Does the
ability to regroup the participants help?

We work at a fixed stock of existing individuals. We follow
[Collection](../../space/space_from_reason_alone.md#7-collection),
[Selection](../../space/space_from_reason_alone.md#25-selection) and
[Collections of Collections](../../space/space_from_reason_alone.md#26-collections-of-collections).
Use the
[structural formulation of identity](../../space/formalized.md#8-formation-and-domain)
for Equal Contribution and Uniqueness. Throughout, $[p,q]$ means the Collection
of $p,q$ if they differ, and the same participant again if they agree. Reversal
and the following exchange preserve identity anywhere in a description.

$$
[[a,b],[c,d]]=[[a,c],[b,d]].
$$

As in the
[audit of the representation](what_the_representation_adds.md#22-which-parts-of-a-grouping-are-real),
we take the converse identity criterion too. Identical participants can be
connected by these replacements and repeated reference. We use no numerical
contributions.

### 1.1 Any depth

The **support** of a participant consists of the individual Entities occurring
in it. The replacements preserve support.

**Proposition 1.** We can get from $y$ to $x$ by opening Collections and taking
either immediate member, as often as needed, exactly when every individual of
$x$ occurs in $y$. Allow staying at $y$.

_Proof._ Each opening can only lose individuals. Conversely, take finished
descriptions of $x,y$ and pad each to a full tree by repeating references at
leaves that finish early. At every leaf of the tree for $y$, repeat its
individual in a full tree of the shape used for $x$.

For each individual needed by $x$, one old leaf of $y$ carrying that individual
now provides enough occurrences to fill even the entire tree for $x$. Reserve
the occurrences actually needed. By the
[permutation of final occurrences](repeating_collections_without_arithmetic.md#21-a-fact-about-brackets)
we can put them together as the tree for $x$ in one of those blocks. Follow the
path down to it. At equal children stay at the same participant. At different
children we have a legal opening. $\square$

In particular, from any Collection on the chair and desk alone, using both, we
can reach **every** other such Collection. Even a single opening at a time gives
the
[short cycle](../unworkable/the_observer_and_the_empty_set.md#2-could-we-read-membership-off-a-collection).
With $P=[A,B]$, $Q=[A,P]$ and $T=[B,P]$ for distinct individuals, exchange gives
$[Q,T]=P$. Thus $Q$ opens to $P$ and $P$ opens to $Q$. Their differences follow
from the strict matching test below.

### 1.2 Require the halves to be disjoint

Here is one way to ensure every opening loses an individual. Take as members
precisely the possible immediate halves in decompositions with disjoint
supports. Every such opening descends strictly. We will even allow different
participants to represent the same set.

**Proposition 2.** Suppose every participant used to represent a set represents
just one set, and every permitted half of such a participant is used. If its
members are exactly the sets represented by those halves, Empty Set and Pairing
cannot both hold with Extensionality.

_Proof._ Suppose they hold. Form

$$
e=\varnothing,\quad a=\{e\},\quad b=\{a\},\quad
F=\{a,b\},\quad H=\{F\}.
$$

Here $e,a,b$ are distinct by their indicated contents. Open a representative of
$H$ as $[P,Q]$. Both $P,Q$ represent $F$. Open $P=[U,U']$ with $U$ representing
$a$, and $Q=[V,V']$ with $V$ representing $b$. These openings exist because the
specified members occur. The four supports are pairwise disjoint. Exchange gives

$$
[P,Q]=[[U,V],[U',V']].
$$

So $G=[U,V]$ must itself represent $F$. Open $U=[Z,Z']$ with $Z$ representing
$e$ and $V=[D,D']$ with $D$ representing $a$. Exchange again gives

$$
G=[[Z,D],[Z',D']].
$$

The half $[Z,D]$ must represent either $a$ or $b$. Yet it contains **both** $e$
and $a$. This is impossible. Every new pairing used here has disjoint, nonempty
supports. $\square$

The failure is caused by the requirement to accept a new half after exchange.
There is no bound on the stock in this argument. Providing more individuals
cannot fix this particular rule.

## 2. A question about a whole

Take two different existing individuals $X,R$. Later we can use two Collections
for these roles to ask a Similarity question as well. Use the following
operations.

$$
J(t)=[X,t],\qquad f(t)=[X,J(t)],\qquad g(t)=[R,J(t)].
$$

Take as our domain $D$ the participants obtainable from $X$ by finished
applications of $f,g$, including $X$. This is a choice of family from the
Collections available to us. An object of $D$ is a participant. Give it any
other description of the same participant and every test below must still have
the same answer. When we use induction a finished construction witnesses that a
participant is in $D$. This assumes no primitive ability to recover that
construction from an arbitrary participant.

For $a,b,c$ in $D$ ask

$$
a\sqcup b=c\qquad\Longleftrightarrow\qquad [a,b]=[X,c].
$$

We say $a$ is a **part** of $c$, written $a\sqsubseteq c$, if some $b$ in $D$
completes this equation. Clearly $X$ is a part of everything. Does this equation
really test for distinct parts coming together?

### 2.1 Separating the possibilities

Use the
[strict matching test](the_greatest_member_under_selection.md#11-the-structural-test-we-use).
After padding, match all final occurrences bijectively. Write $p\prec q$ if
every occurrence of a specified individual on the left faces one of that
individual on the right, with some occurrence on the right left over by this
test. For our two individuals specify $R$. This gives $X\prec R$. A strict match
proves difference by finite cancellation. It is transitive and survives pairing
with a common participant. In particular $p\prec q$ gives $p\prec[p,q]\prec q$.
Write $\preceq$ to allow equality too.

We can also cancel an identical branch in an identity. If $[h,u]=[h,v]$, pad to
a common layer and take a matching preserving every individual. Match the two
copies of the $h$ branch directly. To fix each desired match, swap its current
partner with the partner of its desired mate. Both carry the required
individual. This leaves a matching of $u$ with $v$, proving $u=v$ by the
permutation result of §1.

Put $I=J(R)=g(X)$. Induction gives $X\preceq t\prec R$ throughout $D$. Thus
$X\preceq J(t)\prec I$. Only references to $X$ can collapse in forming $f,g$.
Also

$$
f(t)\prec[X,I]\prec I\preceq g(u).
$$

The two operations have disjoint ranges and each is injective by cancellation.
Every participant in $D$ has a unique form $[h,J(u)]$ with $h$ either $X$ or $R$
and $u$ in $D$. At $X$ this is $f(X)=X$. Recovering the inner participant
repeatedly reaches $X$ by induction on any construction. This conclusion is
independent of how we first obtained the participant.

Write $a=[h,J(u)]$ and $b=[k,J(v)]$. Exchange gives

$$
[a,b]=[[h,k],J([u,v])].
$$

Now $[h,k]$ can be $X,I,R$. The other branch is at least $X$ and strictly below
$I$. Consequently the three cases give, respectively,

- a result strictly below $[X,I]$,
- a result at least $[X,I]$ and strictly below $I$,
- a result at least $I$.

The same analysis of $[X,c]$, using $X=f(X)$, allows only the first two cases.
Match the cases and cancel the identical branch and then the common $X$ inside
$J$. We obtain precisely these equivalences, also allowing reversal.

$$
\begin{aligned}
 f(u)\sqcup f(v)=f(w)&\quad\Longleftrightarrow\quad u\sqcup v=w,\\
 g(u)\sqcup f(v)=g(w)&\quad\Longleftrightarrow\quad u\sqcup v=w.
\end{aligned}
$$

Two inputs of form $g$ never combine. In particular

$$
g(t)=I\sqcup f(t).
$$

This explains the extra pairing in $f,g$. If instead the two operations were
$[X,t]$ and $[R,t]$, the proposed part $J(I)$ could combine with itself to give
$I$, since $[J(I),J(I)]=[X,I]$.

### 2.2 Which parts cannot split?

Call a participant of $D$ an **atom** if it differs from $X$ and every split
$a\sqcup b$ giving it has $a=X$ or $b=X$. This is a property of a whole,
relative to our test. Even the first atom is a Collection.

**Theorem 1.** The atoms begin with $I$ and continue by $f$. Each participant is
determined by the atoms that are parts of it. Every finite selection of distinct
atoms occurs in exactly one such participant. The equation $a\sqcup b=c$ holds
exactly when the atoms of $c$ occur in just one of $a,b$ each, with no other
atoms in either.

_Proof._ For a finite verification associate no occurrences to $X$. At $f(t)$
move each occurrence for $t$ forward by $f$. At $g(t)$ do the same and include
$I$. This assigns occurrences of actual participants $I,f(I),f(f(I)),\ldots$.
They are distinct since $X\prec I$ and each application of $f$ moves strictly
toward $X$. The verification terminates by §2.1 and gives the same result under
any redescription.

The presence of $I$ tells which operation was used. Remove it if present and
undo $f$ on the rest. Repetition recovers all the operations down to $X$.
Conversely, for any given finite selection we can use the same procedure in
reverse to build the desired participant. To see termination, take a finite
stretch from $I$ containing the selection. Each removal and move back shortens
the stretch. The empty selection gives $X$.

The two equivalences in §2.1, applied down to $X$, say exactly that the
occurrences combine without overlap. Thus a selection with a single occurrence
cannot split, and two or more occurrences allow a split by taking one and the
rest. A part corresponds to any subselection, since what remains gives the
required other part. This identifies our occurrences with precisely the atoms
that are parts. $\square$

We have derived an order of the atoms by following $f$ starting at $I$. It
agrees with the reverse of $\prec$ on them. The order comes from these
relationships. It survives any permutation of the letters used to identify the
individuals.

### 2.3 Asking by Similarity

For this version take three existing distinct individuals. Use the
[successful starting question](the_greatest_member_under_selection.md#21-six-possible-starting-questions)
and the [opposite answers](every_other_collection.md#12-two-opposite-answers).
They give $Q\prec S\prec X\prec R\prec M$ for a specified individual. Asked
about $M,Q$, the participant $R$ favors $M$, $S$ favors $Q$ and $X=[R,S]$ ties.
The structural proof above needed just $X\prec R$.

For $c$ in $D$ let $c^-$ be obtained by using $S$ in place of the outer $R$ in
each $g$, keeping $X$ fixed. The uniqueness in §2.1 makes this unambiguous.
Write $L(u,v)=((R,u),(S,v))$. Ask the following participant about $M,Q$.

$$
L\big(L(a,b),L(c^-,X)\big)
$$

Under Theorem 1 our two operations are exactly the absence and presence cases of
the
[positive role](questions_about_whole_collections.md#12-two-ways-of-participating-in-the-same-question),
and $c^-$ supplies the negative role. Thus the
[four-participant comparison](questions_about_whole_collections.md#22-the-comparison)
ties exactly when $a\sqcup b=c$. The
[legality proof](questions_about_whole_collections.md#21-making-every-pairing-legal)
covers repeated inputs. Preparing the opposite role can require
[more questions](questions_about_whole_collections.md#23-what-a-tie-lets-us-do).
Only the structural proof is needed below.

## 3. Which singleton belongs to which whole?

Suppose set inclusion is to mean $\sqsubseteq$, with actual participant identity
for equality. Require an empty set, Extensionality and a singleton for every
object. Then $X$ must be empty, since it is a part of the empty set. The atoms
must be precisely the singletons. A singleton has no nonempty proper subset, and
any nonempty set contains a member whose singleton is a part of the set.

Thus we need a **bijection** $\eta$ from the whole domain $D$ to its atoms. We
would then have to put

$$
x\in_* y\quad\Longleftrightarrow\quad \eta(x)\sqsubseteq y.
$$

For example, asking whether $x$ is a member of its own singleton amounts to
testing whether $\eta(x)$ is a part of itself. Asking whether $x$ is a member of
itself is a different test.

### 3.1 A correspondence using the same two operations

Take the atoms in their derived order and group successive atoms in pairs,
starting at $I$. Associate the first pair to $I$, the next to $f(I)$, and so on.
Write $d(a)$ for the first atom of the pair associated to $a$. Explicitly,

$$
d(I)=I,\qquad d(f(a))=f(f(d(a))).
$$

Our convention is that the pair for $\eta(t)$ supplies the singletons of $f(t)$
and $g(t)$ respectively. This leaves no further choices.

$$
\eta(X)=I,\qquad
\eta(f(t))=d(\eta(t)),\qquad
\eta(g(t))=f(d(\eta(t))).
$$

**Theorem 2.** These equations determine a bijection. For the resulting
membership every member strictly precedes its container in an order with only
finitely many predecessors of any given participant.

_Proof._ At $X=f(X)$ the equations agree. Elsewhere use the unique inner
participant of §2.1. Conversely, to recover a whole from an atom, stop at $I$
and return $X$. For any other atom find its pair and the atom to which that pair
was assigned. That atom is strictly earlier. Indeed this holds for $f(I)$, and
each further pair advances twice while the assigned atom advances once. Recover
the whole for the earlier atom and apply $f$ or $g$ according to which of the
two we had. Both computations finish. They undo one another by the defining
equations.

Order the wholes by their images under $\eta$. When two inner participants
differ, their order decides the order of the results, irrespective of which of
$f,g$ we use on either. For the same inner participant $f$ precedes $g$.
Repeating this comparison shows that the **last atom at which the wholes
differ** decides, with the one containing it coming later. We can stop when both
inner participants are $X$, using $f(X)=X$ as needed. In particular this order
restricts to the original order on atoms, puts $X$ first and respects proper
inclusion of parts.

Write $<$ for this order. We claim $x<\eta(x)$. Otherwise all atoms strictly
before $\eta(x)$ would be among the wholes strictly before $x$, along with $X$
which is no atom. Yet $\eta$ matches the latter finite segment exactly with
those earlier atoms. This contradicts finite cancellation. Thus

$$
x\in_*y\quad\Longrightarrow\quad x<\eta(x)\leq y.
$$

The finite predecessor property follows from the bijection with the atoms.
$\square$

For a concrete example write $a=I$, $b=f(I)$ and $F=g(I)$. The wholes begin with
$X,a,b,F$. They represent, in order,

$$
\varnothing,\qquad \{\varnothing\},\qquad
\{\{\varnothing\}\},\qquad \{\varnothing,\{\varnothing\}\}.
$$

Indeed $\eta(X)=a$, $\eta(a)=b$, and $F=a\sqcup b$. Thus $b$ is a **part** of
$F$ but is **not a member** of $F$. Its singleton is $f(b)$, which is absent.
The singleton of $F$ is $f(f(b))$. All these participants use the same two
starting individuals in the structural construction.

### 3.2 What if we chose differently?

One could interchange the images of $b$ and $F$, leaving all others alone. Both
new images still come after their inputs in the old order. Inclusion and strict
descent still hold. Even with these requirements, the axioms about Collections
have not dictated a particular singleton assignment.

There is nevertheless a uniqueness result. Take any two bijections $\eta,\theta$
for which members precede their containers in orders with finite predecessor
segments. Translate $y$ by first translating each of its members $x$ under the
first reading, then combining the distinct atoms
$\theta(\text{translation of }x)$ using Theorem 1. No members gives $X$. This
recursion terminates by descent. Translate back by the reverse prescription.
Induction on the first order shows that the round trip restores every member and
therefore the original whole. The other round trip works by induction on the
second order. So the translation is a bijection preserving and reflecting
membership. Any such translation must agree at $X$ and then at each whole once
it agrees at its members. Thus the isomorphism is unique.

## 4. Which set axioms follow?

**Theorem 3.** With the domain $D$, equality of participants and the relation
$\in_*$ of §3, all the axioms of ZFC other than Infinity hold. Infinity fails.

_Proof._ Each whole has finitely many members. Conversely, for any finite group
of supplied wholes combine their distinct images under $\eta$. Theorem 1
supplies exactly one result, and bijectivity says it has exactly those members.
This gives Extensionality, Empty Set and Pairing including repeated inputs. It
gives Union by taking all the members of the finitely many members. Foundation
follows by taking the least member of any nonempty set in the order of
Theorem 2. Any member of it would be earlier still.

**Power Set.** The subsets of $y$ are exactly its parts. In fact every atom is
some $\eta(x)$, so testing all members for inclusion tests every atom. Obtain
every part by retaining or leaving out each atom of $y$. This is a finite
construction by induction, beginning with just $X$ and, for each further atom,
adjoining it also to each result already obtained. Combine the **singleton
images** of these parts. This gives one participant containing exactly the
subsets of $y$. For example the parts of $a$ are $X,a$, so its power set is $F$.

**Separation and Replacement.** Fix any formula in the set language and any
values of its parameters here. For Separation use classical cases on that
formula for each member of the input. Combine the singleton images of just those
members for which it holds. For Replacement suppose the formula gives a unique
output here for each member. Take the outputs by successive existential
elimination over the finite input and combine their distinct singleton images.
This argues separately for each formula, even when it has unbounded quantifiers.
It supplies no algorithm for deciding arbitrary formulas.

**Choice.** For a family of nonempty sets take the least member of each by the
derived order. Use Pairing to form each ordered pair
$\langle u,v\rangle=\{\{u\},\{u,v\}\}$. The common member of the entries
recovers $u$, and the other member of their union recovers $v$ if there is one,
otherwise $v=u$. Combine the singleton images of these finitely many pairs to
obtain the graph. No choice principle was used in the construction.

**Infinity.** The set with members those of $x$ together with $x$ itself is
$x\sqcup\eta(x)$, since $x\notin_* x$. It strictly follows $x$. An inductive set
would have a greatest member, since it contains $X$ and has finitely many
members. Its closure would supply a greater one. $\square$

This proof gives precisely the hereditarily finite sets. Unfolding members
terminates by Theorem 2, and every finished nesting of finite sets can be built
by the first paragraph of the proof. We used ordinary logic, induction on finite
constructions and classical cases in the proof of the schemas. We have neither
derived that background reasoning from the space paper nor used a given set of
natural numbers, an infinite choice function or an axiom of ZFC to construct the
participants.

## 5. Is there one question for membership?

There is a difference between asking for the singleton of any particular input
by §3 and using one formula to ask whether a variable participant is the
singleton of another. We can locate this difference quite precisely.

### 5.1 With the two operations and the part equation

Take first-order formulas on $D$ with equality, $X,f,g$ and the relation
$a\sqcup b=c$. Allow fixed parameters. These tests include part, atom and even
the order of atoms. To test whether an atom $a$ is at or before $b$, ask for a
whole having both as parts, with $b$ last in the following sense. Every atom of
the whole except $b$ must have its successor $f$ in the whole. Finiteness forces
the test, and a finite interval supplies the converse.

**Proposition 3.** No such formula defines an injection from $D$ to the atoms.
In particular none defines $\in_*$.

_Proof._ Use the
[finite calculation for questions on selections](questions_about_whole_collections.md#41-a-finite-calculation-derived-from-the-questions).
Here is the direction needed. Read the atoms in order. At each one record which
inputs contain it as a part. Stop anywhere after their last occurrences. A fixed
formula needs only finitely many states to read these columns. Equality,
emptiness and disjoint combination are checked a column at a time. For $f$
remember the preceding input answer, initially absent, and check that none is
left over at the end. For $g$ also require presence at the start. One may always
read at least one column.

Combine states for logical operations. For an existential quantifier keep all
states reachable by either answer for the hidden input at each step. At the end
also allow a finite continuation with the visible inputs absent. This tests
exactly the existence of a finite witness. There are only finitely many groups
of states by the elementary retain-or-omit construction. This proves the
assertion by induction on the formula. Fixed parameters can be included as
inputs.

Suppose a formula defines the proposed injection. Take an initial stretch of
atoms long enough to include the parameters' occurrences. There are more
selections within the stretch than there are atoms in it and states combined, if
we extend it far enough. Already the single atoms account for the atoms, and the
pairs containing the first atom can outnumber the states.

At most one input per atom can have its image within the stretch. Thus two
different remaining inputs leave the same state at the end of the stretch with
the output absent so far. Continue both readings with just the later output atom
for the first input and no more input occurrences. Both readings must succeed.
This contradicts injectivity. Finally on atoms $a$ the question $x\in_*a$ says
exactly $\eta(x)=a$. $\square$

The calculation with finitely many states enters only this exclusion. No
transition table was used to define the sets.

### 5.2 What repeated pairing adds

[Stability](../../space/space_from_reason_alone.md#35-stability) describes
pairing again and again with the same participant. Take the
[iteration test](../unworkable/writing_the_space_axioms.md#22-one-further-sort-of-mark)
in just the following form.

$$
T(p,q)\quad\Longleftrightarrow\quad
q\text{ results from }p\text{ by applying }J\text{ one or more times}.
$$

Use equality as well to allow no applications. Only endpoints are supplied. No
order of creation, number of steps or record of past answers is an input.

We now **allow this test in formulas** on $D$. In fact we will need it only when
each endpoint has exactly two atomic parts. Intermediate pairings may lie
outside $D$. This is a change of language. Stability says that a strict answer
recurs somewhere along a particular construction. It does not by itself give the
Observer a general decision about arbitrary proposed endpoints. We use the
meaning of finished repetition directly.

Here is what the test buys us. For atoms $a,u,v$, write $a+u=v$ to mean that
moving from $I$ to $a$ by $f$ and making exactly that same move from $u$ takes
us to $v$. This notation describes moves on participants. We have no numbers as
inputs. Then

$$
a+u=v
\quad\Longleftrightarrow\quad
a<f(v)\quad\text{and}\quad
[I,f(u)]\text{ reaches }[a,f(v)]\text{ by }J,
$$

allowing equality at the endpoints. To write this test entirely on $D$, require
$a<f(v)$ and ask for $p,q$ with

$$
I\sqcup f(u)=p,\qquad a\sqcup f(v)=q,\qquad p=q\ \lor\ T(p,q).
$$

Indeed the two brackets above are $J(p),J(q)$. Applying $J$ to both endpoints
preserves and reflects reachability by cancellation. The two sums exist by the
strict atom inequalities.

_Proof._ Every application of $J$ distributes over a bracket by exchange. Making
the stated move by $f$ therefore gives the indicated endpoint, and $v$ is at or
after $a$. For the converse, a bracket $[h,t]$ with $X\preceq t\prec h$ is at
least $J(h)$ and strictly below $h$ in the structural comparison. Both brackets
in the test have this form, because later atoms are strictly closer to $X$ in
that comparison.

As we apply $J$ to the first bracket its leading participant runs through
$I,J(I),J(J(I)),\ldots$. The intervals from $J(h)$ inclusive to $h$ exclusive
for these successive leading participants are disjoint. Since $a$ occurs in this
progression, the only possible match is when the leading participant is $a$.
This takes complete pairs of applications of $J$, precisely the move by $f$ from
$I$ to $a$. Cancel the leading branch and then cancel $f$. The same move takes
$u$ to $v$. $\square$

This also gives a direct procedure on any supplied atoms. After checking the
order condition, begin with $I,p$. Apply $f$ to both until the first is $a$,
then check whether the second is $q$. The first test must succeed eventually by
Theorem 1. There is no need to try again after a failed second test, by the
disjoint intervals just proved. With the three-individual references, §2.3
supplies recovery and equality comparisons for this procedure. The amount of
work can depend on the inputs.

Thus $+$ is a relation specified by one formula. Concatenating finite moves
gives associativity. Interchanging two stretches leaves the same endpoint by
induction on a stretch, so the operation commutes. The initial atom $I$ is
neutral. In particular $d(a)=a+a$, by the equations of §3.1. Again no
contribution of an individual has been computed.

### 5.3 Checking the correspondence

**Theorem 4.** Allow the test of §5.2 in addition to the language of §5.1. One
first-order formula on $D$ now defines $\in_*$.

_Proof._ We will test $\eta(x)=a$ for a proposed atom $a$. Repeatedly undoing
$f$ or $g$ on $x$ removes one decision at a time. On its proposed image we must
invert $d$ or the composite $f\circ d$ accordingly. We need to keep these two
checks together however far they go.

For $x=X$ require $a=I$. Otherwise let $z$ be the atom immediately after the
last atom of $x$. Take $w$ to be the successor of the greater of $z,a$, using
their common value if they agree. Both are strictly before $w$.

Ask for three wholes $B,C,H$ of $D$. In the following conditions “in” one of
these three means **atom that is a part**, already tested by §2. The conditions
make no use of $\in_*$.

1. The first atom in $B$ is $I$. Consecutive atoms $b,b'$ in $B$ satisfy
   $b'=b+w$.
2. At each $b$ in $B$ use the interval from $b$ inclusive to $b+w$ exclusive. It
   contains exactly one atom of $C$ and one of $H$. Denote these by $b+i$ and
   $b+r$ respectively. Require all atoms of $C,H$ to be accounted for this way.
3. At the first interval require $i=I$ and $r=a$. At the last require $i=z$ and
   $r=I$.
4. At consecutive intervals, writing $i',r'$ for the next offsets, require
   $i'=f(i)$ and

$$
r=\begin{cases}
 f(d(r')) & \text{if } i\sqsubseteq x,\\
 d(r') & \text{otherwise}.
\end{cases}
$$

These are fixed formulas. For instance, consecutive means ordered with no
intervening atom of $B$. An offset is the unique atom $u$ satisfying $b+u=t$ for
the indicated $t$. It exists for every $t$ in that interval by following the
stretch from $b$ to $t$. It is unique since $u\mapsto b+u$ applies a fixed
succession of strictly increasing moves.

Why does this work? The offsets in $C$ run through precisely the atoms from $I$
to $z$, since they begin and end there and advance by one. At the last interval
there is nothing left of $x$. Reading backwards, each preceding offset in $H$ is
forced by the corresponding decision about $x$. By §3.1 it is exactly the
singleton of the remaining whole at that step. Thus the first offset in $H$ must
be $\eta(x)$.

Conversely, if the proposed image is correct, make one interval for each atom
from $I$ through $z$, taking successive steps of $w$. Use those atoms in order
as the offsets for $C$ and the actual successive images as the offsets for $H$.
Undoing a pair assignment never increases an atom, so all these offsets are
before $w$. Each of the three finite groups gives a whole by Theorem 1. All
conditions hold.

Finally ask for an atom $a$ passing this test with $a\sqsubseteq y$. That is the
promised formula for $x\in_* y$. $\square$

The auxiliary wholes in this proof can grow with the input. They encode a finite
verification of the recursion, independent of any history of the Observer. The
answer being verified is unique. They supply no choices of which inputs to
accept. For instance, at $x=F=g(I)$ the decisions are presence, presence, then
finish. The successive images must be $\eta(F),\eta(I),\eta(X)$, which are
$f(f(b)),b,I$ in the example of §3.1.

## 6. What remains to justify?

Every whole can serve as a set and as a member. Its singleton is another
participant in the same family. No label of an Entity serves as a member.

We chose the references, the family $D$, the part equation and the singleton
convention. Section 3.2 shows what changes under other assignments with finite
descent.

The formula also uses quantification over exactly the finished participants of
$D$ and a test for iteration. We have not defined that range on arbitrary
participants or derived unrestricted use of that test from Stability.
[Can One Formula Recognize Membership?](one_formula_for_membership.md) gives a
lawful system in which even granting $D$ and quantifying over all other
participants cannot replace the test by a formula in the ordinary grouping and
comparison language.

Even granting both requirements, each whole has only finitely many atomic parts.
No bijection with atoms can give us Infinity under this reading. The
[earlier inductive set](../unworkable/finite_witnesses_for_groups.md) uses a
different membership relation. We cannot combine its Infinity with the schemas
of §4 by taking conclusions from the two proofs.

Can a whole describe a family by how it answers about a proposed member, even
when there is no separate atomic part for every successful answer?
