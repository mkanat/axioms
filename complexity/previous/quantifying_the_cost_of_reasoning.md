# Quantifying the Cost of Reasoning

Max Kanat-Alexander, with some assistance from GPT-Astra 6.2. December 2026

## Abstract

We present a framework for quantitative reasoning about the complexity of any
problem presented to any conscious observer or computational system. We lay out
a set of axiomatic actions that observers can perform (grounded in fundamental
pre-geometric theories) and then use constructs similar to standard complexity
theory to describe functions for how many actions and how much space are
involved in performing a given reasoning task.

## 1. Axioms

Let $\mathcal{O}$ denote an observer. We adopt the following six axioms.

<!-- DO NOT EDIT the wording of these six axioms without explicit authorization from the user. -->

- **Axiom 1 (Pre-Geometric Ground):** $\mathcal{O}$ possesses no background
  space, energy, mass, or time.

- **Axiom 2 (Creation):** $\mathcal{O}$ can posit entities. These entities have
  no meaning or qualities other than those the observer assigns them according
  to these axioms.

- **Axiom 3 (Distinguishability):** Every entity $\mathcal{O}$ creates is
  inherently distinct from every other entity it creates.

- **Axiom 4 (Comparative Dissimilarity):** Given two distinct pairs of entities
  $ab$ and $cd$, $\mathcal{O}$ can decide whether $a$ and $b$ are: (1) strictly
  less different from each other than $c$ and $d$ are, written $ab<cd$, or (2)
  equally different as $c$ and $d$, written $ab=cd$.

- **Axiom 5 (Dissimilarity at Creation):** When creating an entity,
  $\mathcal{O}$ chooses exactly how it is different from every existing entity.

- **Axiom 6 (Variation):** $\mathcal{O}$ can change the difference between two
  entities.

<!-- TODO: Do we need destruction? It would require exact evaluation of differences. -->

<!-- END PROTECTED AXIOMS -->

### 1.1 Identifying Entities

Entities have no inherent identity other than that $\mathcal{O}$ knows they are
not each other. When we use labels for them, that is purely a convenience for
the reader.

Imagine a universe that contains only an equilateral triangle: $ab=bc=ca$. In
such a universe, with only those three entities, there is no concept of
rotation, but for the sake of demonstration, imagine you rotated that triangle
120 degrees. You could not differentiate it from the triangle you had before you
rotated it. In other words, $a$, $b$, and $c$ are _distinguishable_ (you know
there are three separate points) but cannot be uniquely _identified_ (you can't
_talk about_ one specific point and say "that point").

In this paper, when we refer to an entity by a name such as $a$, we mean "one
distinct entity in the set of available entities." We know that it is not $b$,
but we don't know "which entity" it is unless we describe some mechanism of
giving it an identity. However, as long as we keep referring to it as $a$, we
mean "the same entity we referred to the first time as $a$."

On the other hand, if we know that $ab<bc<ca$ (a scalene triangle), we could
describe $a$ as “the entity shared by the pair with the least difference and the
pair with the greatest difference.” Those pairs are $ab$ and $ca$, and only $a$
belongs to both. This gives us a way to describe $a$, even if we still have to
make comparisons to find it.

Any time we refer to a _specific_ entity, we must describe _how_ we are
identifying it. Otherwise, all references to entities are assumed to mean "any
entity in the available set that is not the other named entities."

### 1.2 Consistency Conditions and Clarifications on Axioms

**Ordering**: All pairwise differences of entities form a **total preorder**.
This means that any two pairs are comparable, ties are allowed, and comparisons
are transitive. That is, if $ab<bc$ and $bc<cd$, then $ab<cd$.

**No Self-Comparison of Differences**: A single difference may not be compared
to itself, it may only be compared to another difference. However, two
differences may share an entity. For example, it is possible to compare $ab$ and
$bc$ even though they share $b$, because they are different pairs. However, it
is not possible to compare $ab$ to itself.

**Symmetry**: The order in which we write the names of entities in a pair makes
no difference. $ab$ and $ba$ denote the same pair.

