# Does a frozen network benefit from more comparisons?

A small network trained at 32 Entities improved from **91.69% to 98.10%** as we
increased the number of Entities to 512 and kept revealing half of the available
evidence. A control without access to the identities needed to form chains also
improved, from **89.27% to 96.37%**. Accuracy alone would overstate the evidence
that the network was using transitivity.

## Experiment

We tested one part of [Inference from Similarity](../../../inference.md). Fix an
anchor A and randomly rank the other $n-1$ Entities, with no ties. Hold out
whether $AB < AC$. For each other Entity D, independently reveal each of
$AB < AD$ and $AC < AD$ with probability $p$, including the actual true or false
answer. These are the only observations. Each training and test case has its own
new ranking.

- The **paired** network sees one row per D. The two entries are +1 for true, −1
  for false and 0 for missing. A row $(+1,-1)$ establishes $AB < AD < AC$. The
  reverse row establishes the opposite. With these inputs the question is forced
  exactly when such a row exists.
- The **split** network sees each row $(x,y)$ as two rows $(x,0)$ and $(0,y)$.
  It gets the same individual facts, stripped of the identity of D. It can
  estimate relative rank from win and loss counts. Both networks omit empty rows
  to avoid accumulating a learned bias from padding.

Each network has 337 trainable parameters. A shared multilayer perceptron with
two 16-unit ReLU hidden layers scores each row. We sum the scores and predict
$AB < AC$ if the sum is positive. For speed we evaluate the network once per
distinct input and multiply by its count. The paired architecture supplies the
grouping by D. The networks learn from the target comparison only, with no
training signal indicating whether a chain exists.

We trained from scratch with five random seeds at $n=32$, $p=0.5$, using 500
Adam updates with batches of 256, learning rate 0.01 and binary cross-entropy.
We then froze the weights. Each seed used 10,000 fresh rankings per random test
condition, shared between the two networks. In the table, ± gives the sample
standard deviation over the five accuracies, in percentage points.

## Results

| Facts revealed  | Entities | Forced | Paired accuracy | Split accuracy |
| --------------- | -------: | -----: | --------------: | -------------: |
| Half on average |        8 | 32.55% |   77.27 ± 0.33% |  76.46 ± 0.44% |
| Half on average |       16 | 57.88% |   86.08 ± 0.36% |  84.36 ± 0.31% |
| Half on average |       32 | 76.86% |   91.69 ± 0.28% |  89.27 ± 0.27% |
| Half on average |       64 | 87.94% |   95.06 ± 0.22% |  92.17 ± 0.36% |
| Half on average |      128 | 93.64% |   96.83 ± 0.33% |  94.28 ± 0.56% |
| Half on average |      512 | 98.37% |   98.10 ± 0.42% |  96.37 ± 1.08% |
| 29 on average   |       64 | 58.85% |   89.24 ± 0.95% |  87.97 ± 0.38% |
| 29 on average   |      128 | 38.77% |   87.48 ± 1.23% |  87.27 ± 0.45% |
| 29 on average   |      512 | 12.50% |   85.97 ± 1.66% |  86.79 ± 0.35% |

At 32 Entities the two sampling rules coincide. Holding the expected fact count
at 29 means setting $p=29/[2(n-3)]$. The probability of observing both facts for
a given D is $p^2$. With this budget, shared intermediaries become scarce and
the advantage of pairing disappears. Increasing $n$ alone did not help.

The largest average advantage of pairing was 2.88 percentage points at $n=64$
and $p=0.5$. On forced questions there the paired network averaged 99.77%
correct and the split network 96.42%. On the remaining questions they averaged
60.65% and 61.23%. The paired network can use a chain when available, but its
answers can still be wrong even with decisive evidence.

## Two checks on what the networks learned

1. Give the paired network $(+1,-1),(-1,0),(0,+1)$ and then swap the two
   columns. The forced answer reverses. The individual win and loss counts stay
   identical. All five paired networks got both cases right. The split networks
   necessarily gave the same prediction twice, getting one right.
2. Add 13 more rows $(-1,0)$ and 13 more $(0,+1)$ before swapping. All the
   observations remain consistent. Each new intermediary can be closer to A than
   both targets or farther from A than both. The chain still settles the answer,
   but the individual counts now strongly favor the wrong answer. Across five
   fits the paired networks got just **one of ten predictions right** and the
   split networks got none. These are two deliberately difficult cases repeated
   across seeds.

The mechanism works in a network given the relevant groupings, with more input
and more computation at larger sizes. A learned score can give extra weight to a
decisive chain yet still let other observations outweigh it. This experiment
doesn't establish a general law about language models or about scaling training
data or parameter count.

## Reproduction

Run from the repository root with the pinned inference dependencies.

```sh
uv run --locked --group inference python ai/inference/experiments/neural/experiment.py
```

The [script](experiment.py) prints [raw counts](results.csv) from each run.
`paired` and `split` count correct answers. The columns ending in `_forced`
count correct answers on the forced subset. We ran on CPU with PyTorch 2.16.0
and one thread.
