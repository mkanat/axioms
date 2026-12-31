# Which earlier positions should a writer keep?

**The strongest rule searched the last three positions.** Searching all subsets
of eight beat a consecutive suffix overall, but lost when a corroborated suffix
was available. Carrying the discovered alignment forward sometimes rescued the
next word and just as often lost a correct two-word continuation.

## What the writer sees

At every eighth token boundary with at least two tokens remaining in a Brown
sentence, show only the eight tokens on the left. Use casefolded Masses
including punctuation. Compare predictions to the next two actual tokens.
Training has 919,318 tokens from 396 documents. Test uses 52 different
documents. Other studies have used these splits. We fixed the [plan](plan.md)
and code before scoring test. All methods answer all questions, backing off to
the training mode if necessary.

The [paper](../../../symbols.md) suggests aligning by Mass and changing the
origin. For every visible Mass at distance d from the missing position, list
**training token occurrences** d places later in the same sentence. An
intersection lists exactly those targets aligned with every member of a
Collection, even when one Mass appears twice at different offsets. Every
nonempty subset of eight positions is eligible. The [search](search.cpp) extends
each subset by every farther position and prunes only empty intersections.
Requiring only that each pair occur somewhere would permit witnesses from
unrelated rows.

Our additional decision rule requires some answer in at least two training
documents under the Collection. Prefer including the nearest origin whenever
possible, then the next nearest and so on. For example, positions −1 and −4 beat
−1 and −5, and lose to −1 and −2. Within the chosen Collection maximize the
occurrence count among corroborated answers, then prefer the earliest
occurrence. This ranking uses no fitted parameters. The paper leaves the ranking
open.

## More possible answers, fewer right choices

None of the 11,203 test windows occurred in training with a follower. Wins
correct a corroborated suffix error. Losses spoil a suffix hit. Alphabetic hits
are out of 9,953. Only the first rule accepts a single witness for a suffix.

| Allowed Collections                            |  Hits | Alphabetic | Changes | Wins | Losses |
| ---------------------------------------------- | ----: | ---------: | ------: | ---: | -----: |
| Longest witnessed suffix                       | 1,406 |      1,233 |   4,092 |  160 |    353 |
| Last position                                  | 1,473 |      1,319 |   2,587 |  137 |    263 |
| Longest corroborated suffix                    | 1,599 |      1,427 |       0 |    0 |      0 |
| Any of last three                              | 1,694 |      1,437 |   1,539 |  158 |     63 |
| Any of eight                                   | 1,634 |      1,393 |   3,003 |  205 |    170 |
| Any of eight, most members first, then nearest | 1,299 |      1,057 |   6,413 |  351 |    651 |
| Any of eight, older five reversed              | 1,637 |      1,397 |   2,897 |  205 |    167 |

The true answer had two-document support somewhere in 6,120 cases using the last
position, 8,567 using any of the last three, and 9,262 using any of eight.
Checking singletons suffices for this count. Every joint witness already
satisfies each member. It is a measure of _opportunity_ before selection.

- **No corroborated suffix** (1,114). Eight positions improved on the global
  fallback from 22 to 113 hits, with 104 wins and 13 losses. Three achieved 127.
- **Corroborated suffix available** (10,089). Nearest-first search always
  includes that whole suffix because corroboration passes to subsets. Additional
  constraints can only shrink the eligible answer set. Eight positions fell from
  1,577 to 1,521 hits (101 wins, 157 losses). Three got 1,567.
- **Order control.** Against reversing the older five while holding the nearest
  three and the inventory fixed, intact order won 145 and lost 148 across 2,234
  changes. Against three positions, eight won 84 and lost 144. Eight improved 8
  documents, tied 14 and hurt 30 in this last comparison. Dev also favored three
  over eight (1,647 vs 1,600 of 11,028), but intact order beat reversal there
  by 47.

## Reusing the discovery

