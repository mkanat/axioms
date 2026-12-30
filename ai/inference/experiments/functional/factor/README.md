# Learning a signed dot product from the rank list

We gave the fitter a single packed list of integers in lexicographic pair order.
Its header supplies the number of Entities. We used **no words, judgments, graph
edges, embedding vectors or scores** to fit the function. Both inputs contain
18,718,021 entries for 6,119 Entities. Values run from 1 to 16.

## Fitting the function

Let $A$ be the symmetric array formed by reflecting the upper triangle across
the diagonal and filling the diagonal with zeros. The zero diagonal participates
in the fit and costs nothing to encode.

1. Assign each Entity $i$ a bias $b_i$ equal to its row mean minus half the
   overall mean. A first estimate for $A_{ij}$ is $b_i+b_j$.
2. Estimate the dominant eigenvectors of $G_{ij}=b_i+b_j-A_{ij}$. Start with 640
   random columns, multiply by $G$ four times and orthogonalize after each
   multiplication. Diagonalize $Q^TGQ$ on the final orthonormal basis $Q$ and
   map the eigenvectors back with $Q$.
3. Take the $k$ eigenvalues largest in absolute value. Save their signs $s_l$.
   Multiply eigenvector $l$ by $t\sqrt{|\lambda_l|}$ and round each entry to the
   nearest integer in $[-127,127]$. The coordinates across the $k$ columns form
   an integer vector $v_i$ for each Entity. Round each bias to the nearest
   multiple of $1/256$.
4. The stored model predicts

$$
P_{ij}=b_i+b_j-\frac{1}{t^2}\sum_{l=1}^{k}s_l v_{il}v_{jl}.
$$

The signs let either positive or negative eigenvalues contribute. All the
prediction arithmetic is exact for the tested integer ranges and scales
$t\in\{16,32,64\}$. The training arithmetic is approximate. The decoder uses
only the stored rounded parameters.

## Correcting every prediction

The [experiment](study.py) compares two formats. Both use a 16-byte model header
with dimensions, scale and compressed model length. The bias array, signs and
coordinate bytes use zlib level 1. Each row of the [results](results.csv)
measures two alternative files. Each total includes the compressed model and the
information needed to correct it.

- **DEFLATE** rounds the predicted value to a rank between 1 and 16. It stores
  the difference modulo 16 in four bits per entry and compresses the sequence
  with zlib level 1. Round halfway cases upward. Decoding requires the preceding
  portion of the correction stream.
- **Conditional rANS** uses the predicted value to select a frequency table. The
  [coder](coder.cpp) partitions $[0.5,16.5)$ into 256 equal intervals and
  assigns predictions outside that range to the nearest end interval. Each
  interval has a distribution over all 16 true ranks. Even if the prediction is
  wrong, a short code can describe an actual rank that occurs frequently in its
  interval. The distribution tables cost 8,192 bytes. The coder starts a new
  stream every 1,024 entries and stores a four-byte offset and four-byte decoder
  state per block. Lookup requires decoding at most one block once the model is
  loaded.

For every setting we unpacked the coefficients, recomputed all the predictions
and verified every entry under both correction schemes. We measured file sizes.
We did not benchmark random lookup latency. The current implementation computes
all the predictions in memory for this check.

## Whole-list sizes in bytes

We tried ten positive component counts from 16 to 512, each at three scales. The
zero-component case uses just the biases. The two formats were fixed before
fitting, so each needs no bits to identify its own decoder. Code and Entity
names are excluded. The table gives the smallest file measured for each format
with blocks of 1,024 entries for rANS.

| Format                                     | Graph list | Vector list |
| ------------------------------------------ | ---------: | ----------: |
| Packed four-bit list                       |  9,359,021 |   9,359,021 |
| XZ on that list, from the original studies |  2,311,844 |   6,887,556 |
| Bias only, conditional rANS                |  3,198,446 |   6,614,173 |
| Spectral fit and DEFLATE                   |  1,440,269 |   4,162,406 |
| Spectral fit and conditional rANS          |    964,272 |   2,425,827 |

