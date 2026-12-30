# Minimum number of decisions preserving all inferences

**Replacing individual decisions by simple Collection decisions saves zero
additional decisions once redundant comparisons have been removed.** This holds
even for arbitrarily nested Collections. It applies when the new record must
give the same inferences for _every_ question about the original Entities and
their Collections, in any number of dimensions.

A different goal is to preserve only the individual answers. A representation
specialized for that goal can impose extra geometric facts that would change the
possible answers to Collection questions.

## The exact count

Start with a finite, consistent list of individual Entity decisions. Make one
vertex for each observed unordered Entity pair and join ties into groups. Direct
preferences from shorter to longer. A **cover** is a strict arrow between groups
for which there is no other directed path between those groups. Count duplicate
arrows only once.

Let $v$ be the number of vertices before merging, $g$ the number of groups and
$h$ the number of covers. The minimum number of decisions in an equivalent
record is

$$
(v-g)+h.
$$

The minimum counts decisions, regardless of how many bytes a decision takes. It
assumes a finite list of ordinary Similarity answers about the same Entities. A
program that generates many answers from a formula can have a much shorter
description.

### Achieving the count

Keep a spanning tree of ties in each group and one original decision per cover.
Paths through those trees and covers recover every deleted answer. The two lists
therefore admit exactly the same drawings. They continue to agree after adding
any further decisions.

Even if each participant has to be a pair, one simple Collection answer can
express each retained comparison. Have $(B,C)$ compare $(A,C)$ with $(A,B)$.
This compares $AB/2$ with $AC/2$ and gives exactly A's answer about B and C.

### Why fewer decisions cannot work

A replacement that preserves every inference must imply every original decision.
Each replacement decision must also follow from the original record, since it
too is the answer to a question. Thus the lists must admit the same drawings.

Use one coordinate for each squared distance, including unobserved pairs. Every
Similarity answer tests the sign of a
[linear form](../../../../../collections/decisions.md) in these coordinates. All
sufficiently small perturbations of equal positive squared distances give valid
drawings. For example, the Gram matrix anchored at one vertex of the regular
simplex is positive definite, and it stays positive definite in a sufficiently
small neighborhood.

**Ties.** Assign the groups slightly different values in topological order in
this neighborhood. Unobserved distances may vary independently. The original
ties define a linear subspace of codimension $v-g$. All original preferences
hold strictly on a relatively open part of this subspace. Every replacement tie
must vanish there, hence on the entire subspace. With fewer than $v-g$ ties
there is a direction that preserves all replacement ties while breaking an
original tie. A small enough step keeps all strict preferences and gives a valid
drawing. Thus at least $v-g$ ties are necessary.

**Preferences.** For each cover, make a drawing where its endpoints tie, all
other covers hold strictly and the original ties still hold. Identifying the
endpoints of a cover creates no cycle after dropping that arrow, since a cycle
would give another path between them. Assign the resulting groups values in
topological order near the regular simplex.

Each such drawing must fail at least one replacement preference. The replacement
ties all hold by the subspace argument. No single replacement preference can
reject two of these drawings. The average of their squared distance vectors is
still in the neighborhood and satisfies every original cover strictly. But a
linear form failing the same strict test at both endpoints would also fail it at
their average. Thus the replacement needs at least $h$ preferences.

## Four equally spaced Entities

In the individual answers for A, B, C, D in that order at equal intervals,
$AB=BC=CD$. The tied group is shorter than either $AC$ or $BD$, and each of
those is shorter than $AD$. There is no individual comparison forcing $AC=BD$.
This gives **two ties and four covers**, hence six decisions.

The
[three simple Collection decisions](../../../../../../inference.md#minimum-decisions-with-collections)
that impose the straight line reproduce all twelve individual answers. They also
imply that A ties B with the midpoint of A and C. Yet the same twelve answers
allow squared distances $AB^2=BC^2=CD^2=1024$, $AC^2=BD^2=1025$, $AD^2=1026$.
There A strictly prefers the midpoint. The three-decision description cannot be
used as evidence for answering Collection questions about the original record.

## Checks

On
[Space AI's word file](https://github.com/mkanat/space-ai/blob/f2d6e7a/space/words.csv)
there are 30,206 observed distances and 27,161 groups. The [check](check.py)
retained 3,045 ties and 31,643 covers. The minimum is **34,688 of 34,691
decisions**. Data rows 15,843, 18,078 and 18,171, counting the first decision as
row one, were redundant. We replayed all 34,691 answers using the retained list.
This count concerns the current partial record. It does not claim every word
question is forced.

For four Entities the check enumerated all 4,683 weak orders of the six
distances. These give 3,147 distinct labeled sets of individual answers.

| Minimum decisions preserving all inferences | Individual answer sets |
| ------------------------------------------: | ---------------------: |
|                                           5 |                  2,829 |
|                                           6 |                    300 |
|                                           7 |                      0 |
|                                           8 |                     18 |

For every set the check confirmed that every subset with one fewer individual
decision still allowed another answer set. It then tested all 195 distinct
simple comparison forms from
[the question generator](../../../../../collections/decisions.py). It assigned
squared distances 1,024 through 1,029 in topological order, perturbed one group
at a time by one half, and formed one boundary drawing per cover and the average
of every two boundary vectors. These examples are realizable. Their anchored
Gram matrices differ entrywise by at most nine from the equal-distance matrix
with least eigenvalue 512, so the three-by-three perturbation cannot remove
positive definiteness.

Among tests agreeing on the interior examples, the equality forms had rank $v-g$
and rejected no boundary drawing. Each preference rejected at most one, and all
boundary drawings could be excluded. Finite samples can leave extra candidates.
The proof above covers every possible replacement.

Run from the axioms root using the standard library and the pinned word file.

```sh
.venv/bin/python -m ai.inference.experiments.algorithms.compiler.collections.preserve.check "$HOME/projects/space-ai/space/words.csv"
```
