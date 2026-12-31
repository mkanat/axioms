# Reproducing the checks on word endings

The [results](edges.md) begin with a post hoc analysis of the original test set.
The [first plan](edge_plan.md) describes decisions made **before** scoring two
new Tatoeba panels. We added equal-volume rankings, PG-19, reversal, removing
frequent pieces and [next-word prediction](edge_next.md) after that comparison.
The right-piece rule was chosen from these explorations. We
[wrote down its WikiText comparison](right_plan.md) after inspecting Tatoeba and
PG-19. Earlier experiments had already used all three sources.

## What each count sees

Each source has its own first alignment, recounts, proposed units and rules.
[Stream](../wordspaces/stream.md) retains just ASCII letters, preserving case on
disk but folding it during learning. It receives one unspaced string per input
row. We use its default settings throughout. The scores refer to **projected
tokens**. Punctuation within a token disappears and tokens that lose all letters
vanish. Some rows therefore contain no letters.

| Training |      Rows | First alignment letters | Letters per recount | Inferred units in all rows |
| -------- | --------: | ----------------------: | ------------------: | -------------------------: |
| Tatoeba  | 1,054,972 |              33,420,691 |           8,000,005 |                  8,215,475 |
| PG-19    | 1,686,833 |             399,999,603 |           8,000,029 |                 93,740,069 |
| WikiText |   860,942 |             399,999,848 |           8,000,137 |                 83,879,193 |

- [Tatoeba](../corpus/tatoeba.md) starts from the original training rows.
  [edges.py](edges.py) omits 322,491 rows from the earlier internal evaluations,
  then holds out two new panels by linked component. These rows appeared in
  earlier training inventories. Rebuild the letter counts from scratch without
  them. Panel A uses the files named `dev`, B uses `test`.
- [PG-19](../corpus/README.md) contributes complete training paragraphs in file
  order up to the 400-million-letter limit. These span 1,326 books, potentially
  ending partway through the last. [edge_books.py](edge_books.py) applies the
  [overlap exclusions](../corpus/overlap.md) based on the full training
  collection before scoring. The remaining 32 development and 59 test books have
  27,742 and 82,955 rows. Short passages can still recur.
- [WikiText](../corpus/README.md) retains the same 1,826 development and 2,074
  test paragraphs as [Wordspaces](../wordspaces/README.md). The first alignment
  takes 854,797 complete training rows. [edge_wiki.py](edge_wiki.py) learns the
  edge decisions from all 860,942 divided training rows, using all 402,917,664
  letters.

Count complete units and each proper prefix and suffix in the divided training
rows. Count **occurrences**, including repeated spellings in the same row. For a
candidate `AB`, write `F(X)` for the number of complete `X` units. Write `S(X)`
and `E(X)` for appearances of `X` at the start and end of longer units, omitting
every copy of this `AB`. Even for the opposite orientation, omit the current
unit if it matches. For example `aba` itself contributes nothing to either edge
count of `a` when considering `a ba`.

Use the existing [candidate choices](cuts.py). Both pieces must have a whole
count of at least `3 F(AB)`. A single letter must also occur as a complete row
of inferred units. The frequency rule prefers the highest `min(F(A), F(B))`,
breaking ties at the rightmost division. Adjacency has the same preference after
requiring the pair in order three times. Exchanges rank positions by support
from wider changes. See the [earlier methods](methods.md) for the details. The
latter two comparisons use only the Tatoeba panels.

| Report                             | Code             | Ranking, smaller first             |
| ---------------------------------- | ---------------- | ---------------------------------- |
| Both edges                         | `same`           | `(S(A) + E(B)) / (F(A) + F(B))`    |
| Opposite                           | `opposite`       | `(E(A) + S(B)) / (F(A) + F(B))`    |
| Pooled                             | `pooled`         | Average of both edges and Opposite |
| Left                               | `left`           | `S(A) / F(A)`                      |
| Right                              | `right`          | `E(B) / F(B)`                      |
| Right piece at beginnings          | `right.start`    | `S(B) / F(B)`                      |
| Whole sum                          | `frequent`       | `−(F(A) + F(B))`                   |
| Whole counts relative to undivided | `relative`       | `F(AB) / (F(A) + F(B))`            |
| Right whole count                  | `right.frequent` | `−F(B)`                            |
| Right relative count               | `right.relative` | `F(AB) / F(B)`                     |

