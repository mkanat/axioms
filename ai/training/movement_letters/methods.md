# Training, controls and replay

Use Python 3.12 or newer, with `g++` supporting C++20 for
[the initial letter divisions](../wordspaces/stream.md). Run from the repository
root. The [Tatoeba preparation](../corpus/tatoeba.md) requires the recorded
weekly export. The second command prepares
[Brown and Books](../corpus/README.md) for transfer only.

```sh
python3 -m ai.training.corpus.tatoeba
python3 -m ai.training.corpus.prepare
python3 -m ai.training.wordspaces.stream tatoeba
m=ai.training.movement_letters
python3 -m "$m.motions"
python3 -m "$m.cuts"
python3 -m "$m.train" inferred
python3 -m "$m.controls"
python3 -m "$m.train" given turn extend close seen shift anywhere frequent four mirror no_tail prior across nested positions
python3 -m "$m.sample"
sha256sum --quiet -c ai/training/movement_letters/decisions.sha256
python3 -m "$m.write" --panels dev test fresh transfer separate
python3 -m "$m.score" dev test fresh transfer separate
python3 -m "$m.summarize"
python3 -m "$m.boundaries" dev
python3 -m "$m.boundaries" test | tee tmp/symbols/movement_letters/test-boundaries.log
python3 -m "$m.audit"
python3 -m "$m.audit" --panel test
python3 -m "$m.audit" --panel separate
python3 -m "$m.write" --prompts 'ineedtopracticeberber.' 'didyouseethemleave?' 'amijustbeingparanoidagain?'
python3 -m unittest ai.training.movement_letters.test_movements
sha256sum --quiet -c ai/training/movement_letters/results.sha256
```

Working files are under `tmp/symbols/movement_letters/`. A replay under Python
3.12 with a different hash seed produced the same 116 files as the Python 3.14
run. These include the training observations, proposals, scoring tables, reading
sheets and test boundary counts. The replay took 6 minutes 37 seconds on one
core, about 1 GiB of RAM and 148 MiB on disk. This excludes corpus preparation,
the initial divisions, the additional summaries, development boundary report and
audits. A separate agent independently checked the raw exchange and test
boundary counts and the scoring of all 33,280 proposals or abstentions on `test`
and `separate`.

## Which symbols go in?

Use all 1,635,630 training rows for the
[initial divisions](../wordspaces/README.md). The aligner sees 52,047,800
letters, folds case, and also sees Start and End. It counts the different
letters around repeated runs, proposes gaps and then revisits the divisions by
counting proposed edges around the same letters. It has no access to spaces. To
the [movement search](motions.py) we give the lowercase letters and only a final
period or question mark. For the search and training the writer keep the first
copy of each distinct raw body per mark with at least five letters. This leaves
1,418,661 bodies ending with a period and 181,796 with a question mark.

Use no known word counts to decide **training** eligibility. For the writing
**evaluation** only, the earlier panels and [new reading sample](sample.py) use
the [same eligible component winners](../questions/methods.md). They have 3–20
words in the original with one of the chosen final marks. This simplifies the
task and omits much of the source variation. No other punctuation reaches the
writers we evaluate here, even the one given the spaces. For example, the
letters of `we're` are identical to `were`.

## From rotations to cuts

1. [Try every rotation](motions.py) as specified in [the plan](plan.md). Save
   the body IDs and number of valid cuts. The term _unique_ refers to one way to
   cut a particular pair. A single question can have several partner statements.
   The 2,340 unique pairs support 429 distinct combinations of opening A and
   mover H. Require at least two different H for A, then accept any H with one
   such A. Keep both inventories, with 42 and 38 members. These parts can span
   several words.
2. [Turn and Extend](cuts.py) may change just the first inferred unit. Turn
   checks all cuts for A followed by H or the reverse. For Extend, also consider
   A followed by X of length at least three. Require X separately at least as
   often as the fused unit, two distinct opening As before X at Start, and at
   least one adjacency A X anywhere, all with the original inferred cuts. Prefer
   direct rotations, then the most adjacent witnesses, then support from the
   most distinct A at Start, then the earliest cut. Training gave 78 candidate
   spellings for Turn, 385 for Extend.
3. [Across](revise.py) starts with Extend. Where there was no cut and the first
   pair of units is not already a reversal combination, combine them if their
   letters form a known A or H also seen as a unit. Otherwise try cutting the
   combined letters again. Prefer a reversal, then a supported second unit of at
   least three letters after A, then higher support and an earlier cut. Here
   support means at least two distinct As at Start. Keep an original first unit
   already known as A.
4. Nested also tries Across once after an initial H. At the new opening, try
   splitting an A into two shorter As with a nonempty, independently attested
   unit between. Choose the most frequent middle, then alphabetically first
   division. Only `tomandmary` qualified.

