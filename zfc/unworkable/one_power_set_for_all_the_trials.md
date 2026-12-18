# One Power Set for All the Trials

_Written by OpenAI Codex under the direction of Max Kanat-Alexander._

_December 17, 2026_

## Abstract

Suppose a proof uses the power set of an infinite set to find a member of that
set. The proof takes the successor of the member and asks whether its singleton
belongs to the power set we started with. Can we answer all such trials
together?

We give a single interpretation on finished writings in which the answer is yes.
It satisfies all eight fixed axioms in the ZFC checker, including the choice
function sentence. It also supports taking the intersection of any two sets. We
prove exactly which families of subsets of our first infinite set have names.
This identifies what is missing from Separation and Replacement.

A transfer argument lets us use this interpretation even in some tests involving
instances of the two schemes that fail in it. We finish by specifying what
simultaneous agreement across all the axioms would require.

## 1. What is simultaneous?

[Selection](../../space/space_from_reason_alone.md#25-selection) gives no
priority to the order in which the Observer considers Entities.
[Section 39.1](../../space/space_from_reason_alone.md#391-why-do-we-need-collections-of-collections)
uses agreement across all permissible questions, including those about
Collections nested to any finished depth.
[Section 26](../../space/space_from_reason_alone.md#26-collections-of-collections)
requires that each Collection could be written down completely. There can still
be infinitely many different questions. In a proof we can ask for **one answer
to each question, wherever it occurs**. We never have to finish asking all the
questions.

The [formalization, §5](../../space/formalized.md#5-records-and-consistency)
also specifies when such answers are possible. There must be a complete system
meeting the requirements. Even three simultaneous strict preferences of one
subject can violate Transitivity if each alternative is favored over the next
and the last over the first.

Here is the case we want to settle. Let $W$ be an inductive set, let $p$ be its
power set, and suppose $x\in W$. Write $s(x)$ for the set with the members of
$x$ and $x$ itself. We want

$$
s(x)\in W,\qquad \{s(x)\}\in p.
$$

There is no restriction on how the proof identified $x$. It could have used $p$
itself. The
[previous transfer](what_remains_when_we_erase_the_names.md#64-what-did-the-translation-lose)
preserved particular trials but its image of a finite power set missed some of
these singletons. That failure concerned our choice of a representative for $p$.
We will replace it with a rule asking about the entire proposed subset.

The idea of a power set given by a rule occurs in
[Does the Flexibility of Collections Give Us Power Sets?](power_sets_from_possible_answers.md).
That paper starts with a much richer supply of objects given by answer
predicates. We start again with only finite writings. We give the arguments here
from the beginning, including the test that a rule covers exactly the required
objects. We use no numerical version of Equal Contribution, external choice
principle or assumed universe of sets.

## 2. One drawing for any finite supply of questions

### 2.1 Finite lists and marks

An ordinary finite list has ordinary finite lists as entries, with no
repetitions. Use a fixed order of the writings when storing them. For example,
use a left mark before each written entry and a right mark to end a list,
reading the entries by the same convention. Dictionary order of these finite
words suffices. The
[structural word construction](../support/repeating_collections_without_arithmetic.md#71-writing-any-finite-list)
encodes the words by Collections of two existing distinct individuals. The
storage order plays no role in membership. A member is a direct entry. Equality
compares the sorted lists.

Use $e$ for the empty list. Starting with $e$, repeatedly write the list of all
previous terms of the sequence. Call these terms **marks**. For example,

$$
e,\qquad \{e\},\qquad \{e,\{e\}\},\qquad
\{e,\{e\},\{e,\{e\}\}\},\quad\ldots
$$

Each mark has exactly the earlier marks as entries. Each new writing is longer
than its predecessor. This gives a finite test for a mark on any given writing.
A finite list of marks can always be extended past every mark on the list. We
use the marks only after constructing them.

### 2.2 Descriptions

We now permit two kinds of description.

- A **plain** description has a finite list of explicit entries.
- A **special** description has a finite list of explicit entries and a finite
  list of arguments. Each argument must itself be special.

All entries and arguments are shorter descriptions. In particular a plain
description may have special entries. The intended reading of a special
description includes all marks and all subsets of each argument, as well as the
explicit entries. We will prove that reading. The special description with both
lists empty is $W$. A writing with no special part anywhere is called pure. It
gives an ordinary finite list by sorting and removing duplicates recursively.
The tags and lists use only finite words.

For each mark $m$ give **every** description $a$ an ordinary finite list
$c_m(a)$. Do the following from the inner writings outward.

1. Include as entries the results for all explicit entries of $a$.
2. If $a$ is special include every mark earlier than $m$.
3. For each argument $g$ include every sublist of $c_m(g)$.

Sort and omit repetitions. To list the sublists, take the cases of keeping and
dropping each entry in turn. Thus $c_m(W)=m$. Each $c_m$ is a finite calculation
on any given input. Enlarging $m$ means using a longer prefix in a mathematical
test. No passage of physical time is involved.

### 2.3 What must be stable?

Say a comparison holds **eventually** when some mark suffices for it and every
later mark. We will prove that for any two descriptions, inclusion of the
resulting lists eventually always holds or eventually always fails. We can then
use the eventual answers as the simultaneous reading. In particular the same
mark works for any fixed finite list of comparisons by taking the latest of
their individual bounds.

Here is the stronger assertion we need. When the inclusion fails, can one
**fixed description** witness the failure at every sufficiently late mark?
Without this there might be an apparent failure with no member to point to in
the interpretation.

**Theorem 1.** For every $a,b$ exactly one of the following holds.

- Eventually $c_m(a)$ is a sublist of $c_m(b)$.
- There is a description $z$ such that eventually $c_m(z)$ is an entry of
  $c_m(a)$ and is missing from $c_m(b)$.

Which case holds is determined by the following finite tests. Write $a\preceq b$
when all three tests pass.

1. If $a$ is special, $b$ is special.
2. Each explicit entry of $a$ passes the membership test in $b$ below.
3. For each argument $g$ of $a$ some argument $h$ of $b$ has $g\preceq h$.

Write $x\simeq y$ for inclusion passing both ways. The membership test $x\in b$
passes if any of the following holds.

- $x\simeq y$ for an explicit entry $y$ of $b$.
- $b$ is special and $x$ is pure with value a mark.
- $x\preceq h$ for an argument $h$ of $b$.

These are operations on finished writings. In an inclusion test the membership
calls have a shorter first writing. In a membership test any inclusion calls
replace the container by a shorter entry or argument, possibly exchanging the
two sides.

### 2.4 Proof of Theorem 1

Induct on the two writings together, permitting exchange of sides. Each
recursive comparison replaces at least one of them by a proper part and does not
enlarge the other. The induction proves both the inclusion assertion and that
the membership test agrees eventually with being a direct entry.

First observe when $c_m(x)$ is one of the marks before $m$. For a pure $x$ its
value is fixed, so this eventually happens exactly when it is a mark. A special
$x$ contains all the earlier marks in its calculation. It cannot equal an
earlier mark, since that would put that mark among its own entries. A plain
writing having a special descendant cannot give an earlier mark either.
Following the explicit entries to the first such descendant would have to give
earlier marks throughout.

This settles the second membership clause. For the first clause use the two
inclusion results at each explicit entry. Equality of ordinary lists is mutual
inclusion. For the third clause use inclusion against each argument. A finite
disjunction of settled tests settles the same way. This proves the membership
assertion.

If all the inclusion tests pass, take one bound beyond the finitely many bounds
used. Entries coming from explicit entries are covered by the membership result.
The earlier marks are covered by the flag. Every sublist contributed by $g$ is a
sublist of the result for its covering argument $h$. Inclusion follows.

Suppose some test fails.

**A missing flag.** If $a$ is special and $b$ plain, take a mark different from
the pure mark values of the explicit entries of $b$. Eventually it is earlier
than $m$. By the first observation none of the other entries of $b$ can give
that earlier mark either. Its own pure description witnesses failure.

**A missing entry.** The failed membership test supplies the explicit entry
itself as witness.

**An uncovered argument.** Let $g$ be an argument of $a$ with no covering
argument of $b$. For each argument $h$ of $b$, induction gives a fixed
description $v_h$ whose result eventually belongs to $c_m(g)$ and is missing
from $c_m(h)$. Keep the resulting finite list of descriptions. It may be empty.

Make a plain description $z$ with those entries. We may adjoin any fixed finite
list of marks. They eventually all belong to $c_m(g)$, since $g$ is special. We
use this freedom to achieve two things.

1. Adjoin more distinct marks than the length of the explicit list of any plain
   entry of $b$. Then $c_m(z)$ cannot equal the result for any such entry. At
   every sufficiently late mark it also differs from the result for every
   special entry. Its own fixed list bounds the number of entries while a
   special result contains the growing prefix.
2. Leave a gap. Take a mark $r$ later than the marks just added and all the pure
   mark values among the $v_h$. Add the next mark after $r$, leaving $r$ out.
   Eventually $r$ really is absent. A nonpure $v_h$ cannot give the earlier mark
   $r$, by our first observation. Thus $c_m(z)$ cannot itself be a mark. It
   contains the successor of $r$ but omits $r$.

Eventually $c_m(z)$ is a sublist of $c_m(g)$ and hence an entry of $c_m(a)$. It
misses every way to get into $c_m(b)$. It matches no explicit entry and is no
earlier mark. Against each argument $h$ its entry given by $v_h$ prevents
inclusion. This gives the required fixed witness and proves Theorem 1. $\square$

### 2.5 Why this is one interpretation

Equality $\simeq$ is eventual equality of ordinary lists. It is an equivalence
and allows substitution on both sides of membership. To check any one of these
assertions take a common sufficiently late mark for the comparisons involved and
use the corresponding facts about ordinary lists.

In particular we have

$$
a\preceq b
\quad\Longleftrightarrow\quad
\forall z\,(z\in a\ \Rightarrow\ z\in b).
$$

In the forward direction take **any** proposed $z$ and a common bound for the
three comparisons. In the other direction Theorem 1 supplies one $z$ if
inclusion fails. This proves Extensionality.

The quantifier ranges over all descriptions. The bound for a particular $z$ may
depend on it. We have no single finite mark at which all the answers have
settled. It is the rule giving the answers that is common to all questions.

## 3. The eight fixed axioms

We use the [set sentences](../lean/ReasonZFC/Diagrams/SetSentences.lean) and the
[choice graph sentence](../lean/ReasonZFC/Diagrams/DeepChoice.lean) of the
checker. Now that equality has been justified we write it as $=$.

### 3.1 Empty Set, Pairing and Infinity

The plain empty list $e$ has no members. A plain list of $x,y$ has exactly the
indicated members, also when they are equal. Any finite list of descriptions
works in the same way.

The members of $W$ are exactly the marks, up to equality. The empty list belongs
to it. For every mark the next mark has exactly the members of the previous one
and that mark itself. Thus $W$ is inductive.

### 3.2 Power Set

For a special $a$ use a special description with no explicit entries and the
sole argument $a$. Each mark already has all its members in $a$. The automatic
inclusion of the marks in the new description is therefore harmless. By §2.5 we
have exactly

$$
u\in\mathcal P(a)\quad\Longleftrightarrow\quad u\subseteq a.
$$

For a plain $a$ take the plain list of all sublists of its explicit entries,
using each sublist as a plain description. If every member of $u$ belongs to
$a$, keep precisely the entries of $a$ belonging to $u$. This sublist and $u$
have the same members, so they are equal. Conversely every sublist qualifies.

This operation also commutes with the finite calculations. For a plain input the
sublists give every sublist of the result, even if some entries acquire equal
values. For a special input every earlier mark is a sublist of the result. Hence
for each $m$ the calculation at the power description gives exactly all sublists
of $c_m(a)$.

In particular let $p=\mathcal P(W)$ once and for all. Given any $x\in W$, the
next mark $s(x)$ belongs to $W$. Therefore

$$
\{s(x)\}\subseteq W,\qquad \{s(x)\}\in p.
$$

This is the requested return to the **same** $p$. Even if a later argument
identifies a different $x$ using any number of further power sets, the proof
applies unchanged. There is no dependency restriction on such uses of Infinity
and Power Set.

### 3.3 Union

To combine the members of two descriptions, join their explicit lists and their
argument lists, using the special flag if either has it. The membership test
gives precisely binary union.

For the union of all members of $a$, combine by binary union the following
finitely many descriptions, beginning with $e$.

- Each explicit entry of $a$.
- $W$ if $a$ is special.
- Each argument $g$ of $a$.

The second instruction works since the members of marks are marks and every mark
belongs to its successor. The last one works since every subset of $g$
contributes only members of $g$, and $g$ itself is one of those subsets.

This proof uses the membership relation after §2.5. We cannot generally evaluate
a quantified claim in the finite calculations and retain its eventual answer.
For example, each nonempty mark has a last member in the sequence, while $W$ has
none.

### 3.4 Foundation and Choice

Suppose a property follows at any name when it holds at every member. Use a
property invariant under equality. First it holds at all marks by induction
along the sequence. Now induct on the writing $a$ to show it holds at every
$x\subseteq a$. Each member of $x$ belongs to $a$. It is a mark, equal to an
explicit entry, or a subset of an argument. For an explicit entry apply the
induction hypothesis there using that the entry is a subset of itself. For an
argument the induction hypothesis already covers the desired subset. This proves
the step. Take $x=a$.

If a nonempty $b$ had no member disjoint from it, the property of being outside
$b$ would pass this induction step. If all members of $x$ are outside $b$, then
$x$ cannot belong to $b$ by the supposition. Induction would make $b$ empty.
This proves Foundation using classical cases.

For Choice let every member of a family be nonempty. The family must be plain,
since every special description contains $e$. Keep one occurrence of each
distinct entry. For each take an explicit member if plain and $e$ if special.
Form the plain list of the ordered pairs $\{\{x\},\{x,y\}\}$ of entries and
selected members. The common member of the members of the pair recovers $x$. The
remaining element, if any, gives $y$, with $y=x$ otherwise. Thus the list gives
a function with exactly the required domain and values. This verifies the
sentence directly. Its scope here is limited because every eligible family is
finite.

## 4. Which families of subsets are available?

The distinction that matters now is between **Selection** in the space paper,
concerning the simultaneous consideration of Entities, and **Separation** in the
set language, which asks for a set with specified members. We can ask a question
of every candidate without having an object whose members are precisely the
candidates that answer yes.

### 4.1 Exactly what the first power set contains

Every subset of $W$ in this interpretation is either a finite list of marks or
$W$ itself. A plain description has only finitely many members and a special one
contains all marks. Conversely the indicated sets are all available. In
particular $p=\mathcal P(W)$ includes every singleton of a mark and also $W$.

**Theorem 2.** The subsets of $p$ in this interpretation are exactly

- finite lists of its members,
- $W$ together with finitely many additional members of $p$,
- $p$ itself.

_Proof._ Every mark is a subset of $W$. Thus the stated descriptions all work.
Conversely let $b\subseteq p$. The plain case is immediate. A special $b$
without arguments has the second form. If $b$ has an argument $g$, then $g$
itself belongs to $b$. Hence $g\subseteq W$. Since $g$ is special,
$W\subseteq g$ as well. The argument $g=W$ therefore puts all of $p$ in $b$.
$\square$

### 4.2 The same missing family in both schemes

Use Separation on $p$ with the test that the candidate has exactly one member.
Alternatively use Replacement on $W$ with the formula sending $x$ to $\{x\}$.
Pairing and Extensionality give precisely one output for each input. The two
requests ask for the same object.

It cannot be a finite list because different marks have different singletons. It
cannot be either of the remaining possibilities in Theorem 2 because both
contain $e$ and $e$ is no singleton. Indeed every special description contains
$e$.

Even if we keep $e$, the family of subsets with **at most one** member is
missing. It is still infinite and omits the mark $\{e,\{e\}\}$, which belongs to
every special description. Thus a flag for retaining or removing the empty list
would not by itself resolve the problem.

This is a counterexample to the sufficiency of this interpretation. The set
axioms under test ask for these families. No contradiction from the axioms
follows from our failure to supply them here.

### 4.3 A part of Separation that does hold

Any two sets here have an intersection. If either is plain, retain its entries
passing membership in the other. When both are special, form a special
description as follows.

- Keep each explicit entry on either side that passes membership on the other
  side.
- For every argument $g$ of the first and $h$ of the second include the argument
  $g\cap h$, constructed by the same rule.

The recursion terminates on the writings and intersections of special arguments
are special. Every mark belongs to both inputs. A common member not covered by
the marks or the retained entries has to be a subset of some $g$ and some $h$.
By induction that is precisely a subset of their intersection. Conversely each
contribution to the result belongs to both sides.

Consequently, on any input, we may separate using any test built by conjunction
and disjunction from

$$
x=b,\qquad x\in b,\qquad x\subseteq b
$$

with arbitrary parameters $b$ independent of $x$. For the atomic cases intersect
the input with $\{b\}$, $b$ or $\mathcal P(b)$ respectively. For the connectives
use intersection and binary union of the results.

A particularly simple test outside this class is $e\in x$. Applied to $W$ it
keeps exactly the nonempty marks. That is already impossible by §4.1.
Interchanging the roles in a membership question can therefore change the answer
to the existence question.

## 5. Using the same interpretation in the finite substitution tests

We return to the two methods of
[What Remains When We Erase the Names?](what_remains_when_we_erase_the_names.md).
The first uses anonymous membership diagrams. The other moves a finite group of
answers between two interpretations. For the second method we need more than §3.
We must be able to give a finite list of objects temporary representatives among
ordinary finite lists, then translate back **any further ordinary lists** while
preserving the old relationships.

Write $H$ for ordinary finite lists and $S$ for the descriptions of §2, using
$\simeq$ as equality in $S$.

**Theorem 3.** Given finitely many descriptions $a$ of $S$, we can take one mark
$m$ and give a rule $J$ from $H$ to $S$ such that

$$
\begin{aligned}
 J(c_m(a))&=a &&\text{for each given description},\\
 J(u)=J(v)&\ \longleftrightarrow\ u=v &&\text{for all }u,v\text{ in }H,\\
 J(u)\in J(v)&\ \longleftrightarrow\ u\in v &&\text{for all }u,v\text{ in }H.
\end{aligned}
$$

### 5.1 Reserving the special values

Add $W$ to the given list and include all subdescriptions, following both
entries and arguments. This still gives a finite list. By Theorem 1 take $m$
late enough for inclusion and equality to be correct on every pair in this list.
Take it later than every pure mark value on the list too.

For each special $a$ on the list reserve $c_m(a)$ for $a$. Equal reservations
specify equal values, and different reservations specify different values. Use
the first written representative in case of a repetition. No plain description
on the list gives a reserved input, since a special description has arbitrarily
many members. In particular $m$ is reserved for $W$.

For a reserved input use its specified value. For every other input $u$, give
$J(u)$ by the plain list of the translations of its entries. This recursion
proves $J(c_m(a))=a$ throughout the specified list. At a plain description we
simply recover all its entries by induction.

A reserved input has special output. An unreserved one has plain output. Since
these cannot be equal, injectivity on the reserved inputs and induction on the
entries of two unreserved inputs prove injectivity everywhere. The converse
follows from the definition.

Precisely the marks before $m$ translate to marks. Each is fixed, since every
reservation contains the entire prefix. If an unreserved input translates to a
mark then all its entries translate to marks. By induction they are unchanged
earlier marks, so the input itself is the same mark as the output. It cannot be
$m$, which is reserved, or any later mark, which would have $m$ as an entry.

### 5.2 The additional check needed for power sets

For every special $a$ on the list we need both assertions

$$
\begin{aligned}
 J(u)\subseteq a &\ \longleftrightarrow\ u\subseteq c_m(a),\\
 J(u)\in a &\ \longleftrightarrow\ u\in c_m(a).
\end{aligned}
$$

Prove them for all these $a$ together by induction on the arbitrary ordinary
input $u$.

First prove the inclusion assertion. For a reserved $u=c_m(b)$ it is exactly our
finite agreement on inclusion between $b$ and $a$. For an unreserved $u$, test
the translated entries of $u$ for membership in $a$. The membership assertion at
the smaller inputs gives the desired comparison.

Now prove the membership assertion at $u$. Earlier marks match the prefix by
§5.1. Agreement with an explicit entry $b$ is exactly agreement of $u$ with
$c_m(b)$ by recovery and injectivity. For an argument $g$, use the inclusion
assertion **just proved at the same $u$**, with $g$ in place of $a$. This is why
we included every argument in the specified list. The three cases are exactly
the ways to be an entry of $c_m(a)$.

This proves membership preservation when $v$ is reserved. For other $v$, direct
entries and injectivity suffice. This finishes the proof of Theorem 3. $\square$

The two assertions in this induction do not say that $J$ preserves arbitrary
quantified formulas. For instance $m$ has no member outside its finite prefix,
whereas $J(m)$ has members outside the entire image of $J$.

### 5.3 What is left of the earlier dependence condition?

Consider a finite test from
[Which Substitutions Could Give a Contradiction?](which_substitutions_could_give_a_contradiction.md#22-which-substitutions-matter).
A quantifier has a designated letter for its example at the given arguments. The
test also specifies trials at other letters. After substituting all the examples
it asks only Boolean questions about equality and membership.

The
[transfer proof](what_remains_when_we_erase_the_names.md#61-which-letters-need-to-be-known-first)
now applies with the new $S$. In particular put **all eight fixed citations in
one group**, including Power Set and Infinity. We may also put any instances
proved in $S$ there. Put the remaining Separation and Replacement citations in
the other group, using $H$ where all sets are finite. Keep the trials with their
citations.

Here is the sufficient condition. Start with examples from the first group used
as atomic inputs or as relevant parameters in the other. Trace back through the
arguments used to obtain those examples. If no example determined in the other
group is reached, the test has a solution.

Indeed, determine the indicated first-group examples in $S$, using actual
witnesses or counterexamples where required. Use ordinary $e$ when the choice
cannot matter. Supply the finite specifications of Theorem 3 for these values
and any other fixed inputs. Use their temporary representatives to settle the
second group in $H$. Bring back the results by $J$. Every tested atomic answer
there survives. Complete the first group in $S$ with the returned values now
available. The earlier first-group decisions are still correct at their restored
arguments. The final finite diagram is acyclic by Theorem 1, using one
sufficiently late mark for every arrow in a proposed cycle.

In particular the return from Power Set to Infinity and back can be as
complicated as desired within the first group. The unresolved cases of this
method involve exchanges with instances of the schemes that we cannot put in
that group.

## 6. What if we insist on simultaneity across every question?

There is a way to state this request without having to choose which set axioms
to consider first. We can compare it directly with the remaining proof
obligation.

Let $F$ range over finite groups of set citations including Extensionality.
Allow every formula of the two schemes. Use one membership relation on places
coded by finite writings. For every $F$ and every finished index $i$ require a
finite range $D_{F,i}$ of places. Begin with the same single place for all
$D_{F,0}$. Require

$$
F\subseteq G,\quad i\le j\qquad\Longrightarrow\qquad
D_{F,i}\subseteq D_{G,j}.
$$

Use just the places occurring somewhere. Exclude finite membership cycles. As in
the
[test with no designated examples](what_remains_when_we_erase_the_names.md#2-a-test-with-no-designated-examples),
require any two different places in a range to differ in membership of some
candidate in its next range.

Read a formula in $F$ or a subformula at arguments in $D_{F,i}$. For each
quantifier take the candidates from $D_{F,i+1}$ and read the body at that next
range. Use the fixed arrows for membership, agreement of places for equality and
the usual connectives. Require all citations in $F$ to give yes at the start.
Require the answer to every such question to remain the same at **every** larger
group and range, keeping its arguments. Two groups with no inclusion between
them both fit into their union. Thus even questions shared by incomparable
groups must agree.

The indices in this statement concern which candidates suffice for a question.
The statement imposes no sequence of decisions. It is one requirement on all the
answers, including questions with arbitrarily many nested quantifiers.

**Theorem 4.** With classical reasoning about proofs, this simultaneous
requirement is equivalent to $C$, the statement that no finite certificate for
falsehood passes the classical ZFC checker.

_Proof._ Suppose first that $C$ holds. Use the
[common interpretation on finite writings](one_interpretation_on_finite_writings.md#3-the-common-interpretation).
It supplies a fixed truth test in the proof for formulas at given names, by
[the formula lemma](one_interpretation_on_finite_writings.md#4-reading-a-formula).
There is no assertion that we can decide that test by a terminating search.

For each value use its first writing in order of length and then dictionary
order. A given representative has only finitely many predecessors. The order
also gives a first qualifying witness or counterexample whenever one exists. For
that assertion start with any one satisfying the condition and take classical
cases on its predecessors. This defines a unique result for every applicable
question without Choice. No finite membership cycle is possible, since Pairing
and Union would let us collect its vertices and contradict Foundation.

Begin with the representative of the empty set. For the next range keep the old
range and consider every quantified subformula of $F$ at every tuple of
arguments from the range. For a true existential include the first witness. For
a false universal include the first counterexample. The questions and tuples at
this step form a finite list. The rule depends only on the formula and arguments
in the common interpretation. Thus increasing $F$ keeps all the earlier
candidates, by induction on the index. Increasing the index retains them too.
The inner universal in Extensionality supplies a separating candidate for any
different pair.

Induction on the given formula shows that its range reading agrees with ordinary
truth. Positive universals and negative existentials work on every restriction.
The other two cases have their required examples at the next range. This proves
all the simultaneous agreements.

Conversely suppose the simultaneous requirement holds. Read membership on all
the places that occur. For each formula under test, induction on it shows that
ordinary truth here agrees with its range answer. For a universal yes, take any
trial place from any group and range. Enlarge to the union of the groups and the
later index. The universal still gives yes. Its next range contains the trial,
so the induction hypothesis gives truth of the body there. A universal no
already has a counterexample at the original next range. The existential cases
are dual. Consequently all citations hold together. Soundness on any given
finite deduction excludes a certificate of falsehood. $\square$

Thus requiring the answers together adds no further obligation once $C$ is
proved. Treating the existence of those answers as a consequence of the word
_simultaneously_ would already grant precisely what the consistency proof has to
establish.

In §§2–4 we supplied the common answers for all the fixed axioms and some scheme
instances, with no restriction on nesting. The first power set now passes the
successor trial that motivated the question. The remaining problem is especially
visible one question later. Given that all those singletons belong to the same
power set, what supplies a set containing **exactly** the singletons? Section 4
proves the failure of our present interpretation at that question. Other
interpretations remain open.

These are written proofs. We used induction on finite writings and ordinary
classical cases in the arguments about formulas and proofs. No new axiom has
been added to the space paper.
