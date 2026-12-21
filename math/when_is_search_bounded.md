# When Is Search Bounded?

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

_December 17, 2026_

## Abstract

Suppose that a search finishes on every input consistent with a finite record.
Must there be a bound on how many Similarity questions it asks? To answer this
for **every** search on the same inputs it suffices to examine just the searches
in one axiom, Stability. For each starting question there must be a bound, valid
on all those inputs, on how far that particular search has to go.

The same bounds solve a consistency problem. Infinitely many proposed answers
can fail to fit together even when every finite selection fits. We give a
necessary and sufficient addition to the finite tests. In the course of the
proof we show how a Stability trial supplies a common question on which two
distinct individuals disagree.

_Construction and proof._ The Stability search in §1 and its use in §5.2 require
only finite instructions on existing individuals. All existence and uniformity
arguments use reasoning over whole families of possible answers, including
infinite ones. Sections 2–4 are entirely in that proof setting. Section 5
distinguishes a comparison strategy specified in the proof from an instruction
the Observer can execute. No step of a construction may use infinite reasoning
to choose what to do.

## 1. One search for each question

Take a permissible question with subject $A$ and alternatives $X,Y$. These can
themselves be Collections. If $A$ does not strictly favor $X$, stop. Otherwise
try

$$
T_0=A,\qquad T_{k+1}=(T_k,Y).
$$

Stop when $A$ strictly favors $X$ over $T_k$ at a permissible positive trial.

