# Opening a distance into a matrix

Take four occurrences at 0, 4, 8, 12. Compare the first pair with the last pair
as Collections in [Similarity from Symbols](../../../symbols.md). Their
midpoints are 2 and 10, so the signed distance is −8. Now move the first two to
1 and 3. The distance is still −8. Open that cell.

| Target minus origin |  8 |  12 |
| ------------------- | -: | --: |
| 0                   | −8 | −12 |
| 4                   | −4 |  −8 |

| Target minus origin |  8 |  12 |
| ------------------- | -: | --: |
| 1                   | −7 | −11 |
| 3                   | −5 |  −9 |

The child matrix distinguishes the two uses. In a balanced tree of any
power-of-two width at least four, the same move can keep every level above the
leaves identical. For a different question, whether the intervening words
changed at fixed positions, **no depth on just these anchors suffices**. One
must return to the witness or include the other words.

## Two operations

- `Cell(t, o)[(i, j)]` opens the distance into the distance between child `i` of
  the target and child `j` of the origin. Both belong to the same sentence. A
  single word stays fixed on its axis. Two words terminate descent. This indexes
  one observation.
- `pool.join(a, b)` makes a new ordered relationship available as an origin, for
  example `Cell(c, pool.join(a, b))`. This extension allows strictly ordered
  disjoint parts of one sentence, including gaps. Both parts may already be
  relationships. The node retains both children and their relative placement.
  Its midpoint is just one coordinate. A distance alone would lose the
  participants. Each join adds leaves, so in a sentence of length n a branch has
  at most n−1 joins.

[Implementation](matrix.py) uses exact fractions. At each split let u and v be
the children's offsets from their respective parents. Then

```text
D(child_i, child_j) = D(parent_t, parent_o) + u_i - v_j
```

Each child matrix averages to its parent's distance, since each axis has mean
offset zero. Swapping axes negates and transposes it. On any rectangular
frontier keep only its first column and first row. Every entry is
`D[i,0] + D[0,j] - D[0,0]`. At the leaves, setting the first target to zero
yields all targets at `D[i,0] - D[0,0]` and all origins at `-D[0,j]`. Thus for
fixed ordered halves and grouping, the finest geometry is exactly equivalent to
consecutive gaps. Geometry alone discards Mass, sentence identity and absolute
translation.

The pool shares a node for each Mass or triple of left node, right node and
difference of starts. Keep the sentence ID and start with each use. Recursively
adding the shifts recovers each selected position and Mass, including repeats.
Keep the source row for skipped material. A path of depth h opens h cells
without storing siblings' submatrices. All m by n leaf distances would take mn
entries, versus m+n−1 for their frontier. Exact midpoints can require h
fractional bits. The [tests](test_matrix.py) descend 2,048 levels in an
unbalanced tree.

Grouping is a choice. The midpoints of `((0,1),2)` and `(0,(1,2))` are 1.25 and
0.75. Enumerating all ordered binary groupings of eight equally spaced words
gives 429 roots and 275 different midpoints on **one** witness. Count the row
and selected positions once when pooling across groupings. Sharing repeated
subtrees alone still permits exponentially many different roots. To explore
alternatives without naming all trees, an interval can instead store every split
for later expansion. That takes cubic split records on one fixed sequence, and a
split alone need not fix its midpoint.

## How often did depth matter?

Following the [plan](plan.md), take every window of consecutive occurrences of
the 16 most frequent Masses in Brown train, keeping original positions. Compare
balanced halves. Each entry below is **unordered pairs in different sentences
still matching / windows with any such partner**. Read across a row to open
successively finer matrices on the very same windows. The first column of counts
uses no distances. “Same” requires matching anchor Masses in order throughout.
“Any” ignores them throughout.

| Width | Masses |             No distances |                     1×1 |                   2×2 |             4×4 |     8×8 |
| ----- | ------ | -----------------------: | ----------------------: | --------------------: | --------------: | ------: |
| 4     | Any    | 17,226,904,494 / 185,622 | 1,317,088,039 / 185,617 | 166,285,206 / 185,202 |                 |         |
| 4     | Same   |      7,144,459 / 177,654 |       947,298 / 127,974 |      556,748 / 79,715 |                 |         |
| 8     | Any    |   3,210,940,529 / 80,141 |     86,487,054 / 80,130 |    1,882,340 / 77,122 | 94,870 / 41,017 |         |
| 8     | Same   |            9,134 / 3,260 |               699 / 587 |             504 / 367 |       498 / 356 |         |
| 16    | Any    |      74,374,340 / 12,201 |        654,336 / 12,163 |         1,946 / 2,942 |         72 / 45 | 67 / 35 |
| 16    | Same   |                 130 / 74 |                 65 / 39 |               63 / 36 |         63 / 36 | 62 / 34 |

At width 16 with matching Masses, one level separated **zero** pairs, yet the
following level separated one. A pass without a change in these counts would
have stopped early. No level merges previously distinguished pairs. All final
counts agree with flat gaps. At widths 4, 8 and 16 the two trees per window
would use 1,113,732, 1,121,974 and 366,030 node visits. Pools used 2,726, 93,266
and 50,890 distinct nodes respectively, excluding placement and index costs.

Deeper comparisons can rule out a shared arrangement, while leaving very few
repetitions for learning Mobility. Windows overlap, and repeated text can occur
in different sentences. These are descriptive counts on familiar training data.
No grammatical grouping, sense distinction, substitution or improvement in
writing has been established.

Run from the repository root with Python 3.12 or later. Only the second command
needs [prepared Brown](../../corpus/README.md).

```sh
python3 -m unittest ai.training.allpairs.recursive.test_matrix
python3 -m ai.training.allpairs.recursive.run
```
