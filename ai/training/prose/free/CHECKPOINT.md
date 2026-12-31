# Free prose checkpoint

Pilot and development inventory from the paused English prose studies. Keep test
closed until explicit release. Local paths below are relative to the repository
root.

- **Free continuation.** The pilot log at `tmp/symbols/prose/pilot_free.log`
  reached the end of all three panels. Development has sealed panel ledgers,
  `outcomes.tsv`, `pairs.tsv` and `checked.tsv` under
  `tmp/symbols/prose/free/dev/`. The tracked
  [development outcome table](tables/dev.outcomes.tsv) is available. The
  [plan](plan.md) defines the comparisons. Entry points are
  `python3 -m ai.training.prose.free.run dev` and the corresponding `score dev`
  and `replay dev` modules. Pilot uses `dev --pilot`.
- **Free readers.** Under `tmp/symbols/prose/free/reading/`, pilot has 32
  manifest packets. One matching answer has 23 rows and a second 23-row answer,
  `p10000.tsv`, has no matching packet in the current manifest. Development has
  194 packets and no answer files. Preserve assignments and answers, resolve the
  pilot filename discrepancy against the manifest, and finish independent
  readings before collection. The [README](reading/README.md) gives preparation
  and collection commands, the [control supplement](reading/control.md) records
  calibration and the [rubric](reading/rubric.md) defines grades.
- **Sources.** The completed pilot covers 11,688 drafts including author
  controls. Full development is pending. The
  [source handoff](sources/CHECKPOINT.md) records exact scan, audit and restart
  commands, inputs and remaining writeup. Keep the pilot ledgers under
  `tmp/symbols/prose/free/sources/pilot/`. Publish development flags before the
  optional reading join. The [table guide](sources/tables.md) and
  [restart](sources/restart.md), [routes](sources/routes.md) and
  [shift](sources/shift.md) plans define the additional counts.
- **Echo.** Both pilot and development have outcomes, pairs and actions.
  Development log `tmp/symbols/prose/free/echo/dev.log` records checks on all
  three panels. The pilot also has `verified.tsv`; the development `echo.check`
  table awaits the natural census. Use
  `python3 -m ai.training.prose.free.echo.run dev` and the corresponding
  `report dev` and `check dev` modules under the [echo plan](echo/plan.md).
  Pilot uses `dev --pilot`.
- **Echo readers.** Under `tmp/symbols/prose/free/echo/reading/`, pilot has 38
  packets and no answers. Development has 164 packets, with 88 answers matching
  manifest row counts and 76 outstanding. The first ordinary set has 69 of 69,
  the second has 19 of 69, and both purpose sets have zero of 13. Use the
  [README](echo/reading/README.md) commands to check syntax and collect after
  independent reading is complete. The natural census supports the optional
  source join.
- **Independent verification and paths.** The
  [verification plan](echo/verify/plan.md) records a pilot verification. Its
  [development table](echo/verify/dev.tsv) is empty. Finish the independent
  audit with `python3 -m ai.training.prose.free.echo.verify.audit dev`. The
  separate [path comparison](echo/verify/paths/README.md) has its completed
  [development table](echo/verify/paths/dev.tsv) and reproduction commands.
- **Ahead and its readers.** The pilot under
  `tmp/symbols/prose/pilot/prose/free/echo/verify/ahead/pilot/` has outcomes,
  pairs, steps and preceding summaries. Pilot reading has 10 packets and no
  answers. Development issuance and reading are pending. The
  [writer plan](echo/verify/ahead/plan.md) and
  [reader plan](echo/verify/ahead/reading/plan.md) govern the comparison. Under
  `ai.training.prose.free.echo.verify.ahead` the command modules take
  `issue dev`, `report dev OUTPUT` and `reading.run dev prepare`. Complete
  independent ratings before collection.
- **Natural repetition.** The pilot census and audit are complete. Development
  scan, postings audit, README and final source freeze are pending. The
  [handoff](echo/natural/CHECKPOINT.md) gives the exact commands, shared I/O
  arrangement and paths for the force cache and reading joins.
- **Force, vary, movement and carry.** Force pilot has sealed issuance,
  measurements and follow-on drafts with scores under
  `tmp/symbols/prose/free/echo/force/pilot/`. Vary pilot has sealed witnesses
  and choices plus cases, contrasts, counts and intervals under `pilot/vary/`.
  Development outputs remain pending. The [force plan](echo/force/plan.md) uses
  the natural cache. Under `ai.training.prose.free.echo.force` the command
  modules take `run dev`, `report dev`, `draft dev` and `draft_score dev`. The
  `read.py` helper selects draft requests from issued choices. The
  [vary plan](echo/force/vary/plan.md) uses `vary.pack dev`, `vary.run dev` and
  `vary.report dev`. [Movement](echo/force/vary/movement/plan.md) has local
  issuer and scorer executables. [Carry](echo/force/vary/carry/plan.md) has a
  plan. No pilot or development output was located for either follow-up.
