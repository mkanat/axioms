# Learning one expression shared by many rows

The [search](shared.cpp) recovered a 23-byte function for 2,096,128 synthetic
ranks. It found the same expression after we changed 20,826 ranks at random. The
corrected version took 41,684 bytes. Permuting the Entity numbers removed the
advantage. Across the two original word lists and the 15 additional test files,
no discovered symbolic function beat direct Zstandard compression.

## Formula family

For Entity numbers $i<j$, write $y(i,j)$ for the rank minus one. Look for

$$
y(i,j) = A(i) Z(j) + B(i) \pmod {16}.
$$

Each row can multiply the same sequence $Z$ by a different odd number and shift
the result by a different amount. We can search for $Z$ before knowing the
multipliers and shifts.

1. Choose 16 columns from the second half of the matrix with replacement. For
   each row in the first half, subtract its first sampled value from its other
   values. Look for the first odd difference $d$. Multiply every difference by
   $d^3$ and keep its remainder modulo 16. Ignore samples with no odd
   difference.
2. This removes the row parameters. The subtraction removes $B$. The odd
   multiplier appears four times after the multiplication. Every odd fourth
   power is 1 modulo 16, as we can check for 1, 3, 5, ..., 15.
3. Enumerate 69,905 expressions in the column number. Compare their normalized
   samples with those of the rows. Sum the matching row counts over four
   samples. Keep up to four distinct candidates with positive counts, merging
   equivalent normalizations on the complete column range.
4. For each candidate, try every odd multiplier in each row. Count how often
   each shift makes the prediction correct. Keep the combination with the most
   agreements.
5. Search the same expressions with a final multiplication and addition for each
   sequence of fitted row parameters. Use 16 evenly spaced indices in the first
   two thirds of the sequence. Compare storing both sequences, predicting both,
   and, if either fits that sample perfectly, predicting just one.
6. Evaluate all pairs. Store the differences modulo 16, packed two per byte and
   compressed with Zstandard level 6. Omit this stream if all predictions are
   correct. Decode each new best candidate from its bytes and compare every
   value with the input.

A second search drops the requirement that $Z$ be a short expression. Try the
first four rows separately as literal templates, filling unavailable positions
with zero. Fit the row parameters as in step 4. Also try refining each template
entry by voting over the first 64 available rows. A row votes for the template
entry implied by its parameters and observed rank. Refit the row parameters once
after voting. This version stores all three arrays.

## Measurements

The [CSV](results.csv) includes packed ranks and Zstandard level 6 applied
directly to those same bytes, both with a ten-byte header. Each function has a
seven-byte header, followed by a description of each of $Z,A,B$. Each
description is either a packed array or a length byte, the operation bytes and
one byte for its final multiplier and shift. Shared reader code is excluded. The
correction stream requires sequential decoding. A function without corrections
supports immediate evaluation at a given pair.

The main control uses $q=\lfloor j^2/7\rfloor\bmod 97$ and

$$
\begin{aligned}
Z(j)&= q\mathbin{\mathrm{XOR}}\lfloor q/16\rfloor,\\
A(i)&= 2\operatorname{popcount}(3i\mathbin{\mathrm{XOR}}\lfloor 3i/2\rfloor)+1,\\
B(i)&= \lfloor i^2/5\rfloor \bmod 31.
\end{aligned}
$$

XOR marks the positions where the binary digits differ. Popcount counts the
ones. The search saw just the ranks. We deliberately built this control out of
available operations. The recovered instructions were `4adf`, `3e5` and `49c`
respectively, with the indicated final multipliers and shifts. These ten
instructions, six parameter bytes and seven header bytes account for all 23
bytes.

The expressions start with the input and use at most four operations in
sequence. Instructions `1` through `6` add one, double, triple, square, count
ones and count binary digits respectively. Instructions `7` through `a` divide
by 2, 3, 5 and 7 with truncation. Instructions `b` through `d` take remainders
modulo 11, 31 and 97. Instructions `e` through `g` take XOR with the value
shifted right by 1, 4 and 8 bits. Use unsigned 32-bit arithmetic throughout.

Selected results are in bytes including corrections. A dash means no candidate
passed the sample test.

| Input                            | Direct Zstandard | Literal template | Symbolic template |
| -------------------------------- | ---------------: | ---------------: | ----------------: |
| Formula                          |           95,517 |            3,079 |                23 |
| Formula with about 1% changes    |          162,435 |           44,740 |            41,684 |
| Formula after renumbering        |          908,283 |          636,221 |                 — |
| Formula with random shifts       |           94,941 |            3,079 |             1,099 |
| Random shifts and column values  |          218,722 |            3,079 |                 — |
| Independent random ranks         |        1,048,107 |        1,051,176 |                 — |
| Graph                            |        3,234,944 |        2,833,178 |                 — |
| Word vectors                     |        7,425,205 |        6,977,958 |                 — |
| Addition with observed decisions |          190,549 |           69,767 |                 — |
| Votes                            |           38,085 |           32,875 |                 — |
| Animal ratings                   |            2,984 |            2,884 |                 — |

For the random shifts, the search recovered the multiplier rule and stored the
shifts. One entry still required correction. When several multipliers fit a
short row, the fitted shift can depend on which multiplier wins the tie. The
search kept the original shift when it switched to the multiplier rule.

On the voting data it helped to keep a table of column values. On the renumbered
control the expression search failed even though recording the permutation and
applying the original program would have been cheap. A failed search says little
about other formulas or other ways of numbering the Entities.

## Reproduction

Prepare the [original rank lists](../), [additional completions](../panel/),
[ratings](../observed/) and [empirical inputs](../empirical/). The controls are
generated in memory. Run from the repository root with GCC 16.2 and Zstandard
1.6.0. The prototype expects trusted four-bit SR01 inputs with 32 through 8,192
Entities.

```sh
d=ai/inference/experiments/functional/shared
out=$(mktemp -d)
g++ -O3 -std=c++20 -Wall -Wextra "$d/shared.cpp" -lzstd -o "$out/shared"
export LC_ALL=C
"$out/shared" tmp/word-ranks/ranks.bin tmp/semantic-ranks/ranks.bin \
    tmp/fc-panel/{addition,animals,automobiles,digits,flat,fruits,furniture,hierarchy,mixed,permuted,quartic,uniform,various,vegetables,votes}.bin > "$out/results.csv"
diff "$d/results.csv" "$out/results.csv"
```
