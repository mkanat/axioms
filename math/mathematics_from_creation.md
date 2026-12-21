# Mathematics from Collections

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

_December 16, 2026_

## Abstract

Two distinct individual Entities suffice to form a numeral for any given natural
number. We use one individual as the starting expression and pair the other with
the expression in hand. We prove that different numerals never collapse under
the laws of Collection. Substitution and iteration give addition and
multiplication. If a third individual is present, a single Similarity question
compares two supplied numerals in every lawful arrangement.

The Observer forms each numeral in finitely many steps. The proofs may range
over infinitely many descriptions and all lawful ways of answering questions
about them. We use this freedom to ask which choices of representation matter.
We translate finite set theory into the numerals, prove a uniqueness theorem for
the translation and check which operations run on the line computer.

## 1. Can we count without creating more individuals?

Suppose A and B are here and distinct. Consider them together. Now consider A
together with the Collection just formed.

$$
B,\qquad (A,B),\qquad (A,(A,B)).
$$

How many individuals are there? Still two. What has increased is how many times
we have used the same rule in describing the participant in hand. We will call
the three expressions zero, one and two. To justify those names we have to show
that the distinction survives the laws of Collection. We also want to know
whether the Observer can ever detect it.

### 1.1 What we start with

We use [Space From Reason Alone](../space/space_from_reason_alone.md),
especially Collection, No Imaginary Points and Participation (§§7–8 and 26–28).
We must choose the roles A and B among individuals already present. A Collection
joins two distinct Entities. It may participate in a further Collection. The
order of its two members makes no difference, and members may share
constituents.