**No Self-Comparison of Entities**: Entities have no expressible difference from
themselves. That is, the pair $aa$ cannot exist or be reasoned about.

**Memory**: The observer has no inherent "memory." The state of entities it has
created are all that exist. No previous or later states exist. All application
of Axioms 3 - 6 apply only to the existing state.

<!-- NOTE to coding agents: DO NOT EDIT THESE DEFINITIONS unless a human authorizes it. -->

## 2. Definitions

### 2.1 Configuration

A **configuration** is the combination of:

1. A set of entities.
2. The ordering of differences between all pairs in that set of entities. Two
   differences may be tied.

### 2.2 Goal

A **goal** states what must be true of a configuration. It may specify either or
both of the following:

1. How many entities a configuration contains.
2. The total preorder of how differences between pairs of those entities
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
- **Change a difference** between two existing entities (Axiom 6).

### 2.5 Procedure

A **procedure** is a sequence of steps the observer agrees to perform. Each step
is an action or one of three special instructions.

1. "stop" -- end the procedure
2. "goto" -- return to a previous step of the procedure
3. "if" -- use the result of a difference comparison. If the answer is yes,
   perform the immediately following step. Otherwise, skip that step. Note that
   the immediately following step _may_ be another if.

A procedure must include the steps required for the observer to identify the
entities it acts on. Otherwise, it is assumed that all references to entities
mean "select any available entity that is distinct from the other named
entities."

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
- Suppose an entity moves back and forth infinitely often. At each return, the
  observer creates a new entity. The run's peak space is unbounded.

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
3. **Variations**: The number of times the difference between two entities is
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

1. Start with one entity. The goal is exactly two.
2. Start with two entities. The goal is exactly three.

#### Example of a Family Specified by a Rule

1. **Configurations**: All finite starting configurations.
2. **Goal**: Exactly one more entity than the starting count.

In other words, for each finite starting configuration, include the task whose
goal is exactly one more entity than the starting count.

### 2.11 Algorithm

An **algorithm** is a single procedure that can successfully reach the goal of
each of a family of tasks.

### 2.12 Cost Functions

The **cost functions** of an algorithm are mechanisms that give the action
counts and peak space for each task in the algorithm's family.

<!-- END PROTECTED DEFINITIONS -->

## 3. Determining the cost functions of an algorithm (local analysis)

Given an algorithm, how do we determine its cost functions?

This is well-trodden ground. Knuth (1971, §1) called the study of how much work
one algorithm does on a given input _local analysis_. All we are doing, more or
less, is specifying what the "elementary operations" are for analysis. If you
are familiar with complexity theory, you may find most of this section to be
rather remedial. However, since we do have a specialized set of operations, it's
worth going over some worked examples for how standard algorithmic analysis
applies to our system, and establishing a standard notation we will use going
forward.

### 3.1 Minimum and maximum costs

To start with, let's figure out the minimum and maximum costs for a single,
simple algorithm.

Take this family of tasks:

- **Configuration**: Three entities. (All legal difference preorders are
  allowed.)
- **Goal**: Create one more entity if and only if no two distinct pairs of
  entities have the same difference.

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

$E$ is the set of entities present at the start of a run.

$|E|$ is the number of entities in $E$.

$\preceq$ is the total preorder on pairs in $E$. For two distinct unordered
pairs, $ab\preceq cd$ means that the difference $ab$ is less than or tied with
the difference $cd$.

$K=(E,\preceq)$ denotes a starting configuration.

$A$ denotes the algorithm whose costs we are measuring.

$D_A$ is the difference-comparison cost function of algorithm $A$.

$D_A(K)$ is the number of difference comparisons $A$ makes when it starts from
$K$.

$C_A$ is the creation cost function of algorithm $A$.

$C_A(K)$ is the number of entities $A$ creates when it starts from $K$.

$V_A$ is the variation cost function of algorithm $A$.

$V_A(K)$ is the number of times $A$ changes a difference between existing
entities when it starts from $K$.

$S_A$ is the peak space function of algorithm $A$.

