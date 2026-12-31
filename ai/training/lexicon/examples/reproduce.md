# Reproduce the comparison

Run at the repository root. Use Python 3.12 or newer and a C++20 compiler on a
little-endian system with four-byte native unsigned integers. The reported run
used Python 3.14 for Unicode classification and case folding. The
[tests](test_examples.py) also run on Python 3.12. Allow about 6 GiB beyond the
shared inputs, with each new observation table a little under 1.4 GiB. Passage
texts, keys, page references and position tables stay in ignored storage.

## Shared inputs

1. Follow
   [English dictionary preparation](../../corpus/entries/README.md#reproduce)
   and the [XML source check](../../corpus/entries/markup/README.md#reproduce).
   Preserve the original archives for an exact replay. The two sources rotate.
   The dictionary is only for preparing and checking questions.
2. Follow [corpus preparation](../../corpus/README.md) for Brown, Books,
   [Tatoeba](../../corpus/tatoeba.md) and PG-19, then build the
   [book index](../../completion/README.md) if needed. The first three sources
   enter only the overlap check. The title check requires the PG-19 Parquet
   files. Follow the linked sources' attribution and reuse notes.

```sh
python3 -m ai.training.completion.build_large pg19
uv run --no-project --with duckdb==1.4.4 python -m ai.training.lexicon.opposites.screen
```

## Questions and position tables

```sh
work=tmp/symbols/lexicon/examples
src=ai/training/lexicon/examples
python3 -m unittest ai.training.lexicon.examples.test_examples
python3 -m ai.training.lexicon.examples.draw
python3 -m ai.training.lexicon.examples.source
python3 -m ai.training.lexicon.observations.senses.screen "$work/contexts.tsv" --work "$work"
python3 -m ai.training.lexicon.examples.panels
sha256sum --quiet -c "$src/before.sha256"
g++ -std=c++20 -Wall -Wextra -Werror -O3 "$src/collect.cpp" -o "$work/collect"
"$work/collect" "$work" tmp/symbols/pg19/index/text
python3 -m ai.training.lexicon.examples.combine
sha256sum --quiet -c "$src/tables.sha256"
g++ -std=c++20 -Wall -Wextra -Werror -O3 "$src/reciprocal.cpp" -o "$work/reciprocal"
"$work/reciprocal" "$work" | diff - "$src/reciprocal.tsv"
```

The [plan](plan.md) and [question checksums](before.sha256) were saved before
joining predictions with the answer keys. The [reader](collect.cpp) records the
cue's signed position relative to each origin. Each row in `rows.tsv` has twelve
bit sets, in order −6 through −1 then +1 through +6. Bit positions correspond to
`origins.tsv`, rounded up to a multiple of 64 per set. Bits beyond the end are
zero. The target set in `central.tsv` is a prefix of `origins.tsv`. Extra offer
IDs allow direct checks even for words outside the central vocabulary.
[Combining](combine.py) uses bitwise union or intersection of independently
observed book groups, with no weighting by occurrence count.

As an implementation check after scoring, [reciprocal.cpp](reciprocal.cpp)
verifies every signed position against the reversed lookup wherever both Masses
are indexed on both axes. The [counts](reciprocal.tsv) also give the number of
ordered pairs with observations on **both sides at the same distance**, even
when the reversed lookup is unavailable. Distinguish a second observed position
for the same pair from the required identity when switching the two Masses.

## Predictions and assessment

```sh
sha256sum --quiet -c "$src/rules.sha256"
python3 -m ai.training.lexicon.examples.predict
sha256sum --quiet -c "$src/predicted.sha256"
python3 -m ai.training.lexicon.examples.audit | diff - "$src/audit.txt"
python3 -m ai.training.lexicon.examples.report
diff -ru "$src/tables" "$work/reports"
```

[Prediction](predict.py) reads each input view in a separate directory
containing the needed ID inventories, book counts, one observation table and one
question file. It saves both possible companion outcomes for each continuation.
A positive decision chooses matching indices, a negative one chooses crossed
indices and zero records a tie. No textual excerpt or answer key is among these
inputs.

The [audit](audit.py) checks all twelve offsets and every origin for 96 cue
words chosen by hash among words with at most 300 book occurrences. It visits
individual posting addresses and checks the actual words in both book sets.
Separately, it checks the left-side positions and continuation keys against
every full question. [Assessment](assess.py) verifies the two senses per entry
and joins the keys. [Reporting](report.py) computes rates and paired differences
in percentage points.

## Table guide

- [Questions](tables/questions.tsv) counts first-order answers separately for
  matching and continuation. The four final columns show the source check.
  `partial` includes nonunique locations, `agree` means the source definitions
  reproduce the recorded pairing, `swapped` would give the opposite pairing, and
  `different` indicates another grouping.
- [Coverage](tables/coverage.tsv) gives the distribution across all four
  passages of either the number of eligible cues or the number of alternatives.
  `one`, `two` and `all` mean supported by at least one, at least two or all
  retained positions. Empty cue lists support no alternatives.
- [Scores](tables/rates.tsv) gives the expected counts of right, tied and wrong
  choices, splitting a tied companion choice evenly. A tie on the resulting
  decision gives half credit. In continuation rows, `match` means pairing the
  supplied prefixes, `donor` uses only the companion score, and `sum` adds that
  score to the target's own. Suffixes `actual`, `other` and `random` refer to
  scoring-time choices of companion. `early` uses the first 12,000 books.
  `shared` requires evidence from both book groups.
- [Paired differences](tables/differences.tsv) counts improved, unchanged and
  worsened questions. The effect column subtracts the second rule from the
  first. All lower and upper bounds are descriptive. A single observation gives
  no bound.

`screen` removes any panel hit by the six-word book check. `flagged` is its
complement. `strict` adds centered four-word exclusions and the three earlier
collections. The suffixes `mixed`, `given` and `cited` specify example with
quotation, examples alone and quotations alone. `templates` requires literal
source checks for all usage examples in either of the first two groups.
`literal` requires all four source locations to confirm the assignment.
`disjoint` requires one or more eligible cues in every passage and no shared cue
before removal. `unseen` and `outside` mean X had no observed book occurrence or
was outside the central alternative vocabulary. These subsets can overlap.
Subsets for both tasks refer to the full-question checks.
