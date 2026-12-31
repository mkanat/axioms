# Reproducing the unspaced exchange experiment

Start from the repository root with Python 3.12 or later and a C++20 compiler
named `g++`. The [Tatoeba archive](../corpus/tatoeba.md) changes weekly. Keep
the December 26, 2026 files to reproduce these counts. All large inputs, derived
text, proposals and blind displays stay under `tmp/symbols/`. The complete
experiment uses one shared Tatoeba segmentation. Allow 2 GiB of RAM for
sequential exchange discovery. The largest run on Python 3.14 peaked at about
1.55 GiB with the fixed-width controls.

We ran the study on Python 3.14.11. Starting again from the same Tatoeba letter
divisions on Python 3.12.13 reproduced both inferred exchange inventories, their
development and test answers, all seven proposed cut tables and the three
revised corpora byte for byte. The printed test scores for inferred, supplied
and revised divisions also matched.

```sh
python3 -m unittest ai.training.unspaced_rewrite.test_run
python3 -m ai.training.corpus.tatoeba
python3 -m ai.training.wordspaces.stream tatoeba
m=ai.training.unspaced_rewrite
python3 -m "$m.learn" inferred given mirror three four five
python3 -m "$m.cuts" save
python3 -m "$m.learn" again
python3 -m "$m.partition" prepare
for part in outside matched; do
  python3 -m "$m.partition" "$part"
  python3 -m "$m.learn" --part "$part" inferred given
done
for panel in dev test; do
  python3 -m "$m.write" "$panel" inferred given again mirror three four five
  for part in outside matched; do
    python3 -m "$m.write" "$panel" --part "$part" inferred given
  done
  python3 -m "$m.cuts" "$panel"
  python3 -m "$m.score" "$panel" --echoes inferred given again mirror three four five
  for part in outside matched; do
    python3 -m "$m.score" "$panel" --part "$part" inferred given
  done
  python3 -m "$m.contrast" "$panel"
done
python3 -m "$m.review" test
python3 -m "$m.review" report
```

The [plan](plan.md) records the decisions made on development. The
[reading guide](reading.md) and stored [grades](ratings.tsv) allow an audit of
the separate reading exercise. The final two commands regenerate displays and
require a match to every hash in the grades file. The `collect` action records a
new set of judgments from files named `0a.tsv`, `0b.tsv` and so on through batch
3, beside `read0.tsv` etc. It overwrites the grades file.

## From letters to groups of words

The unit here is one entire English utterance. The 1,635,630 training rows
supply 52,047,800 letters. Keep only ASCII letters and row boundaries. Case
survives for one spelling control. All matches and final outputs use lowercase.
[Wordspaces](../wordspaces/stream.md) aligns runs of letters and examines how
many different neighbors can occupy the next or preceding position. Subsequent
passes check whether inferred boundaries line up at either end of those runs.
The first pass uses all training letters and recounts use the first 8,000,006.

[learn.py](learn.py) compares these inferred boundaries with the original token
divisions projected onto exactly the same letters (`given`). As a control,
`mirror` reverses each row's sequence of inferred unit lengths while keeping the
letters in order. Fixed-width controls cut every three, four or five letters
from the start, retaining any final short group. Training and application use
the same divisions within each run.

Now align rows around intervals of one to three units as in
[Rephrase](../rephrase/methods.md). Keep the full opening, the full ending and
the position of the gap fixed. Either opening or ending may be empty. At least
three unchanged units must remain outside the gap. Where two to four distinct
occupants fit, record a pair if both end units differ between the occupants and
their joined letters differ. Count distinct frames, so duplicating a training
row does not increase this count. Retain a pair only after observing it in at
least three frames.

To see the connection to signed positions, replace each occupant by one
Collection in its own row. The two Collections now have the same offset from
every unchanged unit and from Start and End. This holds even if the two
Collections differ in internal width. Requiring the whole frame to coincide is
stricter than looking up each offset independently in a matrix. The price is
that a difference anywhere else in the row can hide a genuine exchange.

For `before`, also compare the larger Collections formed by including the same
immediately preceding unit on both sides of an observed exchange. The count is
now specific to that origin. This does not change the original frame
requirement. The larger interval still has to fit the three-unit limit. `after`
uses the immediately following unit instead, and `anchor` allows either
extension. All three allow the minimal interval.

## Constructing one alternative

[write.py](write.py) finds each eligible interval in the prompt. Let `n` be
distinct shared frames for one pair and `X`, `Y` the occurrence counts of its
two intervals anywhere in training. The default `rate` ranks by
`n / (X + Y − n)`. This is a descriptive ratio. Numerator and denominator use
different counting conventions because duplicate occurrences increase exposure.
The rule is a hypothesis about how to compare observed sets of positions in
[Similarity from Symbols](../../symbols.md). Ties favor more frames, then the
earliest start, shortest interval and first stored pair in lexical order. The
answer keeps every exterior cut, gives the new interval the alternative's
internal cuts and moves later positions by the difference in length. An
abstention is a miss. No list of target answers is supplied. At application time
only the matched interval, including any shared origin, constrains where the
exchange can occur. The surrounding prompt may be entirely new.

- `count` uses only the number of frames. `mutual` requires each interval to be
  the other's top choice under `rate`.