This is a **finite construction** in the sense of
[the space formalization, §5](../space/formalized.md#5-records-and-consistency).
Each pairing is legal. $T_k$ retains a positive fraction of the difference
between $A$ and $Y$ in their contributions, so it differs from $Y$. Check
Participation before each comparison. In particular $T_k$ might be $X$. The
check uses the current finite expressions. One can skip an illegal trial or ask
the original question again and ignore the answer. We will use the second
version when counting questions. Stability guarantees a success if the initial
preference requires one.

Switch now to **proof over all possible answers**. Fix a finite stock of labels.
A complete system gives a lawful answer to every permissible question on their
finite expressions. Fix a family $C$ of such systems. For example, take all
completions of a given finite record. The input to the search supplies answers
as requested. The proof ranges over every way those answers could fit together.

Write $B(q,n)$ for this condition on a system, where $q$ is the ordered question
above. If $A$ strictly favors $X$ over $Y$, a permissible trial succeeds for
some $1\le k\le n$. We call the Stability bounds **uniform on $C$** when

$$
\forall q\ \exists n\ \forall s\in C,\qquad B(q,n)\text{ holds in }s.
$$

For a single system this always holds. Even in one system with at least three
individuals, moving the existential quantifier all the way to the front makes
the assertion false. We prove this in §3.

[Lean definition and existence for one system](lean/ReasonProblem/Possibility/Consistency.lean),
`By` and `has_bound` ·
[Uniformity](lean/ReasonProblem/Possibility/Uniformity.lean), `Uniform`

## 2. Which answers can settle together?

This section uses **infinite reasoning in the proof**. Suppose we give a
sequence of complete systems on the same labels. For each question suppose that,
from some index on, the answer stays the same. The index may depend on the
question. Do the resulting answers constitute a complete system?

### 2.1 Two tests for Separation

Take distinct individuals $i,j$ and at least three labels. Fix a Collection $U$
with every label in its support. Such a participant can be made by successively
pairing in the labels. Consider the two subjects

$$
P=(i,U),\qquad Q=(j,U).
$$

Balance says $P$ ties $i$ with $U$, and $Q$ ties $j$ with $U$. **Replace $i$ by
$j$ in the first pair of alternatives, and $j$ by $i$ in the second.** At least
one subject must now strictly favor $U$.

All four questions are permissible. Each subject has full support, differs from
each individual, and differs from $U$ since the corresponding individual differs
from $U$. The subject and $U$ can supply any two distinct representatives other
than the individual in the question.

_Proof._ Use the
[space representation theorem](../space/formalized.md#26-proof-of-the-forward-representation-t1)
in each system. Write $d$ for distances of marks in the proof. If $P$ weakly
favors $j$ over $U$, the midpoint identity for squared distances gives

$$
d(i,j)^2+d(j,U)^2\le d(i,U)^2.
$$

The other weak preference gives the same inequality with $i,j$ exchanged. Adding
forces $d(i,j)=0$, contrary to injectivity. This argument includes the case
where the mark of $U$ coincides with an individual's mark. $\square$

Once the two answers settle, one of those strict preferences persists. Suppose,
exchanging $i,j$ if necessary, that $P$ strictly favors $U$ over $j$. We still
need to ask $i$ and $j$ the **same** question and get different answers.

Suppose the settled answers satisfy Stability. Take a successful trial $k$ for
that strict preference and put $t=2^{-k}$. In every sufficiently late system,

$$
d(P,i)=d(P,U)<(1-t)d(P,j).
$$

By the triangle inequality $t\,d(P,j)<d(i,j)$. Start with $P$ and pair it with
$i$ repeatedly, $k+1$ times, to get $X$. Do the same starting from $P$ with $j$
to get $Y$. The same two expressions work in every such system. Indeed,

$$
d(i,X)=\tfrac{t}{2}d(P,i)<\tfrac12 d(i,j),\qquad
d(j,Y)=\tfrac{t}{2}d(P,j)<\tfrac12 d(i,j).
$$

Thus $i$ favors $X$ and $j$ favors $Y$. The two alternatives are distinct and
both retain full support, so both questions are permissible. These opposite
answers persist in the settled system. This proves Separation using Stability of
the settled answers and Separation in the original systems.

[Lean proof](lean/ReasonProblem/Possibility/Separation.lean), `tests`,
`from_drawing`, `all_drawings` and `Settles.separation_of_tests`

### 2.2 The one remaining test

**Theorem 1.** The settled answers are lawful exactly when, for each strict
preference among them, **one fixed permissible positive trial** succeeds in
every sufficiently late system.

_Proof._ For each instance of a law involving only finitely many questions, go
far enough for those answers to have settled. This gives the domain rule,
totality, transitivity, agreement and Balance. For Affinity, include the pair of
permissible questions witnessing that the members are distinguishable. Once
Stability holds, §2.1 gives Separation.

If a trial succeeds in the settled answers, its success holds from some index
on. Conversely, if it succeeds from some index on, it succeeds in the settled
answers. These two implications give exactly Stability. $\square$

[Lean proof](lean/ReasonProblem/Possibility/Completion.lean), `Settles.law` and
`Settles.stability` ·
[Criterion](lean/ReasonProblem/Possibility/Separation.lean),
`Settles.complete_iff`

## 3. What can go wrong?

We continue in the **proof setting**. Two different orders of quantification can
fail.

### 3.1 One question across many systems

On the three individuals $A,X,Y$, require that $A$ strictly favor $X$ over $Y$.
For each positive $k$ require also that trial $k$ fail. Every finite part works.
For example, mark $A$ at 0, $Y$ at 1 and $X$ at

$$
-\left(1-\tfrac34\,2^{-m}\right).
$$

There are exactly $m$ failures before the first success, as proved in
[What Changes at Infinity?](what_changes_at_infinity.md#11-why-every-run-ends).
The converse representation theorem supplies a complete system for each drawing.
For every fixed question both weak directions eventually settle. Indeed, every
difference of two marks is affine in $2^{-m}$, so comparing their squares needs
just the eventual sign of a polynomial of degree at most two. Equivalently one
can take the signs of the two affine factors, as in the
[sign proof](lean/ReasonProblem/LineTests.lean), `left_sign` and `settles`.

The starting preference persists. Every fixed trial eventually fails. Stability
therefore fails in the settled answers. In particular the failure of finite
satisfiability to guarantee consistency already occurs on three labels. With
fewer labels Participation permits no comparisons.

### 3.2 Many questions in one system

Fix instead any one complete system with at least three individuals. Pick
distinct $A,Y$ and a proposed bound $n$. In a representing drawing there is a
full participant $X$ whose distance from $A$ lies strictly between

$$
(1-2^{-n})\,d(A,Y)\quad\text{and}\quad d(A,Y).
$$

To see this, first take a dyadic share of the way from $A$ to $Y$ strictly
inside the interval, then mix in a sufficiently small positive share of a full
participant. The strict inequalities persist. This uses the space lemma
[`between_full`](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Representation/Recovery.lean).
Full support makes the original question permissible. Every trial through $n$
has distance from $A$ at most the lower endpoint. None succeeds.

Thus the order “for each question, some bound” matters even when there is no
uncertainty at all about the input system.

[Lean proofs of both examples](lean/ReasonProblem/Possibility/Examples.lean),
`Escaping.finitely`, `Escaping.never`, `Escaping.settles`, `Escaping.unstable`
and `no_constant`

## 4. Infinitely many requirements

This section uses **infinite reasoning throughout**. A requirement has **finite
evidence of failure** if, whenever it fails in a complete system, some finite
list of answers there implies its failure in every system with those answers.
Each prescribed answer and each finite record has this property. The list can
depend on the system. There need be no program for finding it. This is the
definition of observability applied to failure in
[§2.1 of the earlier paper](what_changes_at_infinity.md).

**Theorem 2.** Take any family of requirements with finite evidence of failure.
One complete system meets them all if and only if we can assign a natural number
$b(q)$ to each ordered permissible question so that the following holds.

For **every** finite list of requirements and **every** finite list of questions
there is a complete system meeting those requirements and satisfying $B(q,b(q))$
for all the listed questions.

The assignment is fixed before either list is chosen. If we prescribe the
assignment in advance, this same test is equivalent to joint satisfaction with
those very bounds.

_Proof._ A joint solution supplies all the finite solutions. For each strict
preference take the first successful index and use zero when the preference does
not hold. If the bounds were prescribed, use the prescribed ones.

Conversely, regard the bound conditions as additional requirements. Call a
partial choice of answers viable if we can still meet any finite list of the
combined requirements while keeping those choices.

There are countably many permissible questions, since the labels are finite and
each expression is finite. Consider both orders. For the next weak direction,
retain yes if that choice is viable. Otherwise retain no. If neither worked,
there would be one finite list defeating yes and one defeating no. Their union
would defeat the choices already made.

The proof may ask whether **all finite lists** still work. This is precisely
where confusing proof with construction would give the Observer an unjustified
operation.

For each finite prefix take a complete system preserving it. Every weak
direction settles to the chosen value. More is true. Given any finite part of
this table and any finite list of requirements, we can realize both together by
going to a prefix that covers that part and using viability there.

Take any strict preference in the table. Include its question and all the
permissible trials through $b(q)$ in the finite part, and require $B(q,b(q))$. A
success in that finite realization is already a success in the table. Theorem 1
now gives a complete system. A failed original requirement would have finite
evidence. Realize that evidence together with the requirement itself to get a
contradiction. $\square$

For a family of prescribed answers, once a finite list and the bounds on its
listed questions are given, each extra bound can be checked by finite case
analysis on answers through that depth. This reduces each instance to the
[finite record test](../space/formalized.md#29-proof-of-the-finite-record-test-t3).
The theorem does not give an algorithm that finds the assignment or checks
infinitely many instances.

[Choice of answers](lean/ReasonProblem/Possibility/Selection.lean), `split` and
`select` ·
[Proof of Theorem 2](lean/ReasonProblem/Possibility/Consistency.lean), `passes`,
`fixed_bounds` and `consistent_iff` ·
[Space records](lean/ReasonProblem/Possibility/Records.lean), `records`

## 5. How long can a search take?

### 5.1 A finite cover

We first reason **over all possible systems**. Say $C$ has the finite cover
property if whenever some family of observable statements covers $C$, some
finite part of that family already covers $C$. To cover $C$ means that at each
member at least one of the statements holds.

**Theorem 3.** The following are equivalent.

1. $C$ has the finite cover property.
2. Exclusion from $C$ has finite evidence and Stability bounds are uniform on
   $C$.

_Proof._ Suppose first we have finite covers. For a system $t$ outside $C$, the
statements “the answer to $q$ differs from that in $t$” cover $C$ as $q$ varies.
A finite subcover gives finite evidence excluding $t$. For each fixed $q$, the
statements $B(q,n)$ also cover $C$ as $n$ varies. A success or the failure of
the initial premise gives finite evidence. Taking the largest of finitely many
indices suffices, with zero for the empty family.

Conversely, suppose observable statements cover $C$ and no finite selection
does. Require membership in $C$ and failure of every covering statement. Each of
these requirements has finite evidence of failure. Any finite list holds
somewhere in $C$, where the uniform bounds also hold. Theorem 2 gives one system
in $C$ missing the entire cover. This is impossible. $\square$

[Lean proof](lean/ReasonProblem/Possibility/Uniformity.lean), `cover_iff`

### 5.2 A bound for every terminating strategy

A comparison strategy starts in a fixed state. It either returns an answer or
asks a permissible question and chooses its next state from the reply. For the
following **proof** we allow arbitrary specifications of this choice, including
ones with no finite description. We count only Similarity questions. A
construction also has to perform the work of specifying, forming and checking
each question in finitely many steps.

**Theorem 4.** The conditions of Theorem 3 are equivalent to the following
assertion about $C$.

Every comparison strategy that finishes on every member of $C$ has a finite
bound on its number of questions throughout $C$. The bound can depend on the
strategy.

_Proof._ When a run finishes with exactly $k$ questions, its answers suffice to
repeat the run. Thus the statements “finishes in exactly $k$ questions” are
observable and cover $C$. A finite subcover gives a bound.

For the converse, first return to the **finite instructions** of §1. Use the
version asking one question for every trial, counting a repeated initial
question at an illegal trial. The search finishes everywhere. A uniform bound on
its questions therefore bounds a successful index whenever the premise holds.
Apply this separately for each starting question. This part uses no infinite
specification.

One more argument in the **proof setting** handles arbitrary families $C$. Fix a
complete system $t$ outside $C$. Enumerate the permissible questions and stop at
the first reply differing from the reply of $t$. Every member of $C$ gives a
disagreement. By hypothesis the strategy has a uniform bound, so an initial
finite list of replies of $t$ excludes it from $C$. If $C$ is empty the empty
list suffices. The comparison with $t$ can use its entire table in specifying
the strategy. We have given no instruction to construct or consult such a table.
$\square$

[Runs and replay](lean/ReasonProblem/Possibility/Strategies.lean), `counts`,
`Ends.replay` and `FiniteCover.runs` ·
[Both searches](lean/ReasonProblem/Possibility/Bounds.lean), `seek`, `success`,
`BoundedRuns.closed` and `runs_iff`

### 5.3 What this says about a finite record

For the completions of an ordinary finite record, exclusion already has finite
evidence. One failed entry suffices. We may therefore omit the search against a
whole external table. **If any terminating strategy on those inputs has
unbounded question count, one of the finitely specified Stability searches
already has unbounded question count.** Conversely, a bound for each such search
suffices for every terminating strategy, even one whose specification uses
arbitrary reasoning.

This distinguishes a property of a run from a lower bound for a task. The
Stability search could simply return _yes_ on success. Under its premise the
same answer is available immediately. A lower bound against **all** ways to
solve a particular task requires a further argument, as the
[parity example](what_changes_at_infinity.md) illustrates.

[Specialization to finite records](lean/ReasonProblem/Possibility/Records.lean),
`excludes` and `runs` ·
[Lean project and audit](lean/README.md#when-is-search-bounded)