$S_A(K)$ is the peak space of a run of $A$ from $K$.

$[P]$ equals one if the statement $P$ is true in $K$ and zero otherwise.

#### 3.2.2 Table of results

For the algorithm in §3.1, the three entities $a,b,c$ are fixed, so we can
specify $K$ by giving the ordering of $ab$, $bc$, and $ca$.

- If $ab=bc<ca$, the first test succeeds, so $D_A(K)=1$.
- If $bc=ca<ab$, the first test fails and the second succeeds, so $D_A(K)=2$.

The table below gives the action counts and peak space for every possible
starting configuration, grouped by which differences are equal.

| Condition on $K$                       | $D_A(K)$ | $C_A(K)$ | $V_A(K)$ | $S_A(K)$ |
| -------------------------------------- | -------: | -------: | -------: | -------: |
| $ab=bc$ (including when all three tie) |        1 |        0 |        0 |        3 |
| Only $bc$ and $ca$ tie                 |        2 |        0 |        0 |        3 |
| Only $ca$ and $ab$ tie                 |        3 |        0 |        0 |        3 |
| All three differences are distinct     |        3 |        1 |        0 |        4 |

The last two cases take the same number of comparisons. The creation in the last
case accounts for the difference in peak space.

#### 3.2.3 Description of the cost functions

The observer always makes the first comparison. If the first difference is not
equal, then it makes the third. Thus, this equation counts the number of
difference comparisons:

$$
D_A(K)=1+[ab\ne bc]+[ab\ne bc \text{ and } bc\ne ca].
$$

The observer creates one entity if all three differences are unequal, so

$$
C_A(K)=[ab\ne bc \text{ and } bc\ne ca \text{ and } ca\ne ab].
$$

The procedure has no variation step, so for every starting configuration in this
family,

$$
V_A(K)=0.
$$

All three starting entities are present throughout the run. Peak space increases
by one exactly when the observer creates the fourth entity, so

$$
S_A(K)=|E|+C_A(K)=3+C_A(K).
$$

### 3.3 Deriving cost functions for an algorithm

What is the general system for determining the cost functions of an algorithm?

An early example of this sort of work is Reynaud's 1811 bound on the number of
divisions in Euclid's algorithm (Shallit, 1994). Turing (1948, §1) described how
to measure the work of a computation by counting each kind of elementary
operation it performs, which is similar to our work here. All we are doing is
specifying a set of elementary operations (our action counts) as fundamental
operations and then applying these known techniques.

Here is a simple explanation of how it works for us in particular.

Start off by choosing an algorithm $A$, and let $K$ represent all possible
starting configurations allowed by the algorithm's family of tasks.

1. **Find when the observer reaches each action.** Follow the procedure from the
   starting configuration $K$. At an `if`, consider which comparison answers are
   possible at that step. If an earlier step created an entity or changed a
   difference, use the resulting configuration for any following comparisons, as
   appropriate. For example, in §3.1, the observer reaches the third comparison
   exactly when $ab\ne bc$ and $bc\ne ca$. The answer to that third comparison
   determines whether the observer reaches the creation step.
2. **Count how often the action occurs.** If the procedure reaches an action at
   most once, its contribution is $[P]$, where $P$ is the condition on $K$ for
   reaching it. If a `goto` repeats part of the procedure, count each action
   every time the observer performs it.
3. **Add the counts for each kind of action.** Add the comparison counts to get
   $D_A(K)$, the creation counts to get $C_A(K)$, and the variation counts to
   get $V_A(K)$. Remember that any comparison required to specify a variation
   contributes one to $D_A(K)$, while the variation itself contributes one to
   $V_A(K)$.

For a given starting configuration $K=(E,\preceq)$, only creation changes the
number of entities present. Each creation adds one, so

$$
S_A(K)=|E|+C_A(K).
$$

Note, however, that all expressions of cost functions, thus far, are naively
assuming that all configurations will have the same costs. That is, we don't yet
have a way to express how the input itself changes the cost functions. Our next
sections walk us through worked examples that provide more detail about how to
understand and express a cost function.

