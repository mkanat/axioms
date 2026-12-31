# Reproducing the alignment experiments

Use the [corpus preparation](../../corpus/simple/README.md) first. The input
files and split rules are in its [plan](../../corpus/simple/plan.md). All
commands below run from the repository root with Python 3.12 or later on a
little-endian system and `g++` supporting C++20. No external model or Python
package is involved. The temporary files stay under `tmp/symbols/simple/align/`.
The larger trials read several gigabytes. Run the commands in order, one process
at a time.

## Small examples

The synthetic tests require no downloads. Among other things they reverse a
training roster, test a proposal that neither isolated word can supply, and let
two possible answers share exactly the same spellings but use them in opposite
orders.

```bash
python3 -m unittest discover -s ai/training/simple/align -p 'test_*.py'
```

## Learn without the pairing key

The [direct search](direct.md) explains the score, thresholds and exclusions.
The [training observations](exchange.md) come from proposals independently
confirmed in the reverse direction.

```bash
python3 -m ai.training.simple.align.prepare train
python3 -m ai.training.simple.align.ledger train
python3 -m ai.training.simple.align.score train
python3 -m ai.training.simple.align.exchange learn
python3 -m ai.training.simple.align.lineage
python3 -m ai.training.simple.align.sequence train
python3 -m ai.training.simple.align.rivals train
python3 -m ai.training.simple.align.matched train
```

The first search and learned correspondences do not receive ordering keys. The
ledger records checksums of the first nominations and supplies an export of the
first search to the [interval](../mobility/plan.md) and
[writing](../write/design.md) experiments. The pairing key enters `score`, and
the [lineage check](lineage.py) uses the training overlaps with the item labels
after verifying each new origin. Neither check can alter the choices. The last
two commands ask a separate question in which both alternatives are supplied in
advance. The sequence also makes its decisions before seeing any pair key. It
produces a separate roster for writing with a larger number of recovered pairs.

The correspondence comparison uses two additional lists from the interval
experiment, the first with known training pairs, the second with a subset of
automatically recovered pairs. Generate them with the following commands once
the training exports are available.

```bash
python3 -m ai.training.simple.mobility.train
python3 -m ai.training.simple.mobility.train --pairs strict
```

## Other piles of introductions

Substitute each of `calibrate`, `dev`, `reserve` and `test` separately for
`calibrate` here. The training alternatives reappear in every pile. One other
split never supplies candidates for another. The corpus overlap screen
additionally records prior occurrences under the corpus's fixed ordering. That
screen is available only for grading.

```bash
python3 -m ai.training.simple.align.prepare calibrate
python3 -m ai.training.simple.align.ledger calibrate
python3 -m ai.training.simple.align.score calibrate
python3 -m ai.training.simple.align.positions calibrate
python3 -m ai.training.simple.align.rivals calibrate
python3 -m ai.training.simple.align.matched calibrate
python3 -m ai.training.simple.align.exchange calibrate
python3 -m ai.training.simple.align.compare calibrate
python3 -m ai.training.simple.align.addition calibrate
python3 -m ai.training.simple.align.reciprocal calibrate
python3 -m ai.training.simple.align.sequence calibrate
python3 -m ai.training.simple.align.remainder calibrate
python3 -m ai.training.simple.align.disjoint calibrate
python3 -m ai.training.simple.align.coincidence calibrate
python3 -m ai.training.simple.align.contributors calibrate
python3 -m ai.training.simple.align.unrestricted calibrate
```

`positions` writes the measurements of all proposed ordinary answers to every
new Simple question and only then asks which
[controlled comparisons](positions.md) can be made. `rivals` checks the
[nominal alternatives](rivals.md) with the [detailed scoring rules](cases.md).
`matched` checks [controls for candidate length](rival_length.md) and the
ordinary disambiguation marks when available. The training and current rival
openings join the corresponding pools for the two-choice calibration of document
counts. Only `rivals` and `matched` use these two-choice files.

