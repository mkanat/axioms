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
[three runs](results/native/first.csv).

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

Run from [the search directory](README.md).

```sh
make build/native
taskset -c 6 ./build/native > build/local.csv
bash native-report.sh build/local.csv
bash native-report.sh
```

The last command combines the [first](results/native/first.csv),
[second](results/native/second.csv) and [third](results/native/third.csv) runs.
Choose an available logical CPU for a new measurement. The first two builds used
-O3 -march=native and the third added debugging symbols. Each invocation reuses
the same seed. These are repetitions of the same inputs.

[The benchmark](native.cpp) shuffles once per population. It uses 318,963 pairs
for the geometric cutoff, 262,144 per random population and 65,536 per fixed bit
gap. It samples multiples by multiplying two positive 32-bit factors and keeping
one. The Fibonacci pairs fit in words with the smaller member at least 2⁴⁴. Zero
cases, full-width edge cases and all pairs through 512 per operand are checked
separately. Each kernel gets a warm-up and 12 timed passes, occupying each
position in the running order twice. Checksums are verified after timing. The
host was shared and frequency was unconstrained.
