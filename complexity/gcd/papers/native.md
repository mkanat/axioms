# Which GCD should we run on 64-bit integers?

Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander.

The [geometric comparison](trends.md) suggests testing how soon we should pay
for a more expensive operation that makes the numbers smaller. On machine
integers we can try an actual remainder instruction. It has no primitive
counterpart in the geometric experiment. Here we have two unsigned words, and
the unit of measurement is elapsed nanoseconds per pair in a batch.

## 1. Try the workloads separately

These are medians over 36 timed batches per cell on one AMD Ryzen 9 9950X
machine with GCC 16.2.1 and the native C++20 build. Smaller is faster.

| Input population                            | Remainder | Binary | Difference | Hybrid | Adaptive | std::gcd |
| ------------------------------------------- | --------: | -----: | ---------: | -----: | -------: | -------: |
| All ordered reduced pairs through N = 1,024 |     18.63 |  19.71 |       7.66 |   9.11 |     8.31 |    19.31 |
| Random 64-bit words                         |     92.99 | 117.98 |      32.59 |  33.68 |    33.02 |   116.95 |
| Random word and a positive 16-bit word      |     35.88 |  46.20 |      26.35 |  13.54 |    14.05 |    45.31 |
| A number and a multiple of it               |      4.58 |  16.03 |      14.79 |   1.30 |     1.29 |    15.42 |
| Both words divisible by 2³²                 |     56.20 |  61.22 |      18.29 |  19.50 |    19.08 |    60.18 |
| Large consecutive Fibonacci numbers         |    168.38 |  24.16 |      27.59 |  29.08 |    28.05 |    24.17 |

- **Remainder** repeats Euclidean division in the supplied order.
- **Binary** removes common powers of two, strips the remaining powers from each
  operand, sorts the odd parts and subtracts until equal.
- **Difference** does the binary reduction by computing the unsigned difference,
  the smaller operand and the shift count before the next step. The number of
  trailing zeros is identical for a nonzero difference and its unsigned
  negation. Choose the magnitude using the original operand order. Taking the
  smaller of the two wrapped differences would give a wrong result for some
  full-width inputs.
- **Hybrid** orders the operands and takes one remainder before Difference.
- **Adaptive** takes this remainder only if the larger is at least 256 times the
  smaller. This is a trial threshold. Testing the ratio also costs time.
- **std::gcd** is the standard library in the same build. We check the answer of
  each kernel against the Euclidean result on every pair before timing.

For these batches I would start with Difference on random words and Hybrid for
heavily unequal inputs or likely divisibility. On the small repeated set of
Fibonacci pairs, ordinary Binary and the library are practically tied and both
beat Difference. The same two mathematical reductions can have quite different
instruction costs. The comparison gives no machine-independent ranking or claim
of optimal native code.

## 2. When is the initial remainder worth paying for?

Fix one word to have 64 significant bits and the other to have exactly 64−g.
Randomize the lower bits and order. Here are selected rows from the
[three runs](../search/results/native/first.csv).

|  g | Difference | Hybrid | Adaptive |
| -: | ---------: | -----: | -------: |
|  0 |      33.08 |  34.26 |    33.37 |
|  4 |      32.47 |  32.80 |    32.76 |
|  6 |      32.34 |  32.08 |    32.53 |
|  8 |      32.02 |  31.19 |    34.28 |
| 16 |      30.98 |  27.59 |    28.12 |
| 32 |      28.87 |  20.72 |    21.21 |
| 56 |      25.76 |   9.60 |     9.88 |

The small gap near six bits varies across repeated runs. By 16 bits the
advantage of reducing once is clear. At eight bits the adaptive threshold splits
the inputs and the combined procedure is slower than either fixed choice.
Charging for selection matters. If the calling code already knows the workload
it can often choose once outside the loop.

This experiment measures throughput, including the loop and summation. Latency
on dependent chains, larger integers, other processors, compilers and input
mixtures remain separate questions. The Fibonacci sample repeatedly draws from a
small list, which can affect branch prediction. Scaling inputs preserves their
reduced geometric position but can change their processing time as words. There
is no conversion here from nanoseconds to R, F or C.

## 3. Reproduction

Run from [the search directory](../search/README.md).

```sh
make build/native
taskset -c 6 ./build/native > build/local.csv
bash native-report.sh build/local.csv
bash native-report.sh
```

