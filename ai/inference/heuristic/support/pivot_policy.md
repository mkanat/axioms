# How much should we spend to save a round of quicksort?

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

Near the end of [parallel quicksort](multipivot.md), one unfinished group can
hold up every list. If a round costs as much as 100 questions, it may be worth
asking all 45 questions in a group of ten to finish now. A group of 100 would
cost 4,950 questions to finish, but adding a second pivot costs just 98 extra
questions. We can make that choice again after every batch.

## The rule

Let $\lambda$ be the price of one round in units of one question. For every
unfinished group of size $m$, compute three counts. Add them across all groups
on all lists, since they share the same round trip.

| Action                         | Questions per group |
| ------------------------------ | ------------------: |
| One pivot                      |               $m-1$ |
| Two pivots                     |              $2m-3$ |
| Finish by comparing every pair |          $m(m-1)/2$ |

1. Start with the total for one pivot and add $\lambda$ to get this round's
   question budget.
2. If the total to finish fits the budget and the final batch fits in memory,
   ask it. Each member's rank is the group's starting position plus the number
   of members strictly ahead of it.
3. Otherwise, use two pivots per group if that total fits the budget. Use one if
   it doesn't. Partition the groups and repeat.

The [prototype](../examples/pivot_policy.py) caps the final batch at $n(n-1)$
questions to keep storage quadratic. It computes the totals from the sizes of
the remaining groups before generating any questions. Pivots use the same
estimates from the other lists as in the [earlier experiment](multipivot.md).

If one pivot would require another round, finishing within this budget is at
least as cheap as continuing with that pivot. But ties can let a single pivot
finish a large group immediately. And a second pivot might save no rounds at
all. This rule is a heuristic. A [stronger test](last_round.md) is available
when we can prove another round is necessary.

## Which change helped?

We measured mean cost $Q+\lambda R$ over ten inputs with 500 Entities, rounded
to the nearest question. $Q$ counts questions and $R$ counts rounds. The
comparison assumes unlimited service batch size and ignores computation time.
All methods use guided pivots without cross-list chain checks.

| Method                                        | Distinct, $\lambda=10{,}000$ | Distinct, $\lambda=100{,}000$ | Five sizes, $\lambda=10{,}000$ | Five sizes, $\lambda=100{,}000$ |
| --------------------------------------------- | ---------------------------: | ----------------------------: | -----------------------------: | ------------------------------: |
| One pivot                                     |                    2,510,260 |                     4,661,260 |                        656,543 |                       1,106,543 |
| Two pivots                                    |                    2,908,040 |                     4,168,040 |                        905,405 |                       1,193,405 |
| Add a second when a quarter of entries remain |                    2,470,233 |                     4,189,233 |                        687,928 |                       1,083,928 |
| One pivot with the option to finish           |                    2,431,461 |                     3,605,071 |                        656,543 |                       1,160,349 |
| All three actions                             |                    2,426,994 |                     3,539,244 |                        658,172 |                       1,086,462 |

**With distinct differences, most of the gain came from knowing when to
finish.** At the higher price, one pivot took 23.9 rounds on average. Letting it
finish directly cut that to 13 rounds. Allowing a second pivot reduced it to 12
at the cost of about 34,173 additional questions.

With five equally likely sizes, one pivot already finishes in at most five
rounds. At the higher price, adding just the option to finish cost about 53,806
extra questions and saved no rounds. Try the simpler one-pivot or quarter-switch
strategy first when ties are common.

## Reproduction

From the repository root run

```sh
uv run --group inference python ai/inference/heuristic/examples/pivot_policy.py 100 500 --prices 10000 100000
```

The output lists size, whether differences are distinct, price, method, mean
questions, mean rounds and mean cost. Each input uses a symmetric matrix drawn
with an even seed from 42 through 60. Every method uses the next odd seed for
the same initial shuffle. The program checks every rank against direct sorting.
