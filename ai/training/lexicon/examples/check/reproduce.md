# Reuse the book observations

Run the [parent comparison](../reproduce.md) first. This check also needs
`tmp/symbols/readings/test.0.text` and `tmp/symbols/readings/test.0.keys`. They
are identified in the [original manifest](../../../readings/outputs.sha256). If
missing, follow the
[linked readings prerequisites](../../../readings/reproduce.md) to prepare the
page lookup and links and run the original sampling command.

```sh
python3 -m ai.training.readings.sample test --seeds 0
```

The observed positions for all lookups come from books. The passage source is
the [May 2026 English Wikipedia snapshot](../../../corpus/links/README.md) by
Wikipedia contributors. Keep its licensing and attribution requirements. We do
not redistribute the passages. A book position is available only from the
original PG-19 table. The same tokenizer was used for the link windows.
Converting spellings to word IDs reads the PG-19 vocabulary.

```sh
src=ai/training/lexicon/examples/check
work=tmp/symbols/lexicon/examples/check
python3 -m unittest ai.training.lexicon.examples.check.test_check
sha256sum --quiet -c "$src/before.sha256"
python3 -m ai.training.lexicon.examples.check.propose
sha256sum --quiet -c "$src/predicted.sha256"
python3 -m ai.training.lexicon.examples.check.tally
diff -ru "$src/tables" "$work/reports"
```

[Preparation and prediction](propose.py) exclude central spellings from the
first experiment. The only change to the inventories passed to the original
predictor is the list of visible alphabetic IDs for literal comparisons. The
book rows, columns, exposures and eligibility are unchanged. A book Mass absent
from the old cue inventory remains unavailable even if it meets the original
exposure criterion. The new one-sided reflection control compares the mean
fraction of shared alternatives from the two directions of the reflection. It
operates on full windows only.

[Assessment](tally.py) reads the destinations, selects the first valid layout
per spelling, checks the complete masking of the right contexts, and verifies
the continuations against the original supplied passages. The
[tests](test_check.py) check selection under all permutations and generate the
three sets of predictions on a fixture before the key file exists.

## Reading the tables

- [Coverage](tables/coverage.tsv) gives all occurrences of visible eligible cues
  and the subset available in the book table. This counts eligible positions
  before stripping cues shared between passages. The final columns report how
  many questions have two offers and how many have two offers recorded both as
  rows and origins.
- [Rates](tables/rates.tsv) gives the original choices and decisions made only
  when the initial rule ties. `same` matches literal Masses at their observed
  offsets, while `raw` ignores offsets. `signed` compares inferred alternatives.
  `opposite` reflects one passage in a pair and `mirror` reflects both. For
  context matching, `then_signed`, `then_raw` and `then_rotate` attempt to
  resolve ties in `same`. For continuation, `then_own` and `then_sum` resolve
  ties in `direct` by alternatives derived from the target prefix alone or by
  adding the inferred companion's score.
- [Paired differences](tables/differences.tsv) reports the number improved,
  unchanged and worsened, and the mean change in percentage points. Both
  outcomes in each subtraction refer to the same spelling. All rates and
  differences use the [parent scoring conventions](../reproduce.md).

`dictionary`, `screen` and `strict` are the original material with its different
exclusions. `linked` covers all the new questions. `unseen` restricts them to
spellings absent from the retained training books. `match` asks about the
correct pairing of full passages. `end` uses all available continuations and
`common` restricts them to two offers present in both book inventories. In these
last two tasks the `match` row describes agreement with the true pairing using
only the prefixes. `tied` restricts the comparison to ties in the corresponding
literal or direct rule. Only the linked questions are new to this study.