The first three methods initially take every proposal at or below three. The
whole sum control keeps the same number of distinct divisions as the combined
rule, breaking ties by spelling. The later
[equal-volume comparison](edge_ranks.py) instead counts occurrences on each
evaluation panel. For each possible new gap, compute the gain in exact reference
intervals and whether the gap is correct. A change can lose one exact word or
gain up to two. Since each old unit has at most one proposed cut, the effects
add exactly. For a target of `K` changes the whole-word F1 denominator increases
by `K`. At the last rank, take the fraction of all tied occurrences required to
reach `K` and the same fraction of their net effects. This gives the exact
expectation under a uniform draw without replacement.

The [reversal](edge_reverse.py) reverses the characters in each projected
training and evaluation row, including the reference spaces. Spaces are still
hidden from the aligner. Relearn the unspaced divisions from scratch in this
orientation. Keep the same scan order, thresholds and tie preferences. Since the
resulting units can differ, the number of changes matched within an orientation
can also vary.

The [usable rule](edge_right.py) sets the volume on training alone. Choose the
whole group of tied divisions closest to the target number of changes. Take the
smaller number if equally close.

| Training | Divisions from both edges | Divisions added by Right | Largest retained ratio |
| -------- | ------------------------: | -----------------------: | ---------------------: |
| Tatoeba  |                   149,302 |                  149,304 |         13,493 / 3,545 |
| PG-19    |                 1,593,767 |                1,593,886 |            931 / 5,794 |
| WikiText |                 1,703,402 |                1,703,198 |            457 / 1,188 |

For the removal checks, count the accepted training divisions by their right
piece, breaking ties alphabetically. Disable the first one or ten right pieces
without replacing them. [edge_scores.py](edge_scores.py) reports pooled counts
over every row. Exact rows include empty projections. There is one such row on
Tatoeba A, none on B, 198 and 476 in PG-19 development and test respectively,
and none in either WikiText evaluation. The extra F1 column leaves any original
unit ending in `ing` uncut. Document comparisons give each document one vote
according to the sign of the change in its own F1.

## Exact rows and new gaps on the two Tatoeba panels

Panel A has 129,068 rows and B has 129,099. The gap columns show correct gaps
over all added gaps. The exact counts give rows with every division correct. The
two F1 columns undo every division in a unit ending in `ing` before measuring
whole-word F1. Every reference word still counts. The number of proposed units
changes.

| Rule                  |          A gaps | A exact | A F1 skipping `ing` |          B gaps | B exact | B F1 skipping `ing` |
| --------------------- | --------------: | ------: | ------------------: | --------------: | ------: | ------------------: |
| Initial               |               — |  39,649 |             76.5095 |               — |  39,732 |             76.5210 |
| Frequency, all        | 15,926 / 40,722 |  39,749 |             76.7931 | 15,750 / 40,719 |  39,559 |             76.7633 |
| Frequency, both edges | 11,941 / 17,234 |  43,032 |             77.8406 | 11,869 / 16,966 |  43,178 |             77.8679 |
| Frequency, skip `ing` | 15,891 / 35,757 |  41,207 |             76.7931 | 15,716 / 35,729 |  40,967 |             76.7633 |
| Frequency, opposite   | 14,521 / 33,960 |  40,159 |             77.0774 | 14,294 / 33,903 |  39,902 |             77.0410 |
| Frequency, pooled     | 14,012 / 23,953 |  42,546 |             77.8264 | 13,861 / 23,719 |  42,362 |             77.8286 |
| Frequency, whole sum  | 15,554 / 37,081 |  40,161 |             77.0192 | 15,414 / 37,031 |  39,975 |             77.0025 |
| Adjacency, all        | 12,385 / 21,540 |  42,273 |             77.6202 | 12,214 / 21,429 |  42,126 |             77.6131 |
| Adjacency, both edges | 10,018 / 13,227 |  42,883 |             77.7966 |  9,911 / 13,078 |  42,971 |             77.7995 |
| Adjacency, skip `ing` | 12,382 / 19,583 |  42,803 |             77.6202 | 12,213 / 19,429 |  42,690 |             77.6131 |
| Adjacency, opposite   | 11,761 / 19,591 |  42,266 |             77.6485 | 11,550 / 19,472 |  42,080 |             77.6304 |
| Adjacency, pooled     | 11,775 / 17,042 |  43,043 |             77.9174 | 11,599 / 16,852 |  42,891 |             77.9055 |
| Adjacency, whole sum  | 11,295 / 18,353 |  42,261 |             77.6652 | 11,135 / 18,161 |  42,180 |             77.6591 |
| Exchange, all         | 10,224 / 15,462 |  42,303 |             77.6594 | 10,079 / 15,442 |  42,160 |             77.6387 |
| Exchange, both edges  |   8,155 / 9,516 |  42,781 |             77.7013 |   8,109 / 9,424 |  42,832 |             77.7106 |
| Exchange, skip `ing`  | 10,224 / 13,840 |  42,836 |             77.6594 | 10,078 / 13,758 |  42,693 |             77.6387 |
| Exchange, opposite    |  9,788 / 14,825 |  42,149 |             77.6016 |  9,607 / 14,740 |  42,001 |             77.5779 |
| Exchange, pooled      |  9,767 / 12,863 |  42,902 |             77.8141 |  9,604 / 12,693 |  42,796 |             77.8049 |
| Exchange, whole sum   |  8,422 / 12,992 |  41,648 |             77.4444 |  8,306 / 12,945 |  41,566 |             77.4368 |

