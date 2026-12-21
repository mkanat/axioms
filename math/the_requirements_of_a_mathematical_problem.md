# The Requirements of a Mathematical Problem

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

_December 16, 2026_

## Abstract

Which differences between inputs does a mathematical problem force us to
preserve? If a problem has several correct answers, it can be safe to forget the
difference between any two inputs and impossible to forget the difference among
three. We characterize the groups of inputs that can share a result, and show
that these groups determine exactly which ways of retaining information suffice.
The characterization survives redundant ways of writing the inputs, requests and
results.

We apply it to two problems. In a family of configurations of individuals, the
number of distinctions we keep determines a sharp trade-off between changes to
specified Similarity answers and the number of additional individuals. For the
greatest common divisor, the possible second operands determine exactly what
must survive the loss of the first.

This paper reasons throughout about what a goal requires. In a proof we can
range over all inputs, all lawful answers and even infinite families of
requests. Each construction by the Observer must finish in finitely many steps.
Here we ask what every such construction must preserve. We can establish that a
satisfactory result exists without giving instructions to reach it.

## 1. Which one did I mean?

Three individuals $X_1,X_2,X_3$ each favor B over A. I select one of the three.
For the selected individual I want either of two things.

- It now favors A over B.
- There is a new individual halfway between it and B.

You can change at most one of the three original answers, and you can add at
most one individual.

Suppose you remember that I selected either $X_1$ or $X_2$, but you can't
remember which. Can you still give me what I want?

![In the second configuration X₁ favors A and the new individual H is halfway between B and X₂.](figures/two_cases.svg)

_Figure 1. One result satisfies the request for $X_1$ and the request for
$X_2$._

Yes. The result in Figure 1 will do. The same argument works for any pair. So
which two of my possible choices must you distinguish?

**No particular two.**

Yet you cannot forget my choice completely. At most one individual can have
changed its answer. A single new individual cannot be halfway between B and two
different individuals. No permitted result works for all three choices.

This example has a further peculiarity. For any one choice, neither changing an
answer nor adding an individual is compulsory on its own. If we have to give one
result that works for two choices, **both** are compulsory.

We can prove all of this before we decide what a memory is made of, how we can
read it or how we can bring about either configuration.

## 2. What is a mathematical problem?

### 2.1 What is given and what is required?

In [Space From Reason Alone](../space/space_from_reason_alone.md) the Observer
can distinguish individuals and make decisions about Similarity. Write
$\sigma(X;A,B)$ for the question of whether X favors A, favors B or is tied. The
letters designate roles. They give no extra qualities to the individuals.

In Figure 1 we specified an initial configuration, a selection and a condition
on the result. We didn't give a list of all the ways the result would be allowed
to differ from the drawing. For example, nothing in the request required the new
individual to lie to the right of B. There is no such direction in the request.

Describe a problem by which results would count as correct in each case. We will
find it useful to allow some of the case to be specified later. Write

$$
P(x,q,y)
$$

when $y$ is a permitted result for the first input $x$ and the later request
$q$. The possible requests form a set $Q$. If everything is given at once, take
$Q$ to have a single member. If a particular request is excluded by a promise on
$x$, allow every result for that pair. A required case with no permitted result
is impossible. As in the count below, suppose that there is at least one
possible result in the vocabulary, whether or not a particular request permits
it. This matters if we require answers even at unused states.

The tests below concern what the goal requires. We first give their meaning in
ordinary mathematics. We also prove the versions that use only finite writing
and the logical steps on supplied evidence. The distinction affects both the
exclusion of alternatives and the selection of answers.

In the example $x$ is the selection, there is no further request, and $y$ is a
complete final configuration with its designated roles. For GCD we will take $x$
to be the first number, $q$ the second and $y$ their greatest common divisor.
Describing when an answer is correct does not give the Observer an operation for
finding it.

### 2.2 What has to be true?

