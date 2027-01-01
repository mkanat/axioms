# Does any range of directional overlap suffice?

**142 of 143 occupied cells failed the 95% test.** In each of those 142, even
the failures on which both readers agreed reached the rejection count. Eleven
further cells contained no eligible question. The sole exception had three
questions. All involved inserting `the`.

Each entry gives **grammatical / tested** in a new two-neighbor frame. The
columns give the inclusive lower percentage of A's positions also occupied by B.
Stop before the next heading and include 100 in the last column. Rows count
distinct shared positions. A dash means the inventory was empty. Each source
word contributes at most once per cell. The replacement was chosen from the cell
before seeing its new use. These need not be the highest-scoring replacements.

For example, 20 under a percentage heading of 50 with a denominator of 100 means
20 grammatical constructions out of 100 tested where B covered at least half but
less than 60% of A's distinct positions. See the
[selection and power plan](grid.md) and [complete counts](grid-results.tsv).

## Immediate signed positions

| Shared  |      0 |     10 |     20 |     30 |     40 |     50 |     60 |     70 |     80 |     90 |     95 |
| :------ | -----: | -----: | -----: | -----: | -----: | -----: | -----: | -----: | -----: | -----: | -----: |
| 1–5     | 60/100 | 60/100 | 58/100 | 60/100 | 61/100 | 54/100 | 67/100 | 52/100 | 48/100 |      — | 52/100 |
| 6–10    | 58/100 | 65/100 | 71/100 | 69/100 | 64/100 | 64/100 | 53/100 | 55/100 | 36/100 | 38/100 | 30/100 |
| 11–25   | 52/100 | 63/100 | 65/100 | 63/100 | 44/100 | 47/100 | 39/100 | 40/100 | 25/100 | 21/100 | 29/100 |
| 26–50   | 48/100 | 54/100 | 55/100 | 57/100 | 39/100 | 34/100 | 27/100 | 20/100 | 14/100 |   2/27 |    1/5 |
| 51–100  |  29/97 | 31/100 | 35/100 | 31/100 | 30/100 | 17/100 | 16/100 | 14/100 |  11/86 |    0/1 |      — |
| 101–500 |  12/48 |  31/91 | 32/100 | 34/100 | 24/100 | 18/100 | 22/100 | 25/100 |    0/3 |      — |      — |
| 501+    |    1/6 |   6/18 |   9/26 |  12/33 |   7/36 |  12/41 |   6/21 |    7/9 |    3/3 |      — |      — |

## All signed positions in the same row

| Shared  |      0 |     10 |     20 |     30 |     40 |     50 |     60 |     70 |     80 |     90 |   95 |
| :------ | -----: | -----: | -----: | -----: | -----: | -----: | -----: | -----: | -----: | -----: | ---: |
| 1–5     | 57/100 | 60/100 | 48/100 | 54/100 |  46/86 |  41/73 |  12/29 |   5/14 |   7/16 |      — | 7/15 |
| 6–10    | 55/100 | 53/100 | 52/100 | 57/100 | 44/100 | 36/100 | 33/100 | 27/100 |  14/67 |   4/22 | 5/25 |
| 11–25   | 62/100 | 54/100 | 62/100 | 61/100 | 50/100 | 39/100 | 20/100 | 15/100 | 14/100 | 18/100 | 5/44 |
| 26–50   | 54/100 | 54/100 | 60/100 | 53/100 | 48/100 | 32/100 | 21/100 | 19/100 | 14/100 |  14/80 | 2/15 |
| 51–100  | 47/100 | 58/100 | 59/100 | 55/100 | 41/100 | 30/100 | 16/100 | 14/100 |  7/100 |   1/29 |    — |
| 101–500 | 45/100 | 52/100 | 47/100 | 35/100 | 44/100 | 20/100 | 24/100 | 11/100 |  3/100 |    1/8 |    — |
| 501+    | 41/100 | 51/100 | 53/100 | 34/100 | 22/100 | 18/100 | 19/100 | 10/100 |  4/100 |      — |    — |

## What these denominators mean

The 73,012 immediate and 122,380 all-distance opportunities are **source words
within cells** after choosing a representative and requiring a new frame. A
source word can be eligible in many cells. We tested 5,951 immediate and 6,323
all-distance proposals involving 6,378 source words, 3,244 replacements, 3,379
sentences and 52 documents. The 12,274 questions reduced to 12,130 distinct
displayed constructions. Combining the two tables into a single rate would give
disproportionate weight to small cells.

We took a census in 31 cells. In the others the first draw had at least 92%
power against 20% definite failures. We reserved a second look with at least 90%
power at 10% definite failures if the first draw did not reject. Both looks
together use a 5% family allowance over all 154 possible cells. No cell needed
an extension. The only cell that did not reject was already a census. In its
three questions the changes were `your → the`, `our → the`, and `any → the`. See
the [retest](books-results.md) of those three choices.

Two independent readers disagreed on 1,169 of 12,130 displays. A reviewer
settled each disagreement using the construction alone. One reader disclosed one
decision to the assigned reviewer. A separate blind reader decided that case
(`020123` in [the votes](grid-votes.tsv)). Calling it a failure instead would
move 20/100 to 19/100 in the 101–500, 50–60% all-distance cell. Both readers
already agreed on 70 failures there, against 15 needed.
