# Compile a finite neural ranking service

A trained network chooses between two items for a given user. Can we replace it
with a smaller program that makes exactly the same choices?

On 5,000 real human rankings, a model with **322,816 bytes of parameters**
compiled to **15,016 bytes** preserving its choices. A version that also
preserves every binary32 comparison logit used **200,016 bytes**. Both
replacements run with just Python's standard library. For a larger item catalog,
the model itself could be smaller than either table.

## What the files preserve

The domain consists of a fixed list of users and a fixed list of items, with
zero-based IDs. Every user can compare every unordered pair of different items.
For $i < j$, the model supplies a finite binary32 logit. A nonnegative value
selects $i$, otherwise $j$. Reversing the display order keeps the same winner.
There is no separate tie class.

- **Choices** stores a ranking per user and the exceptions needed to match the
  network. It falls back to one bit per pair if that file is smaller.
- **Scores** stores one binary32 score per user and item. It recovers the logit
  by subtracting two scores and rounding to binary32. This option requires a
  compatible model. Many different logits give identical choices.

The [compiler](experiment.py) accepts model outputs alone and checks the result
of reloading each file. It checks every winner in both display orders and, when
given scores, every canonical logit bit for bit. A single mismatch stops export.
This covers what the frozen CPU model returned in its specified batch
configuration. Other floating-point execution orders can change results. The
files cannot handle new IDs, update the model or restore the original weights.

## Use it

Run from the repository root. This example trains two small networks and writes
verified files into a new directory.

```sh
uv run --locked --group inference python -m ai.inference.compression.semantic.experiment --sizes 8 --seeds 0 --export tmp/rank-demo
python3 -m ai.inference.compression.semantic.catalog tmp/rank-demo/synthetic-8-0-score.choices 0 1 2
python3 -m ai.inference.compression.semantic.catalog tmp/rank-demo/synthetic-8-0-score.scores 0 1 2
```

The last two commands ask about user 0 and items 1 and 2. We observed winner 2
and a logit of about −1.1634.

For an existing frozen model, supply a binary32 tensor with one row per user and
columns in the order of `itertools.combinations(range(n), 2)`. The optional
score tensor has $n$ columns. This example supplies one user, three items and
all three logits.

```python
import torch
from ai.inference.compression.semantic.catalog import Choices, Scores
from ai.inference.compression.semantic.experiment import compile_outputs

logits = torch.tensor([[3.0, 4.0, 1.0]])
scores = torch.tensor([[4.0, 1.0, 0.0]])
result, score_bytes, seconds = compile_outputs(3, logits, scores)
print(Choices(result.blob).pick(0, 1, 2))  # 1
if score_bytes is not None:
    print(Scores(score_bytes).logit(0, 1, 2))  # 1.0
```

Deploy only the selected byte string and [catalog.py](catalog.py). Both queries
reject out-of-domain IDs.

## When does transitivity help?

For a strict order of $n$ items, its $n-1$ adjacent comparisons imply the rest.
The [inference paper](../../../inference.md) counts these comparisons. Their
identities also cost space. There are $n!$ strict orders, so a fixed length code
that supports all of them requires at least $\lceil\log_2(n!)\rceil$ bits per
independent row.

We sort by win count, breaking ties by item ID. In a transitive tournament the
winner has $n-1$ wins, the next item $n-2$, and so on. The sorted list therefore
reproduces every choice. We encode each successive item by its index among
remaining IDs, using radices $n,n-1,\ldots,1$. The resulting integer occupies
the smallest whole number of bytes that can hold any permutation. This is within
seven bits of the per-row lower bound.

A cycle such as $0 > 1 > 2 > 0$ has no consistent order. We check the ranking
against every actual answer, save the indices of all disagreements as
variable-length gaps, and flip exactly those answers at query time. The
exception count depends on the ordering heuristic. It need not be minimal.
[Tests](test_catalog.py) exercise both encodings on all 1,024 possible answer
patterns for five items, including the 904 with cycles.

## Measurements on learned models

We trained two networks of the same size with 16-dimensional user and item
embeddings. A linear layer followed by tanh produces a 16-dimensional
representation $h_i$ for the user and item $i$. Let $w$ be the learned output
weights.

- The **score** model computes $s_i=w^T h_i$, then $s_i-s_j$.
- The **pair** model computes $w^T\tanh(h_i-h_j)$. It can express cycles.