Both DEFLATE minima occurred at 256 components and scale 16. For conditional
rANS, the graph fit used 160 components at scale 16, with 434,152 bytes of model
and 530,120 for corrections. Adding 32 components corrected 165,696 more
predictions but cost 74 extra bytes in total. The vector fit used 224 components
at scale 16, with 844,926 bytes of model and 1,580,901 for corrections. It
missed 3,589,100 predictions. The most accurate vector fit, 512 components at
scale 64, missed only 1,896,284 predictions yet took 3,350,122 bytes.

## Trading bytes for access

We then [varied the span](blocks.py) while keeping the two selected spectral
fits fixed. These [additional tests](blocks.csv) also verified all entries.
Costs include the block directory and decoder states.

| Maximum entries decoded for one lookup | Graph bytes | Vector bytes |
| -------------------------------------: | ----------: | -----------: |
|                                     32 |   5,328,212 |    6,674,871 |
|                                    128 |   1,940,265 |    3,385,461 |
|                                  1,024 |     964,272 |    2,425,827 |
|                                  8,192 |     845,043 |    2,305,817 |
|                                 65,536 |     830,089 |    2,290,828 |

The fractional part of a prediction helps compress its errors. We compared the
same files with just one distribution per **rounded** rank, keeping the
allocated frequency table size fixed. At a span of 1,024 this changed the vector
total from 2,425,827 to 3,033,990 bytes, and the graph total from 964,272 to
1,187,245 bytes. A predicted value of 5.49 may often be followed by a true 6,
even if a prediction of 5.01 rarely is. Both round to 5. Conditioning on the
finer intervals allows the coder to exploit such patterns.

## Related methods

[Halko, Martinsson and Tropp](https://arxiv.org/abs/0909.4061) describe
randomized range finding and subspace iteration.
[Zhang, Pauca and Plemmons](https://doi.org/10.1117/1.JRS.7.074598) use
randomized matrix approximations and residual coding for lossless hyperspectral
data compression. [Duda](https://arxiv.org/abs/1311.2540) describes asymmetric
numeral systems. Here a rounded symmetric factorization selects the coding
distribution for each exact rank.

## Reproduction

Generate the two frozen inputs following the
[graph study](../../algorithms/compiler/functions/#files-and-reproduction) and
[vector study](../../algorithms/compiler/functions/semantic/#reproduction). Run
from the repository root with Python 3.13, NumPy 2.5.5, GCC and Linux.

```sh
d=ai/inference/experiments/functional/factor
t=$(mktemp -d)
g++ -std=c++20 -O3 -Wall -Wextra "$d/coder.cpp" -o "$t/coder"
PYTHONPATH=. OPENBLAS_NUM_THREADS=1 taskset -c 2 prlimit --as=2000000000 -- \
  .venv/bin/python "$d/study.py" "$t/coder" tmp/semantic-ranks/ranks.bin \
  tmp/word-ranks/ranks.bin > "$t/results.csv"
for b in 32 128 1024 8192 65536; do
  g++ -std=c++20 -O3 -Wall -Wextra -DBLOCK_SIZE=$b "$d/coder.cpp" -o "$t/coder$b"
done
PYTHONPATH=. OPENBLAS_NUM_THREADS=1 taskset -c 2 prlimit --as=2000000000 -- \
  .venv/bin/python "$d/blocks.py" "$t" tmp/semantic-ranks/ranks.bin \
  tmp/word-ranks/ranks.bin > "$t/blocks.csv"
```

The projection uses a fixed seed. Different numerical libraries may give
different fitted coefficients. The reconstruction check must still pass. The
full table and the floating-point workspace fit this particular trial. The
experiment does not establish a way to fit a million-Entity matrix in memory.
