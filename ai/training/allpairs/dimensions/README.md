# When does another origin distinguish a position?

At +3 from an observed Mass, adding the period and Start distinguished **32
times as many placements** in WikiText. Among 71,022,102 uses whose resulting
placement recurred in another article, just 686,053 (0.97%) belonged to a
placement with only one observed target Mass. Extra coordinates separate uses
even when they leave many choices of Mass.

## One row and many rows

Write the signed distances from labeled origin occurrences as `dᵢ = x − aᵢ`. The
invertible change of coordinates

```text
(d₁, d₂, …, dₖ) ↔ (d₁, d₁ − d₂, …, d₁ − dₖ)
               = (x − a₁, a₂ − a₁, …, aₖ − a₁)
```

separates target motion from changes in origin spacing. For fixed spacings,
varying the target traces one line. Across rows let the observed spacing vectors
have affine dimension r. Projecting away the first coordinate drops dimension by
at most one. Thus the distance tuples have affine dimension r or r+1, with r
exactly when the first distance is an affine function of spacings on these rows.
In particular, fixing +3 gives r. This compares rows, whereas
[opening a Collection](../recursive/README.md) examines its internal geometry.

A different question concerns **distinct placements**. An added coordinate
splits a group exactly when two uses agreeing on the old coordinates disagree on
the new one. A nonlinear function of the old coordinates can raise affine
dimension without splitting anything. For example, distances (1,2), (2,4), (3,9)
span a plane but their first coordinates already distinguish all three points.

In the [paper's](../../../symbols.md) four +3 examples, the period splits the
column in two. Start splits each pair again (one-based positions 8, 6, 6, 7 in
row order). The following `the` stays at +2 from the verb, adding no
distinction. End immediately after the period always gives the period distance
minus one. Start and period also differ by a constant within any fixed row
length. Negating a signed distance to reverse the comparison adds nothing.
Taking an absolute value can instead merge the two sides.

## Census at +3

Following the [plan](plan.md), read all 99,203,929 tokens in 28,472
[WikiText-103 training articles](../../corpus/README.md). Split each paragraph
at standalone periods and discard the unterminated tail. The 3,624,651 periods
include abbreviations. Keep case, punctuation and exact token Masses. Each of
83,259,694 targets has a token three positions earlier in the same run. Start
immediately precedes the first token. The terminating period is excluded as a
target.

Each line adds to the previous key. Shared counts target occurrences whose key
appears in another article. Same requires that article to witness the same
target Mass there. Sole counts shared occurrences whose key has only one target
Mass in the whole sample. This last check was added after the planned counts to
distinguish recurrence from uniqueness.

| Key         | Distinct keys |     Shared |       Same |    Sole |
| ----------- | ------------: | ---------: | ---------: | ------: |
| Origin Mass |       561,039 | 82,780,119 | 68,311,535 |  20,766 |
| Add period  |     4,287,004 | 80,723,949 | 49,097,166 | 145,011 |
| Add Start   |    18,219,126 | 71,022,102 | 27,999,401 | 686,053 |

## Which occurrence?

Take ±3 from the first literal `the` in runs containing at least two. Exclude
targets that are themselves `the`. Both sides can contribute. Compare all
2,554,580 uses with the subset of 688,935 uses in runs having exactly three
occurrences. The final step there reveals only the middle position, so the gain
cannot come from learning the count.

| Cumulative information |    Keys |      Same | Keys at exactly three | Same at exactly three |
| ---------------------- | ------: | --------: | --------------------: | --------------------: |
| Absolute distance 3    |       1 | 2,491,993 |                     1 |               657,909 |
| Add sign               |       2 | 2,470,271 |                     2 |               647,297 |
| Add period             |     424 | 2,080,790 |                   277 |               499,638 |
| Add Start              |  10,077 | 1,501,730 |                 6,162 |               344,947 |
| Add last `the`         | 101,019 |   963,569 |                53,025 |               204,481 |
| Add all `the` offsets  | 709,134 |   614,037 |               208,135 |               105,224 |

At exactly three, the first ten [points](counts.txt) give signed distances to
first, period, Start, last and middle. Prepend 1 to points 2–7. Their
determinant is −61,356, proving affine dimension five. For the first five +3
points, remove the constant first distance and prepend 1. The determinant is
−11,784, proving dimension four on that slice.

These keys describe joint observations of Mobility. Pooling distances for a Mass
separately across rows loses which ones co-occurred. Even a sole Mass may
reflect duplicated text or sparse observations. These counts cannot establish
what else is allowed there or whether two uses have the same Meaning.

## Reproduce

From the repository root with Python 3.12+, C++20 and prepared training files,
run the [tests](test_count.py) and [counter](count.cpp). In the output, width
counts key components, links count distinct key and target Mass pairs, and
`unique_keys` counts keys contributing to Sole (`unique_uses`).

```sh
p=ai/training/allpairs/dimensions
q=tmp/symbols/allpairs/dimensions
mkdir -p "$q"
python3 -m unittest ai.training.allpairs.dimensions.test_count
g++ -O3 -std=c++20 "$p/count.cpp" -o "$q/count"
"$q/count" tmp/symbols/wiki/train.txt tmp/symbols/wiki/train.ids > "$q/result.txt"
diff -u "$p/counts.txt" "$q/result.txt"
```
