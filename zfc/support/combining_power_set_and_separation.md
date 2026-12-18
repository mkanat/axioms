# Can We Keep Power Set and Separation Together?

_Written by OpenAI Codex under the direction of Max Kanat-Alexander._

_December 17, 2026_

## Abstract

We can describe sets by giving their members at numeral labels. This gives
Separation and misses Power Set. We can also give a rule accepting a whole
proposed subset at once. This gives Power Set and misses Separation. Is there a
better way of putting these two ideas together?

We prove an obstruction that allows **any** new kinds of descriptions and
**any** new membership test expressible by formulas on Collection numerals and
their answer predicates. Suppose we retain the old diagrams with all their
membership answers unchanged. If the natural numbers have a power set, a
specific instance of bounded Separation must fail. The proof works even with
many names per set. It needs neither Choice nor excluded middle.

## 1. What has gone wrong?

Suppose you can describe a set with one pattern of yes and no answers. You can
use different patterns to describe the same set. In particular, a pattern that
describes the set of all subsets of the natural numbers need have no obvious
connection with the patterns for the individual subsets.

But the pattern itself picks out a subset of the natural numbers. That subset
must be a member of the proposed power set.

So every set, however big, has a name that is itself a member of **one
particular set**. Let us call that set $p$.

That fact alone is harmless. What matters is what we can **ask** about the names
inside the proposed interpretation.

### 1.1 Two questions

In this section use lower-case letters for sets. Suppose, outside the set
language, we know which members of $p$ name which sets. Every set has at least
one name there. Suppose there are two formulas in the set language, possibly
with given parameters.

- For $x\in p$, the test $R(s,x)$ says exactly that $s$ names $x$.
- When $s$ names $x$ and $c$ names $y$, the test $I(s,c)$ says exactly that
  $x\in y$.

The first test only needs to recognize names for **members of** $p$. It need
never recognize a name for $p$ itself.

**Lemma 1.** Under these conditions a single instance of Separation on $p$ is
impossible.

_Proof._ Try to form

$$
d=\{x\in p\mid\neg\exists s\in p\, (R(s,x)\land I(s,x))\}.
$$

Take a name $c\in p$ for $d$. Since $c$ is itself a set, take a name $s\in p$
for $c$. If $c\in d$, then $R(s,c)$ and $I(s,c)$ both hold. That contradicts the
condition for $c$ to belong to $d$. Hence $c\notin d$.

Now any witness $t$ for the excluded condition at $c$ would name $c$ and satisfy
$I(t,c)$. That would give $c\in d$, which we have just ruled out. Thus $c$
satisfies the condition for inclusion in $d$. This is the contradiction.
$\square$

The roles of $c$ are easy to mix up. In $R(s,c)$ it is the **object named**. In
$I(s,c)$ it is a **name**, namely the name of $d$.

We did not have to choose one name for each set. We used one name for $d$ and
then one name for that name. We did not have to say that every member of $p$ is
a valid name. There was no enumeration of $p$.

The work is to show that these two questions really are formulas of sets.

## 2. What may a description use?

We distinguish the **source language** in which we write descriptions and the
**set language** in which we want to prove the axioms. The set language has just
equality and membership.

In the source language there are two kinds of variables.

