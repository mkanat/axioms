# English inquiries checkpoint

The [common schema](schema.md) records the split, issuance and scoring protocol.
The [corpus preparer](../corpus/inquiries/prepare.py) takes a split and an
optional `--answers`. Local projections and ledgers live under
`tmp/symbols/inquiries/`. Preserve their order and manifests. The commands below
use `python3 -m ai.training.inquiries.<module>` from the repository root, with
the listed arguments. Later comparisons follow the freeze and release order in
the schema.

- **Positions.** The [plan](positions/plan.md) compares signed placement with
  form, literal, positional and reflection controls. Development output
  (`tmp/symbols/inquiries/positions/dev/`) includes the written manifest,
  inventory and choices, with 23 method ledgers. Start from
  [`positions.run dev`](positions/run.py) for issuance and
  [the common scorer](score.py) for scoring a folder and split, with repeated
  `--pair METHOD BASELINE` for paired comparisons. Score the written ledgers and
  compare the planned controls.
- **Move.** The [plan](move/plan.md) and [checks](move/checks.md) compare
  directional alignment and placements. Development output
  (`tmp/symbols/inquiries/move/dev/`) contains the 20 ledgers, trace and
  training summary, plus scored outcomes, pairs and article tables. The entry
  points are [`move.run dev`](move/run.py) and
  [`move.evaluate dev`](move/evaluate.py). Keep the existing comparisons and
  carry them forward under the freeze.
- **Respond.** The [plan](respond/plan.md) and [method](respond/method.md) cover
  statement writing and reading back. Development output
  (`tmp/symbols/inquiries/respond/dev/`) has the observation inventory and eight
  statement ledgers sealed by `written.sha256`.
  [`respond.run dev`](respond/run.py) issues those decisions and `--score`
  scores them. The separate [`respond.reply dev`](respond/reply.py) issues short
  replies and its `--score` scores them. Finish statement scoring and short
  reply issuance and scoring.
- **Reciprocal.** The [plan](reciprocal/plan.md) tests whether a proposed answer
  helps recover its question. Development output
  (`tmp/symbols/inquiries/reciprocal/dev/`) has counts, issued and scored
  manifests, outcomes, pairs and article tables, and a reported manifest
  covering the conditions table. Keep the forward comparison and use
  [`reciprocal.run dev`](reciprocal/run.py) and
  [`reciprocal.report dev`](reciprocal/report.py) as the issuance and reporting
  entry points for later comparisons. The forward inventory is built with
  [`reciprocal.rows`](reciprocal/rows.py).
- **Silence.** The [plan](silence/plan.md) compares evidence for withholding an
  answer. Development output (`tmp/symbols/inquiries/silence/dev/`) includes
  evidence and checks, the filtered move ledgers, and permission, comparison and
  balance tables. [`silence.issue dev`](silence/issue.py) accepts repeated
  `--filter` options. [`silence.report dev`](silence/report.py) accepts repeated
  `--writer` options. Preserve the move comparison and complete any other writer
  comparisons required by the plan before later splits.
- **Checks.** The [plan](checks/plan.md) covers independent reconstruction and
  same-paragraph question pairs. The local audit
  (`tmp/symbols/inquiries/checks/`) contains the training example table and
  development request table. Continue with
  [`checks.source dev`](checks/source.py), which takes `--gold` for the
  reference audit, [`checks.placements dev`](checks/placements.py) with optional
  `--step`, and [`checks.recount dev FOLDER...`](checks/recount.py) as writer
  ledgers become available.
- **Changes.** The [plan](changes/plan.md) and [row design](changes/rows.md)
  cover natural and controlled changes. The early log
  (`tmp/symbols/inquiries/changes/early.log`) records issuance and replay for
  rows, respond and move on both `dev` and `written`. Reply counts respectively
  are 2,106, 468 and 702 on development, and 189, 42 and 63 on written.
  [`changes.inputs`](changes/inputs.py) takes the split and
  [`changes.publish`](changes/publish.py) takes the split with optional
  `--group` and `--only {issue,replay,archive}`. Use `--only archive` to seal
  each whole split from its existing replay manifests, then finish blind checks
  and the planned change, retention and withholding comparisons.
- **Lexicon.** The training log (`tmp/symbols/inquiries/lexicon/train.log`)
  records the training inventories from
  [`lexicon.discover`](lexicon/discover.py). The
  [reading plan](lexicon/readings.md), [rubric](lexicon/judge.md) and
  [sample amendment](lexicon/sample.md) specify two judgments on 401 pairs. The
  local reader returns (`tmp/symbols/inquiries/lexicon/readings/answers/`)
  contain first readings `a00` through `a02` and `c00` through `c03`, plus
  second reading `d00`. Complete `d01` through `d06` in the existing packets
  (`tmp/symbols/inquiries/lexicon/readings/packets/`), then use
  [`lexicon.sample check` and `save`](lexicon/sample.py). The separate
  [writing trial](lexicon/writer.md) still needs development writing and
  evaluation under the [answer plan](lexicon/plan.md).
