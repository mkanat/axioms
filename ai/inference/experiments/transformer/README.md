# Does a Transformer learn to use a shared intermediary?

A Transformer trained on random rankings improved from **74.03% to 93.77%** when
given more comparisons at test time. It reached the same 93.77% when we removed
every link it could use to prove the answer. A simple count of wins scored
93.90%.

Changing the examples used during training made a much bigger difference on a
test designed to isolate transitivity. At the training length, accuracy on this
test rose from **50.18% to 99.90%**.

## What the network sees

Fix one anchor and two alternatives B and C. For each example, draw a fresh
strict ranking. Show how B and C each compare to $k$ opponents, half of whom
they share. Withhold the comparison between B and C. Each fact is one token
containing the learned embeddings of the winner and loser, in that order.
Opponent IDs are sampled without replacement from 64 names before introducing
the overlaps. B and C have fixed names. The input has no positional encodings or
explicit grouping of related facts.

The [script](comparisons.py) trains a two-layer Transformer encoder from scratch
with four heads per layer, width 32, mean pooling and a binary output. Both
training procedures use $k=8$, AdamW at 0.002, 800 updates of 128 examples and a
binary cross-entropy loss. The ordinary procedure uses random rankings
throughout. The mixed procedure replaces half of each batch with paired examples
of the kind described below. We freeze the weights before evaluation.

## Two ways to test for reasoning

1. **Rename the shared opponents.** Give each shared opponent a new name in C's
   facts only. Every individual win and loss remains, but no opponent links B to
   C. Score against the original label. The renamed input is compatible with
   either answer. This intervention also changes the number of distinct IDs.
2. **Balance wins and losses.** Give each alternative exactly $k/2$ wins.
   Exactly one shared opponent lies between B and C. In a paired example reverse
   that chain and the offsetting private results. Both rankings are consistent.
   Counts alone must give the same prediction twice.

| Facts shown | Answer forced on ordinary examples | Ordinary training | After renaming | Balanced test | Mixed training on balanced test |
| ----------: | ---------------------------------: | ----------------: | -------------: | ------------: | ------------------------------: |
|           4 |                             33.34% |            74.03% |         73.87% |        55.70% |                          99.85% |
|           8 |                             49.54% |            80.80% |         80.76% |        51.77% |                          99.96% |
|          16 |                             66.76% |            87.06% |         87.13% |        50.18% |                          99.90% |
|          32 |                             79.55% |            90.87% |         90.86% |        50.35% |                          99.30% |
|          64 |                             89.13% |            93.77% |         93.77% |        49.95% |                          92.79% |

The last two columns use the same balanced tests. On ordinary examples at 16
facts, mixed training scored 87.97%, falling to 84.54% after renaming. Each
entry averages five training seeds with 5,120 ordinary examples and 2,560
balanced pairs per seed per size. [Full results](results.csv) include sample
standard deviations across seeds in percentage points.

The ordinary network could get most of the benefit of longer inputs by counting
wins. Training on cases where that shortcut fails led to effective use of shared
identities. The balanced tests have the same structure as the added training
cases. A specialized strategy could solve them without learning a general
logical rule. See also the [paired network stress tests](../neural/). These
small CPU experiments leave scaling in pretrained language models open.

## Reproduction

Run from the repository root with the pinned inference environment.

```sh
uv run --locked --group inference python ai/inference/experiments/transformer/comparisons.py
```
