# Choosing Which Similarity Questions to Ask

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

Given $n$ Entities, we want to answer every Similarity question about three
distinct Entities. We can choose which questions to ask, but we don't control
the answers. How much can we infer without asking?

We consider three algorithms. **Sorting with reuse** keeps memory use low.
**Parallel three-way quicksort** lets us ask many questions in one round.
**Closest Rank** spends more computation choosing each question in an effort to
ask fewer of them.

## The problem

Write $AB$ for the difference between $A$ and $B$. It's the same difference as
$BA$. A smaller difference means greater Similarity.

**Input.** A list of Entities and a way to ask whether $A$ is more similar to
$B$, more similar to $C$, or equally similar to both. The possible answers are
$AB < AC$, $AB > AC$, and $AB = AC$. We assume the answers are consistent with a
single ordering of the differences, allowing ties, as in
[Inference from Similarity](../../inference.md).

**Output.** For each Entity, rank all the others from most to least similar to
it, keeping ties. To answer any question about $A$, look up the positions of $B$
and $C$ on $A$'s list.

There are $n$ choices for $A$ and $\binom{n-1}{2}$ pairs to compare on its list.
With 100 Entities, that's **485,100 questions**. We can answer them all even if
we never learn how $AB$ compares to $CD$. Those differences have no Entity in
common, so we can't ask about them directly.

Throughout the examples we'll compare people's senses of humor. If Alice's sense
of humor is more like Bob's than Carol's, and more like Carol's than David's, we
have $AB < AC < AD$. Transitivity gives us $AB < AD$ for free. The algorithms
differ in how they arrange for inferences like this to happen.

## 1. Sorting with reuse

Sort one Entity's list at a time. Before asking a question, see if two completed
lists give us the answer.

1. Choose the next Entity $A$ in the input order. Begin with all the other
   Entities in a single list.
2. Use merge sort. Split the list into halves until each piece has one member.
   Merge the sorted pieces back together by comparing the first remaining group
   in each piece. Pick one representative from each group, say $B$ and $C$.
3. If both $B$'s and $C$'s lists are complete, look up how $AB$ compares to $BC$
   on $B$'s list and how $BC$ compares to $AC$ on $C$'s list. If both
   comparisons are ties, $B$ and $C$ tie on $A$'s list too. Otherwise,
   $AB \le BC \le AC$ puts $B$ first and $AB \ge BC \ge AC$ puts $C$ first. If
   neither chain is available, ask about $AB$ and $AC$.
4. Move the earlier group, or both groups together on a tie, into the merged
   list. Continue until one piece is empty, then append the rest of the other.
5. Once the whole list is sorted, store each Entity's position. Repeat until
   every Entity has a finished list.

**Example.** Suppose we sorted Bob's and Carol's lists before Alice's. Bob puts
Alice ahead of Carol, so $AB < BC$. Carol puts Bob ahead of Alice, so $BC < AC$.
Combining the answers gives $AB < BC < AC$. We know Alice's sense of humor is
more like Bob's than Carol's before we ask anything about Alice.

The shared difference $BC$ makes this work. The numerical positions on two
different lists have no common scale.

**Cost.** The [Python implementation](local_sort.py) stores $n$ lists of $n-1$
positions. Checking two finished lists takes constant time. The entire algorithm
uses $O(n^2)$ storage in words and at most $O(n^2\log n)$ questions and
operations, counting each answer as one operation.

## 2. Parallel three-way quicksort

Work on every Entity's list simultaneously. A round consists of all the
questions we can send together before waiting for answers.

1. Start each list with all the other Entities in one unsorted group.
2. In every unfinished group of at least two members, choose a member at random
   as the reference.
3. For each other member of that group, ask whether it or the reference is more
   similar to the Entity whose list we're sorting. Send the questions for all
   groups on all lists in one batch.
4. Replace each group with three groups in order. The first contains everyone
   more similar than the reference. The second contains the reference and
   everyone tied with it. The third contains everyone less similar.
5. The middle group is finished. Repeat from step 2 for the outer groups that
   still have at least two members. Stop when no such groups remain.

