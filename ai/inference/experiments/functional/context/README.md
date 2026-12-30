# Predicting ranks from previously decoded rows

Given just a list of ranks, we can learn a model during decoding. The file
contains the exact ranks in an arithmetic code. The decoder learns which ranks
to expect as it reads. Both ends use the same prediction, so the file can omit
the model parameters.

We used the [graph completion](../../algorithms/compiler/functions/) and the
[vector completion](../../algorithms/compiler/functions/semantic/). Each file
holds 18,718,021 four-bit ranks for 6,119 Entities in lexicographic pair order.
The control shuffles the vector list, preserving every rank's frequency. No word
labels, original decisions, graph links or word vectors enter the
[codec](code.cpp).

## Whole-file sizes in bytes

| Coding method                |     Graph |    Vector | Shuffled vector |
| ---------------------------- | --------: | --------: | --------------: |
| Four-bit entries             | 9,359,021 | 9,359,021 |       9,359,021 |
| 0. Adaptive rank frequencies | 4,928,391 | 7,552,024 |       7,904,957 |
| 1. Column means              | 3,422,036 | 6,625,691 |       7,905,336 |
| 2. Linear scores             | 1,889,727 | 3,613,852 |       7,906,419 |
| 3. Curved scores             | 1,409,385 | 2,523,612 |       7,907,770 |

All compressed sizes include the ten-byte original header and one byte for the
method. The generic program and its libraries are shared. The control shows why
a compressor should try the simplest model too. On the shuffled data, the more
complicated models cost space.

## How the decoder learns

Take a row for Entity $i$. Its first entry is the rank of the pair $(i,i+1)$.
For both Entities we already know their ranks with all earlier Entities. We can
use these two histories to predict the next rank.

Mode 0 keeps one frequency table for the whole file. Mode 1 groups the two
histories by their approximate means. It uses a separate table of rank
frequencies for each combination of means. For instance, if 90% of the entries
with the same combination of means have rank 6, the coder can give rank 6 about
90% of the current interval. Even an unexpected rank can be encoded. Every count
starts at one. We increment the count of the actual rank and halve the counts,
rounding up, whenever their sum reaches 16,384.

The two spectral predictors use whole histories. After decoding the first $k$
rows, reflect the known entries through the diagonal. Transform each known rank
to a score. The resulting square array has the form

$$
\begin{pmatrix}
 A & C \\
 C^T & ?
\end{pmatrix}.
$$

The square $A$ contains comparisons among the first $k$ Entities. The rectangle
$C$ connects them to the rest. Compute the dominant positive eigenvalues
$\Lambda$ of $A$ and the corresponding eigenvectors $U$. Predict the missing
scores by

$$
 B=\Lambda^{-1/2} U^T C,\qquad \widehat S=B^T B.
$$

Each column of $B$ gives one remaining Entity a vector derived from the already
decoded data. Compute only the band of $\widehat S$ needed until the next fit.
Use the predicted score, rounded into quarter-unit bins, the average of the two
mean bins and whether $k$ has reached 512 to select a frequency table. The
arithmetic code gives the exact rank under that table.

Both variants start with the column method, then fit at 64, 128, 256 and 512
rows and every 512 rows thereafter until the cutoff below. The diagonal values
and score transformations are prediction parameters. They have no geometric
significance.

| Method | Score for rank $r$       | Diagonal | Final $k$ | Directions retained | Minimum eigenvalue |
| ------ | ------------------------ | -------: | --------: | ------------------: | ------------------ |
| Linear | $16-r$                   |       32 |     1,536 |           Up to 384 | $20+\sqrt{k}$      |
| Curved | $16-r+0.15\max(0,8-r)^2$ |       36 |     2,560 |           Up to 400 | $8+0.2\sqrt{k}$    |

We tried several curvatures, diagonal values, cutoffs and numbers of directions
on the vector list. These results describe the tested files. The variants change
several parameters together, so the difference cannot be attributed to curvature
alone.

The matrix prediction adapts the
[Nyström approximation used by Williams and Seeger](https://papers.nips.cc/paper/2000/file/19de10adbaa1b2ee13f77f679fa1483a-Paper.pdf).
The separation between the probability model and the arithmetic code follows
[Witten, Neal and Cleary](https://dl.acm.org/doi/10.1145/214762.214771). Our
application requires only a useful predictor. An indefinite score matrix or an
inaccurate estimate still allows lossless coding.

## Costs and limitations

Median elapsed times for the curved method over five [runs](results.csv) were
1.52 seconds to encode and 1.55 seconds to decode the graph list. For the vector
list these times were 1.69 and 1.73 seconds. The largest process peak for this
method across those two lists was 184.5 MiB. Each process ran on one logical CPU
of a Ryzen 9 9950X. Times include process startup and local file access on a
shared machine. We used these figures to estimate costs and did not test speed
differences for statistical significance. All 20 round trips reproduced the
original bytes.

An arbitrary lookup requires decoding the preceding entries or keeping a decoded
table. This is a representation for sequential reconstruction. The prototype
materializes the matrix in memory, is limited to 8,192 Entities and assumes
trusted data. It does not establish a way to handle a million-Entity table in
RAM.

The two spectral modes require exactly reproducible numerical computations. A
different floating-point result can select a different bin and derail the
decoder. Keep the same binary, processor, BLAS library and thread settings for
this experiment. A practical format using these modes would need a specified
reproducible predictor and integrity checks. The first two modes use only
integer arithmetic.

We checked this risk separately. After encoding the vector list with mode 3 on
the default OpenBLAS kernel, we set `OPENBLAS_CORETYPE=Haswell` only for
decoding on the same machine. The first difference appeared at byte 227,091.
**Do not use the spectral modes for portable storage.**

## Reproduction

Prepare the two rank files as described in the linked experiments. The
[driver](run.sh) uses Linux, GCC 16.2.1, OpenBLAS 0.3.29 with the LAPACKE
interface, GNU time, Python 3.13 and NumPy 2.5.5. It decodes each file in a new
process and requires byte-for-byte agreement using `cmp`.

```sh
d=ai/inference/experiments/functional/context
out=$(mktemp -d)
taskset -c 4 prlimit --as=962560000 -- bash "$d/run.sh" "$out" > "$out/results.csv"
```
