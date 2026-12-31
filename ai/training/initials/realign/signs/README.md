# Does keeping case improve the omission sign?

**The extra distinction had no consistent advantage.** In the main comparison it
cost 24 exact starts. Excluding just the names beginning with `Order` reversed
that result. None of the five sign choices changed the number of exact written
expansions.

This [exploratory comparison](plan.md) followed the
[original results](../README.md). There, 38 losses on titles involved `Order`.
The omission sign grouped it with `of`. We expected a benefit from preserving
both observations in [Similarity from Symbols](../../../../symbols.md), the
initial letter's case as a property of Mass and the pattern of interior
omissions as evidence about Mobility.

## Compare the same articles, words and positions

Use the original four groups of training articles. For queries in group 0, use
witnesses in 1 and learn positions in 2 and 3. For 1, use witnesses in 0 with
the same source. Exchange the halves for the other two groups. This gives
distinct page IDs for all three roles within each comparison. Pages and
spellings recur across the comparisons. These articles were used in the earlier
experiments.

The [five tables](compare.py) have identical underlying assignments. **Case**
retains uppercase and lowercase only. **Merged** replaces both with the same
sign on words often omitted inside a name. **Separate** gives these words
distinct signs according to case. **Lower** and **upper** replace only the
indicated case with an omission sign. Keep the earlier paragraph padding and
punctuation signs throughout.

The [reader](score.py) handled all 317,629 queries with competing starts.
Reverse requires a unique width marked by `S ( L )` on another page. Start uses
`L ( S )` at the beginning of a paragraph instead. Exact case is required for
both. Conflicting widths excluded 2,827 Reverse and 3,444 Start queries. Only a
subset of queries have a witness at all.

| Check                                             |  Cases | Merged | Separate |   Case |  Lower |  Upper |
| ------------------------------------------------- | -----: | -----: | -------: | -----: | -----: | -----: |
| Reverse                                           | 62,265 | 61,933 |   61,909 | 61,921 | 61,948 | 61,904 |
| Reverse, first per folded name and short spelling |  5,468 |  5,439 |    5,444 |  5,443 |  5,444 |  5,444 |
| Reverse, name begins with `Order`                 |    316 |    220 |      182 |    235 |    235 |    192 |
| Reverse, all other names                          | 61,949 | 61,713 |   61,727 | 61,686 | 61,713 | 61,712 |
| Reverse, opposite spelling group                  | 62,265 | 61,841 |   61,872 | 61,924 | 61,934 | 61,864 |
| Start                                             | 89,388 | 88,119 |   88,137 | 88,125 | 88,180 | 88,059 |
| Start, first per folded name and short spelling   | 10,406 | 10,124 |   10,142 | 10,135 | 10,139 | 10,137 |

Separate gained 32 and lost 56 against merged on Reverse. It scored lower in all
four query groups. Counting the first case per pair gave eight gains and three
losses. Restricting the source to the opposite half of the split by
abbreviation, including recomputation of the marks, gave 76 gains and 45 losses.
This excludes the target as a training label and reduces support. On Start the
full sources gave 105 gains and 87 losses, with one other change where both
missed. The direct rule avoiding lowercase marked words alone got 61,922 Reverse
and 88,171 Start. See [all results](read.txt).

## One repeated name

Every changed Reverse choice in the `Order` group involved OBE. The
[trace](explain.txt) shows 49 losses and 11 gains relative to merged. In 21 of
the 49 losses the new reading starts with `officer`. In 20 others it starts with
`of the Order`.

For [article 4388680](https://en.wikipedia.org/?curid=4388680), paragraph
1854894, the relevant passage in the
[English Wikipedia corpus](../../../corpus/articles/README.md) reads

```text
officer of the Order of the British Empire ( OBE )
```

| Source of O | Merged witnesses | Separate witnesses |
| ----------- | ---------------: | -----------------: |
| Second `of` |                1 |                  0 |
| `Order`     |               17 |                  0 |
| First `of`  |                1 |                  0 |
| `officer`   |                2 |                  2 |

Both tables found a permitted assignment at all eight signs and stopped there.
Keeping a distinct sign for the marked uppercase word narrowed the evidence to
two observations. Both support the longer span. Another article's Reverse mark
begins at `Order`. Although the scorer counts a loss, the longer span also has a
plausible reading in this passage. Names for an order and a rank within it can
have different boundaries. The check measures exact agreement with a reference
in another article.

## Did any of these choices help write?

We [repeated the reversal](../transfer/README.md) with the corresponding article
quarter supplying each cross assignment. All five methods proposed 28,101
extensions among 740,828 openings, recovered 2,401 complete names and scored
112,125 exact Prefer pairs. Against merged, separate changed seven complete
names and seven pair continuations. Case changed 35. Every change was between
two misses. See the [writing counts](write.txt).

To reproduce after the two-way transfer study, run
`bash ai/training/initials/realign/signs/replay.sh`. This checks the saved
[decisions](choices.sha256), all scores and the example counts. The sign
comparison is a sensitivity check on familiar articles and labels.