The roles can be supplied. From the empty stage or any lawful current stage, the
[continuation theorem](../space/formalized.md#34-proof-of-extension-while-preserving-earlier-answers-t8)
permits three successive creations preserving every earlier answer. The
[Lean proof](lean/ReasonProblem/Formation/Start.lean), `from_nothing` and
`from_any`, checks the distinctness of the introduced individuals and the
conclusions about writing and reading on the resulting stage. We use only the
first two roles to form the numerals.

Neither pairing creates an individual. In particular, the drawing of a
Collection as a midpoint supplies no individual there. With only A and B,
[no Similarity question is permissible](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Foundations/Questions.lean)
(`Ask.three`). Section 4 gives a separate test when a third individual is
available. Neither construction needs the order of Creation or a record of any
earlier universe.

### 1.2 What we use to reason

Sections 2 and 3 reason about whole families of answers. Section 3.3 singles out
a case in which the reasoning itself can be carried out by a finite test.
Section 4 gives finite instructions for arithmetic, with proofs applying to
every numeral. Sections 5 and 6 compare all the numerals with sets. Section 7
returns to programs. The set interpretation supplies no premise for the
arithmetic.

We use ordinary logic, including equality and structural induction on finite
expressions, in the proof. The distinction matters. We can derive the criterion
for equality of numerals while already relying on substitution of equals in that
derivation. Similarly, the proof ranges over expressions. Every particular
construction uses just the expressions actually formed.

## 2. What is the object of a question?

Suppose $x$ is a description and $q$ is one of the questions we have chosen.
First suppose there is exactly one correct answer $a(x,q)$. Write $A(x)$ for the
row of answers as $q$ varies.

**Definition.** The object described by $x$, relative to these questions, is the
row $A(x)$. Only rows attained by some description count. Two descriptions give
the same object precisely when every answer agrees.

The row may be used in a proof even when no construction could write it all
down. One question with a different answer suffices to distinguish two rows.

### 2.1 Is this choice forced?

**Theorem 1.** Suppose an arbitrary record $K(x)$ must allow a subsequent answer
to any one of our questions. It suffices exactly when

$$
K(x)=K(y)\quad\Longrightarrow\quad A(x)=A(y).
$$

In that case there is a unique map from the realized records to the objects that
sends $K(x)$ to $A(x)$. If the record also merges every pair that the questions
cannot distinguish, this map is a bijection.

_Proof._ A common record can give only one answer to the same subsequent
question. Conversely take any description of the record and use its row. The
implication ensures that the choice makes no difference. Since every record in
the domain arose from a description, the map is forced everywhere. The reverse
implication makes it injective. Every realized row has a preimage. $\square$

This is the sense in which the object is forced. The choice of what to ask
remains ours. The result concerns sufficiency of information. It provides no
time bound or even an algorithm for recovering a row.

There is a direct way to state the conclusion about maps. Relate a record $m$ to
a result $z$ when some description gives both $m$ and $z$. This relation is the
**graph** of the proposed map. The displayed implication is exactly what makes
the graph give one and only one result at each attained record. With the reverse
implication the same is true in the other direction. A witness to attainment
suffices in each case. We never need to select representatives for every record
at once. Rows agree when they agree on each question.

[Graphs on attained records](lean/ReasonProblem/Foundations/Objects.lean),
`graph` and `canonical` ·
[Agreement at each question](lean/ReasonProblem/Foundations/Problems.lean),
`fixed`. Requiring a total answer function on unused records as well would
require an answer there too. The comparison `Objects.least` supplies a nonempty
answer type for that purpose.

### 2.2 When is a rule an operation?

Suppose a rule $F$ takes descriptions in a list of roles indexed by $I$. The
result can itself be a row. The rule gives a unique operation on the objects
precisely when

$$
(\forall i\in I,\ A(x_i)=A(y_i))\quad\Longrightarrow\quad F(x)=F(y).
$$

For necessity, apply the alleged operation to equal inputs. For sufficiency,
choose descriptions for the input objects and apply $F$. The displayed condition
makes every such choice give the same answer. For arbitrary $I$ this argument
uses choice in the proof.

For finitely many roles there is a direct proof. Take a supplied row in each
role, with evidence that an input there exists. Fill the roles one at a time.
With no roles there is nothing to fill. At each new role take one such input.
Apply $F$. The test guarantees that any two resulting lists give the same value.
Conversely, if this rule defines a unique result, apply it to two lists
realizing the same rows.

Why the qualification about arbitrary roles? Take a relation $D(i,y)$ with at
least one $y$ for each $i$. Allow descriptions $(i,y)$ satisfying it. The only
question asks for $i$. Give role $i$ the row answering $i$. Even to exhibit
**one list of representatives** for all these rows would select a $y$ for every
$i$ simultaneously. This remains true when $F$ always gives the same result.
This proves a requirement on that method of choosing descriptions. It does not
say that a constant result itself requires those choices.

For an example of failure, suppose we could designate a member of an anonymous
pair by a rule respecting both regrouping and exchange of the two labels.
Interchanging the two members preserves the pair and fixes neither choice. We
will use the test for operations again for subtraction.

[Direct proofs](lean/ReasonProblem/Foundations/Objects.lean), `operation`,
`representatives`, `realized` and `anonymous`. The proof of `realized` compares
actual runs on equivalent inputs.

For the corresponding statements with ordinary functions and equality of
functions, see [Objects](lean/ReasonProblem/Objects.lean), especially `factor`,
`operation`, `canonical` and `least`.

### 2.3 Why a goal can be more general than an object

Suppose request 0 accepts only _no_, request 1 accepts either answer and request
2 accepts only _yes_. We can forget the distinction between 0 and 1. We can
instead forget the distinction between 1 and 2. We cannot forget both. Equality
would be transitive.

This counterexample is checked in `overlap`. For a multiple-answer problem the
general test is whether **all** the requests kept together admit a common answer
to each question. The
[problem paper](the_requirements_of_a_mathematical_problem.md) proves that test
and gives an example with actual Similarity decisions.

## 3. What makes a conclusion necessary?

In one possible situation a statement has a truth value. To ask whether a record
already settles the statement, take all situations still compatible with that
record. Write $R\vdash P$ when every such situation satisfies $P$. We require a
possible situation before treating this as knowledge about a construction. With
no possibilities left, the implication is vacuous.

If the situations are lawful completions of a partial record of Similarity
decisions, questions are restricted to the permissible ones. We can also apply
the definition to the simpler case of assignments of yes and no to letters.

### 3.1 A definition, an extra choice and a theorem

Add a field $v$ subject to a condition $D(w,v)$ about the old situation $w$.
What changes?

- Every old conclusion is preserved, and no new conclusion in the old vocabulary
  follows, exactly when each old possibility admits at least one value. Here the
  old vocabulary allows every predicate on situations.
- Exactly one possible value per old possibility means the field defines a
  function of the old data.
- Several values leave a choice. Excluding an old possibility imposes a
  restriction. A theorem about the old data already holds throughout the old
  possibilities.

For the first assertion, project away the new field. If a possibility has been
lost, the old predicate “there is an admissible value for this field” holds
after the restriction and failed before it. For the second, assemble the unique
values. Conversely, if two values work at a situation, changing a proposed
function there gives another.

The assembly as a single function here uses choice in the surrounding
mathematics. The graph test uses only existence and uniqueness for the
particular data in hand.
[Lean proof](lean/ReasonProblem/Foundations/Records.lean), `definition`.

Designating A in an anonymous pair is a choice. Once A is designated, the other
member B is determined.

### 3.2 Reasoning with an incomplete record

Assuming $P$ in addition to $R$ and concluding $Q$ is equivalent to concluding
$P\Rightarrow Q$ from $R$. Concluding a universal statement is equivalent to
concluding its instance for every value in the specified domain.

There is a subtlety with “or.” A record may force that a particular answer is
yes or no without forcing either answer. In fact, for **every** pair of
predicates the rule

$$
R\vdash P\lor Q\quad\Longrightarrow\quad
(R\vdash P)\ \lor\ (R\vdash Q)
$$

holds exactly when at most one possibility remains. If two remain, take the
predicate that singles out one of them and its negation. If at most one remains,
a disjunction valid there has a branch valid throughout the record.

This last characterization uses classical reasoning about arbitrary
possibilities. For a consistent record on written alternatives whose equality we
can decide, take an actual possibility. One side holds there. If all
possibilities agree, the same side holds throughout. Conversely a test for
agreement with any one possibility has a definite answer in each case. If the
displayed rule holds, its affirmative answer at that possibility forces
agreement everywhere. Even without an equality test, any single question that
gives different definite replies in two possible cases refutes the rule. See
`split` and `difference` in
[Records](lean/ReasonProblem/Foundations/Records.lean).

### 3.3 When can we supply a finite proof?

For finite formulas built from yes-or-no letters by negation and conjunction,
use the following proof rules.

1. Read a letter already answered on the present branch.
2. Reverse the answer to a negated formula. Combine two proved answers by the
   truth table for conjunction.
3. Try both answers to a letter. If the two branches prove the same answer to
   the same formula, discharge the trial.

**Theorem 2.** There is a proof from the empty record of a specified answer
exactly when every assignment gives that answer.

_Proof._ Follow any assignment through a purported proof. Each rule preserves
correctness along the branch it selects. Conversely, list the letters in the
formula and split on that finite list. At each leaf, compute the formula from
the answers on the branch. The hypothesis gives the same result at every leaf,
so all trials discharge. To check whether a finite premise $P$ entails $Q$,
prove the negation of $P\land\neg Q$. $\square$

[Consequence](lean/ReasonProblem/Consequence.lean) checks the semantic results
in `conservative`, `definition_rule` and `branch`, and the proof rules in
`sound`, `complete` and `follows`. The completeness theorem quantifies over
Boolean assignments. Applying it to a more restricted class of situations
requires accounting for those restrictions. It does not establish that classical
reasoning itself follows from the space axioms.

In the direct version we identify letters by the numeral descriptions below. To
recognize another occurrence of a letter compare its writing. The proofs of
`sound` and `readable` work with these finite decisions.
[Records](lean/ReasonProblem/Foundations/Records.lean), `letters` and `follows`,
supplies the comparison for every letter explicitly. Generalizing to arbitrary
letter types in `complete` uses classical equality in the proof.

_Proof From Reason Alone_, §§2.2–2.3, studies what a finite record of Similarity
answers forces and how to certify it. Our Boolean example illustrates proof by
cases. The distinction between a true consequence and the availability of finite
evidence for it returns in
[What Changes at Infinity?](what_changes_at_infinity.md).

## 4. Arithmetic on two individuals

### 4.1 What is a successor?

Start with B. Given a numeral $x$ already in hand, form $(A,x)$. These are the
only two clauses of our notation. We call the first numeral zero and the second
rule successor. We write A first by convention. We claim neither a successor for
an arbitrary Entity nor a preferred ordering of individuals.

Why can this rule always be applied? Use the
[space paper's contributions](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Foundations/Shares.lean)
in the proof. B contributes fully to itself and nothing to A. At each pairing
with A its contribution to the result is halved. Thus every numeral has a
strictly positive contribution from B and differs from A. This checks the
distinctness condition **before** each use of Collection. Only A and B ever
contribute.

A pairing with A has B contribution at most one half, so it cannot give B. If
two such pairings agree in all contributions, cancel the common half from A and
double the remainder. The two inputs agree. Repeating this argument on the
finite expressions shows that two numerals agree precisely when their prescribed
expressions agree. No comparison of points was made. See
[Numerals](lean/ReasonProblem/Numerals.lean), `contribution`, `legal`, `fresh`,
`cancel` and `unique`.

#### 4.1.1 Can we check this without already having numbers?

The space paper also gives
[identity by regrouping](../space/formalized.md#8-formation-and-domain). We can
make the preceding argument directly for this version. Start with **writing**.
The two kinds of numeral writing are the single reference B and the instruction
to pair with A. At this point they are only proposed instructions. Each branch
of a finite description can be read before we know whether it is legal.

The
[calculation on these spellings](why_induction_works.md#5-a-general-claim-about-addition)
uses substitution and iteration. It gives the arithmetic of §4.2 on the writing
alone. For a fraction use two spellings, the second giving one less than its
denominator. Compare fractions by cross multiplication. This is the
[finite calculation](analysis_by_finite_requests.md#12-how-do-we-compare-ratios)
used later for approximation. None of its rules requires that different
spellings already name different participants.

Assign A zero and B one in this calculation. At a branch use half the sum. A
repeated reference leaves the value unchanged and interchanging two references
preserves the sum. For four entries, either of the two regroupings gives a
quarter of the sum of all four. Hence every permitted replacement in a
description preserves its value. In each case the replacement uses the same
leaves, so even the intermediate descriptions require no assignment for another
individual.

It follows as above that every pairing is legal. Each step strictly reduces a
positive value. Equal values after one step on each of two inputs require equal
input values by cancellation. Thus the very same finite writing gives distinct
participants under the regrouping rules. Here the fractions are a test in the
proof. No fraction was taken as a starting object.

[Half the sum](lean/ReasonProblem/Formation/Mean.lean) ·
[Invariance](lean/ReasonProblem/Formation/Regroup.lean), `preserves` ·
[Legality and identity](lean/ReasonProblem/Formation/Numeral.lean), `usable`,
`exact` and `represented`. These proofs pass the strict audit without Lean
natural numbers, real numbers or axiom dependencies.

### 4.2 What can we do with a description?

Choose an initial result and an update. Give B the initial result. At a pairing
apply the update to the result for the inner numeral. Following the expression
defines a function. Any two functions satisfying these clauses agree at B, and
agreement at the inner numeral implies agreement at the pairing. This proves
uniqueness by structural induction (`recursion`).

For addition, replace the sole B in the description of $x$ with $y$. For
example, adding one to two gives

$$
(A,(A,B))\quad\longmapsto\quad (A,(A,(A,B))).
$$

For multiplication start at B and apply the instruction “add $y$” once for each
pairing in $x$. Both rules build legal numerals (`addition` and
`multiplication`). They operate on supplied descriptions. Collection provides no
instruction to open an arbitrary participant and inspect its constituents.

To compare with familiar arithmetic, count the pairings in the prescribed
expression. This gives a bijection onto the ordinary natural numbers. Starting
at B and wrapping that many times gives its inverse. The rules just proved take
zero, successor, addition and multiplication to the usual operations, by
induction on the expression. See [Current](lean/ReasonProblem/Current.lean),
`standard`, `standard_next`, `standard_plus` and `standard_times`. The two
labels in that file stand for roles. Theorems `present` and `exact_names` check
substitution of any two distinct current individuals.

### 4.3 Can we read the answer by Similarity?

Let C be a third individual already present. Take two numerals $x,y$ on the same
A and B. Even when they agree, we can compare them. Write $J(p,q)$ for the act
of forming $(p,q)$. Form

$$
\begin{aligned}
L &= J(J(x,A),A), & R &= J(J(y,A),B),\\
P &= J(J(A,R),C), & U &= J(J(L,R),C),\\
V &= J(J(A,J(A,B)),C).
\end{aligned}
$$

Ask whether P is more similar to U or V, allowing a tie.

| Answer | Number represented by $x$ relative to $y$ |
| ------ | ----------------------------------------- |
| U      | Greater                                   |
| Tie    | Equal                                     |
| V      | Smaller                                   |

_Proof._ Let $u,v$ be the respective contributions of B to $x,y$. Both are
positive and at most one. In L and R the contributions are $u/4$ and $1/2+v/4$.
In particular L and R differ. The inner pairings with A have positive B
contribution and at most one half, so their results differ from both A and B.
Each final pairing introduces C into an expression using only A and B. This
checks every pairing.

P, U and V each have C contribution one half. Their B contributions are

$$
1/8+v/16,\qquad 1/8+v/16+u/16,\qquad 1/8.
$$

These distinguish the participants. Choose C from P, B from U and A from V to
check Participation. In any representation given by the space theorem, the C
contributions cancel in both differences. The distances from P to U and V are
respectively $u/16$ and $v/16$ times the same positive distance between A and B.
Each additional pairing halves the contribution, so the smaller distance selects
the larger numeral. $\square$

The Observer uses none of these distances or fractions. Lean represents the
three possible answers by the two weak directions of the same comparison. A tie
satisfies both. The construction requires the displayed Collections and one
question on them. This counts the final question only. It gives no unit cost to
preparing its arguments or resolving nested comparisons. See
[NumeralQuestion](lean/ReasonProblem/NumeralQuestion.lean), `make`,
`legal_question`, `distances` and `compare`.

Suppose we have a participant promised to be a numeral, with no description. Use
B as the first trial. On a tie we have a matching expression. Otherwise pair the
trial with A and repeat. Each trial is legal and exactly one trial ties
(`search`). The promise gives termination. Without C this procedure cannot even
ask its first question.

We can also drop the promise that the input is a numeral. The
[endpoint test](../computation/reading_and_writing_collections.md#23-can-we-recognize-a-numeral-without-its-description)
takes a reference made from A and B, including either individual. It first
excludes A by a legal Similarity question. If the reference passes, one pairing
and a finite read either give the numeral or show that there is none.

### 4.4 Where did induction enter?

For any starting value and update, induction for every predicate holds exactly
when every value is reachable by finitely many updates. For necessity use
reachability itself as the predicate. For sufficiency induct on the steps. An
injective update missing the starting value would not suffice. Adjoin a separate
chain indexed by the integers and advance one step on either chain. The added
chain is unreachable. See [Generation](lean/ReasonProblem/Generation.lean),
`induction_iff` and `extra_chain`.

Our numeral notation excludes such an extra chain by definition. Induction on
numerals follows from induction on finite expressions in the proof. This
argument does not derive the latter principle from Collection.

## 5. Can these numerals also describe sets?

An ordinary membership question has different rules from Collection. Repeating a
member changes no membership answer. Pairing A with $(A,B)$ does change the
contributions. We can nevertheless interpret the former questions using the
arithmetic we have just obtained.

### 5.1 A name for every finite selection

Use a numeral as a name. Read its value $a$ in binary, with the units position
numbered 0. Say $x$ belongs to $a$ when position $x$ is on. Write $M(a)$ for the
finite selection of positions that are on. In the other direction give a finite
selection $S$ the name

$$
\operatorname{pack}(S)=\sum_{i\in S}2^i.
$$

This is
[Ackermann's interpretation](https://projecteuclid.org/journals/notre-dame-journal-of-formal-logic/volume-48/issue-4/On-Interpretations-of-Arithmetic-and-Set-Theory/10.1305/ndjfl/1193667707.pdf).
Binary notation is convenient for the proof. The Observer gains no primitive
operation for reading a digit of a numeral.

The two rules are inverse. Each selected position occurs only once, so adding
its power of two causes no carry. Conversely, summing the powers of two at the
occupied positions recovers the number. Moreover,

$$
x\in M(a)\quad\Longrightarrow\quad x<2^x\leq a.
$$

Every membership question therefore refers back to a smaller code whenever its
answer is yes. The [Lean proofs](lean/ReasonProblem/FiniteSets.lean) are
`unpack`, `repack` and `smaller`.

![Four numerals on A and B, with arrows to the codes of their set members.](figures/membership.svg)

Read the diagram from left to right. Each arrow goes from a set name to the name
of a member. Zero names the empty set. Name 1 contains only 0. Name 2 contains
only 1. The two arrows from 3 represent the set
$\{\varnothing,\{\varnothing\}\}$. See
[`example_table`](lean/ReasonProblem/Collapse.lean).

Code 3 uses three pairings with A. Its two set members are codes 0 and 1. The
immediate constituents of the Collection are A and the numeral for 2. The arrows
show the interpreted membership answers.

### 5.2 Could an entirely different notation give different sets?

Imagine a diagram of vertices. An arrow from $v$ to $u$ says that $u$ is a
member of $v$. Write $D(v)$ for the finite selection of vertices at the ends of
its outgoing arrows. We require the relation to be well-founded, so we can
reason about a vertex once we have proved the claim for all its members. For a
finite diagram this amounts to excluding cycles.

**Theorem 3.** There is a unique assignment $f$ of names obeying

$$
M(f(v))=\{f(u)\mid u\in D(v)\}.
$$

It distinguishes every pair of vertices exactly when different vertices have
different selections of members. If, in addition, every finite selection of
vertices occurs, the assignment is a bijection onto all the numerals. It is the
unique isomorphism preserving membership.

_Proof._ Compute $f(v)$ by applying $\operatorname{pack}$ to the names already
assigned to its members. Well-founded recursion supplies the assignment.
Induction gives uniqueness, since equal assignments on the members give the same
selection of names.

Equal selections plainly receive equal names. In the other direction suppose $D$
is injective. Prove by induction on $v$ that any vertex $w$ with $f(w)=f(v)$
equals $v$. For every member of $v$ there is a member of $w$ with the same name,
and conversely. The induction hypothesis at the member of $v$ makes each such
match an equality. Hence $D(v)=D(w)$, as required.

Finally take any name $a$. By induction its members have preimages. Choose one
for each member. There is a vertex with precisely that finite selection of
members, hence with name $a$. Every isomorphism must satisfy the displayed
equation, so uniqueness follows. $\square$

The last assertion concerns a system with every finite selection available,
considered in the proof. An individual finite diagram need not contain all those
selections. [Collapse](lean/ReasonProblem/Collapse.lean) checks `collapse`,
`faithful` and `categorical`. The theorem `instance_laws` verifies the
hypotheses for our own system. The recursion is a version of the
[Mostowski collapse](https://isa-afp.org/entries/Mostowski_Collapse.html).

### 5.3 Can all these names occur together?

**Theorem 4.** Given any two distinct current individuals, every finite
well-founded diagram with distinct selections of members can be named by
distinct participants on those individuals. The interpreted membership answers
recover exactly the arrows.

_Proof._ Assign the codes of Theorem 3. For each vertex take the numeral with
that code on the chosen A and B. Section 4 proves that every pairing is legal
and distinct codes remain distinct. Reading the codes recovers the equation in
Theorem 3. In a finite diagram there are only finitely many expressions to form.
$\square$

[PresentDiagram](lean/ReasonProblem/PresentDiagram.lean), `diagram`, proves the
naming and membership assertions even for a well-founded diagram with finitely
many members per vertex. Only the finite case lets us form all the names in one
finite construction.

## 6. Which laws of sets follow?

Here we ask which names exist. The proof can use an arbitrary predicate to
specify a finite selection and apply $\operatorname{pack}$ to it. That still
leaves the Observer the problem of deciding which names to keep. In this section
$x\in a$ abbreviates $x\in M(a)$.

| Law                   | Reason                                                                                       |
| --------------------- | -------------------------------------------------------------------------------------------- |
| Extensionality        | Identical membership answers reconstruct the same name.                                      |
| Empty set and pairing | Use no positions, or positions $a$ and $b$, allowing them to agree.                          |
| Union                 | Take the positions of the members of all members.                                            |
| Power set             | Take the names of all subselections of $M(a)$.                                               |
| Separation            | Keep each $x\in a$ for which the predicate holds.                                            |
| Replacement           | For a relation giving one value per member, take the selection of values.                    |
| Foundation            | A nonempty set has a least numerical member. None of its members can be in the original set. |
| Set induction         | Assuming the result for the members suffices, by strong induction on the name.               |

The finite selections in these arguments belong to our reasoning. To check power
set in detail, the proposed result has members $\operatorname{pack}(T)$ for all
$T\subseteq M(a)$. If $b$ has only members of $a$, take $T=M(b)$. Then
$\operatorname{pack}(T)=b$, so we have missed no internal subset. The converse
follows by unpacking.

### 6.1 Relations, functions and choices

Use the ordered pair $\{\{x\},\{x,y\}\}$. Equality of two such sets forces both
first entries and both second entries to agree, even when the two entries
coincide. A finite selection of these pairs records a relation. For a function
on a set, collect the pair of each argument and its unique value. Membership in
the resulting graph recovers exactly that value.

For a set of nonempty sets, take the least numerical member of each and collect
the graph. This proves the choice assertion for every family that is itself a
set here. A different naming scheme can change which function the proof picks
without changing the existence of a choice function.

[FiniteSets](lean/ReasonProblem/FiniteSets.lean) checks these laws, including
`separation` and `replacement` for arbitrary predicates and functional relations
in the proof language, `ordered_eq`, `graph` and `finite_choice`.

### 6.2 Where are the ordinary numbers inside these sets?

Let $v_0$ be the empty set. Form $v_{n+1}$ by adding $v_n$ to its own members.
Then $v_n$ contains exactly $v_0,\ldots,v_{n-1}$. Each addition is new because
no set contains itself. Thus $v_n$ has $n$ members, and $v_i\in v_j$ exactly
when $i<j$.

The first four names of these numbers are 0, 1, 3 and 11. The name 3 in the
diagram represents the ordinal two. This is why we must distinguish the code
from the number of members. See [Collapse](lean/ReasonProblem/Collapse.lean),
`size_numeral`, `ordinal_order` and `all_members`.

Can we take the set of all these numbers? Suppose a set contained zero and was
closed under the operation $x\mapsto x\cup\{x\}$. Take its largest numerical
member. Closure would supply a still larger member. This proves the negation of
the set-theoretic axiom of Infinity in this interpretation (`no_infinity`). No
bound on the depth of numerals was used.

## 7. Can we actually do any of this?

Suppose the name of a set is available as an input number in the format used by
[Computation on a Line](../computation/). How do we answer “Does it contain
$i$?”

Divide the name by $2^i$, discarding the remainder. Take the remainder of that
quotient on division by two. For our example 3, the answers at positions 0, 1
and 2 are 1, 1 and 0. All these steps can be expressed by primitive recursion.

Here is a more general construction. Suppose $L(a)$ is a primitive recursive
bound and $T(a,i)$ is a primitive recursive test. To construct exactly the set
of $i<L(a)$ passing the test, start with zero. For each position below the
bound, add $2^i$ if the test succeeds. The running sum after each step is the
code for the selected positions so far. This proves a uniform rule for
constructing a set from such a bound and test.

- For a pair, add the two powers once each, counting a repeated entry only once.
- For union, every candidate is smaller than the input code $a$. Try each $b<a$
  and test whether $b$ belongs to $a$ and the candidate belongs to $b$.
- For power set, a subset code $b$ is at most $a$ because its sum uses only
  terms of the sum for $a$. Try each $b\leq a$ and reject it if any $i<b$
  belongs to $b$ and fails to belong to $a$.

A bounded search is another finite sum or test of the same kind. This proves
primitive recursiveness even for the power set operation. The resulting numbers
can be enormous.

**Theorem 5.** One fixed book of instructions on the line supports membership,
pairing, union and power set. For each operation there is a program selected
before the numerical input. The result relation of the book gives exactly the
specified output.

[Effective](lean/ReasonProblem/Effective.lean) proves the bounds, tests and
construction above. [Line](lean/ReasonProblem/Line.lean), `on_line`, applies the
[universality theorem](../computation/lean/ReasonComputation/Universal.lean) to
them. The two-input operations use the numerical pairing convention of the
interpreter. This application uses the computation paper's geometry, prepared
input and designated words. We have given neither a least cost nor a free
translation of a Collection into those words.

The distinction matters for separation. If a predicate is arbitrary, the
selected subset still has a name in the proof. To execute the construction we
need a way to decide the predicate on the relevant inputs.

## 8. What was necessary?

We chose two roles and a rule for forming Collections. The laws guarantee that
the rule remains legal and that the resulting numerals stay distinct. With a
third individual they also guarantee a comparison, independently of the
Similarity decisions among those individuals. No location, previous universe or
initial set of numbers is an input to the construction.

We chose a further interpretation to describe ordinary membership. Under the
structural conditions of Theorem 3 the resulting membership system is unique up
to a unique renaming. The arithmetic applies whether we adopt that
interpretation or leave it aside.

We can name any particular natural number as a set. We can prove a statement
about every one of them. We cannot form a set of all of them in the system just
constructed. How much does allowing the second of these activities already give
us? That is the subject of
[What Changes at Infinity?](what_changes_at_infinity.md).

### 8.1 Prior work and scope

The account of consequence is semantic, in the sense discussed in
[Logical Consequence](https://plato.stanford.edu/entries/logical-consequence/).
The proof by cases uses the ordinary Boolean truth tables. The
[counting note](counting.md) relates the arithmetic to Frege, Dedekind and
finite automata.

[Kaye and Wong](https://projecteuclid.org/journals/notre-dame-journal-of-formal-logic/volume-48/issue-4/On-Interpretations-of-Arithmetic-and-Set-Theory/10.1305/ndjfl/1193667707.pdf)
give formal interpretations between arithmetic and finite set theory and explain
the importance of set induction. Other formal developments include
[Hereditarily Finite Sets](https://isa-afp.org/entries/HereditarilyFinite.html).
Our claims are about a particular interpretation, its uniqueness under the
stated structural conditions, its realization on current individuals and its
connection to the line computer. We do not claim a new discovery of the
classical encodings or a syntactic equivalence of formal theories.

[Lean verification and dependency audit](lean/README.md)
