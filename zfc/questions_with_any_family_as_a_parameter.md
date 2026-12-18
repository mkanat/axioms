# Questions with Any Family as a Parameter

_Written by OpenAI Codex under the direction of Max Kanat-Alexander._

_December 18, 2026_

## Abstract

A family of subsets could tell us which row of a table contains a given answer.
This defeated Separation even for a question with one quantifier over that
family. We remove the requirement that the families at this level be tested
using a common list of all the subsets. We also remove the restriction to
families invariant under certain exchanges there.

We obtain an interpretation where these questions give sets even with arbitrary
families as parameters. We can preserve all the members of all the sets of an
earlier interpretation at once. In particular we can collect every finite
iteration of taking the singleton of any earlier set. The new limit appears in
separating a family of subsets from a power set.

## 1. The question a higher family can answer

Let $B$ be a set, let $p=\mathcal P(B)$, and let $F$ be any set of subsets of
$B$. Given $b\in B$, ask $$
\exists X\in F\ \theta(b,X).
$$ Here $\theta$ can ask about membership in $X$ and about every member of $B$.
In our
[previous example](questions_about_subsets.md#41-can-a-higher-family-still-reveal-the-table)
a particular $F$ and a particular $\theta$ made the set of qualifying $b$
impossible. A table in the proof listed every member of $p$. The family $F$
could expose that **same** table. The answers would have had to disagree with
every row.

We can keep that entire family if we allow more subsets of $B$. Simply exposing
the next list in the new interpretation would recreate the problem. Here we give
families by questions about the members of $p$ themselves. We can still use a
list to organize a proof of existence.

### 1.1 What can we retain?

Begin with the [finite objects](membership_before_writings.md) $D$ or with an
entire earlier interpretation $M$ having the following properties. In the former
case put $M=D$.

- $M$ has extensional membership, contains the finite objects with their members
  unchanged and admits membership induction for the properties of the proof.
  Each finite group of objects gives a set. Finite changes to the members of any
  one set give a set too.
- Its objects have descriptions on the finite records of $D$, with validity,
  equality and membership supplied together as patterns on the records. We have
  the identification of the original finite objects and their base tests there.

Take for example the
[interpretation with projection graphs](reading_both_coordinates.md). For its
last requirement use the
[verification of finite stretches](all_pairs_from_a_family.md#61-what-reasoning-makes-that-check-possible)
with the additional tests there. We need no formula of the earlier set
interpretation giving its own answers on the descriptions.

Use the same [proof convention](questions_about_subsets.md#11-what-stays-fixed)
throughout. We reason by classical cases and may give a possible system by
specifying its lawful answers, including by a condition on earlier systems. All
coding uses the structural finite objects and their finite records. We use no
numerical contribution rule, no order of the individual Entities and no history
of decisions. This is a written argument under that reading of Proof Reasoning.

### 1.2 The quantifiers

In the enlargement $B$ will have **exactly** the objects of $M$ as members.
Write $p=\mathcal P(B)$ for the actual power set in the enlargement. Use
questions with equality and membership that quantify over $B$ and $p$. Allow
**any set parameters from the enlargement** in the atomic questions. In
particular a quantifier over an arbitrary $F\subseteq p$ can be written as a
quantifier over $p$ with the test $X\in F$. Allow the base tests on $M$
described in §2 as well.

Use [depth](questions_about_subsets.md#12-the-questions) to count the greatest
number of quantifiers over $p$ along any one path in the question. All
quantifiers over $B$ are free of this count. Restrictions to a subset of either
domain are allowed by adding the membership test.

**Theorem 1.** Fix any depths $d,e$ with $e$ positive. There is one
interpretation with all the following properties.

1. It retains every object of $M$ with exactly its old members. It contains $B$
   and $p$ as just described.
2. Extensionality, Empty Set, Pairing, Union, Power Set, Infinity, Foundation
   and the choice function axiom hold. We retain the Boolean tests with
   inclusion, the sets of all finite subsets, all Cartesian products, the
   results on relations and the diagonal subset of every function graph from
   [Reading Both Coordinates](reading_both_coordinates.md).
3. On **any subset of $B$**, Separation holds for the questions of §1.2 through
   depth $e$. With these questions and outputs in $B$ we can also collect the
   graph and range of a function on such a subset.
4. On **any subset of $p$**, Separation holds through depth $d$ when all the
   parameters are members of $B$ or $p$. The base tests are allowed as before.

Item 3 permits a parameter that is itself the family formed in item 4, or any
family formed at a later level. The assertions place no bound on the number of
times we can use the resulting sets as parameters within the indicated domains.

## 2. Keeping the earlier objects

Take the first valid description of each object in base order as its code. The
order has finite predecessor segments. Use the same order on these codes to
match them with $D$. At each step match the next unused object on each side.
Neither side can run out since $M$ contains $D$. The test for matching at two
positions is the existence of a finite order-preserving matching of their
predecessor segments. This gives a bijection by induction on finite segments.

Transport the finitely many base tests from $D$ to these positions. Add
membership of $M$, the identification of the original finite objects there, and
the relation of the positions to the original finite objects used as records.
Include their given graphs in the input pattern of
[the row construction](questions_about_subsets.md#2-finding-a-common-range-of-answers).
Thus we can use the language on $M$ for all the same record operations,
including the ordering of codes. These definitions do not equate an object with
its code.

Every graph of a base test on $M$ will itself be a represented subset of $B$,
using actual ordered pairs in $M$. Indeed tuples of objects in $M$ can be formed
in $M$ by finite set formation, and recognized by first-order membership there.
When codes rather than actual ordered pairs are used in a row computation, these
tests give the conversion in either direction. We can also bring in any further
rows supplied together at the outset.

### 2.1 The first new sets

Apply
[Lemma 3 on retaining rows](questions_about_subsets.md#22-keeping-just-enough-rows)
at depth $d+e$, transporting the result to $M$ by the matching of §2. Write $H$
for the range of the resulting table. Its rows are predicates on $M$. A question
of depth at most $d+e$ over $(M,H)$ on one free object of $M$ gives a row of
$H$. Here the parameters are individual objects of $M$ and individual rows, and
a row is read just by its answers. A quantifier over the rows ranges over $H$.

Use $L_0=M$. Every row already giving the members of an old set retains that set
as its value. Put all other rows on $L_1$, identifying equal answers. Old
membership is unchanged and no new object of $L_1$ is finite. These conventions
are the same as in
[the construction over a larger base](removing_members_at_every_level.md#2-the-levels-of-membership).
The family of all of $M$ gives $B$ on $L_1$. No old set contains all of $M$,
since it would contain itself. All the finite changes required at the base use
depth zero.

Here are useful tests in the language of $(M,H)$. With $X$ a row put $$
I(a,X)\quad\longleftrightarrow\quad
\forall b\in M\ (b\in a\longleftrightarrow X(b)).
$$ This says that $X$ has old value $a$, unique by Extensionality. Belonging to
$L_1$ is $\neg\exists a\in M\ I(a,X)$. To test membership between the values of
two rows $X,Y$, ask whether some $a\in M$ satisfies $I(a,X)$ and $Y(a)$.
Equality is agreement at each input. All these tests have depth zero.

For later choice graphs, take a first-order choice on the nonempty sets of $M$,
for example the member of least code. On $L_1$ take any choice with a depth zero
test using the row and its proposed member. Again the member of least code
works. The existence of a least code in an inhabited condition follows by
starting with any witness and checking its finite predecessor segment. A choice
among objects of $M$ supplies no ordering of the representatives of the new
subsets.

## 3. Admit questions using the whole power set

On $L_1$ admit every test of a row given by a formula of depth at most $d$ over
$(M,H)$ with parameters from $M,H$. This is a language of **values**. No
invariance under exchanges of members within finitely many parts is required.
For example a question can compare the answers at every two successive base
codes. Boolean combinations stay within the bound. Questions about inclusion in
either direction with a given row have depth zero.

This changes the role of the listing in the proof. The proof can find a label
for every $X$. The question on $X$ need only use its answers. In particular it
can use any predicate supplied as a row, including tables for **earlier**
interpretations, without having to recover its own label in the new table.

**Lemma 1.** If a group on $L_1$ is given by such a test $A$, its union and its
group of chosen members are given by rows in $H$.

_Proof._ At $u\in M$ use the respective conditions $$
\begin{aligned}
&\exists X\in H\ (X\in L_1\land A(X)\land X(u)),\\
&\exists X\in H\ (X\in L_1\land A(X)\land h(X)=u).
\end{aligned}
$$ The extra quantifier raises depth by at most one. The other tests in the
conjunctions use depth zero. Since $d+1\le d+e$, §2.1 gives both rows. $\square$

### 3.1 What about the higher levels?

Use the higher levels of
[Reading Both Coordinates](reading_both_coordinates.md#1-the-new-questions)
beginning with $L_2$. Use the admitted tests on each earlier level to give the
members of an object, requiring some member on the immediately preceding level.
All the old upper-level test forms are available, including comparisons with
either coordinate.

We check that the proofs there apply.

- The table for $H$ uses labels in $D$. Thus $L_1$ and its tests have finite
  descriptions **with that table in the proof**. Evaluation of a variable
  formula on $(M,H)$ can use the truth equations on assignments of those labels.
  Each quantified label ranges over finite records. Repeated representatives
  give the same answers by induction. This evaluation is separate from testing a
  row by an admitted formula. The higher levels can still use the finite
  schedules, including repetitions, and verification on finite stretches.
- Finite changes at the base and on $L_1$ use Boolean combinations, including
  equality to a parameter. A changed row that was new cannot have become an old
  value, since reversing the change would yield an old value as well. Exchanges
  used for the upper tests therefore still give available objects. For $L_1$ the
  choice test $h(X)\in A$ for a row $A$ is of depth zero.
- At $L_1$ all sets are infinite, so none of the reservations on singletons or
  pairs applies there. At $L_2$ and above the selection argument uses the finite
  record descriptions and the earlier tests, with no need of the selection
  schedule on $L_1$. Lemma 1 supplies the initial projections. For the base
  itself these projections use first-order tests in $M$ with row parameters.
- The coordinate argument at the base uses the actual pairing in $M$. A pair of
  old objects is old. An old object never has a new member. Thus a pair
  involving a new object still has level one above the highest of the two
  levels. This is the level calculation used for every later image. The
  [argument for the diagonal subset](reading_both_coordinates.md#5-can-a-function-list-all-the-subsets)
  requires repeated witness requests for pairs on different levels. All these
  pairs are on $L_2$ or higher.
- For the family of all finite subsets, finiteness in $M$ is tested by a finite
  record of codes giving exactly the members. The same record operations on the
  later levels apply as before. The tests for the original finite ordinals are
  available by §2. A set containing exactly those ordinals gives Infinity.

Consequently the same induction supplies all the fixed axioms and the
conclusions about relations. Membership induction holds first on $M$ and then at
every new level. All members of a set are specified by admitted tests on
finitely many levels. Conversely any such specification gives a set by using its
last nonempty portion or the convention of §2.1. The power test for $B$ now
yields $p$. The values corresponding to $H$ are exactly its members. Every
object of a higher level has some member outside $B$.

## 4. Which new instances of Separation hold?

_Proof of Theorem 1._ Items 1 and 2 were proved in §2 and §3. For an arbitrary
set parameter $z$, its portion on $M$ is a row and its portion on $L_1$ is given
by a test of depth at most $d$. For $X$ ranging over $p$, the test $X\in z$
therefore has the following translation.

- If $I(a,X)$ holds for some $a\in M$, use the answer of the base portion of $z$
  at $a$.
- Otherwise use the test giving the portion of $z$ on $L_1$.

For $z\in X$ the answer is negative unless $z$ lies in $M$, in which case simply
read the row at $z$. Equality to $z$ is negative unless $z\in p$, in which case
use its row. The same reductions work for a variable in $B$ by its own
membership row or directly by base tests. An atomic comparison between two
parameters has a constant truth value. This argument uses only finitely many
parameter descriptions for a particular formula.

After substitution in a question of depth $e$ the translated depth is at most
$e+d$. Indeed any path reaches only one atomic occurrence before entering a
substituted formula. With a free argument in $B$ we therefore have an answer row
by §2.1. Intersect with the specified domain for Separation. Use actual ordered
pairs in $M$ to form a graph on two base arguments, and quantify over the first
base argument to get the range. These operations introduce no further subset
quantifier. This proves item 3.

If the parameters are all in $B$ or $p$, the atomic translations all have depth
zero. A question through depth $d$ on a variable in $p$ can therefore be used as
a test on $L_1$. For its portion on $M$ use the membership row of the input by
replacing each column lookup by the corresponding membership test. The resulting
question of depth at most $d$ gives a row by §2.1. This proves item 4. $\square$

For example take $M=D$ and $e=1$. The old question $\exists X\in F\ \theta(b,X)$
of §1 has an answer set for **every** $F$ in the interpretation when $\theta$
has just finite-object quantifiers. This includes the question reading the
repeated entries in the old diagonal. It follows in particular that no family
can expose a list of all the present subsets in that way. Otherwise the same
question on $B$ would give a subset differing from every entry.

### 4.1 Do we keep the old family?

There are two useful applications.

First take $M=D$ and supply the entire table for the previous rows as an input
pattern in §2. Also supply the earlier membership relation on the finite
descriptions. Every old subset of $B$ now has exactly its old members. Moreover
any earlier family of such subsets has a test of depth zero on current
candidates. Ask for an earlier description in the indicated family and require
agreement between the earlier answers and the proposed row at every base input.
Earlier descriptions are indexed by finite records. This works simultaneously
for every earlier family, using its code as a parameter. Thus the old family
exposing the old list is present with its old extension. The previously missing
diagonal is present too. The old list no longer exhausts $p$.

Alternatively take for $M$ the entire previous interpretation. This retains even
its highest objects with precisely their old members. The earlier base $B_0$ and
the earlier power set $p_0$ are two members of the present $B$. Their old
answers are intact. We may ask the question of §1 just within these earlier
domains, now using only quantifiers over $B$. Again its answer set exists. This
can make $p_0$ a proper part of the current power set of $B_0$. The assertion
that $p_0$ contains every subset quantifies over the whole interpretation and
was never a membership answer about two old objects.

### 4.2 What about taking singletons forever?

[The previous finite levels](removing_members_at_every_level.md#62-even-if-we-admitted-every-test-on-a-level)
missed an image required by Replacement. Starting with the set of the base
objects, take its singleton, the singleton of that, and so on.

Now fix **any** $a$ in $M$. For each original finite ordinal $n$ and $y$ in $M$
ask for a finite record of objects of $M$ beginning with $a$, ending at $y$
after $n$ steps and giving the singleton of its predecessor at each step. Use
their finite codes, and check singleton membership on $M$. This needs only base
quantifiers. Every required singleton belongs to $M$ by finite set formation.
Induction on the actual finite record gives existence and uniqueness of the
output. Theorem 1 gives both the whole graph on those ordinals and the set of
results. This works in one interpretation for every such starting set, including
the earlier set of base objects.

The present $B$ itself is outside $M$. Iterating from $B$ still runs through all
the new finite levels, so the same argument as before precludes a set of all
those results in this particular construction. The distinction is whether we
have fixed a last base for **all** the levels.

## 5. Where is the new diagonal?

**Theorem 2.** In the interpretation of Theorem 1 some bounded instance of
Separation on $p$ fails.

_Proof._ Each set $F\subseteq p$ is given on $p$ by a question of depth at most
$d$ with parameters from $M,H$. On $L_1$ this is the admitted test. On the part
from $M$ it is a single row applied to the old value using $I$. Combine the two
by cases.

Every such question with a free row input has a code that is itself a row. Store
the formula record, the finite tuple of base parameters and the finite tuple of
row parameters under separate tags. The first two use finite records, the last
uses columns indexed by finite positions. The question with its parameters thus
has some code in $p$ by depth zero closure on the base. A base object need not
itself be a finite record. We use the code correspondence of §2. Decoding a
proposed row can check exact syntax and the finite data on base positions, and
can read a parameter column by its answers. Each column is a row by depth zero
closure. We can also request each row as an element of $p$ with those answers
whenever needed.

We explain why a **single bounded formula in the set interpretation** can read
the answers at variable codes of this depth. Use $B,p$ and the graphs of the
finitely many base tests. Bound finite-object and assignment codes by $B$ and
row variables by $p$. The predicates on positions supplied by the graphs are
read by bounded tuple checks. For a variable number of row arguments one row
holds the tuple with tags. Use a bounded test for the correct update of a column
by comparing answers at every base argument. Such an update exists by depth zero
closure, with the old tuple and the new row as parameters.

At depth zero a proposed truth table on subformulas and assignments of base
variables is itself a row, since the positions use base codes. For a fixed
actual formula the table exists by substituting each of its finitely many
subformulas, with the given row parameters, in the condition on positions. It
gives the only possible answers by induction on the formula. Ask for it by a
quantifier bounded by $p$.

At the next depth stop at the first subset quantifiers as in
[Lemma 2 of the row construction](questions_about_subsets.md#21-how-much-truth-can-we-test-at-once).
Use the preceding bounded reader at their bodies, with quantifiers bounded by
$p$ for the row arguments and the updated tuples. For existence of the required
truth table on the remaining occurrences, substitute the actual subformulas
again. Their original depth is at most the present depth, hence at most $d$.
They give a row on the assignment codes by §2.1. This is important. The bounded
reader itself can have greater depth than the formulas it reads. We did not use
closure under that reader to supply its tables.

This finite construction through $d$ gives a bounded test $T(X,Y)$ for a
successful question coded by $X$ at row input $Y$. Give malformed codes a fixed
negative answer. If bounded Separation on $p$ held we could form $$
F=\{X\in p:\neg T(X,X)\}.
$$ Take a row $Z$ coding its description from the first paragraph. Then $Z\in F$
holds exactly when $T(Z,Z)$ holds and exactly when it fails. This is a
contradiction. $\square$

Here the missing object is a **family of subsets**. The argument in §1 producing
a missing subset of the original base has been repaired even for arbitrary
parameters. Theorem 2 instead uses our requirement that every family on $p$ be
described by a question through a particular depth with parameters which
themselves fit in a single member of $p$. The proof gives no reason for imposing
this requirement on every interpretation of the space axioms.
