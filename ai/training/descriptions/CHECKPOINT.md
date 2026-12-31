# English description experiments

The [study map](README.md) lists the questions and inputs. Scratch artifacts
named below are relative to `tmp/symbols/descriptions/` at the repository root.
Preserve their request order, indexes, ledgers, and digests. The linked
protocols govern separate releases and sealing.

## Paired data and order

- [Corpus preparation commands](../corpus/descriptions/README.md#reproduce)
  cover entity metadata, cleaned rows, source verification, overlap, and
  quality. Train and development audit, clean, and quality summaries are in
  [results](../corpus/descriptions/results/). The source has 6,263,048 complete
  cleaned training pairs. See [field layouts](../corpus/descriptions/files.md)
  and [copying bounds](../corpus/descriptions/bounds.md). The projection for
  paragraph-only writing precedes complete release.
- [Word order](order/README.md) and its [commands](order/reproduce.md) use all
  short words as an unordered multiset and their prose positions. Preserve
  `order/dev*` and `order/development-314/`. Follow preparation, projection,
  writing, invariants, and scoring in the guide.
- [Deletion](order/delete/README.md) also asks for the missing word.
  `order/delete/dev.complete.log` records 121,626 distinct ordering questions.
  Keep ordinary and full development score, words, and pairs tables plus the
  contrast receipts. Follow [changed origins](order/delete/changes.md),
  [word controls](order/delete/words.md),
  [paired comparison](order/delete/pairs.md), and
  [renaming](order/delete/aliases/plan.md) for the separate stages.

## Writing and witnesses

- [Writing commands](write/reproduce.md) cover blank and prefix replies,
  scaling, [iteration](write/again/plan.md), [breadth](write/breadth/plan.md),
  [direction](write/direction/plan.md), and
  [candidate availability](write/support/plan.md). Keep `write/index/` and
  `write/dev*.log`. The [development selections](write/studies.md#selection)
  were `linked_positions` at Start and `tail` after a supplied opening. Seal all
  blank replies before issuing prefixes, then seal replies before scoring.
- [Handoff witnesses](write/direction/handoffs.md),
  [two-source composition](write/combine/plan.md), and
  [all-source extent](write/extent/plan.md) address separate witness questions.
  Composition has a writer and backward certifier in the command guide. Extent
  records the proposed full search and witness-set verification.
- [Independent verification commands](write/verify/README.md#reproduction) cover
  direct, raw, full, indexed, coordinate, and broader vote checks.
  `write/verify/full-dev.log` ends with agreement on retained positions,
  placements, and replies.

## Meaning and dictionary

- [Discovery and replay commands](meaning/reproduce.md) cover changed origins,
  discovery, and [lineage](meaning/lineage/plan.md). Keep
  `meaning/{train,dev,lineage}/` and discovery and development logs.
  [Writing](meaning/write/plan.md) uses two discovery ratios. Development blank
  artifacts exist under `meaning/write/dev/dev.blank/`, with separate
  `meaning/cycle/dev/` choices and `meaning/intervals/dev/` tables.
- In the replay guide, issue and seal blank replies, including
  [admission](meaning/write/admission.md) and
  [reading back](meaning/cycle/plan.md), then issue and seal prefixes, then
  issue [reverse intervals](meaning/intervals/plan.md) after description
  release. Evaluate after the corresponding seals.
- [Dictionary and reader checks](meaning/checks/README.md) have
  [commands](meaning/checks/reproduce.md) to fix comparisons, collect judgments,
  and score locked samples. Preserve packets, answer directories, comparisons,
  and sample digest in `meaning/checks/`. The
  [selection record](meaning/checks/selection.md) documents denominators.
  Separate plans cover [alternatives](meaning/checks/alternatives.md),
  [inventory](meaning/checks/inventory.md),
  [passage use](meaning/checks/context.md),
  [actual wording](meaning/checks/named.md), and
  [fresh alignments](meaning/checks/holdout.md).

## Controls and reading

- [Controls and exposure commands](checks/reproduce.md) cover matched ledgers,
  new combinations, altered prompts, and
  [self-resumption](checks/resume/README.md). Keep `checks/dev*.log`,
  `checks/move/`, and `checks/resume/`. Original wordwise resumption matched
  complete replies on 63,833 paired development pages. Follow the
  [move](checks/move/plan.md), [competition](checks/move/competition.md), and
  [double change](checks/move/two.md) plans separately.
- [Blind reading commands](checks/reading/run.md) cover the single-paragraph and
  [paired identity](checks/reading/identity/plan.md) studies. Scratch contains
  rehearsal trials, identity pilots, and replay helpers.
  [Independent replay](checks/reading/replay/README.md#running-the-checks)
  validates packets first, then archived or original readings after judgments
  are recorded.

## Expansion

[Expansion handoff](expand/CHECKPOINT.md) lists unfinished development runs by
cut, agreement rescoring, new combinations, [slot checks](expand/slots/plan.md),
freshness, and record. Keep `expand/` development ledgers and shared indexes.
The handoff records the first two reading panels as complete and the
[third panel](expand/passages/plan.md) as needing fresh readers. The final
return idea was never added. Generate the pending seal before release, run the
fictional missing and challenge checks after freezing, and use the split
commands in [reproduction](expand/reproduce.md) after both releases.
