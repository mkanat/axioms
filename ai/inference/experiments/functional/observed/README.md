# Complete human ratings of image pairs

**The six sets required between 65 and 112 rank levels to preserve all
individual answers.** Each set contains 120 images and ratings for all 7,140
unordered pairs. The requirement holds even if we are free to change the order
of pairs with no image in common.

## Measurements

We used Joshua C. Peterson, Joshua T. Abbott and Thomas L. Griffiths's
[image similarity ratings](https://github.com/jcpeterson/peterson2018-image-similarity/tree/ac3ad35f1f3a4f25dd9e1a4393b2c3a3914eb128)
([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)), described in
[Peterson et al. 2016](https://escholarship.org/uc/item/63c047pd) and
[Peterson et al. 2018](https://doi.org/10.1111/cogs.12670). We downloaded only
the six ratings tables. Our [converter](ratings.py) checks the file hashes, the
full set of pairs and the eight to ten integer ratings from 0 to 10 per pair. No
pairs required a predicted score. Together the tables contain
[427,862 ratings](data.csv).

An individual answer here compares **two mean ratings with a common image**. The
participants rated pairs separately. The comparisons come from averaging
participants' ratings, so a strict preference may rest on a small difference in
sample means. There are no comparisons across sets.

Index images in ascending order of their filename stems within each set. Compute
the exact fraction for each mean and assign consecutive ranks from highest mean
to lowest, preserving ties. We store the rank minus one. We also make a four-bit
version for comparison with the word experiments. It uses
$\operatorname{round}(1.5(10-\text{mean}))$, rounding halves to even. This
operation can turn a strict preference into a tie. It cannot reverse one.

| Set         | Distinct means | Minimum levels | Original ties | Ties added by rounding | Ties added with optimized cutoffs |
| ----------- | -------------: | -------------: | ------------: | ---------------------: | --------------------------------: |
| Animals     |            125 |            112 |        33,647 |                128,428 |                            40,052 |
| Automobiles |            109 |             65 |       102,968 |                285,758 |                             4,291 |
| Fruits      |            128 |             90 |        28,568 |                151,097 |                            34,043 |
| Furniture   |            115 |             87 |        28,512 |                153,859 |                            29,488 |
| Various     |            101 |             88 |        65,510 |                187,636 |                            15,426 |
| Vegetables  |            137 |            100 |        28,018 |                152,153 |                            30,234 |

Each set has $120\binom{119}{2}=842{,}520$ individual questions, counting the
two orders of the alternatives once. Of 5,055,120 questions, ordinary rounding
changes 1,058,931 (20.95%). Optimizing the 15 cutoffs for each set still changes
153,534 (3.04%). These are losses before any compression.

## Deriving the minimum

The [calculation](bins.py) processes pairs from highest to lowest mean. Among
pairs at the same mean, join pairs that share an image. All pairs in each
connected component must tie. Assign the component one more than the largest
level already used at any of its images, starting at level one. This is the
smallest possible level at every step. The preceding components force this lower
bound by induction, and our assignment reaches it. We separately check all the
resulting row orders and ties. This minimum counts levels in a symmetric rank
table. It gives no lower bound on compressed bytes.

For the four-bit test we also found the [best cutoffs](levels.csv) among all
partitions of the ordered means into 16 consecutive intervals. If an image has
$k$ alternatives in one interval, it contributes $k(k-1)/2$ ties there. Add
these counts over the images. For each prefix of the ordered means and each
number of intervals, try every possible last interval. Add its cost to the best
cost for the shorter prefix with one fewer interval. Keep the smallest sum.
Original ties contribute a fixed amount, so minimizing all ties minimizes added
ties as well.

## Function searches

We ran the [piecewise compiler](../pieces/) on the **exact** ranks. Both sizes
include its 24-byte header. It verified each recovered integer. For a separate
test we ran the [five-token search](../symbolic/) on the **rounded** ranks.
Every search kept its 3,580-byte packed table. The final column counts errors in
the best expression before applying exceptions.

| Set         | Exact, packed bytes | Exact, piecewise bytes | Rounded, expression errors out of 7,140 |
| ----------- | ------------------: | ---------------------: | --------------------------------------: |
| Animals     |               6,272 |                  6,272 |                                   5,275 |
| Automobiles |               6,272 |                  6,140 |                                   2,756 |
| Fruits      |               6,272 |                  6,272 |                                   5,037 |
| Furniture   |               6,272 |                  6,272 |                                   4,613 |
| Various     |               6,272 |                  6,110 |                                   4,126 |
| Vegetables  |               7,164 |                  6,559 |                                   5,182 |

Neither search establishes a limit on what other functions can achieve.
Recovering the exact ranks preserves the order of the means, without recovering
the original ratings or their magnitudes.

## Reproduction

Run from the repository root with Python 3.12 or later and a C++20 compiler. The
original ratings and exact integer lists stay in `tmp/fc-panel/observed/`. The
six four-bit files go in `tmp/fc-panel/`. They use ordinary rounding.

```sh
d=ai/inference/experiments/functional
out=tmp/fc-panel/observed
mkdir -p "$out"
python3 "$d/observed/ratings.py" > tmp/ratings-check.csv
diff "$d/observed/data.csv" tmp/ratings-check.csv
python3 -m ai.inference.experiments.functional.observed.bins > tmp/levels-check.csv
diff "$d/observed/levels.csv" tmp/levels-check.csv
g++ -std=c++20 -O3 "$d/pieces/run.cpp" -o "$out/pieces"
g++ -std=c++20 -O3 "$d/symbolic/search.cpp" -o "$out/search"
set --
for name in animals automobiles fruits furniture various vegetables; do
    printf '%s,' "$name"
    "$out/pieces" text "$out/$name.fc" < "$out/$name.txt"
    set -- "$@" "tmp/fc-panel/$name.bin"
done
"$out/search" "$@"
```
