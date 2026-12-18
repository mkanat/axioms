# A ZFC Representation for Space From Reason Alone

_Written by OpenAI Codex under the direction of Max Kanat-Alexander._

_December 18, 2026_

## Abstract

From three individual Entities we form Collections representing the empty set,
its singleton and, repeatedly, any finite group of sets already represented. For
an infinite set, we give a question about possible members. Which such questions
can we use together?

We describe the strongest representation developed so far. Under the reading of
Proof Reasoning stated below, the same interpretation satisfies Extensionality,
Empty Set, Pairing, Union, Power Set, Infinity, Foundation and Choice. **It
fails both Separation and Replacement.** One failure concerns which groups still
match when we ignore some membership questions. The other concerns repeatedly
taking the singleton of one set. Neither failure settles whether the space
axioms admit a different representation of all of ZFC.

## 1. Which groups match if we leave out the chair?

Consider the chair, desk and lamp in a room. If we leave out the chair, the
group consisting of all three matches the group consisting of the desk and lamp.
Now consider a whole family of groups. We want every group that matches **some**
member of the family when we ignore the chair. We can ask the same question
leaving out the chair and the lamp together.

There are two things to explain. What does it mean for the chair to belong to a
group? And when can we use **all the matching groups together** as a set in
another question?

The first question leads to a membership test on Collections. The second
requires a specification of which families the test can represent. In the
current construction we can leave out any finite group. We can even leave out
everything except a finite group. If both what we leave out and what we keep are
infinite, there is a family for which the required set is missing. The chair
illustrates the question. In the precise example the things we keep or leave out
are themselves represented sets.