`exchange` makes the [global substitutions](exchange.md) and `compare` checks
the choices. `addition` tries the [extra positional agreements](addition.md)
with the original Masses intact. It uses the same correspondence tables saved by
`exchange`. The identity condition in each extension must exactly reproduce all
original main scores, ties and choices, for both representations of every
opening, including all training alternatives.

The [reciprocal comparison](reciprocal.md) checks whether a change can coexist
with all earlier matches. The [sequence](sequence.md) repeats that process in
different orders. A separate [test after removal](remainder.md) repeats the
original perspective when some competitors have already been assigned. The
[disjoint comparison](disjoint.md) masks all spellings except one side of a
learned correspondence in each edition. Its [count experiment](coincidence.md)
uses every eligible wrong pairing to check how much evidence survives without a
workable search. The [contributors](contributors.md) are then checked against
original article text. The [unrestricted search](unrestricted.md) removes only
the document frequency restriction in the original recognition experiment.

Follow the independent instructions for the [checks](checks/README.md) and
[expanded English pool](open/README.md). Large files of questions and
position-by-position evidence stay in local temporary space. The results tables
can be regenerated from the following files under the corresponding split
directory.

| File                 | Reading the rows                                                                                                                                                                                                                                                                                        |
| -------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `report.tsv`         | [Direct comparisons and counts](direct.md) for each projection, cohort, direction, diagnostic group and rule                                                                                                                                                                                            |
| `positions.tsv`      | Totals over questions with an eligible alternative. Divide `credit`, `chance` and `pair_credit` by `n`. `all_tie` counts cases where no candidate differs on the measure. `above_reflected` and `below_reflected` sum the better and worse shares of top credit relative to the reflected displacement. |
| `rivals/matched.tsv` | All original two-choice votes and the controls for candidate length. `credit` is wins plus half of ties. `favor_places` and `favor_rule` sum the opposing advantages in credit.                                                                                                                         |
| `transfer.tsv`       | Change after global replacement, including advisory controls from the known training pairs                                                                                                                                                                                                              |
| `addition.tsv`       | Change after retaining literal alignments and permitting additional ones                                                                                                                                                                                                                                |

`lexicon/lineage.tsv` has one row per exchange and round. `rows` counts distinct
training article pairs, `anchors` counts distinct ordinary origin spellings,
`correct` and `correct_anchors` count their counterparts on verified pairs.
`literal_rows` counts the pairs with at least one literal origin, `derived_rows`
those using a previously discovered pair of different spellings, and
`only_derived` the latter lacking any literal witness. `odd_rows` counts the odd
members in the independently ordered Simple pile. By construction no article
supplies the evidence for its own new origin.

## Reading the correspondence comparisons

Both tables of changes report all the questions. `before`, `after`, `gain` and
`loss` concern the exact nominated answer. A tie still has one nominee in the
independent order. `attempted` excludes abstentions. `changed` counts a change
in nominee even if both answers were wrong. `mutual_hit` counts correct choices
among the `mutual` uniquely confirmed matches. `gain_omitted` counts gains where
the old search never proposed the known match. `gain_available` covers the
remainder. Suffixes have these meanings.

- `_unambiguous` excludes multiway ties in either the old or new answer. An
  abstention is unambiguous.
- `_on_changed_row` requires an active spelling in the known Simple opening. For
  `transfer` this spelling changes under replacement. For `addition` the
  exchange is available, although it need not fit the corresponding ordinary
  positions or have contributed to any specific choice.
- `_if_open` keeps earlier uniquely confirmed matches fixed.
- `_mutual` additionally requires the new match be uniquely confirmed before
  allowing the change.

| Rule                               | What it allows                                                                                                                                |
| ---------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------- |
| `direct` and `twice`               | Replace by the first and second tables learned from unpaired training.                                                                        |
| `anywhere` and `reflected`         | Learn a correspondence using the same two paragraphs or reflected offsets.                                                                    |
| `rotate`                           | Keep the words in the first table, changing partners in order of support.                                                                     |
| `supplied` and `paired_first`      | Use the paired interval experiment's three rounds or its first round.                                                                         |
| `strict_external`                  | Use the interval experiment's three rounds with strict recovered pairs within the equal-title cohort.                                         |
| `local` and `extended`             | Add an agreement at the same offset in a new candidate using the first or second unpaired table.                                              |
| `paired` and `rotation`            | Check these offsets with the supplied or rotated table.                                                                                       |
| `any`, `opposite_side`, `attested` | Require only exclusive words in the two openings, opposite offsets, or a previously witnessed origin and offset for the first unpaired table. |
| `expands` and `permuted`           | Permit additional candidates via the first unpaired table or its rotation.                                                                    |

