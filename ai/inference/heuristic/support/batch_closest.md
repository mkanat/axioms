# How many Closest Rank questions can we ask at once?

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

On the same 100 Entities as the [strategy guide](../README.md), we settled all
485,100 questions in **14 rounds**. We asked about 6% more questions than
sequential Closest Rank.

## How to avoid wasting a question

Suppose we want to ask Alice whether she's more like Bob or Carol, and whether
she's more like Carol or David. Can we also ask about Bob and David?

If Alice favors Bob over Carol and Carol over David, we already have the third
answer. We'd like to avoid that risk, whatever the answers turn out to be.

Here's a simple test. Make a temporary copy of everything we know. Every time we
choose a question for this round, **pretend the answer is a tie**. Work out what
follows. Add another question only if it's still unanswered in that copy.

In our example the two pretend ties put Bob, Carol and David in the same
position on Alice's list. So we leave the third question out of this round.
After the real answers come back, we discard the copy and work out what we
actually know.

## Why this works

Under the paper's ordering assumptions, this test accepts a batch of $b$
questions exactly when **all $3^b$ combinations of answers are possible**.

For each comparison we know, draw an arrow from the smaller difference to the
larger one. A tie puts arrows in both directions. A path in either direction
settles a comparison. When there's no path either way, either strict answer or a
tie is possible. We can order the two unrelated classes either way or merge them
without creating a cycle of strict comparisons.

Whatever the real answers to earlier questions in the batch, they can only
produce paths that also exist in the temporary copy. So each accepted question
still has all three answers available. Conversely, if the test rejects a
question, the earlier answers could really have all been ties. In that case the
rejected question would already be settled.

This guarantee applies within a round. Across rounds, a sequential strategy can
still gain by adapting to each answer. The guarantee also assumes no extra
constraints such as a known limit on the number of distinct ranks.

## Results

The [Python prototype](../examples/batch_closest.py) offers adjacent candidates
in order of increasing score gap, breaking ties as in
[Closest Rank](experiments.md). It keeps the scores fixed while filling a batch.
This greedy choice needn't produce the largest possible batch.

| Batch limit | Distinct ranks, questions | Rounds | Five ranks, questions | Rounds |
| ----------: | ------------------------: | -----: | --------------------: | -----: |
|           1 |                    40,368 | 40,368 |                12,113 | 12,113 |
|         256 |                    41,602 |    165 |                12,895 |     52 |
|       1,024 |                    41,376 |     44 |                13,013 |     14 |
|       5,000 |                    42,850 |     14 |                12,893 |      6 |

Each column uses one fixed input for 100 Entities, with seed 42. Every accepted
pretend tie merges two classes of differences, so with 4,950 differences the
last limit can never bind.

With 30 Entities over ten inputs, allowing batches of 1,024 raised the mean
question count from 2,475.2 to 2,590.8 for distinct ranks and from 1,021.5 to
1,104.6 for five ranks. Mean rounds fell to 10.2 and 5.0 respectively.

The prototype prepares batches on a CPU and simulates the answers. It keeps a
second copy of the comparison data and computes many temporary inferences. Only
the questions are parallel. On the 100-Entity input with distinct ranks, one run
with a limit of 5,000 took 18.26 seconds, compared with 8.98 seconds at 1,024
and 16.53 seconds for the sequential Python implementation. The
[parallel quicksort experiment](experiments.md) took 16 rounds and 63,714
questions on the same input, with much cheaper planning.

Run these commands from the examples directory. The program checks every final
answer and prints the number of Entities, rank model, batch limit, mean
questions, mean rounds and mean elapsed seconds excluding verification. A limit
of one runs the original incremental algorithm.

```sh
python3 batch_closest.py 100 --limits 1 256 1024 5000
python3 batch_closest.py 100 --limits 1 256 1024 5000 --levels 5
python3 batch_closest.py 30 --samples 10 --limits 1 1024
python3 batch_closest.py 30 --samples 10 --limits 1 1024 --levels 5
```
