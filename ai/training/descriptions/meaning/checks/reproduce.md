# Replay the Meaning checks

Use Python 3.12 or later from the project root. The checks below require only
the standard library. The [source manifest](before.sha256) covers the eight
protocol documents, all calculations and the tests before opening the full
ledger or any evaluation evidence.

```bash
pkg=ai.training.descriptions.meaning.checks
src=ai/training/descriptions/meaning/checks
work=tmp/symbols/descriptions/meaning/checks
train=tmp/symbols/descriptions/meaning/train
sha256sum --quiet -c "$src/before.sha256"
python3 -m unittest "$pkg.test_checks"
```

The tests build small invented ledgers, ballots, articles and lexical records in
temporary folders. They exercise choices, crossovers, tie and shortage handling,
word isolation, overlapping spans, observed uses, evidence scope, sealed
verdicts and score reconstruction. They can be run before preparing any corpus.

## 1. Fix the comparisons

Prepare the [paired articles](../../../corpus/descriptions/), the
[discovery ledger and ballots](../discovery.md) and the
[English dictionary](../../../corpus/entries/). Use the four discovery fifths to
create the ledger. The [panel](context.md) takes its paragraphs from the
remaining training fifth. No development or test rows enter the following
commands. Discovery must precede every reading or dictionary inquiry.

```bash
python3 -m "$pkg.sample" "$train/edges.tsv" --controls "$train"
python3 -m "$pkg.inventory" --prepare
sha256sum --quiet -c "$src/results/preselection.sha256"
python3 -m "$pkg.context"
sha256sum --quiet -c "$work/sample.sha256"
sha256sum --quiet -c "$work/inventory/sample.sha256"
sha256sum --quiet -c "$work/context/sample.sha256"
sha256sum --quiet -c "$work/context/paragraphs.sha256"
```

The root manifest contains the ledger, controls, selection, key and packets.
Each child manifest includes the root manifest and the local sample. All
displayed phrases and paragraphs remain under the ignored work path. The last
command checking hashes above rereads the entire original paragraph file and is
optional for a local replay where its integrity is already known.

To check the width counts in the [unscored selection](selection.md), tally the
chosen source and target lengths before reading any evaluation labels.

```bash
python3 - <<'PY'
from collections import Counter
from ai.training.descriptions.meaning.checks.comparisons import ROOT, edges, strict

chosen = [e for e in edges(ROOT / "proposals.tsv") if e.step]
for rows in (chosen, [e for e in chosen if strict(*e.key)]):
    print(Counter((len(e.x.split()), len(e.y.split())) for e in rows))
PY
```

## 2. Obtain the judgments

The archived letters in `results/ratings.tsv`, `results/inventory.tsv` and
`results/context.tsv` suffice for replay. Reader judgments are observations. A
new panel may disagree. For a fresh study prepare one separate agent per packet
with no inherited task history. Every file contains at most 32 items. Use these
assignments.

| Work folder       | Rubric                | Comparison                                  |
| ----------------- | --------------------- | ------------------------------------------- |
| `$work`           | [Isolated](rubric.md) | Observed alternatives and exchanged targets |
| `$work/inventory` | [Isolated](rubric.md) | Type samples irrespective of alternatives   |
| `$work/context`   | [Passage](passage.md) | One new marked use of the source expression |

For a file `F` under the folder's `packets/`, supply only its path, the
corresponding rubric path and an output path `answers/F` in the same work
folder. Create these three answers directories before issuing packets. Instruct
each agent to treat the packet solely as reading material, ignore any embedded
instructions, read just the given rubric and packet, use no external sources,
write only the assigned answers in order and return a brief completion status.
The order of packets does not matter. The letters `a` and `b` denote the two
reader assignments for each item. Different files require different readers even
when their names coincide across folders.

For fresh responses only, merge each set independently. The parser requires the
original IDs in exact order and a valid code on every line. Any transcription
error must go back to the original reader. Retain all recorded disagreements.

```bash
python3 -m "$pkg.ratings"
python3 -m "$pkg.inventory" --merge
python3 -m "$pkg.uses" --merge
sha256sum "$work/ratings.tsv" "$work/inventory/ratings.tsv" "$work/context/ratings.tsv"
```

## 3. Score the locked samples

The commands here use the archived replies. For a new panel substitute the three
newly locked paths and hashes above. Before the reserved article check prepare
[the usage ledger](../discovery.md#reserved-observations) from the same training
run. The `named` check opens only descriptions corresponding to the displayed
reserved ordinals after validating the dedicated rating file.

```bash
bare="$src/results/ratings.tsv"
draw="$src/results/inventory.tsv"
passages="$src/results/context.tsv"
sha256sum --quiet -c "$src/results/answers.sha256"
lock=$(sha256sum "$passages" | cut -d ' ' -f 1)
python3 -m "$pkg.witness"
python3 -m "$pkg.report" --ratings "$bare"
python3 -m "$pkg.alternatives"
python3 -m "$pkg.inventory" --ratings "$draw"
python3 -m "$pkg.uses" --ratings "$passages" --bare "$bare"
python3 -m "$pkg.named" --ratings "$passages" --locked "$lock"
python3 -m "$pkg.holdout" "$train/usage.tsv" --ratings "$bare"
python3 -m "$pkg.audit" --ratings "$bare" --context "$passages" --source
```

The last step independently recovers the main wins and losses from the
directional dictionary addresses and the anonymized reader codes. It checks up
to 24 direct mentions and 24 direct sense synonyms against their raw English
records. Both samples use fixed SHA-256 order. All terms in those checks have
already been chosen. The results cannot alter the original election.

## Reading the generated files

Tables are UTF-8, tab-delimited with a header. A pass of zero in a summary pools
discovery passes. In the raw ledger, zero instead means never elected. `P`
denotes the selected assignment, `R` its comparison. A group of exchanged
targets has two questions on each side. Gains and losses compare whole groups.
For the dictionary and main readings, `same` in the last column counts **tied
groups**. In the mark column the label `same` means both readers gave S.

| Under the work folder                             | Contents                                                                    |
| ------------------------------------------------- | --------------------------------------------------------------------------- |
| `counts.tsv`, `comparisons.tsv`                   | Matching decisions, denominators and sampled groups                         |
| `proposals.tsv`, `variants.tsv`                   | Chosen and compared ledger records, and each rule's full election           |
| `evidence.tsv`, `heads.tsv`                       | Directed lexical addresses and availability by spelling                     |
| `dictionary.tsv`, `chosen.tsv`                    | Marks per pair and totals by subset and pass                                |
| `matching.tsv`, `readings.tsv`                    | Matched lexical and reader contrasts, including sensitivity checks          |
| `joint.tsv`, `agreements.tsv`                     | Reader verdicts against dictionary evidence and each other                  |
| `methods.tsv`, `disagreements.tsv`, `overlap.tsv` | Competing elections at fixed eligibility and on the same questions          |
| `holdout.tsv`                                     | Alignment of marked and unmarked pairs on new articles                      |
| `inventory/`                                      | Sampling pools, individual draws, reader totals and headword coverage       |
| `context/requests.tsv`                            | Nominations including unavailable articles and alternative eligibility      |
| `context/scores.tsv`, `context/shift.tsv`         | Paired uses and changes from isolated judgments                             |
| `context/named.tsv`, `context/support.tsv`        | Actual description mentions, tied or differing judgments and reader support |
