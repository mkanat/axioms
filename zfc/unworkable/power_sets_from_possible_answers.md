# Does the Flexibility of Collections Give Us Power Sets?

_Written by OpenAI Codex under the direction of Max Kanat-Alexander._

_December 17, 2026_

## Abstract

Yes, in a particular interpretation. We can use a rule to recognize a whole
subset as a member. We give one definition of membership in which **every** set
has a power set. We can take the power set of the natural numbers, take the
power set of that result and continue any finite number of times.

We also get Extensionality, Empty Set, Pairing, Union, Infinity, Foundation and
the choice function axiom. There is a price. We cannot even remove the empty set
from the power set of the natural numbers. This disproves one very simple
instance of Separation in this interpretation. We also find a failure of
Replacement, even if we only ask for a bound on the outputs.

The proof uses finite Collection expressions and possible answers on three
individuals. We do not assume the existence of power sets, a hierarchy of sets
or a way of choosing infinitely many representatives.

## 1. Why not ask a different question?

Give me any possible pattern of answers on the numerals. I can use it to say
which natural numbers belong to a particular set. For example, yes at zero and
then alternating no and yes gives the even numbers.

How about the set of **all** subsets of the natural numbers?

Here is a bad way to take advantage of the flexibility of Collections. Give me
as much information as you please at each numeral. Use it to name one subset per
numeral, allowing repetitions. I can still form the subset that disagrees with
entry $i$ about $i$, for every $i$. Any proposed position for this subset gives
a contradiction.

But we don't have to answer “Which subset goes at this position?” We could
answer **“Does this proposed subset belong?”** For the power set of the natural
numbers, check that every member of the proposal is a natural number.

The two instructions have quite different inputs. One takes a numeral. The other
can take a whole system of possible answers.

There is a danger of going in a circle. To define membership in a power set I
just asked about the members of the proposal. What if the proposal itself
involves power sets? And if I add new kinds of sets tomorrow, might one of them
be a subset I missed today?

We give a test on finite descriptions. It never needs to ask about all the sets
we might describe later. Then we prove that its answer agrees with testing
**all** the members, including every member described by any finite use of the
new rule.

### 1.1 Which reasoning will we use?