The last command combines the [first](../search/results/native/first.csv),
[second](../search/results/native/second.csv) and
[third](../search/results/native/third.csv) runs. Choose an available logical
CPU for a new measurement. The first two builds used -O3 -march=native and the
third added debugging symbols. Each invocation reuses the same seed. These are
repetitions of the same inputs.

[The benchmark](../search/native.cpp) shuffles once per population. It uses
318,963 pairs for the geometric cutoff, 262,144 per random population and 65,536
per fixed bit gap. It samples multiples by multiplying two positive 32-bit
factors and keeping one. The Fibonacci pairs fit in words with the smaller
member at least 2⁴⁴. Zero cases, full-width edge cases and all pairs through 512
per operand are checked separately. Each kernel gets a warm-up and 12 timed
passes, occupying each position in the running order twice. Checksums are
verified after timing. The host was shared and frequency was unconstrained.

## 4. Do the expensive geometric inputs also take longer on a processor?

We can run the same integers through all three reductions. Start from each of
the [five expensive patterns](prices.md). Give it a variable small pair at the
end of the computation so we can test many different inputs. For each resulting
pair also test a neighbor obtained by adding **two** to the larger word. This
preserves order and both parities. Keep only pairs for which both GCDs are one.

Each cell below compares the patterned population to its neighbors, in that
order. The first three columns of measurements are means in the natural units of
the algorithms. The last two are median nanoseconds per pair.

| Inverse period |   Five-helper W | Euclidean divisions | Binary difference steps |  Remainder ns | Difference ns |
| -------------- | --------------: | ------------------: | ----------------------: | ------------: | ------------: |
| 4              | 401.89 / 376.94 |       19.25 / 25.72 |           41.76 / 41.77 | 55.30 / 72.57 | 30.94 / 30.90 |
| 3,4            | 415.88 / 392.49 |       21.24 / 27.25 |           43.07 / 43.06 | 59.89 / 76.33 | 31.71 / 31.69 |
| 3              | 417.85 / 386.83 |       23.26 / 29.83 |           43.28 / 43.29 | 64.24 / 83.04 | 31.80 / 31.81 |
| 2,3            | 407.86 / 383.08 |       25.26 / 30.06 |           42.59 / 42.58 | 67.73 / 83.70 | 31.40 / 31.39 |
| 2              | 410.67 / 386.27 |       28.79 / 33.34 |           43.55 / 43.57 | 76.78 / 91.34 | 31.99 / 32.00 |

All five comparisons reverse direction between bisection work and Euclidean
divisions. The difference kernel barely changes. Timing differences of a few
hundredths of a nanosecond here are too small to rank. Even on the patterned
inputs, where Euclidean division does well relative to its neighbors, the
difference kernel wins over repeated division in these batches.

There is an exact explanation for the division count on a patterned input. Let
D(b,s) count the remainder operations to reach zero, starting with the larger
arm. The inverse step on x ≤ y sets t = x+y and gives

    D(2ⁱt+x,t) = 1 + D(t,x) = 1 + D(y,x).

The first remainder is x. The next division sees the same remainder from x+y as
from y. Every inverse phase thus adds **one division**, independently of how
many doublings and bisections the geometric procedure executes. Starting at
(1,1) and adding k phases takes k+1 divisions. Supplying the smaller word first
adds one when the arms differ. [Division.lean](../search/Division.lean) checks
these statements for arbitrary positive sorted seeds and sequences of scales.
The effect of perturbing the larger word is empirical.

The [generator](../search/patterns.hpp) draws two integers from 1 through 4095,
sorts, and keeps coprime seeds with sum from 2048 through 4095. Repeat the
listed inverse period as many whole times as the 64-bit sum permits, reserving
two units for the neighbor. Randomly swap both pairs together. Each population
uses 65,536 draws with replacement. The matched inputs control for size within a
row. Rows may have different size distributions.

The [counts](../search/results/patterns/counts.csv) are exact totals from
[forward execution](../search/pattern-costs.cpp). A binary step counts a nonzero
difference followed by removal of all its powers of two. The timing protocol is
the one in §3, with three runs on CPU 6 and the same seed for each. The raw
batches are in the [first](../search/results/patterns/first.csv),
[second](../search/results/patterns/second.csv) and
[third](../search/results/patterns/third.csv) files.

```sh
make check-patterns
taskset -c 6 ./build/native --patterns > build/local-patterns.csv
bash native-report.sh build/local-patterns.csv
```
