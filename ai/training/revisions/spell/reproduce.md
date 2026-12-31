# Running the character study

Use the repository root, Python 3.12 or newer, and a C++20 compiler named `g++`
on a little-endian machine. The writer, training and scoring use only the Python
and C++ standard libraries. No network access is needed after the
[shared revision inputs](../../corpus/revisions/reproduce.md) are ready. The
[small demonstration](README.md#try-it) needs just the checked-in files and
Python.

The source files are UTF-8, with six tab-separated fields and no header. They
contain the page ID, later revision ID, two paragraph indexes, and the old and
new text. The original and later texts are already tokenized. Spaces separate
all tokens including punctuation. The two paragraph indexes are zero-based
positions in the corresponding split. Dates are separate.

## Check the implementation

```sh
p=ai/training/revisions/spell
m=ai.training.revisions.spell
d=tmp/symbols/revisions/spell
sha256sum -c "$p/before.sha256"
python3 -m unittest "$m.test_spell"
```

The tests compile the real collector on an isolated fixture with small
vocabulary runs. The checks cover ties, boundaries, Unicode, article votes,
repeated words, reversal, delayed transfer, masked discovery, scoring and
prefix-only calls. The following optional pilot uses development pages only. Its
independent audit checks _all_ training-side rows, including unchanged text and
every supporting-page and vocabulary count.

```sh
python3 -m "$m.prepare" pilot
python3 -m "$m.audit"
python3 -m "$m.scale" pilot
python3 -m "$m.trace" pilot
python3 -m "$m.stability" pilot
python3 -m "$m.additional" pilot
```

## Prepare the main tables

The collector makes one sequential pass over `train.pairs.tsv`. It writes local
intervals, visible discrepancies, previous and subsequent tokens, and a smaller
file of passages that could contain earlier spelling movements. The later steps
use these local files. In this run collection took about ten minutes, and
counting reapplications within passages took another twelve. The shared inputs
occupy substantially more space than this experiment. Reserve at least 8 GiB of
additional scratch for the local run.

```sh
python3 -m "$m.prepare" train
python3 -m "$m.scale" train
python3 -m "$m.trace" train
python3 -m "$m.stability" train
python3 -m "$m.additional" train
```

To resume one part, append `--only collect`, `--only columns`,
`--only initials`, `--only hidden`, `--only seams`, or `--only echo` to the
prepare command. The first part is needed for all the others. The character
inventory in columns is needed by initials and hidden. The sequence of masking
steps is deliberate. The larger inventories are reused in every scoring run.

## Write first, then evaluate

Use `pilot` for the internal pilot, `dev` for the full development set, or
`test` for the untouched evaluation after fixing all decisions. The pilot and
development outputs differ because their training pages differ. Each writer
emits an old index for every opening and sparse ledgers for the additional
decisions. The caller receives the target text only up to the supplied cut. Each
entry is complete when issued.

```sh
split=dev
for source in leads pairs
do
    python3 -m "$m.produce" "$split" "$source"
done
```

For the blind reading on the test set, run the following command **before**
scoring. Give each independent reader just the generated `cards.tsv` and the
[reading instructions](judge.md). The cards describe the actual local text
without any prediction, source date or method. The `assignments.tsv` file
contains the key and must remain separate. The stored reader codes allow the
same summaries to be computed without a new subjective reading.

```sh
python3 -m "$m.examples" test
python3 -m "$m.examples" test --labels "$p/results/reader-a.tsv" "$p/results/reader-b.tsv"
```

Use the same value of `split` as in the writing step for the score and checks.

```sh
for source in leads pairs
do
    python3 -m "$m.score" "$split" "$source"
    python3 -m "$m.replay" "$split" "$source"
    python3 -m "$m.validate" "$split" "$source" --every-cut
done
```

The validation removes the future and substitutes an unrelated future at 128
evenly spaced examples per ledger, comparing the newly issued answer and
previous copy origins byte for byte. With `--every-cut` it also rescans the old
suffixes by direct comparisons, checks every position, and independently
reconstructs all exact scores for the ordinary copier, strong control and
proposed boundary writer. The replay verifies the saved full-size masked
decisions before scoring the other training sizes.

## Results and checksums

Each local evaluation directory is `$d/$split.$source`. Its `origins` file, the
ledgers, and the full comparison files stay in scratch. To verify a replay, set
`source` to `leads` or `pairs` and use the matching checked-in manifest from the
repository root.

```sh
source=leads
manifest="$PWD/$p/results/$split/$source/source.sha256"
(cd "$d/$split.$source" && sha256sum -c "$manifest")
```

The optional publication steps below rewrite the small repository copies after
validation. They do not publish any of the passages.

```sh
python3 -m "$m.publish" train
python3 -m "$m.publish" dev
python3 -m "$m.publish" test
```

- `results/totals.tsv` counts input pairs, unchanged pairs, earlier and later
  tokens, witnessed intervals and the earlier-change candidate rows.
- `results/letters/` contains the observed one-character exchanges at Start, the
  older position counts and four sets of votes for the small demonstration. The
  first field in the rules table retains its original training row index. The
  next two fields are token widths, followed by Start and End indicators, the
  two characters and the number of supporting pages.
- `orientation.tsv` gives the reciprocal links, pages and orientation evidence.
  `orientation` uses older token counts. `orient.tsv` compares each inventory
  with letter labels at every training size. Its final columns count directed
  proposals across all characters and how many agree after Unicode case folding.
  `scale.tsv` records the actual training evidence sizes.
- `dependencies.tsv` reports the directed page counts before and after the
  preceding pass. The `essential` field lists indispensable pairs as two
  adjacent characters each. A blank means no single link tested was
  indispensable. For publication, `publish.py` checks the original table's
  frozen digest and appends `essential_count` so that every line ends in a
  nonempty field. Removing the new column recovers the original bytes.
- `stability.tsv` at the training level gives results across assignments.
  `early` and `late` count correct ASCII partners on the first and subsequent
  passes. Errors are reported alongside. `all` also includes other glyphs.
  `conflicts.tsv` repeats the test with a second association allowed. A blocked
  endpoint is an expected partner that was already paired in the direct
  inventory under the mask.
- Within each evaluation directory, `coverage.tsv` and `unconditional.tsv`
  include **every** ordinary opening. `comparisons.tsv` covers activated
  positions, with the full panel over the group `all` and selected contrasts
  over diagnostic groups. Consult `publish.py` for the exact selection. In the
  merged panel, methods have the same differences as in the unconditional table.
  At openings outside the panel they all copy.
- `scales.tsv` gives repeated decisions with actual characters remaining.
  `scales.late.tsv` counts the old glyphs where a later discovery became usable,
  including those never requested. `scales.glyphs.tsv` replaces page signs with
  signs by older glyph. `stability.tsv` at evaluation level compares all passes
  against one. `conflicts.tsv` compares permitting a second association with
  requiring disjoint pairs.
- For the matched test paragraphs, `population.tsv` gives the number of
  differing answers and pages in each sampling stratum, `agreement.tsv` counts
  labels by unique card and `blind.tsv` keeps both agreement and disagreement in
  the original strata.

## Reading a comparison

Rows share the same set of positions between the trial and its stated base.
Counts are integers. For a paired score, subtract wins and add losses to the
reported trial total to recover the base total on those positions.

| Fields            | Interpretation                                                            |
| ----------------- | ------------------------------------------------------------------------- |
| n, pages          | Positions and distinct articles                                           |
| n2, n6            | Positions with at least two or six real tokens left                       |
| changed           | Different first answers, including differences where both miss            |
| one, two, six     | Exact trial matches for the first token and first two and six real tokens |
| full              | Exact through six or an earlier End                                       |
| win, lose         | Trial alone or base alone matches the first token                         |
| win6, lose6       | Trial alone or base alone matches all six real tokens                     |
| up, down          | More first tokens correct on this page under the trial or the base        |
| drop              | Trial minus base after removing the most favorable page, if one exists    |
| up6, down6, drop6 | The same three checks for six real tokens                                 |

Groups can overlap. `hidden` means the target word continues past the supplied
characters. `novel_hidden` also excludes exact training and local occurrences.
`fresh` refers to absence of a recorded full exchange, which is weaker than
absence of the spelling. `near` and `verified` use both right positions in the
true passage and so are retrospective. `early`, `near_date` and `later` group
the article by revision date. `first_page` takes the first eligible cut in each
page in the supplied order. The [design](plan.md) describes the interventions
and the limits of each comparison.
