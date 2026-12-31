# Reproduce the reading experiments

Use Python 3.12 or later from the repository root. No Python package is
required. The live writer also needs `g++` with C++20 support. The
[worked example](demo.md) uses invented text.

```bash
python3 -m unittest ai.training.simple.reading.test_panels \
  ai.training.simple.reading.test_positions \
  ai.training.simple.reading.audit.test_replay \
  ai.training.simple.reading.verify_construction.test_replay
python3 -m ai.training.simple.reading.complete --toy
sha256sum --quiet --check ai/training/simple/reading/*.sha256
```

## Prepare the inputs

Start with the [paired introductions](../../corpus/simple/README.md) and their
[repetition checks](../../corpus/simple/plan.md). The data and local artifacts
go under `tmp/symbols/simple/`. The position and disjoint-word studies need only
that corpus. The reading panels also use the following ledgers.

| Location relative to the data root                 | Supplied by                                                                              |
| -------------------------------------------------- | ---------------------------------------------------------------------------------------- |
| `align/SPLIT.hidden.tsv` and `align/SPLIT.bag.tsv` | The [two direct searches](../align/guide.md)                                             |
| `write/ordinary.pairs`, `mobility/exchanges.tsv`   | The [paired writer](../write/procedure.md) and [observed exchanges](../mobility/plan.md) |
| `write/SPLIT.free.tsv`                             | The final free-writing run for the equal-title cohort                                    |

Use the final choices recorded in [the writer](../write/selected.txt). After
preparing the observations used by that writer,
`python3 -m ai.training.simple.write.prepare train` builds its ordinary training
pairs. For each needed writing panel, run
`python3 -m ai.training.simple.write.prepare SPLIT` and
`python3 -m ai.training.simple.write.run SPLIT` when the final outputs are not
already present. Replace `SPLIT` by the partition name.

## Recover the positions

The following commands describe a replay **after** the designs were fixed. The
original pre-release runs used only `train`, `dev` and `calibrate`. The later
runs kept the two held-out partitions separate. Run the commands sequentially. A
partial output with the suffix `.partial` is never input to a scorer.

```bash
python3 -m ai.training.simple.reading.inventory
python3 -m ai.training.simple.reading.decisions --training dev calibrate test reserve
python3 -m ai.training.simple.reading.unshared --training dev calibrate test reserve
python3 -m ai.training.simple.reading.placement training dev calibrate test reserve --verify
python3 -m ai.training.simple.reading.gaps dev calibrate test reserve
```

`inventory` publishes the selected training positions and digests of the signed
observations locally. `decisions` and `unshared` publish the individual choices.
`placement` scores them against the withheld values. `gaps` also issues and
scores choices between matched pairs of articles.

## Write through a value

Use the same paired sources and prefixes for all four live writers. Each row of
the prompt file contains only one ordinary opening, a tab, a visible Simple
opening and a newline. Keep empty openings. For each partition use one writer
process to read all its prompts.

```bash
base=tmp/symbols/simple/reading/carry
for part in dev calibrate test reserve
do
  python3 -m ai.training.simple.reading.carry "$part"
  python3 -m ai.training.simple.write.live --tokenized \
    < "$base/$part.prompts.tsv" > "$base/$part.replies.tsv"
  python3 -m ai.training.simple.reading.carry "$part" --verify
done
python3 -m ai.training.simple.reading.construct dev calibrate test reserve
python3 -m ai.training.simple.reading.construction dev calibrate test reserve --verify
python3 -m ai.training.simple.reading.competition dev calibrate test reserve
```

The first replay after calibration invoked the same compiled writer directly
with `license_near concur live` on the already tokenized, case-folded prompts.
The public script handles compilation and reads those choices from the writer's
final file. The `construct` run has a different instruction. It generates a
four-position answer ending in a four-digit source Mass. `competition` must
reproduce the original decisions before comparing the additional requirements. A
fresh replay writes intermediate decisions locally and refuses to overwrite
different previously recorded results.

## Check the reading panels

These commands reconstruct the **anonymous packets** and **score the supplied
responses**. No new reader sessions are needed to reproduce the arithmetic. Use
`--pilot` with `panels` on development partitions only to check an available
initial writer version. Its files live under `reading/provisional/`.

```bash
for part in dev calibrate test reserve
do
  python3 -m ai.training.simple.reading.panels "$part" relation writing number balanced
done

for part in test reserve
do
  python3 -m ai.training.simple.reading.judgments "$part" relation writing number balanced --verify
  python3 -m ai.training.simple.reading.exposure "$part" relation writing number balanced --verify
  python3 -m ai.training.simple.reading.audit.replay "$part" --released
done
```

`panels` checks whether a supplementary panel is required and omits inapplicable
tasks. The generated `assignment.tsv` under each local packet directory links
reader tickets to articles and methods. Its published digest and the separate
packet digests allow a check without putting the passages into the repository.
The [reader procedure](readers.py) stages an opaque request per reader during
original data collection. No reply can be regenerated by a deterministic
formula. The original letters and their checksums are the evidence for these
judgments.

`judgments` rebuilds the display assignments, verifies their hashes and
validates each coded response before calculating rates. `exposure` inspects the
repetition records and looks for full continuations in earlier training
openings. In `--verify` mode the scorers require exact equality with the
published tables. Review the [column definitions](methods.md) and the
[additional audit](audit/README.md).

The [different-title transfer](transfer/README.md) has a separate protocol, test
suite and two-script checksum. Its results are additional comparisons and leave
the reading samples unchanged.

## Independent checks

Independent implementations check the [placement decisions](verify/README.md),
[Collection choices](verify_construction/README.md) and
[packet assignments](audit/README.md). The partner check additionally shows how
often the decision was possible by exclusion, even when one account had no words
remaining. These checks use the same corpus and committed definitions. Agreement
between implementations tests the arithmetic and sampling, separate from whether
the study measures the intended construct.

## Inspect one article

The [local inspector](article.py) prints the relevant Wikipedia contributor
links, visible words and choices for one article. The number controls include
deliberately edited versions. A link identifies the contributors to the original
material. It does not attribute an edited claim to them. Follow the
[corpus attribution instructions](../../corpus/simple/README.md) when reusing
any source passage. Article numbers are zero-based in each original partition
and title cohort. These development examples need the local corpus and the
indicated ledgers.

```bash
python3 -m ai.training.simple.reading.article dev positions 8
python3 -m ai.training.simple.reading.article dev masked 8
python3 -m ai.training.simple.reading.article dev collections 8
```

For a reading panel, first list the codes and article indices. Then supply one
index to see exactly what each pair judged. The corresponding method names are
revealed only in this reporting step. For the other title cohort, add
`--cohort different`.

```bash
python3 -m ai.training.simple.reading.article test writing
python3 -m ai.training.simple.reading.article test relation
```

The [invented rubric check](practice.md) is distinct from the corpus panels.
Verify its expected flags and recorded answers with
`python3 -m ai.training.simple.reading.practice verify`.
