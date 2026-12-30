# Recovering two functions by eliminating impossible labels

This is a **post-hoc experiment**. After learning how the three superposed lists
in the [multiple-function tests](../) had been generated, we designed a second
search. Each list has 768 Entities and 294,528 ranks. On all three, the search
found an exact function occupying **775 bytes** in place of 147,274 bytes. We
excluded these results from the blind comparison.

## Why the largest ranks help

Give each Entity two numbers $x,y$ from 0 through 15. On a pair $i,j$ the
generator used

$$
r(i,j)=1+\min\left((x_i+x_j)\bmod 16,\;|y_i-y_j|\right).
$$

A rank of 16 requires both expressions inside the minimum to equal 15. So one
Entity has $y=0$ and the other has $y=15$. Their two $x$ values must add to 15.
Just 32 of the 65,536 ordered pairs of labels remain possible. Once we try one
label, the other is determined. This comparison restricts both functions at the
same time.

## Searching for the labels

The [solver](solve.cpp) gets the list and its dimensions. It tries sixteen
formulas in order, stopping at the first exact fit. Each has two inner functions
and an outer operation, all acting on four-bit integers.

| Choice                                      | Operations                                              |
| ------------------------------------------- | ------------------------------------------------------- |
| First inner function on the two $x$ values  | Sum modulo 16 or bitwise exclusive OR                   |
| Second inner function on the two $y$ values | Absolute difference or minimum                          |
| Combine results before adding one           | Maximum, sum modulo 16, bitwise exclusive OR or minimum |

For a fixed formula the search proceeds as follows.

1. Try each pair of labels once. Record which labels of the second Entity are
   possible for each first label and each resulting rank.
2. Find an observed rank with the fewest possible label pairs. Start with the
   two Entities from an occurrence of that rank.
3. Try a label for one Entity. For every unassigned Entity, remove all labels
   incompatible with its observed rank with the newly assigned Entity. Represent
   a set of remaining labels by 256 bits.
4. After assigning the starting pair, continue with whichever Entity has the
   fewest choices. If a set becomes empty, undo the last assignment and try
   another label.

The archive contains a four-byte tag, two bytes for the Entity count, one byte
selecting the formula and one byte per Entity. A lookup reads two labels and
evaluates the formula. Several label assignments can give identical answers.
Reflecting all $y$ values around 7.5, for instance, preserves every difference
in absolute value.

The [three original cases and 20 new seeds](results.csv) all selected formula 3,
the minimum above. The [earlier algebraic search](../algebra/) also identified
this combination among its candidates on the original three lists. Its fitted
labels still left between 58,405 and 87,554 errors. The change here was to
require agreement at each assignment and undo choices that led to
contradictions.

Three other panel files, the single-rule controls, admitted exact formulas, too.
None of the 17 [original lists](../../panel/) did so within our budget. Each
candidate stops starting new branches after three million checks of unassigned
Entities. Search can take exponential time. Even a successful assignment would
need at least $n(n-1)/2$ checks, so the budget precludes success on the largest
inputs. In the CSV, a chosen value of −1 means literal storage. A nonzero
unfinished count means some candidates reached the limit.

## Allowing errors

Changing just the first entry by flipping its low bit on the first fresh list
made all sixteen formulas fail the exact test. We then fixed the formula at the
known minimum and tried recovering its parameters despite changes.

1. Draw 24 Entities without replacement. Solve the exact problem on their 276
   pairs.
2. For each remaining Entity, choose the label with the fewest errors against
   those 24. Then make up to three passes updating each label against the whole
   list, keeping the old label on ties.
3. Try up to 128 subsets, stopping after eight successful subset fits. Save the
   shortest result, including three bytes per remaining error for its position
   and replacement value. Fall back to literal storage. An earlier attempt that
   stopped after one fit sometimes chose poor labels.

We tested 20 fresh seeds at each error rate. We disturbed the ranks by flipping
the first low bit or by independently selecting positions at the specified rate
and changing each to a different rank. The search did not receive the positions,
true labels or unedited values.

| Changes          | Lists recovering every unedited rank before corrections | Total bytes after corrections or fallback |
| ---------------- | ------------------------------------------------------: | ----------------------------------------: |
| First entry only |                                                20 of 20 |                                       778 |
| 0.1%             |                                                20 of 20 |                            1,594 to 1,807 |
| 1%               |                                                20 of 20 |                            9,103 to 9,877 |
| 10%              |                                                 0 of 20 |                                   147,274 |

At 10% corruption a given subset has probability $0.9^{276}$ of avoiding every
edit. No subset fit succeeded in those trials. All 80
[final descriptions](noise.csv) decoded byte for byte, including the literal
fallbacks. This extension assumes the correct combination of functions is
available in advance.

## Reproduction

Prepare the [original inputs](../../panel/) and [additional inputs](../) first.
Run from the repository root with GCC and C++20.

```sh
d=ai/inference/experiments/functional/multiple/overlap
out=$(mktemp -d)
g++ -std=c++20 -O3 -Wall -Wextra -march=native "$d/solve.cpp" -o "$out/solve"
export LC_ALL=C
"$out/solve" tmp/fc-multi/blind/*.bin tmp/fc-panel/*.bin tmp/word-ranks/ranks.bin tmp/semantic-ranks/ranks.bin > "$out/results.csv"
"$out/solve" --noise > "$out/noise.csv"
diff "$d/results.csv" "$out/results.csv"
diff "$d/noise.csv" "$out/noise.csv"
```