## Commands

Run from the repository root with Python 3.12 or later and a C++20 compiler
named `g++`. Prepare [the three corpora](../corpus/README.md) first. Exact
Tatoeba replication needs the saved December 26, 2026 export. Allow roughly 7
GiB beyond the source files for the new working directories and 4 GiB of RAM
when running one command at a time. All large files stay under
`tmp/symbols/unspaced_rewrite/`.

For the original error check, reuse the original [methods](methods.md) through
`cuts save`. This part is independent of the subsequent refits. The `tune`
command shows the initial development comparison at multipliers one and three.
In this output `both` requires both pieces to pass independently, while `sum` is
the combined rule. The early `rev` control checked both opposite edges
independently including the current unit. The later Opposite rule excludes that
unit and uses sums.

```sh
m=ai.training.unspaced_rewrite
python3 -m unittest "$m.test_edges"
python3 -m "$m.edge_scores" tune
python3 -m "$m.edge_scores" dev --initial
python3 -m "$m.edge_scores" test --initial
```

For the new Tatoeba panels and PG-19, use the following commands. The `--trace`
flag prints the counts for the worked examples. No step reads a trained
inventory from another source.

```sh
m=ai.training.unspaced_rewrite
python3 -m "$m.edges" prepare
python3 -m "$m.edges" freeze
python3 -m "$m.edge_scores" dev
python3 -m "$m.edge_scores" test
python3 -m "$m.edge_ranks" --trace doyou working being
for step in prepare freeze dev test; do
  python3 -m "$m.edge_books" "$step"
done
python3 -m "$m.edge_ranks" --books
for step in freeze dev test; do
  python3 -m "$m.edge_right" "$step"
  python3 -m "$m.edge_right" "$step" --books
done
for step in prepare score; do
  python3 -m "$m.edge_reverse" "$step"
  python3 -m "$m.edge_reverse" "$step" --books
done
```

Run the fixed WikiText check independently. Keep the stream cache beside the
projected files.

```sh
d=tmp/symbols/unspaced_rewrite/edge_wiki
python3 -m ai.training.wordspaces.stream wiki --output "$d/projected" --work "$d/cache"
for step in freeze dev test; do
  python3 -m ai.training.unspaced_rewrite.edge_wiki "$step"
done
```

For [continuation](edge_next.md), run after the Tatoeba and PG-19 refits and the
`edge_right freeze` commands. The five training scans took about 26 minutes on
one core for PG-19. Each uses the same
[wordspaces contact counts](../wordspaces/run.py) and writes the entire set of
tied candidates before scoring. The final checksum command checks outputs of all
the new experiments.

[edge_next.py](edge_next.py) hashes `wordspaces:` followed by the zero-based row
number within the panel, using the original
[question generator](../wordspaces/run.py). Its first three controls are the
most common unit, the most common unit immediately preceding the last prompt
unit and the most common unit after the final four letters at an inferred
boundary. Each of the latter two falls back to the most common unit. The extra
column for new openings excludes any unspaced prompt found at the start of a
training row. The group comparison sums fractional credit within a book or
Tatoeba component. Differences within `1e-10` count as ties.

[edge_explain.py](edge_explain.py) compares the saved last-two decisions without
another training scan. For the examples it takes the first correct final
division with an improvement and the first with a loss, requiring a single
candidate either way. [edge_span.py](edge_span.py) reads the old final two
units, applies the same training divisions and looks up the resulting three or
four units where applicable. Only the queries and training rows enter the new
counts. It stores the witness counts and tied choices before scoring against the
reference. The optional trace gives the two examples in the report by one-based
test prompt number.

```sh
m=ai.training.unspaced_rewrite
for step in prepare initial all same right given score; do
  python3 -m "$m.edge_next" "$step"
  python3 -m "$m.edge_next" "$step" --books
done
python3 -m "$m.edge_explain"
python3 -m "$m.edge_explain" --books
python3 -m "$m.edge_span" write
python3 -m "$m.edge_span" write --books
python3 -m "$m.edge_span" score
python3 -m "$m.edge_span" score --books --trace 1416 2902
sha256sum --check ai/training/unspaced_rewrite/edge_results.sha256
```
