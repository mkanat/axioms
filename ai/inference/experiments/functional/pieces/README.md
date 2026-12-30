# Compiling an integer list into a piecewise function

The [compiler](pieces.hpp) takes a nonempty list of unsigned 64-bit integers. It
produces a byte array from which we can read an arbitrary position. The
[driver](run.cpp) verifies every output. For example, from the repository root
with GCC and C++20, run

```sh
d=ai/inference/experiments/functional/pieces
out=$(mktemp -d)
g++ -std=c++20 -O3 -Wall -Wextra "$d/run.cpp" -o "$out/run"
seq 0 4095 | awk '{print $1*$1+2}' | "$out/run" text "$out/squares.fc"
"$out/run" get "$out/squares.fc" 11
```

The last command returns 123. The driver reads the file into memory and then
calls `at`. The lookup itself needs neither a scan of the file nor the input
list. Use only files produced by this compiler.

## Selecting functions

For an interval starting at local position zero, the candidates are

- The minimum value plus an array of unsigned differences from the minimum. A
  constant interval needs no array.
- An exact repeating pattern of length 2 through 32.
- The straight line through the first two values.
- The quadratic through the first three values.

The last two are eligible on intervals of at least three entries. We use the
first value $a$, first difference $b$ and second difference $c$, giving
$a+bi+ci(i-1)/2$. The line sets $c$ to zero. Evaluation uses arithmetic modulo
$2^{64}$, dividing one of the consecutive integers by two before multiplying.
For a block, correct every mismatch using a sorted list of two-byte local
positions and full replacement values. Look up a correction by binary search.

Each page contains up to 4,096 entries. For a part longer than 16 entries, also
try splitting at its midpoint. Compare the cheapest unsplit candidate with three
bytes plus the two children's best costs. The three bytes give the split
instruction and the byte length of the left child. We can skip a split if even
the shortest possible children can't improve the result. This dynamic program
finds an optimum within the tested choices, including the restriction on how
polynomial coefficients are derived.

The top-level choice compares the following layouts, including a common 24-byte
header that gives the layout number, bit width and list length.

| Mode | Data                                                                            |
| ---: | ------------------------------------------------------------------------------- |
|    0 | Fixed width entries using enough bits for the largest integer, at least one bit |
|    1 | One eight-byte offset per page, then the chosen trees                           |
|    2 | One unsplit function for the entire list, with no polynomial exceptions         |

The reader follows at most eight splits. The compiler's page size, period limit
and number of predictors are fixed. Both the search work and the memory in this
implementation grow linearly with the number of entries. The best result cannot
exceed the fixed-width layout. [NeaTS](https://arxiv.org/abs/2412.16266)
explores more flexible partitions and approximations for time series.

## Measurements

Here are selected [results](results.csv) in bytes. The four synthetic lists have
1,048,576 entries. A mixed page contains four equally long pieces, namely a
quadratic, a repeating sequence, random integers from a narrow range and a line
with occasional substitutions.

| Input                      | Fixed width |    Chosen |
| -------------------------- | ----------: | --------: |
| Quadratic                  |   5,242,904 |        49 |
| Period 13                  |   1,179,672 |        41 |
| Mixed                      |   2,621,464 |   199,704 |
| Mixed, randomly rearranged |   2,621,464 | 2,621,464 |
| Graph                      |   9,359,035 | 5,956,099 |
| Word vectors               |   9,359,035 | 9,307,683 |

The two [fixed inputs](../) use the stored rank minus one, so the width is four
bits. The different header accounts for 14 extra bytes compared with the
original file. Both rearranged word lists and the uniform random control stayed
at the fixed width.

To repeat the full study after preparing both input files, use the same compiler
command as above and run

```sh
"$out/run" study tmp/word-ranks/ranks.bin tmp/semantic-ranks/ranks.bin "$out" > "$out/results.csv"
diff "$d/results.csv" "$out/results.csv"
```

The program reopens both word indexes before checking all entries. It also
exercises widths 1 through 64 at 11 lengths including page and split boundaries.
We used GCC 16.2 with libstdc++. The random controls use a fixed seed but the
shuffle can vary between standard libraries.
