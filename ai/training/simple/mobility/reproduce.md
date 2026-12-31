# Run the interval experiments

Use Python 3.12 or newer, a little-endian machine and g++ with C++20. The
adapters use the Python standard library. The training texts and all article
ledgers stay under `tmp/symbols/simple/`. The scripts below expect the
repository root as working directory. The working directory for these particular
experiments is `tmp/symbols/simple/mobility/`.

## Train from the paired introductions

Prepare the [two cohorts](../../corpus/simple/README.md). The first training
command below is sufficient for the complete paired table and all three
controls. The command for the small terminal editor uses only its result, the
reciprocal screen and the ordinary training introductions.

```sh
python3 -m ai.training.simple.mobility.train --method paired --method swapped --method skip1 --method skip3
python3 -m ai.training.simple.mobility.strong
python3 -m ai.training.simple.mobility.edit "Edrinval is a village in northern France." --all
```

The passage is invented. Output is tokenized and case-folded. Even a strong vote
is about another wording. A proposed change can alter a fact.

`train.py` writes the ordinary and Simple tokens as local IDs in order of first
occurrence to `rows`, with the original foldings and alphabetic flags in
`words`. Each line of `exchanges.tsv` gives X, Y, the publication round and the
number of supporting subjects at publication. The fields within X and Y are
space-separated. `weak.tsv` lowers the publication count to two.
`observations.tsv` keeps candidates reaching two pages with cumulative count and
two neighbor-variation flags at each round. `records.tsv` keeps one earliest
observation of each candidate on each page. `witnesses.tsv` indexes every
supporting page for published X and Y through the third pass, including any
later support. The additional paths to a single witness live in `ancestry.tsv`.
The tables of permitted earlier origins live in `origins.tsv`. All positions and
article indexes start at zero.

See the [separate reconstruction](check/README.md) and
[intervention replay](check/causal/README.md) for independent checks of every
published exchange and every wholly new third-round proposal. See also the
[continuation checks](transfer/README.md) for separate readers, controls and
interactive examples using the learned table.

## Prepare rival and independent checks

Reconstruct the [ordinary article assignments](../align/direct.md) using only
the training split. Produce the alternative tables and measure their support on
the original and the switched assignments.

```sh
python3 -m ai.training.simple.align.prepare train
python3 -m ai.training.simple.align.ledger train
python3 -m ai.training.simple.align.score train

for mode in mutual matched strict matched-strict hidden matched-hidden wrong
do
  python3 -m ai.training.simple.mobility.train --pairs "$mode"
done
python3 -m ai.training.simple.mobility.recovery
python3 -m ai.training.simple.mobility.corroborate --extras
python3 -m ai.training.simple.mobility.prefer
python3 -m ai.training.simple.mobility.shared
python3 -m ai.training.simple.mobility.words prepare
sha256sum --check ai/training/simple/mobility/lexical-questions.sha256
```

The paired dictionary is sufficient for the main study. These extra steps also
supply the comparison procedures used by the full editor driver. This stage uses
the complete ordinary and Simple texts for training only. Hidden pairing
restricts the words for finding counterparts, then reveals the full training
introductions for learning.

## Make forecasts before scoring

First issue every ordinary-only decision. The `issue` step constructs and hashes
the compact ballots of all eligible placements. It emits the proposed changes
and articles, integrates the publication witnesses and makes the separate
rival-choice forecasts. It does not open the second account of a new subject.
Each `score` step first verifies the relevant hashes. Score partitions
separately.

```sh
for part in calibrate dev reserve test
do
  python3 -m ai.training.simple.mobility.run issue "$part"
  python3 -m ai.training.simple.mobility.run issue "$part" --different
done

python3 -m ai.training.simple.mobility.blind.panel
python3 -m ai.training.simple.mobility.blind.assess
python3 -m ai.training.simple.mobility.blind.editors.panel reserve
python3 -m ai.training.simple.mobility.blind.editors.assess

for part in calibrate dev reserve test
do
  python3 -m ai.training.simple.mobility.run audit "$part"
  python3 -m ai.training.simple.mobility.run audit "$part" --different
  python3 -m ai.training.simple.mobility.run score "$part"
  python3 -m ai.training.simple.mobility.run score "$part" --different
done
```

These commands reproduce final decisions. The actual development sequence used
calibration and development to refine the questions before freezing the new
choices. The blind commands verify supplied readings, which can vary with a new
group of readers.

In `claims/`, a primary ballot in `*.claims` is a sequence of little-endian
four-byte unsigned integers. It starts with the exchange row, article row and
position. Then each of the [eleven procedures](positions.py) has five fields,
the agreement depth and the four outcome counts. In `*.rivals.bin` the first
three fields are the same. The six [common-population procedures](rivals.py)
have three fields each, Y alone, X absent, and count of articles. Use `claims()`
and `ballots()` in those two modules to stream the records.

The two headerless files `*.majority.tsv` and `*.local.tsv` report
[inputs for the other writer](measuring.md). Inspect the selected edits in
`*.actions/`, literal-screen decisions in `*.local/` and touching changes in
`*.touching/`. The latter two have their own scoring outputs. The rest of the
application tables are in `*.scores/`. The second cohort has the same structure
under `claims/different/`.

## Independent lexical evidence and published summaries

Prepare the [dictionary index](../../corpus/entries/README.md) and the
[direct marker file](../../corpus/entries/markup/README.md). Neither is needed
by the editor. The lookup checks that the training tables and requested pairings
still agree with their earlier hashes.

```sh
python3 -m ai.training.simple.mobility.words read
python3 -m ai.training.simple.mobility.lexical
python3 -m ai.training.simple.mobility.snapshot --training calibrate dev reserve test
```

The [snapshot](snapshot.py) retains raw integer counts for the main questions
and selected controls in [results](results/README.md). Per-article and
unabridged tables stay in the local working directory. The decision ledgers for
the larger partition can occupy hundreds of megabytes apiece. Run a single named
split at a time to limit peak memory.

## Tests without the corpus

```sh
python3 -m unittest discover -s ai/training/simple/mobility -p 'test_*.py'
python3 -m unittest discover -s ai/training/simple/mobility/check -p 'test_*.py'
python3 -m unittest discover -s ai/training/simple/mobility/check/causal -p 'test_*.py'
python3 -m unittest discover -s ai/training/simple/mobility/transfer -p 'test_*.py'
```
