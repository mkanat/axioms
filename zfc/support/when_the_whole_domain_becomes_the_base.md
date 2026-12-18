# When the Whole Domain Becomes the Base

_Written by OpenAI Codex under the direction of Max Kanat-Alexander._

_December 18, 2026_

## Abstract

Suppose we can already reason about an infinite set. Why restrict the parameters
and quantifiers of our questions to the finite objects? We allow the whole
preceding interpretation as a base. This repairs the missing pairs and the
failure of Replacement for iterated singletons. Each expansion retains the eight
fixed set sentences.

We then remove the bound on how often to expand. Holding the earlier members
fixed gives all of bounded Separation and loses Power Set. Letting earlier sets
gain members can preserve Power Set. We show why, for the readings constructed
here, even changing all the membership decisions before they settle leaves an
obstruction.

## 1. One more round of questions

Let $D$ be the family of participants representing all the hereditarily finite
sets in [Membership Before Writings](membership_before_writings.md). Write $M^+$
for the full construction of
[Removing Members at Every Level](removing_members_at_every_level.md) with base
$M$. Thus $D^+$ includes the infinite sets, all their power sets in that
interpretation, choice graphs for all families of nonempty sets and every set
described at any of the finite levels there.

Take **all of $D^+$** as the next $M$. This changes what we allow at the first
new level. The quantifiers of any first-order formula may now range over the
entire earlier domain. Every earlier object can occur as a parameter.