### 3.4 A loop whose cost depends on the starting configuration

The first thing we have to clarify, after Section 3.3, is that a `goto`
instruction can cause a loop to run more than once, and that can depend on the
input configuration. Let's look over a very simple example that requires this
sort of reasoning.

- **Configurations**: Start with four entities $a,b,c,d$. The differences $ab$,
  $bc$, and $ca$ are all distinct. The difference $ad$ is equal to one other
  difference.
- **Goal**: Make $ad=ab$.

Procedure:

1. `if` $ad=ab$, stop.
2. `if` $ad=bc$, change $ad$ to tie with $ab$.
3. `if` $ad=ca$, change $ad$ to tie with $bc$.
4. `goto` step 1.

<!-- Figure 1: A starting configuration of points and lines where ad=ca, then each step of the algorithm rendered separately as different shapes. -->

Suppose $ad=ca$ at the start. On the first pass, step 3 makes $ad=bc$. We reach
step 4, and go back to step 1. When we reach step 2, we make $ad=ab$. Then we go
back to step 1 again, and stop the procedure.

Each pass that reaches the `goto` makes three comparisons and one variation. The
final pass makes just the comparison in step 1. This gives $D_A(K)=3V_A(K)+1$
for all three cases.

| Starting tie | Variations $V_A(K)$ | Comparisons $D_A(K)$ |
| ------------ | ------------------: | -------------------: |
| $ad=ab$      |                   0 |                    1 |
| $ad=bc$      |                   1 |                    4 |
| $ad=ca$      |                   2 |                    7 |

There are no creation actions, so $C_A(K)=0$ and $S_A(K)=4$ in every case.

### 3.5 Describing configurations

We need some syntax for describing configurations themselves. We need to be able
to describe what $K=(E,\preceq)$ actually represents. We also need some way to
describe configurations during an algorithm, and at the end of it. We also need
this syntax so we can describe goals symbolically.

We can use first-order logic and set theory to do this.

For pairs $p$ and $q$, we write $p=q$ when their differences are identical and
$p<q$ when the difference of $p$ is strictly less than that of $q$. Thus
$ab=ac<bc$ says that $ab$ and $ac$ tie and that their difference is smaller than
$bc$.

A simple first-order logic formula can describe many starting configurations.
Suppose we have the entities $a,b,c$ and we want to describe a configuration
where either $ab=bc$ or $bc=ac$, but not both. With $\lor$ for “or” and $\land$
for “and,” we could express that as

$$
(ab=bc \;\lor\; bc=ac) \;\land\; ab\ne ac.
$$

Set theory enters when our descriptions are about groups of entities. For
example, let's say we want to describe the group of entities that are closer to
$a$ than they are to $b$, not including $a$ and $b$ themselves.

Using standard set theory notation, $E \smallsetminus \lbrace a,b\rbrace$ means
"the set of all entities excluding $a$ and $b$". If we say
$X = E \smallsetminus \lbrace a,b\rbrace$, we can describe our group as:

$$
\lbrace x\in X \mid ax<bx\rbrace.
$$

The bar $\mid$ means “such that.”, so this reads "x in X such that $ax < bx$."

### 3.6 From a configuration description to a cost function

Okay, now we know how to count each action, `if`, and `goto` for any algorithm
where we can reason about all possible starting configuration. And we know how
to describe configurations. We can even describe properties for infinite
configurations.

Now, how do we express the cost functions based on just what we know about the
starting configuration? Our previous examples all assumed fixed, finite
configurations using very simple rules, where we could write out a table of
every possible option. What if there are infinite possible starting
configurations, and just some rule is specified for them? How do we express cost
functions?

#### 3.6.1 Cost functions for our first-order logic example

First, let's look at the example we used in §3.5 for first-order logic and
express it as a family of configurations $K=(E,\preceq)$ where:

1. $E = \{a, b, c\}$
2. $(ab=bc \;\lor\; bc=ac) \;\land\; ab\ne ac$

Let's use that as our family of starting configurations, and set a goal: if
$ab=bc$, create one entity.