- `case` rejects pairs containing a unit more often capitalized than otherwise
  away from the beginning of a row, except when the shorter spelling is a
  subsequence of the longer. `other` rejects both the capitalized units and any
  pair sharing a whole unit or containing the shorter spelling as a subsequence.
- `anywhere` applies the same minimal changes as `rate` wherever their letters
  occur. `left`, `right` and `edges` require the corresponding boundary or
  boundaries in the prompt. All four ignore interior cuts when looking up the
  source interval. They make no new cut at an unmatched exterior edge.

## Reconsidering a cut

[cuts.py](cuts.py) looks inside each minimal exchange in both directions. If the
other side has at least two units, its first may be a proper prefix of the
current first unit, or its last may be a proper suffix of the current last unit.
Give that internal cut one vote per shared frame, from each applicable end. For
`again`, keep it only if both fragments occur as separate units at least three
times as often as the undivided unit. A one-letter fragment must also appear as
an entire training row. Prefer more votes, then the rightmost position. Split at
most once per unit and relearn the inventory on the resulting training rows.

The control `raw` uses votes alone. The `once` control requires both pieces to
occur at least as often as the old unit, keeping the one-letter check. The
`short` control drops only the one-letter check. `reverse` places votes the same
distance from the opposite end before applying the guards. `mass` considers all
internal cuts under both guards, ranking by the less frequent fragment's count.
`adjacent` additionally requires the two fragments to have occurred as neighbors
in that order three times. [contrast.py](contrast.py) separately applies the
chosen splits to already generated answers to isolate the effect of re-spacing.

## Scoring

The common [corpus split](../corpus/tatoeba.md) holds linked groups together,
including rows linked by one shared translation. `D` uses direct links. `I` uses
pairs without a direct link sharing at least one identical translation ID in
each of two or more languages. One source counts once within each subset and can
have more than one acceptable answer. It can also occur in several subsets.
[score.py](score.py) prints the number matching all letters, all projected
words, and the number answered, in that order. Space recovery uses internal gap
F1 and exact word interval F1, pooled over rows.

For `all`, exclude pairs identical after removing nonletters and spaces. Use the
original tokenized rows, including punctuation, to trim the longest common
opening, then ending, with case ignored. `that` isolates insertion or deletion
of that one token, `remaining` takes all other pairs. In `exchange` both
remaining intervals have one to three tokens each starting with a letter.
`distinct` requires all ASCII alphabetic words, no shared whole word and neither
spelling a subsequence of the other. `far` also requires three or more letters
on each side, with neither the first two nor the last two letters equal.
Additional subsets of `far` exclude `planning`, require both owners CK, or
require known different non-CK owners. `fresh` excludes either side with the
same letters as an entire training row. `distant` additionally excludes either
side if one whole-word substitution in its supplied projected words would match
training.

For equal weight by component, average source recovery within each component,
then across components. For equal weight by letter change, score each directed
pair. Remove the longest common prefix then suffix of letters and sort the two
remaining strings as one key, pooling both directions before averaging the
within-key recovery rates. These are different denominators. A change key can
pool unrelated edits.

[partition.py](partition.py) removes 597,886 training rows by CK. It separately
takes the same number of remaining rows at each projected letter length from the
entire training pool, in ascending SHA-256 order of `word-boundaries-` followed
by the decimal sentence ID. Both training samples retain original order,
1,037,744 rows and 35,505,576 letters. The second includes 367,238 CK rows.
Relearn both boundaries and exchanges from scratch. All versions use identical
held-out IDs.

## Follow-ups

Run [audit.py](audit.py) to inspect the most frequent new divisions and compare
which individual answers were right after relearning. The remaining two checks
were designed after the initial experiment. First prepare
[Structured Wikipedia](../corpus/README.md) if necessary. The last command
verifies [61 derived files](results.sha256), including the blind displays. It
assumes all stages above have run on the specified exports.

```sh
m=ai.training.unspaced_rewrite
python3 -m "$m.audit" test
python3 -m "$m.paired" prepare
python3 -m "$m.paired" dev
python3 -m "$m.paired" test
python3 -m ai.training.wordspaces.stream structured
python3 -m "$m.transfer" train
python3 -m "$m.transfer" prepare
python3 -m "$m.transfer" dev
python3 -m "$m.transfer" test
sha256sum -c ai/training/unspaced_rewrite/results.sha256
```

[paired.py](paired.py) takes only original training rows. Hash `paired-cuts-`
plus the decimal connected component ID with SHA-256. Remainders 0 and 1 modulo
ten select inner development and test. Fit both stages on the remaining
1,313,139 rows. Every candidate cut has a possible prefix and suffix witness.
Record which ends have witnesses and how many distinct exchanged pairs propose
that cut. Keep the original vote weights after filtering. The `six` control
requires six votes, the minimum two different pairs could supply. A single
pairing can contribute from both ends, so `both` requires distinct pairs as
well.

[transfer.py](transfer.py) uses the existing letter divisions in each corpus.
From Structured take the first 194,201 whole training rows in file order,
containing 52,047,747 letters. Discover exchanges and extract cuts again as on
Tatoeba. Test each table unchanged on both sets of inferred units. The
alternative `transferred_positions` uses candidate positions and votes from the
other corpus while requiring the undivided unit and free fragments locally. It
uses the same local frequency and single-letter checks. The original alignment
settings and both corpora's initial word F1 scores were known before this
follow-up.
