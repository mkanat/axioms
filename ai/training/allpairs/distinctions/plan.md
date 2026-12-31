# Same observations, three ways to open a cell

Can we measure directly what is lost by pooling occurrences for Mass, Mobility
and Meaning? In [Similarity from Symbols](../../../symbols.md), position can
refer to components within a Collection as well as words in a row. Use three
views of the [same case-folded text](../../corpus/links/index/README.md).

| Question | Fixed at the center                                                                              | Outcome inspected by the examiner                                        |
| -------- | ------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------ |
| Mass     | Two consecutive lowercase ASCII letters after deleting all other characters and token boundaries | Does a boundary in the supplied tokenization separate these two letters? |
| Mobility | Two given Masses in their observed order, hiding the distance between them                       | Were they adjacent or was there one intervening position?                |
| Meaning  | One linked token, with a given spelling and occurrence                                           | Which target key did the Wikipedia editor choose?                        |

Mass asks about the extent of a written unit. Mobility asks about two precise
placements, including punctuation. Treat a linked target only as an external
check on one aspect of reference. The link location supplies the use to inspect
and the target is an annotation. These three outcomes differ. We compare
constructions _within_ each question.

Take the immediately preceding and following positions outside the center, then
the next pair outward and so on through four on each side. Keep the two sides
distinct and use a common missing-position value beyond the edge of a paragraph.
For the hidden distance the left side is relative to the first anchor and the
right side to the second. No actual gap size is exposed in the coordinates.

For each center and each depth, retain the reference occurrences selected by the
visible Masses. Measure possible outcomes using the annotations on the matching
occurrences.

- **Pooled.** For every individual column, collect its outcomes. Intersect these
  sets. An outcome may rely on a different occurrence for each clue.
- **Sides.** Require all left clues at one occurrence and all right clues at one
  occurrence. The two occurrences may differ. Intersect the two outcome sets.
- **Joint.** Require all the clues on the very same occurrence before collecting
  outcomes.

All three agree at depth zero. At every depth the joint answer set must be a
subset of Sides, which must be a subset of Pooled. Each method can only lose
outcomes as it goes deeper. Check these implications on each individual case.
Compare the two directions where depth and construction change together. Record
empty, sole correct, sole wrong and multiple outcomes, and inclusion of the
held-out answer, regardless of multiplicity. These are properties of the labeled
observations. The labels are used only for set measurements. We supply no rule
for guessing an outcome absent from a set or choosing among multiple outcomes.

Use nested reference collections of about 1% and 10% of the 7 million training
articles for all three questions. In addition use every training article for the
sparser Meaning references. Sample by a fixed mixing function of article ordinal
before looking at the observations. Include every eligible placement within each
selected paragraph. On the test side exclude a paragraph if it
[occurred in 2026 training](../../corpus/links/README.md). For each remaining
article and question take one eligible placement, selecting by a deterministic
article-based index over the available placements. For Meaning take just
one-token links without regard to their destinations.

Primary comparison uses four columns on each side at 10% on cases with multiple
observed outcomes at the bare center. These can show a distinction that is
genuinely new to the additional columns. Also report all cases and a second
comparison on the same queries across scales, using the ambiguous centers at the
smallest scale. No tuning to the labels. These partitions have been used in
prior investigations. Repeat on invented data, compare with literal
intersections and keep the reference sizes. None of these counts tests whether
an observed association is necessary in English.
