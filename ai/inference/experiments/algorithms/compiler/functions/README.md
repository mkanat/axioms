# Generating the rank list for a completed word Universe

**A function with 37,588 bytes of data regenerated all 18,718,021 integers.**
The packed list takes 9,359,021 bytes. We chose a rule for inventing the missing
answers and then used that same family of functions to compress the result. The
compression ratio of 249 to one measures this particular choice. The word data
alone leave most answers open.

A [second completion using word vectors](semantic/) tests how the same graph
method performs on more realistic data. It needs 16.26 million corrections
there. The vector method preserved the original decisions and agreed more often
with external judgments.

The
[original file](https://github.com/mkanat/space-ai/blob/f2d6e7a/space/words.csv)
has 6,119 words and 34,691 individual decisions. We kept every one and created a
separate synthetic record. It forces all 114,498,134,457 questions about three
distinct words, counting reversed alternatives once.

## Completing the record

1. Merge distances that the original decisions tie. Direct preferences from
   shorter to longer. Give groups with no predecessor rank 1. Give each
   remaining group one more than the largest rank of its predecessors. This
   assigns ranks 1 through 9 to the 30,206 observed pairs.
2. Draw an undirected link between each pair of words with rank 1. There are
   11,623 links. The longest finite shortest path has 15 links.
3. For each of the 18,687,815 unseen pairs, assign the length of its shortest
   path in this graph, or 16 if there is no path. Keep the ranks from step 1 for
   every observed pair, even if its path length differs.
4. For each subject, sort all 6,118 alternatives by rank. Record a decision
   between each two consecutive alternatives. Use a tie for matching ranks and a
   preference for the earlier alternative otherwise.

The [generator](generate.py) writes 37,429,923 adjacent decisions. Some repeat
original information. This is a sufficient set without any attempt to minimize
the count. Transitivity gives every other comparison in the same row. Of all
individual questions, 37,527,998,216 have a tie in this completion. The rule for
disconnected words alone puts 5,522,545 pairs at rank 16.

The ranks are symmetric. A Euclidean drawing exists by taking the Gram matrix
with off-diagonal entries equal to the negatives of the ranks and a common
diagonal greater than every row sum of absolute off-diagonal entries. It is
positive definite, and its squared distances increase with rank. A graph path
length here is an invented rank. Using it as a measured distance to answer
Collection questions would be unjustified.

## Reconstructing the list

The [fitter](fit.py) reads only the packed ranks. It keeps the pairs with rank 1
as graph edges. Then it predicts every rank by counting links and records the
16,578 exceptions. The remaining 2,005 observed pairs that are neither links nor
exceptions already have the predicted rank.

For a subject A, the [function](model.py) computes one breadth-first search,
puts 16 in unreachable positions and applies the corrections for A. It caches
the last 16 subject rows. For example, cat has rank 1 with kitten, 2 with lion,
3 with dog and 6 with both man and woman.

| Stored representation                                  |      Bytes |
| ------------------------------------------------------ | ---------: |
| Adjacent decisions, two bytes per alternative          | 74,872,084 |
| Rank table, two pairs per byte plus header and padding |  9,359,021 |
| Same table compressed with XZ                          |  2,311,844 |
| Graph and corrections, before XZ                       |    112,878 |
| Graph and corrections, after XZ                        |     37,588 |

These sizes exclude the program, the separate 53,158 bytes of word labels and
working memory. The packed table supports direct random access. The function
needs a graph traversal on a cache miss. Both require the same word-to-ID
mapping for named queries.

On all 30,206 observed pairs our ranks also matched the Space AI validator after
shifting its zero-based ranks up by one.

The [checker](check.py) reads the saved table and the adjacent decisions. It
checks all original judgments, every subject's permutation and every adjacent
comparison. We also regenerated the table from the graph using a separate bit
packer and compared the files byte for byte.

## Testing what the function learned

We kept the observed ranks fixed and shuffled the invented ones. This preserves
all the original decisions, the number of occurrences of each rank and the graph
of rank-one links. In three shuffles the same function needed 15,158,670,
15,160,156 and 15,161,248 additional corrections. About 81% of the invented
entries changed relative to the graph prediction. There is no reason to expect
the original compression ratio on an arbitrary completion.

We also [withheld real decisions](holdout.py). We split subjects into five
groups. For each group, we removed every row with one of those subjects, rebuilt
the graph and compared its answers to the removed decisions. A held-out word
could still occur as an alternative in the training data.

| Recorded answer | Predicted first | Predicted tie | Predicted second |
| --------------- | --------------: | ------------: | ---------------: |
| First           |          23,799 |         4,972 |            1,984 |
| Tie             |           1,123 |           823 |            1,099 |
| Second          |              93 |           158 |              640 |

The function matched 25,262 of 34,691 answers (72.82%). The CSV puts the
preferred word first in 88.65% of its rows. To remove this position bias, count
each question in both orientations. This leaves the function's accuracy
unchanged and gives a rule that always picks the first alternative 45.61%. These
are predictions on this file. Only the decisions actually supplied and their
implications are known.

## A single Diophantine equation

[Single-fold Diophantine representations](https://github.com/openai/math/tree/main/preprints/Single-fold-Diophantine-representations-September-24-2026)
studies representations with a unique tuple of auxiliary values for each valid
input and output. [Bayer and David](https://arxiv.org/abs/2505.16963) study
bounds on the number of variables and degree in universal constructions. We can
write a direct equation for this particular finite graph. All variables below
are nonnegative integers.

Let $s$ be the subject ID, $K=16$, and $E$ the stored edges. At each word $v$
let $e_v$ select the subject, $d_v$ be its graph rank before corrections and
$y_v$ the final rank. Let $C_v$ contain the stored corrections $(u,r)$ that give
pair $uv$ rank $r$. Define

$$
T_v=\sum_{u:\{u,v\}\in E}(d_v-d_u)(d_v-d_u+1),
\qquad
R_v=d_v+\sum_{(u,r)\in C_v}e_u(r-d_v).
$$

Use slack variables $q_v,h_v$ for each word and $c_{uv}$ for each edge. The
single equation for a whole row is

$$
\begin{aligned}
0={}&\left(\sum_v e_v-1\right)^2
+\left(\sum_v v e_v-s\right)^2\\
&+\sum_v\left[(e_v d_v)^2+(d_v+q_v-K)^2+(y_v-R_v)^2\right]\\
&+\sum_{\{u,v\}\in E}\left[(d_u-d_v)^2+c_{uv}-1\right]^2\\
&+\sum_v\left[2d_v+2Ke_v+KT_v-2K-2h_v\right]^2 .
\end{aligned}
$$

The first line selects exactly the subject. The second puts it at zero, bounds
the graph ranks by $K$ and applies the corrections. The third makes neighboring
ranks differ by at most one. Thus $T_v$ counts twice the number of neighbors one
step closer. The final line requires each non-subject below $K$ to have such a
neighbor.

Following the decreasing steps reaches the subject in exactly $d_v$ steps when
$d_v<K$. Conversely, a path from the subject cannot increase the rank by more
than one per step. Together these facts force the shortest path length capped at
$K$. All corrections and slack variables are then unique. We checked the zero
value for every subject using all the output ranks read from disk. Increasing
one output by one with the same witness gave one.

For a single list index $i$ and its value $z$, add the squares of these
residuals to the same equation. Introduce a second selector $f$ and ID $b$ for
the alternative, and a slack variable $j$.

$$
\begin{aligned}
&\sum_v f_v-1,\quad \sum_v v f_v-b,\quad b-s-1-j,\\
&2i-s(2n-s-1)-2j,\quad z-\sum_v f_v y_v .
\end{aligned}
$$

Here $n=6119$. The selectors enforce $s<b$, and the index counts all preceding
rows plus the offset within row $s$. The resulting polynomial has degree four.
The checker verified this extension at every list index. Its coefficients still
encode the links and exceptions. The practical way to generate the integers is
the graph algorithm. The equation specifies their values and gives a check on
them.

## Files and reproduction

Run from the axioms root with Python 3.13 and NumPy 2.5.5. The generator checks
the digest of the original CSV. The experiment targets this file size and
four-bit rank range.

```sh
out=tmp/word-ranks
d=ai/inference/experiments/algorithms/compiler/functions
pkg=ai.inference.experiments.algorithms.compiler.functions
words="$HOME/projects/space-ai/space/words.csv"
.venv/bin/python -m "$pkg.generate" "$words" "$out"
.venv/bin/python -m "$pkg.fit" "$out"
.venv/bin/python -m "$pkg.check" "$words" "$out"
.venv/bin/python -m "$pkg.holdout" "$words"
python3 "$d/model.py" "$out" "$out/rebuilt.bin"
cmp "$out/ranks.bin" "$out/rebuilt.bin"
python3 "$d/model.py" "$out" cat dog lion
```

The last three commands need only standard Python, the function data and the
original packed list for `cmp`. Named queries also use `words.txt`.

- `words.txt` lists labels by zero-based ID in first appearance order. As in
  Space AI, the first sense uses the bare spelling.
- `orders.bin` stores one row of $n-1$ little-endian unsigned 16-bit entries per
  subject. The lower 15 bits give the alternative ID. A set high bit means a tie
  with the previous entry. Otherwise the previous entry wins. The first entry
  has no predecessor.
- `ranks.bin` starts with ASCII `SR01`, the word count as a little-endian 32-bit
  integer, the disconnected rank and the bit width as one byte each. Pairs occur
  in lexicographic order with the smaller ID first. Each nibble stores the rank
  minus one, low nibble first. The last high nibble is zero padding. The file's
  SHA-256 digest is
  `5717cf785cd2ff93a9b95c814a55c56620cff6e259d9901849a13d84e44aa0cf`.
- `function.xz` contains a header as above with magic `SG01`. Each rank from 1
  through 16 has a count followed by gaps between increasing keys $an+b$ for
  $a<b$, starting with previous key zero. Counts and gaps use unsigned
  little-endian 32-bit integers. Rank 1 stores edges. Higher ranks store
  corrections.
