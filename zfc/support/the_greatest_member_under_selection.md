# The Greatest Member Under Selection

_Written by OpenAI Codex under the direction of Max Kanat-Alexander._

_December 18, 2026_

## Abstract

If the Observer considers all members simultaneously, in what sense can one of
them be last?

Starting with three individual Entities, we exhibit a fixed subject and a rule
for forming alternatives. Each application of the rule gives an alternative
strictly more similar to that subject than every preceding one. At most six
initial comparisons suffice to set up the rule. We derive this directly from the
space axioms, without invoking the global Ordering of differences or calculating
contributions.

We use this comparison to settle a missing case of Separation and Replacement.
In one interpretation we collect the greatest members of all nonempty finite
groups of marks in a single function graph. We can also collect exactly the
groups containing the immediate predecessor of their greatest member. We give a
more general proof using finite unions of intervals, and a new obstruction
involving every other mark.

## 1. What can be greatest?

By [Selection](../../space/space_from_reason_alone.md#25-selection) neither side
of a Collection has priority. In particular writing $(U,V)$ gives no reason to
call $V$ last. But a third participant may favor $V$. The same $V$ is favored
when we write $(V,U)$.

The space paper distinguishes
[Most Similar](../../space/space_from_reason_alone.md#49-most-similar) and
[Ordering](../../space/space_from_reason_alone.md#41-ordering). Ordering
compares even two differences with no common endpoint. For Most Similar one
subject suffices. In a finite group of alternatives that this subject can
compare in pairs, we can retain a winner from each comparison. Transitivity
gives a winner over the whole group. There may be ties.

We need a precise kind of group for the
[question at the end of Leaving Out a Collection](../unworkable/leaving_out_a_collection.md#9-what-if-the-condition-looks-inside-the-group).
Its members are marks. The empty writing $e$ is a mark. Given a mark $i$, the
next mark $s(i)$ lists the entries of $i$ and $i$ itself. Thus

$$
e,\quad \{e\},\quad \{e,\{e\}\},\quad\ldots
$$

Each is an ordinary finished writing. Write $i<j$ for $i\in j$ on marks.
Induction on these writings gives the strict order. We will realize this order
exactly by the answers of one subject. In particular we will rule out ties on
this particular family.

### 1.1 The structural test we use

We use [Collection](../../space/space_from_reason_alone.md#7-collection) and the
[structural identities](repeating_collections_without_arithmetic.md#11-what-we-take-from-the-space-paper).
Write $[U,V]$ when reasoning about descriptions. A repeated reference $[U,U]$
means $U$. When forming an actual Collection we check that the two participants
are distinct.

Here is the
[matching test](repeating_collections_without_arithmetic.md#31-matching-two-marks)
for one specified individual. Mark its occurrences and leave the other leaves
blank. Pad the two trees to a common depth by repeated references. Write
$U\prec V$ if we can match the final positions bijectively with every marked
position of $U$ facing a marked one of $V$, and some blank of $U$ facing a
marked one of $V$. This strict test suffices to distinguish the participants.
Identical participants would admit a matching preserving all labels, which by
finite cancellation rules out the strict match.

Matching is transitive and preserved by further padding. A strict match between
two writings stays strict on pairing each with the same writing. Use the match
in one branch and the identity in the other. Consequently

$$
U\prec V\quad\Longrightarrow\quad
U\prec[U,V]\prec V
$$

by comparison with $[U,U]$ and $[V,V]$. We use $\prec$ only to verify
distinctness. It makes no assertion about a Similarity answer.

## 2. A fixed subject that makes all the comparisons

**Theorem 1.** Given three distinct individuals $A,B,C$ in a lawful universe, we
can find a participant $X$ and a starting participant $P$ such that, writing

$$
Y_e=P,\qquad Y_{s(i)}=(X,Y_i),
$$

all these pairings are legal. For every pair of distinct marks $i,j$ the
question at $X$ is permissible and

$$
i\in j\quad\Longleftrightarrow\quad
X\text{ favors }Y_j\text{ over }Y_i.
$$

### 2.1 Six possible starting questions

Take $P$ from the three possibilities

$$
(A,(B,C)),\qquad (B,(A,C)),\qquad (C,(A,B))
$$

and take $Q$ from $A,B$. The three possibilities for $P$ are distinct. Marking
the outer individual in any one of them gives a strict match from either of the
others to that one. At the common layer the outer individual can be matched to
itself with one occurrence left over.

For each pair form $M=(P,Q)$ and ask whether $P$ favors $M$ over $Q$. These
questions meet
[Participation](../../space/space_from_reason_alone.md#28-participation). Indeed
$Q\prec M\prec P$ on marking an individual of $P$ other than $Q$. Use $Q$ itself
and the two other individuals from $P$ and $M$.

**At least one answer favors $M$.** By
[Separation of individuals](../../space/space_from_reason_alone.md#32-separation)
there is a question with alternatives $U,V$ at which $A,B$ give different
answers. One of the three possibilities for $P$ differs from both alternatives.
It can answer that same question. Use $A$ from $P$ and the representatives that
worked for $A$ from $U,V$. By
[Universal Similarity](../../space/space_from_reason_alone.md#6-universal-similarity)
its answer differs from that of at least one of $A,B$. Take that individual as
$Q$. Now $P,Q$ are distinguishable, so
[Affinity](../../space/space_from_reason_alone.md#34-affinity) gives the claimed
strict answer.

The separating question proved that one of the six trials succeeds. We need
never find that question. Work with any successful trial. The strict answer
itself suffices for the rest of the proof.

### 2.2 Why the questions stay legal

Put $X=(Q,M)$ and form the $Y_i$ of Theorem 1. Keep the same individual marked
in the structural test. We have

$$
Q\prec X\prec M\prec P,\qquad
X\prec Y_{s(i)}\prec Y_i
$$

by induction starting at $P$. In particular no pairing repeats a participant. We
will ask every $Y_i$ about the same two alternatives $M,Q$. We still have to
check that a $Y_i$ cannot be $M$.

Write $Y_1,Y_2$ for the results of applying the rule once and twice. Comparing
with $M=[Q,P]$ gives

$$
M\prec Y_1=[X,P]\prec[M,P].
$$

Reverse the two sides of $[M,P]$ and apply the exchange identity.

$$
\begin{aligned}
Y_2=[X,Y_1]&\prec[X,[M,P]]\\
&=[[Q,M],[P,M]]\\
&=[[Q,P],[M,M]]=M .
\end{aligned}
$$

Every later result is strictly below $M$ in the same test. Thus all the
indicated participants are distinct where required. Every one of $P,M,X,Y_i$
contains all of $A,B,C$. With $Q$ as one participant choose the other two
individuals from the remaining participants. When all three have full support
use one different individual from each. This proves Participation throughout.

### 2.3 Why the answers are strict

[Balance](../../space/space_from_reason_alone.md#33-balance) says $X$ ties $M$
and $Q$. The successful trial says $Y_e$ favors $M$ over $Q$. By
[Agreement](../../space/space_from_reason_alone.md#29-agreement) pairing a
respondent giving that strict answer with the tying respondent preserves the
strict answer. So every $Y_i$ favors $M$ over $Q$.

This particular question distinguishes $X$ from every $Y_i$. By Affinity, $X$
favors $(X,Y_i)$ over $Y_i$. By
[Transitivity](../../space/space_from_reason_alone.md#24-transitivity) the same
strict preference holds between any later and earlier alternatives. Reversing
the question preserves which alternative is favored by Selection. This proves
Theorem 1. $\square$

## 3. A group and the question about it

Take a nonempty finite group $S$ of distinct marks. Its alternatives are the
$Y_i$ for $i\in S$. The most similar to $X$ is unique by Theorem 1. Call its
mark $g(S)$. We can find it by splitting the group into two nonempty parts and
comparing the winners of the parts. For a singleton use its one member.
Induction shows that the result is independent of every split and of which
alternative we mention first.

There are two operations here. We may form a Collection from two distinct
alternatives. We may also ask $X$ which it favors. In the second operation we
retain the favored alternative. We have no rule saying that the Collection
itself equals the winner.

For individuals, every nonempty finite selection can be grouped into a single
participant by
[combining the supports](../unworkable/leaving_out_a_collection.md#1-which-objects-should-disappear).
For our alternatives the underlying individuals are always the same three. To
retain the particular group we use a
[Collection writing](repeating_collections_without_arithmetic.md#71-writing-any-finite-list)
of its list of marks. This records exactly which questions to ask. The winner
can be found using only the answers in Theorem 1.

If $g(S)=e$ there is no preceding mark. Otherwise the writing $g(S)=s(i)$
identifies the unique immediate predecessor $i$. Our test is

$$
E(S)\quad\Longleftrightarrow\quad
\text{some }i\in S\text{ satisfies }s(i)=g(S).
$$

Set $E$ false on the empty input. We can check the relation by the single step
$Y_{s(i)}=(X,Y_i)$ on each proposed $i$ and structural identity with the winner.
The rule is injective by Theorem 1. There is no need to inspect a hidden
decomposition of a participant. In the order language the same check asks for a
selected $i<g(S)$ with no mark strictly between $i$ and $g(S)$.

For example, with $0,1,2,3$ abbreviating the first four marks, both groups below
have the same winner.

| Marks offered | Winner | Does one application to a member give the winner? |
| ------------- | ------ | ------------------------------------------------- |
| $\{0,1,3\}$   | $Y_3$  | No                                                |
| $\{0,2,3\}$   | $Y_3$  | Yes, from $Y_2$                                   |

**What remains to prove?** For every given $S$ we have the test and, when
applicable, its winner. We want one set of **all** the groups passing the test
and one set of **all** the pairs $\langle S,g(S)\rangle$. The
[previous interpretation](../unworkable/leaving_out_a_collection.md#9-what-if-the-condition-looks-inside-the-group)
cannot supply even the family failing the test. The rest of the paper constructs
an interpretation that can.

## 4. Which parts of the group must we keep?

We continue to work with finished writings and induction on them. Use the
[finite tests](../unworkable/leaving_out_a_collection.md#2-finite-tests) of the
preceding paper. An order formula has variables for marks, fixed marks,
equality, earlier than, the logical connectives and quantifiers over marks. A
formula about $S$ may also ask whether a mark belongs to the supplied finite
list $S$. Its quantifiers still range over marks.

An interval $[a,b]$ here contains every mark from $a$ to $b$ inclusive.
Singleton intervals are allowed. We use brackets in this sense for ordered marks
from now on.

### 4.1 A condition on tests

Admit a test $\phi(S)$ given by such a formula and a finite bound $b$ with the
following property.

> For every $S$ there is a sublist $T$ made of at most $b$ intervals such that
> for every $U$ with $T\subseteq U\subseteq S$, the answers $\phi(U)$ and
> $\phi(S)$ agree.

These are intervals of the **whole order**, so every intervening mark of an
interval must belong to $T$. The empty list uses no intervals. The bound is
attached to the formula. The lengths of the intervals are unrestricted.

For example, to preserve $E$ on a nonempty group, retain the winner. If its
immediate predecessor is present, retain that member too. A missing predecessor
cannot be introduced by removing members. Thus two singleton intervals suffice
in all cases.

Here are other examples.

- Any
  [pattern test](../unworkable/leaving_out_a_collection.md#23-which-patterns-occur-in-a-group)
  works. Retain a tuple for each pattern present. An absent pattern stays
  absent.
- To preserve the assertion that $S$ itself is a mark, retain the whole initial
  interval when it is a mark. Otherwise retain an entry above an omitted
  position.
- To preserve the assertion that $S$ has no gap between selected marks, retain
  the whole interval when true, or two selected marks on opposite sides of a gap
  when false.

Boolean combinations are permitted. Take together the retained lists for all the
tests. A union of finitely many intervals can be written as disjoint intervals
by sorting the endpoints and merging overlaps.

This is a testable condition on a proposed instruction. The
[finite table procedure](../unworkable/leaving_out_a_collection.md#22-deciding-whether-any-finite-list-works)
decides formulas that additionally quantify over finite lists. Quantify over
$S,T,U$ in the displayed requirement. To express the bound, try each permitted
number of intervals, quantify over their endpoints and require that membership
in $T$ agree everywhere with membership in their union. The procedure decides
whether the supplied bound works. We need no procedure for finding a bound when
none is given.

### 4.2 Selecting members

Permit a formula $F(S,x)$ that gives a unique $x\in S$ on every nonempty finite
$S$. Write it as $f(S)$. Require a bound as in §4.1 preserving the **value** on
intermediate sublists, retaining the selected member itself. The finite table
procedure checks these requirements too.

The first member $t(S)$ and greatest member $g(S)$ each need one retained
member. We can likewise retain any fixed number of greatest members. If a
requested position is unavailable, use the first member as default on nonempty
shorter lists, keeping the entire shorter list in this case.

We keep the earlier operation $q(S)$, the first missing mark. It is outside $S$.
Its value is preserved by retaining all marks earlier than $q(S)$, one interval
or the empty list. The missing mark stays missing.

**Lemma 1.** Any order condition on a finite tuple of these selected values and
the first omission is an admitted test on nonempty groups. One may prescribe
either answer on the empty group.

_Proof._ Express the values by their defining formulas and quantify over their
mark variables. Retain the union of their witnesses, including at least one
selected member for a nonempty input. The value of the order condition cannot
change. $\square$

For a fixed size, substitute a finite tuple for $S$ in all these formulas. For a
mark $S=i$, substitute $x<i$ for $x\in S$. In both cases everything becomes an
ordinary order condition.

## 5. When can we find a group?

The main issue in taking a union is that the input $S$ may disappear from the
output. Write $K(S)$ for an admitted test. We include any size conditions in
$K$. Size at least a given bound is preserved by keeping that many members when
available, and exact size follows by Boolean operations.

### 5.1 Keeping the values but forgetting the group

**Lemma 2.** Each of the following questions is an order condition on the
supplied marks.

- Is a given mark a member of some $S$ passing $K$?
- Can a given tuple occur as the values of specified selectors and, if
  requested, the first omission, on a nonempty $S$ passing $K$?

_Proof._ For the first question retain the proposed mark as well as witnesses
for $K$. For the second retain witnesses for every value and $K$, and one member
to preserve nonemptiness. In either case there is a solution if and only if
there is one consisting of a bounded number of intervals. Try each allowed
number and quantify over the endpoints. In each formula replace $x\in S$ by the
disjunction of the interval conditions on $x$. This uses ordinary order
quantifiers only. $\square$

### 5.2 Staying inside another group

**Lemma 3.** For a finite list $R$, the question whether there is an
$S\subseteq R$ passing $K$ is an admitted test on $R$.

_Proof._ If some $S$ works, the intervals retained for $K$ give a smaller
solution $T$ of boundedly many intervals. Thus quantify over endpoints as above,
checking that every mark of the proposed intervals belongs to $R$. This gives a
formula in the required language. When true retain $T$ in $R$. When false the
answer stays false under arbitrary removals. $\square$

### 5.3 Avoiding another group

**Lemma 4.** For a finite list $Z$, the question whether there is an $S$
disjoint from $Z$ passing $K$ depends on membership in $Z$ at only finitely many
fixed positions. These positions and the test can be found from the instruction.

_Proof._ It suffices as before to consider boundedly many intervals. Write them
with increasing endpoints, allowing a singleton, and separate successive
intervals by at least one missing mark. Include the empty case as a separate
trial. We have an order condition on the endpoints.

Use the
[finite order test](../unworkable/which_parts_of_a_power_set_can_we_recover.md#22-a-finite-test-for-order-conditions).
It records the order and ties of the endpoints and fixed marks, including $e$.
Each gap between successive distinct marks in the record gives the number of
strictly intermediate marks, truncated at a fixed bound $d$. A recorded $d$
permits any gap at least $d$. There are finitely many records. Consider a
realizable one passing the order condition.

Take $B$ larger than the whole span needed to place all the endpoints after the
last fixed mark using the shortest gaps allowed by the record. For instance,
with $h$ endpoints take $B$ larger than $h(d+1)$. Consider any solution and the
first gap of at least $B$ after the last fixed mark, including a gap starting at
that fixed mark. Before it, every position is bounded by the last fixed mark
followed by $h$ steps of length $B+1$. If no such gap occurs the entire trial is
bounded.

Let $a$ be the left end of the large gap. Beyond the last fixed mark no fixed
position has to be moved. There are two cases.

1. **No interval covers the gap.** Keep the prefix through $a$. The remaining
   endpoints can be translated together beyond every mark of $Z$, making the gap
   as large as needed. The record is unchanged. For any bounded prefix of this
   kind it suffices to test that its selected positions avoid $Z$.
2. **An interval covers the gap.** Keep the prefix through $a$ and place the
   entire remaining tuple with the shortest permitted gaps. The last endpoint
   now lies within the old filled gap. Every selected position after $a$ in the
   new trial was already selected in the old one. So this bounded trial still
   avoids $Z$ and has the same record.

There is no endpoint in the interior of the gap, so these cases exhaust it. For
the second case extend the earlier bound by $B$. We can now try all bounded
trials and all bounded prefixes with a free gap as in the first case. At a free
gap require a truncated gap entry and a realizable suffix. Each successful
prefix can be completed for every finite $Z$ missing its selected positions. The
resulting finite disjunction gives the asserted test. $\square$

## 6. Reading all the answers as sets

We now change the instructions of
[Leaving Out a Collection](../unworkable/leaving_out_a_collection.md#3-what-may-a-name-contain).
The earlier paper proves its interpretation by finite tests on writings. We give
the modifications to those proofs. A set axiom verified for the earlier
interpretation is never used as an axiom for this one.

Write $W$ for the name for all marks, $p$ for its power set and
$\operatorname{Fin}(W)$ for the finite groups of marks. As before the intended
special values are

$$
D_S=W\setminus S,\qquad
N_S=\{Z\in p:Z\cap S=\varnothing\},\qquad
H_S=\{Z\in p:Z\cap S\ne\varnothing\}.
$$

### 6.1 The instructions

A name has finitely many explicit entries, rows and power arguments. A row gives
the values of a finite brace expression called its template at all qualifying
inputs. Plain names have only explicit entries. All other names are large. A
power argument must be a shorter large name. Its instruction gives all subsets
of that name. Explicit entries are also shorter names.

Keep ordinary rows unchanged. Their inputs are finite tuples of marks under
order conditions. All input variables must occur in the template. Quantify away
unused variables.

For the other rows use the following instructions on a finite $S$. Each row
allows an admitted test of §4.1. The notation $f$ in the table permits any
finite list of selectors of §4.2, including $t,g$. The other allowed leaves are
fixed ordinary lists. Each designated required leaf must actually occur.

| Row          | Input        | Variable leaves           | Required                  |
| ------------ | ------------ | ------------------------- | ------------------------- |
| Finite group | Nonmark $S$  | $S,f(S),q(S)$             | $S$                       |
| Deletion     | Nonempty $S$ | $S,f(S),q(S),D_S$         | $D_S$                     |
| Family       | Nonempty $S$ | $S,f(S),q(S),D_S,N_S,H_S$ | At least one of $N_S,H_S$ |

Use any lower size threshold in these rows. Supply the empty deletion separately
by $D_e=W$. Retain the earlier fixed-size versions using increasing tuples and
arbitrary order conditions. For families the size is positive. In a fixed-size
template write $S$ as the list of tuple entries.

To raise a size threshold to $k$, supply the removed sizes separately. For each
fixed size, use ordinary order conditions to split into cases according to which
tuple entry each selector returns. The first omission of a list with $j$ entries
is among the first $j+1$ marks. Split into these cases too. Finite groups of
fixed size give ordinary rows. On a mark input $S=i$ a selected value is given
by an order relation in $i$ and the proposed value, as in §4.2.

As in the
[previous normalization](../unworkable/leaving_out_a_collection.md#35-normalizing-the-instructions),
expand finite ranges into explicit entries. The finite table procedure decides
whether qualifying inputs use arbitrarily late marks. Below a bound we can
enumerate them. For a fixed input every special leaf has its old name. In
particular $N_S$ uses the power argument $D_S$, and $H_S$ uses the three tests
on marks, finite nonmarks and deletions given there. The recovery argument below
ensures that unbounded inputs give infinitely many outputs in the last three
kinds of rows.

### 6.2 Finite readings

Keep the
[three finite ranges](../unworkable/leaving_out_a_collection.md#4-three-finite-ranges).
Take a sufficiently late mark $n$, then a sufficiently late $r$ depending on
$n$, then a sufficiently late $m$ depending on both. Each assertion of eventual
agreement uses this order.

For ordinary rows use marks earlier than $m$. For deletions use $R\subseteq r$
and reserve $d_R=m\setminus R$. For finite groups use all qualifying nonmark
sublists of $m$ except these reservations. For families use $e\ne S\subseteq n$
and read the two family leaves as

$$
u_S=\{Z\subseteq m:Z\cap S=\varnothing\},\qquad
v_S=\{Z\subseteq m:Z\cap S\ne\varnothing\}.
$$

Evaluate all input tests and selectors on the finite list itself, using the full
order of marks. Every selected member is earlier than $m$. The first omission is
too, since every unreserved sublist misses a position from $r$ inclusive to $m$
exclusive, and $R,S$ in the other rows miss the last position before $m$. Take
all sublists for a power argument. Write $c(a)$ for the result of reading a name
$a$.

**Lemma 5.** At sufficiently large common size bounds the four kinds of outputs
remain disjoint. Each of the last three recovers its input. At a common input
equality of two templates of the same kind is expressible by the tests of that
kind.

_Proof._ Take a common bound $k$ on the sizes of written braces, constants and
fixed tuples. Raise the thresholds as above. At the first node on any branch
larger than $k$ and unequal to an earlier mark, the possible observations are
exactly those in the
[previous recovery proof](../unworkable/leaving_out_a_collection.md#41-recovering-the-varying-group).

- Ordinary outputs give no such node.
- A finite group gives its unreserved sublist.
- A deletion has exactly one distinct reserved sublist at those nodes. Its
  complement in $m$ gives the input.
- A family has a node that is no sublist of $m$. The two possible leaves are
  distinguished by membership of $e$. Their answers on singletons recover $S$.

Selectors and first omissions are earlier marks. They introduce no new stopping
node.

For equality use the
[comparison of templates](../unworkable/leaving_out_a_collection.md#42-comparing-outputs-at-the-same-input).
In the large-size cases treat each of $d_S,u_S,v_S$ that occurs as a distinct
letter. They exceed the brace bound and cannot occur in an earlier mark. When
$S$ is a nonmark treat it as a further letter. When $S$ is a mark, use the same
mark as $q(S)$. This split is now allowed even for families. What remains is an
order condition on the values of selectors and $q$. Lemma 1 applies. At fixed
sizes use the ordinary comparison on the tuple with the special letters.
$\square$

### 6.3 Uniform membership and fixed witnesses

**Lemma 6.** Inclusion, equality and membership of two given names settle
eventually. Failure of inclusion has a fixed named witness. The tests for
membership of a finite nonmark $S$ in any fixed name, and of $D_S$ in any fixed
name, are admitted tests on $S$ above a fixed size bound.

_Proof._ We detail where the language of the rows enters
[the earlier induction](../unworkable/leaving_out_a_collection.md#5-uniform-membership-tests).

1. **Large names and ordinary templates.** Each infinite row still supplies
   arbitrarily many distinct fixed entries by Lemma 5 and the ordinary row
   argument. All new leaves giving marks are earlier than $m$. The old proof of
   Lemma 3 thus still gives the same alternatives for a large name. Its reading
   is eventually $m\setminus F$ for fixed finite $F$, or a fixed entry
   eventually lies outside $m$. Ordinary template membership remains an order
   condition. The larger row types cannot match an ordinary output after
   adjusting the bounds. In particular the marks in any fixed name satisfy a
   unary order test and are finite or cofinite.
2. **Finite groups and deletions.** Repeat the three inclusion tests of
   [the earlier Lemma 4](../unworkable/leaving_out_a_collection.md#52-the-three-lower-kinds-of-rows).
   For a sufficiently large group or a reserved deletion to be included in a
   fixed name, the marks of that name must be cofinite. Test whether all their
   finitely many omissions are absent from the group or included in the deletion
   parameter, respectively. In the reverse direction inclusion in a deletion
   first requires a sublist of $m$. A fixed finite sublist must avoid the
   deletion parameter. For $m\setminus F$, the parameter must lie inside $F$.
   All these are admitted tests.

   Comparisons of rows use Lemma 5. On descending through braces, any ordinary
   subtemplate on the extra mark leaves now uses Lemma 1. For a part of a
   deletion template that loses its deletion leaf but retains $S$, use the
   finite group test if $S$ is a nonmark. It is unreserved since $S\subseteq r$.
   In the mark case substitute the initial segment for $S$ and use the ordinary
   order test, including the order definitions of the selected values. An order
   condition on a mark $S$ here is a test on $q(S)$, which equals $S$. Thus it
   is admitted on this case. Explicit comparisons at bounded braces and descent
   to shorter power arguments are unchanged.
3. **Families.** We have therefore recovered the two tests on arbitrary
   sublists, one on unreserved finite $Z$, the other on the reserves $d_R$. Both
   can be expressed in the
   [finite table language](../unworkable/leaving_out_a_collection.md#22-deciding-whether-any-finite-list-works).
   For a family leaf use the previous
   [uniform inclusion proof](../unworkable/leaving_out_a_collection.md#54-family-rows).
   At fixed $n$ each failure has a finite witness $Z$ or $R$. Choose $r$ to
   include the required omission witnesses and $m$ late enough that all the
   other witnesses fit and are smaller than every reservation. There are only
   finitely many $S\subseteq n$ in this argument. Tests on the extra mark leaves
   use their definitions in the same language. This step requires a decision
   procedure, without requiring every such decision to be an admitted row test.

We now have exactly the uniform tests needed by
[the earlier fixed witness proof](../unworkable/leaving_out_a_collection.md#6-reading-the-names-together).
A successful search for a row input gives a fixed input by finite search. For a
power argument reading $m\setminus F$, use the two sublist tests just obtained.
Otherwise the witness made of an entry outside $m$, one witness against each
competing power and enough further entries defeats every bounded brace. Its
bounded size excludes the growing deletions and families. The extra mark leaves
do not affect these size arguments. This proves the lemma. $\square$

## 7. Which sets now exist?

Use eventual equality and membership of the readings. Lemma 6 gives substitution
by taking common bounds. It identifies inclusion of readings with inclusion
tested on all named members, since any failure has a fixed witness. Thus the
interpretation is extensional and a power argument really supplies all subsets
of its value. A row gives precisely its intended outputs, by the fixed input
searches of Lemma 6.

**Theorem 2.** In one interpretation all eight
[fixed set sentences](../unworkable/one_power_set_for_all_the_trials.md#3-the-eight-fixed-axioms)
and the
[finite transfer theorem](../unworkable/leaving_out_a_collection.md#8-can-we-still-transfer-finite-tests)
hold. In that interpretation we have all the following sets.

- The finite subsets of $W$ passing any admitted test.
- For any selector of §4.2, its graph on the nonempty groups passing the test.
- The ranges and graphs of $D_S,N_S,H_S$ on the qualifying groups.

In particular this applies to $E$, its negation and the greatest member function
$g$.

### 7.1 Subsets of the marks and their families

Every subset of $W$ is finite or cofinite by the large name alternative in Lemma
6 and the finite case. Every such subset has a name. To specify a family inside
$p$ we may give one admitted test on finite $S$ and another on the finite
omissions $R$ of $D_R$. For the finite part split off marks, which use the
ordinary order condition of §4.2. For the rest use the bare finite group and
deletion rows, supplying $D_e$ separately.

Conversely membership in any fixed name on these inputs has this description.
Lemma 6 gives admitted tests at large sizes. On marks the ordinary order test
uses $q(S)=S$. Any order condition on the tuple of a fixed size is an admitted
test restricted to that size. Retain the whole tuple there, and retain enough to
witness excessive size on larger inputs. Combine the cases by Boolean
operations.

Thus the family of inputs exists. Write $\langle a,b\rangle=\{\{a\},\{a,b\}\}$
for ordered pairs. For a selector use the finite group template
$\langle S,f(S)\rangle$ on the nonmarks. On nonempty marks $i$ use the ordinary
template $\langle i,x\rangle$ with the order condition defining $x=f(i)$ and the
input test. Pair recovery gives the function graph. For the other graphs use a
deletion or family row retaining the appropriate leaf as in the
[earlier graphs](../unworkable/leaving_out_a_collection.md#71-the-graphs). For
their ranges use just that leaf. Include the empty input if it qualifies, with
values $W,p,e$ respectively.

### 7.2 Union

Binary union concatenates instructions. For the union of the members of a name,
explicit entries contribute their members, as does each power argument. We check
each row.

- A bare ordinary variable in an infinite row contributes $W$. A bare finite
  group contributes an ordinary row by Lemma 2.
- For a bare deletion, take one qualifying omission list if possible. Only its
  finitely many marks could be missing in the union. Use the finite table test
  to check each.
- For a bare $H_S$, Lemma 2 gives an order condition describing the marks
  occurring in at least one qualifying $S$. We want the groups meeting those
  marks. For finitely many such marks test each position. For cofinitely many
  exclude the sublists of the finite complement. Both are available by §7.1.
- For a bare $N_S$ we want the groups disjoint from at least one qualifying $S$.
  On finite groups use Lemma 4. For $D_R$ use Lemma 3 on $R$. Again §7.1
  applies.

At a brace take a row for each child. A child retaining a family leaf uses a
family row. One retaining a deletion leaf alone among the special leaves uses a
deletion row. If only $S$ and ordinary mark values remain, use a finite group
row on nonmarks. On marks substitute the initial segment as in §4.2 and put the
definitions of all used values into the ordinary order condition. If $S$ too
disappears, Lemma 2 gives the ordinary order condition on the remaining values.
In fixed-size and ordinary rows simply quantify out unused tuple entries once no
special leaf remains. Supply constant outputs explicitly when the condition is
satisfiable. This proves Union.

### 7.3 The remaining fixed sentences

Empty Set and Pairing use plain names. The marks starting at $e$ and closed
under $s$ give Infinity. We proved Extensionality above. For Power Set use a
power argument on a large name. For a plain name enumerate the sublists of the
explicit entries. Every subset agrees with one of these by Extensionality.

For [Foundation](../unworkable/leaving_out_a_collection.md#73-foundation) the
same induction applies. The added leaves are ordinary marks. Thus induction up
through ordinary lists, subsets of $W$, families of such subsets and finite
braces covers every row output. For a property inherited from all members, prove
it on all subsets of each name by induction on the name. Every member of such a
subset is an explicit entry, a row output or a subset of a shorter argument.
Applying the resulting induction to being outside a proposed nonempty set with
no disjoint member gives a contradiction.

For [Choice](../unworkable/leaving_out_a_collection.md#74-choice) a family of
nonempty sets has no power instruction. Normalize to common bounds and remove
duplicate outputs. For ordinary rows use the first written matching row and
first matching tuple in lexicographic order. For other rows a matching output
determines the input by Lemma 5. Removing overlap with earlier rows is allowed
by that lemma and Boolean closure.

Choose a written child at a brace. At the bare leaves choose $e$ from a nonempty
mark or $N_S$, $t(S)$ from a finite nonmark, $q(S)$ from $D_S$ and $\{t(S)\}$
from $H_S$. At fixed sizes use the finite splits of §6.1. The ordered pair of
the original output with this choice retains every required leaf. For remaining
explicit entries, remove duplicates by Lemma 6 and find a member from an
explicit entry, a successful row input or the empty subset of a power argument.
The finite tests tell us which searches will succeed. This constructs the choice
graph without an external choice principle.

### 7.4 Transfer

For any finite list of names the
[earlier translation](../unworkable/leaving_out_a_collection.md#8-can-we-still-transfer-finite-tests)
still gives cutoffs and a map $J$ on ordinary lists recovering the specified
names from their readings and preserving and reflecting equality and membership
everywhere.

Indeed, close the list under arguments and explicit entries and include $W$. As
in the
[earlier choice of bounds](../unworkable/leaving_out_a_collection.md#81-why-the-reservations-agree),
take $n$ beyond every entry of any nonempty $S$ for which a specified name
equals $N_S$ or $H_S$. Take $r$ beyond the omissions of all specified cofinite
subsets of $W$. Lemmas 5 and 6 give the same finite searches for these
parameters. Reserve the readings of specified large names for those names. Also
reserve $d_R,u_S,v_S$ for $D_R,N_S,H_S$ over the same two parameter ranges as in
§6.2. Agreement on inclusion between reservations follows as before from the
uniform tests of Lemma 6 and the literal readings of the special leaves. Use
plain translation of the children elsewhere. This gives recovery and injectivity
since the reserved values are infinite and the others finite.

The earlier proof that the marks in the image are exactly those earlier than
$m$, and that sublists of $m$ correspond to subsets of $W$ in the image, depends
only on those reservations. All unreserved sublists are unchanged. A template
preimage therefore recovers the same finite input as before. A required $D_R$
forces $R\subseteq r$, and a required $N_S$ or $H_S$ forces $S\subseteq n$. A
finite group leaf requires an unreserved sublist. All these inputs are
unchanged, so all their tests give the same answers and the selected values and
first omissions are unchanged earlier marks. This proves the row assertion in
both directions. The induction on ordinary lists for inclusion and membership in
specified names is now unchanged. This completes Theorem 2. $\square$

## 8. A consequence and a limit

The
[earlier failure](../unworkable/leaving_out_a_collection.md#9-what-if-the-condition-looks-inside-the-group)
asked for all finite groups in which no consecutive pair ends at the greatest
selected mark. This is exactly $\neg E(S)$. Section 7 gives that family. Sending
a group satisfying this condition to itself and every other group to $e$ has
that very image, since $e$ itself qualifies. This supplies the missing instance
of Replacement as well.

Now take a different question.

> Start with the first mark. Keep every other mark, stopping at any selected
> mark. Can we collect all such finite groups?

Include the empty group. For a nonempty group require that it contain $e$.
Whenever $i<j$ are selected with no selected member strictly between, require
exactly one mark of $W$ strictly between them. These are bounded tests. Quantify
over the proposed group to check which marks are selected and over $j$ to check
which marks precede $j$.

Each individual group has a writing. But if the family existed, its union would
contain exactly

$$
e,\quad s(s(e)),\quad s(s(s(s(e)))),\quad\ldots
$$

Indeed each of these marks ends a qualifying group, and induction along any
qualifying group shows that it contains only such marks. This union and its
complement in $W$ both have members past every bound. That contradicts the
finite or cofinite description in §7.1.

This obstruction applies to **any** interpretation with these marks, all their
finite groups, Union and only finite or cofinite subsets of $W$. Enlarging the
tests on groups alone cannot settle it while retaining that description of $W$.
In our interpretation $\operatorname{Fin}(W)$ itself is a set. Separation on it
would give the missing family. So would Replacement on it by sending qualifying
groups to themselves and all others to the empty group.

The comparison proof required only one fixed subject and the original laws of
the space paper. The set interpretation used finite writings, structural
induction and ordinary logic with classical cases. We made no use of a numerical
form of Equal Contribution or of a prior set universe. Full Separation and
Replacement remain open for the project.