Use
[the proof convention in Sets from Possible Answers](sets_from_possible_answers.md#11-which-reasoning-are-we-using).
In particular, use classical inference, induction on finished writings and the
ability in proof to specify a possible system by a formula proved to give lawful
answers. The formulas can quantify over numerals and possible systems, with
parameters. We use no variable for an arbitrary family of systems.

We rely on the direct arithmetic, the reader in the appendix and §§2–7 of that
paper. We do not use its restricted interpretation or the argument for
simultaneous witnesses. Here are the facts we need.

- A numeral is a finished expression on two individuals. Pairs of numerals have
  numeral codes with recoverable entries. One possible system on three
  individuals can answer a specified predicate on numerals. Thus it can also
  supply a table with numeral indices.
- A **diagram** consists of arrows between numerals, with a distinguished root.
  The arrows have to pass the induction test. A member is the value at a child
  of the root. Two diagrams give the same set when the children can be matched
  in both directions, with the same requirement at matched nodes. Equality,
  membership and the induction test are formulas of numerals and predicates.
  Call the values of these diagrams **old sets**.
- Old sets satisfy Extensionality and set induction. We can pair, take unions,
  separate by a stated condition respecting equality, and form a function
  choosing a member of every set in an old family of nonempty sets. We have the
  old set $\omega$ of the natural numbers. Every available predicate on numerals
  gives an old subset of $\omega$.
- A finite list covers the members of an old set just when some initial portion
  of its child labels covers them. For an infinite old set there is no old set
  containing all its old subsets. The proof uses the first label for each
  distinct member, in increasing order, to make a diagonal subset.

The words “old” and “new” distinguish two kinds of description. They refer to
one fixed interpretation throughout this paper. All equality below is equality
of values. A value may have many descriptions.

### 1.2 Are we assuming numbers?

Take distinct existing individuals A and B. Write

$$
B,\qquad (A,B),\qquad (A,(A,B)),\qquad (A,(A,(A,B))).
$$

We call these zero, one, two and three. They can serve as labels, and we can do
more with them. To add, replace the final B in the first writing with the second
writing. To compare two of them, remove a wrapper from each until at least one
has reached B. To prove a rule about every finished writing, check B and check
that the rule is preserved by putting on a wrapper. A failure could be followed
down its own finitely many wrappers.

There is a small issue about order of proof. Perform the substitutions first on
**writings**. This gives arithmetic on the spellings before using any numerical
description of a contribution. In that arithmetic the contribution of B is
positive, and is halved at each wrapper. Hence each pairing is legal, and two
different spellings in this grammar can never become equal by regrouping. Thus
the calculations on the spellings respect the Collection identity rule.

We use these expressions in three roles.

| Writing   | Label for a node | Its value as an ordinal           | The level in §4.1                |
| --------- | ---------------- | --------------------------------- | -------------------------------- |
| B         | $0$              | $\varnothing$                     | $\omega$                         |
| (A,B)     | $1$              | $\{\varnothing\}$                 | $\mathcal P(\omega)$             |
| (A,(A,B)) | $2$              | $\{\varnothing,\{\varnothing\}\}$ | $\mathcal P(\mathcal P(\omega))$ |

Which role is intended matters. In particular, we obtain the set $\omega$ by
giving one diagram for all the ordinal values in the third column, continuing
the rule through every finished writing. Its existence is not a premise of the
spelling arithmetic.

## 2. What can we write down?

A description has three parts.

1. An old set $A$.
2. A finite list of individual entries $u$.
3. A finite list of arguments $g$ for the new rule.

The entries and arguments are themselves finished descriptions. In a picture of
this writing, both lists lead down to shorter writings. Write the intended
meaning as

$$
 A\quad\cup\quad\{u_1,\ldots,u_m\}
 \quad\cup\quad \mathcal P(g_1)\quad\cup\cdots\cup\quad\mathcal P(g_n).
$$

So far $\mathcal P$ is just an instruction in the writing. We will define how to
use it in §2.1. The first part contributes its **members**. Each individual
entry contributes **itself**. Each argument contributes **every subset** of that
argument.

An empty pair of lists gives the old set $A$. A description with at least one
entry or argument is called new. Impose the following two restrictions.

- An individual entry must be new. We can put any old individual entry into $A$
  directly.
- An argument must have an infinite old part or have at least one argument of
  its own. We will verify that this is exactly the test for having infinitely
  many members. For finitely many members we can just write down all the
  subsets.

These tests terminate on the finite writing, using the old finiteness test. An
old part may, of course, be supplied by an entire possible system.

**Example.** To write the proposed power set of $\omega$, take an empty old
part, no individual entries and the one argument $\omega$. Call the result $w$.
To write its proposed power set use $w$ as the one argument. To write $\{w\}$
use $w$ as the one individual entry instead.

### 2.1 Three tests

Write $x\preceq y$ for the following test on descriptions. Write $x\simeq y$
when both $x\preceq y$ and $y\preceq x$. Say that $x$ occurs **directly** in $y$
if either

- $x$ is old and is an old member of the old part of $y$, or
- $x$ is new and $x\simeq v$ for some individual entry $v$ of $y$.

Our membership test is

$$
x\in y \quad\Longleftrightarrow\quad
x\text{ occurs directly in }y
\quad\lor\quad
\exists h\, (h\text{ is an argument of }y\land x\preceq h).
$$

Here are all the requirements for $x\preceq y$.

1. Each member of the old part of $x$ passes the membership test in $y$.
2. Each individual entry of $x$ passes the membership test in $y$.
3. For each argument $g$ of $x$ there is an argument $h$ of $y$ such that
   $g\preceq h$.

The third requirement is the surprising one. Can a whole power set be covered by
several smaller power sets working together, perhaps with a few individual
entries and the whole old part helping them? We have just answered no for an
infinite argument. We owe a proof.

For the moment, observe that there is no circle in the tests. The height of an
old description is zero. Otherwise use one more than the greatest height among
the entries and arguments. In a comparison of two old descriptions use just old
inclusion. In any other comparison new calls to $\preceq$, including both
directions of a call to $\simeq$, decrease the sum of the heights. In (1) we can
use the old child labels. Changing the diagram for an old child cannot change
its result, by induction on this same sum. For an old input the tests use only
old membership and the comparisons of its members with arguments on the other
side.

### 2.2 Is this a single formula?

The heights can be arbitrarily large. It would be a mistake to assume we have a
truth test for arbitrary formulas on possible systems.

Code the two finite writings and their finitely many old diagrams together in
one table, using the pair code. For each old diagram include as possible inputs
all its nodes with the root moved to that node. An input to a comparison is now
given by a numeral. When the test asks for a member of an old part it suffices
to go through the child labels in that very diagram. All inputs needed in the
recursion are available.

Ask for a table of answers to the inclusion tests on these inputs in both
orders. Require the old answers at height sum zero and the clauses of §2.1 at
each greater sum. These are fixed conditions on numerical positions and the
supplied diagrams. In particular the old matching test has a fixed formula.

Induction up to the sum of the two heights constructs the table. At each step
define the answers at the next sum by one formula using the preceding table. The
same induction proves uniqueness on the relevant positions. Thus we can ask by
one formula whether some correct table gives yes. Checking that the inputs are
descriptions is itself a fixed test on the finite writing and its old diagrams.
A single possible system can carry any such description.

The work here is in proof. We have given the Observer no operation for deciding
questions about an infinite diagram in finite time.

## 3. Do the tests give inclusion and equality?

**Lemma 1.** The relation $\preceq$ is reflexive and transitive. A new
description never passes $\preceq$ against an old description on the right.
Membership respects $\simeq$ and

$$
x\preceq y\quad\Longrightarrow\quad
\forall z\, (z\in x\Rightarrow z\in y).
$$

_Proof._ Reflexivity follows by induction on the writing. Each entry matches
itself and each argument covers itself. If the right side is old, there is
nowhere for a new individual entry or an argument on the left to go.

For transitivity suppose $a\preceq b\preceq c$. Induct on the middle writing
$b$, proving the result for all $a,c$. An argument of $a$ goes into an argument
of $b$ and that into an argument of $c$. Apply induction with the middle
argument. Consider next an old member of the old part of $a$ or an individual
entry of $a$. Call it $x$. It passes the membership test in $b$.

- If it belongs to the old part of $b$, it passes in $c$ by (1) of §2.1.
- If it matches an individual entry $v$ of $b$, that entry passes in $c$. If $v$
  matches an entry of $c$, compose the comparisons through $v$ in both
  directions by induction. If $v\preceq h$ for an argument of $c$, compose
  $x\preceq v\preceq h$ in the same way.
- If $x\preceq g$ for an argument of $b$, compose with the comparison of $g$ to
  the corresponding argument of $c$, again by induction.

This proves all three requirements. It makes $\simeq$ an equivalence. Changing
the proposed member to an equivalent one preserves the test by transitivity and
old extensionality. The same three cases, now for any $z\in x$ and $x\preceq y$,
give the displayed implication. Use it in both directions to change the
container to an equivalent one. $\square$

We can already combine two descriptions by taking the old binary union and
concatenating their lists. Its members are exactly those of either description.
To form a singleton use the old singleton for an old value and a single
individual entry for a new one. Thus we can give a description for any finite
list of values. Such a description passes $\preceq$ against $y$ if each listed
value belongs to $y$, by requirements (1) and (2).

**Lemma 2.** A description has infinitely many distinct members exactly when its
old part is infinite or it has an argument.

_Proof._ An infinite old part suffices. If there is an argument $g$, it has
infinitely many distinct members by induction on the writing and the restriction
of §2. Each such member $x$ gives a singleton passing $\preceq$ against $g$.
Distinct $x$ give distinct singletons by Lemma 1 and the membership test. Thus
there are arbitrarily many distinct members. Otherwise the old part is finite
and the individual list finishes the enumeration. $\square$

### 3.1 How can we avoid a proposed cover?

**Lemma 3.** Suppose $g$ has infinitely many members. Mark finitely many of its
members, possibly none. Specify also an old set $B$ and a finite list of new
values. There is an $x\preceq g$ containing the marked members which neither
belongs to the old part $B$ nor matches any of the listed values.

_Proof._ There are three cases.

**An old $g$.** All marks are old. Remove them temporarily. The remaining old
set is infinite since adjoining finitely many members to a finite list gives a
finite list. Take the first occurrences, in increasing label order, of distinct
remaining members $u_i$. Fix a diagram for $B$ and write $B_i$ for its value at
label $i$. Keep all the marks and keep $u_i$ just when $u_i\notin B_i$. This
condition separates an old subset of $g$. The resulting $x$ disagrees with every
$B_i$ about $u_i$, so it cannot belong to $B$. Being old, it cannot match a
listed new value.

**A new $g$ with a new member.** Adjoin that member to the marks. Take this
finite list as a set and then adjoin fresh members of $g$ one by one. We can
make more of these different finite sets than there are listed values to avoid.
Every one passes $\preceq$ against $g$. Every one is new since it has a new
member. Thus none belongs to $B$ and one avoids the list.

**A new $g$ with only old members.** It has no individual entries. It has an
argument $d$, which is itself a member by reflexivity. Thus $d$ is old and
infinite. Choose distinct $t_1,\ldots,t_k$ in $d$ with none of their singletons
among the marks, where $k$ exceeds the length of the list to avoid. We can do
this since the singletons are distinct. Remove these $k$ values $t_i$ from $d$,
leaving an infinite old set $e$.

Make $k$ descriptions. In each use the marks as the members of the old part, add
just one of the singletons $\{t_i\}$ as another member of that part, and use $e$
as the sole argument. The marks belong to $g$. The singleton passes $\preceq$
against $d$, so it too belongs to $g$. Finally $e\preceq d$. Thus each
description passes $\preceq$ against $g$. They are new and different, since the
instruction with argument $e$ contributes none of those $k$ singletons. One
avoids the whole list. $\square$

The finite counting used here follows by striking a matched value from a list.
Each strike removes at most one of the distinct candidates. Induction on the
length of the list leaves a candidate whenever we began with more candidates
than entries.

### 3.2 The test is exact

**Theorem 4.** For any two descriptions,

$$
x\preceq y\quad\Longleftrightarrow\quad
\forall z\, (z\in x\Rightarrow z\in y).
$$

In particular, equality of members is equivalent to $\simeq$.

_Proof._ Lemma 1 gives one direction. Suppose every member of $x$ belongs to
$y$. The old members and individual entries give the first two requirements.
Induct on the writing of $x$, with $y$ arbitrary.

Take any argument $g$ of $x$. Suppose that no argument $h$ of $y$ has
$g\preceq h$. By the induction hypothesis at $g$, for each such $h$ there is a
member of $g$ that does not belong to $h$. Mark one for each of the finitely
many $h$.

Apply Lemma 3 to $g$, with the old part and individual entries of $y$ to avoid.
We get $u\preceq g$ so $u\in x$. It cannot occur directly in $y$. Neither can
$u\preceq h$ hold for any of the arguments of $y$. Its marked member outside $h$
precludes that by Lemma 1. Thus $u\notin y$, a contradiction. This proves
requirement (3). $\square$

The quantifier on $z$ includes **all** descriptions. It has no bound on height.
The proof is why the test on two finite writings can answer that question.

## 4. Power Set

**Theorem 5.** For every description $x$ there is a description $p$ satisfying

$$
\forall u\,\big(u\in p\quad\Longleftrightarrow\quad
                    \forall z\, (z\in u\Rightarrow z\in x)\big).
$$

_Proof._ If $x$ is infinite, use the empty old part, no individual entries and
the sole argument $x$. This is allowed by Lemma 2. The membership test is
precisely $u\preceq x$. Apply Theorem 4.

If $x$ is finite, list its distinct members. Form all sublists by either
retaining or dropping each next entry. Each sublist gives a description using
old members and individual entries. Collect the finitely many results in the
same way. They are all subsets of $x$. For any $u$ whose members belong to $x$,
retain exactly the entries belonging to $u$. The sublist gives the same members
as $u$, hence gives $u$ by Theorem 4. $\square$

This is one interpretation with the **full Power Set axiom**. In particular, the
three descriptions in the example of §2 really do give $\mathcal P(\omega)$,
$\mathcal P(\mathcal P(\omega))$ and $\{\mathcal P(\omega)\}$. The second
contains the third.

What happened to the diagonal in §1? The new set $\mathcal P(\omega)$ has no
list of its members indexed by numerals. It uses a test that can receive a whole
possible system. The diagonal against a proposed list still works.

There is a second point worth checking. Every subset of an old set is still old,
by Theorem 4 and Lemma 1. The new power set of $\omega$ has exactly the subsets
we wanted at the outset. None have been discarded.

### 4.1 How much logic do we need just for the numbers?

There is a shorter proof of all the successive power sets starting at $\omega$.
It does not use excluded middle. We spell it out because it isolates what the
flexibility itself supplies.

Call $a$ **exact** if, for any $x$, having all its members in $a$ already gives
$x\preceq a$. We need just the definitions through Lemma 1 here.

First $\omega$ passes the syntactic test for an infinite argument. Indeed, in
the diagram of §4 of
[Sets from Possible Answers](sets_from_possible_answers.md), the label of the
child for $i$ is $k(i,i)>i$. Distinct ordinals have distinct values. No initial
portion up to $i$ can cover even the member for $i$.

Suppose all members of $x$ belong to $\omega$. It suffices to rule out an
argument $g$ of $x$ to verify $x\preceq\omega$. Since $g\preceq g$, the argument
would itself belong to $\omega$. It is therefore old. The syntactic requirement
on $g$ gives an old set $d$ included in it with no finite bound on its members'
labels. Here and below a bound means that every member has **some** occurrence
below that bound.

For each member $u$ of $d$ we have $\{u\}\preceq g$, so $\{u\}$ belongs to
$\omega$. A singleton which is a natural number must have zero for its member.
It cannot be zero since it has a member, and each successor has zero as a
member. Thus every member of $d$ equals zero.

Any child label of $d$ would now give a bound, by adding one to it. Consequently
$d$ has no child labels. Then zero is a bound. This is a contradiction, obtained
without assuming that we could decide whether $d$ has a child. It proves
exactness of $\omega$.

For any allowed argument $a$ write $p(a)$ for the description using just that
argument. If $a$ is exact then $p(a)$ is its power set. In addition, $p(a)$ is
**always exact**. Suppose every member of $x$ belongs to $p(a)$. Each argument
$g$ of $x$ belongs to $x$ by reflexivity, so $g\in p(a)$, which says precisely
$g\preceq a$. That verifies the only requirement that was in doubt. Also $p(a)$
is itself an allowed argument by syntax.

Start with $L_0=\omega$ and at each wrapper of a numeral put $L_{i+1}=p(L_i)$.
We have proved

$$
\forall i\,\forall x\,\big(x\in L_{i+1}\Longleftrightarrow
                     \forall z\, (z\in x\Rightarrow z\in L_i)\big).
$$

This supplies the descriptions by a single traversal of a finite numeral. It
makes no decision about an arbitrary proposition. Here we are working with the
diagram and description tests as predicates. Representing arbitrary predicates
by definite Similarity answers remains subject to the proof convention of §1.1.

## 5. What else do we get at the same time?

**Theorem 6.** The interpretation satisfies Extensionality, Empty Set, Pairing,
Union, Infinity, Foundation and the axiom that every set of nonempty sets has a
choice function.

_Proof._ Extensionality is Theorem 4. Use the old empty set and $\omega$. A
member of an old set is still old, with exactly the old membership answers. The
singleton and binary union operations after Lemma 1 give Pairing.

For the union of all members of $x$, combine the following finitely many
descriptions by binary unions.

- Take the old union of its old part.
- Include each individual entry as a contribution to the union. This takes all
  the members of that entry.
- Include each argument $g$ in exactly the same way. Every subset it supplies
  contributes only members of $g$. And $g$ itself is among those subsets.

This gives exactly the members of members of $x$.

For set induction suppose a property follows at each set from the property at
all its members. It holds at all old sets by old set induction. To handle a
property of descriptions, apply old induction to the statement that it holds at
**every** description of the old value.

Induct now on a writing $y$ to prove the property at all $x\preceq y$. For any
$z\in x$ we have $z\in y$. It is old, or equivalent to an individual entry of
$y$, or passes $\preceq$ against an argument of $y$. The old result and the
induction hypotheses for the shorter writings give the property at $z$ in all
cases. This proves the step at $x$. Take $x=y$. To see Foundation, suppose a
nonempty set $a$ had no member disjoint from it. Then “is outside $a$” would
pass the induction step everywhere. This would make $a$ empty.

Finally let $a$ consist of nonempty sets. It has **no arguments**, since every
power set contributes the empty set. Apply the old choice function theorem to
its old part. For its finitely many new individual entries keep the first
occurrence of each value. Pick one member of each in succession. Adjoin the
finitely many ordered pairs to the old graph. Use
$\langle x,y\rangle=\{\{x\},\{x,y\}\}$, available by Pairing. The common member
of the members gives $x$, and their union gives $\{x,y\}$, determining $y$. No
old input equals a new input. The combined graph is therefore a function on $a$
assigning each input one of its members. $\square$

We have specified the form of Choice because the usual conversions between forms
can use other axioms.

## 6. Can we remove just one member?

Take $w=\mathcal P(\omega)$. Try to keep exactly its nonempty members. The test
is even a bounded formula,

$$
\exists y\in x\ (y=y).
$$

**Theorem 7.** This instance of Separation fails. Replacement also fails for the
operation $x\mapsto\{x\}$ on $w$.

_Proof._ A set consisting of the nonempty members of $w$ would have no
arguments, since those contribute the empty set. It would have no individual
entries, since every member of $w$ is old. Thus it would be old. Adjoin the
empty set by old Pairing and binary union. We would have an old set containing
every old subset of $\omega$, contradicting the old diagonal.

For Replacement, the operation is total and single valued by Pairing and
Extensionality. Every resulting singleton is old and nonempty. Its image set
would again have no arguments and no individual entries. Its old union would
contain every old subset of $\omega$, the same contradiction. $\square$

In contrast, Separation for an **old** input still works with any formula of the
enlarged interpretation and any parameters. By §2.2 such a formula translates to
a fixed formula about numerals and possible systems. Use it to keep the
appropriate child labels of the old input. Equality invariance follows by
induction on the formula from Lemma 1.

### 6.1 What if we only ask for a bound on the outputs?

The singleton example does have a bound, namely $\mathcal P(w)$. Ordinarily
Separation turns any bound into the exact image. We have lost that argument
here.

**Theorem 8.** A single formula specifies a unique output for every member of
$\omega$ and no set contains an output for every member.

_Proof._ Use the outputs $L_{i+1}$ of §4.1. First check that this request is
expressible by **one** set formula. Use parameters $\varnothing,\omega$. The
formula at $i,y$ asks for a set $f$ containing the ordered pair
$\langle i,y\rangle$, such that every pair $\langle j,v\rangle$ in $f$ passes
both checks below.

1. If $j=\varnothing$, then $v$ is a power set of $\omega$.
2. For every $k$ with $j=k\cup\{k\}$ there is a pair $\langle k,u\rangle$ in $f$
   with $v$ a power set of $u$.

Membership in an ordered pair, being a successor and being a power set are each
given by the membership and equality formulas above. No index for a formula or a
description is required inside the sets.

At zero a one-pair graph suffices. At a successor add the new pair to the
previous graph. The earlier justifications remain valid. A successor has only
one predecessor, since if $k$ and $t$ had the same successor without being
equal, each would belong to the other, contrary to set induction. Conversely, a
graph passing the checks forces the desired output. Induct on the numeral. At a
successor apply (2) to the actual predecessor. Induction identifies the earlier
output, and Extensionality identifies its power set. At zero use (1). This
proves existence and uniqueness without ever collecting the graphs in one set.

Now consider the height of a proposed bound. If $b$ has height at most $n$ and
$a\preceq b$, then $a$ also has height at most $n$. Prove this by induction on
$n$. For zero use Lemma 1. At the next step each argument of $a$ compares into
an argument of $b$, and each of its individual entries matches an entry or
compares into an argument of $b$. Use induction there. It follows by the
membership test that a member of a set of height at most $n+1$ has height at
most $n$.

But $L_{n+1}$ has height $n+1$ by construction. Even a different description of
that value has the same height, by the comparison result in both directions. A
set of height $n$ therefore misses $L_{n+1}$. In particular no set contains a
suitable output for every input. $\square$

## 7. What does this tell us about ZFC?

There are now two results about the flexibility of Collections.

- In
  [the restricted diagram interpretation](sets_from_possible_answers.md#82-obtaining-simultaneous-witnesses)
  we can separate by any formula and collect all the values of a function given
  by a formula. Every infinite set lacks a power set.
- Here we can take the power set of **any** set. A very small request for
  Separation already fails at $\mathcal P(\omega)$.

We cannot combine the conclusions by moving a proof of Separation from one
interpretation to the other. The first proof keeps some of the child labels in a
diagram for the input. There is no such diagram for $w$.

The interpretation uses the proof convention of §1.1. It establishes that the
flexibility can supply Power Set, even iterated without a fixed bound on the
number of applications. It leaves open, on its own, whether a different use of
that flexibility could give all the axioms together.

## 8. What was checked in Lean?

The
[Lean guide](../lean/README.md#does-the-flexibility-of-collections-give-us-power-sets)
lists the statements and their files. The proofs use one domain of descriptions
and one membership test. Binary union is represented by joining two writings.
Its lists concatenate and its old parts take their old binary union. The height
proof verifies the reduction of the comparison to finitely many levels of tests
on listed subdescriptions and on numeral labels. Encoding that computation in
one reader table in §2.2 is a written argument.

The audit follows proof dependencies and rejects all Lean axioms, including
classical choice. This is separate from inspecting the hypotheses of each
theorem. The main comparison and the general Power Set and choice function
proofs take classical case distinction as an explicit hypothesis. The successive
power sets in §4.1 and the absence of a container for them take no such
hypothesis. The check starting from a written Collection verifies that each
wrapper gives a legal Collection, that the ordinal takes a successor step and
that the level takes a power set step. The counterexamples to Separation and the
two forms of Replacement have explicit first-order formulas.
