# Prose scale checkpoint

Pilot files are under `tmp/symbols/prose/pilot/prose/scale/`. The full scale
output directory `tmp/symbols/prose/scale/` was absent at inventory. The
[protocol](plan.md) fixes two disjoint nested training ladders and one shared
full endpoint. The pilot uses the development argument with `--pilot`.

- **Basic ladder.** Pilot group and projection hashes, counts, opening draws,
  ten prepared sample directories and compact ledgers are present. The entry
  points are [draw](draw.py) for `train`, `dev` or `test`, [build](build.py) for
  `project`, `prepare`, `check` or `warm`, and [compact](compact.py) for the
  training and opening representations. [Writing](write/plan.md) uses
  [run](write/run.py) and [report](write/report.py) by split. Pilot reports
  include main, dense and free outcomes under `write/dev/`.
- **Halves and pool.** The [checks plan](checks/plan.md) defines the pooled
  recount and width comparisons. Pilot `checks/dev/` has pair, pool, query,
  claim and decisive tables, including checked claims. The entry points are
  [compare](checks/compare.py), [census](checks/census.py) and the independent
  [row and index scan](checks/scan.py).
- **Reach.** Pilot `reach/dev/` has inputs, pairs, segments, hashes, outcome
  tables and an audit. [Run](reach/run.py) takes a split and optional `--step`
  arguments `prepare`, `pairs`, `segments` and `score`, in that order.
  [Audit](reach/audit.py) follows those stages. The [protocol](reach/plan.md)
  specifies the post-issuance comparisons.
- **Copies.** Pilot `copies/dev/` has issuance hashes and results for A and B at
  denominator 4,096, with once, same-identity and new-identity versions. The
  [copies plan](copies/plan.md) accompanies [prepare](copies/prepare.py),
  [run](copies/run.py) and [report](copies/report.py).

Full projection, preparation, issuance and split reports remain for the ladder
and its dependent comparisons.
