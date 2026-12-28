# When should we ask everything that's left?

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

Suppose we have eight questions left and plan to ask five now. We can prove that
those five will leave at least one question open whatever the answers are. If
waiting for a round costs as much as three questions, should we just ask all
eight?

Yes. Finishing now costs $8+3=11$. Following the plan costs at least
$5+1+2(3)=12$. We can make this decision without predicting anyone's answers.

## A rule that works on every input

We measure cost as $Q+\lambda R$, where $Q$ counts questions, $R$ counts rounds,
and $\lambda$ is the cost of one round in units of one question. This assumes
unlimited batch capacity and excludes computation time.

1. Have the current algorithm propose a batch of $b$ questions that passes the
   [independence test](batch_closest.md).
2. Count the $p$ questions needed to [finish in one round](prior_knowledge.md).
   For each pair of known equality classes whose order is unknown, count one
   question if representatives can be compared directly.
3. If $p>b+1+\lambda$, keep the proposed batch. We can stop counting as soon as
   we exceed this threshold.
4. Otherwise, in a temporary copy of our knowledge, give every proposed question
   a tie. If any required comparison is still open, replace the proposed batch
   with all $p$ questions. Otherwise keep the proposed batch.

Why ties? Each comparison adds arrows in both directions on a tie. Every path
that any combination of answers could produce is present in the copy. Thus any
comparison still open in the copy must also be open after the real answers
arrive. The original strategy must ask at least one more question in a later
round.

When we replace the batch, the original cost from here is therefore at least
$b+1+2\lambda$. The replacement costs $p+\lambda$, which is no larger. **On
every input we do at least as well as continuing with the proposed batch**,
provided the original strategy uses only the ordering assumptions. This
comparison is with that particular strategy. There may be a still better batch.

## A different rule for the worst case

Suppose the proposed batch passes the [independence test](batch_closest.md). All
$2^b$ strict combinations of its answers are possible. Each can be realized
without introducing new ties. Distinguishing them requires at least $b$
questions on some input, even if we change strategies.

Any strategy that can require a second round has a path with at least $b$
questions and at least two rounds. If it asks fewer than $b$ questions in its
first round, a path needing $b$ questions must continue. If it asks at least
$b$, take any path that continues.

Thus if $p\le b+\lambda$, finishing now is **optimal for the worst case from
this state**. It costs at most $b+2\lambda$, and no other one-round strategy can
use fewer than $p$ questions. This test can miss opportunities because the lower
bound $b$ can be weak. It can also cost more on a particular input where a
fortunate answer would have finished the search early.

## Results

We applied the first rule to [matching differences](adaptive_batch.md) on 30
Entities. Each row gives means over the same 50 inputs per model. Savings are
relative to continuing with matching. A win means a strictly smaller
$Q+\lambda R$ on that input.

| Differences | Round price | Questions | Rounds | Savings | Wins |
| ----------- | ----------: | --------: | -----: | ------: | ---: |
| Distinct    |    Original |  2,372.50 |  17.00 |         |      |
| Distinct    |          10 |  2,373.62 |  16.70 |    1.88 |   12 |
| Distinct    |         100 |  2,408.26 |  14.82 |  182.24 |   48 |
| Five sizes  |    Original |    953.90 |  13.18 |         |      |
| Five sizes  |          10 |    956.46 |  11.84 |   10.84 |   46 |
| Five sizes  |         100 |    996.98 |  10.04 |  270.92 |   50 |

The choice of baseline matters. At price 100 the first rule never changed the
original unlimited batch strategy on these inputs. The worst-case rule sometimes
did worse on individual inputs. At price 10 it increased cost on 15 of the 50
distinct inputs with matching.

Run [last_round.py](../examples/last_round.py) from the examples directory. Omit
`--matching` to use the original unlimited batches.

```sh
python3 last_round.py --matching --samples 50
python3 last_round.py --matching --samples 50 --minimax
```

The script uses a fresh generator seeded with 42 for each model, then draws
successive inputs. It checks every final answer against the original ranks. It
shares strategy prefixes across prices and continues the original search for
comparison. To use the rule online, call `final_batch` before sending a batch
and use its replacement if it returns one. Counting open pairs can take a full
scan of all questions. When answers are cheap, this computation can outweigh the
savings.
