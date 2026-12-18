# What Does the Representation Add to the Space Axioms?

_Written by OpenAI Codex under the direction of Max Kanat-Alexander._

_December 18, 2026_

## Abstract

The same Collection occurs as a trial, as a record of a selection and as part of
the writing of a proof. Which of these meanings follows from the space axioms?

We trace the construction in
[Finite Witnesses for Groups](../unworkable/finite_witnesses_for_groups.md) back
through its dependencies. We separate the laws of the participants, our
conventions for representing objects, the logic used to prove claims about the
representations and the restrictions on which groups we accept. We give two
tests for identifying which choices matter. First remove the participants from
the proof about names. Then remove the particular certificate language from the
proof of the missing complement.

## 1. One Collection with two readings

Take the references of
[Questions About Whole Collections](questions_about_whole_collections.md#11-what-the-axioms-supply).
Let $R$ be the first respondent on one branch, $X$ the fixed tying participant
and $e$ the first trial. Write $J(T)=(X,T)$ on that branch. The second
respondent is $R_{s(e)}=J(R)$.

Now carry the selection consisting of the **first** trial alone in the positive
role of
[the selection construction](questions_about_whole_collections.md#12-two-ways-of-participating-in-the-same-question).
Its participant is

$$
P(\{e\})=(R,X)=(X,R)=R_{s(e)} .
$$

There is only one participant here. Reversal of a Collection gives the middle
equality. Asked the same legal Similarity question in the same role, this
participant gives the same answer throughout.

How can we get two readings? In one procedure we ask where it falls in a
sequence of comparisons. In the other we ask which trials were selected. The
reference participants, the proposed inputs and the questions specify what the
answer will mean. Neither inscription is a property the individual Entities
acquired.

This leaves us with a further question. When can we represent all the answers to
a question as a single set?

### 1.1 How to read this audit

We follow the version of
[Finite Witnesses for Groups](../unworkable/finite_witnesses_for_groups.md)
introduced in commit `a2af627`, including its finite comparison constructions,
its borrowed proofs and its final extension by fixed formulas. Earlier
alternatives are included where they enter that argument or could be confused
with a current premise.

For each step we ask what licenses it and what changes if we give it up.

- A **law** is supplied by the space paper. We identify separately any
  particular formal reading we use.
- A **consequence** needs a proof. It can be conditional on having made a
  particular construction.
- A **convention** assigns a role or a spelling. It need not be unique. To
  discard it safely we need to preserve the answers it was used to express.
- A **restriction** changes the range of available questions, objects or
  witnesses. It can make a set sentence true or false in the interpretation.
- A **proof principle** is something we use in reasoning about all cases. Its
  use in the argument has to be distinguished from a deduction of it from the
  laws.

A definition alone adds no new fact about the Observer. Trouble arises if we
assume that the things it defines exist, that a procedure for them always
finishes, or that it covers every relevant case. Those are separate claims.

## 2. From individuals to usable comparisons

### 2.1 Starting conditions

**The Observer and the stock.** The
[Observer](../../space/space_from_reason_alone.md#2-the-observer),
[Entities and Creation](../../space/space_from_reason_alone.md#3-creation) and
[Difference](../../space/space_from_reason_alone.md#4-difference) belong to the
source. The proof starts **given three distinct individuals already present in
one lawful universe**. The paper permits constructing that situation. Its
opening decisions alone do not say that every stage has three individuals. Below
three, the comparison construction cannot start, by
[Participation](../../space/space_from_reason_alone.md#28-participation).

The letters $A,B,C$ let us refer back to those participants. Recognition of a
reference within a proof, the distinction between two individuals and an
intrinsic name attached to an individual are three different things. We need the
first two. Permuting the letters consistently permutes the whole construction.

**A common context.** We keep the individuals, their relationships and our
references fixed across the argument, in keeping with
[Persistence of Truth](../../space/space_from_reason_alone.md#22-the-nature-of-truth)
and substitution in
[Uniqueness of Collections](../../space/space_from_reason_alone.md#31-uniqueness-of-collections).
We reason conditionally on the answers respecting the laws together. We do not
construct a complete system of all answers from scratch. Questions about new
labels and preservation through further creations can be dropped here. No
creation history, time, Change or Variation is needed.

**Available questions.** We use
[Similarity](../../space/space_from_reason_alone.md#5-similarity) and
[Universal Similarity](../../space/space_from_reason_alone.md#6-universal-similarity)
with the domain in §28 of the space paper. Every application must have three
distinct participants and three distinct individual representatives, one from
each. Three answer cases are available at such a question. That law has no
clause assigning answers to arbitrary sentences about proofs.

### 2.2 Which parts of a grouping are real?

[Collection](../../space/space_from_reason_alone.md#7-collection) and
[Collections of Collections](../../space/space_from_reason_alone.md#26-collections-of-collections)
give distinct binary members, nesting, shared individuals and reversal. The
latter section requires a finishable expression. Section 8 on
[No Imaginary Points](../../space/space_from_reason_alone.md#8-reasoning-may-only-use-points-that-exist)
rules out silently increasing the stock when a comparison is otherwise
unavailable.

The following additional distinctions enter the proof.

- We use an ordered binary **description** for writing. It has a first and
  second slot so we can indicate which subexpression to replace. Reversing the
  slots preserves the participant. When $[U,U]$ is used in an identity it
  denotes $U$. It never requests a physical pairing of $U$ with itself.
- We record which individuals occur in each description. This support is a
  device for exhibiting the three representatives. Counting a repeated
  occurrence twice would invalidate that check.
- We take the
  [structural formulation in the formalization](../../space/formalized.md#8-formation-and-domain)
  of
  [Equal Contribution](../../space/space_from_reason_alone.md#30-equal-contribution)
  and Uniqueness. It uses reversal, repeated references and the replacement

$$
[[A,B],[C,D]]\ \longleftrightarrow\ [[A,C],[B,D]]
$$

inside descriptions. This is a precise reading of the contribution axioms. We
use **both directions** of its identity criterion. Replacements suffice to prove
sameness. To prove difference from a mismatch we also need that sameness allows
a replacement proof. The latter would be lost if we kept only permission to
regroup.

The
[finite structural argument](repeating_collections_without_arithmetic.md#21-a-fact-about-brackets)
pads early leaves by repeated references. On a common final layer any exchange
permutes blocks, and conversely one can exchange arbitrary final occurrences by
induction. The
[strict matching test](the_greatest_member_under_selection.md#11-the-structural-test-we-use)
uses a distinguished individual, a matching of occurrences, composition of
matches and finite cancellation. A strict match would contradict a reverse
matching preserving all the labels. This test is a proof of difference. Its
ordering of descriptions is separate from any ordering by Similarity.

These are positions **in a writing**. No Entity acquires a position. The
matching argument uses induction on finite trees and the fact that a finite list
cannot inject into a proper sublist. It dispenses with numerical shares. The
equivalence proof with numerical shares in
[the formalization](../../space/formalized.md#13-proof-of-the-list-description-and-the-domain-test)
is outside this dependency path. The nonnumerical interpretation of total
contribution remains a substantive point to verify if starting with the prose
alone.

### 2.3 Getting a strict order

By [Balance](../../space/space_from_reason_alone.md#33-balance), a Collection
ties its two members. By
[Affinity](../../space/space_from_reason_alone.md#34-affinity), if the members
are distinguishable, each favors the Collection over the other member. Both laws
apply only when the question is permissible.

1. **A starting answer.** In the
   [six starting questions](the_greatest_member_under_selection.md#21-six-possible-starting-questions)
   we single out in turn each of $A,B,C$ opposite the grouping of the remaining
   two, and use $A$ or $B$ for a second role. This menu is our design.
   [Separation of individuals](../../space/space_from_reason_alone.md#32-separation),
   Participation, Universal Similarity and Affinity prove that at least one of
   the six gives the needed strict answer. A question distinguishing $A$ and $B$
   suffices to prove this. We do not have to find that question. Any success
   works. There is no distinguished individual chosen by the axioms.
2. **References.** Write $P_0$ for the successful starting grouping and $Q$ for
   the chosen individual. Put $M=(P_0,Q)$ and $X=(Q,M)$. The
   [opposite branches](every_other_collection.md#12-two-opposite-answers) start
   at $R=J(J(P_0))$ and $S=((X,Q),Q)$. We chose these expressions. Exchange
   gives $(R,S)=X$. Balance makes $X$ tie $M,Q$.
   [Agreement](../../space/space_from_reason_alone.md#29-agreement) and the
   three answer cases force opposite answers at $R,S$. The structural checks in
   those proofs are needed because Agreement applies only to permissible
   questions.
3. **Trials.** Retain just the family obtained by beginning at $R$ and allowing
   another application of $J$. This specifies a beginning and a successor by
   construction. Its strict order by preference at $X$ follows from Affinity and
   [Transitivity](../../space/space_from_reason_alone.md#24-transitivity). Each
   respondent differs in answer from $X$, which is the distinguishability needed
   for Affinity.
   [Selection](../../space/space_from_reason_alone.md#25-selection) makes the
   outcome insensitive to presentation order. The preference proof supplies the
   ranking.
4. **Extent.** Repeating the same construction from $S$ gives a different
   respondent at each corresponding trial. The
   [opposite trial test](reading_the_participant.md#12-a-comparison-that-stays-legal-at-the-answer)
   recovers a trial for an input promised to belong to the two branches.
   Termination uses that promise and the finite length of the generating
   expression. The procedure supplies neither a general test of identity nor the
   provenance of every participant.

Other alternatives may intervene in the preference order. Immediate succession
is relative to the family we retained. We have used no general ranking of
differences with disjoint endpoints, Stability, coordinates, spatial dimension
or Euclidean representation. The global
[Ordering result in the space paper](../../space/space_from_reason_alone.md#41-ordering)
would bring in much more reasoning than this step needs.

## 3. From trials to groups and numbers

### 3.1 The roles we assigned

**Cuts and marks.** A cut is a trial used as a boundary in this family. The
[mark convention](the_greatest_member_under_selection.md#1-what-can-be-greatest)
writes the first one as the empty list $e$ and writes $s(i)$ as the list of the
predecessors of $i$ together with $i$. Listing all earlier cuts, retaining each
once and calling direct entries members are decisions about the representation.
By induction on these writings,

$$
i\text{ is an entry of }j
\quad\Longleftrightarrow\quad
X\text{ favors }R_j\text{ over }R_i
$$

for distinct trials. Thus the agreement of the two orders is a result. Which
order to use as membership was our choice.

**Selections.** The notion of taking a finite group of trials with each present
or absent once is part of the question we set ourselves. A lawful Collection can
contain the same individual down multiple branches.
[Arbitrary grouping loses information](matching_two_collections.md#11-what-arbitrary-grouping-loses).
In particular one grouping of four distinct successive respondents coincides
with a grouping of five. Consequently the participants alone cannot recover
which of these two lists was used. Our
[earlier grouping by the least favored member](matching_two_collections.md#12-the-grouping-rule)
is one remedy. The current construction uses a different one.

**Two roles for a selection.** For each trial use $R$ for presence in one role,
$S$ for presence in the other and $X$ for absence. We take $X$ for the empty
selection, include one extra neutral application of $J$ in each step and use

$$
L(U,V)=((R,U),(S,V))
$$

to combine inputs safely. The polarity, end convention, amount of spacing and
grouping are choices. The
[proof of the four-way comparison](questions_about_whole_collections.md#22-the-comparison)
shows that the extra step prevents a later double occurrence from imitating an
earlier single one. Opposite strict answers guarantee that the outer pairing is
legal even when the supplied selections coincide.

**Meaning of the answer.** A tie tests equality of participation at every trial
on the two sides. This gives a test of $A\sqcup B=C$ with the fourth selection
empty. Testing $A\subseteq C$ also asks for some completing $B$. Recovering
union and intersection requires a comparison **and** inclusion of the proposed
intersection in the proposed union. Preparation, recovery and existential search
are additional reasoning. A single legal comparison settles the indicated
relation on prepared inputs. It does not materialize a family of all solutions.

### 3.2 Where numbers enter

The [shift](questions_about_whole_collections.md#3-moving-the-whole-selection)
$\sigma$ moves each selected trial to its successor. It acts by $J^2$ on the
whole signed participant, with the empty case retained. We then order selections
by their **greatest** differing trial. This differs from the **earliest**
disagreement detected by the comparison. Here is why the choice matters.

If an earlier presence outranks any later one, the singleton of the first trial
has infinitely many earlier selections, including all later singletons. With the
greatest difference rule, every predecessor of a nonempty selection is drawn
from the finite prefix through its last trial. Thus the latter rule permits an
order-preserving correspondence with the trial family. The choice changes the
construction.

Indexing the selections in this order makes $\sigma$ doubling. The proof uses
the consecutive children $\sigma A$ and $\sigma A\sqcup\{e\}$ of each selection
and the independent
[interval match](matching_two_collections.md#21-moving-a-comparison-to-the-same-start).
For instance, the representation of cut $5$ selects trials $0,2$ while the mark
for $5$ has all five earlier cuts as members. Reading this as binary notation is
justified only after specifying the correspondence.

We do more than label things with numerals in the subsequent proofs. We use
finite lengths, bounds, successor, matching, concatenation, induction, first and
last elements, and sometimes
[carries](questions_about_whole_collections.md#33-matching-intervals-with-different-starts).
These are operations and arguments on finite writings. They are not numerical
contributions to Similarity. Once this machinery is available, addition by
joining finite lists and multiplication by repeating a list can be defined
independently of the comparison proof. A conclusion about all finite lists still
depends on how that generalization is justified.

## 4. Where the logic changes

### 4.1 A writing and a proof about all writings

The
[finite writing construction](../unworkable/finite_witnesses_for_groups.md#11-what-comes-from-the-participants)
adds one terminal presence to a string of two answers. The last presence
preserves even trailing absences. Then one letter denotes a blank and the other
starts a pair with two ordered children. Lists use one child as the entry and
one as the remaining list. The delimiter, alphabet, parsing order, empty
terminator, labels for variables and tags for distinguishable kinds of
expression are conventions. Unique parsing and recovery require proofs by
descent on the writing.

In particular the ordered syntax has injective constructors. The blank differs
from every pair, and equal pairs have equal corresponding children. These are
facts of the chosen spelling. They would be **false** if one simply used
equality of Collections for equality of ordered expressions. The representation
of a whole string by a participant, with its separate test for recovering that
string, is essential to this distinction.

Here is the change in the kind of claim we make.

| Claim                                                               | What supports it                                                                           |
| ------------------------------------------------------------------- | ------------------------------------------------------------------------------------------ |
| This particular legal grouping can be formed.                       | The formation laws and the distinctness checks.                                            |
| For any supplied finished string the procedure returns its letters. | A finite method and induction proving it terminates and is correct on the promised inputs. |
| Every writing has a property closed under the blank and pair cases. | Structural induction on the intended domain of finished writings.                          |
| Either there is a successful writing or no writing can succeed.     | Classical case analysis at a statement quantifying over that domain.                       |
| There is a named group of exactly the successful inputs.            | A separate existence proof using the name instructions.                                    |

The
[space paper on Construction Reasoning](../../space/space_from_reason_alone.md#36-proof-vs-construction)
requires constructions to finish. The
[formalization on proof and construction](../../space/formalized.md#5-records-and-consistency)
explicitly permits proofs to quantify over all finite expressions and
completions. We are entitled to discuss such proofs on the paper's terms. This
convention does not turn quantification into exhaustive inspection.

In particular our proofs use substitution, equality, implication, negation,
conjunction, disjunction and quantifiers, with classical cases even for
unbounded claims. We also use recursion on finite syntax, induction with
quantified hypotheses, nested induction on two expressions, and finite lists of
witnesses whose lengths can depend on the input. The
[Truth and Persistence principles](../../space/space_from_reason_alone.md#22-the-nature-of-truth)
do not specify a formal calculus containing all these rules.

Even accepting classical first-order logic as the common background for source
and target, we must account for the intended range of **all and only finished
writings**, and for the induction and recursion used on that range. For example,
that each fixed chain of brackets can be carried does not by itself prove the
induction rule for a formula quantifying over all other chains.

The repository recognizes this distinction. The
[small proof language](../unworkable/writing_the_space_axioms.md#5-a-proof-in-the-language-itself)
omits induction and classical double-negation elimination.
[Another checker](../unworkable/a_finite_proof_of_infinity.md#31-the-proof-language)
has a separate switch for structural induction. Its
[checked results](../unworkable/a_finite_proof_of_infinity.md#5-keeping-the-same-membership-test)
concern a different membership test. The current eight-sentence argument is a
mathematical proof about an interpretation. It has no supplied deduction of the
translated sentences from the space laws alone in either checker.

### 4.2 Evidence is a choice of meaning

The
[certificate convention](../unworkable/finite_witnesses_for_groups.md#12-what-counts-as-evidence)
adds each of the following.

1. A finite instruction with labels, variables, premises, conclusions and a
   designated question.
2. Substitution of finite trees for variables and a local equality check between
   conclusions and premises.
3. A finite proof tree whose leaves meet the stipulated initial cases. A circle
   of references with no initial case gives no evidence.
4. A verifier able to take the instruction itself as input. Fixed instructions
   can be combined by alternative clauses, joining certificates or supplying an
   extra witness.
5. A meaning for success, namely that **some** such finished tree passes.
   Accepting a program computation uses a finite description of its steps and a
   proof that the program and the clauses agree.

A certificate can include checks on the participants. It can also concern
nothing beyond the syntax. A program trace in such a certificate is a finite
dependency record. No physical sequence of creations is posited. Conversely the
absence of a certificate is a statement about every candidate tree. An opposite
strict Similarity answer on one pair of inputs does not in general certify that
statement.

Changing the spelling of trees by a reversible finite translation, with
terminating translation procedures in both directions, preserves these witnessed
tests. Translate at the inputs and verify the original instruction. Translating
back proves the converse. Thus the choice of alphabet or list terminator can be
removed from the mathematical issue. The choice to admit exactly the successful
inputs of instructions still has content.

## 5. What qualifies as a set?

### 5.1 From one answer to a range of answers

In
[§2 of Finite Witnesses](../unworkable/finite_witnesses_for_groups.md#2-what-about-an-infinite-input)
a presentation of a subset of $W$ is an instruction on a cut. A member has some
finite certificate. Two presentations agree if they give the same membership
answers **on every cut**. We have introduced a range of descriptions, an
acceptance condition and a criterion of equality. This is the decisive
restriction on subsets of $W$ in that version. Section 4.2 of that paper later
proves that no other kind of name escapes it.

The negative statement that a cut has no certificate is perfectly meaningful in
the proof. The row instructions need not supply a name for its truth set. The
gap concerns **collecting** the answers. For comparison, the axiom called
[Separation in the space paper](../../space/space_from_reason_alone.md#32-separation)
says that two distinct individuals can be distinguished once three are present.
It gives no instruction for forming the subset satisfying an arbitrary formula
of set theory.

Bounded, cofinite and mixed groups use the chosen order and the notions of a
bound, a complement and unboundedness on both sides. Here a complement in the
proof means the predicate obtained by negation. Its use does not establish that
there is a name for it. The three-way classification uses classical cases.
Finding the least cut in a nonempty group can be proved by starting with any
member and restricting to its finite initial segment. That argument uses cases
about the earlier cuts.

The
[bounds for mixed groups](../unworkable/finite_witnesses_for_groups.md#21-specifying-a-range-of-mixed-groups)
are a second restriction. We accept a mixed presented $Y$ if a certified triple
gives

$$
A\subseteq Y\subseteq B,\qquad \min A=\min B=t,
$$

where $B$ and the complement of $A$ are unbounded. We supply presentations of
$A,B$. The two inclusions are evaluated on the full groups. They need no
certificate in this system. In particular even the word “certified” here applies
only to the triple.

The purpose is to obtain both the cuts that occur and the possible minima under
projection. The
[proof](../unworkable/finite_witnesses_for_groups.md#22-why-supply-both-bounds-and-the-minimum)
uses an exact presentation when $A$ is infinite. For finite $A$ it searches
successes in a fixed enumeration, leaving a gap after each retained cut. One may
use any effective exhaustive search and leave larger gaps. The minimum
requirement makes projection of a minimum easy, and the gaps ensure a mixed
extension. No claim of necessity for these particular bounds has been proved.

### 5.2 The name grammar

We inherit
[ordinary finite lists](../unworkable/one_power_set_for_all_the_trials.md#21-finite-lists-and-marks)
with duplicates discarded and entries compared in both directions. Sorting is a
storage convention. Membership by direct entry and identifying lists up to
reordering **and repetition** are the chosen set semantics. In a Collection the
same individual can contribute along different branches, so deleting all
repetitions would generally change the participant.

In the
[current grammar](../unworkable/finite_witnesses_for_groups.md#3-a-single-construction)
a name has finitely many explicit entries, rows and power arguments. The entries
and arguments are shorter names. This is an acyclic grammar. It allows recursive
proofs about names and rules out a direct reference back to the entire current
name. A plain name has just explicit entries, possibly infinite in value
themselves. Large names have a row of infinite range or a power argument. The
restriction to large power arguments saves a case, since the subsets of a plain
name can be listed directly.

A **row** is an instruction for contributing outputs to a name on all qualifying
inputs. We introduced braces with fixed finite shape, ordinary finite constants,
an input condition and the requirement to retain certain parts of the input in
the output. There is no general space axiom that the range of an instruction is
a set. The grammar specifies just which ranges our interpretation supplies.

| Row in [§3.1](../unworkable/finite_witnesses_for_groups.md#31-row-instructions) | Extra design decision                                                                                                               | Use in the proof                                                                       |
| ------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------- |
| Ordinary                                                                        | A fixed length tuple of marks, all occurring in the output.                                                                         | A match with an ordinary output cannot hide an input beyond the finite range.          |
| Finite group                                                                    | Keep the whole finite nonmark $F$. Allow a fixed number of selected members and its first missing cut $q(F)$.                       | Recover $F$ and test the finitely many candidate tuples at that input.                 |
| Cofinite                                                                        | From nonempty finite $F$ keep $D_F=W\setminus F$. Also allow $F$, selected members and $q(F)$.                                      | Recover the omissions. The empty omission gives $W$ separately.                        |
| Mixed                                                                           | Keep the retained group $Y$. Allow only its minimum as an additional variable.                                                      | No presentation of the omitted group is required. The two projections of §5.1 suffice. |
| Family                                                                          | Keep the family $N_F$ avoiding $F$ or $H_F$ meeting $F$, for nonempty finite $F$. Also allow the finite and cofinite leaves at $F$. | Singletons recover $F$. The empty group distinguishes avoiding from meeting.           |

The selected tuple length is fixed per row, with no common bound on all rows.
The newer grammar admits all qualifying tuples at a group. It need not select a
unique one. A witness may inspect every member of its finite input even when the
template mentions only a few members separately.

Turning finite ranges into explicit entries, treating each exceptional small
size on its increasing tuple, and substituting a mark's predecessors for a
finite input are proof conveniences. The split into finite and infinite ranges
uses a classical case about all inputs. The writing of an instruction need not
reveal which case holds. The requirement that every certified triple meet the
bounds is likewise a semantic condition on admissibility. Inspecting the syntax
alone does not settle it.

The rows of the previous
[two languages](questions_about_whole_collections.md#4-which-questions-will-we-use-together)
can be included using their earlier terminating tests and exact mixed
descriptions. Their restrictions, binary addresses, finite multiplication tables
and decomposition into blocks are needed to justify that particular inclusion of
old questions. The new construction of the eight fixed sentences can dispense
with them. The meanings of old power arguments and quantifiers can change when
the domain grows.

## 6. How the interpretation assigns truth

### 6.1 What the finite readings introduce

[Section 3.2](../unworkable/finite_witnesses_for_groups.md#32-the-finite-readings)
uses a finite list $c_{n,r,m}(a)$ as a reading of the name $a$. It introduces
three ranges and a particular order of dependence.

1. $n$ bounds the parameters of family leaves.
2. After fixing $n$, $r$ bounds the finite omissions and the descriptions of
   mixed groups to represent.
3. After fixing both, $m$ bounds the actual marks used in the reading.

A statement holds eventually when it holds for every sufficiently late $n$, then
every sufficiently late $r$ for that $n$, then every sufficiently late $m$ for
that pair. In full, the quantifiers are

$$
\exists n_0\ \forall n\ge n_0\
\exists r_0\ \forall r\ge r_0\
\exists m_0\ \forall m\ge m_0 .
$$

All variables are finite marks. This quantifier order lets us fit witnesses for
finitely many earlier demands. The proof does not justify setting $n=r=m$ or
interchanging the quantifiers. There is no temporal order of consideration in
these bounds.

Here are the other choices hidden inside one reading.

- Among finitely many candidate presentations, use full agreement of answers to
  retain each eligible infinite group $Y$ once. Reserve the finite sublist
  $Y\cap m$ for it. Use the other sublists for finite inputs as specified in the
  grammar.
- Include at $m$ witnesses of all required failures of equality, inclusion and
  disjointness. Make the reserved groups exceed fixed brace sizes and extend
  beyond the earlier bounds. A mixed one must include a member above a gap.
  These conditions let us infer which kind of input gave an output.
- For the two family leaves take all sublists of $m$ avoiding or meeting their
  finite parameter. For a power argument take every sublist of the argument's
  reading. On a given finite list, making the alternatives of retaining or
  skipping each entry is a finite recursion.
- Always evaluate the **full** condition of each row. A bound on the length of
  the presentations represented places no bound on the certificate length, the
  quantifiers in the conditions or the search for an equivalent presentation.
- Read shorter names first. To define a reading by a single formula, use a
  finite record giving the reading at each subname and require that each entry
  be included exactly as prescribed. Existence of these finite records uses
  induction with the preceding logical conditions and classical cases for the
  candidate entries.

The particular listing at $r$ can vary if every list is finite and each fixed
eligible presentation eventually occurs. The proof only needs to fit finitely
many presentations at a time and distinguish the ones in range. That freedom
gives no reason to vary the meaning of qualification or the order of the bounds.

### 6.2 A finite output with no general finite procedure

This issue is visible at the **first** cut. Let $K$ be the group in
[the certificate diagonal](../unworkable/finite_witnesses_for_groups.md#7-a-missing-complement).
A cut $i$ belongs to $K$ if the instruction written at $i$ accepts $i$ with some
finite certificate.

For any $i$ give an ordinary row producing the cut $j$ under the condition

$$
j\ne e\quad\lor\quad i\in K.
$$

This is positively witnessed, and the range is always infinite. Call the
resulting name $a_i$. At **every** positive last bound $m$ the reading satisfies

$$
e\in c_{n,r,m}(a_i)\quad\Longleftrightarrow\quad i\in K.
$$

Suppose a uniform terminating program on writings could produce every such
finite reading. Inspecting it and reversing the answer would give an instruction
for $W\setminus K$, contradicting the cited diagonal proof. Even the single bit
about $e$ would suffice.

Thus the finite output assertion of the mathematical proof cannot be treated as
an algorithm available to the Observer. This exhibits the difference without any
appeal to how long a search might take. The conclusion concerns uniform programs
in the specified language. It puts no independent bound on the Observer's power
of decision.

### 6.3 Which equalities are we using?

| Comparison              | Criterion                                           |
| ----------------------- | --------------------------------------------------- |
| Written expressions     | The same ordered syntax.                            |
| Participants            | The source's contribution identity.                 |
| Answers to one question | The same one of the three outcomes.                 |
| Presented groups        | The same yes trials throughout $W$.                 |
| Set names               | Eventually equal readings of ordinary finite lists. |

There is no general converse from equal answers to identity of Collections. Even
the source Separation axiom concerns individuals. At the other end, two
different names can represent the same set.

The following statements are proved in
[§§4.1–4.4](../unworkable/finite_witnesses_for_groups.md#4-do-the-answers-settle),
using the preceding proof principles.

- A sufficiently large nonmark leaf can be recognized by shape and by
  reservation. The required leaves recover the underlying input. This proves the
  needed growth of infinite rows.
- For every fixed name there is a positively witnessed test for membership of a
  mark, uniform below $m$. In particular a mark in a power contribution requires
  a finite list of certificates for **all** its predecessors.
- The other membership and inclusion tests agree uniformly throughout their
  ranges. These tests may use negation and unbounded quantifiers even when the
  corresponding predicates cannot be placed on rows.
- Comparing pairs of fixed names by induction, membership and inclusion settle.
  Every failed inclusion has one fixed named counterexample. A sequence of
  different counterexamples at successive bounds would be insufficient.

We **define** membership by eventual entry and equality by eventual equality.
Substitution uses common bounds. The fixed counterexample result identifies
eventual inclusion with inclusion on all named members. That is the work behind
Extensionality. We need not assume an external set of equivalence classes of
names.

## 7. What each of the eight conclusions costs

The
[target sentences](../unworkable/one_power_set_for_all_the_trials.md#3-the-eight-fixed-axioms)
specify the desired behavior of equality and membership. Writing that
specification and verifying it in an interpretation are separate steps. The
following is an audit of the
[current verification](../unworkable/finite_witnesses_for_groups.md#5-the-fixed-sentences-and-finite-transfer).

**Extensionality.** We choose the readings in §6. The nontrivial part is finding
a single named witness when inclusion fails. Uniqueness of Collections by total
contribution does not entail extensional equality by members.

**Empty Set.** The ordinary empty list has no direct entries. In the mark
interpretation it is also the first mark. In the selection convention $X$
carries emptiness. In the tree syntax the blank terminates a list. These roles
can be represented without equating any of them with the Observer. A writing for
the singleton of the empty list has one entry and can be distinguished from the
empty list by parsing it. It requires no physical Collection with just one
member.

**Pairing.** Form a plain list with the given entries, merging duplicates. This
works also when they name the same set. The source formation rule requires
distinct physical participants. The ability to write a repeated name and the
decision to discard repetitions in set membership account for the difference.
For ordered pairs we separately choose $\langle x,y\rangle=\{\{x\},\{x,y\}\}$.
Other recoverable tuple encodings would serve after changing the tests.

**Infinity.** Use an ordinary row that supplies every mark. The empty entry and
successor closure follow from the chosen predecessor lists. Unbounded finite
nesting supplies as many individual trials as requested. The rule making a
single name range over **all** of them is a feature of the interpretation. There
is no infinitely deep participant and no infinite stock of created points in
this proof.

**Power Set.** For a plain input we can list the sublists explicitly. For a
large input we have deliberately allowed a shorter name to occur as a power
argument. Each reading takes all finite sublists. The inclusion proof of §6.3 is
what justifies the internal assertion

$$
z\in \mathcal P(a)
\quad\Longleftrightarrow\quad
\forall y\,(y\in z\ \Rightarrow\ y\in a).
$$

Both variables range over names in this interpretation. There is no premise
asserting that every externally describable subgroup already has such a name.
This explains how Power Set can hold here while even a particular relative
complement is missing.

**Union.**
[Projecting a row](../unworkable/finite_witnesses_for_groups.md#51-union) uses
projection of certificates by existential witnesses, finite unions of
instructions, finite probes for meeting or avoiding a group, and the two
projections for mixed inputs. Braces separate into children. Retaining only a
constant child can require a classical case on whether the row has any
qualifying input. These closure proofs depend on the list of allowed output
forms.

**Foundation.** The
[previous induction](../unworkable/leaving_out_a_collection.md#73-foundation)
begins with finite ordinary writings, then goes through groups of marks,
families of those groups and finite braces. Induction on shorter names uses a
hypothesis about all named subsets of an argument. For Foundation it suffices to
apply this to being outside a proposed offending set and use classical cases.
The well-founded construction of the syntax and induction over it are doing
work. An ambient axiom of set-theoretic Foundation is unnecessary.

**Choice.** The
[choice function construction](../unworkable/finite_witnesses_for_groups.md#52-choice-without-removing-earlier-rows)
has particularly visible conventions. With a power argument the empty set would
occur, so eligible families need only rows and explicit entries. For finite
braces sort children recursively, discard duplicates, order by the number of
children and break ties using a fixed ordering of the resulting expressions. Use
distinct letters for the three kinds of infinite leaves. The proof depends on
there being at most one actual value of each such kind inside a row output.
Equal outputs must then select equal members across different presentations.

At an infinite retained group choose its minimum. At $N_F$ choose the empty
group. At $H_F$ choose the singleton of the least member of $F$. Only finitely
many exceptional explicit entries remain, handled by classical cases and finite
conjunction. The choices among written descriptions need to be coherent. Their
particular order is arbitrary. There is no prior order of the individuals and no
external infinite choice function in this argument.

### 7.1 An extra theorem we can separate out

[Finite transfer](../unworkable/finite_witnesses_for_groups.md#53-finite-transfer)
takes a finite list of specified names. Close it under entries and arguments,
fit the specified infinite values at the earlier bounds, reserve their finite
representatives and the extra family and deletion values, and translate
everything else by recursion on children. Injectivity and the two directions of
membership use the reservation comparisons and the required leaves of the rows.

This is useful for
[finite substitution tests](../unworkable/one_power_set_for_all_the_trials.md#53-what-is-left-of-the-earlier-dependence-condition).
It is a separate result. We can drop that goal without losing the preceding
eight conclusions. We cannot use it as preservation of all formulas. A nonempty
finite initial reading of $W$ has a last member. The actual $W$ has none. Tests
quantifying over all members can therefore change.

There is also a
[simpler earlier interpretation](../unworkable/one_power_set_for_all_the_trials.md#2-one-drawing-for-any-finite-supply-of-questions)
for the eight sentences alone. The additional rows, mixed groups, certificate
language and three ranges were introduced to recover more particular instances
of Separation and Replacement. Their usefulness for those instances does not
establish that they are necessary to the original objective.

## 8. Two tests for the actual dependency

### 8.1 Take the participants out of the argument

As a diagnostic, temporarily grant the proof language of finite strings and the
reasoning of §4. Substitute the empty string followed by repeated copies of one
letter for the trial instructions. Take one additional letter as successor.
Represent each mark by the same predecessor list as before.

What changes in the proofs in §§3–5 of
[Finite Witnesses for Groups](../unworkable/finite_witnesses_for_groups.md#3-a-single-construction)?
Every test still has the same inputs. We can still compare initial segments,
write instruction trees, choose finite bounds, compute successor on a supplied
writing and express the quantifiers about certificates. Even the example of
doubling has a test by concatenating two copies of a finite list. None of the
arguments for stabilization, the eight fixed sentences or transfer calls for a
further Similarity answer.

What disappears is the proof that actual participants can carry the strings,
that a supplied participant can yield them under the stated promises and that a
move or comparison of whole participants realizes the corresponding operation.
These are genuine results about the space axioms. The remaining proof is a proof
about writings in the granted language. This diagnostic does **not** authorize
assuming that language in a derivation from first principles. It locates the
work required to justify it.

### 8.2 Take the certificate restriction out of the obstruction

There is a stronger test than changing the verifier each time a missing group
appears. It involves just the finite names, the cuts and what can be asked about
them from inside the interpretation.

**Proposition.** The following three conditions are incompatible with bounded
Separation with parameters.

1. There is an internal set $W$ consisting exactly of the actual finite cuts.
   Each subset of $W$ present in the interpretation has a finite name coded by
   some cut. Different cuts may code names for the same subset.
2. There is one fixed first-order formula $A(i,j)$ on finite writings giving the
   membership of the **mark** $j$ in the object named by the writing coded by
   $i$, whenever $i$ codes such a name.
3. The writing variables can be represented by cuts in $W$. The finitely many
   primitive relations and operations used in that formula, including the coding
   operations, have graphs on those cuts available as set parameters. It also
   suffices to have bounded formulas for them there.

_Proof._ Translate the fixed formula $A$ into the membership language. Bind each
writing variable in $W$, restricting to valid writings as required. Replace
functions by their graphs, binding intermediate values in $W$. For a relation
given by a set of tuples, bind the proposed tuple in that set. Checking the two
braces of an ordered pair requires only its members and their members. For
longer fixed tuples repeat these bounded checks. The logical operations remain
the same. This yields a bounded formula $\widehat A(i,j)$ with the stated
parameters. Its agreement follows by induction on this **one** formula.

If bounded Separation holds, apply it to $W$ to get

$$
D=\{i\in W:\neg\widehat A(i,i)\}.
$$

Take any cut $d$ whose writing names $D$. It is immaterial what the formula does
on invalid codes. At the valid code $d$ we have

$$
d\in D
\quad\Longleftrightarrow\quad
\neg\widehat A(d,d)
\quad\Longleftrightarrow\quad
d\notin D .
$$

This is a contradiction. $\square$

The left input of $A(d,d)$ tells us **which writing names the container**. The
right input tells us **which mark to test for membership**. The mark $d$ and the
object $D$ named by its writing have separate roles. The contradiction concerns
membership of the mark in that object. If our only test had instead read “the
object named by $j$ belongs to the object named by $i$,” this short proof would
fail. See
[why the direct diagonal needs care](../unworkable/reading_membership_from_finite_names.md#11-why-a-direct-diagonal-does-not-settle-it).
The proposition also does not require a set of all the true answers to $A$, a
choice of a canonical name for every subset or a test for the truth of arbitrary
formulas.

### 8.3 Does the present construction meet all three conditions?

**The cuts.** Every actual mark occurs in $W$ by the ordinary row. Conversely a
name belonging to $W$ must eventually read as an earlier mark. By
[the large name and plain entry argument](../unworkable/finite_witnesses_for_groups.md#41-recognizing-the-inputs)
a name with a large part cannot do so. A remaining ordinary list is fixed and
must itself be one of the actual marks. Thus there are no extra members of $W$
in this interpretation. Every name is a finite writing. For example, associate
each finite string with a cut by length and then letter order. Every string
occurs after finitely many predecessors.

**The uniform formula.** Use the claim in
[the definition of finite readings](../unworkable/finite_witnesses_for_groups.md#32-the-finite-readings)
that a single formula on writings specifies the record of the readings of all
subnames. We can see how to form the part needed here. Let $T(i,n,r,m,v)$
require a record for the writing coded by $i$ at the three bounds with root
value $v$. Use already normalized names for the required codes. There is no
requirement to compute a normalization for every input.

At each subname the list of candidate inputs is given by the finite bounds.
Membership of a cut in a presentation says some finite certificate passes the
fixed check. Equality of presentations quantifies over cuts. Mixedness,
inclusion in bounds, qualification of rows and the specified projections use
fixed combinations of quantifiers over writings. When there are multiple
presentations for a group, we can retain the first at the finite bound by the
full agreement test. A record of the finite sublist operations can be checked by
the same tree syntax. Requiring these local conditions at every node of a
proposed record gives one formula for $T$, independent of the length of the
name. It need only give the correct readings on valid codes.

Write $\operatorname{mark}(j)$ for the ordinary predecessor list at $j$. Use the
following formula for $A(i,j)$, expanding “eventually” by §6.1.

$$
\text{Eventually in }n,r,m,\quad
\exists v\,\bigl(T(i,n,r,m,v)
\land \operatorname{mark}(j)\text{ is an entry of }v\bigr).
$$

The reading of the ordinary list for $j$ is that same list. Therefore this is
the required membership formula by the definition in §6.3. A difficult unbounded
question over finite writings can still be a single formula. The absence of a
decision procedure in §6.2 provides no escape here.

**The internal resources.** A fixed spelling, parsing, checking a proposed
finite certificate, constructing an ordinary predecessor list, comparing finite
lists and reading one entry of a record are terminating operations or tests on
writings. Code them on cuts. Their graphs are available by the
[ordinary tuple rows](../unworkable/finite_witnesses_for_groups.md#61-the-family-and-the-witnesses).
The tests involving quantifiers in $T$ are expanded formulas using those graphs.
We do not ask an ordinary row to decide any of the unbounded tests. All writing
quantifiers become bounded by $W$ because it contains exactly the actual cut
codes.

This proves the applicability of the proposition. It applies equally to
[the version with a fixed list of extra tests](../unworkable/finite_witnesses_for_groups.md#71-could-we-simply-use-both-answers-about-k).
Expand those particular formulas at the additional terminals. There are still
just finitely many basic writing operations. The expanded verifier need not
itself be a computable primitive.

### 8.4 What the two diagonal arguments tell us

The
[positive certificate diagonal](../unworkable/finite_witnesses_for_groups.md#7-a-missing-complement)
gives a particularly small failure. The complement of one named $K$ is missing.
To see the corresponding failure of Replacement one keeps inputs outside $K$ and
sends the rest to a fixed rejecting cut. This uses classical cases for totality
and the proposed graph would have the missing range.

The proposition in §8.2 does not assume that membership of a cut in a subset has
a positive certificate. It explains why changing **only** the certificate
requirement, keeping the other three properties, cannot repair bounded
Separation. It is sufficient for the description of membership to translate to a
bounded formula. Neither the three finite ranges, the special mixed leaves, the
method of choosing a member nor the graph of doubling occurs in the
contradiction.

The three properties concern **this representation**. The space axioms contain
no demand that the members of the first inductive set be precisely the actual
finite codes, that those codes name every subset in the interpretation, or that
the interpretation itself be able to read the entire membership test on those
codes. Other approaches must be evaluated on their own premises.

## 9. What can we conclude about the axioms?

The following distinctions give a short inventory of the decisions still open to
us.

| Status              | Examples                                                                                                            | Consequence for a derivation                                                                               |
| ------------------- | ------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------- |
| Changeable spelling | Letters, tags, binary delimiters, order of storage, spelling of tuples.                                             | Supply reversible translations. Rearranging these cannot remove §8.2.                                      |
| Construction        | References, one ordered family, opposite roles, neutral pairing, readout promises.                                  | The comparison proofs depend on their properties. Other constructions could realize the same operations.   |
| External reasoning  | The intended domain of finite expressions, induction, recursive verification, classical cases over all writings.    | Make the background logic explicit and justify the required rules in the source theory.                    |
| Set meanings        | Predecessor lists, row grammar, projections, shorter power arguments, eventual membership, the domain of all names. | These determine what the target quantifiers range over and which set sentences hold.                       |
| Limit               | Finite names covering the subsets, actual cut codes and an internally expressible reading of membership.            | At least one feature in §8.2 must fail in any successful extension. Removing one is only a necessary step. |

We found no step in this dependency path requiring a ZFC axiom as a source
premise, an external infinite choice function, a model of ZFC or a consistency
assertion for ZFC. This assessment is based on the mathematical arguments. A
formal verification of every logical dependency remains open. The grammar
explicitly permits power arguments. The work proving that they give **internal**
power sets is consequential. Treating all intended external subsets as already
available would beg the question.

Other papers in the repository investigate different limits. In particular the
[obstruction for a specified proof calculus](../unworkable/keeping_all_the_old_answers.md#12-the-claim-about-proofs)
has its own assumptions about translations and deductions. It is not a premise
of this audit. No Lean result for an older membership relation is imported as a
proof of this one.

The earliest point requiring a foundational justification is the passage from
being able to form and compare each supplied finite expression to the logic used
about the entire domain of expressions. The later point that demonstrably blocks
the set axioms is the simultaneous choice of the three properties in §8.2.
Settling the first question would still leave the second. Neither result
identifies a missing axiom of space.
