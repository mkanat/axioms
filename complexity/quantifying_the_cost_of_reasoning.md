# Quantifying the Cost of Reasoning

## Abstract

We present a framework for quantitative reasoning about the complexity of any
problem presented to any conscious observer or computational system. We lay out
a set of axiomatic actions that observers can perform (grounded in fundamental
pre-geometric theories) and then use constructs similar to standard complexity
theory to describe functions for how many actions and how much space are
involved in performing a given reasoning task.

## 1. Axioms

Let $\mathcal{O}$ denote an observer. We adopt six observer axioms summarized
below.
[Space, §2 (Axioms 1–5)](../space/relational_foundations_of_space.md#2-the-five-primitive-axioms)
·
[Observable Time, §2.2 (Axioms 6–7)](../time/relational_foundations_of_observable_time.md#22-variation-and-rule-governed-creation)

1. **Pre-geometric ground.** $\mathcal{O}$ starts without background space,
   energy, mass, or metric time.
2. **Creation.** $\mathcal{O}$ can create new entities.
3. **Distinguishability.** Each creation is distinct from every other.
   $\mathcal{O}$ knows the identities of the creations it is given.
4. **Comparative dissimilarity.** $\mathcal{O}$ can ask whether two differences
   are equal or whether the first is less than the second.
5. **Dissimilarity at creation.** $\mathcal{O}$ chooses how each new difference
   ranks among all old and new differences, allowing ties and preserving the old
   order and ties.
   - The comparisons in Axiom 4 and the rankings in Axiom 5 obey the same
     consistency conditions.
     [Space, §2.1](../space/relational_foundations_of_space.md#21-consistency-conditions-on-axioms-4-and-5)
6. **Variation.** $\mathcal{O}$ can change a difference between two creations.

<!-- TODO: Do we need destruction? It would require exact evaluation of differences. -->

<!-- NOTE to coding agents: DO NOT TOUCH THESE DEFINITIONS unless a human authorizes it. -->

## 2. Definitions

### 2.1 Configuration

A **configuration** is the combination of:

1. A set of creations.
2. The ordering of differences between all pairs in that set of creations. Two
   differences may be tied.

### 2.2 Goal

A **goal** states what must be true of a configuration. It may specify either or
both of the following:

1. How many creations a configuration contains.
2. The total preorder of how differences between pairs of those creations
   compare.

A goal must be **statically observable**, meaning that the observer can
determine whether it holds by inspecting only the current configuration.

### 2.3 Task

A **task** is a combination of a pre-existing configuration and a goal.

### 2.4 Action

An **action** is a single use of a capability the axioms give the observer.

- **Compare two differences** by asking whether they are equal or whether the
  first is less than the second (Axiom 4).
- **Create an entity** and choose how each new difference ranks among all old
  and new differences, preserving the old order and ties (Axioms 2 and 5). This
  choice fixes what each comparison would answer if asked. (Inspecting any of
  these two differences is still a separate action.)
- **Change a difference** between two existing creations (Axiom 6).

### 2.5 Procedure

A **procedure** is a sequence of steps the observer agrees to perform. Each step
is an action or one of three special instructions.

1. "stop" -- end the procedure
2. "goto" -- return to a previous step of the procedure
3. "if" -- use the result of a difference comparison. If the answer is yes,
   perform the immediately following step. Otherwise, skip that step.

<!-- TODO: Demonstrate Turing completeness of the observer. -->

<!-- TODO: Demonstrate that the observer can build a computer that is itself Turing-complete. -->

### 2.6 Run

A **run** is the observer performing the steps of a procedure one time.

### 2.7 Accomplishable Tasks

A task is **accomplishable** if it is possible to specify a procedure that
accomplishes the goal of the task.

### 2.8 Peak Space

**Peak space** is the largest number of entities present at once across a run.
The starting configuration counts too.

Examples:

- An observer starts with three entities and keeps comparing their differences
  forever. Exactly three entities are present at every stage, so the run's peak
  space is three.
- An observer starts with three entities and creates two more. The run's peak
  space is five.
- Suppose a creation moves back and forth infinitely often. At each return, the
  observer creates a new creation. The run's peak space is unbounded.

### 2.9 Action counts

**Action counts** are the counts of each action the observer actually performs
during a run. Each type of action is counted separately.

1. **Differences**: The number of times the observer had to compare two
   differences. Count each comparison used by an "if" instruction once. Any
   comparisons required to verify reaching the goal can also count, but only if
   that verification is part of the task.
2. **Creations**: The number of times the observer created a new entity. Each
   creation counts as a single action, even though it sets differences.
   Differences are not automatically made "known" to the observer through
   creation, they must still be inspected separately as a separate action if any
   decision is to be made based on them.
3. **Variations**: The number of times the difference between two creations is
   changed. Note that in order to specify such a change, difference comparisons
   are required, which are counted separately. Also note that changing the
   difference does not automatically make the observer "know" the new difference
   comparisons. It must newly compare any differences after the change in order
   to know them.

Note that unlike traditional complexity theory, we do _not_ group all of these
different actions into a single concept called "time."

### 2.10 Family of Tasks

A **family of tasks** is a collection of tasks. To specify a family, list its
members or give a rule for membership.

#### Example of a Family of Listed Tasks

Consider a family with two tasks.

1. Start with one creation. The goal is exactly two.
2. Start with two creations. The goal is exactly three.

#### Example of a Family Specified by a Rule

1. **Configurations**: All finite starting configurations.
2. **Goal**: Exactly one more creation than the starting count.

In other words, for each finite starting configuration, include the task whose
goal is exactly one more creation than the starting count.

### 2.11 Algorithm

An **algorithm** is a single procedure that can successfully reach the goal of
each of a family of tasks.

### 2.12 Cost Functions

The **cost functions** of an algorithm are mechanisms that give the action
counts and peak space for each task in the algorithm's family.

<!-- END PROTECTED DEFINITIONS -->

## 3. Determining the cost functions of an algorithm

Given an algorithm, how do we determine its cost functions?

### 3.1 Minimum and maximum costs

To start with, let's figure out the minimum and maximum costs for a single,
simple algorithm.

Let's take this family of tasks:

- **Configuration**: Three creations. (All legal difference preorders are
  allowed.)
- **Goal**: Create one more creation if and only if no two creations have the
  same difference.

Let's call the three differences $ab$, $bc$, and $ca$.

Now let's run a specific procedure:

1. `if` $ab=bc$, stop
2. `if` $bc=ca$, stop
3. `if` $ca=ab$, stop
4. Create an entity

We can easily see that the minimum action count is one comparison: the first
`if` is true and we stop. We can easily see that the maximum action count is
three difference comparisons and one creation.

Peak space is three when any two differences tie and four when all three
differences are distinct. The procedure never changes an existing difference.

### 3.2 Writing the cost functions

#### 3.2.1 Definitions of symbols

$E$ is the set of creations present at the start of a run.

$|E|$ is the number of creations in $E$.

$\preceq$ is the total preorder on pairs in $E$, where $ab\preceq cd$ means that
the difference $ab$ is less than or tied with the difference $cd$.

$K=(E,\preceq)$ denotes a starting configuration.

$A$ denotes the algorithm whose costs we are measuring.

$D_A$ is the difference-comparison cost function of algorithm $A$.

$D_A(K)$ is the number of difference comparisons $A$ makes when it starts from
$K$.

$C_A$ is the creation cost function of algorithm $A$.

$C_A(K)$ is the number of entities $A$ creates when it starts from $K$.

$V_A$ is the variation cost function of algorithm $A$.

$V_A(K)$ is the number of times $A$ changes a difference between existing
creations when it starts from $K$.

$S_A$ is the peak space function of algorithm $A$.

$S_A(K)$ is the peak space of a run of $A$ from $K$.

$[P]$ equals one if the statement $P$ is true in $K$ and zero otherwise.

#### 3.2.2 Table of results

For the algorithm in §3.1, the three creations $a,b,c$ are fixed, so we can
specify $K$ by giving the ordering of $ab$, $bc$, and $ca$.

- If $ab=bc<ca$, the first test succeeds, so $D_A(K)=1$.
- If $bc=ca<ab$, the first test fails and the second succeeds, so $D_A(K)=2$.

The table below gives the action counts and peak space for every starting
configuration, grouped by which differences are equal.

| Condition on $K$                       | $D_A(K)$ | $C_A(K)$ | $V_A(K)$ | $S_A(K)$ |
| -------------------------------------- | -------: | -------: | -------: | -------: |
| $ab=bc$ (including when all three tie) |        1 |        0 |        0 |        3 |
| Only $bc$ and $ca$ tie                 |        2 |        0 |        0 |        3 |
| Only $ca$ and $ab$ tie                 |        3 |        0 |        0 |        3 |
| All three differences are distinct     |        3 |        1 |        0 |        4 |

The last two cases take the same number of comparisons. The creation in the last
case accounts for the difference in peak space.

#### 3.2.3 Description of the cost functions

The observer always makes the first comparison. It makes the second if the first
finds no tie, and the third if neither of the first two finds a tie. Counting
one for each comparison the observer reaches gives

$$
D_A(K)=1+[ab\ne bc]+[ab\ne bc \text{ and } bc\ne ca].
$$

The observer creates one entity if all three comparisons find unequal
differences, so

$$
C_A(K)=[ab\ne bc \text{ and } bc\ne ca \text{ and } ca\ne ab].
$$

The procedure has no variation step, so for every starting configuration in this
family,

$$
V_A(K)=0.
$$

All three starting creations are present throughout the run. Peak space
increases by one exactly when the observer creates the fourth entity, so

$$
S_A(K)=|E|+C_A(K)=3+C_A(K).
$$
