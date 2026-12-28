# When should we add a second pivot?

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

A second pivot can save rounds. Adding it too early can cost a lot of questions.
For 500 Entities with distinct differences, we found a way to reduce both counts
relative to [parallel three-way quicksort](../README.md). We used the other
Entities' unfinished lists to choose pivots and switched from one pivot to two
near the end.

## One group, two pivots

When sorting Alice's list, suppose Bob and Carol are the pivots for a group of
eight. Compare Bob with Carol. Compare each of the other six with both Bob and
Carol. All thirteen questions can go out together. A single pivot would have
cost seven questions.

If Bob comes before Carol, the answers tell us who comes before Bob, who ties
with Bob, who falls between them, who ties with Carol and who comes after Carol.
The tie groups are finished. If Bob and Carol tie with each other, there's only
one tie group and the second pivot gave us no extra information.

We can obtain the same split by intersecting the intervals from two ordinary
three-way splits. Suppose each interval includes its lower endpoint and excludes
its upper endpoint. For each pivot, count the members before it and the members
tied with it, including itself. Those counts locate the three intervals. Each
member belongs to one interval from each split. Their intersection gives the
member's new group.

## Two uses for unfinished lists

**Choosing a pivot.** To estimate where Bob belongs on Alice's list, look up
where Alice currently falls on Bob's list. Use the midpoint of that interval as
a guess. Both positions involve the same difference $AB$. When differences are
assigned independently from a common distribution, a small $AB$ tends to put
Alice and Bob near the front of each other's lists.

For one pivot, pick the candidate whose estimate is closest to the middle of the
current group. For two, aim for the one-third and two-thirds marks in turn,
choosing distinct candidates. Use random priorities in the first round and to
break ties. We call this the **guided** choice.

**Skipping a question.** Suppose Bob's partially sorted list tells us $AB < BC$,
and Carol's tells us $BC < AC$. We can skip the question comparing $AB$ and
$AC$. This works whenever the two comparisons give a chain in either direction,
including ties. On a given list, members of different groups are already
ordered. Members of the same group are known to tie only when that group is
finished. We call this the **chain** check.

The guess helps us choose a question. Only the chain check lets us infer its
answer. Even if the two lists put each other at opposite ends, all the inferred
answers remain valid.

## Choosing how many pivots to use

We tried one pivot per unfinished group, two per group, and a simple **switch**.
Start with one. Once at most a quarter of the original $n(n-1)$ list entries
remain in unfinished groups, use two in every remaining group. At that point a
few slowly shrinking groups can still keep us waiting, but we have fewer entries
to compare with a second pivot. The cutoff is a design choice. We haven't
optimized it.

Each round processes every active group on every list. We check for chains using
only information from earlier rounds. Send all remaining questions together,
comparing the pivots to each other only once. Update the lists and repeat until
all groups are finished.

## Results

These are means over ten matched inputs with 500 Entities. Question counts are
rounded to the nearest integer. Times measure CPU computation with simulated
answers. All rows use the same [PyTorch prototype](../examples/multipivot.py).

### All differences distinct

| Pivots | Choice | Chain check | Questions | Rounds | CPU ms |
| ------ | ------ | ----------- | --------: | -----: | -----: |
| One    | Random | No          | 2,393,495 |   26.0 |   72.8 |
| One    | Random | Yes         | 2,371,336 |   26.0 |  109.2 |
| One    | Guided | No          | 2,271,260 |   23.9 |   81.0 |
| One    | Guided | Yes         | 2,264,620 |   23.9 |  118.2 |
| Two    | Random | No          | 2,855,198 |   14.6 |   84.1 |
| Two    | Guided | Yes         | 2,757,393 |   14.0 |  131.1 |
| Switch | Random | No          | 2,410,824 |   20.0 |   73.6 |
| Switch | Guided | No          | 2,279,233 |   19.1 |   83.1 |
| Switch | Guided | Yes         | 2,272,538 |   19.1 |  119.6 |

The guided switch without chain checks saved about **4.8% of questions and 26.5%
of rounds** compared with one random pivot. It cost 10.3 ms of extra
computation. If requesting more answers in a batch is free, waiting roughly 1.5
ms per round would be enough to offset that cost in this comparison.

With guided pivots, switching instead of keeping one pivot throughout cost about
8,000 more questions but saved nearly five rounds. Using two throughout saved
another five rounds at a much higher cost.

### Five equally likely difference sizes

| Pivots | Choice | Chain check | Questions | Rounds | CPU ms |
| ------ | ------ | ----------- | --------: | -----: | -----: |
| One    | Random | No          |   614,754 |    5.0 |   17.2 |
| One    | Random | Yes         |   587,488 |    5.0 |   23.0 |
| One    | Guided | No          |   606,543 |    5.0 |   21.5 |
| One    | Guided | Yes         |   591,988 |    5.0 |   26.5 |
| Two    | Random | No          |   902,648 |    4.4 |   23.1 |
| Two    | Guided | Yes         |   843,288 |    3.2 |   31.5 |
| Switch | Random | No          |   656,914 |    5.0 |   18.4 |
| Switch | Guided | No          |   643,928 |    4.4 |   20.9 |
| Switch | Guided | Yes         |   623,536 |    4.4 |   27.0 |

With only five sizes, even one pivot finishes in at most five rounds. Here the
guided switch with chain checks used **more** questions than one random pivot.
One random pivot with chain checks gave the fewest questions of the variants
tested. Which policy to use depends on the frequency of ties and the cost of
waiting.

## Limits and reproduction

The algorithm uses $O(n^2)$ tensor entries. Each round finishes at least one
rank in every active group. It takes at most $n-2$ rounds for $n\ge 2$, and at
most $O(n^3)$ questions. Choosing pivots by estimates needn't balance the
groups. We have no guarantee that the observed savings carry over to other input
distributions.

From the repository root run

```sh
uv run --group inference python ai/inference/heuristic/examples/multipivot.py 100 500 --samples 10
```

We used PyTorch 2.16.0 on an AMD Ryzen 9 9950X with eight CPU threads. The
prototype supports `--device cuda`. We haven't timed this prototype on a GPU.
The [GPU tests](gpu.md) use separate Vulkan kernels. The clock includes setup
and simulated answers and excludes input generation and verification. We used
seeds 42, 44, through 60 for the symmetric matrices and the next odd seed for
each initial shuffle. Every policy on a given input gets the same shuffle. All
final ranks were checked against direct sorting, including ties.

The program prints the number of Entities, whether ranks are distinct, the pivot
count (zero means switch), whether guidance and chain checks are on, then mean
questions, rounds and seconds. It also reports the variants omitted from the
tables.
