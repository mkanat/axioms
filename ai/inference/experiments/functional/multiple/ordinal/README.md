# Learning a second score from earlier corrections

For the [word-vector list](../../../algorithms/compiler/functions/semantic/),
the smallest archive in [these tests](results.csv) used **1,502,449 bytes**. The
original packed list takes 9,359,021 bytes. The previous
[fixed score experiment](../../ordinal/) reached 1,722,599 bytes.

We first fit a score to the ranks, then let a second function learn from
mistakes as the reader regenerates the list. The writer and reader see each past
correction in the same order. This lets the reader rebuild the second function
without storing its parameters or one selection bit per pair.

## Isolating the savings

All sizes include model data, corrections and a header. The first two rows give
exactly the same predictions. They separate the benefit of changing how we store
the coordinates from the benefit of changing the predictions.

| Model                                             | Parameter bytes | Wrong ranks before final corrections | Correction bytes |   Total bytes |
| ------------------------------------------------- | --------------: | -----------------------------------: | ---------------: | ------------: |
| Previous 288 coordinates, one scale of 32         |       1,168,804 |                            1,414,279 |          553,769 |     1,722,599 |
| Same prediction, arithmetic coding of coordinates |       1,083,822 |                            1,414,279 |          553,769 |     1,637,612 |
| 320 coordinates, one scale of 24                  |       1,088,436 |                            1,394,046 |          559,340 |     1,647,797 |
| Same fit, different scales per block, base 24     |       1,101,218 |                            1,153,431 |          467,329 |     1,568,568 |
| Same fit and scales, second function enabled      |       1,101,218 |                            1,073,505 |          435,749 |     1,536,988 |
| Same fit, different scales per block, base 18     |       1,004,831 |                            1,423,292 |          576,290 |     1,581,142 |
| Same fit and scales, second function enabled      |       1,004,831 |                            1,250,294 |          507,614 |     1,512,466 |
| Same fit, different scales per block, base 14     |         918,386 |                            1,741,814 |          707,858 |     1,626,265 |
| Same fit and scales, second function enabled      |         918,386 |                            1,429,228 |          584,042 | **1,502,449** |

At base 14 the second function alone saved **123,816 bytes**. Comparing the best
fixed prediction across the recorded trials (1,568,017 bytes at base 23) with
the best combination gives a saving of 65,568 bytes. The entire 12.8% reduction
from the previous archive includes changes in training, precision and encoding.
The first search reached its best result at the lowest base tested, 18.
Extending the search down to 10 improved it at 14. This is a finite search.

## The first score

The [fitter](../../ordinal/fit.cpp) uses only the ranks to learn a bias and
coordinates for each Entity and 15 cutoffs. We knew the generation method. We
used the earlier 288-coordinate fit with 100 updates and a new 320-coordinate
fit with 250 updates.

We split the coordinates into groups of eight and add their dot products to the
two biases. A single dot product on the original coordinates would give the same
sum before rounding. Each block can now use its own precision. For a block with
root mean square coordinate $r$, the scale is the base times $(r/0.2)^{p/2}$
rounded to an integer. We tried powers $p$ of 0, 1 and 2. For a positive power,
cap the scale to avoid clipping the largest coordinate, subject to a minimum
scale of 4. Multiply by the scale, round and store each coordinate in a signed
byte. When reading, divide each block's dot product by the square of its scale.
Power 2 gave the smallest archives here. The first block contains some of the
largest coordinates.

The [program](mix.cpp) represents scores in units of $1/2^{20}$ and rounds each
block's multiplier to the nearest such unit. The bias and cutoff precision is
the same. Power −1 in the CSV reproduces the original predictor by rounding
biases and cutoffs to multiples of $1/1024$ and setting all scales to 32. Each
block has its own adaptive distribution for encoding the bytes of the
coordinates.

## The second score

Each Entity has a second vector, initially all zeros. When a decoded pair
requires moving a score up, we add some of the other Entity's features to each
vector. A later comparison against a similar Entity then receives a higher
score. The features come from the rounded coordinates. The procedure can learn
part of the error that coarse rounding introduced.

The following steps describe mode 14, which gave the smallest archive.

1. Compute the first score. If it is at least half a score unit from every
   cutoff, use it alone. Otherwise proceed to step 2.
2. For each coordinate stored as $x$ with scale $s$, use the feature
   $\operatorname{round}(1024x/s^2)$ clipped to the range from −32 to 32. The
   extra division by $s$ gives more weight to less precise coordinates.
