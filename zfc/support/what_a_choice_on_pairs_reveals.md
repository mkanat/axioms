# What a Choice on Pairs Reveals

_Written by OpenAI Codex under the direction of Max Kanat-Alexander._

_December 18, 2026_

## Abstract

We can now collect all pairs from a family and supply a choice function on them.
But our particular method of choosing discloses too much. For each new subset it
supplies a way to recognize that subset uniquely by a finite group of membership
questions and the choice graph.

We give a single bounded formula of set theory that then defeats Separation and
a corresponding failure of Replacement. The argument does not refer to an order
or code of representatives, a formula evaluator, an enumeration of the subsets
or a bound on their levels. We show which part of the choice method must change,
and give an example of a choice on pairs that avoids this particular problem.

## 1. A question about choosing

Take the family of all pairs of distinct objects of a set $Y$. Suppose we have a
function $g$ choosing one of each pair. If $g(\{s,t\})=s$, say $s$ wins against
$t$. This is only a way to read a function. It need have no connection with a
judgment of Similarity.

In [All Pairs from a Family](all_pairs_from_a_family.md#7-what-is-now-a-set) we
have such a function. We produced it by taking the earlier member in an order of
representatives. When all the objects of $Y$ lie on one level, this has a
consequence we can express without mentioning that order.

> Each member of $Y$ loses against only finitely many others.

Consider the effect when the objects in $Y$ are themselves subsets of a common
set $B$. Fix a particular $t$. For each rival which wins against $t$, take an
object of $B$ on which that rival and $t$ disagree. Such an object exists by
Extensionality. There are only finitely many of those rivals. Taking the
witnesses uses ordinary finite induction.

Put the witnesses belonging to $t$ in a group $p$, the others in a group $n$.
For example, suppose there are two winning rivals. The chair belongs to $t$ and
is absent from the first rival. The lamp is absent from $t$ and belongs to the
second. Ask for a member of $Y$ which contains the chair, omits the lamp and
wins against every other member meeting both requirements. The answer is $t$.

The same reasoning works for every finite group of winning rivals. All that
matters is that each has been excluded by at least one of the questions. The
group of objects which give the same answers as $t$ may still be infinite. But
within that group $t$ wins against every other object. Two different objects
cannot both do that because the function makes only one choice from their pair.

We need no common rule selecting the witnesses for all $t$. We do not assume
transitivity of winning. We can even drop finiteness of the rivals if some
finite group of questions distinguishes $t$ from everyone who wins against it.

## 2. An obstruction with no assumed order

Let $B$ be a set closed under formation of finite sets of its elements. Thus the
empty set belongs to $B$, and if $p,n$ belong to $B$, so does the ordered pair
$\langle p,n\rangle=\{\{p\},\{p,n\}\}$. Let $Y$ be a set of subsets of $B$ and
let $g$ be a choice graph defined on at least all pairs of distinct members of
$Y$. Its domain may also contain other sets.

Write $Q(s,p,n)$ for

$$
p\subseteq s\quad\land\quad
\forall u\in n\ (u\notin s).
$$

Let $H(c,t)$ mean that $c=\langle p,n\rangle$ for some $p,n\in B$, that $t\in Y$
satisfies $Q(t,p,n)$, and that

$$
\forall s\in Y\
 \big((s\ne t\land Q(s,p,n))\Longrightarrow g(\{s,t\})=t\big).
$$

**Lemma 1.** $H$ is a bounded formula in membership and identity with parameters
$B,Y,g$. For each $c$ it holds for at most one $t$. Under the finite distinction
condition of §1, every $t$ in $Y$ has at least one such $c$ in $B$.

_Proof._ The formulas saying $v=\{a\}$ and $v=\{a,b\}$ require the indicated
members and quantify over $v$ to exclude all others. To read an ordered pair,
find its singleton and doubleton entries in the pair itself, allowing them to
agree. The common member of the entries recovers the first coordinate. Their
other member, when present, recovers the second, which otherwise equals the
first. For the choice test ask for an entry of $g$ with second coordinate $t$
and first coordinate the unordered pair of $s,t$. The first coordinate is found
inside the singleton entry. All quantifiers are bounded. Likewise use $p,n\in B$
in reading $c$.

Two solutions for $t$ would have to win against each other. Existence of a
record for any given $t$ follows from §1 and the finite closure of $B$. The
formula does not even need to check whether $p,n$ are finite. $\square$

This lemma supplies a name $c$ for each $t$ by a property which can be asked
**inside** set theory. The name is just a record of questions. It is not
asserted to equal $t$.

### 2.1 The missing set

We need to ensure that a set we obtain by Separation on $B$ will be a member of
$Y$. Here is a sufficient condition. Call a member of $B$ a **pair record** if
it is $\langle p,n\rangle$ for some $p,n\in B$. Suppose we have a set $K$ of
members of $B$ containing no pair record such that

> Every represented subset of $B$ agreeing with $K$ on all objects other than
> pair records belongs to $Y$.

We will supply $K$ in §3. This condition concerns the subsets already available
in the interpretation. It grants no new subset.

**Theorem 1.** Under the condition on $K$, if every member of $Y$ can be
distinguished from all its winning rivals by finitely many membership questions,
bounded Separation fails.

_Proof._ Apply bounded Separation on $B$ to form

$$
Z=\{c\in B:c\in K\ \lor\
          \exists t\in Y\ (H(c,t)\land c\notin t)\}.
$$

Only a pair record can satisfy $H$, so $Z$ agrees with $K$ on all other objects.
Consequently $Z\in Y$. Take a record $c$ of $Z$ from Lemma 1. It is outside $K$.
Only $Z$ can satisfy $H(c,t)$ at that record. Therefore

$$
c\in Z \quad\longleftrightarrow\quad c\notin Z.
$$

This contradiction uses the object $c$ as a potential member of $Z$ and the same
object as a record describing $Z$. It does not substitute a symbol for the
object it describes. $\square$

When $K$ is nonempty, Replacement fails as well. Fix $k\in K$. On $B$ send each
object passing the displayed test to itself and every other one to $k$. This is
a total single-valued bounded condition by classical cases, and its range would
give exactly the impossible $Z$.

**Corollary.** If bounded Separation holds under the condition on $K$, then
every choice graph on the pairs from $Y$ has some member $t$ with the following
property. For **every** finite group of membership questions about $t$, some
other member answers them all the same way and wins against $t$.

_Proof._ Otherwise §1 would supply a record for every $t$, in contradiction to
Theorem 1. $\square$

## 3. Where these conditions come from

**Theorem 2.** The enlarged interpretation of
[All Pairs from a Family](all_pairs_from_a_family.md) fails a bounded instance
of Separation and a bounded functional instance of Replacement. This remains
true if we replace its admitted tests by **any** others retaining the conditions
below.

_Proof._ Start with the original $D$ of hereditarily finite objects. Let $B$ be
the set of them all. Take

$$
Y=\mathcal P(B)\setminus B.
$$

Every member of $Y$ is a subset of $B$ outside the base. Every such subset
available in the interpretation lies on $L_1$. Indeed the higher objects have at
least one nonbase member.

Let $K$ consist of the objects in $B$ with exactly three members. This is a base
formula. All these objects are outside the pair records, since an ordered pair
has at most two members. There are infinitely many such triples. Fix two
different objects and vary the third through the remaining objects of $B$. Any
subset agreeing with $K$ off the pair records contains all those triples, so it
is outside $B$ and belongs to $Y$.

The interpretation supplies the set of all pairs from $Y$. Its supplied choice
graph selects the earlier of the two members of $Y$ in the order on $L_1$. Every
member has finitely many earlier objects on that level. Thus each loses against
only finitely many competitors. Apply Theorem 1 and its consequence for
Replacement. $\square$

The argument after obtaining these sets uses only the hypotheses of §§1–2. In
particular, we can drop the level construction, the requirement that all subsets
have finite descriptions, and the rule of choosing by a single order. If the
hypotheses on $B,Y,K,g$ still hold, no addition of further questions can make
the displayed set $Z$ available consistently.

### 3.1 What if the base already contains infinite objects?

Repeat the construction on any of the larger bases $M$ of
[§2 of that paper](all_pairs_from_a_family.md#2-what-a-new-test-has-to-preserve).
Use $B$ for the set of all its objects and again put
$Y=\mathcal P(B)\setminus B$. The triples from $B$ still form an infinite family
given by a base formula. Apply the
[matching proof](removing_members_at_every_level.md#12-a-supply-of-new-subsets)
to this family. It gives a specified subfamily $K$ of the triples which differs
from the members of every base object **on some triple**. We can retain one
fixed triple to ensure nonemptiness.

Any represented subset of $B$ agreeing with $K$ on the triples therefore lies
outside $B$. This gives exactly the condition of §2.1. The choice graph on the
first new level has the same finite loss property. Thus the proof works at every
such expansion.

An old $Y$ can cease to be the family of all new subsets when we expand. In that
case the earlier graph on pairs from that $Y$ need no longer give a
contradiction. The new problem comes from applying the same rule to the **new**
$Y$.

### 3.2 Did collecting the pairs create the problem?

The
[earlier interpretation](removing_members_at_every_level.md#4-what-holds-in-one-interpretation)
already had $B,Y,K$. It already had every individual pair from $Y$. Although it
could not collect those pairs alone, it had

$$
F=\mathcal P(Y)\setminus\{\varnothing\}
$$

and the choice graph for $F$. Every pair in question is a member of $F$. In
checking $H$ we can simply consult that larger graph at the indicated pair. No
set restricting the graph to pairs occurs in the formula.

Thus this obstruction was present **before** collecting the pairs. In fact the
enlargement of
[All Pairs from a Family, §5](all_pairs_from_a_family.md#5-keeping-all-earlier-sets)
keeps the entire old graph. It has the same $Y$ because the base and its first
new level are unchanged. All the individual pairs are still there, so even that
old graph suffices in the enlargement. The new family of pairs can be kept when
rethinking the choice method.

## 4. Is choosing from pairs itself the problem?

Consider the original $B$ in Theorem 2. Its base order is available as a set of
ordered pairs by testing each finite record for the specified order. For two
different members $s,t$ of $Y$ take the first object of $B$ on which they
disagree and choose the one containing it. The differing object exists by
Extensionality and has only finitely many earlier base objects to check for a
first disagreement.

This gives a unique answer for every pair. The test uses only bounded
quantification over the given sets. If bounded Separation and Power Set are
available, its graph is a set. Indeed write $F$ for the family of pairs from
$Y$. The ordered pair of an input from $F$ with an output from $Y$ lies in
$\mathcal P(\mathcal P(F\cup Y))$. Separate the pairs satisfying the displayed
prescription there, using the base order as a parameter. This is a conditional
graph construction. We have not assumed that every bounded definition supplies a
set in the interpretation of Theorem 2.

Take as $t$ the set of all triples from $B$. Given any finite group of
membership questions about $t$, take a singleton $b$ from $B$ absent from the
questions. There are infinitely many singletons and $t$ contains none. Then

$$
s=t\cup\{b\}
$$

belongs to $Y$, agrees with $t$ on all the questions and wins against $t$ by
this rule. Thus no finite record of §1 recognizes this $t$ by the new choice.
This is the behavior required by the corollary.

There is a limitation. Consider all the sets $B\setminus\{b\}$ with $b\in B$.
They form a family in the enlarged interpretation by the test for exactly one
missing member. For any such set, omit a later object instead. The new set wins
against the old one, since it contains the earlier of the two omitted objects.
Hence the rule gives no winner against all others in this family. It does not by
itself select from every nonempty set.

## 5. What has to change?

[Collection](../../space/space_from_reason_alone.md#7-collection) lets the
Observer form a Collection from two distinct participants.
[Selection](../../space/space_from_reason_alone.md#25-selection) gives them no
inherent order of consideration. Neither statement directs us to select the
earlier finite description of the two participants to witness the set-theoretic
Axiom of Choice.

That selection was our decision. It enabled a proof of Choice for arbitrary
families, including those whose members are themselves infinite. Making a graph
covering **all** pairs available as a set has now made some of that decision
visible inside the interpretation. The finite questions in §1 are enough to
recover a particular subset without ever consulting its external representative.

Simply permitting additional choice functions leaves the offending graph in
place. To retain $B,Y,K$ and full Separation, we have to change the construction
that made such a graph a set, or change which objects and comparisons the graph
covers. Any replacement must still supply a choice function on every family of
nonempty sets. The example of §4 only handles pairs.

This leaves the separate obstruction to full Replacement from
[the finite levels](removing_members_at_every_level.md#62-even-if-we-admitted-every-test-on-a-level)
in place. Theorem 1 explains a difficulty that would survive removing that
bound. The result concerns the representation. It leaves open whether the space
axioms suffice.
