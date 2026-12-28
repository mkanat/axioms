# Choosing Which Similarity Questions to Ask

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

Given $n$ Entities, we want to answer every Similarity question about three
distinct Entities. We can choose which questions to ask, but we don't control
the answers. How much can we infer without asking?

We can [sort each list](#sorting-individual-lists),
[split lists around pivots](#partitioning-around-pivots), or
[choose questions across all lists](#choosing-questions-across-lists). Each
approach works with comparison answers alone. If we already have numerical
differences or features that determine them, we can also
[compute ranks directly](#ranking-from-numerical-data).

[Which would you use?](#which-would-you-use) compares the methods by questions,
rounds, memory and measured running time.

The [example implementations](examples/README.md) include runnable code for each
method. The [supporting papers](support/README.md) give proofs and experimental
results.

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

We count ranks from zero. An Entity's rank is the number of others strictly
ahead of it on the list. For example, if Bob and Carol tie for first and David
comes next, their ranks are 0, 0 and 2.

Throughout the examples we'll compare people's senses of humor. If Alice's sense
of humor is more like Bob's than Carol's, and more like Carol's than David's, we
have $AB < AC < AD$. Transitivity gives us $AB < AD$ for free. The algorithms
differ in how they arrange for inferences like this to happen.

Most of these algorithms already use **[adaptivity](#the-value-of-adaptivity)**.
Earlier answers help us choose which questions to ask next. In quicksort they
tell us who still needs to be compared. In Closest Rank they change the scores
we use to choose the next pair. Even in bitonic sorting, where the schedule of
positions is fixed, earlier answers determine who occupies those positions.

Several algorithms let us spend extra questions to save a round of waiting.
We'll write $\lambda$ for the price of a round in units of one question. If
waiting for a batch costs as much as asking ten questions, $\lambda=10$.

## Sorting individual lists

### Merge sort with reuse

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

**Cost.** The [Python implementation](examples/local_sort.py) stores $n$ lists
of $n-1$ positions. Checking two finished lists takes constant time. The entire
algorithm uses $O(n^2)$ storage in words and at most $O(n^2\log n)$ questions
and operations, counting each answer as one operation.

### Bitonic sorting

We can decide in advance which **positions** to compare. The answers determine
which Entities occupy those positions at the next step. A GPU can follow the
same schedule on every list.

1. Skip lists with fewer than two members. Pad each remaining list to a power of
   two $L$ with entries that come after every real member. Keep each Entity's
   identity with its entry.
2. Start with blocks of width two. Sort the first block in increasing order of
   difference, the second in decreasing order, and so on, alternating
   directions.
3. Double the width. Within each new block, compare the first entry of the first
   half with the first entry of the second half, the second with the second, and
   so on. Exchange each pair if necessary to put the smaller difference first in
   ascending blocks and the larger first in descending blocks. Alternate block
   directions as in step 2.
4. Repeat those comparisons within each half, then each quarter, down to pairs,
   keeping the direction of the whole block. Repeat from step 3 until one
   ascending block covers the list. If $L=2$, step 2 already finished the sort.
5. Discard the padding. Compare neighbors to find where each tie group starts.
   Give everyone in the group the rank of its first member.

For four entries, compare positions 1 and 2 in ascending order and 3 and 4 in
descending order. Then compare 1 with 3 and 2 with 4, both ascending. Finally
compare 1 with 2 and 3 with 4, both ascending.

With $L=2^d$, the [GPU implementation](examples/gpu.wgsl) uses $1+2+\cdots+d$
parallel comparison layers to sort, plus one to identify ties.

## Partitioning around pivots

### Parallel three-way quicksort

Work on every Entity's list simultaneously. A round consists of all the
questions we can send together before waiting for answers.

1. Start each list with all the other Entities in one unsorted group.
2. In every unfinished group of at least two members, choose a member at random
   as the reference, also called the pivot.
3. For each other member of that group, ask whether it or the reference is more
   similar to the Entity whose list we're sorting. Send the questions for all
   groups on all lists in one batch.
4. Replace each group with three groups in order. The first contains everyone
   more similar than the reference. The second contains the reference and
   everyone tied with it. The third contains everyone less similar.
5. The middle group is finished. Repeat from step 2 for the outer groups that
   still have at least two members. Stop when no such groups remain.

**Example.** On Alice's list, choose Carol as the reference, also called the
pivot. In the first round, compare each of the other five people to Carol.

![On Alice's list, Bob and Frank come before Carol, Eve ties Carol, and David and Grace come after Carol. The second round puts Bob before Frank and David before Grace.](figures/parallel.svg)

Transitivity puts everyone in the first group ahead of everyone in the last
group. That leaves two questions. Is Alice more like Bob or Frank? Is she more
like David or Grace? **Seven questions in two rounds settle all fifteen
comparisons on Alice's list.**

**Cost.** The [PyTorch implementation](examples/batched_rank.py) uses $O(n^2)$
storage on a CPU or GPU. Random references give $O(n^2\log n)$ expected
questions. Repeatedly picking an extreme member can take $O(n^3)$ questions in
the worst case.

If each list has at most $k$ distinct ranks, **at most $k$ rounds suffice**.
Each split finishes at least one rank along every branch. In a CPU test with
1,000 Entities and five possible difference sizes, five rounds and 2,467,862
questions settled all 498,501,000 comparisons.

### Multi-pivot quicksort

Two pivots can finish two ranks in one round. Here's how to change the
single-pivot procedure for a group of $m$ members.

1. Choose two distinct pivots. Compare them to each other once and compare each
   remaining member to both. Send all $2m-3$ questions together.
2. If the pivots tie, use the usual three groups. Otherwise put the earlier
   pivot first and divide the list into five groups. Members can come before the
   first pivot, tie it, fall between the pivots, tie the second, or come after
   it. Include each pivot in its own tie group.
3. Finish the tie groups. Repeat on the remaining groups of size two or more.

**When to switch.** A second pivot costs extra questions in large groups. One
[strategy we tested](support/multipivot.md) starts with one pivot per group and
switches to two once at most a quarter of the original $n(n-1)$ entries remain
in unfinished groups.

**How to choose pivots.** To guess where Bob belongs on Alice's list, find the
range of positions Alice currently occupies on Bob's list. Use its midpoint as
Bob's estimated position. For one pivot, choose the member whose estimate is
nearest the middle of the group. For two, aim for the one-third and two-thirds
marks in turn, choosing distinct members. Choose randomly in the first round and
break ties randomly.

A guess can guide the choice of pivot. To skip a question we need evidence. We
can use the same $AB \le BC \le AC$ check as in merge sort even on unfinished
lists. Different groups are already ordered. Members of the same group are known
to tie only once that group is finished.

### Adaptive quicksort

Suppose one group of ten is holding up every list. One pivot takes nine
questions. Asking all 45 pairs would finish the job for 36 extra questions. Is
another round of waiting worth that much?

Before each round, add up the following counts across **all** unfinished groups.
We pay for one round trip whatever the number of groups.

| Choice             | Questions for a group of size $m$ |
| ------------------ | --------------------------------: |
| One pivot          |                             $m-1$ |
| Two pivots         |                            $2m-3$ |
| Compare every pair |                        $m(m-1)/2$ |

1. Set the budget to the total for one pivot plus $\lambda$.
2. If comparing every pair fits the budget and the batch fits in memory, do that
   and stop. Within each group, rank each member by counting how many others
   strictly precede it.
3. Otherwise use two pivots per group if that total fits the budget, or one if
   it doesn't. Partition the groups and repeat with the new counts.

The [prototype](support/pivot_policy.md) uses guided pivots and limits the final
batch to $n(n-1)$ questions. This rule can spend extra questions without saving
a round. For example, if all ten members tie, one pivot would have finished too.

### Vectorized hybrid quicksort

On a CPU, we can partition large groups and count ranks directly in small ones.
The [CPU implementation](support/cpu.md) works on sixteen entries at a time.

1. Divide the lists among threads. For each list, start with one group and an
   offset of zero. The offset counts everyone ahead of the group.
2. If the group has at most sixteen members, compare each member with the whole
   group in parallel using vector instructions. Add the number of strictly
   smaller differences to the offset to get that member's rank. This finishes
   the group.
3. Otherwise choose a pivot and compare blocks of sixteen entries to it,
   ignoring unused lanes in the last block. Partition the group as in three-way
   quicksort.
4. If $s$ members precede the pivot and $e$ tie with it, including the pivot,
   give all $e$ members rank $\text{offset}+s$. Repeat from step 2 on each
   nonempty outer group. Keep the offset for the earlier group and increase it
   by $s+e$ for the later one.

## Choosing questions across lists

### Closest Rank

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
[basic implementation](examples/heuristic.py) keeps two $m$ by $m$ tables of
bits for paths in each direction. That takes $O(n^4)$ bits. The
[incremental Python](examples/incremental.py) and
[C++](examples/closest_rank.cpp) versions choose the same questions while
updating only the lists affected by each answer.

### Asking Closest Rank questions in parallel

Parallel quicksort groups questions around a common reference. We can also build
a batch from questions with small score gaps. The difficulty is that one answer
might make another question in the batch unnecessary.

There is a simple test. **Temporarily assume that every question chosen for the
batch has an equal answer.** A tie adds arrows in both directions, so every path
the real answers might produce is present in this temporary graph.

1. Copy the current graph. On each Entity's list, keep one representative of
   each known tie group and sort by decreasing score. Take the open comparisons
   between neighbors as candidates. Order them across all lists by increasing
   score gap, breaking ties alphabetically.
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

### Adaptive matching

Suppose we choose to compare $AB$ with $AC$. The answer may change the score of
$AC$ enough that we no longer want to compare it with $AD$ next.
[Adaptive matching](support/adaptive_batch.md) gives us a chance to reconsider.

1. Start each round with the same ordered candidates and temporary graph as in
   batched Closest Rank. Mark every group of known equal differences unused. A
   difference with no known ties forms a group by itself.
2. Skip a candidate if either group has already been used this round or if the
   temporary graph already settles the question.
3. Otherwise accept it, mark both groups used and add a tie in the temporary
   graph. Use the groups known at the start of the round for marking.
4. When the candidates run out or the batch is full, discard the copy, ask the
   batch and update the real graph. Recompute scores and repeat until every list
   is settled.

With $c$ groups we can ask at most $\lfloor c/2\rfloor$ questions per round. The
same Entity can appear many times. For instance, with no known ties, $AB$ versus
$AC$ and $AD$ versus $AE$ can go in the same batch.

### Switching to larger batches

As fewer differences need comparisons, matching can leave us waiting a whole
round for a handful of answers. We can relax the restriction on reusing a
difference while keeping everything we've inferred.

1. Start with matching. Before sending each batch, count its questions.
2. If the count is at most $m/8+4\lambda$, where $m=\binom{n}{2}$ is the
   original number of differences, rebuild this batch using
   [batched Closest Rank](#asking-closest-rank-questions-in-parallel) with no
   size limit. Keep using that method for the remaining rounds.
3. In either case, keep the temporary tie test. Send the batch, record the
   answers and continue until every list is settled.

The [threshold is experimental](support/switching.md). At 30 Entities and a
round price of 25 questions, we switch when the matching contains 154 questions
or fewer. A higher price makes us switch sooner.

### Trading computation for memory

We can preserve every Closest Rank choice while storing only the arrows from
direct answers. For each difference, follow paths forward and backward, compute
its score, and check open comparisons against previously scored differences.
Then discard the two sets of reachable vertices.

The [compact prototype](examples/compact.py) stores the direct answers in one
table per Entity. This takes $O(n^3)$ bits. For 1,000 Entities the two
directions of the graph would occupy about 250 MB packed, compared with 62 GB
for the full reachability tables. Repeated graph searches make this version
slower.

For arbitrary partial knowledge, cubic storage in bits is sometimes necessary.
Color every difference red or blue independently with equal probability. On
average half the questions compare different colors. Fix a coloring with at
least that many. Choose any subset of those questions and answer each with red
smaller than blue. No path has two steps, so no omitted answer is forced. With
$Q$ questions we have at least $2^{Q/2}$ distinguishable states.

Once all lists are finished, we need only $O(n^2\log n)$ bits to store their
rankings. Whether we can use that little memory throughout a run depends on
which partial states the algorithm visits. The
[storage analysis](support/memory.md) explains that distinction.

## Ranking from numerical data

### Direct ranking from scores

Suppose we have a numerical difference for each pair. If larger scores mean
greater Similarity, reverse the order below.

1. For each Entity, take its row of differences and omit the Entity itself.
2. Sort the remaining entries from smallest to largest, keeping their
   identities.
3. Give every member of each tie group the position of its first entry.

For a small range of integer differences, we can skip sorting. Count how many
entries have each value. Starting at zero, visit the values in increasing order.
Record the running total as the rank for that value, then add its count. Look up
each member's rank by its value.

### Ranking binary features

Suppose each Entity has 128 yes-or-no properties, and Similarity depends on how
many agree. We can compute every difference in either of two ways.

- **Packed bits.** Store each Entity's answers in two 64-bit words. For each
  pair, apply exclusive OR to corresponding words. Count the set bits in both
  results and add the counts.
- **Matrix multiplication.** Make a matrix $X$ with one row per Entity, using
  $+1$ for yes and $-1$ for no. Compute $G=XX^\top$. Each agreement contributes
  $+1$ and each disagreement $-1$, so the difference is $(128-G_{AB})/2$ for
  Entities $A$ and $B$.

Both methods give integer differences from 0 to 128. Use the counting procedure
above with 129 possible values, again omitting each Entity from its own row.

## Which would you use?

How do we get an answer? A person might take several seconds to provide one. A
remote service might answer a thousand questions in the same time as one. A
processor can sometimes compare sixteen pairs in a single instruction. That
changes which algorithm we should use.

| What matters most?                                            | Where to start                                                                                                                          |
| ------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------- |
| Few questions, with memory to track every inference           | [Adaptive matching](#adaptive-matching)                                                                                                 |
| Choosing one question at a time using every inference         | [Closest Rank](#closest-rank)                                                                                                           |
| Balancing questions and rounds while tracking every inference | [Start with matching and switch to larger batches](#switching-to-larger-batches)                                                        |
| Few rounds while tracking every inference                     | [Batched Closest Rank](#asking-closest-rank-questions-in-parallel)                                                                      |
| Limited memory or a worst-case question guarantee             | [Merge sort with reuse](#merge-sort-with-reuse)                                                                                         |
| Few trips to a service that answers whole batches             | [Adaptive quicksort](#adaptive-quicksort) for mostly distinct differences, [one pivot](#parallel-three-way-quicksort) for frequent ties |
| Fast local comparisons on a CPU                               | [Vectorized hybrid quicksort](#vectorized-hybrid-quicksort)                                                                             |
| GPU comparisons with mostly distinct differences              | [Bitonic sorting](#bitonic-sorting)                                                                                                     |
| GPU comparisons with many ties                                | [Parallel three-way quicksort](#parallel-three-way-quicksort)                                                                           |
| Numerical differences or binary features available            | [Direct ranking](#direct-ranking-from-scores) or [ranking binary features](#ranking-binary-features)                                    |

### When we have to ask for answers

We can estimate the total time as

$$
T + c_q Q + c_r R.
$$

Here $T$ is the time spent computing, $Q$ the number of questions, and $R$ the
number of rounds. Use $c_q$ for the additional time per question and $c_r$ for
the fixed wait per round. If the service limits batch size, count the actual
trips we have to make. If costs vary with batch size, use the measured time for
each batch instead.

Consider one example with 100 Entities and distinct differences. We gave every
strategy the same input. The times are CPU measurements with simulated answers.
The [original experiments](support/experiments.md) and
[native batch measurements](support/hardware.md) used different implementations,
so the times tell us about these particular programs.

| Strategy                                | Questions | Rounds | CPU time |
| --------------------------------------- | --------: | -----: | -------: |
| Sorting with reuse in Python            |    50,336 | 50,336 |    21 ms |
| Parallel three-way quicksort in PyTorch |    63,714 |     16 |   5.3 ms |
| Sequential Closest Rank in C++          |    40,368 | 40,368 | 1,064 ms |
| Batched Closest Rank in C++             |    42,850 |     14 |   705 ms |
| Closest Rank with matching in C++       |    38,098 |     23 |   398 ms |

If each answer takes a millisecond and there's no extra charge per round,
matching wins here. If a whole batch takes ten milliseconds regardless of size,
parallel quicksort finishes in about 165 ms. If a batch takes a full second, the
14-round strategy wins among these five. If the service really can answer all
485,100 questions in one batch at the same price, send them all.

For three or four Entities, we can
[calculate the optimal choice](support/cost_policy.md) for any price per round,
assuming planning is free. With four Entities and no prior knowledge, choose
four rounds if a round costs less than two thirds of a question and one round if
it costs more. If we already know $AB=BC$, the choice is between three rounds
and one, and the threshold rises to the cost of one question.

**How large a batch?** On the 100-Entity input from the table, the
[batching prototype](support/batch_closest.md) with a limit of 1,024 questions
per batch asked 41,376 questions in 44 rounds. Removing the limit reduced that
to 14 rounds at the cost of 1,474 extra questions. The
[C++ implementation](examples/closest_rank.cpp) makes the same choices as the
Python prototype.

**When questions are expensive**, try matching. Matching asked fewer questions
than sequential Closest Rank on 39 of 40 random inputs with 30 Entities. On an
input ordered by label, uncapped batching asked just 958 questions to matching's
2,340. Test on inputs like yours.

**When both questions and rounds are expensive**, try switching to larger
batches. At $\lambda=25$, switching beat both matching and uncapped batching on
[38 of 40 random inputs](support/switching.md) with 30 Entities. All three
methods used the same final batch test. On an input ordered by label, switching
cost 2,718 units against 1,149 for uncapped batching. These comparisons count
questions and waiting, excluding planning time.

**Check memory before choosing matching.** At 1,024 Entities the two tables of
known comparisons and the temporary copy used to plan a batch take about 137 GB
together. If that's too much, use merge sort with reuse. It needs only the
finished lists and space to sort the current list. It also guarantees
$O(n^2\log n)$ questions even if the answers are particularly unhelpful.

**When waiting is expensive**, try adaptive quicksort. With 500 Entities,
distinct differences and $\lambda=100{,}000$, one guided pivot per group took
23.9 rounds on average. Giving it the option to finish by comparing every
remaining pair cut that to 13 rounds. Allowing a second pivot brought it to 12.
Together the changes reduced mean cost $Q+\lambda R$ by 24%.

With five difference sizes, a single pivot already finished in at most five
rounds. The [simpler switch to two pivots](#multi-pivot-quicksort) when a
quarter of entries remained was slightly cheaper than adaptive quicksort at that
price. The [experiment](support/pivot_policy.md) excludes planning time.

### When can we safely finish in one round?

Suppose we plan to ask five questions. Even with the most helpful answers, two
independent groups of questions will each need at least one more answer. We
could instead ask eight questions now and finish. If a round costs as much as
one question, continuing costs at least $5+2+2=9$ units. Finishing now costs
exactly $8+1=9$.

Here's how to check for that opportunity when we track every inference.

1. Count the $p$ questions needed to finish now. Combine differences known to
   tie. Count one question per pair of groups whose order is unknown and whose
   members we can compare directly.
2. Find independent parts of the problem. Start with the arrows for known
   comparisons and add arrows both ways for every open question. Groups that can
   reach each other form a **strongly connected component**. No future answer
   outside a component can help settle a question inside it, since a path cannot
   leave the component and return.
3. In a separate copy of our actual knowledge, temporarily give all $b$ proposed
   questions equal answers. Count how many of the components from step 2 still
   contain an open question. Call this count $h$.

A tie adds arrows both ways, so any question still open in this copy will remain
open after the real answers. If $h>0$, continuing takes at least $b+h$ questions
and two rounds. **Finish now if**

$$
h>0 \quad\text{and}\quad p\le b+h+\lambda.
$$

The [guarantee](support/switch_bounds.md) is relative to sending the proposed
batch. It assumes the final batch fits in one round and excludes the time to run
the test. If counting components is expensive, the
[simpler test](support/last_round.md) uses $h=1$ as a lower bound whenever any
question stays open after the temporary ties.

### When the machine can answer locally

We ran [matched CPU and GPU tests](support/hardware.md) on a Ryzen 9 9950X and
its integrated Radeon GPU. Both devices used the same tables of simulated
differences. The algorithms could copy and compare entries. We timed the work
from those tables to the complete rankings, including ties. The cost of
calculating the differences is outside these measurements.

**On this CPU**, start with the vectorized hybrid and one thread per physical
core. For 1,024 Entities with distinct differences, finishing small groups by
counting more than halved the time compared with partitioning all the way down.

**On this GPU**, [bitonic sorting](support/gpu.md) worked best for distinct
differences. For five difference sizes, pivoting usually won because a single
pivot can finish a large group of ties.

Why would we choose a sorting network when it asks more questions? With 2,048
Entities and distinct differences, the network made 142 million comparisons in
67 rounds. Partitioning made 52 million in 33 rounds. Yet the network took **21
ms versus 40 ms**. The network gives the GPU regular work, and all 67 rounds run
in a single dispatch. The computer doesn't have to send a new batch to the GPU
after every round.

Here are the median times for the CPU hybrid and the faster GPU method for each
input model. The GPU times include returning the rankings to the CPU.

| 2,048 Entities        | CPU, one core | CPU, 16 cores | Integrated GPU, including transfers |
| --------------------- | ------------: | ------------: | ----------------------------------: |
| Distinct differences  |      30.25 ms |       3.05 ms |                            21.15 ms |
| Five difference sizes |       7.75 ms |       0.82 ms |                            14.63 ms |

The multicore CPU was faster here. Using all 32 hardware threads sometimes
improved the median, but the timing was less predictable. These results apply to
this machine. A discrete GPU deserves a separate measurement.

**Randomize pivot priority when labels may be ordered.** We tried 512 equally
spaced points on a line. Always picking the lowest label took 510 rounds with
the points labeled in order. Shuffling the labels brought the median down to 21
rounds. The
[same experiment](support/hardware.md#does-the-order-of-the-labels-matter) on
the CPU cut the hybrid's time from 4.10 ms to 0.27 ms.

### When we already have numerical information

For 2,048 Entities with 128 equally weighted binary properties, the packed
version took 0.56 ms on eight CPU cores, including packing and ranking. On the
same eight cores, the [BF16 experiment](support/bf16.md) took 0.46 ms for the
multiplication alone. Including conversion and ranking brought that
implementation to **8.47 ms**. The packed version was faster for the complete
task. Both gave exact answers for these equally weighted binary properties. With
real-valued features, rounding to BF16 can turn distinct scores into ties.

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
worst-case guarantee. The [derivation of the bounds](support/bounds.md) also
gives a lower bound on the mean for uniformly shuffled distinct ranks.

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
proves we need at least 20. A [decision tree search](examples/five.cpp) verified
that 21 suffice. It tries questions that split the remaining possibilities as
evenly as possible and accepts a question only if both branches can finish
within budget.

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
[The full comparison](support/tiebreak.md) covers six ways of breaking ties.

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
many sizes there were. The [measurements at other sizes](support/gains.md) show
how the pattern changes with the number of Entities.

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
[carefully chosen first batch](support/two_rounds.md), **the fraction of
questions we have to ask approaches zero** as the number of Entities grows, even
in the worst case.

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
[general bounds](support/rounds.md) give the following powers of $n$ for the
best worst-case guarantee, omitting logarithmic factors.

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

The [research notes on adaptivity](support/adaptivity.md) include the
[four-Entity calculation and proof of the round bounds](support/frontier.md) and
show how the tradeoff changes when we already know some answers.

## Conclusion

The best use of inference depends on what we save by skipping a question. When a
person supplies each answer, the number of questions matters. When a service
answers a whole batch at once, the number of rounds may matter more. When a
processor can answer locally, it can be faster to repeat a comparison than to
look up whether we already know its answer.