The [external lists](exchange.py) contribute only single words that are one
another's unique strongest partner among the supplied candidates by article
count. Their sample of ordinary articles and definitions of support differ from
the main unpaired study. The comparison combines several procedural differences.
It cannot isolate the effect of having the pairing key.

## Other readouts

- In `reciprocal.tsv`, `paired` counts additional reciprocal winners whose
  question is free. `accepted` further requires a free destination. The suffix
  `_hit` counts correct assignments. `gain` and `loss` use the one-sided test.
  `corrected` and `broken` require both sides free.
- In `sequence.tsv`, `added` and `added_hit` refer to the current ballot.
  `reserved` and `hit` count the accumulated unique assignments. The original
  unrestricted fallback gives `after` across all questions, including those
  without a reserved match. Every `transfer` and `addition` row branches from
  the same final `main` state. Do not accumulate these last effects.
- In `remainder.tsv`, `missing` counts still active questions whose linked page
  was taken by a previous assignment. `missing_assignment` counts their new
  erroneous assignments. `never_proposed` requires that the new winner is right
  and the original proposals did not include it.
- In `disjoint.tsv`, `admitted` refers to the specific method and projected
  correspondence inventory. `unavailable` and `missed` count wins originally
  outside the direct proposal list and wins originally answered incorrectly.
- In `coincidence.tsv`, `singleton` counts cases with no wrong pairing in their
  comparison group. `eligible` includes blank projections. `both_visible` counts
  those retaining a projected word on each side. `observations` counts distinct
  contributions in eligible pairs. One article pair can supply more than one.
  `contributors.tsv` divides this count and the corresponding expectation into
  its constituent terms.
- In `unrestricted.tsv`, `before` uses the corresponding rule under the original
  document-frequency restriction. `omitted` selects cases where the original
  proposal condition excluded the linked article, regardless of rule.
  `alternatives` counts all ordinary candidates sharing a word, even if a
  particular rule requires more.

## Collect the tables

The [publication step](publish.py) verifies pre-grading answer digests,
cross-checks several independently obtained totals and copies summary tables and
digests into this directory's `results/`. Run it once per split on the fully
generated local records. The `train` run uses just the training stages above.
The second command below checks the archived digests against the local inputs to
scoring. All raw articles, answer keys and individual ballots remain in `tmp/`.

```bash
python3 -m ai.training.simple.align.publish calibrate
sha256sum -c ai/training/simple/align/results/calibrate.answers.sha256
```

## Which choices preceded evaluation?

The [method inventory](frozen.sha256) identifies the 72 inputs fixed before the
final two samples were available. It includes the study plans, scoring programs
and smaller records identifying the
[training observations](results/observations.sha256),
[expanded search](open/decisions.sha256),
[independent rebuild](checks/frozen.sha256) and
[opening masks](checks/suffix/frozen.sha256). The other checks have their own
[counterpart](checks/extension.sha256) and
[reverse direction](checks/reverse.sha256) records. The checksums establish the
identity of the files. The [development observations](pilot.md) describe the
order of the decisions.

To verify the methods before obtaining any corpus, use these commands.

```bash
d=ai/training/simple/align
sha256sum -c "$d"/frozen.sha256 "$d"/open/decisions.sha256
sha256sum -c "$d"/checks/{frozen,extension,reverse}.sha256
sha256sum -c "$d"/checks/suffix/frozen.sha256
```

After learning on training and preparing the two interval lists, check the local
observations before continuing with new questions.

```bash
sha256sum -c ai/training/simple/align/results/observations.sha256
```

The [table index](results/README.md) links the counts and per-split records.