A fact is required in a given case if it holds in every permitted result. To
test whether it is required,
[exclude it](https://github.com/mkanat/axioms/blob/cc68cdc2bd099eec7611b75e07a91655b5590533/math/lean/ReasonProblem/Requirements.lean#L151-L154)
and ask whether any permitted result remains. Establish existence of a result
first. Otherwise every statement about all the results would be vacuous.

For a family of facts that make sense both before and after, we can also require
that specified facts remain unchanged. For example, we could require that the
three answers about A and B all stay the same.

A
[necessary change](https://github.com/mkanat/axioms/blob/cc68cdc2bd099eec7611b75e07a91655b5590533/math/lean/ReasonProblem/Requirements.lean#L139-L149)
has a useful general form. If requiring every fact in a set to stay fixed leaves
no solution, then every solution changes at least one fact in that set, and
conversely. We may be able to say this without naming any single fact that must
change.

Return to Figure 1. For the selected $X_i$, keep fixed both its original
preference for B and the original number of individuals. The first condition
excludes the first alternative. The second excludes a new witness, since all the
original individuals must remain. Thus the two facts cannot both stay fixed.
Section 4 proves that either one can stay fixed on its own.

A change to the truth of a statement need not correspond to one decision. Moving
one individual can alter many answers. A relationship required by the goal may
also follow from what was given and cost no action to establish.

### 2.3 When does exclusion give an answer?

Suppose no permitted result refutes $F$. For each permitted result we can refute
the denial of $F$. When $F$ is a yes-or-no test on the result, run the test. A
negative reply is impossible. This justifies an affirmative reply. Similarly,
given finitely many such tests, if they cannot all pass, a scan finds an actual
failure. The [finite proof](lean/ReasonProblem/Foundations/Facts.lean) covers
every finite list of roles, including the empty one.

For arbitrary statements the converse from exclusion to assertion is as strong
as double-negation elimination. Indeed take just one permitted result and let
the fact in question be an arbitrary statement independent of the result.
Conversely, double-negation elimination gives the assertion for each permitted
result. The [Lean proof](lean/ReasonProblem/Foundations/Records.lean),
`exclude`, `unrestricted` and `for_tests`, checks both claims. The unrestricted
version in §2.2 belongs to the classical comparison.

### 2.4 When has a distinction been lost?

Suppose the first input is no longer available. Call everything that can still
influence the answer the **retained state**. Include the current configuration,
control choices and any remaining access to the input. If two pages of
instructions lead to different continuations, remembering which page we are on
can itself keep a distinction alive.

If the retained state is $m$ and the later request is $q$, the remainder of the
computation has just those two things to go on. The initial input can matter
only through $m$. If we let the procedure consult the original input again, we
have changed this condition.

We count states by how many different possibilities there are. Four states could
be distinguished by two binary answers or by one choice among four designated
roles. Four states do not mean four individuals.

## 3. Which inputs can share a state?

### 3.1 One result for a group

Call a set $S$ of first inputs **compatible** if for each later request there is
one result that works for the whole set.

$$
\operatorname{Compatible}_P(S)
\quad\Longleftrightarrow\quad
\forall q\in Q\ \exists y\ \forall x\in S,\quad P(x,q,y).
$$

The order matters. We can use different results for different later requests.
For a particular request we must choose a result without learning anything else
about which member of $S$ we started with.

**Theorem 1.** Let $h(x)$ be what we keep. There exists a way to answer every
later request from $h(x)$ precisely when
[each group given the same state is compatible](https://github.com/mkanat/axioms/blob/cc68cdc2bd099eec7611b75e07a91655b5590533/math/lean/ReasonProblem/Requirements.lean#L23-L37).

If we can answer from the state, use that answer for the whole group.
Conversely, choose one common result for each group and each request. These
choices give a function of the state and request alone.

This is an existence proof. On an infinite family the function need not be
computable. Even in a finite example we have not paid for discovering the group,
building a table of results or reading an entry. This is the distinction between
proof and construction in
[Appendix A of the space paper](../space/space_from_reason_alone.md#appendix-a-how-do-i-get-thirds-in-a-single-dimension).

**Corollary.** At most $k$ distinguishable states suffice exactly when
[$k$ compatible groups cover the inputs](https://github.com/mkanat/axioms/blob/cc68cdc2bd099eec7611b75e07a91655b5590533/math/lean/ReasonProblem/Requirements.lean#L39-L48).
The groups can overlap. For each input pick one group containing it and retain
the group number. Going the other way, collect all the inputs giving each of the
$k$ states. Unused states may have empty groups. We take the set of possible
results to be nonempty.

### 3.2 What if the same input can leave several states?

Suppose a construction leaves some relationships unspecified. One input can then
produce several possible states. For each state, consider **all** the inputs
that could have left it.

Every required input must reach some state. Each reachable state must allow a
completion for every later request. Every possible completion must work for each
input that could have reached that state.
[Those conditions imply compatibility](https://github.com/mkanat/axioms/blob/cc68cdc2bd099eec7611b75e07a91655b5590533/math/lean/ReasonProblem/Requirements.lean#L164-L186)
of its whole group. The groups still cover the inputs.

Thus allowing multiple outcomes cannot lower the required number of states in
this setting. Conversely, a successful single choice is a special case of
[these conditions](https://github.com/mkanat/axioms/blob/cc68cdc2bd099eec7611b75e07a91655b5590533/math/lean/ReasonProblem/Requirements.lean#L188-L198).
A procedure that can return a wrong answer with some probability has a different
goal.

### 3.3 What does choosing a function require?

There is a version of Theorem 1 that involves no simultaneous choices. For a
reachable state $m$ and request $q$, permit **all** results that work for every
input that could have left $m$. By compatibility there is such a result.
Conversely, any correct completion relation that allows a result for every
reachable state and request gives compatibility there. A state that can never be
reached requires no answer. In particular this argument needs no default result.

Now require **one function** giving a result at every state and request. How
much more did we use in §3.1?

**Selection theorem.** The general passage from compatible groups to such a
function is equivalent to the following choice principle. For any relation
$D(i,y)$, if for every $i$ some $y$ satisfies it, a single function $f$ exists
with $D(i,f(i))$ for every $i$.

_Proof._ Apply the principle with index $(m,q)$ and with the requirement on $y$
just given. Conversely, take one input and one state. Let the later requests be
the indices $i$, and allow exactly the answers $y$ satisfying $D(i,y)$. The
compatibility premise says that every index has an answer. A single completion
function supplies the desired $f$. $\square$

For finitely many state and request roles the function conclusion follows
directly. With no roles the table is empty. When one role is added take one
answer there and extend the table for the earlier roles. Do this first for the
requests at each state, then for the states. The proof only establishes
existence when the given answers are themselves only proved to exist.
[Which Finite Selections Can We Make?](finite_membership.md#52-how-can-we-get-all-the-tables-from-one-program)
addresses the extra requirement for a uniform program.

[Compatibility for reachable states](lean/ReasonProblem/Foundations/Problems.lean),
`groups` and `row` ·
[Selection theorem](lean/ReasonProblem/Foundations/Choice.lean), `choice_iff`,
`one_iff` and `finite_uniform` ·
[Unused states](lean/ReasonProblem/Foundations/Facts.lean), `unused`.

### 3.4 When is one problem easier than another?

Suppose two problems begin with the same possible first inputs. They can have
different requests and entirely different kinds of result. We want to know
whether **every** way of retaining enough for one also retains enough for the
other.

**Theorem 2.** Suppose every required case of H has a solution.
[Every distinction sufficient for H is sufficient for P](https://github.com/mkanat/axioms/blob/cc68cdc2bd099eec7611b75e07a91655b5590533/math/lean/ReasonProblem/Requirements.lean#L50-L77)
if and only if every H-compatible group is P-compatible.

Sufficiency follows from Theorem 1. For necessity pick any H-compatible group.
Forget all distinctions within that group and keep every other input separately.
This works for H because all remaining groups are singletons with solutions. It
must therefore work for P. In particular the chosen group must be P-compatible.

We can also compare all ways of retaining information that allow multiple
possible states, using only reachable groups. To test a nonempty group, allow a
separate state for every input, and one extra state for all members of the
group. No decision about arbitrary group membership is needed in this proof. The
separate states work for H by its solvability, the extra state by compatibility.
Transfer to P gives P-compatibility of the group. The converse applies
compatibility at each reachable state.
[Lean proof](lean/ReasonProblem/Foundations/Problems.lean), `compare`.

The group test says more than the least number of states. Consider three inputs.
One question is whether the input is the first, another whether it is the last.
Either question needs two states. Remembering the answer to the first question
alone leaves the last two inputs together. It cannot settle the other question.

## 4. How much can we forget?

### 4.1 A family of legal configurations

Each configuration has finitely many individuals. For this proof we consider
answers to all permissible questions, with no bound on the nesting depth of
Collections. A drawing witnesses that the answers are possible.

Generalize Figure 1 to $n$ distinct individuals $X_i$ and two other individuals
A and B. Initially every $X_i$ strictly favors B. The selection of $i$ is
supplied separately. Only the retained state can convey the selection to whoever
has to produce the result.

All original individuals must still exist in the result. We allow at most $d$ of
the designated preferences to differ from their original answers, counting a tie
as a difference. We allow at most $c$ additional individuals. For the selected
$X_i$ require either a strict preference for A or a new individual at the
midpoint of B and $X_i$. The
[formal goal](https://github.com/mkanat/axioms/blob/cc68cdc2bd099eec7611b75e07a91655b5590533/math/lean/ReasonProblem/Stock.lean#L12-L35)
imposes no other restrictions on the final relationships beyond the space laws.

A midpoint here is specified by the two ties of
[the first line construction](../space/space_from_reason_alone.md#12-the-first-line).
For a proposed H they say that B and $X_i$ tie from H, and that H and the
Collection $(B,X_i)$ tie from B. The first tie by itself would allow a triangle.

### 4.2 How many requests can the same result satisfy?

**Lemma.**
[A group is compatible exactly when its size is at most $d+c$.](https://github.com/mkanat/axioms/blob/cc68cdc2bd099eec7611b75e07a91655b5590533/math/lean/ReasonProblem/Stock.lean#L166-L173)

In one result at most $d$ of the designated individuals can favor A. Each
remaining request needs a new midpoint witness. If the same H worked for two
different individuals, reflection of B in H would recover both. The
[uniqueness proof](https://github.com/mkanat/axioms/blob/cc68cdc2bd099eec7611b75e07a91655b5590533/math/lean/ReasonProblem/Stock.lean#L38-L46)
uses the representation theorem and works in every dimension. Thus at most $c$
more requests can be met. This gives the
[upper limit on the group](https://github.com/mkanat/axioms/blob/cc68cdc2bd099eec7611b75e07a91655b5590533/math/lean/ReasonProblem/Stock.lean#L48-L72),
even if the other relationships have been rearranged arbitrarily.

For the converse, choose up to $d$ members of the group to favor A, taking as
many as possible. At most $c$ remain. We must check that all the requested
relationships can hold together.

Use a drawing for the proof. Put A at $-2$, B at zero and initially put $X_i$ at
$2(n+2+i)$ for $i=0,\ldots,n-1$. These indices start at zero just for this
calculation. In the result use the negative of that position for each member
chosen to favor A. Leave the other positions alone. For each remaining member of
the group use one new individual at $n+2+i$.

All the new positions are between $n+2$ and $2n+1$. The positive old positions
start at $2n+4$. All positions are distinct, exactly the chosen preferences
change, and every new midpoint has the required two ties. The
[converse representation theorem](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Representation/Drawing.lean)
supplies legal systems for the
[initial case](https://github.com/mkanat/axioms/blob/cc68cdc2bd099eec7611b75e07a91655b5590533/math/lean/ReasonProblem/Stock.lean#L138-L142)
and the
[simultaneous result](https://github.com/mkanat/axioms/blob/cc68cdc2bd099eec7611b75e07a91655b5590533/math/lean/ReasonProblem/Stock.lean#L144-L164).
No dimension or coordinate is given to the Observer.

### 4.3 The exact relationship

**Theorem 3.** With $k$ distinguishable states, the
[necessary and sufficient condition](https://github.com/mkanat/axioms/blob/cc68cdc2bd099eec7611b75e07a91655b5590533/math/lean/ReasonProblem/Stock.lean#L177-L220)
for a choice of permitted results is

$$
\boxed{n\leq k(d+c).}
$$

Each state accounts for at most $d+c$ selections. Conversely, if the inequality
holds, arrange the roles in groups of at most $d+c$ and retain the group
containing the selection. The lemma supplies a common result for each group. If
$d+c=0$, a nonempty problem has no solution.

For twelve possible selections the trade-off is easy to see.

| States available | Least possible $d+c$ | One way to meet the limit                       |
| ---------------: | -------------------: | ----------------------------------------------- |
|                1 |                   12 | No changed answers and twelve new individuals   |
|                2 |                    6 | Three changed answers and three new individuals |
|                3 |                    4 | One changed answer and three new individuals    |
|                4 |                    3 | Three changed answers and no new individuals    |
|               12 |                    1 | One changed answer and no new individuals       |

The counts apply to each final configuration. We need not construct the results
for the unused groups. In the opening example $d=c=1$, so
[every pair works and the triple fails](https://github.com/mkanat/axioms/blob/cc68cdc2bd099eec7611b75e07a91655b5590533/math/lean/ReasonProblem/Stock.lean#L241-L247).
The same phenomenon persists for arbitrarily many inputs. Testing only pairs
would miss an arbitrarily large state requirement.

### 4.4 What follows for an algorithm?

Every correct procedure with the specified separation of stages obeys
[the lower bound](https://github.com/mkanat/axioms/blob/cc68cdc2bd099eec7611b75e07a91655b5590533/math/lean/ReasonProblem/Stock.lean#L228-L234),
even when several states can follow the same selection. If the only thing that
survives is a list of $r$ three-way answers, there are at most $3^r$ states. We
then have

$$
n\leq 3^r(d+c).
$$

The
[Lean statement](https://github.com/mkanat/axioms/blob/cc68cdc2bd099eec7611b75e07a91655b5590533/math/lean/ReasonProblem/Stock.lean#L236-L239)
specifies exactly what survives. If we can also inspect an altered
configuration, it belongs in the retained state. The displayed lower bound on
the answers alone would then need further justification.

The $d$ in this theorem counts differences in named answers. It does not count
the number of actions used to change them. The sufficiency proof establishes
possible results. It does not issue a single instruction for moving an
individual, nor does it introduce Change into the axioms of space.

## 5. Which requirements are invariant?

### 5.1 What survives a change of representation?

Suppose we write the first input in a different way. We can even allow many
different descriptions of the same input. We will do the same for requests and
results.

Let $i(u)$ be the first input described by $u$, $j(v)$ the request described by
$v$, and $a(w)$ the result described by $w$. Require that each input, request
and result have at least one description. In the new presentation correctness
means precisely

$$
P(i(u),j(v),a(w)).
$$

The three maps are separate. In particular the description of the later request
cannot depend on the forgotten input.

**Theorem 4.**
[A group of descriptions is compatible](https://github.com/mkanat/axioms/blob/cc68cdc2bd099eec7611b75e07a91655b5590533/math/lean/ReasonProblem/Requirements.lean#L101-L117)
exactly when the inputs they describe form a compatible group. The
[feasible numbers of states](https://github.com/mkanat/axioms/blob/cc68cdc2bd099eec7611b75e07a91655b5590533/math/lean/ReasonProblem/Requirements.lean#L119-L132)
are identical in the two presentations.

Given a common result in the original problem, choose any description of it. It
answers the described request for every description in the group. Conversely,
for each original request choose a description, obtain a common answer and
decode it. Now apply the cover test. We can take inverse images of groups in an
original cover, or images of groups in a cover of the descriptions. Surjectivity
ensures that we still cover all cases.

We can include requirements about which facts must stay the same. Read the facts
on the described inputs and results.
[This gives the same condition](https://github.com/mkanat/axioms/blob/cc68cdc2bd099eec7611b75e07a91655b5590533/math/lean/ReasonProblem/Requirements.lean#L156-L159)
as requiring preservation first and then changing the presentation. In
particular,
[the entire inequality of Theorem 3 survives](https://github.com/mkanat/axioms/blob/cc68cdc2bd099eec7611b75e07a91655b5590533/math/lean/ReasonProblem/Stock.lean#L222-L226)
under this change.

The theorem counts states, even when a state is expensive to compute or
describe. A redundant input might display the answer to an important question
immediately. Another presentation might require many reads to find it. And if
the later request can bring back part of the original input, the two
presentations may also differ in how much must be retained.

### 5.2 Which facts must we permit to change?

Suppose we can keep at most $k$ states. Pick a finite list of facts about the
inputs and results. Decide in advance which of those facts may change, leaving
all the others fixed. How many permissions are really necessary?

Call a set of facts a **minimal conflict** if requiring all of them to stay
fixed makes the problem impossible at $k$ states, but requiring any proper
subset of them to stay fixed is possible. Start with any impossible set and
[take a smallest impossible subset](https://github.com/mkanat/axioms/blob/f2045e74734e468b4db5bf8c00f4332e9410d16e/math/lean/ReasonProblem/Effects.lean#L10-L32).
This produces a minimal conflict. If the problem itself is impossible, the empty
set is already a conflict.

**Permission test.**
[A list of permissions suffices exactly when it includes at least one member of each minimal conflict.](https://github.com/mkanat/axioms/blob/f2045e74734e468b4db5bf8c00f4332e9410d16e/math/lean/ReasonProblem/Effects.lean#L35-L51)

If we missed a conflict we would have to keep all of its facts fixed.
Conversely, suppose the facts outside the permission list could not all stay
fixed. They would contain a minimal conflict missed by the list.

Return to the three preferences of Figure 1. Allow one new individual. This time
choose in advance which preferences may change instead of limiting the number
that change in any one result.

- **One state.** Any two preferences required to stay fixed are a conflict. Both
  individuals would need the one new midpoint witness in the same result.
  Keeping just one fixed is possible. We must therefore permit at least two of
  the three preferences to change.
- **Two states.** All three together are a conflict. Any two can stay fixed by
  putting their selections in different groups. The remaining selection can join
  either group if its preference may change. One permission suffices.
- **Three states.** We can use a different midpoint witness in each case. No
  preference needs permission to change.

The smallest sufficient permission list is called a minimum **hitting set** of
the conflicts. The same mathematical principle appears in
[Reiter's theory of diagnosis](https://doi.org/10.1016/0004-3702(87)90062-2).
Here we are choosing permissions across the entire family. Counting the facts
that actually differ in one result is a separate question. The
[conflicts themselves survive recoding](https://github.com/mkanat/axioms/blob/f2045e74734e468b4db5bf8c00f4332e9410d16e/math/lean/ReasonProblem/Effects.lean#L53-L59)
when we compare the same underlying facts.

## 6. What does GCD require?

### 6.1 When there is one correct answer

Suppose $f(x,q)$ is the unique answer for each pair. For each $x$, imagine a row
containing its answer for every possible $q$. Two inputs can share a state
[exactly when their rows agree](https://github.com/mkanat/axioms/blob/cc68cdc2bd099eec7611b75e07a91655b5590533/math/lean/ReasonProblem/Requirements.lean#L79-L96).
When the answers are unique, pairwise agreement within a group suffices. Equal
rows give a single coarsest grouping. When the rows differ, the request at a
differing entry forces a distinction.

We needn't write out a row. We need something which determines it.

### 6.2 The possible second operands

Here the proof uses ordinary arithmetic to compare the rows of infinitely many
possible inputs. We will count how many **different** rows they give.

Let the first number $x$ be any positive integer. It disappears. A second
positive integer $q$ will come from a specified finite set $S$. We must report
$\gcd(x,q)$. Before $x$ disappears, what do we need to keep?

Let $L$ be the least common multiple of the members of $S$. Use $L=1$ for the
empty set.

**Theorem 5.** Two first operands can share a state
[if and only if](https://github.com/mkanat/axioms/blob/cc68cdc2bd099eec7611b75e07a91655b5590533/math/lean/ReasonProblem/GCD.lean#L24-L44)

$$
\gcd(x,L)=\gcd(x',L).
$$

For sufficiency, every possible second operand divides $L$. Hence

$$
\gcd(\gcd(x,L),q)=\gcd(x,q).
$$

For necessity, pick any prime. Its exponent in $L$ is the largest exponent
occurring in any member of $S$. Pick a member that attains it. The exponent of
this prime in the answer to that request is exactly its exponent in $\gcd(x,L)$.
Agreement on all the answers therefore forces agreement on every such exponent.
For an empty set of requests all the rows agree and the proposed summary is
always one.

The proof uses factors to establish necessity. No operand is supplied factored.
Nor have we proved that the best algorithm first computes a GCD with $L$. Any
way of retaining data is sufficient
[exactly when it distinguishes unequal values of this summary](https://github.com/mkanat/axioms/blob/cc68cdc2bd099eec7611b75e07a91655b5590533/math/lean/ReasonProblem/GCD.lean#L46-L49).

### 6.3 Exactly how many states?

The summary is a divisor of $L$. Every positive divisor occurs, since we can
choose the divisor itself as the first input. If $\tau(L)$ counts the positive
divisors,
[the exact minimum](https://github.com/mkanat/axioms/blob/cc68cdc2bd099eec7611b75e07a91655b5590533/math/lean/ReasonProblem/GCD.lean#L72-L96)
is therefore

$$
k_{\min}=\tau(L).
$$

Suppose the second operand will be 6 or 10. Then $L=30$. Here are all the rows,
even though there is no upper limit on the first number.

| What we keep | Answer for 6 | Answer for 10 |
| -----------: | -----------: | ------------: |
|            1 |            1 |             1 |
|            2 |            2 |             2 |
|            3 |            3 |             1 |
|            5 |            1 |             5 |
|            6 |            6 |             2 |
|           10 |            2 |            10 |
|           15 |            3 |             5 |
|           30 |            6 |            10 |

For example, 14 and 22 can share a state. They give the same two answers. The
numbers 14 and 20 agree on the answer for 6, but the later request for 10
distinguishes them.
[Eight states suffice and seven fail.](https://github.com/mkanat/axioms/blob/cc68cdc2bd099eec7611b75e07a91655b5590533/math/lean/ReasonProblem/GCD.lean#L98-L106)

### 6.4 Which new requests cost no additional distinctions?

Tomorrow we might have to handle 15 as well. Do we need to retain anything else?
No. The least common multiple is still 30. In fact, even if we had kept **more**
than the minimum, we can answer a stronger question.

**Theorem 6.**
[Every way of retaining enough for a set T also retains enough for S](https://github.com/mkanat/axioms/blob/cc68cdc2bd099eec7611b75e07a91655b5590533/math/lean/ReasonProblem/GCD.lean#L51-L70)
if and only if

$$
\operatorname{lcm}(S)\mid\operatorname{lcm}(T).
$$

Write $L_S,L_T$ for the two least common multiples. If $L_S$ divides $L_T$,
taking the GCD with $L_S$ recovers the summary for S from the summary for T. If
divisibility fails, take $L_T$ and $L_T L_S$ as the two first inputs. They agree
for T. Their summaries for S are respectively $\gcd(L_T,L_S)$ and $L_S$, which
differ.

Thus adding 4 to the original set requires distinctions we could safely discard
before. And the single request 42 needs eight states too, but 42 and 30 do not
divide one another. Neither set of distinctions suffices for the other. This
conclusion concerns **every** way of storing the data.

If both numbers may range from 1 to the same limit, there is also a direct
argument. For $x<x'$ the request $q=x'$ gives different answers. That is the
[full retention result](../complexity/gcd/gcd_by_linear_comparisons.md#21-what-must-a-computation-remember).
The bounded domain matters. The divisor count above lets the first operand range
over all positive integers.

## 7. From a requirement to a lower bound

The problem tells us which results are acceptable. From this alone we can
exclude any procedure that would have to produce a common result for an
incompatible group. To turn that exclusion into a cost, we must show what the
proposed resource limit would force the procedure to forget or leave unchanged.

In §4 the obstruction was the limited number of requests any one final
configuration could satisfy. In §6 it was the possibility that a later request
would expose a lost difference. Neither argument inspected the internal steps of
an algorithm. Both specified exactly what remained available. Without the loss
of the first operand, the GCD argument imposes no separate requirement to store
a copy of it.

A useful way to check a proposed lower bound is to ask three questions.

1. Which cases would have to share a result under the proposed limit?
2. What does the goal rule out for that group?
3. Where did we use a property of a particular representation, operation or
   machine to infer the sharing?

The [algorithm paper](../complexity/algorithm/the_cost_of_an_algorithm.md)
counts the actions of producing results. The
[transfer theorem](../complexity/minimality/what_is_minimal_about_computation.md#3-how-much-of-the-translator-is-necessary)
asks when a cost bound follows from one set of operations to another. The test
here can sometimes avoid translating instructions altogether. It still requires
us to identify the same mathematical obligation in both settings.

## 8. Earlier work and proof checks

For a function, the count of distinct rows is the standard deterministic one-way
communication argument. See
[Mande and Sanyal, §2.5](https://eccc.weizmann.ac.il/report/2021/065/revision/1/download/#page=10).
For several permissible results we need sets of jointly compatible inputs. A
related use of such sets occurs in the hypergraph approach of
[Basu, Seo and Varshney](https://arxiv.org/pdf/2204.02586#page=4) to function
computation with a distortion limit. Here we count the states for a single exact
request without an input distribution. The GCD and configuration results apply
these ideas to their specific goals.

The [Lean project](lean/README.md) imports the space formalization and Mathlib.
Its proof links above identify the checked revision. The general results concern
relations, without geometric assumptions. Section 4 uses the space laws in both
directions. The proofs check the given goals against all legal results and
exhibit legal configurations attaining the limits. Section 6 uses ordinary
positive integers and checks the characterization for all finite sets of second
operands.

The formalization uses mathematical choice in existence arguments. It does not
give the Observer arbitrary choices of answers from an infinite table. Finding a
sufficient state by a finite construction and establishing the required
relationships from that state are separate problems.
