# Can Any System of Answers Work?

_Written by OpenAI Codex under the direction of Max Kanat-Alexander._

_December 18, 2026_

## Abstract

We remove the requirement that membership answers be determined in an order. Ask
for any simultaneous solution of conditions on the answers. Allow infinitely
many auxiliary answers, different solutions, different representatives and even
different membership relations in different solutions.

We prove a limit on this proposal. If the conditions are first-order on the
finite objects with the proposed relations available, we cannot have a solution
and have **every** solution give an externally well-founded interpretation of
ZFC retaining the base of finite objects and its tests. The proof uses the
proposed set axioms only inside the hypothetical interpretation, to derive a
contradiction. It places no consistency assumption on ZFC.

## 1. The question about the whole

In
[the preceding construction](../support/when_the_whole_domain_becomes_the_base.md#5-even-changing-the-answers-repeatedly)
the answer in one row could use any earlier rows. Suppose we drop that
restriction completely. For example we could require that some answers agree
with the consequences of other answers, which may in turn depend on the first.
We could also require the laws of Similarity on every permissible question.
There need be no first answer and no procedure for finding one.

Here is the precise scope of this change. Use the original $D$ of
[finite objects](../support/membership_before_writings.md), with its finite set
membership, its order with finite predecessor segments and the
[primitive tests](../support/all_questions_on_the_base.md#1-the-first-restriction-to-remove)
on finite records. Call this the base. An input is a finite record, hence an
object of $D$. A proposed answer relation $R$ gives a yes or no answer on every
input. One relation can record many relations, by tags and tuples. For instance
three tags can record the three possible Similarity answers and the conditions
can require exactly one on each legal question.

Allow any fixed first-order condition $A(R)$ with quantifiers over the base,
using the proposed answers, base tests and finite parameters. Given a solution,
read the domain and membership of an interpretation from the proposed answers by
first-order formulas over the same base. The domain consists of codes in $D$. If
several codes stand for one set, allow a formula for equivalence and take the
least equivalent valid code. Require membership to respect equivalence. No order
on the Entities themselves is involved.

**Theorem 1.** The following two assertions cannot both hold.

1. At least one answer relation passes $A$.
2. Every passing relation gives an interpretation satisfying ZFC, admitting
   external induction along its membership and containing a set of exactly the
   original finite objects with their correct finite membership, and the graphs
   of the given base tests on them.

External induction means that a property follows for every object if it follows
at each object from its holding at all members. This includes the properties
used below with parameters from the proof. It is stronger than just requiring
the interpretation to answer yes to the Foundation sentence. The
[construction by levels](../support/removing_members_at_every_level.md#4-what-holds-in-one-interpretation)
has this stronger property. The original finite records and graphs are retained
there too.

We will prove the result by working inside one proposed successful
interpretation $M$. In the proof, **internal** means given by a set or a formula
of that interpretation. An external solution of $A$ need not be one of its sets.
That is the main difficulty.

Our reasoning about possible relations uses the full reading of
[the pattern argument](../support/all_questions_on_the_base.md#21-a-way-to-record-a-predicate).
In particular a specified predicate on the finite records can be read from a
possible system. If the proposal requires a system itself to be lawful, include
that condition in $A$ using its answers on descriptions and the space laws. Here
we use only conditions that can be written with quantifiers over the finite
records once the relations are supplied.

## 2. Getting a solution inside

Write $B$ for the set of base objects in $M$. All actual finite records are
there, with no extra records. Each record has exactly its intended members, all
in $B$. In particular $B$ is transitive. The hypotheses on membership and the
primitive graphs therefore make every first-order test over the base agree
inside and outside $M$ when all the relations used by that test are present.
This is induction on the formula.

**Lemma 1.** In any externally well-founded ZFC interpretation $M$ with the
indicated base and primitive graphs, if there is an external solution of $A$,
there is an internal solution. The two solutions may differ.

### 2.1 From solutions to a tree of finite records

Move the quantifiers of $A$ to the front, renaming bound variables and using
classical logic. For each existential quantifier give a table taking the
preceding universal inputs to a witness in $D$. In any solution these tables can
be specified by keeping the least witness making the remaining formula true,
using the earlier tables. If none works, default to the first object. Induction
through the quantifiers starting with a true formula shows that the default for
failure is never needed on the assigned inputs. This specifies the tables
directly. No choice principle is required.

Thus it suffices to supply the bits of $R$ and the entries of the witness tables
so that every tuple of universal inputs passes a quantifier-free check.
Conversely any such tables give a solution by using their entries for the
existential witnesses. All terms can be expressed relationally before moving
quantifiers, so each check reads only finitely many entries.

Use the order of $D$ for the addresses of all entries, with irrelevant records
fixed at a default. Use the same order to schedule all universal tuples by their
codes. Include a check for the empty tuple if there are no universal variables.
A node of the tree gives the entries for a finite initial segment of addresses.
Require all scheduled checks in that segment whose needed entries are already
supplied to pass. For example, if a required witness value is still missing,
postpone that check. Otherwise read all the required bits before checking the
Boolean expression. A passed check keeps its result on extension. Initial
segments of accepted nodes are accepted.

The tree is a set in $M$. Its nodes are finite records in $B$. Membership in the
tree is a first-order test of such records with the given graphs, so Separation
suffices. A child supplies the next entry. The external solution supplies nodes
along a branch reaching every address. Conversely a branch through all lengths
gives all answers and witnesses. Each tuple is eventually checked since the
finitely many entries needed for it have all been supplied at some stage. This
correspondence works internally too, where Separation on the base can recover
the bits from a branch.

### 2.2 What would rule out a branch?

We give the set argument needed twice below. It is conditional on the set axioms
**in $M$**.

**Lemma 2.** Inside $M$ let $E$ be a relation on a set $U$ such that every
nonempty subset has an element with no $E$-predecessor in the subset. There is a
function on $U$ satisfying

$$
h(x)=\{h(y):y\ E\ x\}.
$$

If $E$ is extensional, this is an isomorphism onto a transitive set with
ordinary membership.

_Proof._ Inside $M$, consider all partial functions given by sets whose domains
are closed under predecessors and which satisfy the equation on their domains.
Any two agree wherever both are defined. Otherwise separate the disagreement set
and take a point with no earlier disagreement. Its two values are equal by the
equation, a contradiction.

We need no set of all partial functions. Separate from $U$ the points at which
some such function exists. The value there is unique, so Replacement gives the
graph on those points. It is itself a partial function of the indicated kind by
agreement. If any points are missing take one with no missing predecessor.
Replacement on its predecessors gives the set of their values. Adjoining that
value at the missing point gives a further partial function, a contradiction.

If $E$ is extensional, separate the $x$ for which some $x'\ne x$ has the same
value. At a first such $x$ every predecessor has a value occurring at no other
point. Equality of the two sets of predecessor values then gives exactly the
same predecessors on both sides. Extensionality gives $x=x'$. Thus the function
is injective. The equation gives preservation and reflection of membership and
transitivity of the range. $\square$

### 2.3 Proof of Lemma 1

Suppose there is no internal branch. In $M$ take $U$ to be the tree, with a
child an $E$-predecessor of its parent. Every nonempty internal subset has a
point with no child in the subset. Otherwise start at its least coded node and
always take the least coded child still in the subset. The finite iterations are
unique. Collect their nodes by Separation using the existence of a finite record
of the indicated iterations. Include the ancestors of the starting node. This
gives an internal branch, a contradiction.

Apply Lemma 2 in $M$. Each child now has a value belonging to the value of its
parent. Take the **external** branch supplied in §2.1. Every node of it is an
actual finite record, hence has a value under this internal function. Each such
value has another such value as a member. External membership induction in $M$,
applied to being outside these values, excludes every value on the branch,
including the value at the root. This is impossible. Thus there is an internal
branch and an internal solution. $\square$

## 3. The solutions can even disagree

We first give a shorter consequence when they agree on just the answers needed
for a diagonal. Suppose each represented subset of $B$ in $M$ has some name $c$
in $B$. Suppose a first-order test with a passing relation tells us correctly
whether the base object $c$ belongs to the subset it names, for every such name
and every passing relation.

Under the hypotheses of Lemma 1, take an internal passing relation. Use
Separation in $M$ to collect the $c$ on which the answer is negative. At a name
of this subset the test contradicts itself. It need never tell us what the name
denotes, nor give the same answer on invalid names. Even this little agreement
on valid names is impossible.

For Theorem 1 we drop the agreement requirement altogether. One solution could
have no representatives in common with another. Instead of using the diagonal we
now use Lemma 2 a second time.

_Proof of Theorem 1._ Suppose both assertions hold. Take as $M$ the
interpretation from any one solution. By Lemma 1 it has a set giving a solution.
First-order agreement on the actual base makes this an external solution too.
Inside $M$ form its domain $U$ and relation $E$ by Separation using the given
first-order tests on finite records. Use least codes as in §1. These tests give
exactly the same domain and relation externally.

This relation satisfies the hypothesis of Lemma 2 inside $M$. Indeed any
internal nonempty subset without a first point would also give, externally, a
nonempty group each of whose members has a predecessor in that group. External
induction in the interpretation just read from the solution excludes this.
Extensionality holds there as well. Thus $M$ has a **transitive set** $K$ with
its inherited membership isomorphic to the interpretation from a solution. Every
member of a member of $K$ is itself in $K$.

Here is a precise property of points of $M$ to which we can apply induction.
Mark $K$ if it is the transitive range of such an isomorphism for some solution
in $M$, witnessed by that solution and an isomorphism in $M$. This is one
formula with the base and graph parameters. It makes no test of the truth of
ZFC. Every marked set really does give an interpretation as in the second
assertion, by agreement on the base and the hypothetical guarantee for **every**
passing solution.

Now repeat the argument **inside any marked $K$**. The external solution is
still available to the proof of Lemma 1. The finite objects of $K$ are the same
ones, by induction on their finite membership and transitivity. The set of them
and each specified graph on them are the same sets by Extensionality in $M$. The
argument gives a further transitive range $K'$ in $K$, together with its
solution and isomorphism. These still witness the mark in $M$. The tests of the
solution use the same base objects. The tests of the isomorphism, its range and
transitivity involve only the given sets and their members, unchanged in $M$.

Consequently every marked set has a marked member. External induction along
membership in $M$ applied to being unmarked excludes every mark. We already
obtained a marked set. This is the contradiction. $\square$

No infinite sequence of choices of solutions or of models has been used. The set
operations in §2 and §3 were consequences required of a proposed successful
interpretation. We did not use them to supply an interpretation from the space
axioms.

## 4. Which restrictions can we still remove?

### 4.1 Allow any order or no order of determination

The conditions of §1 can check the whole construction of
[the preceding paper](../support/when_the_whole_domain_becomes_the_base.md#2-can-we-speak-about-every-finite-expansion-at-once).
Put the answer at each tagged address in $R$. Require the truth equations at
every formula and assignment and the level equations at every record. One finite
list of clauses suffices because the variable formulas themselves have finite
syntax records. A proposed system can also carry answers for extra operations
whose specifications have this form. Theorem 1 drops the requirement that these
equations determine a unique solution.

Taking every possible system as a potential solution is different from taking
every possible system as a **name of a set**. The latter drops the finite naming
requirement. For the latter proposal, if we also keep all the earlier diagrams
representing the patterns themselves, there is a separate
[diagonal on names in one power set](../support/combining_power_set_and_separation.md#11-two-questions).
It requires the indicated naming and membership tests inside the interpretation.
Neither argument rules out arbitrary external naming with no such internal
tests.

### 4.2 Drop external induction and the requirement of an exact base

Here is what happens if we leave the representations entirely free, asking only
for ordinary ZFC with its own Foundation sentence. We can even state the
necessary and sufficient condition with no restriction on the complexity of
individual membership answers.

**Theorem 2.** Under the stated classical proof convention the following are
equivalent.

1. Some interpretation with sound equality satisfies all of ZFC.
2. The first-order test on finite records specified below has a passing answer
   relation.
3. Every finite proposed proof of a contradiction from ZFC fails the
   [proof check](checking_a_set_theory_proof.md).

_Proof._ Use the test in which the proposed relation gives a domain of finite
records, equality and membership there, and a truth answer for every set formula
at every assignment in that domain. Require a nonempty domain, sound equality
and the
[local truth equations](../support/all_questions_on_the_base.md#22-satisfaction).
Require a yes for every axiom recognized by the classical reader, including its
schema instances. The recognition tests use finite syntax and finite checking
records. The equations use only base quantifiers. Induction on any actual
formula proves the correctness of a passing truth assignment. Thus the second
assertion implies the first.

Soundness on a finished deduction gives the third assertion from the first. For
the converse use the construction on finite writings in
[One Interpretation on Finite Writings, §§2–4](one_interpretation_on_finite_writings.md#2-a-finite-request).
It proves directly that the third assertion supplies equality and membership
satisfying every axiom, using classical cases on finite refutations. Use the
finite tree records in $D$ for its writings. Apply the satisfaction argument to
its specified atomic relations. The predicate for all the resulting answers,
including formula and assignment in the address, gives a passing relation by the
pattern construction. $\square$

One can also drop the restriction that the acceptance test itself be first-order
on records. For example require that for **every** possible pattern on the
domain, if each member of the pattern has a predecessor in it, the pattern is
empty. A counterexample pattern given by a specified predicate can be recorded
by the pattern construction. This additional check enforces external induction
for those predicates. The tree proof of Lemma 1 no longer applies to such a
test. A branch would have to establish a condition about all further systems,
beyond checking each finished tuple with the proposed tables. Requiring that
check does not prove that a solution exists.

### 4.3 Where this leaves a derivation

Theorem 1 excludes a way of obtaining the previous kind of well-founded
representation by solving simultaneous equations. Theorem 2 tests the opposite
extreme. No prescribed form of membership, fixed levels, order of readings or
choice of individuals remains necessary in its first assertion. Even there,
**exhibiting a solution** entails ruling out every finite contradiction proof.
Adding all the required answers to the conditions only states the problem.

A further step needs an existence or soundness argument. We have not derived one
for the unrestricted problem. Neither the failure of the equations with the
guarantees in Theorem 1 nor the equivalence in Theorem 2 proves that any axiom
is missing from the space paper.
