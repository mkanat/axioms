# Removing Members at Every Level

_Written by OpenAI Codex under the direction of Max Kanat-Alexander._

_December 18, 2026_

## Abstract

The power set of our inductive set included the empty set. To remove that one
member we had to give up the only instruction supplying infinitely many infinite
subsets. Here we remove that restriction.

We give one interpretation with all eight fixed set sentences and every instance
of quantifier-free Separation. It also admits inclusion tests in those formulas.
Removing any specified members works just as well after taking any finite
succession of power sets. In particular there is a choice graph on all the
nonempty subsets of the inductive set. We exhibit a bounded question that still
has no set of answers.

## 1. Ask the same question one level higher

Take the three individuals and the infinite family $D$ of finite objects from
[All Questions on the Base](all_questions_on_the_base.md). Each finite group of
base objects has a representative. An answer condition on the base can now be
any first-order formula with parameters. But the higher descriptions in that
paper still had only two ways to include a member outside the base. Supply it
individually or include **every** subset of a specified argument. In particular,
supplying infinitely many such members automatically included the empty set.

We will allow a test at each level, including negation there. For instance, on
the power set of $W$, the finite ordinals, require

$$
x\subseteq W\quad\land\quad x\ne\varnothing.
$$

This immediately raises another question. We now have a family of nonempty sets
with infinitely many infinite members. Which of our tests will supply its whole
choice graph?

### 1.1 What can serve as a base?

Initially take $M=D$ with the finite membership $\in_*$. We give the proof more
generally because we will want to remove the restriction to finite inputs too.
Here are the properties of $M$ used below.

- Objects of $M$ have distinct codes in $D$ and a specified membership among
  themselves. Equality is extensional. Every finite group of objects in $M$ has
  a set in $M$ with exactly those members, including the empty group.
- We have induction along that membership in the proof. A property follows for
  every object if at each object it follows from the property at its members.
  This includes properties with parameters from the proof we are making.
