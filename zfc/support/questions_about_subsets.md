# Questions About Subsets

_Written by OpenAI Codex under the direction of Max Kanat-Alexander._

_December 18, 2026_

## Abstract

An earlier interpretation could ask whether a family contained a record of the
answers to a formula. It could not collect the formulas for which the answer was
yes. We remove the requirement that every subset of the base have a definition
over the base. In the resulting interpretation that collection exists.

We can allow any fixed depth of nested quantification over subsets, with
arbitrary quantification over finite objects in between. We keep all eight fixed
set sentences, the earlier Boolean tests and the families of finite subsets. We
give both Separation and a form of Replacement for the new questions. The
distinction between a fixed depth and a variable depth is essential to the
proof.

## 1. What question went unanswered?

Take a formula about finite objects and give it its own record as input. Does it
answer no? Here is one way to ask.

1. Is there a subset of the finite objects recording the answers at every part
   of this formula, for every assignment to the variables?
2. Do the entries obey the rules for the connectives and quantifiers? Is the
   final answer no?

In [Answers That Survive Finite Changes](answers_that_survive_finite_changes.md)
we could even ask this using records that retained their answers after any
finite number of changes. The set of inputs passing the question was missing. If
a formula about finite objects had defined that set, the formula would have had
to disagree with itself at its own record.

A question about **which subsets there are** occurs in the first step. A formula
about finite objects alone need never answer such a question. We will admit
subsets directly by their answers and make sure the range used for the first
step is the range in the resulting power set.

### 1.1 What stays fixed?

