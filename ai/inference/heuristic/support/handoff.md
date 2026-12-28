# Should we try matching before choosing a pivot?

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

[Matching](adaptive_batch.md) lets us sample answers on many lists at once.
[Quicksort](multipivot.md) can settle a whole group of ties with one pivot.
Could we start with matching and switch to quicksort when ties are common?

We tried the following rule.

1. Ask one batch using matching. If fewer than one in ten answers are ties, keep
   using matching. Otherwise, switch to quicksort.
2. When choosing a pivot, score the differences as in
   [Closest Rank](../README.md#closest-rank). Pick the middle member of each
   unfinished group in score order, breaking ties randomly.
3. Compare the other members to the pivot. Skip comparisons settled by earlier
   rounds and ask only once per pair of known equality classes across all lists.
   Record the answers and everything they imply.
4. Repeat from step 2 on each unfinished group.

The threshold is a guess. A tie rate of one in ten is what we'd expect from
independent differences drawn uniformly from ten sizes. We never use that guess
to infer an answer.

## Does the first round pay for itself?

To isolate the price of sampling, compare starting with pivots immediately
against **always** switching to pivots after one matching batch. Both versions
keep the same graph of known comparisons. We also tested the rule above and two
strategies that stay with Closest Rank throughout.

Each cell gives **mean questions / mean rounds** for 40 inputs with 30 Entities.
We generated a random strict ordering or drew each difference independently and
uniformly from the indicated number of sizes.

| Strategy                      |      Distinct |      20 sizes |      5 sizes |      2 sizes |
| ----------------------------- | ------------: | ------------: | -----------: | -----------: |
| Matching                      | 2,368 / 16.90 | 1,713 / 17.15 |  949 / 13.03 |  580 / 10.18 |
| Uncapped Closest Rank         | 2,584 / 10.33 |  1,928 / 8.30 | 1,105 / 5.03 |   650 / 2.00 |
| Pivots immediately            |  3,407 / 8.58 |  2,627 / 6.78 | 1,562 / 3.98 | 1,007 / 2.00 |
| Always switch after one batch |  3,510 / 9.43 |  2,713 / 7.63 | 1,632 / 5.03 | 1,039 / 3.00 |
| Switch at 10% ties            | 2,368 / 16.90 | 1,713 / 17.15 | 1,632 / 5.03 | 1,039 / 3.00 |

**The first batch cost more than it saved.** For every distribution, switching
after one batch took more questions and more rounds on average than starting
with pivots. With five sizes, the threshold rule even used the same mean number
of rounds as uncapped Closest Rank while asking 527 more questions on average.

Matching spreads its questions across disjoint differences. A pivot needs many
comparisons involving the _same_ difference. Even when the sample correctly
signals frequent ties, it does little of the work the next strategy needs.

These results concern one handoff and four distributions. They exclude planning
time. In particular, every strategy here stores full reachability, so this
experiment doesn't measure the memory advantage of ordinary quicksort.

Run `python3 handoff.py` in the examples directory. The
[experiment](../examples/handoff.py) uses seeds 0 through 39 for inputs and 1000
through 1039 for pivot tie breaking. It verifies every final comparison against
the simulated answers.
