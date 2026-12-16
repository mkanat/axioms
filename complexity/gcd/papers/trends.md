# What changes as the GCD cutoff grows?

Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander.

Which costs should we pay to find a common measure? We have the three
individuals of [the GCD paper](../the_cost_of_finding_the_gcd.md) and count the
run alone. Give the same weight to each **ordered reduced ratio** with arm sum
at most N. This models one explicit population. For example (2,3) and (3,2) each
count once. Scaling (2,3) to (8,12) gives the same run.

The [small search](../search/results/README.md) varies the algorithm, including
underdetermined placements. Here we vary the input exhaustively and compare
sixteen specific algorithms. Large N in this experiment is evidence about their
relative performance. The full minimum W is still open starting at six.

## 1. Total work

The fixed anchor of §6.6 doubles when the long arm is more than twice the short
one. The switches of §6.7 first use subtraction. Switch 1 starts doubling when
the same side is still shorter after a subtraction. Switch 2 waits for two
consecutive subtractions. Each uses only observations available on its own path.

|      N |     Inputs | Worst fixed | Worst 1 | Worst 2 | Mean fixed | Mean 1 | Mean 2 |
| -----: | ---------: | ----------: | ------: | ------: | ---------: | -----: | -----: |
|     64 |      1,259 |          56 |      55 |      56 |     36.716 | 34.671 | 35.106 |
|    256 |     19,947 |          76 |      77 |      80 |     52.965 | 49.804 | 49.906 |
|  1,024 |    318,963 |          99 |      97 |     103 |     69.197 | 64.707 | 64.726 |
|  2,048 |  1,275,585 |         109 |     107 |     113 |     77.303 | 72.109 | 72.108 |
|  4,096 |  5,100,019 |         119 |     117 |     123 |     85.410 | 79.496 | 79.485 |
| 16,384 | 81,599,337 |         140 |     137 |     143 |    101.622 | 94.257 | 94.233 |

From 256 to 16,384, six doublings add 60 to the worst work of switch 1 and 64 to
that of fixed X. The logarithmic **order** has a proof in §§6–7. These
differences alone give no limiting coefficient.

The mean advantage reverses. After N = 20 the next lead for switch 2 over switch
1 is at 1,708. They trade places repeatedly. Switch 2 wins at **every cutoff
from 1,949 through 16,384**. At the last cutoff, its advantage is only 1,941,944
/ 81,599,337 actions per input. Its worst case costs six more. The
[crossover record](../search/results/trends/crossover.csv) includes each change
of sign and the powers of two. This comparison includes all intermediate cutoffs
because neither procedure depends on N.

The [new bisection procedure](bisection.md) lowers both costs. It keeps the
interval containing the reflected position, then halves that interval. The
smaller stock sometimes requires reconstructing a midpoint.

|      N | Worst with four | Worst with five | Mean with four | Mean with five |
| -----: | --------------: | --------------: | -------------: | -------------: |
|     64 |              42 |              41 |         29.942 |         29.589 |
|    256 |              56 |              53 |         42.334 |         41.291 |
|  1,024 |              72 |              69 |         54.722 |         52.707 |
|  2,048 |              78 |              75 |         60.914 |         58.356 |
|  4,096 |              86 |              81 |         67.104 |         63.984 |
| 16,384 |             102 |              97 |         79.486 |         75.215 |

For these two procedures [reverse phase analysis](reverse.md) extends the
worst-case comparison to N = 2^128. The [growth proof](growth.md) gives the
limiting coefficients.

## 2. Keep the three accounts

At N = 16,384 the maxima are as follows. Each read counts once, each placement
uses two imposed decisions, and the first use of each helper adds a creation. In
these procedures F = 2(C + U), where U counts Changes. This identity is specific
to their placements.