Append the nearest-first eight rule's proposal, even if wrong. All comparisons
below receive that same proposal. Carry means shift the selected offsets back
one place and add the proposal at −1. Use that Collection if it supports any
second answer in two documents. Otherwise use the longest corroborated suffix of
the nine visible tokens, with the usual global fallback.

| Second decision             | Second hits | Wins / losses vs suffix | Both hits | Both wins / losses |
| --------------------------- | ----------: | ----------------------: | --------: | -----------------: |
| Fresh suffix                |         639 |                   0 / 0 |       216 |              0 / 0 |
| Carry first suffix          |         639 |                   0 / 0 |       216 |              0 / 0 |
| Carry discovered Collection |         641 |                 18 / 16 |       216 |              8 / 8 |
| Search all nine afresh      |         620 |               104 / 123 |       209 |            18 / 25 |

Of 5,698 cases where discovery went beyond the suffix, 1,279 carried with
support and 502 changed the second choice. Just 188 of those 1,279 followed a
correct proposal. Among those 188, carrying and fresh suffix each got 38 right
with 79 disagreements. Two illustrations from test are the first win and loss
with the proposal, target and both second choices alphabetic.

- In cb17, `and _ _ _ _ if` suggested `they`. Following `if they` favored `are`
  (17 occurrences) over `were` (11). Keeping the earlier `and` gave two
  witnesses for `were`, the actual continuation.
- In cg29, `that _ would` suggested `be`. Following `would be` favored the
  correct `a` (31). Keeping `that` favored `no` (4).

Whenever carrying the discovery works, the nearest-first search over nine **must
recover that very Collection**. It will include the proposal at −1. If a better
mask containing it existed, dropping that position and shifting the rest forward
would have supplied a better first mask with the same proposal in two documents.
The same argument holds within suffixes. The [report](measure.py) checks both
identities. The only additional freedom of fresh search is to realign after
support fails.

This tests one reuse of an observed alignment. It adds no invented occurrences
to the evidence. Exact recovery leaves open whether another continuation is
sensible. Neither semantic equivalence nor sustained writing follows from this
comparison.

## Cost and records

The first search found 376,785 witnessed subsets among 2,856,765 possibilities,
206,470 with corroborated answers. The entire test executable including reversal
and second search took 35 seconds on one CPU and about 68 MiB peak RSS. Posting
storage scales at most linearly with training tokens times width. Even with
pruning, a repeated prefix can force all $2^w - 1$ subsets at width w. This
implementation uses nine fixed bits and integer occurrence indices for Brown.

[Results](results.tsv) gives counts by stratum, including document directions.
References are suffix for the first token and fresh suffix for the second,
except where a row names another comparison with `vs_`. [Counts](counts.tsv)
records opportunities and carry support.

## Reproduction

Prepare [Brown](../../corpus/README.md) and run from the repository root with
Python 3.12+ and a C++20 compiler. The test compares the index to direct
enumeration on small rows and checks that changing hidden words leaves the
decisions unchanged. Targets enter the index program only for coverage
diagnostics.

```sh
d=ai/training/allpairs/origins
p=tmp/symbols/allpairs/origins
mkdir -p "$p"
grep 'tmp/symbols/brown/' ai/training/corpus/prepared.sha256 | sha256sum --check
python3 -m unittest ai.training.allpairs.origins.test_search
g++ -std=c++20 -O3 -Wall -Wextra -pedantic "$d/search.cpp" -o "$p/search"
for split in dev test; do
  python3 "$d/measure.py" prepare "$split" > "$p/$split.in"
  "$p/search" < "$p/$split.in" > "$p/$split.out"
  python3 "$d/measure.py" summarize "$split" < "$p/$split.out" > "$p/$split.tsv" 2> "$p/$split-counts.tsv"
done
diff "$d/results.tsv" "$p/test.tsv"
diff "$d/counts.tsv" "$p/test-counts.tsv"
```
