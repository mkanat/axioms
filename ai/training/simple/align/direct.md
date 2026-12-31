# Unpaired introductions

Use the
[preparation described with the paired files](../../corpus/simple/plan.md). The
published comparisons address [these questions](plan.md). Here is the exact
search and what is available at each step.

## Reproduction

From the repository root, for each of `train`, `calibrate`, `dev`, `reserve` and
`test` separately, substitute the desired split for `train`.

```bash
python3 -m ai.training.simple.align.prepare train
python3 -m ai.training.simple.align.ledger train
python3 -m ai.training.simple.align.score train
```

The offline checks use only temporary files and a C++20 compiler.

```bash
python3 -m unittest ai.training.simple.align.test_align
```

The [preparation](prepare.py) reads one side at a time. It mixes both title
cohorts and orders each pile separately by a checksum of its language, a fixed
seed and its original row number. Like drawing numbered tickets, this creates
two independent orders. The numbers, checksums, names and page labels are absent
from the resulting position files. Spellings receive consecutive integer IDs
after folding case, with three extra flags for the hidden projection, containing
a digit and containing a capital letter. In each projection zero denotes an
excluded position, never used as a spelling. No match can bridge such a position
when testing adjacency.

The [aligner](match.cpp) reads two files of positions from
`tmp/symbols/simple/align/train/public/`. For every question in each direction
it writes the winning score, one destination and the number of winners for every
method. A tie goes to the earliest destination in the independently ordered
pile. An empty proposal list leaves the paragraph unpaired. Neither case is
removed from the main score.

The [ledger](ledger.py) records checksums of all four answer files before
opening either ordering key. The [scoring pass](score.py) checks them and
identifies the rank of the known counterpart using
[this second program](truth.cpp). This gives both the proportion admitted by the
proposal condition and the number of tied cases where the counterpart reached
the top. The full table appears in `tmp/symbols/simple/align/train/report.tsv`.

## Every method sees the same proposed pairs

Use one origin per distinct qualifying spelling and per distinct qualifying
adjacent pair with count 1–64 on **each** side. Define `W` and `P` as the
numbers of such shared words and pairs. Let `R` favor the origin with fewest
rows containing it, i.e. greatest `129 - n - m` over the two counts. `Rw` and
`Rp` apply the same test to words and pairs respectively. Rarity has a simple
role here. Of two observations of equal numbers of agreed positions, prefer the
one leaving fewer alternatives.

Let `A` count **all** shared distinct spellings. For each one take its first
position in each paragraph, giving a pair of positions `i,j`. `D` counts the
largest number of spellings with the same signed displacement `i-j`. `F` uses
`i+j`, which is equivalent to reflecting one paragraph and trying the same
alignments. The positions of the first occurrences are an experimental choice.
Later uses of a spelling still count when establishing which adjacent pairs
exist.

Read each row left to right, comparing the next quantity only at a tie. The
bookkeeping is in [align.hpp](align.hpp). A score of zero throughout abstains.
The two word-only and one pair-only votes also abstain when the required kind of
origin is absent.

| Method             | Evidence in preference order                                                                |
| ------------------ | ------------------------------------------------------------------------------------------- |
| places             | W + P, R, D, A                                                                              |
| bag                | A                                                                                           |
| start              | Number of consecutive identical positions from Start up to the first difference or omission |
| numbers            | Count of shared spellings containing digits                                                 |
| uppercase          | Count with capitals at first use on both sides                                              |
| single             | W, Rw, A. Require W                                                                         |
| pair               | P, Rp, A. Require P                                                                         |
| seldom             | R, W + P, A                                                                                 |
| anywhere           | W + P, R, A                                                                                 |
| reflected          | W + P, R, F, A                                                                              |
| same_order         | D, A                                                                                        |
| opposite           | F, A                                                                                        |
| origin_count       | W + P, A                                                                                    |
| positioned_singles | W, Rw, D, A. Require W                                                                      |

## Counting answers

`from` is the question language. `links` sums the numbers of distinct proposed
counterparts, before any restrictions of a particular method. `admitted`
requires a positive score on the actual counterpart. `proposed` means some
article was selected. `shared_first` counts how often the known counterpart tied
for first or won outright. `ties` counts multiway ties at the top.
`tied_correct` counts the subset with the known counterpart among the winners.
`correct` counts the chosen answers matching the known counterpart. For
`split_credit` count a win in a tie of `k` as `1/k` if the known counterpart is
among the winners. This is the expected number correct under uniform tie
resolution.

`unique` keeps sole winners. `mutual` keeps such winners only if the reverse
search alone chooses the question, also uniquely. `strict` further requires at
least two shared qualifying origins and applies to `places` only. The suffix
`_correct` identifies successes in these subsets. A word and a pair containing
it can supply two qualifying origins. These observations are dependent. The
flags `favor_places` and `favor_this` count unilateral successes between the
main vote and each alternative. `disagreements` counts different choices, even
if both failed.

## Checks on the source

Groups can overlap. The first 96 positions include all punctuation, whether or
not those positions supplied evidence for alignment.

- `all` includes blank rows. `missing` means either paragraph was empty.
  `training` includes any nonempty pair with a complete introduction already
  present in training in either edition after folding case. In the `train`
  report that test is disabled.
- `same_96` means both nonempty texts, truncated to the first 96 positions,
  agree after case folding. `first_differs` means the first position differs.
  `different_starts` excludes any spelling containing letters or digits shared
  by the two sets of first four positions.
- `no_six` excludes overlap of even one contiguous run of six positions in the
  two openings. `unmarked` requires that every shared lexical spelling occur
  only as lowercase, letters-only words, even on repeated occurrences.
- `separate` requires no training overlap as defined above, `different_starts`
  and `no_six`, and excludes `same_96` and `missing`. `separate_unmarked` also
  requires `unmarked`. `no_mass` has no common lexical spelling at all.

## Reusing the answers

The two training files `train.pairs.tsv` and `train.hidden.pairs.tsv` provide a
strictly limited interface to other studies. For each ordinary row in the
equal-title cohort they give its index, its proposed Simple row index, number of
tied winners and flags for unique mutual confirmation and strict confirmation.
If the search chose a row outside that cohort, or abstained, these last four
fields become `-1 0 0 0` in those files. Choosing an outside row in the main
study is a real prediction. The exports `train.visible.tsv`, `train.hidden.tsv`
and `train.bag.tsv` provide **all** Simple-to-ordinary choices for both cohorts,
with a header row. The bag comparison there uses the hidden projection. The same
three exports are made for each later split. All of these files stay in
`tmp/symbols/simple/align/`.
