# Running the dialogue study

Use the repository root, Python 3.12 or later and a C++20 compiler named `c++`.
Follow the [speech corpus instructions](../corpus/speech/README.md) through the
full-turn index and overlap checks. They include the download and verification.
The files under `tmp/symbols/dialogue/` can then be built offline. Allow several
GiB in addition to the corpus, and about 2 GiB of working memory per process.

## Try a question

```bash
python3 -m ai.training.dialogue.pairs train
opening="My hon . friend raises an important point about social"
python3 -m ai.training.dialogue.generate --question "Will the minister support local radio stations?" --response "$opening"
python3 -m ai.training.dialogue.generate --question "Will the minister support local fire stations?" --response "$opening"
python3 -m ai.training.dialogue.generate --question "What support is available for investment in renewables?"
```

Each invocation of [generate.py](generate.py) rebuilds the C++ writer, reads the
training pairs and counts positions in the other speeches. This can take a few
minutes. The output gives six positions from Corroborated, then the evidence and
up to 16 new positions for each longer procedure. It is a reconstruction
experiment. A claim inside a generated passage has no independent factual
verification.

These are selected demonstrations made after evaluation. With exactly the same
opening, Corroborated gives `media and the risk of a` for radio and
`housing . the challenge is that` for fire. A cue can change a word while the
rest of the reply remains poorly matched. In the last example the writer chooses
`wind` nine positions ahead. Checked gives exactly the same 16 positions as in
the [subsidy example](README.md#writing-towards-y), even though the actual
request has changed.

In the evidence for a **target** or **repeated** word, read x, Y, width of the
suffix, chosen distance d, number of old placements, number of supporting cues,
integer multiple, zero-based old copy row, placements shared with x, fraction in
basis points and number of old link witnesses sharing a neighbor. In either
donor description read the two training row and Y position pairs, the length
taken from the left, width of the shared interval and whether the right donor
supported x → Y. Row and token offsets start at zero. A dash means no
activation.

## Reproduce the counts

The [plan](plan.md) and [rubric](rubric.md) were fixed on development data with
[these code digests](frozen.sha256). Unit tests include two exchanges aligning
on a later word, a recombined continuation, a displaced control, a change of
prompt order, a training permutation and an early stop.

```bash
sha256sum --quiet -c ai/training/dialogue/frozen.sha256
python3 -m unittest ai.training.dialogue.test_dialogue
python3 -m ai.training.dialogue.pairs train dev test
for part in dev test
do
  python3 -m ai.training.dialogue.generate --split "$part"
  python3 -m ai.training.dialogue.verify "$part"
  python3 -m ai.training.dialogue.steps "$part"
  python3 -m ai.training.dialogue.fresh "$part"
  python3 -m ai.training.dialogue.longer "$part"
done
sha256sum --quiet -c ai/training/dialogue/earlier.sha256
sha256sum --quiet -c ai/training/dialogue/evaluation.sha256
python3 -m ai.training.dialogue.blind test report --scores ai/training/dialogue/results/test/readings.tsv
python3 -m ai.training.dialogue.reuse
```

- [pairs.py](pairs.py) separates reference, prompt and earlier text. Only the
  training texts and one prompt at a time enter the [writer](respond.cpp).
- [tables.hpp](tables.hpp) counts exact occurrences and directed links.
  [methods.hpp](methods.hpp) constructs short paths.
  [construct.hpp](construct.hpp) adds a self-chosen later origin and two-donor
  joins. The writer receives no reference path and uses no random sampling.
- [verify.py](verify.py) independently recounts every reported Echo, Add and
  Switch activation. It checks the directed relation, position context and
  counts, plus support across the changed positions in every Checked join. It
  does not search again for a higher-ranked proposal.
- [references.py](references.py) builds the evaluation-only slices.
  [steps.py](steps.py) checks prediction order, stopping, correspondence to the
  controls and the invariance of Local under training displacement.
  [fresh.py](fresh.py) searches all older speech for exact six-position
  sequences. [longer.py](longer.py) reconstructs the old copies and both classes
  of donor joins, verifies arrival at Y, and measures verbatim reuse.
- [blind.py](blind.py) regenerates the display assignment and aggregates the
  archived independent readings. The ratings are observations, so another set of
  readers could disagree.
- [reuse.py](reuse.py) was added **after evaluation**. It uses the saved
  predictions and archived readings to follow the paths after an initial change
  of word and to identify repeated passages across questions. It makes no new
  predictions.

To repeat the reading process with new readers, run
`python3 -m ai.training.dialogue.blind test prepare`. Each
`tmp/symbols/dialogue/blind/test/pNNN.txt` contains distinct questions. Assign
one fresh reader per packet twice. Supply just the rubric and the individual
packet. Save the corresponding files with suffixes `.a.tsv` and `.b.tsv` in
place of `.txt`. Run `python3 -m ai.training.dialogue.blind test collect` and
then `python3 -m ai.training.dialogue.blind test report` to aggregate those
readings instead. Check that the packet files have not changed.

## Inspect a result

After generating the test predictions, replay the radio example, the renewables
example or the recurring point of order as follows.

```bash
python3 -m ai.training.dialogue.reuse --prefix ParlaMint-GB_2022-02-10-commons.u77 10
python3 -m ai.training.dialogue.reuse --show 5985012a7de6
python3 -m ai.training.dialogue.reuse --show c803c217f157
```

The first command takes the earlier speaker's source turn ID and k. For each
active Echo, Add and Switch decision the final field gives x, y, witness count,
dates, integer multiple, number of shared slots, suffix width, D(y), E(y) and
number of joint witnesses. The last two commands take a display code from
[the archived readings](results/test/readings.tsv). Each shows the actual
prompt, the different-word and literal goals, every graded alternative for that
prompt, and earlier questions and replies for the Old and joined passages. A
goal field named `joint` counts placement rows witnessing x → Y.

## Reading the tables

Generated tables go to `tmp/symbols/dialogue/{dev,test}/`. The tracked copies
are under `results/`. Counts overlap across groups. Within a row, denominators
always refer to prompts unless another unit is indicated.

| File in the evaluation results                                                              | Contents                                                                                                                                                                                                                                                                                                                   |
| ------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [paths.tsv](results/test/paths.tsv)                                                         | Cumulative exact counts and hits at the indicated position even after earlier errors. `rare` classifies the target at that step.                                                                                                                                                                                           |
| [paired.tsv](results/test/paired.tsv)                                                       | Next-position changes on identical prompts. `won` and `lost` compare exact hits in the two directions. `different-wins` counts distinct corrected Masses. The last two columns are the largest positive **net** contributions of any single date and respondent.                                                           |
| [activations.tsv](results/test/activations.tsv)                                             | Decisions differing from Local. `combined` requires separate witnesses, `joint` permits at least one common witness. `new-seven` checks the preceding six positions plus the chosen word. `new-six` checks all six generated positions. These classify the proposal while `won` and `lost` still score its first position. |
| [six.tsv](results/test/six.tsv)                                                             | Six spoken positions, excluding End. `visible` means repeated within Q or within the supplied opening. `unseen` means absent from all old speech. `new` also excludes visible repeats.                                                                                                                                     |
| [origins.tsv](results/test/origins.tsv)                                                     | Coverage and occurrence of a self-chosen later word. `at-others` sums hits at the ten alternative distances. `both` uses the intersection of active original and displaced prompts. For groups defined by properties of a proposed word, the exposed count is conditional on a choice with those properties.               |
| [planned.tsv](results/test/planned.tsv)                                                     | Completions where a different-word goal was available. `before` counts reference positions preceding d. `old-lead` and `old-full` count exact source reuse among available leads and nonempty continuations after removing End. `old-eight` indicates at least one contiguous run of eight old positions.                  |
| [donors.tsv](results/test/donors.tsv)                                                       | Actual two-donor joins, excluding fallbacks. Count differing positions through Y against the nearer donor aligned on Y.                                                                                                                                                                                                    |
| [readings.tsv](results/test/readings.tsv)                                                   | Two grades per distinct masked display. Codes are derived from the source turn, prefix length and displayed answer.                                                                                                                                                                                                        |
| [grades.tsv](results/test/grades.tsv)                                                       | Counts at or above each level from both readers. The final four columns count only level 4 or better. They test absence of the full passage, absence through d, at least eight words with no old eight-position run, and an actual join respectively.                                                                      |
| [agreement.tsv](results/test/agreement.tsv) and [contrasts.tsv](results/test/contrasts.tsv) | Reader agreement on distinct displays, then paired wins and losses on the same prompts at several thresholds.                                                                                                                                                                                                              |

Development counts are available with the same filenames under `results/dev/`
through the donor checks. The comparison involving the six-position Corroborated
rule was added after observing losses on fresh targets with Echo. Development
readings were a rubric check only.

### Additional descriptive checks after reading

- [changes.tsv](results/test/changes.tsv) compares both saved six-position paths
  when the first proposed position differed from Local.
- [reuse.tsv](results/test/reuse.tsv) counts distinct continuations, frequency
  of the most frequent one and prompts receiving a passage also given to a
  different folded question. The comparison pool always includes the entire
  evaluation split at that cut for that method. `new-eights` requires at least
  eight positions excluding End and no contiguous eight positions found in
  training, the question or the supplied opening. `new-and-unique` additionally
  requires that no other folded question got that exact passage. The `-detail`
  groups are restricted to grade 4 or 5 from both readers. Empty groups have no
  rows.
- [direct.tsv](results/test/direct.tsv) preserves the codes of all displays both
  readers gave a 5, with one row per method. The same display can have several
  methods. `questions` counts distinct folded questions receiving the same
  continuation, including this one.
