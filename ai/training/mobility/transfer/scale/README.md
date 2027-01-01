# Does more evidence make signed neighbors transferable?

Only **14 of 96** high-coverage substitutions were grammatical when the
replacement needed a new signed position. Even with 1,000 or more shared
positions, just 11 of 68 passed. More text raised overlap scores without a
comparable increase in grammatical substitutions.

## What was tested?

Take each word A's set of distinct immediate neighbors, tagging each with the
position of A relative to it (+1 or −1). Preserve tokens and case, including
punctuation. Stop at PG-19 paragraph boundaries. Choose the other word B
covering the largest fraction of A's set. Also try restricting B's set size to
between half and twice A's. Call this the **matched** choice. Resolve ties
alphabetically. Neither rule sees the test context.

The [plan](PLAN.md) fixed the 2,048 most frequent lowercase alphabetic words of
the first million PG-19 training tokens as the vocabulary at every size. Finish
the paragraph at each cutoff, giving 1,000,111, 10,000,071 and 100,000,002
tokens. Test every internal vocabulary occurrence in capitalized 8–30 token
Brown test sentences ending in a period. Exclude the three
[documents with known overlap](../../../corpus/overlap.md). This leaves 29,585
positions from 49 documents and 1,684 source words. Weight each occurrence
equally.

**High coverage** requires at least 100 distinct shared positions and at least
90% coverage of A. **New** means B lacks at least one signed position needed
here. **Separate** means both were observed, but never together. **Joint** means
the entire three-token sequence was observed. Determine these classes only after
choosing B.

| Training | Median coverage | B is `and` |  High | High, joint | High, separate | High, new |
| -------- | --------------: | ---------: | ----: | ----------: | -------------: | --------: |
| 1M       |           62.4% |     21,804 |     0 |           0 |              0 |         0 |
| 10M      |           76.3% |     23,695 |   790 |         160 |            481 |       149 |
| 100M     |           81.7% |     24,657 | 6,038 |       1,639 |          3,875 |       524 |

Every high-coverage choice at either size was at least ten times as frequent as
A. At 100M, 5,214 of the 6,038 chose `and` and 5,940 had reverse coverage of at
most 10%. Matching set sizes gave **zero** high-coverage choices at all three
sizes. Directional coverage can grow simply because the replacement has been
observed in many more positions.

## Primary test

The 524 qualifying new positions at 100M involved 334 source words. Uniform
sampling with replacement gave 96 draws, 91 distinct positions, 81 source words
and 39 documents. The replacements were `and` (80), `the` (14) and `of` (2).
Shared positions ranged from 327 to 20,323. Of the 28 draws below 1,000 shared
positions, three passed.

With fixed labels on this finite population, independent draws make the failure
count binomial. Reject 95% grammaticality at ten definite failures in 96, a
one-sided size of 2.19% and 92.52% power at 15% definite failures. There were
**82 definite failures and no uncertain cases**. Even allowing uncertain cases
to pass, the one-sided p-value is below 10⁻⁹⁰. Resampling whole documents gives
a descriptive 95% range of 8.0–21.5% grammatical. Neither calculation covers
reader bias or a new collection of documents.

Even without a sampling model, the two readers both rejected **72 distinct
positions out of the 524 eligible**. At most 26 failures would be compatible
with 95% grammaticality, even if every unreviewed position passed.

The same word pair shows why a high score can fail. The word `the` covers 13,689
of the 15,093 signed positions of `such`. Replacing `such` yielded
`the self-deception` in a grammatical sentence (judgment 252), but changed
`aircraft such as` to `aircraft the as` in another (197).

An exploratory check raised coverage to 95% after inspecting the available
counts. Of 440 qualifying slots at 100M, only 32 required a new signed position.
Reviewing **all 32** across 23 documents gave two grammatical, 24 failed and six
uncertain. Even granting all six gives only 8/32. Five outputs had already been
judged in the planned samples.

## Paired comparison

A second random sample used the same 96 slots from 44 documents at every size,
without filtering on coverage or sightings. Entries by sighting show grammatical
outputs over attempts. All outputs changed one word. There were no exact
reproductions or abstentions.

| Training | Rule    | Grammatical | Failed | Uncertain | Joint | Separate |   New |
| -------- | ------- | ----------: | -----: | --------: | ----: | -------: | ----: |
| 1M       | Free    |          31 |     60 |         5 |   2/5 |    14/42 | 15/49 |
| 1M       | Matched |          58 |     33 |         5 |   5/7 |    11/19 | 42/70 |
| 10M      | Free    |          32 |     59 |         5 |  3/10 |    25/64 |  4/22 |
| 10M      | Matched |          61 |     33 |         2 | 12/15 |    23/36 | 26/45 |
| 100M     | Free    |          32 |     60 |         4 | 10/22 |    20/64 |  2/10 |
| 100M     | Matched |          56 |     38 |         2 | 19/26 |    21/42 | 16/28 |

Moving from 1M to 100M changed 11 free choices, gaining two grammatical outputs
and losing one. The matched rule changed 61, gained nine and lost 11. The
respective 95% ranges for the change in percentage points were −2.2 to +4.9 and
−10.4 to +5.4. These descriptive comparisons have little power for small
improvements.

Switching from free to matched gained 35 and lost eight at 1M, gained 35 and
lost six at 10M, and gained 32 and lost eight at 100M. The last change was +25
points (95% range +12.1 to +37.4). All ranges use 5,000 bootstrap samples of
Brown documents, retaining each document's draws and pairings. Count only
grammatical decisions as successes. The matched choice improved overall grammar
while scoring lower on directional coverage. Nothing here rules out other
position definitions or tests of restricted word classes.

## Review and reproduction

Two GPT-6.2 Sol readers at high effort independently evaluated each distinct
sentence. Each saw only shuffled IDs and text, with the grammar rubric in the
[plan](PLAN.md). They agreed on 369 of 400. A third reading resolved the 31
differences from the sentence alone. Ambiguous fragments and possible uses of
`and` as a noun account for several uncertain decisions. The
[judgments](judgments.tsv) record the ID, first reader, second reader and
resolution, using G for grammatical, F for definite failure and U for uncertain.
Repeated outputs share one decision.

After [preparing Brown and PG-19](../../../corpus/README.md), run from the
repository root.

```sh
python3 -m unittest ai.training.mobility.transfer.scale.test_generate
python3 -m ai.training.mobility.transfer.scale.generate
python3 -m ai.training.mobility.transfer.scale.report
```

The report regenerates the review packets in `tmp/mobility-scale` and uses the
saved judgments. The packed overlap counts gave byte-identical decision records
to a separate run using literal set intersections at all three sizes.
