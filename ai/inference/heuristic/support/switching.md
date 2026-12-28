# When should we stop matching and send larger batches?

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

[Matching](adaptive_batch.md) gives a difference just one question per round.
Late in the search this can leave us waiting for answers about only a handful of
differences. We tried switching to [uncapped batches](batch_closest.md) when the
proposed matching shrinks. **At intermediate prices for a round, switching
sometimes beat both policies on the very same input.**

## The rule

Each question costs one unit. Each round costs another $\lambda$ units. Assume
unlimited batch capacity. Keep the same graph of known comparisons throughout
the search. Let $m=\binom n2$ be the original number of differences.

1. Propose a matching. If it contains at most $m/8+4\lambda$ questions, discard
   it and use uncapped Closest Rank for this and every later round. Uncapped
   batches still have to pass the temporary tie test.
2. Apply the [worst-case final batch test](last_round.md). Group differences
   known to be equal. Count one question for each pair of groups we can compare
   directly whose order is still unknown. If this count is at most $b+\lambda$,
   where $b$ is the proposed batch size, ask all those questions now. Otherwise
   send the proposed batch.
3. Update the graph with the answers and repeat until every list is settled.

The threshold is a heuristic. A matching can use at most $m/2$ questions. We
start with a quarter of that capacity and switch earlier when waiting costs
more. We chose the constants after exploring different switch points on four
30-Entity inputs per model, seeds 0 through 3. We haven't optimized them. For 30
Entities at price 25, the cutoff is 154 questions. The answers determine when we
reach it. The switch changes how we select questions and preserves everything
we've already inferred.

## Does switching pay?

We gave **all three policies the same final batch test**. This isolates the
benefit of changing how we form ordinary batches. The table gives mean
$Q+\lambda R$ for $Q$ questions and $R$ rounds. Wins count inputs on which
switching strictly beat both alternatives.

| Entities | Differences | Round price | Matching | Uncapped |  Switch |  Wins |
| -------: | ----------- | ----------: | -------: | -------: | ------: | ----: |
|       12 | Distinct    |           4 |   290.85 |   287.45 |  285.80 | 11/20 |
|       12 | Five sizes  |           4 |   174.80 |   172.95 |  167.15 | 12/20 |
|       30 | Distinct    |          10 |  2527.90 |  2671.85 | 2522.50 | 18/20 |
|       30 | Five sizes  |          10 |  1067.40 |  1145.80 | 1036.85 | 20/20 |
|       30 | Distinct    |          25 |  2763.45 |  2811.90 | 2733.40 | 20/20 |
|       30 | Five sizes  |          25 |  1231.80 |  1226.35 | 1170.55 | 18/20 |
|       50 | Distinct    |          70 |  9117.67 |  9474.83 | 9034.67 |   6/6 |
|       50 | Five sizes  |          70 |  3531.50 |  3531.83 | 3296.50 |   6/6 |

For 30 Entities with five difference sizes at price 25, switching asked 1,014.30
questions in 6.25 rounds on average. Relative to matching, spending 57.50 extra
questions saved 4.75 rounds. Relative to uncapped batching, waiting 1.10 extra
rounds saved 83.30 questions.

The advantage depends on the price and input. At price zero, switching asked
5.67 more questions on average than matching on the 50-Entity inputs with five
sizes. At price 50 with 30 Entities it chose uncapped batches immediately. When
differences increased in alphabetical order, uncapped batching cost 1,149 units
at price 25 for 30 Entities. Switching cost 2,718. A small matching tells us
little about whether the order of the labels is informative.

The results exclude planning time. The prototype builds both batches on the
round when it switches. The final batch test can also scan every question. Use
these results when asking and waiting dominate computation. For local
comparisons see the [hardware measurements](hardware.md).

## Reproduction

Run [switching.py](../examples/switching.py) in the examples directory. Each
model uses consecutive seeds starting at 2000, drawing either a random
permutation or independent uniform values from five levels. Each policy gets the
same inputs. The program checks every final comparison against the hidden order.

```sh
python3 switching.py 12 --prices 4
python3 switching.py 30
python3 switching.py 50 --prices 0 70 --samples 6
python3 switching.py 30 --examples --prices 25
```
