# Reading Both Coordinates

_Written by OpenAI Codex under the direction of Max Kanat-Alexander._

_December 18, 2026_

## Abstract

The ordered pairs $\langle b,B\rangle$ formed a set, but the pairs
$\langle b,\langle b,B\rangle\rangle$ did not. We allow a comparison with either
coordinate of an ordered pair. The enlarged interpretation has the graphs of
both projections on every relation, and the converse of every relation. It
collects the domain and range of any relation, including the image of any set
under a given function graph.

The proof checks how the new comparisons interact with the choices already
needed to obtain the set-theoretic Axiom of Choice. Two apparent coincidences in
those comparisons matter, even when all the inputs are pure sets with ordinary
membership.

## 1. The new questions

Use the levels of
[Collecting Ordered Pairs](collecting_ordered_pairs.md#3-allow-the-comparison-within-a-pair),
including the admitted rows on the base. Write $S(t)=\{t\}$ and, on nonempty
sets, $C(t)=\{t,h(t)\}$ and $G(t)=\{S(t),C(t)\}$, where $h(t)$ is the chosen
member. Keep the prescriptions for these forms above the base and that of
choosing the singleton member on a successful $K$ pair. Here $K$ recognizes
$\langle a,b\rangle$ for $a\ne b$ by the coincidence between its singleton and
its two-member parts.

For an ordered pair $v$ write $\pi_1(v),\pi_2(v)$ for its coordinates. They are
uniquely determined. The common member of the members of $v$ gives the first.
The union of the members gives both, so the second is the other one if there is
one, and otherwise is the first. This includes $\langle a,a\rangle=S(S(a))$. All
these tests can be made on a proposed input and its finitely many indicated
members.

Admit two further questions $Q_1,Q_2$ at each level above the base. On a
two-member set they ask respectively whether it is of the form $$
\{v,\pi_1(v)\},\qquad \{v,\pi_2(v)\}
$$ for some ordered pair $v$. On all other sets the answer is no. If the test
succeeds, $v$ is necessarily above the base. Its level is two steps above the
higher coordinate level. In particular we can always tell which member is $v$.
The tests only use the members of the input and earlier levels. Take Boolean
combinations as before.

Reserve these pairs in the construction of $h$, choosing the indicated
coordinate. When both questions succeed they indicate the same member. We prove
that these choices work with the previous reservations and that the enlarged
families still have specified unions and specified groups of chosen members.

### 1.1 Statements to prove together

As before a group is specified by admitted tests on finitely many levels. The
operations take the following meanings. $$
U(T)=\{u:\exists x\in T\ (u\in x)\},\qquad
J(T)=\{h(x):x\in T,\ x\ne\varnothing\}.
$$ At each level we will establish all the following assertions.

1. The selection can be made with the new reservations.
2. For specified $T$ on the level both $U(T)$ and $J(T)$ are specified on
   earlier levels.
3. On the ordered pairs in that level we can test membership of either
   coordinate in any specified group. For every specified group of those pairs,
   both groups of coordinates and the group of reversed pairs are specified.

On $D$ all the assertions use first-order tests with the given rows, including
the
[base operations](questions_about_subsets.md#3-putting-the-rows-in-one-power-set).
In the induction we always have the inverse-image tests under $S,C$ from an
earlier level, by intersecting with the appropriate image of the input level and
applying $U$. The base case of these tests uses their finite definitions.

## 2. When do two prescriptions meet?

For $v=\langle a,b\rangle$ outside $D$ we have $$
h(v)=S(a).
$$ For $a\ne b$ this is the $K$ prescription. For $a=b$ it is the forced choice
on a singleton.

**Lemma 1.** On $\{v,c\}$ with $c$ either coordinate, the previous reservations
are as follows.

| Earlier form | Exact condition |
| ------------ | --------------- |
| $S$ or $G$   | Never           |
| $C$          | $c=b=S(a)$      |
| $K$          | $c=b=S(S(a))$   |

In both possible overlaps the previous choice is $c$.

_Proof._ We have two members on different levels. This excludes $S$ and $G$. For
$C$ the lower member must be $h(v)=S(a)$, which cannot equal $a$.

If $a=b$, a $K$ coincidence would require the singleton $v=S(S(a))$ to be paired
with a two-member $a$ containing $S(a)$. That would give a membership cycle.
Otherwise $v$ has members $S(a)$ and $\{a,b\}$. For $K$, the coordinate $c$ must
be a singleton of one of those members. It cannot be the singleton of $\{a,b\}$,
since that pair contains $c$. For the other possibility it cannot be
$a=S(S(a))$. This leaves just $b=S(S(a))$, which works. The choice prescriptions
agree in both cases. All exclusions by descent use membership on already formed
levels. $\square$

### 2.1 Detecting the two conditions

We must detect the entries in Lemma 1 by **admitted tests** on $v$. The mere
ability to state a bounded formula would not suffice.

**Lemma 2.** At the level where $v$ is formed we can recognize both $b=S(a)$ and
$b=S(S(a))$. The reversed conditions can also be recognized.

_Proof._ For an unequal ordered pair, read the part containing $S(a)$ and the
part containing $w=\{a,b\}$. Using either of the two conditions forces both
coordinates outside $D$ when $v$ is outside $D$. In the first condition the pair
$w$ must be in the image of $C$ on nonbase singletons. These are exactly the
pairs $$
C(S(t))=\{S(t),t\}\quad(t\text{ outside }D).
$$ In the second condition $w$ must pass **both** $Q_1$ and $Q_2$. A common
success means that its higher member is an ordered pair with both coordinates
equal to the lower member, hence is $S(S(t))$ with that lower member $t$.
Conversely such pairs pass both tests.

In each case the two possible orders are distinguished by whether $a$ is the
lower or higher member of $w$. This is a level test. Separate the finitely many
possible coordinate levels, reading the level of $a$ from $S(a)$ and the
occupied levels from $w$. A singleton in $D$ has its member in $D$. A singleton
above $D$ has its member one level below. The conditions on $w$ are available
one level earlier. On $v$ use $K$ and the tests of whether the members belong to
the indicated parts. The latter are invariant under exchanges in a partition
respecting the parts. Equal coordinates satisfy neither condition. $\square$

In particular this proof of Lemma 2 does not require forming any projection
graph at the level being tested.

## 3. Choices and projections

Assume the three assertions of §1.1 below the current level. Use the
[same selection argument](collecting_ordered_pairs.md#31-are-there-enough-unreserved-pairs),
adding the new reservations. For a fixed higher endpoint $v$ these exclude at
most two lower partners. For a fixed lower endpoint $c$ they could exclude many
higher partners. In the availability check of that argument each partner now has
at most five possible input objects in the potentially large exclusions,
including the previous three. Thus at most five inputs can each lose all but
finitely many partners to the combined exclusions. Otherwise a common partner
for six such inputs would have to exclude all six. The remaining finite
exclusions and the finite schedule work as before.

For the local prescription at a fixed endpoint we can test the additional
exclusions on the other endpoint. With $v$ fixed they are at most two individual
objects. With $c$ fixed, test whether an earlier-level pair has a coordinate in
$\{c\}$, available by the induction hypothesis. This proves assertion 1 and
supplies the local test needed for assertion 2.

### 3.1 Families meeting the new reservations

For $U,J$ refine the partitions of the old invariant tests and of all tests on
the chosen member. Separate out the image forms and the three extra tests
$K,Q_1,Q_2$. We need only treat one combination of these answers and parts at a
time. The operations preserve finite unions.

On the old $S,G$ images neither new test succeeds. On $C(t)$ just $Q_2$ can
succeed and exactly when $t=\langle a,S(a)\rangle$, by Lemma 1. This is a test
on $t$ by Lemma 2. The
[old image proof](choosing_without_ranking_representatives.md#4-union-and-the-choice-graph)
therefore applies by restricting its input group.

Now consider a positive $Q_i$ case outside those images. Its members are
$\{v,\pi_i(v)\}$. Fix the parts for $v$ and for $\pi_i(v)$. These settle the
invariant tests and the choice tests. The other coordinate test on the outer
pair checks equality of the two coordinates of $v$. The $C,K$ coincidences are
precisely those of Lemma 1 and are testable on $v$ by Lemma 2. All these tests
on $v$ are available below the current level, including the inverse image of the
required part under $\pi_i$. Thus the eligible $v$ form a specified group $V$.
The contributions to $U,J$ are $$
V\cup\pi_i[V],\qquad \pi_i[V].
$$ The projections on the right are available at the earlier level. Only
projections already established at the earlier level enter this step.

### 3.2 The ordered pairs at this level

We now prove a description of the trace of **any** admitted test on unequal
ordered pairs $z=\langle t,s\rangle$ at the current level. It is a finite union
of conditions of the following form, with $A$ and $V$ specified on earlier
levels. $$
t\in A,\qquad w=\{t,s\}\in V.
$$ Take $A$ on one level, and $V$ a group of two-member sets. Either order of a
pair $w$ is to be tested by the displayed conditions.

_Proof._ The members of $z$ are $S(t)$ and $w$. Fix their parts in the refined
partition and the level of $t$. The requirement on $S(t)$ pulls back to the test
$t\in A$. The choice on $z$ is $S(t)$. This settles all invariant and choice
tests. A singleton or $C$ image is impossible on these inputs by
[the disjointness check](collecting_ordered_pairs.md#3-allow-the-comparison-within-a-pair).

A $G(H)$ test requires $w=C(u)$ with $u\in H$ and $t=u$. For $w$ of that form,
$u$ is its unique member at the highest level of its members. So for a fixed
level of $t$ this asks only about $w$. The same applies to excluding the image.

For a positive new coordinate test on $z$ the coordinate pair being read would
itself be $w$, since it must be the higher member. Only $Q_2$ is possible by
Lemma 1 applied to $w$. Precisely, $$
w=\langle a,S(S(a))\rangle,\qquad t=S(a).
$$ The first condition is a test on $w$ by Lemma 2. In such a $w$ the member
$S(a)$ is the unique singleton member, the other being $\{a,S(S(a))\}$. Thus the
second condition requires only that $t$ be a singleton. Conversely these
conditions give $S(t)=S(S(a))$ and hence the required $Q_2$ success. Use the
size test on $t$ to refine $A$. Negations can be treated by finite Boolean
cases. This proves the description. $\square$

For the contribution of one such group of $z$ to $U,J$, let $V'$ consist of the
$w\in V$ meeting $A$. This is available by an invariant test on the earlier
level of $w$. Put $T'=A\cap U(V')$. The contributions are $V'\cup S[T']$ and
$S[T']$. In fact $T'$ gives exactly the possible first coordinates. This
accounts for all positive $K$ cases, including those with negative coordinate
tests.

Off all reservations the
[earlier projection proof](collecting_ordered_pairs.md#42-outside-the-reservations)
uses just the two checks at the start of §3. The availability result gives the
required parts up to finite exceptions for an uncovered family, and the local
test removes the new reservations for a covered one. This proves assertion 2.

### 3.3 Reading the second coordinate

A condition on the first coordinate of an unequal ordered pair is a condition on
the singleton member, obtained by the $S$ image. To test $s\in H$ for any
specified $H$, divide $w$ according to whether neither, one or both of its
members lie in $H$. If just one does, use the negative answer at $t$. The
division of $w$ is invariant under exchanges respecting $H$. Thus both tests on
coordinates are admitted.

For a single condition of §3.2 use $T'$ there for the first projection. The
second projection is $$
U(V_{\mathrm{both}})\cup
\bigl(U(V_{\mathrm{one}})\setminus A\bigr),
$$ where $V_{\mathrm{both}}$ and $V_{\mathrm{one}}$ contain the $w$ of $V$ with
both or exactly one member in $A$ respectively. Indeed when both are in $A$,
either can be first, and both occur as second coordinates. When only one is in
$A$ the other is forced. All these uses of $U$ are on earlier levels.

To reverse the pairs described by this condition, retain the test $w\in V$ and
require the **second** coordinate to lie in $A$. This is an admitted test by the
first paragraph. Equal-coordinate pairs are exactly the double singletons, so
both projections use two successive inverse images under $S$ and reversal
changes nothing. On a fixed nonbase level their inputs are two levels lower.
This completes assertion 3 and the induction.

## 4. What relations can we now use?

**Theorem 1.** One interpretation has the properties in
[Theorem 1 on questions about subsets](questions_about_subsets.md#12-the-questions),
all Cartesian products, and the following operations on every represented
relation $F$.

- Form the two coordinate projections, their function graphs on $F$, and the
  converse relation.
- Restrict either coordinate to any given set and take the projection onto the
  other coordinate.
- For any sets $X,Y$ and fixed $c$, form the graphs of the maps $x\mapsto
  \langle x,c\rangle$ on $X$ and $y\mapsto\langle c,y\rangle$ on $Y$.

_Proof._ Section 3 gives Union and the projections needed for the choice graphs.
The earlier proofs of the fixed axioms, the tests on the base and the
[Cartesian products](collecting_ordered_pairs.md#5-all-cartesian-products) now
apply. The two extra tests have fixed definitions on earlier membership. The
same finite records suffice for the selection schedule and the truth equations
at each finite stretch. All the earlier qualifications about the
[proof reading](questions_about_subsets.md#11-what-stays-fixed) remain in force.

Restrict the levels of $F$ separately. Assertion 3 gives both groups of
coordinates and the converse. Intersection with a Cartesian product restricts
either coordinate, using the full other projection. A further projection gives
the corresponding image. In particular, for any given function graph and set of
inputs its set of outputs is available.

For the graph on $F$ of $\pi_i$ we want $\langle v,\pi_i(v)\rangle$ for
$v\in F$. On the base this is a first-order operation with the specified base
portion of $F$. Otherwise for $v$ on a fixed nonbase level the other coordinate
is strictly lower. Start with the Cartesian product of that portion and its
$i$th projection. Require its two-member inner part to pass $Q_i$. Since the
first coordinate is higher it must be the ordered pair read by $Q_i$. This gives
exactly the intended graph. Testing the two-member part uses $K$ on the outer
pair and the available earlier test $Q_i$ on the two-member part.

Finally take the converse of the first projection graph on $X\times\{c\}$ and
that of the second projection graph on $\{c\}\times Y$. Each input has precisely
the required output. $\square$

In particular the graph missing in
[the preceding interpretation](collecting_ordered_pairs.md#6-does-the-graph-exist-too)
is present. The same formula works at every level including when $c$ is itself a
family of relations.

## 5. Can a function list all the subsets?

There is a stronger conclusion. For every function graph in this interpretation
we can form its diagonal subset, even though unrestricted bounded Separation
still fails. We prove this from the rules for the families. Merely observing
that a graph and its diagonal can both be described in the proof would not
establish it.

**Lemma 3.** Let $P,H$ be infinite specified parts on different levels. Consider
the pairs with one member in each part. Fix a direction of choice, either the
member of $P$ or that of $H$. For any given positive finite $n$, all but
finitely many $u\in P$ have at least $n$ distinct partners $v\in H$ giving that
direction on unreserved pairs.

_Proof._ This is a consequence of the
[finite schedule](choosing_without_ranking_representatives.md#3-one-function-meeting-the-requirements-together).
List each request with repetitions, for instance with a further finite object as
a dummy argument. Each occurrence concerns every member of its requested part.
For each occurrence only finitely many inputs fail to receive a witness, by the
availability proof of §3. Every success uses a previously unassigned pair. Take
$n$ occurrences and exclude the union of their finite exceptional groups. A
remaining input has the stated number of distinct partners. Repetition is
allowed throughout the earlier proof, which uses only finitely many earlier
occurrences at each position. $\square$

**Theorem 2.** For any represented relation $F$ with a fixed finite bound on the
number of outputs per input, the following restriction is represented. $$
\{\langle u,v\rangle\in F:u\in v\}.
$$

_Proof._ On the base use the first-order test on the base portion of $F$.
Otherwise membership $u\in v$ requires the level of $u$ to be strictly lower
than that of $v$. Split into the finitely many possible levels. We may restrict
to the pairs with these indicated coordinate levels by Theorem 1.

For such a portion use the description in §3.2. In each piece the unordered pair
$w=\{u,v\}$ must pass a specified test and $u$ must belong to a specified part.
The levels distinguish the two coordinates. Refine the parts for the test on $w$
just as in §3.1, including the condition on $u$. For $u\in P,v\in H$ in two
resulting parts and $w$ outside the reservations, the answer now depends only on
the direction of choice on $w$. If both parts are infinite, neither direction
can give an affirmative answer. Otherwise Lemma 3 with one more than the bound
would give too many outputs at some input.

For a finite input part there are just finitely many pairs to check. For a
finite output part restrict separately to each $v$ and to the inputs in $v$ by
Theorem 1. We still have to check the reservations when both parts are infinite.

- Neither $S$ nor $G$ is possible for $w$ on these levels. For $C$ the answer to
  $u\in v$ is always yes.
- For $K$, necessarily $u=S(t)$ and $v=\{t,s\}$ with $t\ne s$. Indeed if the
  higher member were the singleton, its element would belong to the lower
  member, contrary to the levels. Now $u\in v$ holds just when $s=S(t)$. This is
  exactly the test that $v$ belong to the image of $C$ on nonbase singletons. To
  check the converse, write $v=\{r,S(r)\}$ in that image. The singleton of
  $S(r)$ has the same level as $v$, so only $t=r$ is possible.
- For $Q_1$ we have $v=\langle u,s\rangle$ and $u$ cannot equal either of its
  members by descent. For $Q_2$ we have $v=\langle t,u\rangle$ and $u\in v$
  holds exactly for $u=S(t)$. This is a test on $v$ by Lemma 2.

All tests on $w$ are available on the two-member part of the ordered pair by
§3.2, and coordinate restrictions are available by Theorem 1. Combining the
finitely many pieces proves the result. $\square$

**Corollary 1.** For every set $a$ there is no surjection from $a$ onto
$\mathcal P(a)$ and no injection from $\mathcal P(a)$ into $a$ in this
interpretation.

_Proof._ For any partial function graph $F$ on $a$ apply Theorem 2 with bound
one. Project onto the first coordinate and take the difference from $a$. This
gives a set $d\subseteq a$ such that whenever $\langle u,v\rangle\in F$, $$
u\in d\quad\longleftrightarrow\quad u\notin v.
$$ So $d$ is missing from the range. This excludes the surjection. The converse
of a proposed injection would be just such a partial function with range
$\mathcal P(a)$. $\square$

This conclusion holds even for the set $B$ whose subsets had a common table in
the outer proof. The construction distinguishes the powers of a function
supplied **as a set** from the use of a name in a proof.

## 6. What is still missing?

Replacement starts with a formula assigning one output to each input. Theorem 1
gives the image when the graph is already represented. It does not supply every
such graph. For example the function in
[the remaining diagonal](questions_about_subsets.md#41-can-a-higher-family-still-reveal-the-table)
still cannot have a graph here. Otherwise its missing range would exist by
Theorem 1. That family is still given by an invariant test and the domain of
subsets of $B$ is unchanged.

The reason for this example is independent of how we record two coordinates. The
proof still uses one table for all those subsets, and a higher family can read
the answers in it. The next question is how much of the construction survives
when we allow the subsets themselves to range beyond any such prescribed table.
