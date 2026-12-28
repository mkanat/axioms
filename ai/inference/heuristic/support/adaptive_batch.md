# When should Closest Rank wait for an answer?

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

Suppose we plan to compare $AB$ with $AC$. Should we also compare $AC$ with $AD$
now? All nine combinations of answers are possible if we know nothing else. Yet
the first answer can change where $AC$ falls in our estimated ordering. Once we
know it, we might prefer to compare $AD$ with something else.

We tried a simple rule. **After choosing a question, wait for its answer before
using either of its differences again.** This lets the relationships we know
determine how many questions go into a batch.

## The algorithm

Begin each round with the current [Closest Rank](../README.md) scores.

1. On each Entity's list, keep one member of each group of differences known to
   be equal. Sort by score and offer the unanswered comparisons between
   neighbors. Consider these candidates across all lists in order of increasing
   score gap, breaking ties alphabetically.
2. Skip a candidate if either difference, or any difference known to equal it,
   already appears in the batch. Also skip it if the
   [temporary tie test](batch_closest.md) rejects it.
3. Otherwise accept it. Mark both groups as used for this round and record a tie
   in a temporary copy of what we know.
4. Ask all accepted questions together. Discard the copy, update the real scores
   using the answers, and repeat until there are no candidates left.

This is a greedy matching on the groups of equal differences. With $c$ groups we
can ask at most $\lfloor c/2\rfloor$ questions this round. We can use the same
**Entity** repeatedly. For example, $AB$ versus $AC$ and $AD$ versus $AE$ can
share a batch.

The two checks in step 2 serve different purposes. Matching gives the scores a
chance to change. The temporary tie test prevents us from asking a question that
could become redundant within the batch. Even disjoint pairs need that test.
Suppose $AB < AD$ and $AC < AE$. If the first question gives $AD < AC$, then
$AB < AE$ follows immediately, though these two questions use four distinct
differences.

Every round with unfinished work accepts at least the first candidate. The
[neighbor argument](experiments.md) guarantees that an open question always
supplies a candidate somewhere. The strategy therefore finishes.

## What happened on 30 Entities?

We ran every strategy on the same 20 inputs in each model. Each cell gives
**mean questions / mean rounds** and mean elapsed milliseconds on a CPU. The
fixed limits cap the number of questions accepted by the original batching
algorithm in each round. The sequential implementation asks one question at a
time.

| Closest Rank policy |      Distinct ranks |     ms |          Five ranks |    ms |
| ------------------- | ------------------: | -----: | ------------------: | ----: |
| Sequential          | 2,461.35 / 2,461.35 | 120.21 | 1,012.40 / 1,012.40 | 48.35 |
| Limit 16            |   2,490.95 / 156.90 |  71.91 |    1,058.90 / 67.15 | 30.24 |
| Limit 64            |    2,510.25 / 41.25 |  42.23 |    1,082.80 / 18.20 | 20.75 |
| Limit 128           |    2,531.80 / 22.20 |  41.38 |    1,108.80 / 10.00 | 22.82 |
| Limit 256           |    2,582.15 / 13.10 |  47.19 |     1,116.35 / 6.85 | 30.00 |
| Uncapped            |    2,582.25 / 10.30 |  57.10 |     1,094.85 / 5.00 | 38.90 |
| Matching            |    2,368.55 / 17.20 |  31.81 |      954.45 / 13.00 | 13.81 |

Matching asked fewer questions than every tested batch limit on all 40 inputs.
It also asked fewer than sequential Closest Rank on 39 of the 40. Waiting after
each individual question gives us more chances to choose well, but Closest Rank
can still choose poorly. These measurements compare heuristics.

**When does the extra waiting pay off?** Suppose each question costs one unit
and each round costs $w$ additional units, excluding computation. On the
distinct-rank sample, matching saved 213.70 questions at the cost of 6.90
additional rounds compared with uncapped batching. Matching therefore cost less
on average when $w < 213.70/6.90 \approx 31$. With five ranks the threshold fell
to $140.40/8 = 17.55$. To include computation, add the elapsed time in the table
after converting to the same units.

## When does matching lose?

If every difference is equal, uncapped batching settles all 30 Entities in one
round. Matching needs ten rounds. Both ask 434 questions. If instead every
difference has a distinct rank increasing in alphabetical order, uncapped
batching needs 958 questions in eight rounds. Matching needs 2,340 questions in
17 rounds.

We also checked all 3,147 answer sets for four Entities, counting each once.
Matching averaged 8.05 questions, between sequential Closest Rank at 7.91 and
uncapped batching at 8.25. Its worst case was 11 questions. The
[optimal strategy](frontier.md) guarantees ten in four rounds.

## Reproducing the results

Run the [Python prototype](../examples/adaptive_batch.py) from the examples
directory.

```sh
python3 adaptive_batch.py
python3 adaptive_batch.py --examples
```

The first command uses seeds 1000 through 1019 after exploratory tests on
separate inputs. Each seed gives a uniform permutation of the ranks or
independent uniform draws from five ranks. We rotate the order in which the
policies run and verify all final answers. Times include setup, planning and
simulated answers, excluding input generation and final checks. We used Python
3.14.11 on a Ryzen 9 9950X. The second command checks the small cases and
structured inputs. Its output uses 1 for sequential, 0 for uncapped and `None`
for matching.
