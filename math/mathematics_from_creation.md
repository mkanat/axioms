# Mathematics from Creation

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

_December 16, 2026_

## Abstract

How much mathematics can we do before we decide which of two things is more
similar to a third? We start with an empty stock of individual Entities and one
operation that adds a fresh individual. We distinguish what a question requires
us to remember from the choice of how to write it down.

Every finite well-founded membership diagram with distinct lists of members can
be represented along one lawful history of Creation. Every membership system in
which sets are well-founded, have finitely many members and realize each finite
selection exactly once is isomorphic to the resulting system by a unique map. We
prove the set laws, recover arithmetic and show how a fixed computer can test
membership and form pairs, unions and power sets.

The construction is relative to the logic of the proof. We identify the part
played by that logic, prove a completeness result for finite propositional
reasoning and locate the first obstruction to treating all the numbers as one
more set.

## 1. Which two?

The Observer creates A and then B. In another history the Observer creates C and
then D.

Are the results the same?

Ask how many individual Entities exist. Yes. Ask whether A was created. We would
first need an agreement about what the name A means across histories. Ask which
member of the final pair was created first. We can answer from the record. If
all we kept was the anonymous pair, interchanging its members preserves every
fact we kept and changes the answer.

There are three questions here. What constitutes an object? What can we
truthfully say about it? What can we do with it?

We will follow one example all the way through. We want the set whose members
are the empty set and the set containing just the empty set. Can we describe
this object without already being given a universe of sets? How many individuals
must exist for our description? Can a computer built from the axioms answer
membership questions about it?

### 1.1 What we start with