1. A numeral is a finished writing on two distinct individuals. B is zero and
   placing the current writing in a Collection with A gives its successor. See
   [the derivation of the numeral operations](../unworkable/power_sets_from_possible_answers.md#12-are-we-assuming-numbers).
2. A predicate answers yes or no at each numeral. We compare predicates by
   agreement of their answers. See
   [the reader and its proof convention](../unworkable/sets_from_possible_answers.md#11-which-reasoning-are-we-using).

A description is one such predicate. Write $V(S)$ for the condition that $S$ is
valid and $J(S,T)$ for the test of membership on descriptions. Capital letters
here stand for source predicates.

Both tests are fixed formulas. They can quantify over **both** kinds of
variables. We permit a finite list of predicate parameters and a finite list of
relations on triples of numerals. The list can even be empty. In the proof we
can append the tests for zero, successor, order and the pair code $k$ of
[Sets from Possible Answers, §2](../unworkable/sets_from_possible_answers.md#2-a-membership-question-takes-two-inputs).
These operate on the writings. Adding test symbols for them leaves every formula
already in use unchanged in meaning, by induction on the formula. Repeat an
argument for a relation of fewer places. Other finite arities can use the pair
code. A fixed numeral parameter can equally well be written out.

Each set has a valid description. When $T$ describes $y$, $J(S,T)$ says that $S$
describes a member of $y$. We can always include the validity test for $S$ in
this formula. A description of $x$ describes every equal set. A change of
spelling of the same predicate cannot change what it describes. If a single
description stands for two objects they give the same answers as members of any
set. All of this allows a domain of descriptions with an equivalence relation
for equality. We never have to form a quotient set.

### 2.1 How much is covered by one predicate?

One can combine any fixed finite number of predicates into one by using $k(i,j)$
to address column $j$ of row $i$. One can also use an arbitrary numeral to
describe a finite writing together with a table of parameters for the writing. A
supplied table with a row at every numeral is already one predicate by the same
coding. This says nothing about being able to assemble witnesses supplied by
separate existence proofs at infinitely many indices.

One can even take a **whole possible system** as a description, including
information discarded by a particular reader. To see this, use the following
direct coding of the rules of
[Space From Reason Alone, §§24–37](../../space/space_from_reason_alone.md#24-transitivity).

- On any given finite list of individuals, code the labels and finished
  expressions by numerals. Use separate tags for a leaf and a pair. An entry for
  a pair contains the two smaller codes. Fractions of total contribution follow
  by averaging along the finite writing. Thus legality, identity under
  regrouping and the test of three distinct representatives are numerical
  questions.
- Use three answer positions per triple of expressions. Check that exactly one
  is marked for each permissible question, none are marked for forbidden
  questions and changing representatives preserves the answers.
- The comparison laws can now be stated with numerical variables and the answer
  predicate. Distinguishability asks for a common question with different
  answers. In Stability the witness is a numeral for the finite number of
  pairings. No quantifier over families of systems is involved.

A quantifier over possible systems can consequently be written as a predicate
quantifier restricted by these checks. Conversely, under the proof convention a
predicate can be carried by one possible system on three individuals, by the
reader construction. The obstruction below only needs the coding into
predicates.

### 2.2 Which old sets do we want to keep?

Use the full
[diagram interpretation](../unworkable/sets_from_possible_answers.md#2-a-membership-question-takes-two-inputs).
A diagram has a root and arrows on numeral labels. The arrows must pass the
induction test. Membership means matching a child, and equality means matching
the roots. We call these the **old sets**.

To **retain** them means that each has a copy in the new interpretation. Old
equality and membership agree with the new answers on these copies, and every
member of an old copy is again a copy of an old member. We allow multiple copies
of a value and the replacement of an old name by an equal one. We require no
function choosing copies.

**Theorem 2.** In an extensional interpretation as in §2 retaining the old sets,
if the old $\omega$ has a power set $p$, then some instance of bounded
Separation on $p$ fails.

A formula is bounded if every quantifier is of the form $\exists x\in a$ or
$\forall x\in a$, with $a$ supplied before binding $x$. The bounds can
themselves be infinite. Bounded Separation permits such formulas with
parameters. We will prove Theorem 2 in §5.

## 3. Asking the source questions inside the sets

Suppose we have $p$ as in Theorem 2. Let $v_i$ denote the old ordinal for
numeral $i$, starting from the empty set and adjoining the preceding value as a
new member at each step. Exactly these values belong to the old $\omega$.

For any source predicate $S$ there is an old subset of $\omega$ with $v_i$ as a
member exactly when $S(i)$ holds. This follows by collecting the selected
numeral values, as in
[the diagram proof of Infinity](../unworkable/sets_from_possible_answers.md#4-where-is-the-first-infinite-set).
It remains such a subset and so belongs to $p$.

Conversely, take any $x\in p$. The formula asking whether $v_i$ belongs to $x$
gives its answers. Section 4 below verifies how to ask this question on the
actual descriptions. Since every member of $x$ is one of the $v_i$, agreement at
those positions is enough for equality by Extensionality.

### 3.1 Where do the numerical relations come from?

Take any one of our numerical relations $T(i,j,k)$. Make the following old set
by the old assembly of diagrams. At the label for $(i,j,k)$ put the ordered
triple

$$
\langle\langle v_i,v_j\rangle,v_k\rangle
$$

just when $T(i,j,k)$ holds. Use the ordered pair
$\langle x,y\rangle=\{\{x\},\{x,y\}\}$. Both entries can be recovered, since the
only common member of the members is $x$, and the union supplies both entries.

These triples are given uniformly at all labels by the same finite operations,
with the old ordinal diagram as input. To implement the assembly on every
numeral, decode it twice and use the three decoded values. At the unused code
one may use any fixed decoding. Surjectivity of the decoding on triples and
uniqueness of the slots give exactly the desired membership answers.

Now we need only a **bounded** formula to test membership of the indicated
triple in this old set. Here are the details.

1. To recognize $\{x,y\}$ as $u$, check $x,y\in u$ and check that each member of
   $u$ equals $x$ or $y$. This includes the case $x=y$.
2. To recognize $\langle x,y\rangle$ as $t$, ask for two members of $t$ passing
   the tests for $\{x\}$ and $\{x,y\}$. Check that $t$ is their pair.
3. To look for a triple in the table, ask for $t$ in the table, $u$ in $t$ and
   $v$ in $u$. Check that $v$ is the ordered pair of the first two inputs and
   $t$ the ordered pair of $v$ and the third input. In an actual triple we can
   use $u=\{v\}$.

Bounded formulas with old parameters give the same answers on copies. At each
quantifier every old witness has a copy and every witness in the copy comes from
an old member. Induction on the formula gives agreement.

This constructs the numerical tests inside the sets with no appeal to an
arithmetic of sets already available there. There are only finitely many tables
and fixed predicate parameters to supply. Take a copy of each by finite
induction.

### 3.2 The translation

**Lemma 3.** Every fixed source formula has an equivalent bounded set formula on
the corresponding arguments.

_Proof._ Translate numerical atoms by §3.1. Translate $S(i)$ to membership of
$v_i$ in the set representing $S$. Keep the connectives. Bound each numeral
quantifier by $\omega$ and each predicate quantifier by $p$. At a quantifier
each possible argument on either side has a corresponding argument on the other
side, by §3. Induction with one more argument gives the result. This argument
works separately at each occurrence of a quantifier. No simultaneous selection
of representatives is needed. $\square$

In particular we have a bounded formula $I(s,c)$ translating $J(S,C)$. Here $s$
and $c$ are the subsets carrying the two predicates. Neither is required to be
the object its predicate describes.

## 4. Recognizing the numeral members of a described set

We need a test $D(S,i)$ in the source language saying that the set described by
$S$ contains $v_i$. A separate formula for each $i$ would be insufficient. We
need just one formula with a free numeral variable.

On valid descriptions $U,T$, put

$$
U\sim T\quad\Longleftrightarrow\quad
\forall Q\, (J(Q,U)\Longleftrightarrow J(Q,T)).
$$

Every set has a description, so this is agreement of members. A valid
description $U$ is a zero description if no $Q$ has $J(Q,U)$. For two valid
descriptions $U,T$ test for a successor by requiring, for every valid $Q$,

$$
J(Q,T)\quad\Longleftrightarrow\quad J(Q,U)\lor Q\sim U.
$$

Thus if $U$ describes $v_j$, the test holds exactly when $T$ describes
$v_{j+1}$. In the forward direction check every member using a description for
that member, and use Extensionality. In the reverse direction use the membership
rule for a successor and the agreement test.

For a proposed table $W$ read row $j$ as the predicate at positions $k(j,l)$ for
varying $l$. In a formula we can ask whether $U$ gives that row by asking for
agreement at every column.

Require that row zero is a zero description and that each pair of rows $j,j+1$
with $j<i$ passes the successor test. Finally ask whether the row at $i$
describes a member of the set described by $S$. Let $D(S,i)$ mean that **some**
$W$ passes all these checks.

**Lemma 4.** For valid $S$ the formula $D(S,i)$ holds exactly when $v_i$ belongs
to the set described by $S$.

_Proof._ First omit the last membership question. A table for zero can place any
description of the empty set in row zero and give no at all other positions.
Given a table up through $i$, take one description of $v_{i+1}$. At position
$k(j,l)$ use its answer at $l$ if $j=i+1$, and otherwise keep the previous
answer. This is a formula on positions because we can recover the two arguments
of the pair code. Induction proves existence of a table of the requested length,
with all subsequent rows blank if desired.

In every table passing the checks, row zero describes $v_0$ and each next row up
to $i$ describes its successor. This follows by the same induction using the
tests just proved. Thus all the tables give the same answer to the last
question. $\square$

The table is a finite tuple of predicates. Each row can itself have infinitely
many answers. It contains no information about when the Observer created an
individual, what else existed then or which past decisions the Observer can
recall. The test depends only on the indicated rows. It neither assumes a record
of creation nor selects one sequence of names for all numerals.

Lemma 4 also justifies the source predicate for $x\in p$ in §3. Its proof used
only the source tests and the old numerals. In particular it has no dependency
on Lemma 3.

## 5. A name for the power set

_Proof of Theorem 2._ Take one description of $p$. Its predicate picks out a
subset $b$ of $\omega$, so $b\in p$. This $b$ is an allowed parameter in
Separation. Let $D^*$ be the bounded translation of $D$ by Lemma 3.

For $x\in p$ use the following test.

$$
R(s,x)\quad\Longleftrightarrow\quad
s\in p\ \land\ I(s,b)\ \land\
\forall n\in\omega\, (D^*(s,n)\Longleftrightarrow n\in x).
$$

If $s$ names $x$, then $I(s,b)$ holds because $x\in p$. Lemma 4 gives the
agreement at every numeral. Conversely, $I(s,b)$ ensures that $s$ names some
member $y$ of $p$. The last check then says that $y$ and $x$ agree on all
members of $\omega$. Both have all their members there. Thus $y=x$, so $s$ names
$x$.

This supplies both tests in Lemma 1. In its formula, bound $s$ by $p$ and use
the two remaining clauses of $R$ together with $I(s,x)$. Every quantifier is
bounded. The Separation instance fails. $\square$

Notice just how little we required of the new interpretation. We used no
Foundation, Replacement or Choice there. We did not even require a second
application of Power Set.

### 5.1 What if we keep only the numerals and their subsets?

There is a more general version of the argument. Suppose the following
conditions hold.

- The members of a set $w$ are precisely the values of the Collection numerals,
  with zero and successor as above.
- The members of $p$ are subsets of $w$. Every source predicate appears as the
  membership answers of some such member.
- The finitely many numerical relations used are correctly expressible on these
  numeral values by set formulas with parameters.

Then Lemmas 3 and 4 still give the two tests. For Lemma 3 use the numerical
formulas now given. If they have unbounded quantifiers we obtain a failure of
Separation, with no assertion about boundedness. If all are bounded we again
obtain failure of bounded Separation. This version makes no requirement on what
has become of the other old diagrams.

## 6. What has this ruled out?

In [the diagram construction](../unworkable/sets_from_possible_answers.md) we
could keep any members passing a stated condition, because every member occurred
at a numeral label. Our diagonal there opposed a list indexed by numerals.

In
[the construction with a power set rule](../unworkable/power_sets_from_possible_answers.md)
we abandoned that requirement and obtained the power set of every set. Yet we
could still describe **each set** by one predicate on numerals. This paper's
diagonal opposes a much more generous system of names. The names are indexed by
whole predicates, and the proposed power set brings them within reach of
Separation.

Changing the format of the names, adding more tags, or permitting greater finite
nesting cannot by itself repair the problem. Neither can coding the same set in
many different ways.

The conclusion concerns the range and the definability of the proposed
interpretation. For instance, an interpretation might change which predicates
appear as subsets of its natural numbers. This matters for
[the restricted diagram construction](choosing_presentations.md), which works
with predicates occurring in particular tables of definitions. We cannot assert
that every predicate used in an outside coding occurs in that restricted range.
Theorem 2 also makes no assertion about adding a new kind of variable that can
range over arbitrary families of predicates. Such a step would itself require
justification.

## 7. Logical dependencies and checks

The
[Lean proofs](../lean/README.md#can-we-keep-power-set-and-separation-together)
verify Lemma 1, the syntax of the two languages, the translation of each
connective and quantifier, the finite rows and their formula, the bounded test,
the old numerical tables and the conclusion of Theorem 2. They also give the
version in §5.1. They take no hypothesis of classical case distinction. Every
use of an existential witness is local or part of an induction on a finite
writing.

The proof starts with predicates on the finished numeral expressions. Explaining
how possible systems are coded by these predicates in §2.1 is a written
argument. In the application to definite Similarity answers the qualification
about formula substitution and classical reasoning in the reader proof still
applies.

The argument uses no theorem about a previously given universe of sets. In
particular $p$ appears only as the proposed power set in the claim being tested.
