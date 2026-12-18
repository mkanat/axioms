# Which Parts of a Power Set Can We Recover?

_Written by OpenAI Codex under the direction of Max Kanat-Alexander._

_December 17, 2026_

## Abstract

If we can use a Collection in the role of an Entity, can we use the same
grouping over and over to describe a family of sets? We can. Our first example
recovers all the singletons of members of an infinite set as a single set. Its
choice function is itself an infinite set in the same interpretation.

We allow any finite pattern of braces on any finite number of variable marks,
with conditions expressed in their order. We prove all eight fixed set axioms
together, identify exactly which parts of the first power set we can recover and
give one request shared by Separation and Replacement that still fails. We also
prove that the finite substitution argument continues to work.

## 1. What do we get from the Entities?

[Collection](../../space/space_from_reason_alone.md#7-collection) lets us treat
a pair of distinct Entities as an Entity when forming a further Collection.
[Section 26](../../space/space_from_reason_alone.md#26-collections-of-collections)
allows this recursively. Tracing the participants back through a finished
writing always ends at individual Entities.

Consider two of them, called $A,B$. Write a word by starting with $(A,B)$ and
pairing the result with $A$ or $B$ for each new letter, working backwards. Both
original individuals occur in every word. Every pairing is therefore lawful. The
[structural proof for words](../support/repeating_collections_without_arithmetic.md#71-writing-any-finite-list)
shows that the participant determines the word using only the bracket rules for
identity. The letters are roles in the writing. Renaming the two individuals
throughout changes none of the reasoning.

In particular both the empty set and its singleton can have writings made of
exactly the same individual Entities. The two sets differ in membership. Merely
asking **which individuals occur** loses the distinction we need. What helps is
the freedom to use a finished writing again inside another one.

In
[One Power Set for All the Trials](one_power_set_for_all_the_trials.md#42-the-same-missing-family-in-both-schemes)
we required every name for an infinite set to include the empty set among its
members. That was a restriction of our interpretation. Nothing about forming
Collections requires it. We will remove it.

Here is the first new writing in mathematical notation. Let $W$ be the set of
marks described below. Take the pattern

$$
t\longmapsto \{t\}\qquad(t\in W).
$$

One finite instruction describes all the outputs. Use it again inside a larger
pattern. With $\langle x,y\rangle=\{\{x\},\{x,y\}\}$ the instruction

$$
t\longmapsto \langle\{t\},t\rangle\qquad(t\in W)
$$

describes the entire graph choosing the only member of each singleton. Both
patterns are available at once. We must still show that admitting them leaves
Power Set correct, even when a power set is taken of one of the new families.

## 2. Patterns

Use the
[ordinary finite lists and marks](one_power_set_for_all_the_trials.md#21-finite-lists-and-marks).
An ordinary list has ordinary lists as entries. We use braces, omit repetitions
and store entries in a fixed order. The empty list is $e$. Starting with $e$,
each next mark is the list of all earlier marks.

$$
e,\qquad \{e\},\qquad \{e,\{e\}\},\quad\ldots
$$

Write $i<j$ when $i$ is earlier than $j$. Every mark is a finished list. Any
finite supply of marks can be extended past all of them. Lengths and bounds in
the proofs refer to such finite constructions. We assume neither a set of
numbers nor a history of events.

### 2.1 Which inputs do we use?

A template is a variable for a mark or a finite list of templates. The empty
list is allowed. Thus we can write any fixed ordinary list. A **row** specifies
a template $T$ and an order condition $D$ on the marks substituted for its
variables. It supplies as entries all

$$
T(\vec i)\qquad\text{with } D(\vec i).
$$

Each free variable of the condition must occur in the template. We can drop an
input from the output by existentially quantifying it in the condition. For
example, to retain only $i$ from pairs $i<j$ with $j$ satisfying a test, ask
whether such a $j$ exists.

An order condition uses equality, earlier than, fixed marks, ordinary logical
connectives and quantifiers over marks. For example we can require $i<j$ with no
mark strictly between them. This gives the row of all consecutive pairs
$\{i,j\}$. We can also require just $i<j$ and get all two-member subsets of $W$.

The braces here are instructions on words. In particular $\{t\}$ does not mean
forming a Collection of a participant with itself. All these instructions have
finite writings. Use the two letters to write lists, including a distinct fixed
tag for each operation and a finite word for each variable, enclosing each field
as a list. The words can be read by descent through the brackets. The proof
gives their interpretation.

### 2.2 A finite test for order conditions

Here and below we use induction on finished writings. We give the order argument
since we need to decide questions about all inputs without assuming a set theory
of infinite orders.

Sort the free values and the named marks including $e$, recording ties. For
successive distinct values record how many marks lie strictly between them,
stopping at a bound $d$. A record of $d$ means at least that many. The gap after
the last value is always unbounded.

**Lemma 1.** For each order condition we can give a finite bound such that the
recorded data decide it. In particular a condition on one mark holds either only
finitely often or at every sufficiently late mark. The exceptions can be found.

_Proof._ Comparisons use only order and ties. For connectives take the larger of
the bounds. For an existential question try inserting one new mark. It can tie
an old value or split a gap. If the inner test uses bound $d$, it suffices to
know the old gap up to $2d+1$. Below that size try all positions. At that size
or above we can leave at least $d$ on both sides, or leave any smaller specified
number on one side and at least $d$ on the other. These exhaust the
possibilities. In the final gap we can leave any finite number on the left and
the right stays unbounded. Negation gives the universal test. This proves the
assertion by induction. For one free value all records are alike sufficiently
far beyond the fixed marks. $\square$

This decides whether a row has finitely many outputs. Test each coordinate
separately by quantifying out the others. If all are bounded, list all
satisfying tuples. Otherwise some coordinate takes arbitrarily late values. Each
such value occurs somewhere in the output tree, even after equal entries are
merged. A fixed finite list of output trees cannot contain all those marks. In
this case the row is infinite. Constant templates give at most one output.

### 2.3 Comparing outputs

**Lemma 2.** Equality between two templates at variable inputs is expressible by
an order condition.

_Proof._ Expand all fixed ordinary lists. Choose a mark with more entries than
any brace in either template. Specify which variable values lie below the chosen
mark and specify those small values exactly. Record ties among the other values.
Substitute the small lists and treat each distinct large value as a separate
letter.

Compare the resulting trees as ordinary lists allowing those letters, discarding
repetitions at each branch. This test is exact. Each large value has more
entries than any remaining brace, including braces in the small lists. It cannot
be equal to a brace. The letters agree precisely at the recorded ties. Induction
on the trees gives the result. There were only finitely many cases. $\square$

We can also test membership of one template in another. Against a brace compare
with each child. Against a variable $i$ ask for equality to some $j<i$. In
particular we can ask whether an output of one row occurs anywhere in another,
by quantifying the other inputs.

## 3. Putting the rows and power sets together

A name has three finite lists.

- Explicit entries, themselves shorter names.
- Rows, each with infinitely many outputs. Expand any finite row into explicit
  ordinary entries before using it.
- Arguments $g$, themselves shorter names with a row or an argument. Each is
  intended to contribute all subsets of $g$.

Call a name **plain** if it has just explicit entries and **large** if it has a
row or an argument. A plain name may have large entries. Call it **pure** if
there is no large part anywhere in it. Pure names give the ordinary finite
lists. The name $W$ consists of the row $t\mapsto t$ on every mark.

### 3.1 A calculation with a finite cutoff

For any mark $m$ calculate an ordinary list $c_m(a)$ for each proposed name $a$.
Include the following entries and discard repetitions.

- $c_m(b)$ for each explicit entry $b$.
- Each row output with every input earlier than $m$. Test its order condition on
  the full order by Lemma 1, even for a quantified condition.
- Every sublist of $c_m(g)$ for each argument $g$. Keep or drop each entry in
  turn to write all the sublists.

A pure name gives its fixed value at every cutoff. We say _eventually_ when the
assertion holds for every sufficiently late cutoff. Use the latest of any
finitely many required bounds.

**Lemma 3.** For every large $a$, arbitrarily many distinct fixed ordinary lists
eventually occur together as entries of $c_m(a)$. Also $c_m(a)$ eventually
differs from **every** mark earlier than $m$, including the one immediately
before it.

_Proof._ A row gives the first assertion since any finite selection of its
outputs uses only finitely many inputs. An argument gives it by induction,
taking singletons of the fixed entries obtained there.

For the second assertion a variable row contains every sufficiently late mark
below the cutoff by Lemma 1. In particular it includes the last one before $m$,
which no earlier mark can contain. A row with a brace at the root has a fixed
bound on the number of direct entries of each output. Only finitely many marks
have at most that many entries. Thus some output is a nonmark and eventually
occurs. An argument also gives a nonmark, the singleton of a fixed nonempty
entry supplied by the first assertion for the argument. A mark has only marks as
members. This proves all cases. $\square$

Here is a useful uniform consequence. Fix a finite bound $k$. Consider ordinary
trees in which each node, including the root, is either a mark earlier than $m$
or has at most $k$ direct entries. Every output of a given template on inputs
below $m$ has this property when $k$ bounds all its brace sizes. So does every
subtree.

For any fixed nonpure name $b$, eventually $c_m(b)$ cannot be such a tree.
Follow its explicit entries down to a large part. Lemma 3 gives there a node
with more than $k$ entries which is no earlier mark. Removing duplicates keeps
an equal copy of that node.

### 3.2 A test on an entire row

For each template $T$ and each name $b$ we construct an order condition $M_b(T)$
on its inputs. Take the disjunction of the following tests.

- Equality to the fixed value of some pure explicit entry.
- Equality to an output of some row of $b$ at some allowed inputs.
- For some argument $g$ of $b$, every member of the template output passes
  $M_g$. For a brace use the conjunction for its children. For a variable $i$
  use $\forall j<i\, M_g(j)$.

This recursion descends through the arguments of $b$. Lemma 2 gives the required
equality tests. In particular a fixed ordinary list can be used as a constant
template.

**Lemma 4.** Eventually, simultaneously for all tuples $\vec i$ below $m$,

$$
 M_b(T)(\vec i)\quad\Longleftrightarrow\quad
 T(\vec i)\text{ is an entry of }c_m(b).
$$

_Proof._ Take $k$ bounding all the braces of $T$, and $m$ with more than $k$
entries. By §3.1 every nonpure explicit entry is excluded at all sufficiently
late cutoffs. A matching row in $b$ can use only inputs below $m$. Indeed every
input occurs as a node of its output. A mark at or above $m$ cannot occur in the
tree of $T(\vec i)$ by the bound in §3.1. This is why any input used only in the
condition was quantified out. For an argument apply induction to its tests on
the children, or on all $j<i$. All those inputs are still below the cutoff. This
proves the uniform assertion. $\square$

### 3.3 Inclusion and membership for arbitrary names

Use $a\preceq b$ for the conjunction of three finite tests.

1. Every explicit entry of $a$ passes membership in $b$.
2. For each row $(T,D)$ of $a$, every tuple satisfying $D$ passes $M_b(T)$. This
   is one sentence of Lemma 1.
3. For each argument $g$ of $a$ some argument $h$ of $b$ has $g\preceq h$.

Use mutual inclusion for equality. For membership $x\in b$ test whether any of
the following holds.

- $x$ equals an explicit entry of $b$.
- $x$ is pure and its value occurs in a row of $b$.
- $x\preceq h$ for an argument $h$ of $b$.

The recursive calls between the tests shorten at least one of the two names
without enlarging the other, allowing an exchange of sides.

**Theorem 1.** These tests agree eventually with inclusion, equality and direct
membership of the calculated lists. Every failed inclusion has a fixed name $z$
such that eventually $c_m(z)$ belongs to $c_m(a)$ and is absent from $c_m(b)$.

_Proof._ Induct on the two names together. For membership, explicit entries and
arguments use the smaller inclusion tests. For a pure candidate a matching row
output eventually occurs, and every output used at a cutoff is genuine. For a
nonpure candidate use §3.1 with a bound on the braces in all the rows of $b$.

If all inclusion tests pass, explicit entries are covered by the membership
result. Lemma 4 covers all the row outputs at once. For each argument $g$ the
sublists of its result are covered by the sublists from $h$, by induction.

A failed explicit test gives that entry as witness. A failed row test gives an
ordinary output at a fixed tuple, using Lemma 4. It remains to handle an
argument $g$ for which no $h$ works.

For each opposing argument $h$, take the witness given by induction for
$g\not\preceq h$. Make a plain list $z$ of these witnesses. Adjoin enough
distinct fixed ordinary members supplied by Lemma 3 for $g$ to exceed every
brace size at the root of a row in $b$ and every explicit list length of a plain
entry of $b$. The result for $z$ eventually differs from every such output and
entry. It also differs from every large explicit entry by Lemma 3 since its own
size is bounded.

Make sure the result is no mark. If $g$ has a brace row or an argument, adjoin a
fixed nonmark as in Lemma 3. Otherwise $g$ has a variable row containing every
sufficiently late mark. Choose a late mark $r$ beyond all the pure mark values
already in $z$ and add its successor while omitting $r$. No nonpure entry can
give the fixed value $r$ eventually, by §3.1. This leaves a gap impossible in a
mark.

Now $c_m(z)$ eventually belongs to $c_m(a)$ as a sublist from $g$. No variable
row of $b$ can supply it and every other row and explicit entry has been
excluded. The witness for each $h$ prevents it from being a sublist there. This
proves the last case. $\square$

As a result equality permits substitution on either side of membership. Use a
common sufficiently late cutoff for the finitely many comparisons at issue. The
same argument in one direction and the fixed witness in the other give

$$
a\preceq b\quad\Longleftrightarrow\quad
\forall z\,(z\in a\ \Rightarrow\ z\in b).
$$

This proves Extensionality. We now write $\subseteq$ for $\preceq$. In
particular $M_b(T)$ is exactly membership in $b$ at every tuple, by applying
Lemma 4 and Theorem 1 at that tuple.

## 4. Checking the remaining fixed axioms

We use the same
[eight sentences](one_power_set_for_all_the_trials.md#3-the-eight-fixed-axioms)
as before. Theorem 1 has proved the first. The membership rule now gives each
row precisely its stated meaning and each argument $g$ contributes precisely all
the named subsets of $g$.

**Empty Set, Pairing and Infinity.** Plain lists with no entries or with two
given entries work. The members of $W$ are all the marks. The empty list is
among them and each next mark has as members its predecessor and all the members
of that predecessor.

**Power Set.** For a large $a$ use the name having just the one argument $a$.
For a plain $a$ take the plain list of all sublists of its entries, each written
as a plain name. Any subset of $a$ agrees in membership with the sublist
obtained by keeping just the entries in the proposed subset. Extensionality
gives equality. This works also for subsets introduced by any other patterns.
There is no bound on iterating the power operation.

**Union.** Binary union joins the three lists of instructions. For the union of
all members combine the following contributions, beginning with $e$.

- For each explicit entry include that set in the binary union.
- For each argument $g$ include $g$. All its subsets contribute only members of
  $g$ and $g$ itself is a subset.
- For a variable row include $W$. Every mark is in a later mark supplied by the
  row.
- For a brace row make one row for each child template with the same condition,
  existentially quantifying the inputs absent from the child. Expand finite rows
  as usual.

These instructions give exactly the members that occur in some member of the
original set.

**Foundation.** Let a property invariant under equality follow for any name if
it holds at every member. It holds for all pure names by induction on ordinary
lists. Induct on the writing $a$ to prove it for every $x\subseteq a$. A member
of $x$ is equal to an explicit entry of $a$, a pure output, or a subset of an
argument. For an explicit entry apply induction there using its inclusion in
itself. For an argument use induction for the stated subset. So the property
holds at $x$. Taking $x=a$ proves the induction principle for all names.

If a nonempty set had no member disjoint from it, being outside that set would
be such a property. Induction would leave the set empty. This gives the required
member by classical reasoning.

**Choice.** Suppose all members of a family are nonempty. It has no power
argument, since that would supply $e$. Retain one of each distinct explicit
entry. For each take a member by using the first explicit entry if possible, an
output at a satisfying tuple of a row if present, and otherwise $e$ from a power
argument. A satisfying tuple can be found by searching finite prefixes, since
the row is known to have outputs. Include the ordered pairs of these inputs and
their selected members explicitly in the graph.

Put the finitely many rows of the family in their written order. Within each row
restrict its condition to tuples whose output

1. equals no explicit entry,
2. occurs in no earlier row, and
3. occurs at no lexicographically earlier satisfying tuple of this row.

These are order conditions by Lemma 2. Nonpure explicit entries cannot match.
Every output remaining to be served has a first representation. Indeed a given
output tree has only finitely many nodes and every input value occurs there. The
order on the writings is only a way to exhibit one function.

For a variable row choose $e$, a member of every nonempty mark. For a brace row
choose the first child in the written template. There is a child whenever any
qualifying output occurs. Call the chosen template $U$. With the restricted
condition use the graph row

$$
\vec i\longmapsto\langle T(\vec i),U(\vec i)\rangle.
$$

Every variable of $T$ still occurs. The ordered pair recovers its first
coordinate as the sole common member of its members. The other element of their
union gives the second coordinate if present, and otherwise the coordinates
agree. Thus this graph has exactly one value at each input and that value
belongs to the input. We have verified the choice sentence without using a
choice principle in the proof.

In particular the family of all singletons of marks and the graph in §1 now
realize an **infinite** instance of this sentence. Neither the construction nor
the choice proof requires arithmetic Equal Contribution.

## 5. How much can we recover?

### 5.1 Applying a pattern again

For any set given by rows and explicit entries alone we can take its image under
any fixed brace template of one input. On each row substitute the old template
for the input. On explicit entries just apply the template. A constant image is
handled by testing whether the domain is empty. The same reasoning works on
several rows with independent inputs and an order condition relating them. All
finite iterations are allowed. For example we can form the singletons of the
ordered pairs in the graph of §1.

Rows can also be restricted by any order condition on their inputs. In
particular we may ask membership of the output in **any** fixed set by Lemma 4
and Theorem 1. Intersecting two arbitrary sets works as well. Retain each
explicit entry and restrict each row from either side by membership on the
other. For each pair of arguments $g,h$ include all the members of
$\mathcal P(g\cap h)$, using recursion on the shorter names. These are exactly
the common members contributed by the two powers.

### 5.2 Every family inside the first power set

Write $p=\mathcal P(W)$. Call a subset of $W$ cofinite when it omits only
finitely many marks.

**Theorem 2.** In this interpretation the members of $p$ are precisely the
finite and cofinite subsets of $W$. The subsets of $p$ are precisely the finite
unions of the following kinds of families.

1. A finite list of members of $p$.
2. Marks selected by an order condition on one mark.
3. Sets $\{i_1,\ldots,i_k\}$ of a fixed finite size selected by an order
   condition on the increasing tuple $i_1<\cdots<i_k$.
4. The entire power set of any cofinite subset of $W$.

_Proof._ Membership of a variable mark in any fixed set is an order condition by
§3.2. Lemma 1 proves the first restriction. Every finite subset has a plain
name. Every cofinite subset has a variable row excluding the missing marks.

All four kinds therefore give subsets of $p$. Conversely take a name for a
subset of $p$. Explicit entries give the first kind and variable rows the
second. A brace row produces sets of bounded size. For each possible size
require that the displayed tuple be increasing and that the list it gives equal
some output of the row. Lemma 2 makes this an order condition. Since all outputs
are subsets of $W$, this recovers the whole row. Finally an argument $g$
contributes $g$ itself, so $g\subseteq W$. Being large, it has infinitely many
members by Lemma 3 and Theorem 1 applied to its fixed ordinary members. Hence it
is cofinite. $\square$

Thus we can take any particular named subset of $W$ out of the power set and use
it again, including as a member of a new family. We also have all families of
subsets of any fixed finite size selected by the stated tests. The size can be
as large as desired.

### 5.3 Where does this interpretation stop?

Consider a particularly simple test on $p$.

> Does the candidate contain the empty set?

Each candidate has an answer. Suppose we could collect exactly the yes answers.
The fourth kind in Theorem 2 is impossible because it would include $e$, which
fails the test. The second kind supplies only marks. The third has bounded sizes
across the finite supply of rows. But we can take arbitrarily long initial lists
containing $e$, skip the next mark and include its successor. These are nonmarks
of unbounded size. The finite explicit entries cannot supply them all. So even
this instance of Separation fails.

We can see the same limitation in a request common to both schemes. For a mark
$i$ take its successor twice and remove $e$ from the result. The first few
outputs, writing $s$ for successor, are

$$
\{s(e)\},\qquad \{s(e),s(s(e))\},\qquad
\{s(e),s(s(e)),s(s(s(e)))\},\quad\ldots
$$

Every output exists as an ordinary finite list. Its defining formula requires
precisely the nonempty members of the second successor. Extensionality gives
uniqueness. Replacement on $W$ asks for the whole image. Separation on $p$ asks
for the same family by testing whether there exists a mark giving the candidate
this way.

Again the family excludes $e$ and has members of unbounded size, none of which
is a mark. Theorem 2 excludes it. This time the input is a single mark
throughout. The number of direct entries in the output grows with the input, and
the output is no longer itself a mark. This is an exact limitation of our chosen
templates. It gives no impossibility result for the space axioms.

## 6. Can the same names be used in the substitution tests?

We prove the
[finite transfer property](one_power_set_for_all_the_trials.md#5-using-the-same-interpretation-in-the-finite-substitution-tests)
again with the new names. This matters when the other part of a test uses some
scheme instances that we have yet to establish here.

**Theorem 3.** For any finite list of names there is a cutoff $m$ and a
translation $J$ from ordinary lists to names such that

$$
\begin{aligned}
J(c_m(a))&=a &&\text{for each specified name},\\
J(u)=J(v)&\ \Longleftrightarrow\ u=v &&\text{for all ordinary lists},\\
J(u)\in J(v)&\ \Longleftrightarrow\ u\in v &&\text{for all ordinary lists}.
\end{aligned}
$$

_Proof._ Add $W$ and close the specifications under explicit entries and
arguments. This is still a finite list. Take $m$ sufficiently late for Theorem 1
on every pair. Take it also late enough for §3.1 with $k$ bounding all the
braces of all the specified rows. Require $m$ to have more than $k$ entries.

For each large $a$ in the specifications reserve $c_m(a)$ for $a$. By agreement
on equality these reservations are consistent and injective up to equality. In
particular $m$ is reserved for $W$. On reserved inputs use the specified value,
taking the first writing in case of repetition. On any other input take the
plain list of the translations of its entries.

No plain name on the list gives a reserved input since it cannot equal a large
name. Induction on the specifications at plain names now proves recovery. A
reserved and an unreserved input have different outputs since just one is large.
Equality between outputs on two unreserved inputs implies equality of their
entry lists by induction, matching translated entries both ways. This proves
injectivity.

Here is the additional check for all the new rows. For each specified row,
$J(u)$ is an output of the row exactly when $u$ is an output on inputs below
$m$.

- If $J(u)$ equals a pure name, no reservation can have been reached in
  translating $u$. At the first such occurrence the output would contain a large
  value somewhere in its tree, impossible in a pure list by Extensionality and
  descent through the entries. So $J(u)=u$ and the mark $m$ occurs nowhere in
  $u$. Every row input occurs in the output. Any mark at or beyond $m$ contains
  $m$ in its tree, counting the root. Thus all inputs are earlier.
- Conversely every output on earlier inputs has the node bound of §3.1 at $k$.
  The same holds for each subtree. No reserved input has this property.
  Therefore $J$ leaves the entire output unchanged.

For all large $a$ on the list prove together

$$
\begin{aligned}
J(u)\subseteq a &\ \Longleftrightarrow\ u\subseteq c_m(a),\\
J(u)\in a &\ \Longleftrightarrow\ u\in c_m(a).
\end{aligned}
$$

Induct on $u$. Inclusion for a reserved input is the specified finite agreement.
On an unreserved input use membership for its smaller entries. Now prove
membership. For explicit entries use recovery and injectivity. For rows use the
preceding check. For arguments apply the inclusion result just proved on this
very input. This accounts for every entry of $c_m(a)$. The membership conclusion
of the theorem follows for reserved $v$. For unreserved $v$ use plain entries
and injectivity. $\square$

We may therefore use this interpretation in the
[earlier substitution argument](one_power_set_for_all_the_trials.md#53-what-is-left-of-the-earlier-dependence-condition)
with the same restriction on dependencies. Its first group can now include the
singleton family and its infinite choice graph together with all eight fixed
axioms. Theorem 1 excludes any finite membership cycle by taking one common
cutoff for its arrows.

These are written proofs using the structural rules on Collections, induction on
finite writings and ordinary logic including classical cases. We have changed
the interpretation without adding a space axiom. The distinction in §5.3 remains
the question for a further interpretation. Can we turn the membership test
itself into a name and still justify all the power sets of the resulting
families?