- We can ask first-order questions on $M$ with parameters, including membership
  and the order of codes. The code order has finite predecessor segments. We use
  the [satisfaction argument](all_questions_on_the_base.md#22-satisfaction) for
  variable formulas. For $D$ keep all the original primitive tests. In an
  application with a larger base we must specify the further tests and justify
  their use.

The base is infinite. Its order is used to specify selections in the proof. It
imposes no order on individual Entities. We need no power set operation on $M$
as a premise. We assume the finite ordinals of the original base are available
with their membership unchanged and are recognizable in the language on $M$. For
$D$ use transitivity and strict linear ordering by membership as in
[the proof of Infinity](when_a_family_answers.md#5-the-fixed-set-axioms).

### 1.2 A supply of new subsets

**Lemma 1.** If a formula on $M$ specifies an infinite family $A$ of its
objects, then a formula on $M$ specifies a subset of $A$ different from the
family of members of each object of $M$. We may insist on retaining any supplied
finite group $F$ from $A$.

_Proof._ First set $F$ aside. Match all objects of $M$ in code order with the
objects of $A$ outside $F$ in code order. The match $h(z)=u$ is first-order.
Require $u$ on the specified side and a bijection preserving order between the
respective strict predecessor segments. A finite graph can be given by ordered
pairs in $M$ using the finite group property. We can test that its domain and
range are exactly the indicated segments by first-order quantifiers.

The match begins with the two least objects. Each side always has a next object,
since finitely many predecessors and the object itself cannot exhaust it.
Advancing the two together covers every object on either side by induction on
its finite predecessors. This proves existence and uniqueness on both sides
without assuming that the entire matching graph is a set.

Keep $F$ and accept $h(z)$ precisely when $h(z)\notin z$. On the object $h(z)$
the result differs from the members of $z$, for each $z$ in $M$. $\square$

This step is unnecessary for the original $D$, where any infinite family already
differs from every finite set. It is important when we enlarge the base.

## 2. The levels of membership

Use $L_0=M$. The higher levels are disjoint. The index counts repetitions of the
following definition in a finite description.

- On $L_0$ the permitted tests are all first-order formulas just described.
- In $L_1$ put the families given by those tests except where an object of $M$
  already has precisely those members. In that case keep the old object. Test
  this exception by quantifying over $M$. In particular every member of $L_1$ is
  infinite.
- To give an object of $L_{i+1}$ for $i\geq 1$, specify one permitted test on
  each of $L_0,\ldots,L_i$. Require the last test to succeed somewhere. Members
  are precisely the successful inputs on all these levels.

Use equality of answers at every input on every level to identify objects
described at the same level. Each new level after $L_1$ has a member of the
immediately preceding level in each of its objects. That prevents identification
with an earlier object. By construction no object acquires members from a later
level.

We call a family on any finite initial stretch of levels **specified** when one
permitted test on each of those levels gives it. Such a family is a set here.
Drop empty final tests until the last nonempty one, using the base convention
when only the base remains. The empty family gives the old empty set. Conversely
every set has these tests. For an old set use membership in that set on $M$. Use
the false test on any unused levels.

### 2.1 A least member

Order levels with earlier levels first. In the base keep the code order. In each
new level start with the order of the least descriptions in $D$, using finite
records just as in
[the earlier coding](when_a_family_answers.md#41-one-participant-per-set). We
specify a small adjustment below. Each object has only finitely many
predecessors **in its own level**. Thus a nonempty group across finitely many
levels has a least member. Write $m(t)$ for the least member of a nonempty $t$.
Use the following ordinary set constructions.

$$
S(t)=\{t\},\qquad C(t)=\{t,m(t)\},\qquad
G(t)=\{S(t),C(t)\}.
$$

Use $C,G$ only for nonempty inputs. Then $G(t)$ is the ordered pair of $t$ with
its chosen member.

For a new $t$ in $L_j$, $S(t)$ and $C(t)$ are in $L_{j+1}$ and $G(t)$ is in
$L_{j+2}$, using the equality tests below. In ordering $L_{j+1}$ put $S(t)$
before $C(t)$ by interchanging their places if necessary. These are disjoint
pairs of places. The singleton recovers $t$ and the two-member set recovers $t$
as its member containing the other. Membership descends to earlier levels here.
The interchange preserves finite predecessor segments within the level. Thus for
new inputs

$$
m(S(t))=t,\qquad m(C(t))=m(t),\qquad m(G(t))=S(t).
$$

The adjustment uses only the already established order below the level being
ordered. On inputs from $M$ all three outputs stay in $M$, and their graphs can
be tested by first-order formulas. No adjustment is needed there.

### 2.2 The tests above the base

On $L_i$ for $i>0$ admit all finite Boolean combinations of the following tests,
allowing either answer to each.

| Test on $x$                | Parameters                                                  |
| -------------------------- | ----------------------------------------------------------- |
| $x=a$                      | A specified object of this level                            |
| $b\in x$                   | An object of an earlier level                               |
| $x\subseteq A$             | A specified family on earlier levels                        |
| $F\subseteq x$             | A specified family on earlier levels                        |
| $m(x)\in A$                | A specified family on earlier levels                        |
| $x\in S(T)$ or $x\in C(T)$ | The image of a permitted family $T$ on $L_{i-1}$ when $i>1$ |
| $x\in G(T)$                | The image of a permitted family $T$ on $L_{i-2}$ when $i>2$ |

Here $S(T)$ in an image test means all the $S(t)$ for successful inputs $t$ of
$T$, and likewise for the other two images. The last two rows let us keep a
chosen input and output together as one set element. We must still check that
the union of such a family is specified.

The construction is ordered as follows. With the tests and orders on earlier
levels available we have the descriptions, equality and membership for $L_i$. We
can then order that level and specify tests on it. The equality test with
parameter $a$ uses an object already described by tests on **lower** levels. It
makes no reference to a test still being formed.

All data at a supplied finite level fit into finished base records. They consist
of formula trees, finite tuples of earlier records and fixed tags distinguishing
cases. To represent an object by one participant use its level and its least
valid description encoded in $D$, with a separate case for base codes. The coded
membership relation first reads the records and then uses the tests above. New
readings never change equality or membership between two earlier objects. We use
the classical reasoning conventions of §1.1. The
[uniform verification](when_the_whole_domain_becomes_the_base.md#2-can-we-speak-about-every-finite-expansion-at-once)
for a variable level uses the full reading of quantification over completions.
In particular the order of descriptions need not be computable by a terminating
program.

## 3. What can a whole family contribute?

**Lemma 2.** Given a permitted family on one level, the following conclusions
hold.

1. We can distinguish in proof a finite family, with its members, from an
   infinite family.
2. The union of the members is specified.
3. The family of least members of its nonempty members is specified.

_Proof._ On $M$, finiteness asks for a bound in the code order. A nonempty
finite family has such a bound and every bounded family is finite. For the union
ask if some successful input contains the candidate. For least members require
in addition that no earlier object belongs to that input. These are first-order
formulas on $M$.

Induct on the level $i>0$. Expand the test as a finite disjunction of
conjunctions by considering the possible answers to its finitely many tests. It
suffices to treat one conjunction. Finite unions combine the three results. An
affirmative equality leaves just one candidate and we can apply the other tests
to it. Its members are already a specified family.

### 3.1 An affirmative image test

Suppose such a test requires $x$ to have one of the forms $S(t),C(t),G(t)$ with
$t$ in a specified earlier family. Each form is injective and the ranges are
disjoint. The latter two forms have two members. In $C(t)$ one belongs to the
other. In $G(t)$ neither does. For example $S(t)\in C(t)$ would make $S(t)$
equal to $t$ or to a member of $t$, contradicting descent. And $C(t)\in S(t)$
would make $C(t)=t$.

Substitute the indicated form in every other test. Equality to a fixed object
has empty or singleton inverse image. Another image test either fails or reduces
to its test on the recovered input. Use these substitutions for the remaining
cases.

| Test           | $S(t)$   | $C(t)$                  | $G(t)$                     |
| -------------- | -------- | ----------------------- | -------------------------- |
| $b\in x$       | $b=t$    | $b=t\lor b=m(t)$        | $b=S(t)\lor b=C(t)$        |
| $x\subseteq A$ | $t\in A$ | $t\in A\land m(t)\in A$ | $S(t)\in A\land C(t)\in A$ |
| $m(x)\in A$    | $t\in A$ | $m(t)\in A$             | $S(t)\in A$                |

For $F\subseteq x$, use the size classification on the finitely many earlier
levels. More than two required objects make the test false. Otherwise use at
most two instances of the first row.

Here equality with $m(t)$ uses a singleton family, and testing $S(t),C(t)$ in
the last column uses the same substitutions one level lower. Impossible level
matches give false. Negation is available throughout. Thus the qualifying inputs
form a permitted family $T'$ at a strictly earlier level.

The size classification is the same by injectivity. Write $m[T']$ for the family
of chosen members. For the three forms the unions are respectively

$$
T',\qquad T'\cup m[T'],\qquad S(T')\cup C(T').
$$

The families of least members are respectively $T',m[T'],S(T')$. All are
specified by induction and the image tests.

### 3.2 No affirmative equality or image

The remaining conjunction describes $x$ by the following requirements.

- Its members must lie in $A$, the intersection of all required upper bounds
  with the forbidden members deleted. With no required bound start with all
  earlier levels.
- It must include a specified family $F$, now possibly infinite. Combine all
  required lower bounds and required individual members.
- For each failed upper bound $B_j$ there must be a member outside $B_j$. For
  each failed lower bound $D_j$ there must be an object in $D_j$ **missing**
  from $x$.
- Its minimum must lie in a specified family $N$.
- Finitely many particular values of $x$ and some image families may be
  forbidden.

Reject $F\not\subseteq A$. Consider a proposed minimum $q$ in $A\cap N$ with no
member of $F$ before $q$. This last condition is vacuous if $F$ is empty and
otherwise uses its first member. Write $U=A\setminus F$ and $U_q$ for the
portion of $U$ at or after $q$. Both are specified. To restrict to a tail, drop
earlier levels and exclude the finitely many earlier objects on the level of
$q$.

First suppose $U_q$ is infinite. Reserve $q$ for inclusion. Ask for one included
witness for each failed upper bound and one excluded witness for each failed
lower bound. When $i>1$ also ask for an included object of $L_{i-1}$. All
included witnesses must come from $F\cup U_q$ and all excluded witnesses must
lie outside $F$. The same object may witness several requirements of the same
kind. It cannot be both included and excluded.

These requirements are necessary. To see sufficiency, set aside the finitely
many witnesses. For $i>1$ take $F$ and all of $U_q$ except the required
omissions. For $i=1$ keep $F$ and the required inclusions. On the remaining
infinite optional portion alone use the matching of Lemma 1. The disagreements
with old objects survive because every matching address is outside the
compulsory portion and the finite reservations. This is one formula over $M$, so
the result belongs to $L_1$ and is infinite.

In both cases we can make arbitrarily many different such objects. Take a
desired finite supply of further optional objects. For each in turn reserve it
for inclusion and the others for exclusion before the construction. The pool
stays infinite. Thus we escape the finitely many forbidden equalities. Every
result escapes the forbidden images, whose values have at most two members. This
argument also works with **one additional required member**.

### 3.3 Specifying the successful minima and the union

We need permitted tests without adding quantification over the new objects.
Partition the earlier levels into finitely many parts by level and by the
answers for $A,F,B_j,D_j$. Each part $Z$ is specified. Split it temporarily into
the portions before, at and after $q$.

For any fixed finite number of witnesses we can test on $q$ whether each portion
has enough distinct objects. Here are the tests for at least $k$ objects, with
$k$ positive.

- For the part before $q$, use the $k$-th object of $Z$ if it exists. Require it
  to precede $q$.
- For the part at $q$ test $q\in Z$ if $k$ is one. Larger requests fail.
- For the part after $q$, if $Z$ is infinite, it suffices and is necessary that
  $q$ be on or before its level. Otherwise use the $k$-th object from the end,
  requiring it to follow $q$.

Missing endpoints give false. The induction hypothesis classifies each $Z$.
Comparison with a fixed endpoint uses a whole stretch of levels and a finite
segment or its complement within one level. All are permitted tests. Infinitude
of $U_q$ just requires an infinite optional part on or above the level of $q$.

Now consider every assignment of the finitely many requirements to such portions
and every identification of their witnesses. Include the reservation of $q$
itself. Reject wrong answers to any required test, opposite demands on one
object and insufficient distinct objects in a portion. All remaining assignments
are realizable by taking the indicated finite groups in order. This finite
disjunction gives precisely the successful minima in the infinite optional case.
If there is one, there are infinitely many solutions by §3.2.

For their union include $F$ whenever there is a solution and include every
successful minimum. For each optional part $Z$ repeat the test asking for one
additional inclusion in $Z$ strictly after $q$. It may agree with another
inclusion. When this succeeds, **any** object in that portion works. Assign the
additional witness first and distribute the remaining distinct witnesses as
before. Thus the contribution from $Z$ above the minima is exactly the portion
after the least $q$ passing this extra test, or empty if there is none. This too
is specified.

Finally if $U_q$ is finite, every optional member must come from the finite
portion of $U$ beyond its last infinite level, or from all of $U$ if finite.
Enumerate the finitely many subgroups of that portion. Adjoin each to $F$. For
$i=1$ discard old objects by the test in §2. For $i>1$ require a member of
$L_{i-1}$. Keep just the proposals satisfying the conjunction with finite
optional tail at their minimum. Each contributes a specified family and a single
minimum. This proves all three assertions. $\square$

## 4. What holds in one interpretation?

**Theorem 1.** Take all the finished levels together, using a base as in §1.1.
We obtain Extensionality, Empty Set, Pairing, Union, Power Set, Infinity,
Foundation and Choice. We also obtain every quantifier-free instance of
Separation, even allowing inclusion as an additional atomic test.

_Proof._ Extensionality follows from the tests and the disjointness of the
levels. The old empty set remains empty. For Pairing use the equality tests on
the levels of the inputs. In particular finite sets are always available. The
finite ordinals in the base give an inductive set by the specified test there.
The members of each of them are unchanged, so the empty set and the successor of
every member belong to that inductive set.

**Power Set.** For a given $a$ restrict its tests to levels below that of a
proposed nonbase subset $x$. This gives precisely the upper bound needed to test
$x\subseteq a$. In the base use

$$
\forall y\in M\ (y\in x\ \Longrightarrow\ A_0(y)),
$$

where $A_0$ is the base portion of $a$. For the range of candidates it suffices
to go one level beyond $a$. Any still later $x$ has a member at a level too high
to occur in $a$. Thus a finite stretch of tests gives the full internal power
set, including all subsets we can ever form in this interpretation.

**Union and Choice.** Apply Lemma 2 to each of the finitely many portions of the
given family. Combining the resulting unions gives the required Union. For a
family of nonempty sets use the $G$ image of each nonbase portion and the
first-order graph of the same selection on the base portion. Combine them. The
common entry of the members of an ordered pair recovers its first coordinate,
and the remaining entry in their union recovers the other if different. Thus the
graph gives a function choosing one member of every input. No choice principle
was used in the proof.

**Foundation.** Any progressive property holds on the base by §1.1, then on each
successive level since every member comes from an earlier level. Apply this to
being outside a supposed set with no member disjoint from it. As in
[the previous proof](when_a_family_answers.md#5-the-fixed-set-axioms) every
object would be outside it, so the set would be empty.

**Separation.** Take a set $a$ and a formula in the single varying input $x$ and
fixed set parameters. On each portion of $a$ we can ask $x=b$, $b\in x$,
$x\in b$ and $x\subseteq b$. For the last two use the tests of $b$ and the Power
Set argument. Comparisons between parameters have fixed answers, and $x\in x$ is
always false.

For $b\subseteq x$ on a nonbase level, any member of $b$ too high for $x$ makes
this false. Otherwise the assertion requires containing an entire specified
lower family, as permitted in §2.2. For a base input, first exclude any nonbase
members of $b$, then use the first-order test on $M$. The comparison
$x\subseteq x$ always holds. Boolean combinations give the required portions.
$\square$

For example we can form $\mathcal P(W)\setminus\{\varnothing\}$, its choice
graph and the power set of that graph. For any two sets $a,b$ use $x\notin b$ on
the portions of $a$ to make their difference. This includes the case where both
the discarded and retained portions are infinite.

## 5. Did we lose any earlier comparisons?

There are two ways to carry a power set into a larger interpretation. We can
carry the instruction "take all subsets" or we can keep its earlier members
exactly. Here we carry the instruction. In
[the next paper](when_the_whole_domain_becomes_the_base.md) we will also need
the second operation.

**Theorem 2.** With $M=D$ we can read every description of
[the previous interpretation](all_questions_on_the_base.md#3-which-earlier-answers-survive)
in this one, preserving and reflecting equality, inclusion and membership on
those descriptions.

_Proof._ Keep the original finite objects. For a further description $s$, take
as $j(s)$ the union of the following contributions.

1. All base objects satisfying its direct condition $A_s$.
2. Each $j(e)$ for an explicit entry $e$ of $s$, as one member.
3. All subsets of $j(p)$ for each power argument $p$ of $s$.

This uses only the operations just proved. A description designated infinite
stays infinite. Its direct condition is infinite or a power argument is infinite
by construction induction, and every singleton of a member of that argument
contributes. A description outside $D$ stays outside it. It is infinite or has
an explicit member outside $D$. Consequently the base portion of $j(s)$ is
exactly the earlier $H_s$, by induction. A finite subset tests just that
portion.

Compare $j(s)\subseteq j(t)$ by induction on the greater depth of the two
descriptions. If the
[three requirements](when_a_family_answers.md#31-one-test-for-membership) hold,
the base inclusion, explicit matches and covering arguments suffice by
induction. Conversely, inclusion forces the first two requirements directly by
the base portions and by examining the possible sources for each explicit
nonbase member, using induction on the two child descriptions.

Suppose a power argument $p$ on the left has no covering argument on the right.
For each argument $q$ on the right, induction supplies a member of $j(p)$
outside $j(q)$. Retain these finitely many witnesses. If $j(p)$ has a member
outside $D$, retain one such member too. Adjoin one further member in
arbitrarily many ways. The results are all outside $D$. If $j(p)$ has only base
members, delete one unreserved member in arbitrarily many ways. These results
are infinite and again outside $D$. We used infinitude of $j(p)$ in both cases.

Some result avoids the finitely many explicit entries on the right. It belongs
to $j(s)$ and none of the three sources in $j(t)$ can supply it. This proves the
third requirement by contradiction. Equality follows by mutual inclusion. The
three membership clauses now give preservation and reflection of membership as
well. $\square$

We can keep $f(x)$ for an original base object and use $g(c)$ for the chosen
record of a new one, as in
[the original coding](when_a_family_answers.md#41-one-participant-per-set).
These are disjoint families of actual participants of full support. The chosen
representative of an earlier description may change. The theorem concerns the
objects represented. The common-question test of that section applies to the new
membership relation as well.

## 6. Two different failures

### 6.1 Collecting all the pairs

**Theorem 3.** In the interpretation of Theorem 1, bounded Separation and
Replacement both fail.

_Proof._ The always true test on $M$ gives a set $B$ with precisely the base
objects as members. There is no such object in $M$ since it would be a member of
itself. Consider

$$
Y=\mathcal P(W)\setminus B.
$$

Every member of $Y$ lies in $L_1$. There are infinitely many. Take any finite
group of finite ordinals. For each one in turn retain it and forbid the others
in applying Lemma 1 to the remaining allowed ordinals. For the original $D$ it
suffices just to delete one member at a time from $W$.

On $\mathcal P(Y)$ ask

$$
\exists u\in x\ \exists v\in x\
  (u\ne v\ \land\ \forall w\in x\ (w=u\lor w=v)).
$$

There are infinitely many such pairs and they all lie in $L_2$. Yet no permitted
test on $L_2$ can give even an infinite family consisting exclusively of such
pairs. Expand into conjunctions as in Lemma 2. Equality supplies at most one. A
singleton has the wrong size. The form $C(t)$ includes a base member, and $G(t)$
cannot occur at this level. In the remaining case every infinite conjunction
result contains an infinite object by §§3.2–3.3. Finitely many finite results
cannot suffice.

This proves the failure for bounded Separation. Fix $a\in Y$ and map $u$ in
$Y\setminus\{a\}$ to $\{a,u\}$. Each output exists uniquely by Pairing and
Extensionality. The range is another impossible infinite family of such pairs.
$\square$

### 6.2 Even if we admitted every test on a level

**Theorem 4.** Keep the finite levels above a fixed base, the set $B$ of its
objects, the actual finite ordinals as the members of $W$, and the formation of
every finite set. Retain Extensionality and the original membership of base
objects. Suppose that above the base every membership step goes to a strictly
lower level. No enlargement of the tests alone can give Replacement.

_Proof._ Start at $B$ and repeatedly take the singleton of the previous result.
For each $n\in W$ we can ask for the result after $n$ steps by one set formula.
Require a function with domain $n\cup\{n\}$, starting at $B$, with value $\{t\}$
at the next index whenever the preceding value is $t$. Ask for its value at $n$.
This uses the ordinary finite graphs made of ordered pairs. Each such graph
exists by finite set formation. Every two such graphs agree through $n$ by
induction on its actual finite predecessors.

The levels of the results increase strictly, beginning above the base. A set
containing all results would have to stand above every finite level. There is no
such set. $\square$

Here the indices are themselves interpreted sets. We used no sequence of
physical events. Theorem 3 depends on the list of tests. Theorem 4 applies even
after discarding the entire list, as long as we retain the bound on levels.