Each model used 1,000 Adam updates, learning rate 0.01, batches of 512 sampled
with replacement, and binary cross-entropy on logits. For each of three seeds we
matched initialization and training batches across both models.

### Human preferences

We used [Toshihiro Kamishima's SUSHI survey](https://www.kamishima.net/sushi/),
set A, with 5,000 people and ten items. For each person we sampled 36 of 45
comparisons for training and withheld nine. The target is the earlier item in
the person's recorded ordering. Compilation preserves the model's mistakes too.
See also the [survey validation](../../validation/) and the original study by T.
Kamishima, KDD 2003, pp. 583–588.

| Mean across three seeds            |       Score |         Pair |
| ---------------------------------- | ----------: | -----------: |
| Held-out accuracy                  |      80.06% |       79.29% |
| Users with transitive predictions  |       5,000 |        3,790 |
| Corrections to the order           |           0 |        2,165 |
| Weight bytes                       |     322,816 |      322,816 |
| Direct bit table                   |      28,141 |       28,141 |
| Direct bit table with zlib level 9 |      25,794 |       25,532 |
| Choices                            |  **15,016** |   **17,787** |
| Scores                             | **200,016** | Inapplicable |

The score model saved 38.04% of weight storage while retaining logits. This
saving follows from the scoring rule and the dimensions. Ten item scores already
occupy less space than a user's 16 learned embedding values. Restricting the
task to winners saved 95.35% of weight storage. To isolate the benefit of
transitivity, compare two encodings of those winners. The ranking code used
46.64% less space than direct bit packing. A single uncorrected ranking per user
would have changed about 2,165 pair-model decisions per run.

### Scaling test

For $n$ users and $n$ items we generated preferences by dot products of
independent four-dimensional standard normal vectors and exposed half the
comparisons per user to training. Each model has $32n+544$ binary32 parameters.
The following sizes are bytes for the score model.

| $n$ | Model parameters | Direct bit table | Choices |  Scores |
| --: | ---------------: | ---------------: | ------: | ------: |
|   8 |            3,200 |               44 |      32 |     272 |
|  16 |            4,224 |              256 |     112 |   1,040 |
|  32 |            6,272 |            2,000 |     496 |   4,112 |
|  64 |           10,368 |           16,144 |   2,384 |  16,400 |
| 128 |           18,560 |          130,064 |  11,536 |  65,552 |
| 256 |           34,944 |        1,044,496 |  54,032 | 262,160 |

At 256 items, adjacent comparisons imply 99.22% of the answers. Yet the network
uses less storage than even the ranking code. It shares parameters across users
and items. Its size grows linearly in $n$, while separately encoding each
ranking costs $\Theta(n^2\log n)$ bits. The fraction of deducible answers alone
gives no estimate of how much of a model we can remove. This comparison leaves
open the possibility of better compression.

### Costs and reproduction

Across 42 trained models, we checked **58,609,584** canonical decisions and all
**29,304,792** score-model logits with zero changes.
[Results by seed](results.csv) give the full measurements. Each candidate file
includes a 12-byte header and a four-byte checksum. Weight sizes count
parameters only. Code and external ID mappings are excluded for all methods.

On one CPU thread, the SUSHI score model took about 3.5 ms to evaluate the full
catalog. Encoding the choices cost another 48 ms before exhaustive verification.
Loading took 5.7 ms and the expanded rank array held 50,000 bytes. A choice or
logit query took around 0.24 µs. The pair model's exception lookup raised this
to about 0.40 µs per choice. Direct packed lookups took around 0.23 µs. Smaller
files can use more memory after decoding, and a ranking lookup with exceptions
also costs a binary search.

We used PyTorch 2.16.0 on CPU. Query times use medians over seven passes on the
first up to 256 users and ten items. Forward and decode times use medians over
three and five passes respectively. Encoding times use one pass. The `decoded`
column counts array payload and excludes Python object overhead.

Use a research copy of the original archive for the real-data run. Omitting
`--sushi` runs just the synthetic cases. The repository contains only aggregate
measurements.

```sh
uv run --locked --group inference python -m ai.inference.compression.semantic.experiment --sushi tmp/sushi3-2016.zip
python3 -m unittest ai.inference.compression.semantic.test_catalog
```
