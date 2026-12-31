# Do larger collections of text favor deeper trees?

**Longer origins became more useful. The rule for requiring nested evidence
still lost to using every span.** On 38,983 WikiText assignments where the two
fills began and ended alike, increasing training from 1.0M to 95.7M tokens
raised exhaustive placement credit from 63.46% to 78.48%. Requiring a tree of
recurring pieces with varied neighbors raised credit from 62.36% to 77.19%. Both
methods saw identical assignments at every scale.

## What changed from Brown?

Repeat [the Brown comparison](../collections/README.md) within each article of
prepared [WikiText-103](../../corpus/README.md). Pair two different paragraphs
of the same article. Each supplies a gap and a candidate fill. The fills have
different widths from 1 through 5. Choose the original placement or exchange
them. Use punctuation, casefolded Masses and paragraph boundaries. Only the fill
and its touching neighbors must be alphabetic. **Random** draws one eligible
start per width per paragraph before pairing. **Matched** draws from all
eligible occurrences and requires identical first and last fill tokens. Word
pairs across the joins then necessarily tie. Ties get half credit.

For every proposed join, look for training occurrences of a contiguous span
crossing that join, with one piece inside the proposed fill and one outside.
Pool the four joins. Compare descending lists of (span length, count)
lexicographically. Flat allows every span. Repeat requires both pieces to be
words or recurring spans. Root also requires each compound piece to have two
different immediate neighbors on each side. Tree requires the same diversity
recursively at every compound node in some binary decomposition. The rule
applies to each piece, so the joint observation may occur only once.

Use the [frozen plan](plan.md). Development checked the implementation. Earlier
studies used these splits and Brown motivated this replication. Training
consists of nested prefixes of complete articles in file order.

| Scale  | Articles | Paragraphs | Training tokens |
| ------ | -------: | ---------: | --------------: |
| Small  |      304 |      8,700 |       1,000,757 |
| Medium |    2,929 |     87,491 |      10,002,546 |
| Large  |   27,472 |    831,083 |      95,733,165 |

## Official test

All 59 test articles contributed to both conditions. The percentages below pool
trials. The last column counts articles where Tree beat, tied or lost to Flat.

| Sample           | Scale  | Words |  Flat | Repeat |  Root |  Tree | Higher / equal / lower |
| ---------------- | ------ | ----: | ----: | -----: | ----: | ----: | ---------------------: |
| Random (18,283)  | Small  | 83.50 | 88.00 |  87.63 | 87.21 | 87.19 |            3 / 15 / 41 |
|                  | Medium | 84.42 | 91.69 |  91.40 | 90.99 | 90.99 |            4 / 13 / 42 |
|                  | Large  | 84.34 | 94.56 |  94.27 | 93.93 | 93.93 |             2 / 9 / 48 |
| Matched (38,983) | Small  |    50 | 63.46 |  62.91 | 62.38 | 62.36 |            10 / 4 / 45 |
|                  | Medium |    50 | 70.98 |  70.52 | 69.95 | 69.90 |            10 / 7 / 42 |
|                  | Large  |    50 | 78.48 |  77.90 | 77.21 | 77.19 |             5 / 9 / 45 |

At Large, weighting each article equally gave 77.90% for Flat and 76.59% for
Tree on matched fills. Switching from Flat to Tree produced 289 full gains, 35
half gains, 105 half losses and 756 full losses. Tree beat words on all 59
articles. A random subset retaining the same total number of contributions as
Tree from Repeat scored 76.73%.

A proposed join between two Tree compounds appeared in 11,281 matched trials at
Small and 32,593 at Large. Yet checking children instead of stopping at Root
removed any evidence on just 206 matched trials at Large, changing credit 15
times (3 full gains, 3 half losses and 9 full losses). This comparison has
little opportunity to distinguish alternative forms of recursion.

At Large, 10,499 matched trials in 58 articles lacked a training witness for
either complete original fill with either of its own immediate neighbors on the
appropriate side. Flat scored 68.82% and Tree 68.40%. The subset changes with
scale, shrinking from 25,898 trials at Small.

## Additional reserved articles

The last 1,000 IDs in the publisher's training split never contribute positions
to these indexes. This alone did not prevent duplication. During scoring one
reserve article yielded extremely long matches. A **post-hoc screen** found
1,550 of 29,859 reserve paragraphs occurred verbatim after casefolding in the
Large prefix. Drop all 219 affected articles at all scales for this check. This
leaves 781 articles, with no change to pairing within each retained article. The
official test already removes duplicate paragraphs across splits during corpus
preparation.