**Example.** On Alice's list, choose Carol as the reference. In the first round,
compare each of the other five people to Carol.

![On Alice's list, Bob and Frank come before Carol, Eve ties Carol, and David and Grace come after Carol. The second round puts Bob before Frank and David before Grace.](figures/parallel.svg)

Transitivity puts everyone in the first group ahead of everyone in the last
group. That leaves two questions. Is Alice more like Bob or Frank? Is she more
like David or Grace? **Seven questions in two rounds settle all fifteen
comparisons on Alice's list.**

**Cost.** The [PyTorch implementation](batched_rank.py) uses $O(n^2)$ storage on
a CPU or GPU. Random references give $O(n^2\log n)$ expected questions.
Repeatedly picking an extreme member can take $O(n^3)$ questions in the worst
case.

If each list has at most $k$ distinct ranks, **at most $k$ rounds suffice**.
Each split finishes at least one rank along every branch. In a CPU test with
1,000 Entities and five possible difference sizes, five rounds and 2,467,862
questions settled all 498,501,000 comparisons.

## 3. Closest Rank

Keep track of everything the answers imply about the differences. Estimate each
difference's position in the overall ordering and compare two whose estimated
positions are close.

1. Make one vertex for each unordered pair of Entities. Start with no arrows.
2. A path from $x$ to $y$ means $x \le y$. Paths both ways mean equality. A path
   in only one direction gives a strict comparison. If neither path exists, the
   comparison is open.
3. For each difference, count how many differences are known to be larger and
   subtract how many are known to be smaller. This is its **score**. Count each
   difference once, including those with no Entity in common with it. Ties
   contribute zero.
4. Among all open comparisons whose differences share an Entity, choose the pair
   with the smallest absolute gap between scores. Break equal gaps by taking the
   first pair in alphabetical order. If none are open, return the rankings given
   by the paths on each Entity's list.
5. Ask the chosen question. Draw an arrow from the smaller difference to the
   larger one, or arrows both ways for a tie. Repeat from step 2.

Every new path represents an inference by transitivity. Conversely, if neither
vertex can reach the other, we can consistently order them either way or tie
them. To see this, combine vertices known to be equal. The remaining arrows have
no cycles, and two unrelated vertices can be put in either order or combined
without creating a cycle. Thus the scores guide the choice of question. Only the
paths determine the answer.

**Example.** Suppose we know $AB < AC < AD$ and nothing else. Where does Eve
belong on Alice's list?

| Difference | Known to be larger | Known to be smaller | Score |
| ---------- | ------------------ | ------------------- | ----: |
| $AB$       | $AC$, $AD$         | None                |     2 |
| $AC$       | $AD$               | $AB$                |     0 |
| $AD$       | None               | $AB$, $AC$          |    −2 |
| $AE$       | None               | None                |     0 |

Carol is in the middle. We know nothing about Eve. Both differences score zero,
so comparing them gives the smallest gap on Alice's list.

If Eve comes before Carol, she also comes before David. If she comes after
Carol, she also comes after Bob. If they tie, we know exactly where Eve belongs.
In this example every answer tells us more than we asked.

Why compare neighbors in score? If we already know $x<y$, every difference
larger than $y$ is also larger than $x$, and every difference smaller than $x$
is also smaller than $y$. Counting $x$ and $y$ themselves in the two scores
gives $x$ a strictly higher score. So the scores respect every known ordering.
How much we learn from comparing nearby scores still depends on the answer.

**Cost.** With $m=\binom{n}{2}$ differences, the
[basic implementation](heuristic.py) keeps two $m$ by $m$ tables of bits for
paths in each direction. That takes $O(n^4)$ bits. The
[incremental Python](incremental.py) and [C++](closest_rank.cpp) versions choose
the same questions while updating only the lists affected by each answer.

## Which would you use?

We gave all three algorithms the same 100 Entities with distinct differences. We
timed the computation on a CPU with simulated answers. The first and third
algorithms ask one question per round.

| Strategy                                | Questions asked | Rounds |       CPU time |
| --------------------------------------- | --------------: | -----: | -------------: |
| Sorting with reuse in Python            |          50,336 | 50,336 |  0.021 seconds |
| Parallel three-way quicksort in PyTorch |          63,714 |     16 | 0.0053 seconds |
| Closest Rank in C++                     |          40,368 | 40,368 |   0.85 seconds |

**If memory is limited, sort one list at a time.** Doubling the number of
Entities roughly quadruples storage for the lists. It multiplies the space for
the Closest Rank tables by about sixteen.

**If you can get many answers at once, try parallel quicksort.** If an entire
batch takes one millisecond to answer, the 16 rounds above add just 16
milliseconds of waiting. The PyTorch version can also run on a GPU. We haven't
measured GPU performance.

**If each answer is expensive, try Closest Rank.** It spent about 0.83 seconds
of extra computation to save 9,968 questions compared with sorting one list at a
time. At one millisecond per sequential answer, that saves almost ten seconds of
waiting.

These times describe one run with particular implementations. The
[experiment notes](experiments.md) give the hardware, input generators,
verification steps and commands for repeating the measurements.

## How few questions could any algorithm ask?

The answer depends on whether we get to choose the answers too. With
$m=\binom{n}{2}$ differences, $m-1$ well-chosen answers can suffice. For
example, connect all the differences by a chain of equalities, each comparing
two differences with an Entity in common. A spanning tree works just as well.
Fewer answers leave disconnected components whose relative order we don't know.
Some required question crosses between components because the graph of all legal
questions is connected.

When we **choose only the questions**, the best possible worst case grows as
$\Theta(n^2\log n)$. Here is one way to bound it.

Number the Entities from 1 to $n$. Consider all strict orderings we can build by
inserting differences into a sorted list in alphabetical order of their two
indices. When we insert $(i,j)$ with $i<j$, exactly $j-2$ earlier differences
contain $i$ and $i-1$ contain $j$. Moving past any one of them changes a
required answer. This gives at least $i+j-2$ distinguishable positions for each
insertion.

Multiply those counts to bound the number of possible answer sets from below. On
strict inputs each question has only two possible answers, so we need at least
the base-two logarithm of that product in the worst case. Sorting each list by
balanced merge sort gives an upper bound.

| Entities | At least this many questions | This many always suffice |
| -------: | ---------------------------: | -----------------------: |
|       10 |                          135 |                      210 |
|      100 |                       31,991 |                   56,600 |
|    1,000 |                    4,895,111 |                8,967,000 |

Both bounds grow as $n^2\log n$. The total number of questions grows as $n^3$,
so **the fraction we have to ask can approach zero even when we don't control
the answers**. Sorting with reuse achieves this in the worst case. Parallel
quicksort achieves it in expectation. Whether unmodified Closest Rank has the
same worst-case guarantee remains open here.

We can give Closest Rank a budget of $n^2$ questions and then finish by sorting
the lists, reusing answers already known. This preserves the $O(n^2\log n)$
worst-case guarantee. The [derivation of the bounds](bounds.md) also gives a
lower bound on the mean for uniformly shuffled distinct ranks.

### What happens with four or five Entities?

For small enough problems we can try every possible answer. Count each distinct
set of Similarity answers once, even if several orderings of the differences
give those answers.

| Entities | Possible answer sets | Best possible worst case | Closest Rank worst case |
| -------: | -------------------: | -----------------------: | ----------------------: |
|        4 |                3,147 |                       10 |                      10 |
|        5 |           22,840,883 |                 20 or 21 |                      24 |

With five Entities there are 542,880 answer sets even if we exclude ties.
Nineteen binary questions can distinguish at most 524,288 possibilities. That
proves we need at least 20. A [decision tree search](five.cpp) verified that 21
suffice. It tries questions that split the remaining possibilities as evenly as
possible and accepts a question only if both branches can finish within budget.

To handle real ties, consistently break them by label while following the tree
and keep the actual answers. Every unasked comparison must follow from a path of
asked comparisons, or two strict orderings could disagree on it. The endpoints
of that path are equal exactly when every step was a real tie.

### How should we break ties between questions?

With five Entities, alphabetical tie-breaking in Closest Rank took 24 questions
on 114 answer sets. We tried choosing the question whose least helpful answer
settles the most comparisons. The mean fell slightly, from 17.259 to 17.242. The
number of cases requiring 24 stayed at 114.

Looking further ahead did help. We searched for a decision tree that always
chooses a question with the smallest score gap and can finish in **22
questions** for every possible sequence of answers. The tree we found departs
from alphabetical order at just 764 of its 11,420,441 decision points.
[The full comparison](tiebreak.md) covers six ways of breaking ties.

## When does one answer tell us the most?

Call the number of additional questions an answer settles its **gain**. If we
ask $q$ questions to settle $Q$ comparisons, the total gain is exactly $Q-q$.
How is it distributed over the course of a run?

We ran Closest Rank 100 times per condition with 40 Entities. We divided each
run into fifths by the number of questions asked and averaged the gains in each
fifth. We used either a random permutation of distinct ranks or independent
draws from five equally likely ranks.

| Differences | First fifth | Second | Third | Fourth | Last fifth |
| ----------- | ----------: | -----: | ----: | -----: | ---------: |
| Distinct    |        3.98 |   5.08 |  6.80 |   6.93 |       2.44 |
| Five sizes  |        6.39 |   8.44 | 10.26 |  13.19 |      37.58 |

With distinct differences, every run peaked in the third or fourth fifth. With
five sizes, every run peaked in the last fifth. The algorithm didn't know how
many sizes there were. The [measurements at other sizes](gains.md) show how the
pattern changes with the number of Entities.

A single comparison can order two entire groups of equal differences. Imagine
labeling the ten differences between five Entities as the sides and diagonals of
a pentagon. Suppose all five sides are equal and all five diagonals are equal.
We use the pentagon only to name the pairs.

At each Entity, two sides meet two diagonals. That leaves four comparisons per
Entity open. Compare any side with a diagonal that meets it. Whatever the
answer, **one question settles 20 of the 30 comparisons**.

This reaches a general limit. One answer can settle at most
$n\lfloor (n-1)^2/4 \rfloor$ comparisons, including itself. To see why, suppose
we compare $x$ and $y$. On each list, put the differences we could already
compare to $x$ but not $y$ in one group, and those we could compare to $y$ but
not $x$ in another. Include $x$ and $y$ themselves wherever they appear.

Every newly settled comparison crosses between these two groups. For example,
suppose the new path is $a \le x \le y \le b$. If we already knew $a \le y$, we
already knew $a \le b$. If we knew $y \le a$, we already knew $y \le x$. So $a$
belongs in the first group. The same reasoning puts $b$ in the second and
applies in reverse if the answer goes the other way. On each list the two groups
have at most $n-1$ members between them. Their product is largest when they
divide the list as evenly as possible. Sum over all $n$ lists to get the bound.

## The Value of Adaptivity

Suppose we start with no answers and have to choose all our questions in
advance. Can we safely leave out even one?

Say we skip the question of whether Alice is more like Bob or Carol. Imagine
that $AB$ and $AC$ are next to each other in a strict ordering of all the
differences. Swap them. Alice's answer changes, and every other answer stays the
same. Since we could make this argument for any question we leave out, **one
round requires asking every question** to guarantee success.

Now suppose we can wait for the first batch of answers before choosing a second
batch. That gives us just one opportunity to adapt. With a
[carefully chosen first batch](two_rounds.md), **the fraction of questions we
have to ask approaches zero** as the number of Entities grows, even in the worst
case.

### How much does each additional round save?

For four Entities we can calculate the answer exactly. We searched for the
smallest question budget that works for each round limit, then checked the
strategies against all 3,147 possible sets of answers.

| Rounds available | Fewest questions we must budget in the worst case |
| ---------------: | ------------------------------------------------: |
|                1 |                                                12 |
|                2 |                                                12 |
|                3 |                                                11 |
|                4 |                                                10 |
|        Unlimited |                                                10 |

With just four Entities, a second round saves nothing in the worst case.
Whatever we ask first, some consistent set of answers leaves every omitted
question open. Yet four rounds let us match the best strategy that asks one
question at a time.

For larger universes, we can describe how the question count grows. Hold the
number of rounds $r$ fixed and increase the number of Entities $n$. The
[general bounds](rounds.md) give the following powers of $n$ for the best
worst-case guarantee, omitting logarithmic factors.

|    Rounds available | Growth of the question count, ignoring logarithmic factors |
| ------------------: | ---------------------------------------------------------: |
|                   1 |                                                      $n^3$ |
|                   2 |                                                  $n^{5/2}$ |
|                   3 |                                                  $n^{7/3}$ |
|                   4 |                                                  $n^{9/4}$ |
| Any fixed $r \ge 1$ |                                                $n^{2+1/r}$ |

No fixed number of rounds achieves the optimal growth rate of
$\Theta(n^2\log n)$ questions. To achieve that rate, **$\Theta(\log n)$ rounds
are necessary and sufficient**. How many rounds we need to match the exact
minimum question count for every $n$ remains open here.

The [research notes on adaptivity](adaptivity.md) include the
[four-Entity calculation and proof of the round bounds](frontier.md) and show
how the tradeoff changes when we already know some answers.

## Can we reduce the cost of choosing questions?

### Asking Closest Rank questions in parallel

Parallel quicksort groups questions around a common reference. We can also build
a batch from questions with small score gaps. The difficulty is that one answer
might make another question in the batch unnecessary.

There is a simple test. **Temporarily assume that every question chosen for the
batch has an equal answer.** A tie adds arrows in both directions, so every path
the real answers might produce is present in this temporary graph.

1. Copy the current graph. On each Entity's list, keep one representative of
   each known tie group and sort by score. Take the open comparisons between
   neighbors as candidates. Order them across all lists by increasing score gap.
2. Take each candidate in turn. If the copy already settles it, skip it.
   Otherwise add it to the batch and record a tie in the copy.
3. When the batch is full or the candidates run out, discard the copy. Ask all
   selected questions together and record the real answers in the original
   graph. Repeat until every list is settled.

Every accepted question is still open whatever the earlier answers in the batch
turn out to be. Conversely, if the test rejects a question, the earlier answers
could really have all been ties. In that case the question would be redundant.
This gives an exact test for whether every combination of answers in the batch
is possible under our ordering assumptions.

On the same 100-Entity input, the [batching prototype](batch_closest.md) gave us
the following tradeoff.

| Maximum batch size | Questions asked | Rounds |
| -----------------: | --------------: | -----: |
|                  1 |          40,368 | 40,368 |
|              1,024 |          41,376 |     44 |
|          Unlimited |          42,850 |     14 |

The last run used about 6% more questions than sequential Closest Rank. Planning
those batches took substantial work. The Python prototype took 18.26 seconds on
the CPU, so the small number of rounds helps most when waiting for answers
dominates the computation.

### Trading computation for memory

We can preserve every Closest Rank choice while storing only the arrows from
direct answers. For each difference, follow paths forward and backward, compute
its score, and check open comparisons against previously scored differences.
Then discard the two sets of reachable vertices.

The [compact prototype](compact.py) stores the direct answers in one table per
Entity. This takes $O(n^3)$ bits. For 1,000 Entities the two directions of the
graph would occupy about 250 MB packed, compared with 62 GB for the full
reachability tables. Repeated graph searches make this version slower.

For arbitrary partial knowledge, cubic storage in bits is sometimes necessary.
Color every difference red or blue independently with equal probability. On
average half the questions compare different colors. Fix a coloring with at
least that many. Choose any subset of those questions and answer each with red
smaller than blue. No path has two steps, so no omitted answer is forced. With
$Q$ questions we have at least $2^{Q/2}$ distinguishable states.

Once all lists are finished, we need only $O(n^2\log n)$ bits to store their
rankings. Whether we can use that little memory throughout a run depends on
which partial states the algorithm visits. The [storage analysis](memory.md)
explains that distinction.

## Conclusion

All three algorithms recover the same Similarity answers. The practical choice
depends on what it costs to obtain them. Sorting with reuse gives a simple
worst-case guarantee with small lists. Parallel quicksort fits a source that can
answer many questions at once. Closest Rank gives us a way to spend more
computation when saving even a few questions is valuable.
