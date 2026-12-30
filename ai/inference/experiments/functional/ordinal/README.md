# Learning a function from intervals between ranks

The [word-vector experiment](../../algorithms/compiler/functions/semantic/)
supplied one file, `ranks.bin`, with 18,718,021 ranks in 9,359,021 bytes. We
gave the learner no labels, decisions, vectors, thresholds or corrections. We
knew how this particular list had been generated and included its original
dimension among the candidates. This is a compression test on one fixed list.

## Fitting

A rank of 5 specifies an interval of scores between the fourth and fifth
cutoffs. Every score comfortably inside that interval is equally useful. For
each Entity $i$, learn a vector $x_i$ and a scalar $b_i$. Predict the rank of
$ij$ by counting how many of 15 learned cutoffs are strictly greater than
$x_i^T x_j + b_i + b_j$, then adding one.

[Rennie and Srebro](https://icml.cc/Conferences/2005/proceedings/papers/090_FastMaxmimum_RennieSrebro.pdf)
learn latent factors and thresholds for ordinal ratings.
[Bhaskar](https://www.jmlr.org/beta/papers/v17/15-273.html) studies low-rank
recovery from quantized observations. We use one set of vectors for both
arguments and train against the two cutoffs surrounding each given rank.

1. Set off-diagonal scores to 8.5 minus rank and the diagonal to zero.
   Initialize biases from row means minus half the grand mean. Subtract both
   biases from each entry. Multiply each of the leading positive eigenvectors by
   the square root of its eigenvalue to initialize a column of the vector
   matrix.
2. Start cutoffs at 7, 6, ..., −7. Pull each score toward its assigned interval
   with a margin of 0.05 on each side. Clip the pull at 0.4 to limit the effect
   of outliers.
3. Sum the pulls at each Entity for its bias update. For the vector update,
   weight each neighboring vector by the pull. Scale each column's update
   inversely with its initial eigenvalue plus 55. Use momentum 0.8.
4. Move each violated cutoff a quarter of the mean opposite pull. Keep adjacent
   cutoffs at least 0.25 apart, fixing two at +1 and −1 to constrain scale.
   Repeat from step 2.

The [fitter](fit.cpp) uses two dense matrix products per iteration. Its memory
is quadratic in the number of Entities and the starting eigensolve is cubic.
This implementation is for a 6,119-Entity test, with no million-Entity scaling
claim. Blockwise updates and a truncated eigensolve would be natural
alternatives for larger lists. Training is heuristic.

## Exact reconstruction

Round vector coordinates times a scale to signed bytes clipped to ±127. Round
cutoffs and biases times the squared scale to 32-bit integers. All prediction
after that uses integer arithmetic. Check **every** entry of the quantized model
against the original.

The [codec](codec.cpp) tests two representations.

- **Sequential archive.** Compress the parameters with Zstandard level 8. Encode
  whether the predictor failed using an adaptive arithmetic coder. Its context
  depends on proximity to the nearest cutoff and whether the prediction is near
  an end of the rank scale. On a miss, code the rank difference modulo 16,
  oriented toward the nearest cutoff. The archive includes a 26-byte header.
  Each archive was written, reopened and decoded byte for byte. A random lookup
  would have to decode the preceding stream.
- **Indexed lookup.** Keep the parameters uncompressed. Group 4,096 list
  positions together. For each mistake store the 12-bit offset and the
  replacement rank minus one in 16 bits. Store a four-byte start index per group
  plus a final sentinel. Binary search this short list of exceptions. A hit
  supplies the answer. Otherwise compute one dot product. We tested each lookup
  against the input. The reported payload counts all arrays in packed form and
  26 header bytes. The test used widened integers in memory and did not
  serialize this second layout.

## Results

The smallest archive in this sweep used 288 dimensions and scale 32 after 100
updates. It occupied **1,722,599 bytes**. The parameters took 1,168,804 bytes
and the 1,414,279 corrections took 553,769 bytes. That is within 0.4% of the
1,729,296 bytes of the original vector model. The original can serve individual
queries after loading. Our archive decodes sequentially. The smallest indexed
payload among the tested layouts occupied **3,725,802 bytes**, at 384 dimensions
and scale 64 after 170 updates.

At 256 dimensions and scale 32, the starting eigenvector predictor with
corrections took 2,332,004 bytes. After 100 updates it took 1,754,752 bytes. At
384 dimensions and scale 32, the corresponding sizes were 2,603,938 and
1,951,146 bytes. The 384-dimensional predictor made fewer mistakes after
training, but its parameters cost more. Even within one dimension count, tuning
the scale for indexed lookup can give a different answer from tuning it for the
smallest archive. See the [measured sizes](results.csv).

## Reproduction

From the axioms root, first generate the frozen semantic table by following the
linked experiment. Its SHA-256 is
`36cb5b20a3d375080c911ff57f1c8cabd5e50fc1fef42fddbddb812917cfe7e0`. We used GCC
16.2, NumPy 2.5.5's OpenBLAS 0.3.34 wheel, Zstandard 1.6.0 and a Ryzen 9 9950X.
The fitted model can vary with numerical libraries. The fixed-point decoder
always checks against the original list.

```bash
d=ai/inference/experiments/functional/ordinal
out=$(mktemp -d)
lib=$(realpath .venv/lib/python*/site-packages/numpy.libs/*blas*)
export LD_LIBRARY_PATH=$(dirname "$lib") OPENBLAS_NUM_THREADS=3 OMP_NUM_THREADS=3
run=(taskset -c 10-12 prlimit --as=3221225472 --)
table=tmp/semantic-ranks/ranks.bin
g++ -O3 -march=native -std=c++20 "$d/fit.cpp" "$lib" -o "$out/fit"
g++ -O3 -march=native -std=c++20 "$d/codec.cpp" -lzstd -o "$out/codec"
for k in 128 192 256 288 384 448; do
  steps=100
  if [ "$k" = 384 ]; then steps=170; fi
  "${run[@]}" "$out/fit" "$table" "$out/step" "$k" "$steps"
  while IFS=, read -r dim t scale rest; do
    if [ "$dim" = "$k" ]; then
      "${run[@]}" "$out/codec" "$table" "$out/step$t" "$k" "$scale" "$out/model"
      if [ "$k-$t-$scale" = 288-100-32 ]; then
        cp "$out/model" "$out/semantic.ord"
      fi
    fi
  done < "$d/results.csv"
done
"$out/codec" decode "$out/semantic.ord" "$out/rebuilt.bin"
cmp "$table" "$out/rebuilt.bin"
```
