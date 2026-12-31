# Should a writer complete the returning Collection?

The [natural occurrences study](../natural/plan.md) asks how often a repeated
beginning leads to a repeated six. The [free writing experiment](../plan.md)
checks unsupported repetitions within a writer's own draft. Here a writer can
deliberately **choose** a repeat over a competing continuation. We count useful
changes and damage on the same openings. This design precedes development
scoring here. The parent studies have already reported many development results.

In [Similarity from Symbols](../../../../../symbols.md#4-combining-the-matrices)
a placement in one sentence gives evidence about Mobility in other sentences.
Use a paragraph as the sentence. Let G be a contiguous Collection of six real
positions. If the start of a second copy is d positions after the first, its
midpoint is also displaced by d. We can ask whether d occurs in M(G,G) in
training. This question is symmetric under exchanging the two Gs and reversing
the sign. It tests the **magnitude** of a displacement in the forward direction.
We cannot claim to distinguish either sign with a symmetric cell.

## Every opening is a decision

Consider an invented prompt.

> they closed the road for repairs but planned to reopen it soon . they closed
> the

Here G is `they closed the road for repairs`. The suffix of three visible
positions could continue with `road for repairs`. A different paragraph might
continue with `bridge for maintenance`. End is a possible answer too. Does
seeing G return at this distance in other paragraphs help a writer decide?
Reusing one earlier occurrence is a very weak claim about Meaning.

Follow [the common positions](../../../files.md). Use every opening, even
immediately before End. Give the writer no indication of length left. Number
positions from zero. With h = 3, take every opening whose final h positions
match the first h of an earlier G, with start-to-start displacement d from 6
through 30. Use only the current paragraph in locating G. This is the primary
population. Test h = 5 separately. The required continuation has L = 6 − h
positions. In two further populations allow overlaps only, 6 − h ≤ d ≤ 5. This
keeps all of the earlier G visible at decision time. Never pool overlapping and
disjoint cases or pool h = 3 with h = 5. Any one opening counts once per
population, even if several Gs qualify.

Take the nearest qualifying d **before** consulting training. Write G[h:] when
the test in question passes. Otherwise retain the ordinary reply. On an ordinary
immediate End retain that End even if the test passes, except under the explicit
free-End arm. Other early endings may be replaced. An abstention counts as a
miss and can be replaced. The intervention only offers L real positions. Keep
the first L positions or earlier End from the ordinary writer on the remaining
openings. Initial assessments end there.

The ordinary writers are [Combined](../../../combined/plan.md), the
[direct article writer](../../../history/plan.md),
[Strong](../../../literal/strong.py) and One. Use the whole-Collection ballot
for supplying the missing three, and the corresponding next-position ballot for
the missing one. Also measure the next position after h = 3 against the
next-position ballot. The [pilot](../../../files.md) uses Short in place of
Strong.

## What makes the writer intervene?

Use the [independent training observations](../natural/interval.md). The main
question is whether **exact** improves the ordinary Combined answer through L or
earlier End after h = 3. Compare to the following policies.

| Policy    | Observation required for the nearest G                                       |
| --------- | ---------------------------------------------------------------------------- |
| copy      | None                                                                         |
| seen      | G anywhere in training                                                       |
| any       | A second G at any distance 1 through 30                                      |
| near      | A second G at d−1 or d+1, excluding zero and allowing 31                     |
| halves    | Each constituent triple repeated at d, possibly separately                   |
| visible   | After G, its first h again at d with room in training to complete the six    |
| exact     | G again at d                                                                 |
| intact    | The proposed G…G including every intervening position                        |
| varied    | Exact with at least two different intervening sequences                      |
| elsewhere | Exact with at least one intervening sequence different from the one supplied |
| shift     | Exact, but move the **answer** back one position, G[h−1:5]                   |
| free      | Exact, allowing a change of immediate End                                    |

Under **elsewhere**, intact evidence can coexist with another interval. When
there is no intact witness, any exact witness counts. Five or fewer spaces
between starts leave overlap, and six makes the two copies consecutive. In both
cases exact implies intact, with no intervening text to vary.

When several Gs occur, three additional trials may bypass the nearest one. Take
all candidates with exact evidence in training. **First** uses the smallest
qualifying d. **Last** uses the largest. **Majority** requires the same
continuation at strictly more than half these displacements, taking its smallest
qualifying d. Count each displacement once. With no accepted proposal retain the
ordinary reply. These are checks on the rule for resolving collisions.

## Separation, comparisons and dependence

Collect candidate questions from a left-to-right stream of Masses. For every
qualifying G form the whole hypothetical span using only the visible text, even
when the next Mass will be End. Obtain training evidence from the sorted,
deduplicated [cache](../natural/cache.py) by exact key only. Missing answers are
fatal. Only the questions already collected may be looked up. The training scan
takes hypothetical spans and the training text alone. No author labels, corpus
counts of questions, article identities, paragraph lengths, or received answers
enter the test for intervention.

Record the proposed positions and all accepted changes against the already
issued ordinary replies before opening any scoring files. Check paired gains and
losses, real positions only as well as through End, articles gaining and losing,
largest contributors, and the first eligible or changed opening per article. The
overall effect across all common positions is the same net number of changes,
since other decisions are retained. Also check a disjoint subset of targets in
each paragraph and separate collisions. Use the
[natural study's](../natural/plan.md) marker, plain, sparse and clear-plain
definitions. Check alphabetic Gs separately. Count a new start of a repeated run
when the two positions immediately before the starts differ or the first start
is the beginning of the paragraph.

Compare exact and neighboring evidence among their disagreements, including a
check conditioning on the same G. Report how often the question had been
observed through h only, and what happens with and without intact evidence. A
benefit on raw article text need not survive exclusion of formulae, training
overlap or particular Collections. A claim about the value of using a
displacement depends on the comparisons to ignoring or changing it.

## After writing the first three

On the first disjoint h = 3 **change** from Combined whole to exact in each
article, also generate freely through End, abstention or position 36. Select
these before seeing outcomes. Report changes relative to the population of
eligible openings. The selected group contains only disagreements, and cannot
estimate the overall writing success rate. Give Combined whole and the exact
trial the same first three-position commitment, then reopen on their respective
words every three positions. Include the original six-position cadence
separately. Compare using exact only on the first step, at every step, and at
every step requiring that the earlier G lies wholly inside the original visible
prefix. Recheck the actual generated prefix for each intervention. No generated
word serves as a training witness to a displacement.

Compare complete prefixes including the first mistake, correct End, early
stopping, length and repeated runs on matched lengths. Show subsequent choices
at a few concrete disagreements. A high rate of supported returns is compatible
with very poor continued writing. Agreement with an author does not establish
grammaticality, factual accuracy, intended meaning or uniqueness.
