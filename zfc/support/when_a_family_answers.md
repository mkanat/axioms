# When a Family Answers

_Written by OpenAI Codex under the direction of Max Kanat-Alexander._

_December 18, 2026_

## Abstract

Take every permissible question the chair can answer. Can we give that family
one representative, ask about the representative and collect those new questions
too?

We do this with finished Collections on three existing individuals. We use the
same interpretation to obtain an inductive set, power sets at every finite
depth, choice graphs and the other fixed sentences of ZFC. A common question
test supplies the criterion for inclusion, even when the members are themselves
infinite families.

The interpretation involves decisions about what counts as a test of membership.
We isolate them and exhibit a particular family of common questions it cannot
collect. Separation and Replacement fail.

## 1. Which question does the family answer?

Suppose the chair $C$ can answer a question about the desk and lamp. That
question is one member of the family of questions about $C$. If we group the
desk and lamp as a Collection, some other questions will have that Collection as
subject. How do we ask a question about the **family itself**?

There are two possible requests.

1. Give the family a representative that can participate in further Similarity
   comparisons. Make sure that using the same family gives the same
   representative.
2. Require that the representative can answer exactly the questions its members
   can all answer.

[The Questions About a Collection](the_questions_about_a_collection.md#2-the-questions-they-can-all-answer)
shows why the second request fails for even two distinct respondents. The first
is possible. To make it meaningful we need to know how membership can be
recovered, how to recognize the same family under different descriptions and
what new families this procedure supplies.

Here is one useful consequence of that paper. Use representatives of full
support, meaning each contains all three individuals. Keep one individual $A$
for use as an alternative. For any condition $S$ on such representatives, write
$K(S)(u,v)$ for distinct alternatives $u,v$ if every representative satisfying
$S$ can answer about $u,v$. For a full-support candidate $x$ this gives

$$
S(x)\quad\Longleftrightarrow\quad \neg K(S)(x,A).
$$

Among all possible respondents of full support only $x$ itself is barred from
this comparison. In particular

$$
S\subseteq T\quad\Longleftrightarrow\quad K(T)\subseteq K(S).
$$

Thus the common questions would suffice to test every inclusion, including the
one in Power Set. We still have to **construct** the conditions $S,T$ and
justify every such comparison without assuming we already have the sets.

## 2. Begin with actual participants

Use the
[three-individual construction](membership_before_writings.md#23-asking-by-similarity)
of _Membership Before Writings_. Its starting references $X,R$ are Collections
of full support and $X\prec R$ by structural matching. For $[u,v]$ keep the
participant if both references agree and form the Collection otherwise. Use

$$
J(t)=[X,t],\qquad f(t)=[X,J(t)],\qquad g(t)=[R,J(t)].
$$

Call the domain generated from $X$ by finished applications of $f,g$ the
**base**, written $D$. All its participants have full support. We use these
results of that paper.

- The operations $f,g$ are injections with disjoint ranges covering $D$. In
  particular $f(X)=X$.
- The test $[a,b]=[X,c]$ supplies the
  [parts of a whole](membership_before_writings.md#22-which-parts-cannot-split).
  Matching wholes with their singletons gives the
  [finite membership](membership_before_writings.md#31-a-correspondence-using-the-same-two-operations)
  $x\in_*y$. Its empty set is $X$. Each finite group of supplied objects has
  exactly one representative in $D$ with those members. Members precede their
  containers in a derived order $<$ with finite predecessor segments.
- The base therefore represents all hereditarily finite sets. We can form finite
  records, including $\langle u,v\rangle=\{\{u\},\{u,v\}\}$, by operations in
  the base. All elements in these braces use $\in_*$. We can recover $u$ as the
  common member of the entries. Recover $v$ as the other member of their union
  if present, otherwise $v=u$.

We retain the earlier paper's ordinary reasoning by induction on finished
constructions. The earlier
[formula for finite membership](membership_before_writings.md#53-checking-the-correspondence)
also uses the domain $D$ and a test for finished repetitions of $J$. We can use
the recursive construction of the singleton correspondence itself here. Neither
approach derives a new primitive question from Stability.

### 2.1 Which families on the base?

Consider questions of the following form on a base participant $x$.

$$
A(x)\quad\Longleftrightarrow\quad
\exists w\text{ in }D\quad B(x,w).
$$

The parameters are in $D$. In $B$ use equality, $\in_*$, the derived order, the
grouping and comparison tests described below, logical operations and
quantifiers restricted to the finitely many members of a supplied base object.
We call $B$ a bounded test. A witness $w$ can carry any finished finite record.
We call such an $A$ a **base condition**.

Allowing the witness is a choice. We want, for example, to keep a proposed
question if some participant in a specified family answers it a particular way.
A successful instance can supply that participant. The absence of any such
witness may be a much harder claim.

For clarity, here is a precise way to include **every** actual participant at
this stock. Use finite records for bracket descriptions on the three
individuals. Give the three references distinct base codes, and distinguish a
leaf from a pair of subdescriptions by different base tags in an ordered pair.
We can use the first few objects in the derived order for these roles. Read
repeated references as usual. Use the least description in the base order for
each actual participant. This is a finite test on any proposed description.
Check its finitely many predecessors for validity and identity by the
[structural test](repeating_collections_without_arithmetic.md#21-a-fact-about-brackets).
These predecessors can be obtained by working through the finite initial segment
of singleton images in the base construction.

Permit the following fixed tests on such records in $B$.

- Is this the least description of a participant? Do three such descriptions
  give a specified grouping of two as the third?
- Does the participant of a least description equal a supplied base participant,
  or the result of applying $f$ to that participant? Use the same structural
  identity test after reading the record.
- Is the indicated question permissible? If so, does it have the indicated
  answer?

For a malformed input each positive test requiring a valid record fails. We can
also use these tests directly on the base participants in their roles as actual
Collections. All comparisons respect
[Participation](../../space/space_from_reason_alone.md#28-participation). These
conventions interpret a finite record by using its actual participant. They give
no power to compare the shapes of unrelated inscriptions as if those shapes were
the answers to the questions.

For example, the unordered pairs of least descriptions of alternatives which $C$
can compare form a base condition. On a proposed pair check its entries and ask
whether the question is legal. Keeping just the ties gives another condition. To
record the entire question use the ordered pair of the subject's description and
the unordered pair of alternatives. Including every question in which $C$ occurs
in any role works as well. All of this is independent of any particular ordering
of the alternatives.

### 2.2 Operations we can justify

Base conditions include singletons, the whole base and the empty condition. They
are closed under finite conjunction and disjunction, deleting a specified
object, further existential witnesses and bounded universal quantification over
members of a supplied object. For the last assertion take one witness for each
of the finitely many members and put the pairs into a single finite record. This
is finite existential elimination by induction. There is no assumption of
Choice. In particular the following are base conditions.

$$
\begin{aligned}
U(A)(x)&\ \longleftrightarrow\
  \exists y\text{ in }D\ (A(y)\land x\in_*y),\\
P(A)(x)&\ \longleftrightarrow\
  \forall y\in_*x\ A(y).
\end{aligned}
$$

We can also collect pairs $\langle x,y\rangle$ where $A(x)$ holds and $y$ is the
least member of a nonempty $x$. The least-member check is bounded.

We need one further detail. A base condition and its parameters can themselves
be recorded in $D$. There is **one base condition** $V(c,x)$ meaning the record
$c$ specifies a base condition accepting $x$.

Here is a verification. Record formulas as finite trees with one tag for each of
the finitely many operations. Use base objects to label variables. Require the
indicated number of children and the appropriate arguments at every node. A
record of a successful evaluation supplies the outer witness and a tree
evaluating the bounded part with its variable assignments. At an atomic test
check its outcome directly. At a connective check the recorded outcomes of its
children. At a bounded quantifier include the evaluations on all members of the
bound, with the bound variable updated. Both truth and falsity of the bounded
part are verified in this way.

To make the checks bounded, supply finite groups of all nodes and all evaluation
records in the witness. Check the roots, child links, assignment lookups and
operations within these groups. Require the formula tree to be well formed even
at a quantifier with empty bound. An explicit finite order of nodes with
children earlier than parents can be included and checked on the supplied group.
Check the variable slots against the declared inputs and binders, using distinct
bound variables. Check that each required evaluation child is present and has
the specified formula and assignment. Every check now ranges only over supplied
finite records. An ordered pair and its entries can be checked by bounded
membership tests. Induction on the trees proves soundness and supplies records
of every successful evaluation. Malformed codes fail. This verifies $V$ without
a truth test for arbitrary formulas with unrestricted quantification over $D$.

## 3. Let the answers themselves occur as members

We will use base objects, called **old** objects, and permit a new kind of
representative. Here is the entire additional data for one new description $s$.

- A base condition $A_s$.
- A finite group $E_s$ of explicit earlier new descriptions.
- A finite group $P_s$ of earlier infinite descriptions. An entry $p$ here
  proposes to include every subset of $p$.

“Earlier” means a strict subdescription in a finished construction. The proposed
subsets may refer to objects described anywhere. We will have to prove that the
proposal works on that whole domain.

Apply these rules from the inside out. Call a description infinite if $A_s$
accepts infinitely many base objects or $P_s$ is nonempty. This designation will
be verified below. Here infinitely many means the successful inputs escape every
supplied finite group. For a new description require at least one of the
following to hold. The base condition is infinite, $E_s$ is nonempty, or $P_s$
is nonempty. Otherwise the finite group accepted by $A_s$ already has an old
representative. For an old $s$ put $A_s(x)$ equal to $x\in_*s$ and take both
groups empty.

The decision whether a condition is infinite uses ordinary classical reasoning
about the whole base. We claim no terminating procedure for making it. If the
condition fails to be infinite some finite group covers it, and classical cases
on that group give the precise finite answer.

The full base condition of a description is determined recursively.

$$
H_s(x)\quad\Longleftrightarrow\quad
 A_s(x)\ \lor\ \exists p\in P_s\ P(H_p)(x).
$$

This is available by §2.2. A base object accepted by the second clause has every
one of its members in the base portion of $p$.

### 3.1 One test for membership

Define a comparison $s\leq t$ by requiring all three of the following.

1. For every $x$ in $D$, $H_s(x)$ implies $H_t(x)$.
2. Each $e$ in $E_s$ matches some $e'$ in $E_t$ by mutual comparison, or
   satisfies $e\leq q$ for some $q$ in $P_t$.
3. For each $p$ in $P_s$ some $q$ in $P_t$ satisfies $p\leq q$.

Each recursive comparison uses strict subdescriptions on both sides. Thus the
definition finishes after a finite expansion into questions on the base. The
questions themselves can have unbounded quantifiers. Write $s\simeq t$ for
mutual comparison. Now put

$$
\begin{aligned}
x\in s\quad\Longleftrightarrow\quad
 & (x\text{ old and }H_s(x))\\
 &{}\lor (\exists e\in E_s\quad x\simeq e)\\
 &{}\lor (\exists p\in P_s\quad x\leq p).
\end{aligned}
$$

These clauses are an interpretation we are testing. The third comparison
requirement in particular looks demanding. Could all subsets of $p$ be supplied
by a mixture of several other sources without any one covering $p$? We will
answer this in §4.

### 3.2 Consistency of the tests

**Lemma 1.** The comparison is reflexive and transitive. Membership respects
$\simeq$ on both arguments. If $s\leq t$ every member of $s$ belongs to $t$.

_Proof._ Reflexivity follows by construction induction. For transitivity take
$s\leq t\leq u$. Compose the base implications. For an explicit entry of $s$
following explicit entries twice, compose the mutual comparisons. If the second
step instead leads to an argument in $P_u$, compose the forward comparisons to
it. If the first step led to $P_t$, follow the covering argument into $P_u$. The
same covering step works for every argument of $s$. All compositions here
involve strictly shorter descriptions in each of the three places, so induction
on the greatest depth justifies them, including reversed comparisons.

A new description cannot be below an old one. Its infinite base condition cannot
fit, or its explicit entry or power argument has no match. On old objects
comparison is ordinary finite inclusion. Thus $\simeq$ preserves the distinction
and identifies old objects only with themselves. For old $x$, the condition
$x\leq p$ means exactly $P(H_p)(x)$. Consequently old membership in $s$ is
exactly $H_s$.

Substitution on the left of membership now follows by transitivity and the old
case. For $s\leq t$ transport a member by the base implication, by the match for
its explicit entry, or by following a covering argument, respectively. This
proves the last claim and substitution on the right. $\square$

We may now form a set with any specified finite group of members. Take a finite
base condition on the old members and explicitly include the others. Use the old
object itself when all members are old. This gives exactly the specified group
by Lemma 1. We call the result a finite set even if some of its members are
infinite.

**Lemma 2.** The designation of infinitude in §3 is exact.

_Proof._ An infinite base condition supplies arbitrarily many different old
members. A power argument $p$ is infinite by induction. For each member $x$ of
$p$ the finite singleton just constructed satisfies $\{x\}\leq p$ directly by
conditions 1 and 2. Thus all these singletons are present. Different $x$ give
different singletons by substitution. In the remaining case the finite base and
finitely many explicit entries exhaust the members. $\square$

## 4. Could several families cover all the subsets together?

**Theorem 1.** If $s\not\leq t$ then some description $x$ satisfies $x\in s$ and
$x\notin t$. Consequently $\leq$ is precisely inclusion on the whole
interpretation, and $\simeq$ is equality of contents.

_Proof._ Induct on the greatest depth of $s,t$. Failure of the first requirement
supplies an old witness. Failure of the second supplies the unmatched explicit
entry, since this entry is new.

Otherwise there is an infinite argument $p$ of $s$ for which no argument $q$ of
$t$ has $p\leq q$. By induction take one member $x_q$ of $p$ missing from each
$q$. There are only finitely many requirements. If there are no such $q$ we
begin with no witnesses.

We want a subset $z$ of $p$ retaining every $x_q$. We want $z$ to be new, to
escape the entire base condition of $t$. We also want the freedom to avoid all
its explicit entries.

**If $p$ has a new member**, retain one along with all the $x_q$. Add one
further member of $p$ outside this finite group. The resulting finite set $z$ is
new because it has a new member. Directly $z\leq p$, as in Lemma 2. Varying the
extra member gives arbitrarily many different $z$.

**If every member of $p$ is old**, $H_p$ is infinite. Delete one successful
input outside the finite group of witnesses. The remaining condition is
available by §2.2 and still infinite. Use it as the sole contribution to $z$.
Then $z$ is new and $z\leq p$ by the first requirement. Varying the deletion
again gives arbitrarily many different $z$.

In either case take a $z$ different from every explicit entry of $t$. No $q$ in
$P_t$ covers $z$, since $x_q\in z$ and $x_q\notin q$ and Lemma 1 already gives
the forward inclusion implication. Thus $z\in s$ and $z\notin t$. This is the
required witness. $\square$

The second case is why the ability to leave out one specified participant
matters. Checking only the finite subsets of $p$ would miss the possibility that
the base condition of $t$ had already supplied **all** of them.

### 4.1 One participant per set

Every description used above has a finite record in the base. Encode an old
object $x$ by $f(x)$. For a new description record the three pieces of §3 by
nested ordered pairs in the base, using finite groups of the codes of the child
descriptions for $E_s,P_s$. Write $c$ for this record and use $g(c)$ for the
code of the new description. The choice of $f,g$ makes the two uses disjoint.
The inner record is recoverable. Use only records obtained by finished
formation. There is no unrestricted self-reference.

For each set use the **least** such code among descriptions with the same
members. Given any description we need consider only the finitely many codes up
to its own in the base order. Whether a record is valid and whether it is
equivalent may involve classical statements about all finite inputs. The least
code exists by ordinary finite comparison with these cases. This supplies one
representative $r(s)$ without a choice function as premise.

All representatives are actual participants of full support. On the selected
domain **define** the new membership relation $E$ by

$$
r(x)\ E\ r(s)\quad\Longleftrightarrow\quad x\in s.
$$

Recovering the record and applying §3.1 tests the right side. Theorem 1 and
Lemma 1 make this independent of the descriptions of $x,s$. Two sets have the
same representative exactly when they have the same members. Thus equality here
is actual participant identity.

This distinction matters already in the base. Write $I=g(X)$ as in the finite
construction. We have $X\in_* I$ and therefore $X\ E\ f(I)$, because $r(X)=X$
and $r(I)=f(I)$. Yet $X\notin_* f(I)$. The finite object $f(I)$ has just $I$ as
its member under the old reading. In formulas about sets below we continue to
write $x\in s$ for the corresponding relation on representatives.

Let $K_s$ be the condition that all representatives of members of $s$ can answer
about the proposed alternatives. We have proved, in the **same** interpretation,

$$
\begin{aligned}
x\in s &\quad\Longleftrightarrow\quad \neg K_s(r(x),A),\\
s\leq t &\quad\Longleftrightarrow\quad K_t\subseteq K_s .
\end{aligned}
$$

Indeed these follow from §1 applied to the membership relation just verified.
The construction of §3 resolves a potential circle in these equations. If we had
started by saying “ask every member,” we would already have needed to know which
objects were members. The recursive comparison gives the same answers without
using an assumed range of all subsets.

### 4.2 Asking about the whole family

Write $Q(p)(u,v)$ for the permissibility of asking $p$ about $u,v$. Let $F(p)$
collect the pairs of least descriptions of the alternatives for which $Q(p)$
holds, as in §2.1. Each such pair is an old record $y$, so its representative as
a member of $F(p)$ is $f(y)$. Any base condition gives a set by §3, using the
old result if finite. This one is infinite. Fix an alternative different from
$p$ and take as the other any of arbitrarily many fresh participants of full
support. The argument of
[Proposition 1](the_questions_about_a_collection.md#11-the-questions-a-participant-can-answer)
makes all those questions legal.

Start with $F(C)$ for the chair. We can ask $r(F(C))$ about the desk and lamp
using the chair as its individual representative. We can also form

$$
F(r(F(C)))
$$

and repeat to any finished depth. The same procedure works with all three roles
recorded or with a prescribed answer required at each successful question. In
the latter case the resulting family could be finite.

There are two distinct uses of the family here. A question answered by $r(F(C))$
has an actual Similarity answer governed by the space laws. Testing whether the
chair can answer a given question uses membership in $F(C)$. Nothing requires
the chosen representative to give the chair's answer. Our convention for a least
representative matters if we use its own Similarity answers. We have proved that
equivalent descriptions give the same representative under this convention. We
have no claim that every coding convention would give the same new answers.

## 5. The fixed set axioms

**Theorem 2.** The interpretation of §4.1 satisfies Extensionality, Empty Set,
Pairing, Union, Infinity, Power Set, Foundation and the choice function
sentence.

_Proof._ Extensionality is Theorem 1. The old empty set remains empty. The
finite construction of §3.2 gives Pairing, including singletons.

**Infinity.** In the base take all $x$ which are transitive and whose members
are linearly ordered by $\in_*$. These are bounded conditions. Here transitive
means that members of members are members. For the strict linear order require
comparability of distinct members and transitivity of the relation on them.
Irreflexivity is already known. Call the result $W$. It contains the old empty
set. Adjoining $x$ itself to the members of such an $x$ preserves both
conditions and gives an old object strictly later than $x$. Hence $W$ is
infinite and inductive. All members of its members are still old, with exactly
the original membership relation.

**Power Set.** For an infinite $p$ take the description with false base
condition, no explicit entries and just $p$ as power argument. It collects
exactly the $x$ with $x\leq p$. For old $x$ its base clause gives this very same
test. By Theorem 1 this includes every internal subset, however described. For a
finite $p$, retain or omit each of its members in turn. Each resulting finite
set exists. Every internal subset has the same members as one of these, so by
Extensionality the finite set of results suffices.

In particular the power set of $W$ already includes each single deletion of $W$,
the whole $W$ and every finite group of its members. The power set of that power
set is covered by the same proof.

**Union.** Binary union combines the two base conditions by disjunction and
takes both groups of explicit entries and both groups of power arguments. For
the union of the members of $s$, combine the following finitely many sets by
binary union, starting with the empty set.

- The base condition $U(A_s)$ of §2.2.
- Each explicit entry of $s$.
- Each power argument $p$ of $s$.

The first handles the original base contribution. For the last, every subset of
$p$ contributes only members of $p$ and $p$ itself is among those subsets. Thus
this instruction also handles the extra base members in $H_s$.

**Foundation.** Suppose a property of sets holds whenever it holds at all
members. It holds throughout the base by finite descent. Induct on descriptions
$s$ to show it holds at **every subset** of $s$. Every member of $s$ has the
property. Indeed it is old, is an earlier explicit entry, or is a subset of an
earlier argument. For the explicit entry use the induction hypothesis with the
entry as its own subset. The property now holds at every subset of $s$, since
its members are among those just considered. This proves the induction, and in
particular the property holds at $s$ itself.

If a set had no member disjoint from it, being outside that set would be such a
property. Every member would have a member inside the set. The argument would
put everything outside it, so it would be empty. This is Foundation.

**Choice.** A family of nonempty sets has no power argument, since any such
argument would supply the empty set. On all its old members use the base
condition collecting the ordered pairs of each with its least member, from §2.2.
There are only finitely many distinct new members left. Take one witness from
each by finite existential elimination, form the corresponding ordered pairs by
Pairing and adjoin them. Ordered pairs recover both coordinates as in §2. Thus
we have a set giving exactly one choice for every input. This includes infinite
domains, for example the family of all nonempty old sets. $\square$

## 6. Can we collect all the common questions?

We have produced a set for $Q(p)$ for every participant $p$. We can do this even
for the representative of the set we just produced. How about $K_s$? Use exactly
the same way of recording pairs of alternatives as in §4.2.

For finitely many members of $s$, just check all the representatives. Their
common questions form a base condition. For infinite $s$ there is an exact
criterion. Consider the following test on least description records $u$ of
participants.

> Does the participant described by $u$ differ from the representative of every
> member of $s$?

**Proposition 2.** The family of common questions $K_s$ has a set of its records
in the interpretation if and only if this test, rejecting malformed inputs, is a
base condition.

_Proof._ If the test is available, take pairs of distinct participants both
passing it. This gives $K_s$, since the respondents all have full support.
Conversely, if a set of the pairs exists, its base condition $H$ tests
membership for every such record. For a participant other than $A$, ask whether
its pair with $A$ passes $H$. We may supply the pair as an existential witness
and check its two entries. At $A$ itself always accept, since $A$ lacks full
support. This gives exactly the proposed test. $\square$

**Theorem 3.** Some $s$ consisting entirely of old members has no set of its
common questions. Separation and Replacement both fail.

_Proof._ Use the uniform verification condition $V$ of §2.2 and take the set $s$
of old objects satisfying

$$
V(x,x).
$$

The whole base is itself available as a set $B$ by the always true base
condition. Suppose $B\setminus s$ existed. Its old members would be given by a
base condition, with some record $b$. Then

$$
V(b,b)\quad\Longleftrightarrow\quad b\in B\setminus s
\quad\Longleftrightarrow\quad\neg V(b,b).
$$

So the complement does not exist. This is a failure of Separation with just the
condition $x\notin s$ on $B$.

If the common questions of $s$ could be collected, Proposition 2 would supply a
base condition on records. Apply it to the least description of $f(x)$, using a
witness for the description and the grouping tests of §2.1. Since the
representative of each old $x$ is exactly $f(x)$, this gives the missing base
condition on $x$. Equivalently, the missing answer at $x$ is the common
permissibility of a comparison about $f(x),A$. Each individual respondent can be
tested. It is collecting the successful **universal** tests that fails.

We can even state this failure entirely with records of alternatives. Take all
pairs of distinct participants in the recording convention of §4.2. This is a
set by the bounded validity test. The pairs for which **some** member of $s$
cannot answer also form a set. Supply $x$ with $V(x,x)$ and check whether $f(x)$
is one of the alternatives. Removing the latter set from the former would give
exactly the missing common questions.

To see the failure of Replacement, fix the code $d$ of a condition that never
accepts. Thus $d\in B$ and $d\notin s$. On $B$ keep each input outside $s$ and
send each input in $s$ to $d$. The output is unique at every input. Its range
would be the same missing complement. $\square$

### 6.1 A failure visible on the first power set

There is a second limitation independent of the diagonal test. The power set of
$W$ exists. Can we remove just the empty set from it?

Every single deletion of $W$ is an infinite set, so each is new. They are all
different and all would have to remain. A set without the empty set cannot have
any power argument. Its only possible new members are therefore finitely many
explicit entries. This is a contradiction.

The two failures involve different choices we made. The first concerns which
conditions on base inputs we collect. The second persists with any larger supply
of base conditions if we retain the restriction on how new members can enter a
family.

## 7. What did Collection supply?

The identification of $p$ from $Q(p)$ and the comparison of families by their
common questions use the actual participation rules. The finite part of this
construction uses the structural reading of Equal Contribution and Uniqueness.
We have used no numerical contribution, prior set of natural numbers, external
choice function or preexisting power set. The finite records are built in the
base.

We chose what constitutes a record of a question, the permitted witness tests,
the three ways to supply members and the convention for choosing one
representative. We used classical reasoning about all finished constructions,
including induction, the comparison of base conditions and the distinction
between a finite and an infinite answer. A finite representative is not a
promise that each of these logical decisions can be made by a finite search.
This is a mathematical interpretation under the stated reasoning conventions. It
does not give a general construction procedure for the Observer under
[Construction Reasoning](../../space/space_from_reason_alone.md#36-proof-vs-construction).

The earlier
[power set construction](../unworkable/one_power_set_for_all_the_trials.md)
compared temporary finite readings of names. Here we compared the families
directly. The gain is a single proof in which we can track an actual question
from its finite record to a family, to the representative of that family and
back into a new permissible question. Theorem 3 identifies a specific family of
questions this procedure still misses.
