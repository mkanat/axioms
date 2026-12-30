# Learning which formula to use for each pair

On three [held-out lists](../), the [search](tree.cpp) found a single bit that
selects between two formulas. Number the Entities from zero and write $a<b$. For
`u102`, test bit 3 of the bitwise XOR of $a$ and $b$, counting from zero at the
right. If it is zero, return $b-a$. Otherwise return $a+b$. Take the remainder
modulo 16 and add one to obtain the rank. For `u112` and `u119`, use bits 5 and
4 respectively. Each program reproduced all 294,528 entries without corrections
in 32 bytes.

## Does changing the formula help?

A split can save space just because different ranks are common on either side.
To measure this effect we kept the selected branches, forced the single global
formula at every leaf and recoded the corrections with a separate frequency
table at each leaf. The control repeats the formula bytes at each leaf, just as
the tree does.

| Input                 | One formula | Same formula on every branch | Selected tree | Errors before corrections |
| --------------------- | ----------: | ---------------------------: | ------------: | ------------------------: |
| Graph                 |   6,274,540 |                    5,128,952 |     5,128,952 |                10,340,683 |
| Word vectors          |   7,903,882 |                    7,682,027 |     7,682,027 |                15,740,647 |
| Mixed                 |   6,646,288 |                    4,627,077 |        49,006 |                    28,760 |
| u102                  |      81,728 |                       55,349 |            32 |                         0 |
| u104                  |     103,381 |                       69,419 |            40 |                         0 |
| u111                  |     109,638 |                       77,275 |            93 |                         9 |
| All 24 held-out lists |   2,189,191 |                    1,876,058 |     1,485,938 |                 2,838,138 |

Sizes are bytes. On both word lists, local frequencies accounted for the entire
saving. On the [mixed panel input](../../panel/) the search recovered both
thresholds at 3,059 and all three formulas. The remaining errors match the
number of overridden entries. We developed the method on the panel, then froze
it before testing the 24 other files. Twelve of those benefited from splitting
and eight also beat the fixed-formula control. Four trees with branches and
three single formulas needed no corrections. On three files the archives
exceeded the packed input.

## Search and archive

1. Sample up to 32,768 pairs. Try weighted sums of two features, or of $a$, $b$
   and another feature. Features include products, bitwise operations and
   $U(x)=x(x-1)/2$. Also interpolate polynomials on consecutive three-by-three
   squares. Keep a high-agreement rule and repeat on the pairs it missed, up to
   eight times.
2. Try thresholds on each Entity number, their sum and their difference. Also
   test individual bits and residues of these and other expressions. For each
   split, independently minimize the estimated coding cost of the residuals on
   each side over the rule pool, including a byte per nonconstant term. Require
   an estimated saving above 80 bits. Grow greedily to depth six. Rare rules and
   splits useful only in combination can be missed.
3. Count residuals on the entire input, adjust each intercept to make zero the
   most frequent residual and prune bottom-up by estimated size. Encode both the
   resulting tree and its unsplit root. Keep the smaller archive. Decode each
   archive, including the control, and compare every byte with the input.

The [results](results.csv) report `chosen = model + residual`. The model
includes the original ten-byte header, four bytes per branch and two bytes per
formula plus a byte per nonconstant term. Each leaf adds a two-byte mask and
three bytes per active residual after the first for frequencies. A single rANS
stream stores differences modulo 16 in pair order, including an eight-byte final
state. Decoding is sequential. The CSV shows sizes before any fallback to packed
ranks. `baseline` is the unsplit root and `fixed_rule_bytes` is the control.

## Reproduction

Prepare the [panel](../../panel/) and [held-out files](../) first. Run from the
repository root with GCC 16.2.

```sh
d=ai/inference/experiments/functional/multiple/tree
g++ -std=c++20 -O3 -march=native "$d/tree.cpp" -o tmp/fc-multi/tree
tmp/fc-multi/tree tmp/fc-panel/*.bin tmp/word-ranks/ranks.bin tmp/semantic-ranks/ranks.bin tmp/fc-multi/blind/*.bin > tmp/fc-multi/tree.csv
diff "$d/results.csv" tmp/fc-multi/tree.csv
```