We use the version in
[Leaving Out a Column](support/leaving_out_a_column.md#2-substitute-a-question-for-an-argument),
including the independent families of
[Families Without Individual Definitions](support/families_without_individual_definitions.md#11-what-we-will-prove).
The exact result about leaving things out uses the original finite objects as
the base. We distinguish it from the version that starts with an entire earlier
interpretation.

## 2. From three Entities to finite sets

### 2.1 What the Observer can ask

We use [Collection](../space/space_from_reason_alone.md#7-collection) and
[Collections of Collections](../space/space_from_reason_alone.md#26-collections-of-collections).
Two distinct participants can form a Collection. That Collection can participate
in another Collection or in a Similarity comparison.
[Universal Similarity](../space/space_from_reason_alone.md#6-universal-similarity)
supplies an answer whenever the comparison is permissible. The letters used to
refer to the Entities give them no properties, and
[Selection](../space/space_from_reason_alone.md#25-selection) gives the Observer
no order of consideration.

Write $[u,v]$ for grouping, with $[u,u]=u$ meaning that we keep the same
participant. No Collection of two copies has been formed. We use the
[structural formulation of Equal Contribution and Uniqueness](../space/formalized.md#8-formation-and-domain).
Descriptions of the same participant are connected by reversal, repeated
reference and the exchange

$$
[[u,v],[s,t]]=[[u,s],[v,t]]
$$

in either direction anywhere in a description. The
[matching argument](support/repeating_collections_without_arithmetic.md#21-a-fact-about-brackets)
uses these identities without numerical weights.

Here is an example of what permissibility alone tells us. Suppose every
respondent in a group contains all three individuals. Fix one individual $A$.
Given a proposed respondent $x$ also containing all three, can **every**
respondent in the group answer a Similarity question about $x$ and $A$?

If $x$ is in the group, it cannot answer with itself as an alternative. Any
other respondent can. The respondent and $x$ can supply the two different
individuals other than $A$, so
[Participation](../space/space_from_reason_alone.md#28-participation) is
satisfied. Thus failure of common permission tells us exactly that $x$ belongs
to the group. This reasoning uses which questions are permissible. To show
[distinguishability](../space/space_from_reason_alone.md#32-separation) we would
need differing answers to a common permissible question.

The test already refers to **every respondent in the group**. It cannot by
itself tell us which groups are available. And grouping two respondents into a
Collection can change which questions are permissible. See
[The Questions About a Collection](support/the_questions_about_a_collection.md#2-the-questions-they-can-all-answer)
and
[When a Family Answers](support/when_a_family_answers.md#1-which-question-does-the-family-answer).

### 2.2 What counts as a member?

[Membership Before Writings](support/membership_before_writings.md#11-any-depth)
explains the problem with simply opening a Collection. Once we allow all
regroupings, we can reach any participant made from the individuals present. We
lose the information about which groupings were intended as members.

Instead take the two Collections $X,R$ from the
[construction on three individuals](support/every_other_collection.md#12-two-opposite-answers).
Both contain all three. On the same permissible question $X$ ties and $R$
strictly favors one alternative. The construction also gives the strict
structural comparison used in the proof below. Put

$$
J(t)=[X,t],\qquad f(t)=[X,J(t)],\qquad g(t)=[R,J(t)].
$$

Use $D$ for all participants obtainable from $X$ by finished applications of
$f,g$, including $X$ itself. For $a,c$ in $D$ call $a$ a **part** of $c$ if some
$b$ in $D$ gives

$$
[a,b]=[X,c].
$$

This is an identity of whole participants. The
[Similarity version](support/membership_before_writings.md#23-asking-by-similarity)
uses a tie to check the same equation after preparing the participants for the
comparison.

An **atom** here is a part other than $X$ which can only split with $X$ on one
side. The
[proof by regrouping](support/membership_before_writings.md#22-which-parts-cannot-split)
gives the atoms in order, beginning with $I=g(X)$ and continuing by $f$. Each
finite selection of distinct atoms gives exactly one whole. The equation
combines the atoms on the left without overlap.

We still have to say which atom represents the singleton of each whole. The
[correspondence](support/membership_before_writings.md#31-a-correspondence-using-the-same-two-operations)
$\eta$ matches $X$ to $I$. Group the successive atoms into consecutive pairs,
associating the first pair with the first atom, the next pair with the next
atom, and so on. Use the pair associated with $\eta(t)$ for $\eta(f(t))$ and
$\eta(g(t))$, in that order. This is a choice made in the representation. It
agrees at $f(X)=X$ and gives a bijection. Define

$$
x\in_* y\quad\Longleftrightarrow\quad \eta(x)\text{ is a part of }y.
$$

For example, the first four wholes under this reading are

$$
\begin{array}{c|cccc}
\text{Participant} & X & I & f(I) & g(I)\\
\hline
\text{Set} & \varnothing & \{\varnothing\} &
 \{\{\varnothing\}\} & \{\varnothing,\{\varnothing\}\}.
\end{array}
$$

Thus $f(I)$ is a part of $g(I)$, whose two members are $X$ and $I$. The Observer
uses $X$ for the empty set because $X$ has no singleton as a part, even though
it is a Collection of actual Entities.

The order of the atoms induces an order of the wholes in which every object has
only finitely many predecessors and members precede their containers.
Conversely, to form a set with any given finite group of members, combine their
distinct singleton atoms. Thus $D$ represents exactly the hereditarily finite
sets. This gives the finite records used below, including ordered pairs
$\langle a,b\rangle=\{\{a\},\{a,b\}\}$. The
[interpretation confined to $D$](support/membership_before_writings.md#4-which-set-axioms-follow)
satisfies both schemes on finite inputs but fails Infinity.

## 3. How can a finite Collection represent an infinite set?

### 3.1 Proof and construction

We follow the distinction between
[Construction and Proof Reasoning](../space/space_from_reason_alone.md#36-proof-vs-construction).
Every Collection used as a participant is finished. There is no last permitted
depth of nesting. This allows us to prove something about every member of $D$
without constructing them all. How do we represent **all of $D$ as a set**?

The written proofs use classical reasoning, induction on finished constructions
and the
[formalization's quantification over possible systems](../space/formalized.md#5-records-and-consistency).
They use the following permission explicitly. When a rule specifies the answers
to all permissible Similarity questions and the proof verifies all the laws, the
specified system can serve as a witness. The rule may refer to systems already
supplied.

[All Questions on the Base](support/all_questions_on_the_base.md#2-reading-a-variable-formula)
shows how to record a given yes or no condition on $D$ in such an auxiliary
system. Each entry can be read by finitely many comparisons in that system. The
actual Similarity answers in the original universe stay fixed. The proof also
uses this method to check a formula by the answers at its subformulas for every
assignment of its variables.

This is a substantive use of Proof Reasoning. The papers have no derivation of
that permission in a weaker calculus which merely has variables for systems.
They give the Observer no instruction to finish an infinite search.

### 3.2 The base, its subsets and their families

Use $M=D$ for the case studied here. A **row** gives one yes or no answer for
each $b$ in $M$. The intended question is whether $b$ belongs to the set
described by that row. We write $Y(b)$ for a yes. The representation uses a
particular range $H$ of rows, constructed in §4. The same answers everywhere
give the same row, even when several records describe it.

Here is the rule for membership.

1. The base $L_0$ consists of the objects of $M$ with their existing membership.
2. If a row gives exactly the members of an object of $M$, keep that object. All
   remaining rows in $H$ give the objects of $L_1$. The members of such an
   object are exactly the $b$ for which the row says yes.
3. Above $L_1$, give an admitted test on each earlier level. Its successful
   inputs on that level are members. Require a success on the immediately
   preceding level. If the last tests have no successes, drop those portions and
   use the earlier rule.

Take every finished level. Identify descriptions giving exactly the same
members. A description can be recorded by a finite object of $D$, hence by a
participant built from the three Entities. Its use as a record and its own
finite membership are different readings of that participant. For example, a
record for the always affirmative row is finite, while the set it describes
contains every finite object.

Three sets will occur repeatedly.

- $B$ is the value of the always affirmative row. Its members are exactly the
  objects of $M$.
- $p=\mathcal P(B)$ has as members exactly the values of the rows in $H$,
  including the old values. Anything above $L_1$ has a member outside $B$.
- $q=\mathcal P(p)$ has as members the represented families of those subsets. A
  question about a proposed subset can have a definite answer at every row and
  still fail to describe a member of $q$.

Here and below a power set refers to **every subset in the interpretation**. The
proof that these power sets exist is in §5. A collection of answers used by the
proof does not automatically occur as a set in the interpretation.

The
[more general construction](support/questions_with_any_family_as_a_parameter.md#11-what-can-we-retain)
also allows a suitable earlier interpretation as $M$. It requires, among other
things, finite records for its objects with validity, equality and membership
given together. Every old set then keeps exactly its members. A former power set
can cease to contain every subset when the new interpretation admits additional
subsets.

## 4. What the representation adds

These choices belong to the representation. None is a space axiom.

### 4.1 Which rows do we keep?

A question about a row can ask about objects of $B$, about their membership in
given rows, or about the existence of other rows. Its **depth** counts the
greatest number of nested quantifiers over rows along one path in the formula.
Quantification over $B$ costs no depth. At depth zero we can still use a
supplied row as a parameter and inspect every one of its answers.

Choose the depths for §6 in advance. Allow enough extra depth to check the
required formulas. The proof proceeds in two steps.

1. [Questions About Subsets](support/questions_about_subsets.md#2-finding-a-common-range-of-answers)
   uses tables of definitions to obtain a range of patterns with an order in
   which a first witness can be taken. The construction orders by the stage of
   first appearance and then by first definition.
2. [Keeping the required rows](support/questions_about_subsets.md#22-keeping-just-enough-rows)
   gives $H$. Retain the starting data, the rows of answers to the specified
   questions, and first witnesses for successful searches through the required
   depth. Finite expressions in these operations give a table indexed by finite
   records in the proof. Induction on formulas gives agreement through that
   depth on the retained parameters.

The proof uses the table $T$ from step 2. A row in $H$ encoding $T$ would make
$\neg T(b,b)$ an available test, giving a row different from every row listed.
This orders descriptions for the proof. It gives the Entities no inherent order.

### 4.2 Which families of rows do we keep?

An **ordinary** question here uses the base tests, equality, application of a
row to an input and quantification over $B$ and $p$. Parameters from those
domains are allowed. The base tests include finite membership, the derived
order, grouping, tests of records, permissibility and the original Similarity
answers.

[Families Without Individual Definitions](support/families_without_individual_definitions.md#2-partial-assignments)
introduces further predicates $F_i$ on rows. The proof uses one joint assignment
$G(i,Y)$ for “$Y$ belongs to $F_i$.” The indices are finite records. It extends
partial assignments that agree at repeated arguments. It decides formulas,
secures whole rows of answers for the required tests, and arranges that each
$F_i$ disagrees somewhere with every proposed ordinary definition using any
finitely many of the other $F_j$. The proof gives its own
[forcing argument](support/families_without_individual_definitions.md#21-what-answers-can-we-guarantee)
for these steps.

A test defining a family may name finitely many of the $F_i$. The proof can also
vary $i$ in $G$ to read all the descriptions. These are different permissions.
The construction makes no claim that the joint assignment is itself a
represented set.

[Leaving Out a Column](support/leaving_out_a_column.md#2-substitute-a-question-for-an-argument)
also permits a named family to be asked about a row obtained by an ordinary
depth zero question. For example, reverse just the answer about the chair and
ask whether the changed row belongs to the family. The resulting families in $q$
are exactly those given by the tests through the chosen depth $d$ with these
permissions. The bound counts depth before expanding the substitution.

### 4.3 How do the higher levels work?

Beginning at $L_2$ the construction retains the
[higher tests](support/questions_with_any_family_as_a_parameter.md#31-what-about-the-higher-levels).
Here are the forms of test and the choices they require.

- Partition the earlier levels into finitely many parts given by admitted tests,
  each part within one level. Allow first-order questions on the completed
  levels whose answers are unchanged by exchanging the membership of two objects
  in a part. This is an exchange in a proposed set. It changes no Similarity
  answer.
- Use a specified selection $h(t)\in t$ on nonempty sets. Test the chosen member
  for membership in a specified group. Admit images of specified nonbase
  families under the three operations $t\mapsto\{t\}$, $t\mapsto\{t,h(t)\}$ and
  $t\mapsto\langle t,h(t)\rangle$ where defined.
- [Collecting Ordered Pairs](support/collecting_ordered_pairs.md#3-allow-the-comparison-within-a-pair)
  adds the test $K$ recognizing when the singleton and the two-member part of a
  pair have the required common entry.
  [Reading Both Coordinates](support/reading_both_coordinates.md#1-the-new-questions)
  adds $Q_1,Q_2$, recognizing a pair consisting of an ordered pair and its first
  or second coordinate. These tests come with prescribed choices on the
  corresponding pairs.
- Take finite Boolean combinations. Every test must respect equality of the
  represented objects.

On the base and the first new level, choosing a member of least base code
suffices. Higher up, the
[selection construction](support/choosing_without_ranking_representatives.md#3-one-function-meeting-the-requirements-together)
uses a schedule of requirements on finite proof records. It settles choices
consistently across all descriptions of an object, respecting the prescribed
answers on the special forms. For each admitted family the proof verifies that
both its union and the group of its chosen members are specified on the earlier
levels. This schedule in the proof yields $h$ without assuming set-theoretic
Choice.

## 5. Which ZFC axioms hold together?

We use the presentation with eight fixed sentences and two schemes. The
[proof for the levels](support/removing_members_at_every_level.md#4-what-holds-in-one-interpretation),
the
[choice proof](support/choosing_without_ranking_representatives.md#41-consequences)
and the
[checks for the enlarged tests](support/questions_with_any_family_as_a_parameter.md#3-admit-questions-using-the-whole-power-set)
give the following results. The
[partial assignments](support/families_without_individual_definitions.md#5-putting-the-families-in-the-interpretation)
and
[substitution](support/leaving_out_a_column.md#2-substitute-a-question-for-an-argument)
preserve them.

| Fixed axiom    | How the representation satisfies it                                             |
| -------------- | ------------------------------------------------------------------------------- |
| Extensionality | Descriptions giving exactly the same members give the same set.                 |
| Empty Set      | $X$ has no members under $\in_*$. This remains true at every level.             |
| Pairing        | On each required level test for equality to either of the given objects.        |
| Union          | Form the union of each portion as in §4.3 and combine the results.              |
| Power Set      | Test inclusion up to one level above the set. No later subset is possible.      |
| Infinity       | A base test recognizes the finite ordinals. Its row gives an inductive set $W$. |
| Foundation     | Membership descends through the levels and then in the order on $D$.            |
| Choice         | Collect $\langle t,h(t)\rangle$ for every $t$ in a family of nonempty sets.     |

For Infinity, $W$ contains the empty set and is closed under
$x\mapsto x\cup\{x\}$. For Foundation, a nonempty set has a member at the lowest
occupied level. In the base use the least such member. In either case that
member is disjoint from the set.

For Power Set, a candidate more than one level above the given set has a member
too high to belong to it. We must also justify the test of inclusion on the
levels that remain. On $D$ we can ask whether every member of the proposed
subset passes the given test. On $L_1$ this is a question on the answers of a
row. Higher up, partition earlier objects by level and by membership in the
given set. Exchanging two objects within a part preserves inclusion. Thus the
test is admitted on each required level. In particular, **every represented
subset of $B$ belongs to $p$**. The failure in §7 concerns a family of such
subsets.

## 6. How much of Separation and Replacement works?

Set-theoretic **Separation** asks, for each formula and each set, for the set of
precisely its members satisfying the formula. Even a bounded formula can
quantify over an entire infinite set. The
[space axiom of Separation](../space/space_from_reason_alone.md#32-separation)
concerns distinguishing individual Entities by Similarity answers.

**Replacement** asks for all the outputs together when a formula gives a unique
output for each member of a set. The formula need not come with a set of ordered
pairs giving its graph.

### 6.1 On arbitrary represented sets

Separation holds for Boolean combinations of equality, membership and inclusion
with arbitrary set parameters. For example, we can keep precisely the subsets of
a given set containing a specified member. We can also form the family of all
finite subsets of each set and every Cartesian product.

For an already represented relation we have
[both projections, their graphs and the converse](support/reading_both_coordinates.md#4-what-relations-can-we-now-use).
In particular a function **given by a graph** has a represented range. For each
represented function from $a$ to $\mathcal P(a)$ the
[diagonal subset](support/reading_both_coordinates.md#5-can-a-function-list-all-the-subsets)
consisting of the inputs absent from their own outputs also exists. No such
function lists every subset.

### 6.2 On the base, its power set and their subsets

Choose finite depths $d,e,\ell$ in advance, with $e$ positive. One
interpretation gives all three results below. Quantifiers over $B$ are
unrestricted throughout. Count the indicated other quantifiers along one path at
a time.

- **On a subset of $p$**, we have Separation through depth $d$ of quantifiers
  over $p$, with parameters from $B,p$. Each test can also use finitely many
  named families and the substitutions of §4.2.
- **On a subset of $B$**, we have Separation through depth $e$ of quantifiers
  over $p$, with arbitrary represented set parameters. This includes asking
  whether some member of a given family has a specified relationship to a
  proposed base object.
- **On a subset of $B$**, we can also quantify over both $p$ and $q$ through
  combined depth $\ell$, with parameters from $B,p,q$.

In the last two cases, if a question gives a unique output in $B$ for each
input, we have both its graph and its range. See
[the parameter theorem](support/questions_with_any_family_as_a_parameter.md#12-the-quantifiers)
and
[quantification over families](support/families_without_individual_definitions.md#52-quantifying-over-all-the-families).

Each choice of depths gives an interpretation. Increasing the depths can change
which subsets and families exist. The proof gives no single interpretation for
all depths.

## 7. A bounded Separation question that fails

Return to the chair. Write $A$ for the group of membership questions to ignore
and $F$ for the family we want to match. For $A\in p$ and $F\in q$ ask for

$$
L_A(F)=
\{Y\in p:\exists Z\in F\
  \forall b\in B\
  (b\notin A\longrightarrow (b\in Y\longleftrightarrow b\in Z))\}.
$$

The quantifiers are bounded by $F$ and $B$. We are separating members of $p$,
using the family $F$ as a parameter. Section 6.2 allows arbitrary family
parameters for answers **on the base**. Here the answers we want to collect are
themselves subsets of the base.

[Theorem 2 of Leaving Out a Column](support/leaving_out_a_column.md#5-the-exact-distinction-in-this-interpretation)
gives the exact result for $M=D$. For fixed $A$, the requested set exists for
**every** represented $F$ if and only if $A$ is finite or $B\setminus A$ is
finite.

If $A$ is finite, every possible pattern on $A$ can be supplied by a finite
object. Substitute those answers in $Y$ and ask whether some such substitution
gives a member of $F$. If only finitely many questions remain, there are only
finitely many patterns to match. Keep those occurring in $F$.

For a case that fails, fix one finite object $i$ and leave out the entire group

$$
A_i=\{\langle i,b\rangle:b\in B\}.
$$

This is one column of ordered-pair records. Both it and its complement are
infinite. For **some** represented $F$, the family $L_{A_i}(F)$ is missing.

### 7.1 Why would leaving out that column be enough?

The
[column argument](support/leaving_out_a_column.md#4-a-single-infinite-column)
writes the values of the variables of a formula in separate columns of a single
row. For a base variable use a single yes at its value. For a subset variable
use its whole row. Leaving one column free asks if **some** value in that column
makes the formula true, with all other answers unchanged. This implements an
existential quantifier.

The substitution rule can transfer columns by a permutation. If the operation
worked for every family at the specified column, it would work at every column.
Repeating it along each finite formula would then give a represented family for
every ordinary question on a row, without a depth bound.

### 7.2 Which ordinary question is missing?

The
[recovery proof](support/families_without_individual_definitions.md#6-can-we-still-recover-the-ordinary-definitions)
uses two features of this representation. One formula with access to the joint
assignment $G$ reads every represented family from a row code. And the proof
supplied $G$ by partial assignments deciding formulas. Together these give an
ordinary test $U(z,Y)$ that can read every **ordinarily definable family that is
represented**.

In brief, $z$ records a family description and a partial assignment. Ask whether
some extension forces the description to accept $Y$. This question uses the
proposed assignments, so it can be written without consulting $G$. For a
represented family with an ordinary definition, some reached assignment forces
agreement of the description with that definition. Including this assignment in
$z$ makes the test correct at every $Y$.

Now ask which rows $Y$ satisfy $\neg U(Y,Y)$. This question is ordinary. If its
family were represented, there would be a code $z$ giving exactly these answers.
At $Y=z$ we would have

$$
U(z,z)\quad\longleftrightarrow\quad\neg U(z,z).
$$

The input $z$ is a row. It need never equal the family it describes. The
argument uses both the common formula and the particular construction of $G$. It
works even though the individual $F_i$ have no ordinary definitions.

## 8. A Replacement question that fails

Start with the set $B$ of all the base objects. For each finite ordinal in $W$
take the result of that many singleton operations, starting with

$$
B,\quad \{B\},\quad \{\{B\}\},\quad \ldots
$$

One set formula specifies the output. Ask for a finite function through the
given ordinal, starting at $B$ and taking the singleton at each successor. Each
particular graph exists by finite set formation. Induction gives a unique
output. Replacement would collect all those outputs into one set.

But $B$ is on $L_1$ and each singleton lies one level higher. Every represented
set has its members on a bounded stretch of levels. No such set contains all
these outputs. This
[failure of Replacement](support/removing_members_at_every_level.md#62-even-if-we-admitted-every-test-on-a-level)
persists even if we allow every test on each level while keeping these levels
and this descent of membership.

If we start with an entire earlier interpretation as $M$, the enlarged
interpretation
[collects these repetitions from every old starting set](support/questions_with_any_family_as_a_parameter.md#42-what-about-taking-singletons-forever).
Its own $B$ still lies above that base, so the same question starting at the new
$B$ still fails.

## 9. What remains open?

**This representation does not derive ZFC.** The eight fixed sentences, the
restricted instances in §6 and the two failures in §§7–8 all concern the same
membership relation.

The [supporting papers](support/README.md) give written proofs. The
[Lean guide](lean/README.md) covers earlier results. The
[other approaches](unworkable/README.md) include an
[interpretation on finite writings](unworkable/one_interpretation_on_finite_writings.md)
that requires an unproved consistency statement. Whether the space axioms alone
suffice for all of ZFC remains open.