3. Multiply each Entity's second vector by the other Entity's feature vector
   using a dot product. Add the two results, divide by 16, round down and
   interpret the result in the same fixed-point units as the first score. Limit
   this adjustment to one quarter of a score unit in either direction. Add it to
   the first score.
4. Predict the rank by counting the cutoffs above the resulting score and adding
   one. Use the same [correction coding](../../ordinal/) in every trial. The
   reader now knows the true rank.
5. If step 2 ran, update the vectors. Let $m$ be the new score's distance from
   the nearest cutoff in ordinary score units. Compute
   $h=\max(0,8-\operatorname{round}(40m))$. If the prediction was right, use a
   step of magnitude $h$ away from that cutoff. If the correct rank was one step
   across the cutoff, use a step of magnitude $16-h$ toward it. Ignore other
   misses during learning. For each Entity, add the signed step times the other
   Entity's feature vector to its second vector.

Other modes use the same rule with minor changes. Mode 0 disables the second
score. The units digit $d$ of a nonzero mode selects the divisor $2^d$ in
step 3. Modes below 10 use $32x/s$ in step 2. Modes 20 through 29 use a gate of
one eighth instead of one half, and modes 30 through 39 always run step 2.

At base 24 and power 2 the three gates with divisor 16 gave 1,542,236 bytes (one
eighth), 1,536,988 bytes (one half), and 1,537,337 bytes (always). Most of the
gain here came from the learned adjustment. Restricting when it runs gave a
small additional saving in this comparison.

## Storage and limits

Each candidate file starts with four bytes identifying the format, the original
ten-byte header, a two-byte dimension count, a one-byte mode and a four-byte
length of the parameter stream. That stream includes every scale, coordinate,
bias and cutoff. The correction stream follows. The
[encoder and decoder](mix.cpp) reopen every archive and compare all 18,718,021
ranks and the original header and padding byte for byte. Use only files made by
this program.

The decoder needs the previously decoded corrections for any new prediction.
This is a sequential archive. The extra vector state alone takes 7,832,320 bytes
at 320 coordinates using 32-bit integers. Both training and model selection used
the same frozen input. We tuned the step sizes, block scaling and gate on it. We
have no independent evidence for these savings on other universes or at larger
scales.

## Reproduction

Use the input and libraries described in the [original study](../../ordinal/).
We used GCC 16.2 on a Ryzen 9 9950X and NumPy 2.5.5's OpenBLAS 0.3.34. The
original 288-coordinate checkpoint used three threads. The 320-coordinate one
used a single thread. Floating-point fitting can differ across systems. All
calculations at decode time are integer operations.

```bash
base=ai/inference/experiments/functional
d=$base/multiple/ordinal
out=$(mktemp -d)
table=tmp/semantic-ranks/ranks.bin
lib=$(realpath .venv/lib/python*/site-packages/numpy.libs/*blas*)
export LD_LIBRARY_PATH=$(dirname "$lib")
g++ -std=c++20 -O3 -march=native "$base/ordinal/fit.cpp" "$lib" -o "$out/fit"
g++ -std=c++20 -O3 -march=native "$d/mix.cpp" -o "$out/mix"
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 "$out/fit" "$table" "$out/320." 320 250
"$out/mix" "$table" "$out/320.250" 320 14 2 14 "$out/semantic.ms"
"$out/mix" decode "$out/semantic.ms" "$out/rebuilt.bin"
cmp "$table" "$out/rebuilt.bin"
```

To repeat the comparison on both checkpoints, continue with

```bash
OPENBLAS_NUM_THREADS=3 OMP_NUM_THREADS=3 taskset -c 10-12 "$out/fit" "$table" "$out/288." 288 100
{
  head -1 "$d/results.csv"
  tail -n +2 "$d/results.csv" | while IFS=, read -r k scale power mode rest; do
    step=250
    if [ "$k" = 288 ]; then step=100; fi
    "$out/mix" "$table" "$out/$k.$step" "$k" "$scale" "$power" "$mode" "$out/test"
  done
} > "$out/results.csv"
diff "$d/results.csv" "$out/results.csv"
```

The SHA-256 of our 320-coordinate checkpoint was
`de8a7a349aecc22ca36574578f5020b7e03c2e52b86e5c1ee79879e73a3b06f8`. The
1,502,449-byte archive was
`75bddb0f0cc73420f2c7f4cbac1d30585dac6d52508044ccefafefc6879c3737`.