Algorithm $A$ asks whether $ab=bc$. If the answer is yes, it creates one entity.
Then it stops.

Here is how you would express the cost functions for this algorithm:

$$
\begin{aligned}
D_A(K) &= 1, \\
C_A(K) &= [ab=bc], \\
V_A(K) &= 0, \\
S_A(K) &= |E|+[ab=bc].
\end{aligned}
$$

Note that we could have also written $C_A(K)=[bc\ne ac]$, which would be
logically equivalent.

#### 3.6.2 Cost functions for our set theory example

In the set theory example in §3.5, we described the group of entities closer to
$a$ than to $b$. We can describe our family of starting configurations
$K=(E,\preceq)$ as:

1. $E=\lbrace a,b\rbrace\cup X$, where $X$ is a finite set of entities that are
   not $a$ and $b$.
2. $\preceq$ is any valid total preorder.

**Goal**: Create one entity for each $x\in X$ for which $ax<bx$.

Algorithm $A$ has one test for each of the given entities in $X$: It asks
whether $ax<bx$ and creates one entity if the answer is yes. After these tests
it stops. Here are the cost functions for that algorithm:

$$
\begin{aligned}
D_A(K) &= |X|, \\
C_A(K) &= \bigl|\lbrace x\in X\mid ax<bx\rbrace\bigr|, \\
V_A(K) &= 0, \\
S_A(K) &= |E|+C_A(K).
\end{aligned}
$$

For example, let $X=\lbrace c,d,e,f\rbrace$. The six starting entities have
fifteen pairs. The table orders their differences from smallest to largest.
Pairs in the same row tie.

| Rank         | Pairs with that difference   |
| ------------ | ---------------------------- |
| 1 (smallest) | $ac$, $ae$, $bf$, $cd$, $df$ |
| 2            | $ad$, $bd$, $ce$, $cf$       |
| 3            | $af$, $bc$, $de$             |
| 4            | $ab$, $ef$                   |
| 5 (largest)  | $be$                         |

Suppose the algorithm tests the four entities in the order $c,d,e,f$.

1. **Is $ac<bc$?** Yes. $ac$ is in rank 1 and $bc$ is in rank 3. Create an
   entity.
2. **Is $ad<bd$?** No. Both are in rank 2, so they tie. Continue to $e$.
3. **Is $ae<be$?** Yes. $ae$ is in the smallest rank and $be$ is in the largest.
   Create a second entity.
4. **Is $af<bf$?** No. $af$ is in rank 3 and $bf$ is in rank 1. All four
   entities in $X$ have been tested, so stop.

The run uses four comparisons, two creations, and no variations. It starts with
six entities and ends with eight, so its peak space is eight.

## 4. Comparing algorithms for the same family of tasks (global analysis)

Section 3 picked one algorithm and showed how to derive its cost functions
across a family of tasks. What if instead, we pick a family of tasks and ask how
well _any_ algorithm could do for that family of tasks? Knuth (1971, §1) called
this kind of question _global analysis_. Once again, if you are familiar with
global analysis, you may find some of this section remedial, similar to Section
3, but it is useful here to express how it is done with our operations and cost
functions.

For each task family, we can express two facts:

- **Sufficiency**: We can prove that the maximum possible count of some action
  in an algorithm is $s$. This shows that $s$ is a **sufficient** number of that
  action to solve that family of tasks.
- **Necessity**: More interestingly, we can prove that a certain count of some
  action $n$ is the minimum **necessary** for solving that family of tasks.

If we prove that one count is both necessary _and_ sufficient, we have proven a
**lower bound** for the family of tasks.

This can be done for any type of action. We can also make similar proofs about
peak space.

To balance these factors out, we could also create a transformation function
that takes in any or all action counts and peak space and outputs a count or
number. We could then determine what is sufficient or necessary in terms of that
transformation function. For example, the simplest transformation would be to
add together all action counts; then we could seek the sufficient and necessary
total action counts for a family of tasks.

Both sufficiency and necessity are usually expressed as functions on the
starting configuration, not absolute numbers.