| Procedure                                   |      R |             F |  C |             W |
| ------------------------------------------- | -----: | ------------: | -: | ------------: |
| Fixed X                                     |     57 |            80 |  4 |           140 |
| Switch 1                                    |     56 |            78 |  5 |           137 |
| Switch 2                                    |     56 |            82 |  5 |           143 |
| Switch 3                                    |     58 |            86 |  5 |           149 |
| Switch 4                                    |     61 |            92 |  5 |           158 |
| Switch 8                                    |     69 |           110 |  5 |           184 |
| Subtraction with reuse                      | 16,383 |        32,764 |  4 |        49,150 |
| [Mediants](two_helpers.md)                  | 16,383 | 1,073,807,356 |  2 | 1,073,823,741 |
| [Dyadic intervals](dyadic.md)               |     29 |           650 |  2 |           681 |
| [Medians](median.md)                        |     27 |         3,754 |  2 |         3,783 |
| [Guided](median.md)                         |     27 |          1954 |  2 |          1983 |
| Guided + 1                                  |     28 |          1344 |  2 |          1374 |
| Guided + 2 or + 3                           |     29 |           520 |  2 |           551 |
| [Bisection with four helpers](bisection.md) |     34 |            64 |  4 |           102 |
| Bisection with five helpers                 |     34 |            58 |  5 |            97 |

For switch 1 there are three relevant runs. Write r, f and c for the prices of a
read, an imposed decision and a creation, all nonnegative. The exact price of
the worst case for this procedure at this cutoff is

    max(56r + 70f + 5c, 55r + 76f + 5c, 54r + 78f + 5c).

The witnesses are (2996,12561), (3269,13114) and (86,14621) respectively.
Charging 56r + 78f + 5c would price a combination that never occurs. Even for a
single algorithm the most expensive input can depend on the prices.

Among these sixteen, when r = f = 1, five-helper bisection wins up to c = 6.
Four-helper bisection wins from 6 to 451/2. Above 451/2 guided2 and guided3 win.
Adjacent choices tie at their common boundary. With f = c = 1 the worst-case
winner changes from five-helper bisection to guided2 and guided3 at r = 459/5,
then to guided at r = 717. These thresholds belong to this cutoff and this menu.
The mean and any hard ceilings must be evaluated separately.

For machine integers see the [separate native experiment](native.md).

## 3. Reproducing the comparison

Run in the [search directory](../search/README.md).

```sh
make -j3 build/trends build/check-counts build/crossover
bash check-trends.sh
OMP_NUM_THREADS=16 ./build/trends build/compare {4..20} 22 24 28 32 48 64 96 128 192 256 384 512 768 1024 1536 2048 3072 4096 6144 8192 12288 16384
OMP_NUM_THREADS=16 ./build/crossover > build/compare/crossover.csv
diff -r results/trends build/compare
python3 choose.py 16384 --all
python3 choose.py 16384 --prices 3/2 1 8 --creations 4
python3 choose.py 16384 --vary C
python3 choose.py 16384 --mean --vary R
```

The [totals](../search/results/trends/totals.csv) include separate maxima and
exact sums. The [paths](../search/results/trends/paths.csv) retain one witness
for every componentwise maximal triple, including those never strictly best for
any price. Discarding a run dominated in all three accounts preserves the
maximum for every nonnegative price vector. For one varying price the order of
the linear costs stays fixed between their intersections. The calculator checks
each intersection and every intervening interval with rational arithmetic.

[The enumeration](../search/trends.cpp) visits each reduced ratio. For the first
seven procedures the initial swap gives mirror executions, so we count both from
a single drawing. Both bisection procedures have the same symmetry. The other
seven trees are scored in both orientations individually.
[The counters](../search/measurements.hpp) execute the first seven with exact
half-units, reject collisions, and check each report against an independent
integer GCD. We also compare each charge with
[the original harness](../check_compact.py) in both orientations through 64.

For the mediant tree a run of k updates to the same endpoint increases p+q by a
constant at each probe. Sum the k charges 4(p+q−1) as an arithmetic progression,
then count the tie and report. For the dyadic tree the investigator can tell
when a bin contains only p/q from its two neighbors. Take the largest b ≤ N with
bp = 1 modulo q and the largest d ≤ N with dp = −1 modulo q. Then a = (bp−1)/q
and e = (dp+1)/q give the neighbors a/b and e/d. The determinant is one on
either side. An intervening ratio would require denominator at least b+q or d+q
respectively, both greater than N. The open bin contains only p/q precisely when
it excludes both neighbors. We apply the same reset guard and count each
instruction in the bit expansion. The numbers used to accelerate scoring are
unavailable to the Observer.

[The independent replay](../search/check-counts.cpp) compares these two counts
and [the median and guided counts](median.md) with actual instructions and
verifies vacancy and the unit report at **every** scored position at **every**
cutoff through 32 for mediants and 128 for the other trees. The larger tables
use the counting formulas. No search through all algorithms or symbolic replay
at N = 16,384 is implied.
