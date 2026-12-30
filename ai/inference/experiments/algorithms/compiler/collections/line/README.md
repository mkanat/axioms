# Compiling an equally spaced line

**Store one position per Entity.** For an individual question inside the line,
read three positions, subtract the subject's position from each alternative's
and compare the absolute values. Underlying Entity identifiers can be in any
order.

There are two different reasons to use this index.

- The input contains simple Collection ties that **force an equally spaced
  line**. The index then represents the actual geometry of those Entities up to
  similarity. It also gives the positions of their Collections by averaging.
- The individual answers **agree with** the answers on an equally spaced line.
  Use the index for those individual questions only. Keep the original facts for
  Collection questions and for inference involving outside Entities.

For example, positions 0, 1, 2 give AB = BC < AC. A triangle with sides AB =
BC = 1 and AC = 1.5 gives the same individual answers. In the first case A ties
B and the midpoint of A and C. In the second case A favors that midpoint.
Supplying the tie to compress the triangle would change an answer.

## Recognition from simple Collection decisions

The
[construction in the paper](../../../../../notes/collections.md#one-extra-answer-always-suffices)
uses $n-1$ ties, with each participant an individual or a pair. For each
consecutive triple A, B, C, A ties B and (A, C). For the last tie let A and B be
the first two and C and D the last two Entities. (A, D) ties (B, D) and (A, C).
For three Entities, B and C in that last comparison are the same Entity.

The triple ties give $2AB=AC$, so $AB\le BC$ along the chain. The last tie
equates the first and last steps. All steps are then equal. Each triangle is
straight with its middle Entity halfway between its neighbors.

The [recognizer](line.cpp) accepts that particular template with the labels and
the rows independently shuffled. It expects the participant and member order
above. It records the two successive links of every triple and checks for a
single path through every identifier with each required triple present once and
the exact closing tie. This takes linear time and space. A different certificate
might force the same shape. If the check fails, keep the ordinary inference
path.

## Recognition from a complete individual record

Start with [certified ranks](../../certify/) for all individual questions in the
proposed block. The compiler can recognize the pattern without asking all
$n(n-1)(n-2)/2$ questions.

1. Choose any Entity and find its farthest alternative. On a line any such
   alternative is an endpoint. Either endpoint works in case of a tie.
2. Place this endpoint first and sort all others by increasing rank from it.
   This is the only candidate order up to reversal.
3. For each subject visit the positions one step away, then two steps away,
   continuing to the farthest end. At each step, the two alternatives must tie
   when both exist. Ranks must strictly increase between steps. Reject on the
   first mismatch.

This checks every subject's weak ranking in $O(n^2)$ time, with $O(n)$
additional storage. Differences that have no common endpoint need never be
compared. The test can therefore succeed even when the supplied ranks
distinguish disjoint pairs that have the same separation on the line.

The compiler needs a complete record or an independent certificate of the
answers. A sparse record that merely fits on a line can still admit other
answers. A compiler searching many blocks would also have to account for the
cost of finding candidates. These tests start with a candidate block.

## Measurements

The experiment uses synthetic lines of 6,119 and 1,048,576 Entities. The smaller
case has the vocabulary size of the word data. Its ordering was generated
independently of those data. All sizes are array bytes, excluding labels, block
membership lookup and file headers. Positions assume compact IDs within the
block. Packed arrays include eight padding bytes.

|  Entities | Representation                    |      Bytes | Median conversion to 32-bit positions |
| --------: | --------------------------------- | ---------: | ------------------------------------: |
|     6,119 | Explicit simple ties              |    171,304 |                              0.037 ms |
|     6,119 | Certified 32-bit triangular ranks | 74,872,084 |                            218.781 ms |
| 1,048,576 | Explicit simple ties              | 29,360,100 |                             18.487 ms |

The conversion timers start with different information. Each explicit tie has
six 32-bit Entity slots, using a sentinel where a participant is an individual,
and one 32-bit answer. This is a general fixed-width layout. Encoding the common
template once would reduce the certificate to the ordered list of IDs. The
position index is the inverse permutation and can use the same number of bits.
There is no need to materialize the ties when the input is already a certified
individual record.

The rank input distinguishes equal-length disjoint pairs by their left position
modulo separation while preserving every incident tie. After recognition we also
built a smaller rank index using just separation minus one, which is sufficient
for individual answers. The next table compares that index to direct positions.
Each time is the median nanoseconds per question in a batch, including the
answer mask.

|  Entities | Query index             |      Bytes | GCC -O3 | Vectorization disabled |
| --------: | ----------------------- | ---------: | ------: | ---------------------: |
|     6,119 | 32-bit positions        |     24,476 |   2.797 |                  3.053 |
|     6,119 | 13-bit positions        |      9,952 |   0.916 |                  3.792 |
|     6,119 | 13-bit triangular ranks | 30,416,793 |   7.340 |                 23.425 |
| 1,048,576 | 32-bit positions        |  4,194,304 |   6.662 |                  6.690 |
| 1,048,576 | 20-bit positions        |  2,621,448 |   3.957 |                  9.461 |

At 6,119 Entities, the ratio of plain position time to packed rank time was
0.380 [0.369, 0.386] in the default build. Both position formats were faster
than ranks in both builds. At 1,048,576 Entities, the ratio of plain position
time to packed position time was 1.797 [1.558, 1.917] and fell to 0.683 [0.597,
0.742] with vectorization disabled. Test packing on the intended compiler and
machine. We built no quadratic arrays for the million-Entity case. That case
started from the simple ties.

## Verification and reproduction

The [default](results.csv) and [additional](scalar.csv) trials ran serially on
one Ryzen 9 9950X core with GCC 16.2.1. Each size used one warm-up block and 24
paired repetitions. We randomized method order within each block and generated
65,536 new questions per block. One quarter deliberately compare alternatives at
equal separations. The others choose three distinct positions uniformly. Each
build checked all 7,864,320 measured answer masks against the signs of the
differences of squared displacements. Timings exclude question preparation,
validation, parsing and I/O. Maximum process peak was 108,040 KiB across both
builds.

The program also rejects modified certificates and a broken incident tie. The
rank recognizer agreed with exhaustive permutation tests on all 4,683 weak
orders of the six distances among four Entities, accepting 36. The
[analysis](report.py) reports simultaneous 95% intervals for median paired
ratios using binomial tails and a Bonferroni adjustment across eight contrasts.
The intervals assume independent blocks and describe timing variation on the
generated data.

Run from the axioms root. Each report command also takes one of the retained CSV
files without rebuilding the program.

```sh
d=ai/inference/experiments/algorithms/compiler/collections/line
o=$(mktemp -d)
locked=(flock /tmp/axioms-compiler-bench.lock taskset -c 7 timeout 110s prlimit --as=3221225472 --)
"${locked[@]}" g++ -O3 -std=c++20 -march=native -Wall -Wextra "$d/line.cpp" -o "$o/line"
"${locked[@]}" "$o/line" > "$o/results.csv"
"${locked[@]}" g++ -O3 -fno-tree-vectorize -std=c++20 -march=native -Wall -Wextra "$d/line.cpp" -o "$o/scalar"
"${locked[@]}" "$o/scalar" > "$o/scalar.csv"
pkg=ai.inference.experiments.algorithms.compiler.collections.line.report
.venv/bin/python -m "$pkg" "$o/results.csv"
.venv/bin/python -m "$pkg" "$o/scalar.csv"
```
