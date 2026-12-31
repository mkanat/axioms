# Does the writing keep its meaning?

An answer can differ from the author yet continue the subject. It can also read
smoothly while introducing an unsupported date, switching to someone else, or
borrowing a true fact about the wrong subject. This experiment uses independent
blind readings of the [free continuations](../plan.md) of held-out English
Wikipedia articles.

The [plan](plan.md) fixes samples, two horizons, the main comparisons and the
limits on interpretation. The [pre-test supplement](control.md) records one
change to the control sampling after the pilot, extra descriptive counts and the
reading procedure. [Reader instructions](rubric.md) define flow, connection,
evidence and repetition. The [source paper](../../../../symbols.md) asks whether
observed positions of Masses can tell us more about their Meaning. The readers
assess that possibility only after the writers have finished.

## Reproduction

Use Python 3.12 or later from the repository root. The corresponding
[article and spelling files](../../files.md), literal, overlap, returns,
combined and live tables, and [issued free drafts](../run.py) must already
exist. The optional source join additionally needs the
[passage scan](../sources/). All local results below use
`tmp/symbols/prose/free/reading/` followed by the mode name.

```bash
sha256sum -c ai/training/prose/free/reading/design.sha256
sha256sum -c ai/training/prose/free/reading/before.sha256
python3 -m unittest ai.training.prose.free.reading.test_reading
python3 -m ai.training.prose.free.reading.run pilot prepare
python3 -m ai.training.prose.free.reading.run dev prepare
```

For a new round `prepare` generates `packets/`, `manifest.tsv` and the separate
`assignment.tsv`. Each agent reads a single file in `packets/` and writes its
matching `answers/` file. `status` checks only completeness and syntax.
`collect` requires every rating before revealing comparisons. The archive begins
with the assignment hash and has one subsequent line per packet with its name,
SHA-256 and the grades in exactly the order presented, including checks. The
`score` action regenerates everything from the issued ledgers and verifies both
sets of hashes against the retained archive. The packets themselves contain
original prose and are kept outside version control.

## Count tables

- `pools.tsv` gives article counts at each selection step. `matches.tsv` reports
  matched negative control suffix widths. Zero means no donor.
- `readings.tsv` identifies every use of a grade. `agreement.tsv` and
  `confusion.tsv` count each distinct display once. `checks.tsv` reports the
  hidden controls separately.
- `scores.tsv` gives per-writer counts. `flow`, `compatible` and `topic` require
  both readers, with `topic` requiring a specific connection. `_any` flags a
  feature marked by either reader. `_both` requires the same feature from both.
  The two readers can name different harms. `reader_a`, `reader_b` and `either`
  count usable answers by reading assignment. `usable`, `specific` and
  `supported` are nested joint counts. `specific_U` counts specific answers with
  at least one unsupported-addition grade.
- `paired.tsv` counts the same articles with the named feature on A only, B
  only, both or neither. For repetition, unsupported additions and contradiction
  a higher count means more reported problems. `sustained.tsv` counts usability
  at six, at 36 and in both views. Losses of flow or topic, contradiction,
  repetition and abstention are counted in the set initially usable. These
  causes can overlap.
- `author.tsv` compares joint judgments to exact author agreement, including an
  early End. `interaction.tsv` gives the four readings and the within-article
  sign of matched minus mismatched counts. `sources.tsv` adds the optional exact
  passage checks. A source of `article` means an intact match in a supplied
  earlier paragraph or in the supplied part of this one. `both` means the answer
  also has a training witness.