The extra constraints, limits and ranking choices are our hypotheses built on
[the paper](../../symbols.md). A movement can be accidental. A perfect match of
letter order cannot certify the Meaning of two readings.

## From cuts to a writer

[train.py](train.py) applies the same [question writer](../questions/methods.md)
separately to each division of exactly the same training rows. Use the `again`
procedure. Look for `A X T .` opposite `H A Y T ?`, now using the **units**
created by the division. Learn which H can move, which can be added and which
changes of the letters X to Y are attested in both directions. Then seek
additional changes using those movers in two statements. Since apostrophes are
gone, the attached-word search gets no witnesses. The code for
[choosing a change](../questions/run.py) is shared with the word study. Keep its
observations separate for each division.

| Divisions       | Aligned pairs of openings and tails | Direct moves | Forward changes of spelling | Most common insertion |
| --------------- | ----------------------------------: | -----------: | --------------------------: | --------------------- |
| Initial         |                              68,931 |        2,020 |                          87 | `didyou` (396)        |
| Turn            |                              83,633 |        2,163 |                          95 | `do` (343)            |
| Extend          |                              88,406 |        2,164 |                          92 | `do` (316)            |
| Nested          |                              94,111 |        2,317 |                          93 | `do` (381)            |
| Supplied spaces |                             124,397 |        2,457 |                         100 | `do` (385)            |

[write.py](write.py) first removes all spaces and runs the letter aligner on
each prompt. It gives only those divisions, the revised versions or, in `given`,
the projected source words to the separately prepared writer. Each answer can
use only the requested prompt and the training observations.

## Comparisons in the score files

- `inferred` keeps the initial divisions everywhere. Relative to that writer,
  `input` applies Extend to the prompt only, `train` to the supporting rows
  only, and `output` to the final answer only. `added` changes just the usual
  insertion, requiring that it also qualifies as a mover. This yields `do` with
  211 insertion witnesses. `added_input` also revises the prompt.
- `seen` requires the actual pair of Turn's two pieces in a unique rotation.
  `anywhere` applies Turn at every position. `shift` moves each Extend cut one
  letter later in the initial unit, wrapping to the first internal gap.
- `close` uses only the second kind of evidence in Extend, dropping all role
  conditions. Any two first units count toward support. `frequent` uses the 42
  most common initial units in statements for A and 38 in questions for H.
  `positions` uses those same alternatives in Nested.
- [Two more controls](controls.py) use the Nested procedure. `no_tail` accepts
  any reversal of prefixes, allowing different tails. For each reversal take the
  smaller of the two prefix counts. Sum this support by A. Retain the top 42
  with multiple H, then use the same counts for the 38 strongest H with those A.
  `prior` takes only movements already found by the writer with initial cuts.
  Concatenate the letters of each opening it accepts.
- `mirror` reverses the list of inferred unit lengths within each row, retaining
  all letters in order. `four` divides every four letters.
- `raw` swaps the longest prefix seen exchanging in a unique rotation, breaking
  ties by support then alphabetical output. It produces no internal spaces. The
  other controls use Extend. `swap` exchanges the first two units, `literal`
  transfers witnessed prefix replacements, `move` tries only movement and
  `plain` omits the second search for spelling changes.

## How to check the answers

The [original](../questions/README.md) and [new](writers.tsv) response digests
are SHA-256 over case-folded, space-separated tokens including End, with `-` for
a declined request. We saved the ID and the digests of the agreed projected
words and joined letters, including End in both, for [development](dev.tsv),
[test](test.tsv), [joined and unfamiliar openings](fresh.tsv),
[transfer](transfer.tsv) and [the new comparison](separate.tsv). Both declines
are `-` and disagreements `*`. Development has one reading per request. All
others have two.

[panels.py](panels.py) checked every original response against its saved digest
before projection. It produced the projected digests from local reading sheets.
The original inputs and answers stay out of the repository. Replaying the
[scores](scores.tsv) needs the projected digests only. A new review can use the
`sample` command to reproduce the new sheets. Use the same
[instructions](../questions/guidelines.txt), append `-a` and `-b` before the
extension for the two answer files under `readers/`, and in a separate checkout
run `sample --collect` then `panels separate` as modules. This replaces that
panel's recorded answers.

[score.py](score.py) counts requests (`all`), all answers offered, agreed
changes and attempts on them, joint declines and proposals on those
(`false_offer`). For both full letters and full words it counts exact hits,
gains over `compared_to` and losses. Rows within each direction compare with
`inferred`. The five groups of `separate` also have pooled counts with their
respective planned comparisons. [summarize.py](summarize.py) verifies the sample
groups, combines the tables and gives exploratory
[weighted counts](weighted.tsv). [audit.py](audit.py) checks reference cuts in
training pairs, attribution, repeated spellings and transfer.

[Main findings](README.md) · [Writing results](writing.md)