We use
[the formalization of Space From Reason Alone](../space/formalized.md#1-the-observer-and-a-stage-of-creation).
The Observer is outside the stock. Initially there are no individual Entities. A
Creation retains the individuals already present and adds one different from
each of them. A history consists of finitely many steps. There is no prescribed
bound. Old decisions must survive each extension.

First we forget all Similarity decisions. Later we check the forgotten condition
against the full laws. A stage in a history may serve as a name in our proof. We
have given the Observer no instruction to retrieve an earlier stage or to
measure the size of the present one.

### 1.2 What we use to reason

We reason about possible histories in ordinary mathematics. In particular we use
equality of descriptions, predicates, maps and induction on finite
constructions. Lean makes these commitments visible. There is a difference
between deriving equality **of numbers** and explaining why it is valid to
substitute equals in the argument that derives it.

We will mark a choice of interpretation as a definition and ask what follows
once we have made it. Our two principal results are uniqueness results. They let
us change the representation and ask exactly which conclusions survive.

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

For example, naming the individual created last fails this test for an anonymous
pair. There is no member fixed by every renaming. Counting the members passes.
We will use the test again to subtract numbers.

See [Objects](lean/ReasonProblem/Objects.lean), especially `factor`,
`operation`, `canonical` and `least`, and
[Counting](lean/ReasonProblem/Counting.lean), `no_selection`.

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

Choosing the first-created member from a full history is a definition.
Designating a member of an anonymous pair is an additional choice.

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
reasoning itself follows from Creation.

## 4. How many?

A history starts empty. Each step identifies the new stock with the old stock
and a single fresh position. Names can change. Call two histories equal in count
when their final stocks admit a one-to-one matching with nothing left over.

[Can We Count Before We Have Space?](counting.md) gives an independent test. Let
a finite register receive one signal per Creation, always applying the same
update. Two histories agree in count exactly when every such register, started
alike, ends alike. For the reverse direction, put a chain of waiting states in
front of a single accepting state, one for each step in the first history. The
next event after acceptance goes to a permanently rejecting state.

The register questions are now a concrete instance of Theorem 1.
[`count_object`](lean/ReasonProblem/Objects.lean) gives the unique bijection
between the realized counts and the rows of answers to register tests.

Zero is the empty history. A further Creation gives successor. If two enlarged
stocks match, undo the two last additions. When the two new individuals were
matched separately, match their former partners to each other. Hence successor
is injective. No successor is zero.

Induction on counts follows from induction on histories. Given an initial value
and any update rule, there is exactly one function on counts starting there and
obeying that rule at successor. Start at one count and iterate successor to add.
Start at zero and iterate addition to multiply. The results count disjoint roles
and ordered pairs of roles, respectively.

### 4.1 Why finite generation matters

For any proposed starting value and successor rule, induction for every
predicate holds exactly when every value can be reached from the start by
finitely many steps. For necessity, use reachability itself as the predicate.
Sufficiency follows by induction on the steps.

For a counterexample to using only local successor laws, put a separate chain
indexed by all the integers beside the ordinary natural numbers. Move forward
one step on whichever chain we are on. Successor is injective, zero has no
predecessor and every other element has a predecessor. Still, starting at zero
never gets us to the extra chain. The stipulated form of a creation history
excludes precisely this problem. See
[Generation](lean/ReasonProblem/Generation.lean), `induction_iff` and
`extra_chain`.

### 4.2 From counts to names

We now use the ordinary names $0,1,2,\ldots$ for the counts. The
[comparison theorem](lean/ReasonProblem/Counting.lean) `standard` is a bijection
preserving the starting value and these operations. In particular we can do
arithmetic on these names in the rest of the proof.

## 5. How do we make a set?

A set answers questions of the form “Is this a member?” Reordering an answer
sheet or recording a yes twice changes none of the answers. We want to be able
to ask about sets themselves as members. The empty set is the first such object.
Its answer is always no.

### 5.1 A name for every finite selection

Use a creation count as a name. Read a count $a$ in binary, with the units
position numbered 0. Say $x$ belongs to $a$ when position $x$ is on. Write
$M(a)$ for the finite selection of positions that are on. In the other direction
give a finite selection $S$ the name

$$
B(S)=\sum_{i\in S}2^i.
$$

This is
[Ackermann's interpretation](https://projecteuclid.org/journals/notre-dame-journal-of-formal-logic/volume-48/issue-4/On-Interpretations-of-Arithmetic-and-Set-Theory/10.1305/ndjfl/1193667707.pdf).
Binary notation is convenient for the proof. The Observer gains no primitive
operation for reading a digit of a stock.

The two rules are inverse. Each selected position occurs only once, so adding
its power of two causes no carry. Conversely, summing the powers of two at the
occupied positions recovers the number. Moreover,

$$
x\in M(a)\quad\Longrightarrow\quad x<2^x\leq a.
$$

Every membership question therefore refers back to an earlier count whenever its
answer is yes. The [Lean proofs](lean/ReasonProblem/FiniteSets.lean) are
`unpack`, `repack` and `smaller`.

![Four successive stages with the membership arrows from each code to its earlier members.](figures/membership.svg)

_Figure 1. Each arrow goes from a set name to the name of a member._

Read from left to right. Zero names the empty set. Name 1 contains only 0. Name
2 contains only 1. The two arrows from 3 give exactly the object we wanted,
$\{\varnothing,\{\varnothing\}\}$. See
[`example_table`](lean/ReasonProblem/Collapse.lean).

It contains two members. It took three Creations to reach the stage serving as
its name. These are different measurements. Neither gives a lower bound for
every possible representation. In particular, this idea of a set does not use
the space paper's operation of forming a Collection.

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
vertices occurs, the assignment is a bijection onto all the creation counts. It
is the unique isomorphism preserving membership.

_Proof._ Compute $f(v)$ by applying $B$ to the names already assigned to its
members. Well-founded recursion supplies the assignment. Induction gives
uniqueness, since equal assignments on the members give the same selection of
names.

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
considered across all possible stages. An individual finite diagram need not
contain all those selections. [Collapse](lean/ReasonProblem/Collapse.lean)
checks `collapse`, `faithful` and `categorical`. The theorem `instance_laws`
verifies the hypotheses for our own system. The recursion is a version of the
[Mostowski collapse](https://isa-afp.org/entries/Mostowski_Collapse.html).

### 5.3 Can all these names occur together?

**Theorem 4.** In every finite diagram satisfying the well-foundedness and
distinctness conditions, the vertices can be named at distinct stages along a
single history with lawful answers to all permissible Similarity questions. The
arrows are exactly the membership relation on those names.

_Proof._ Use Theorem 3. Take an upper bound on the finitely many resulting
names, using zero if there are none. Start at the empty stage. For each
successor use the space paper's
[continuation theorem](../space/lean/ReasonSpace/ReasonSpace/Creation.lean). It
supplies a new system preserving every old answer, including the answers about
old Collections. Retain the identifications of the names through each extension.
The path to the bound visits every required count and every member of every
visited name. $\square$

See [CountingSpace](lean/ReasonProblem/CountingSpace.lean) and
[Stages](lean/ReasonProblem/Stages.lean), `prefixes`, `one_history` and
`finite_diagram`. We have proved that the stages can coexist in one history. A
final stock need not tell us which Entity arrived at which stage.

## 6. Which laws of sets follow?

The answer is quite extensive. In each construction below, form the specified
finite selection of names and apply $B$. In this section $x\in a$ abbreviates
$x\in M(a)$.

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
set in detail, the proposed result has members $B(T)$ for all $T\subseteq M(a)$.
If $b$ has only members of $a$, take $T=M(b)$. Then $B(T)=b$, so we have missed
no internal subset. The converse follows by unpacking.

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

The first four names of these numbers are 0, 1, 3 and 11. The name 3 in Figure 1
represents the ordinal two. This is why we must distinguish the code from the
number of members. See [Collapse](lean/ReasonProblem/Collapse.lean),
`size_numeral`, `ordinal_order` and `all_members`.

Can we take the set of all these numbers? Suppose a set contained zero and was
closed under the operation $x\mapsto x\cup\{x\}$. Take its largest numerical
member. Closure would supply a still larger member. This proves the negation of
the set-theoretic axiom of Infinity in this interpretation (`no_infinity`). No
creation bound was used.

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
translation of an anonymous stock into those words.

The distinction matters for separation. If a predicate is arbitrary, the
selected subset still has a name in the proof. To execute the construction we
need a way to decide the predicate on the relevant inputs.

## 8. What was necessary?

The first choice was what to remember. Once we ask all the register questions of
Section 4, the resulting objects are exactly the natural numbers up to renaming.
Once we ask for well-founded membership, finite member lists and a unique object
for each finite selection, Theorem 3 forces the resulting universe up to a
unique renaming. The numerical coding and the particular line computer can both
be replaced without changing these conclusions.

The proof used finitely generated histories, the freedom to make another
Creation and the distinctness of the new individual. It also used ordinary
reasoning about all finite histories. Similarity enters when checking that the
histories remain possible under the full laws and when implementing the
operations.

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
stated structural conditions, its realization along lawful histories and its
connection to the line computer. We do not claim a new discovery of the
classical encodings or a syntactic equivalence of formal theories.

[Lean verification and dependency audit](lean/README.md)