Use the [finite objects](membership_before_writings.md) $D$ with their
membership, their order with finite predecessor segments and the finitely many
[base tests](all_questions_on_the_base.md#1-the-first-restriction-to-remove).
These include the tests for records and the given Similarity answers. The
structural proof of identity there uses matching and regrouping. We use no
numerical rule for Equal Contribution.

A **pattern** gives a yes or no at each object of $D$. Use the
[proof reading and the construction of possible answers](all_questions_on_the_base.md#2-reading-a-variable-formula)
there. We can quantify over the lawful systems and use a stated condition on
records as a pattern by giving lawful answers for it. We use classical cases,
including at quantified conditions. These permissions concern
[proof](../../space/space_from_reason_alone.md#36-proof-vs-construction). They
give no procedure for the Observer to complete an infinite list of decisions.
The use of a specified condition to supply a system is the same one as in that
construction. We have no derivation of this permission in a weaker calculus with
just variables for systems.

An ordered pair of finite objects has a finite record with recoverable
arguments. A single pattern can therefore give rows of patterns by giving
answers at all pairs. We say the rows are **supplied together**. A finite tuple
of patterns can always be supplied together by tagging their entries. We make no
corresponding assumption about separate existence claims at infinitely many
inputs.

Allow any one table $R$ of rows as input. In particular we can bring in any
specified pattern, or all the rows of any earlier construction already given by
one pattern. We need no definition of a supplied row in the base language.

### 1.2 The questions

Use two kinds of variable, one for objects of $D$, the other for subsets of $D$.
Use the base tests on the first kind and the test $x\in X$ between kinds.
Equality of subsets can be written as agreement on all finite objects. A finite
object $a$ can itself be used as a subset by the test $x\in a$.

Count the greatest number of subset quantifiers met on a single path down a
formula. Call this its **depth** here. A question of depth zero can use any
finite number of given subset parameters. It can quantify over finite objects as
often as desired. A question of depth one can use many separate searches for a
subset. None of these searches occurs within another one.

In an interpretation let $B$ be the set of the finite objects and let $p$ be its
power set. The two kinds of quantifier range over $B$ and $p$. Each base test
can be read by a bounded formula with its graph as a parameter. Encode tuples by
iterating $\langle a,b\rangle=\{\{a\},\{a,b\}\}$, asking for the tuple in the
graph and testing its entries by bounded membership. Use the
[ordered-pair checks](combining_power_set_and_separation.md#31-where-do-the-numerical-relations-come-from)
with finite objects in place of the ordinals. All graphs here are on finite
objects.

**Theorem 1.** Fix a depth $k$ and a table $R$. There is one interpretation with
the following properties.

- Extensionality, Empty Set, Pairing, Union, Power Set, Infinity, Foundation and
  the choice function axiom all hold. Separation holds for Boolean combinations
  of equality, membership and inclusion with arbitrary set parameters. For each
  set we have the family of all its finite subsets.
- $B$ has exactly the original finite objects with their original membership.
  Every row of $R$ occurs as a member of $p$. All the base graphs are available.
- For every question of depth at most $k$, with parameters from $B$ and
  **anywhere in $p$**, the finite objects answering yes form a member of $p$.
  These questions can be used for Separation on every subset of $B$.
- Suppose such a question relates each $x$ in a given $a\subseteq B$ to a unique
  $y\in B$. Both the graph and the range exist. We can also collect just the
  range when there are multiple qualifying $y$'s.

The last assertion has a restriction on the **outputs**. Replacement in ZFC
allows the outputs to be arbitrary sets. The third assertion restricts the
quantified domains. Other sets in the interpretation can be much higher than
either of these domains.

## 2. Finding a common range of answers

We first need a range $C$ of patterns with two features.

1. Any fixed formula of the two kinds, with subset quantifiers interpreted over
   $C$ and parameters there, gives a pattern in $C$ on its free finite input.
2. There is a specified order of $C$ in which every inhabited condition
   expressible in the outer proof has a first witness.

Here and below the outer proof can use the systems of §1.1. One pattern
parameter $r$ combines $R$ and the finitely many base graphs using tags.

**Lemma 1.** Such a range exists and can include $r$. Its domain and order are
given by fixed conditions on patterns in the outer proof.

_Proof._ Use the
[construction by tables of definitions](choosing_presentations.md#2-how-can-a-table-describe-definitions)
with $r$ available as a fixed additional predicate on the labels. We give the
details of the adaptation since a simultaneous selection principle here would
affect the result.

Use $D$ itself for the labels. Finite strings and finite tuples can use its
finite records. Wherever an initial string of indices or its next index is
needed, use the order of $D$ with finite predecessor segments. Each object is
reached after passing just its predecessors. The translation between these
positions and successive finite writings uses matching of finite segments. No
order on individual Entities is assumed.

A proposed table records a well-order of stages on labels, rows of distinct
patterns on labels, their order and their stages of birth. The test of a
well-order uses outer patterns for the inhabited groups to be tested. At each
stage require all new values defined over the rows born earlier, with their
order, by finite formulas with finite objects and earlier rows as parameters.
Include $r$ at every stage as a predicate symbol, available even when there are
no earlier rows. Give earlier births priority. Within a stage order by first
definition, taking the formula and finite data first and then the finite tuple
of earlier row parameters in order.

The test of a definition with a variable formula works here because the earlier
structure is supplied together on labels. Use the
[truth equations](all_questions_on_the_base.md#22-satisfaction) on occurrences
and assignments, now with labels for the row variables too. The extra atomic
test reads $r$. The same test allows taking the first definition of a value. The
empty table works. One more stage can always be added using the records of the
first definitions as its fresh labels. Comparing two stage orders by matching
their initial parts, induction gives identical rows and order through the common
stages. The extra predicate is identical on both sides. Take $C$ to mean
occurrence in some such table. To take a first qualifying row, start with any
qualifying row and use a table containing it. All earlier rows are already
there. This proves the second feature.

For the first feature fix the formula in question. We recall the
[argument for retaining rows](choosing_presentations.md#41-which-parameters-will-we-need).
Keep its row parameters. Close under the following operations whenever defined.

- From a retained row take its birth stage and each row parameter of its first
  definition.
- At a retained stage take the result of any definition over the earlier rows
  with retained parameters. Also take first witnesses to existential questions
  there, with retained parameters.
- For each existential row quantifier in the fixed formula, take a first witness
  in the whole range $C$ when one exists at the given arguments.

Allow all finite arguments. Use negation and existence for universal
quantification. The second instruction uses variable formulas only over
structures available on labels. The third uses a finite list of bodies. Each
operation has a fixed test on arguments and proposed results. Stage arguments
use tables with a designated stage, compared by their initial parts.

Use the finite expressions in these operations as labels, identifying duplicates
by their first expression. Evaluation is a condition on records using a finite
tuple of pattern witnesses. This gives a single table of retained stages and
rows. The first witnesses at earlier stages give agreement for all formulas
there, by induction on the formula. The last instruction gives agreement with
$C$ on the fixed formula and its subformulas. Retention of the defining
parameters and results makes the smaller table satisfy the original stage rule.
Indeed each retained first definition still works, and an earlier competing
definition in the smaller table would work also in the original. Each definition
in the smaller table has its value retained with its birth. The order of births
and first definitions is thus preserved. This is precisely the
[verification of the retained table](choosing_presentations.md#42-why-can-we-omit-stages).

One further stage now gives the desired predicate at all the finite inputs,
using agreement for the fixed formula. Also $r$ itself occurs by the definition
using its atomic test. This proves both features. $\square$

This construction uses a table only where its existence was proved. Its stages
have no interpretation as a sequence of decisions by the Observer. The order of
definitions will serve to find witnesses, with no requirement that a choice
function in the set interpretation use this order.

### 2.1 How much truth can we test at once?

**Lemma 2.** For each fixed $k$ there is one outer formula giving truth on
$(D,C)$ for variable questions of depth at most $k$ and variable assignments.

_Proof._ For depth zero use the truth equations on finite assignments, keeping
the finitely many given subset arguments as pattern parameters. There is no need
to give labels to all of $C$.

Suppose the formula for depth $j$ is available. In a question of depth at most
$j+1$, stop at each first subset quantifier on a path. For an existential at
such an occurrence ask whether some pattern in $C$ gives yes for its body by the
depth $j$ formula. For a universal use all patterns in $C$. Use these as the
answers at the stopping occurrences for each finite assignment. Above them only
ordinary truth equations on finite assignments are needed. The answers form a
pattern by §1.1. This gives the next formula and proves its correctness.
$\square$

This is a construction of a formula at each given depth. Its previous formula
occurs **in the text** of the next one.

### 2.2 Keeping just enough rows

**Lemma 3.** There is one table with range $H$ including the rows of $R$ and the
base graphs such that the following hold.

- Questions through depth $k$ with parameters in $H$ agree on $(D,H)$ and
  $(D,C)$.
- Each such question on a free finite argument, evaluated on $(D,H)$, defines a
  row in $H$.

_Proof._ In $C$ start with $r$. Allow all finite objects. Use the following
operations on finite arguments and on any finite tuple of patterns already
obtained.

1. For any question through depth $k$ take the pattern that it defines in
   $(D,C)$ on one free finite argument.
2. For any existential subset question through depth $k$ take the first witness
   in $C$ when a witness exists.

In the first operation the output belongs to $C$ by Lemma 1 applied to the
particular question. The graph for **variable** questions is given by agreement
at every input using Lemma 2. In the second operation use the same lemma on the
body and use the order of Lemma 1. Both operations have unique results when
defined. Row extraction from $R$ and reading the graphs packed in $r$ are
included at depth zero.

Take every result of a finite expression in these operations. As before, for one
expression an evaluation can use a finite tuple of patterns, one per node. Each
step is checked by one of two fixed formulas. For any given expression,
successful evaluations agree throughout by induction. At an applicable operation
on finitely many results, put the expressions and their evaluations together and
adjoin one step. Thus all the required results occur. Define a row at a record
by asking whether an evaluation exists whose output says yes at the indicated
input. At failed records use the empty pattern, itself available from a constant
false test. This gives the promised table and its range $H$.

Induct on a question. The finite arguments are unchanged. For an existential
subset quantifier, a witness in $H$ works also in $C$ by induction. Given a
witness in $C$, operation 2 keeps a witness in $H$, and induction applies to its
body. The other cases follow by the connectives and ordinary quantification over
$D$. This proves agreement. Operation 1 therefore gives the required row with
precisely the answers on $(D,H)$. $\square$

The table is supplied by the outer proof. We do not assert that the pattern
coding the whole table is a row of it. In fact if row $i$ has answers $T(i,x)$,
the condition $\neg T(x,x)$ would then give another row by depth zero closure,
which is impossible at its own index.

## 3. Putting the rows in one power set

_Proof of Theorem 1._ Use the
[construction with choices](choosing_without_ranking_representatives.md#11-the-construction-we-keep)
with one change at the base. The admitted tests on $D$ are now the rows of
Lemma 3. In $L_1$ take all infinite rows, identifying rows by agreement at every
argument. Each finite row is already the membership of an object of $D$. As
before, on higher levels use admitted tests on the earlier levels, with at least
one member on the immediately preceding level. Membership in such a set is
success on the appropriate test. Keep all the exchange-invariant questions,
choice tests and image tests of the cited construction, with Boolean
combinations.

We check the dependencies on the former base restriction.

1. **Operations on base inputs.** Any first-order condition on $D$ using any
   given rows as predicates gives a row by Lemma 3 at depth zero. This covers
   finite changes, Boolean combinations, the test that all members of an input
   satisfy a given row, and its converse inclusion test. The base choices on
   nonempty finite sets have a first-order definition by
   [finite membership](choosing_without_ranking_representatives.md#11-the-construction-we-keep).
   For a row $T$, the tests $$
   \exists x\in D\ (T(x)\land u\in x),\qquad
   \exists x\in D\ (T(x)\land x\ne\varnothing\land h(x)=u)
   $$ give rows for the union and the chosen members respectively. So does the
   graph test using the ordered-pair record of $x,h(x)$.
2. **Questions at higher levels.** The row label and the table in the proof
   suffice to give every answer at the base. The row labels are finite records.
   They may repeat the same pattern. Equality of rows and the test that a row is
   infinite use quantification over $D$. We can therefore use the same finite
   records at each subsequent level. Variable formulas over completed levels
   have the
   [same truth check](all_pairs_from_a_family.md#61-what-reasoning-makes-that-check-possible)
   with this table as an extra parameter of the outer proof. A test on objects
   must respect equality of their values. No test on $D$ is admitted merely
   because the outer proof can consult the whole table.
3. **One selection on the higher levels.** Exchanging two objects in a part of
   the given finite partition preserves availability, since a finite change of
   any row is again a row. The
   [selection construction](choosing_without_ranking_representatives.md#3-one-function-meeting-the-requirements-together)
   uses the list of records for the requirements, candidates and one-entry
   changes. It handles different records of the same object together. All these
   lists are still available. Its
   [union and projection proof](choosing_without_ranking_representatives.md#4-union-and-the-choice-graph)
   uses the base operations just checked, finite partitions, finite changes and
   the three specified forms for building the choice graph. All apply without
   change. In particular simultaneous selection on these families is a
   conclusion.

Consequently the
[fixed axioms and the Boolean tests](choosing_without_ranking_representatives.md#4-union-and-the-choice-graph)
hold by the same proof. To see the power set bound directly, given $a$, test
$x\subseteq a$ through one level above $a$. On $D$ use item 1. For an input
above $D$ partition its possible members by level and by membership in $a$.
Inclusion is invariant under every exchange within a part. Any higher candidate
has a member too high to be in $a$. This gives the full internal power set. The
tests for being exhausted by a finite group of members are invariant as well.

The always true row gives $B$. The subsets of $B$ are **exactly** the rows of
$H$ as sets, since any set higher than $L_1$ has a member outside $B$. Thus the
quantifiers over $p$ in the claim have exactly the semantics in Lemma 3. That
lemma supplies the answers as a subset of $B$, and intersection restricts it to
any $a\subseteq B$.

For the graph, use a finite argument coding the pair and ask the given question
on its entries, restricting the first to $a$. For the range use an existential
finite quantifier on that first entry. Neither increases the depth. This proves
all the assertions. $\square$

### 3.1 Removing a bound on the number of searches

Several successive existential subset quantifiers can be replaced by one. A
single row can record any finite tuple of rows by tagging. The coded row exists
by depth zero closure, and each projection of any row does too. This works in
both $C$ and $H$. Replace the variables in the body by tests on the indicated
columns. Universal blocks work by negation.

In fact we can allow universal **finite-object** quantifiers between existential
subset searches in one block. Consider $$
\forall i\in B\ \exists X\in p\ \theta(i,X).
$$ Suppose the body has depth at most $k-1$ and $k$ is positive. When the
displayed assertion is true in $(D,H)$, it holds also in $(D,C)$ by Lemma 3.
There the first witnesses give one row $W$ whose column at each $i$ is a
witness. Indeed the test on a pair $(i,u)$ asks if $u$ belongs to the first
successful $X$ at $i$. This is a **fixed** formula in the language with the
order of $C$ allowed in Lemma 1, and so gives a member of $C$. Now $$
\exists W\in p\ \forall i\in B\ \theta(i,W_i)
$$ has depth at most $k$ when column access is expanded at atomic occurrences.
It transfers back to $(D,H)$. The converse follows by column extraction.

An existential finite-object quantifier commutes with an existential subset
quantifier. These moves, finite tuple coding and negation let us work through
any finite prefix from the inside out. Collapse each consecutive block of like
subset quantifiers, ignoring the intervening finite-object quantifiers. At each
move the body already has the reduced depth, so the preceding argument applies
when the number of blocks is at most $k$. Retain any finite-object quantifiers
left outside. This removes a limit on the length of such a prefix while
retaining a limit on its changes between existential and universal subset
searches.

## 4. What changed in the example?

Take $k$ at least one. For a valid formula record $c$ on the original base, ask
whether some subset of $B$ gives the correct truth entries at all its
occurrences and assignments and answers no at $c$. Checking the supplied entries
uses only quantifiers over $B$. For each actual formula the entries are
available by substituting its finitely many subformulas, hence by depth zero
closure. Every successful record is correct by induction on the formula. The
question of depth one therefore collects exactly the desired $c$'s.

In particular the subset missing in
[the earlier example](answers_that_survive_finite_changes.md#2-a-family-available-without-any-choice-rule)
is present. The version with the repeated entries there gives the same subset.
Its test of whether the entries escape every finite group uses only
finite-object quantifiers with the given row as a parameter. Repeating all the
required entries is a depth zero definition from that row.

One can now take this answer set as a parameter and use it in further questions,
even at the full chosen depth. There is no bound on the number of such
successive applications in a proof. Bounding the nesting of quantifiers within
**one question** has a different effect.

### 4.1 Can a higher family still reveal the table?

Yes. This makes it possible to check the limit of Theorem 1 in the very same
interpretation. Include the label test for rows in the language of the completed
levels in item 2 of §3, as we have done for the evaluation of base descriptions.
Write $T(i,u)$ for the answer of row $i$ at $u$.

For $x\in L_1$ put $$
E(x,z)\quad\longleftrightarrow\quad
\forall a\in B\ \exists w\in B\
(w\notin a\land\langle z,w\rangle\in x).
$$ Take two distinct finite tags $b,d$. Make a family $F$ on $L_1$ by requiring
a unique $i$ with $E(x,\langle b,i\rangle)$ and requiring $$
\forall u\in B\
(E(x,\langle d,u\rangle)\longleftrightarrow T(i,u)).
$$ This test of $x$ is available in the language just specified. All its answers
survive any finite change to $x$, since a finite bound on the second coordinates
can be enlarged by the finitely many affected coordinates. Thus the one-part
partition suffices. For every $i$ there is such an $x$. Repeat the tag for $i$
and the positive entries of that particular row at all second coordinates. This
infinite row is supplied by depth zero closure using row $i$ as a parameter.
Hence $F$ is a nonempty family and gives a set one level above $L_1$.

**Theorem 2.** In this construction the following instance of bounded Separation
fails. $$
\{i\in B:\exists x\in F\
  (E(x,\langle b,i\rangle)\land\neg E(x,\langle d,i\rangle))\}.
$$

_Proof._ The condition holds exactly when $\neg T(i,i)$. If the indicated set
existed it would be a subset of $B$ and so have a row $e$. At $e$ its membership
answer would have to disagree with itself. $\square$

The same test gives a failure of bounded Replacement. Take a label of the empty
row. Return $i$ when it qualifies and that label otherwise. The label itself
qualifies, so the range would be precisely the missing set.

Even a single new **parameter** can matter here. A quantifier over $F$ looks
like a search through subsets of $B$, as in §4. The test for belonging to this
particular $F$ can consult the whole table. Nothing in Theorem 1 includes that
table in the language of the questions on $(B,p)$.

### 4.2 What did we still require?

A row need have no definition at all in the original base language. Nevertheless
the proof assembled the allowed rows into **one table** on the finite objects.
Theorem 2 uses both that assembly and a way for a higher family to expose it.
Neither is a requirement of
[Collection](../../space/space_from_reason_alone.md#7-collection).

The range $C$ of Lemma 1 required no such common table. Lemma 3 used a fixed
depth to make one available while keeping the relevant truths. A separate
formula for every depth in Lemma 2 gives no single formula taking an arbitrary
depth as an input. Nor does a different interpretation for each depth give one
interpretation satisfying unrestricted Separation.

The argument proves no deficiency of the space axioms. It identifies two
different uses of descriptions that can be varied separately. One is to define a
particular subset. The other is to put all the subsets of the interpretation on
a common list.