The [unscreened check](unscreened.tsv) finished as well. On all 517,065 matched
assignments in the full 1,000 articles at Large, Flat scored 78.743% and Tree
77.641%. Including the overlapping articles raised both scores by about 1.8
percentage points. The 219 articles can differ in more ways than duplication, so
this difference cannot measure the effect of copying alone.

Every retained article contributed to both conditions. The last column again
compares Tree to Flat by article.

| Sample            | Scale  |  Words |   Flat | Repeat |   Root |   Tree | Higher / equal / lower |
| ----------------- | ------ | -----: | -----: | -----: | -----: | -----: | ---------------------: |
| Random (201,233)  | Small  | 83.138 | 87.089 | 86.664 | 86.243 | 86.234 |         60 / 171 / 550 |
|                   | Medium | 83.977 | 90.864 | 90.550 | 90.164 | 90.161 |         55 / 187 / 539 |
|                   | Large  | 84.098 | 93.574 | 93.295 | 92.934 | 92.935 |         54 / 224 / 503 |
| Matched (400,687) | Small  |     50 | 63.366 | 62.870 | 62.373 | 62.353 |          76 / 61 / 644 |
|                   | Medium |     50 | 70.414 | 70.017 | 69.465 | 69.459 |         105 / 69 / 607 |
|                   | Large  |     50 | 76.902 | 76.436 | 75.910 | 75.899 |          99 / 95 / 587 |

At Large on matched trials, Tree beat words on 780 articles. Weighting articles
equally gave Flat 78.325% and Tree 77.205%. Switching from Flat to Tree yielded
2,882 full and 275 half gains against 6,640 full and 797 half losses. Requiring
successful children changed evidence on 1,773 trials across 348 articles,
changing credit on 128 (39 full and two half gains, 78 full and nine half
losses). Among 115,225 matched trials lacking both original fills with their
respective touching neighbors, Flat scored 68.338% and Tree 67.892%.

The trials reuse overlapping spans. Articles can share topics or shorter
passages. The scale comparison follows a single article order and mixes changes
in size and topic. The test supplies gaps and candidate fills, so it cannot tell
us how to find a gap or invent a suitable new expression.

## Reproduce

Run from the repository root with prepared WikiText and the
[completion index](../../completion/README.md). Build the latter once with
`python3 -m ai.training.completion.index wiki` if absent.

```sh
d=ai/training/allpairs/span_replication
t=tmp/symbols/allpairs/span_replication
mkdir -p "$t"
python3 -m unittest ai.training.allpairs.span_replication.test_run
g++ -std=c++20 -O3 "$d/order.cpp" -o "$t/order"
python3 -m ai.training.allpairs.span_replication.run bounds
"$t/order" tmp/symbols/wiki/index 1009459 "$t/small"
"$t/order" tmp/symbols/wiki/index 10090039 "$t/medium"
"$t/order" tmp/symbols/wiki/index 96564250 "$t/large"
for scale in small medium large; do
  for split in test screened; do
    python3 -m ai.training.allpairs.span_replication.run "$scale" "$split" > "$t/$scale.$split.jsonl"
  done
done
python3 -m ai.training.allpairs.span_replication.run audit
python3 -m ai.training.allpairs.span_replication.report > "$t/results.tsv"
cmp "$t/results.tsv" "$d/results.tsv"
```

The Large screened run took 151 seconds and about 1.1 GiB peak RSS here. The
optional unfiltered run uses split `train` and report flag
`--include-unscreened` after all three additional files are complete. Repeated
paragraphs make these runs much slower. To reproduce `unscreened.tsv`, pipe that
report through `awk 'NR==1||$1=="train"'`. The two main tables use the official
test and the screened articles.

`bounds` gives the exclusive article, row and position limits. Position counts
include two initial boundaries and one per row. Sort every nonboundary position
of the chosen prefix by the remainder of its row. The shared integer dictionary
includes names outside the prefix. They return zero witnesses unless present
inside it. Binary search finds a matching interval. Within that interval next
tokens are sorted, so comparing the first and last detects right diversity.
Inspect previous tokens for left diversity. Resolve each requested piece on
demand, checking every possible cut when the parent passes. No width cutoff
applies to exterior pieces. A test checks counts, occurrence coordinates, cuts
and scores against eager closure on short rows including overlap, duplicate
rows, an excluded tail and unknown tokens.

[Results](results.tsv) includes all controls. The counts and article signs
describe changes **from the named rule to Tree**. Balanced percentages give
equal weight to contributing articles. Groups overlap. Compound requires a Tree
match using any compound piece, both requires a join between two compound
pieces, filtered requires evidence removed by checking children, and unseen
checks full original fills with their true neighbors as above.
