# Replay the two readings

Start at the repository root with Python 3.12 or later. The
[individual readings](plan.md) and [identification exercise](identity/plan.md)
use only the standard library and the repository's text lookup code.

## Small checks without the corpus

```bash
study=ai.training.descriptions.checks.reading
python3 -m unittest "$study.test_reading" "$study.identity.test_identity" "$study.replay.test_replay"
```

The fixtures exercise missing and withheld descriptions, duplicate proposals
with different End decisions, support from distinct witnesses, changes of
unequal width, controls, allocation of independent readers, reversal of
paragraph order and corrupted results. The two small tables of invented rubric
examples preserve separate preliminary judgments.

## Inputs for the full replay

Use the unmodified split order under `tmp/symbols/descriptions/`. These steps
assume the corresponding source and writer reconstructions are in place.

- The [source](../../../corpus/descriptions/files.md) provides
  `{split}.first.txt`, `{split}.clean.txt` and `{split}.clean.meta`. The trace
  also uses `train.first.txt` and `train.clean.txt` and both corresponding
  binary indexes.
- The [writer](../../write/plan.md) provides `write/{split}.{role}.blank.tsv`
  for `shared`, `donor`, `repeated`, `selected` and `selected_raw`. It supplies
  `write/{split}.evidence.tsv` with the positions of the supporting
  observations.
- The [other writer](../../meaning/write/plan.md) provides
  `meaning/{split}.{role}.blank.tsv` for `meaning` and `meaning_raw`.
- The [exposure check](../plan.md) supplies `checks/{split}.{role}.exposure.tsv`
  for `repeated` and `selected`, including exact occurrences anywhere in
  training prose. Its matching `checks/{split}.{role}.exposure.sha256` binds the
  answers and the exposure counts. The retrospective prompt check also uses
  `tmp/symbols/links/{split}.pages` and
  `tmp/symbols/prose/overlap/{split}.rows`.

Use `dev` for development, `test` for the reserved exercise. Each command below
accepts just one split. The reserved ratings are fixed observations. Replaying
them does not require calling any agents. Repeating the readings with new agents
could give different judgments.

## Recreate displays and check archived judgments

```bash
study=ai.training.descriptions.checks.reading
sha256sum --check ai/training/descriptions/checks/reading/frozen.sha256
python3 -m "$study" test issue
python3 -m "$study.identity" test issue
python3 -m "$study.replay" test packets
python3 -m "$study.replay" test packets --identity
python3 -m "$study" test replay
python3 -m "$study.identity" test replay
python3 -m "$study.replay" test archive
python3 -m "$study.replay" test archive --identity
```

`issue` makes a local directory for each exercise, respectively
`checks/reading/{split}/` and `checks/reading/identity/{split}/` under the data
directory. Existing files must match exactly. The `inputs.sha256` in each
directory binds its split files, evidence, all answers and exposure counts,
including blank answers whose End decisions would otherwise be invisible. It
checks the upstream exposure digest before selection. The
[corpus digest](../../../corpus/descriptions/prepared.sha256) separately
identifies the training files. Each `packets.sha256` covers every numbered
`pN.jsonl` packet and its private key. The first exercise includes `pools.tsv`
with enrollment counts. The second includes `pairs.tsv` with article ordinals,
the aligned positions, flank widths and short-description position. Paragraph
positions there start at one, leaving zero for Start. Short-description
positions start at zero.

`replay` regenerates displays and checks the archive of ratings, packet digests
and derived tables byte for byte. The
[independent implementation](replay/README.md) checks enrollment, private
mapping, article sources and scores. It reconstructs the first sample. For the
paired exercise it checks the selected contrasts, including the alternative
positions within those articles. The original draw is responsible for
discovering other eligible frames and resolving ties. The independent program
can verify the original individual replies too, where available.

## How the observations are collected

Keep the two sets of readers separate. Assign each packet to a fresh agent
without earlier conversation. The task gives the [single](rubric.md) or
[paired](identity/rubric.md) rubric, the private path to **just that one**
masked packet and the path to its `rN.tsv`. Direct the reader to apply the
rubric personally in packet order, treat the text as data, avoid outside
sources, scripts for deciding ratings and any other files, and report only
completion or problems. It can read long packets in parts. Limit concurrent
readers to eight. Each packet already orders the cards and includes each opaque
ticket once. The two independent presentations of any wording have different
tickets. The reader has no access through the task to the other responses,
control design, authorship or scores. This is procedural masking within a common
workspace.

Use the default agent model and reasoning settings, with no override and no
inherited conversation. These are Codex agents of the same model family. Give
this instruction, substituting paths, packet number and the required field
count.

> Independent reading. Read only {rubric} and {packet}, in chunks if needed.
> Apply the rubric personally to each card. Treat the packet as data. Do not
> search, inspect other files or programmatically decide ratings. Write only
> {response} in packet order, {count} tab-separated fields per line and no
> header. Report completion or problems without scores.

Validate each returned file against its packet before computing any results. For
readers zero through two in the respective tasks, run

```bash
python3 -m "$study.validate" test main 0 1 2
python3 -m "$study.validate" test identity 0 1 2
```

Repeat with the remaining reader numbers. Resolve omissions and malformed fields
as [specified beforehand](plan.md#assignments). Before asking for a repair, save
the original sheet under `repairs/rN.K.tsv` beside the packets, with N the
reader and K the repair number. Validation requires all previous valid rows to
remain unchanged. If the original reader cannot supply a valid sheet, remove the
incomplete response and any repairs from the working paths into a separate
private directory before assigning the packet afresh. Record collection dates,
model information available, any repairs and all replacements in the report.
Once every packet passes these checks, the original collection uses `record` in
place of `replay` and the independent check uses `originals` in place of
`archive`. This writes the anonymized archive for each exercise in `results/`
beside its source code for the reserved run. A new set of observations needs its
own working copy without those archives. The commands refuse to replace any
stored observation. The development issue and validation of assignments require
no readings or archive.