Demonstrating sufficiency is uninteresting---once any algorithm solves the
family, its cost functions are sufficient for solving the family. However,
proving a _lower_ bound is much more interesting. There are many techniques for
doing this. We cannot cover them all here, but we will cover some of the most
common or relevant ones.

### 4.1 Counting from the goal

Let's go back to our family of tasks from §3.6.2. The goal was to create one
entity for each member of $X$ closer to $a$ than to $b$.

Because of the way the _goal is expressed_, we can see that if exactly $k$
members of the starting set $X$ satisfy $ax<bx$, the goal _requires_ $|E|+k$
entities to exist at the end of any procedure that accomplishes the goal. Simply
looking at the goal gives us the number of necessary entities.

Since we have also demonstrated an algorithm that creates exactly that many
entities, we have proven a lower bound on peak space for this family of tasks.

## X. References

- Demaine, E. D., López-Ortiz, A., and Munro, J. I. (2000). Adaptive set
  intersections, unions, and differences. In _Proceedings of the Eleventh Annual
  ACM-SIAM Symposium on Discrete Algorithms_ (pp. 743–752).
  [Paper](https://cs.uwaterloo.ca/~alopez-o/files/ASIUaD_2000.pdf)
- Gross, O. A. (1962). Preferential arrangements. _The American Mathematical
  Monthly_, 69(1), 4–8.
  [DOI: 10.1080/00029890.1962.11989826](https://doi.org/10.1080/00029890.1962.11989826)
- Hubbard, L. R. (1953). The Factors. _The Journal of Scientology_, no. 16-G.
  [Factors 3–5 on how space arises from a viewpoint and the points it posits](https://iapsop.com/archive/materials/journal_of_scientology/journal_of_scientology_16-g.pdf#page=1)
- Knuth, D. E. (1971). The analysis of algorithms. In _Actes du Congrès
  international des mathématiciens, Nice, 1970_ (Vol. 3, pp. 269–274).
  Gauthier-Villars.
  [Proceedings](https://www.mathunion.org/fileadmin/ICM/Proceedings/ICM1970.3/ICM1970.3.ocr.pdf#page=277)
- Knuth, D. E. (1998). _The Art of Computer Programming, Vol. 3: Sorting and
  Searching_ (2nd ed.). Addison-Wesley.
  [§5.3.1, “Minimum-Comparison Sorting”](https://www.informit.com/store/art-of-computer-programming-volume-3-sorting-and-searching-9780133488838)
- Lipschutz, S. (1965). _Schaum's Outline of Theory and Problems of
  Probability_. McGraw-Hill.
  [“Ordered Partitions,” p. 22](https://math24.wordpress.com/wp-content/uploads/2013/02/schaums-probability.pdf#page=24)
- Pohl, I. (1972). A sorting problem and its complexity. _Communications of the
  ACM_, 15(6), 462–464.
  [DOI: 10.1145/361405.361423](https://doi.org/10.1145/361405.361423)
- Shallit, J. (1994). Origins of the analysis of the Euclidean algorithm.
  _Historia Mathematica_, 21(4), 401–419.
  [DOI: 10.1006/hmat.1994.1031](https://doi.org/10.1006/hmat.1994.1031)
- Turing, A. M. (1948). Rounding-off errors in matrix processes. _The Quarterly
  Journal of Mechanics and Applied Mathematics_, 1, 287–308.
  [DOI: 10.1093/qjmam/1.1.287](https://doi.org/10.1093/qjmam/1.1.287)
- Whitworth, W. A. (1870). _Choice and Chance_ (2nd ed.). Deighton, Bell and Co.
  [Proposition XVIII, p. 171](https://darwin-online.org.uk/converted/pdf/1870_Whitworth_Choice_and_chance_A6354.pdf#page=189)
- Williamson, S. G. (1976). Ranking algorithms for lists of partitions. _SIAM
  Journal on Computing_, 5(4), 602–617.
  [DOI: 10.1137/0205039](https://doi.org/10.1137/0205039)