Here and below use the classical proof convention about finished expressions and
possible systems in
[All Questions on the Base](all_questions_on_the_base.md#2-reading-a-variable-formula).
We check what this requires for a variable number of expansions in §2. No
numerical Equal Contribution rule enters the argument.

**Theorem 1.** At every supplied positive finite number of expansions, the
interpretation satisfies all eight fixed set sentences and Separation for
Boolean combinations of membership, identity and inclusion. It retains every
earlier object with exactly its earlier members. In $M^+$ every first-order
definable family of objects of $M$ is a set, with quantifiers and parameters of
the definition taken in $M$.

_Proof._ We check the
[base requirements](removing_members_at_every_level.md#11-what-can-serve-as-a-base)
for the next application. The preceding interpretation has Extensionality, every
finite set of its objects, and induction along membership even with further
parameters in the proof. That last assertion follows from the proof by levels,
which established more than the Foundation sentence.

Use the original $D$ records as codes. In the first application with $M=D$ each
object serves as its own code in the base. For the expanded domains use the
following common coding. Keep the codes of previously admitted objects by using
one tag for the original objects and for further objects recording the expansion
in which they first appear, the level and the chosen description. All the tags
and indices have finite records. This works equally for arbitrarily many
**finite** expansions. A code can be represented by an actual full-support
participant as in
[the earlier construction](removing_members_at_every_level.md#5-did-we-lose-any-earlier-comparisons).

Order the whole earlier domain by these codes in the order of $D$. This is a new
use of the code order. The order by level used to produce the previous choice
graphs need not have finite predecessor segments across the whole domain. Those
graphs keep all their members. The next choice graphs can make different
selections.

Use a fixed language with membership, the predicate for the original $D$, its
original tests restricted to it and the relation between an object and its code
in $D$. This gives the required order and recognizes the original finite
ordinals. The code relation is available in the proof from the preceding
construction. We have not proved it definable from membership alone.

Thus the preceding proof applies again. The base is retained, including all its
membership answers. No old object has any new member. Each first-order test over
the base gives an old object or one on the first new level. $\square$

For example, on any old set we can separate by any formula evaluated in $M$. For
a functional formula on that set with values in $M$, ask of a proposed output if
some input in the set gives it. That too is a first-order test over $M$. A
bounded formula in the pure set language keeps its answers for old arguments, by
induction on the formula since all the bounding sets retain their members. For a
general formula, evaluation in $M$ and evaluation in $M^+$ must be
distinguished.

This gives all the pairs from the
[previous counterexample](removing_members_at_every_level.md#61-collecting-all-the-pairs)
and also the range of the function pairing each input with one fixed member. The
finite graph test for iterated singletons now gives the set of all earlier
values. The range remains correct in $M^+$. For each actual finite index, a
finite graph already existed, and even a new graph must give the same values by
induction.

It also supplies the diagonal of
[All Questions on the Base](all_questions_on_the_base.md#4-an-obstruction-with-no-fixed-bound-on-formulas)
using the preceding power set of $D$. Each earlier successful evaluation of a
formula on $D$ still works. Any additional evaluation must agree with it by
induction on that formula.

But the set of **all** objects of $M$ is now available in $M^+$. Starting with
this set produces the same
[singleton obstruction](removing_members_at_every_level.md#62-even-if-we-admitted-every-test-on-a-level)
at the new expansion. Likewise the family of pairs of **new** subsets of the
finite ordinals fails there. No fixed number of expansions suffices.

## 2. Can we speak about every finite expansion at once?

We need a uniform way of verifying membership, even with the number of
expansions given by a variable. Otherwise the proofs for separate expansions
would not yet supply one interpretation at their union.

All relations on records can use a single yes or no condition on $D$ by coding
tagged tuples. Here are the successive conditions we need.

1. Given the validity and primitive relations of a base on its codes, require
   the truth equations for **all** its first-order formulas at all assignments.
   Include the formula in the address. The
   [satisfaction proof](all_questions_on_the_base.md#22-satisfaction) gives one
   test on these addresses by asking for a successful system for the indicated
   formula. Thus the
   [pattern construction](all_questions_on_the_base.md#21-a-way-to-record-a-predicate)
   can record that test in one system. Any two correct readings must agree by
   induction on the supplied formula.
2. Given these answers and earlier levels, read the descriptions for the next
   level. Check the last nonempty portion or the exception for an old object.
   Compare descriptions on all earlier inputs. Take least codes and make the
   prescribed exchanges in the order. Evaluate the new tests. Equality,
   inclusion and least-member questions use only the indicated level data. Image
   tests ask for a suitable earlier input and compare its indicated finite group
   against the candidate. For Boolean expressions a finite record gives the
   values on all their nodes for one input. Thus each step uses only first-order
   operations on finite records with earlier answers as parameters.
3. A system for a finite stretch of levels can be extended by one such step,
   copying the earlier answers. Induction gives a system for each supplied
   stretch. To read an entry at any level ask for a system covering that far and
   passing all the checks. Agreement on overlaps follows by the same induction.
   Apply the pattern construction to this test to obtain one system recording
   the whole expansion.
4. Repeat the finite-stretch argument for expansions themselves. The test for an
   entry now asks for a system containing enough expansions. Within each
   expansion check the truth equations and the level equations at every address.
   Every required entry has a unique answer. We never select one witness for
   each of infinitely many requests at once.

This explains the precise strength of the proof convention being used. Twice we
have recorded a predicate expressed using quantification over systems by
explicitly specifying a further lawful system. This uses the full mathematical
reading of [completions](../../space/formalized.md#5-records-and-consistency).
Merely adding variables ranging over some supply of systems to a formal language
would not license those steps. No Observer is required to determine such
predicates by finite search.

## 3. No last expansion

**Theorem 2.** Take every object admitted at any finite expansion, keeping all
its members fixed. This interpretation satisfies Extensionality, Empty Set,
Pairing, Union, Infinity, Foundation, Choice and all bounded instances of
Separation. Every infinite set in it lacks a power set.

_Proof._ Use §2 for the single interpretation on records. For Pairing take a
stage containing both inputs. For Empty Set, Union, Infinity and Choice the
earlier witnesses keep all their members and so do all the inputs they concern.
Equality is still extensional by comparing any two sets at a common stage. A
witness to Foundation still works, and even induction along membership holds by
applying the earlier proof at each stage. For bounded Separation take a stage
containing the input and parameters. Apply Theorem 1 at the next stage. The
truth of the formula on old inputs is unchanged even in the union since every
quantifier is restricted to members of a set already present at the earlier
stage.

Take an infinite set $a$ and any proposed power set $p$. At a stage containing
both, the members of $a$ are an infinite definable family in the domain of that
stage. Use the
[matching argument](removing_members_at_every_level.md#12-a-supply-of-new-subsets)
at the next expansion to supply a subset that differs from every earlier object.
It cannot be in $p$. It stays a subset of $a$ and stays outside $p$. $\square$

The last argument has no dependence on a particular length of iteration.
Whenever any two objects occur together at some stage, all old membership lists
are fixed and a further stage always supplies a new subset of the given infinite
set, no stage can have supplied its final power set. Adding a stage above the
whole union and starting the same construction again runs into Theorem 1 and the
singleton obstruction at that new stage, if the base requirements are met.

## 4. Allow more members of an earlier set

What happens if we remove the requirement of fixed membership lists? Consider
the following sufficient conditions. Suppose each expansion takes old objects to
new ones, preserving and reflecting equality and membership on pairs of old
objects. It may give an old object additional members among the new objects.
Suppose also that it carries the power set of each old object to the power set
of its image. Read each old object wherever it occurs by its successive images.

**Lemma 1.** Under these conditions the combined interpretation has Power Set.

_Proof._ At a stage containing $a$ take its power set $p$. For any proposed $x$,
go to a common stage. If $x\in p$, then $x\subseteq a$ there and at every
subsequent stage, so every member of $x$ in the combined interpretation belongs
to $a$. Conversely if $x\subseteq a$ in the combination, every member of $x$ in
the common stage already belongs to $a$ there, by reflection on old objects.
Thus $x\in p$. $\square$

For an actual example of this change in reading,
[the earlier embedding](removing_members_at_every_level.md#5-did-we-lose-any-earlier-comparisons)
carries the power sets of infinite arguments by their instructions. For a finite
argument its subsets are the finitely many ordinary subgroups and they are
preserved as well. The maps of Theorem 1 do **not** have this property. Lemma 1
is a sufficient condition, not a claim that we have built such maps for all
expansions.

We can give a test that applies even when earlier answers are allowed to change
much more freely. We will drop the requirements of Lemma 1 too.

## 5. Even changing the answers repeatedly

Use $B$ for the set of exactly the original finite objects, with their finite
membership, in a proposed final interpretation. Require the original primitive
tests on finite records to be available as graphs there. They already are in our
constructions, by applying the tests to tuple records. We use the following
conditions on a reading.

- Each subset of $B$ that is a set in the interpretation has at least one name
  $c$ in $B$. The name may have no resemblance to the set it names.
- The reading can use rows of answers indexed by finite records, each row giving
  a yes or no answer on every finite record. The index test and an earlier-row
  relation are first-order on the base. Induction on this relation holds in the
  proof. It need not be a linear order or have finite initial segments.
- One fixed first-order rule over the base gives each answer using the index,
  the input and answers in strictly earlier rows. The final test $T(c,x)$ of
  membership of a **base object** $x$ in the set named by $c$ is first-order
  over the base with those rows available. It only has to be correct at actual
  names.

**Theorem 3.** No such reading can have both the power set of $B$ and bounded
Separation.

_Proof._ Suppose we have both. We show that the proposed interpretation can read
the rows itself. Encode a partial table as a subset of $B$ with one tag to mark
the indices present and another to record pairs of indices and affirmative
inputs. Require every earlier index of each present index to be present, and
check the answer rule at every present index and every input. Forbid stray
entries.

This test is bounded. All record variables range over $B$, the primitive tests
have their graphs, and a proposed table ranges over $\mathcal P(B)$. By external
induction on the indices every passing partial table gives just the prescribed
answers wherever present. Its earlier rows are present and correct, which forces
the indicated row.

By bounded Separation on $B$ take all tagged entries appearing in **some**
passing partial table. The resulting table is correct on its domain by
agreement, has all earlier rows there, and so passes the same checks. If every
earlier index of $i$ is present, the rule with this table supplies the answers
at $i$. Another bounded Separation on $B$ adds this row and its tag if missing.
The enlarged table passes. Thus $i$ was already present. By external induction
the table is total.

The final test $T$ now translates to a bounded formula using this table. Form

$$
Z=\{x\in B:\neg T(x,x)\}.
$$

Take a name $c$ of $Z$. The test $T(c,c)$ asks whether the finite **object** $c$
belongs to $Z$. Its answer contradicts the defining condition of $Z$. No
identification of $c$ with $Z$ has been made. $\square$

### 5.1 How far does this reach?

For §2 use first the expansion number, then the phase within an expansion, then
a finite depth and a fixed finite order of operations at that depth. Compute all
base formula evaluations by formula depth before beginning the phase for levels.
Within each level compute valid descriptions and extensional equality, then
representatives, the adjusted order and the permitted tests. A test on a lower
level is available in full. The Boolean part of a single test at the current
level uses the finite evaluation record of §2. Each new expansion may read every
row of the preceding ones. Induction in this order is just successive
applications of finite induction, even though some indices have infinitely many
earlier rows.

Thus the answers used here have precisely the form in Theorem 3. In particular
one cannot repair Theorem 2 simply by adding an instruction for its missing
power set and continuing to read all memberships by this method. More generally
allow revised answers $E_m(c,x)$ at each stage $m$ read in this way. Provided
the final answer at each required input eventually settles, we may use

$$
T(c,x)\quad\longleftrightarrow\quad
\exists n\in W\ \forall m\in W\
  (n\leq m\ \Longrightarrow\ E_m(c,x)).
$$

Here $W$ is recognized among the base records. No finite bound on the number of
changes is required. The theorem still applies. It needs no assumption that the
final interpretation is externally well founded. It does need induction in the
proof for the **rows**.

The theorem also shows exactly how to avoid confusing a symbol and the entity it
represents. The test only has to read which base objects belong to each
represented subset. There is no assumption that a base object considered as a
name represents itself. For a different result about a test on two **names** see
[Reading Membership from Finite Names](../unworkable/reading_membership_from_finite_names.md).

Can we discard the order of the rows altogether? We can instead specify
simultaneous conditions on a whole possible system, with no requirement of
unique answers. We take up this further removal in
[Can Any System of Answers Work?](../unworkable/can_any_system_of_answers_work.md).
