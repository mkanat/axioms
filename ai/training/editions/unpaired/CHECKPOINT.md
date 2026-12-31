# Unpaired English editions checkpoint

The [main plan](plan.md) fixes discovery, writing and controls. The
[reproduction commands](reproduce.md) cover corpus checks, pilot replay and the
planned test. Temporary artifacts are under `tmp/symbols/editions/unpaired/`
unless indicated otherwise.

## Main pilot and alignment

- The [BBE and YLT pilot](pilot.md) used 22,875 training passages and 3,327
  development passages per direction. First, Second and Third selected 14,882,
  17,219 and 17,376 pairs. Second added 2,620 correct pairs and lost 203.
  [Pilot tables](results/) record coverage, transfer, writing, paired
  comparisons and repairs. Discovery and forecast manifests are
  [here](results/pilot.discovered.sha256) and
  [here](results/pilot.issued.sha256). Working inputs and outputs are in
  `cohort/` and `write/`.
- [Alignment replay](align/reproduce.md) covers full-token sorting, directed
  selections, exchanging editions, uniform weights and margin traces. Full-token
  sorting reproduced every selected pilot pair and aligned occurrence. Pilot
  tables and traces are in [align/results](align/results/). Working files are in
  `align/bbe-ylt/` and include `exchanged/` and `uniform/`.
- [Uniform Second](align/uniform/plan.md) found 17,779 correct pilot pairs and
  236 wrong ones. Main Second found 16,889 correct and 330 wrong. The
  [exploratory writing supplement](align/uniform/write/plan.md) fixes
  comparisons against the main writer. The
  [commands](align/uniform/write/reproduce.md) issue and seal extra forecasts
  before scoring totals and paired changes. The supplement has code and a
  starting manifest. Its issue manifests and score tables remain to be recorded.

## Partial overlap

The [design](parts/plan.md) uses complementary trials with row overlap and
disjoint or identical book subsets. The
[pilot recovery table](parts/tables/pilot.recovery.tsv) records 6,311 Second
proposals across the two zero-row-overlap trials. At quarter overlap, 4,211 of
5,718 common addresses were recovered among 8,484 proposals. `parts/bbe-ylt/`
contains the trial directories, a temporary issue manifest and recovery table.
The [command sequence](parts/reproduce.md) covers inputs, alignment, binding,
writing, checksum checks, measurement, independent verification and traces.
Finish the pilot scoring and trace tables and preserve the pilot issue manifest.
The new-edition run is pending.

## Writing and verification

- [Writer replay](write/README.md) reproduced the earlier writer's shared fields
  at 188,901 nonempty pilot openings. First and Second got 5,377 and 5,522 exact
  next sixes and 261 and 306 hard sixes. The [interface](write/interface.md)
  records generation and scoring commands. [Repairs](repairs.md) and the
  [example runner](try.md) document interventions and interactive use.
- [Resume pilot](write/resume/README.md) records 318 changed endings on reset
  with Second, of which 315 shortened. Preserving coordinates restored every
  pilot ending. The [distant control](write/resume/pilot/distant.tsv) and
  [synthetic repeated-position case](write/resume/repeated.md) record further
  interventions. Commands are in the
  [writer reproduction section](write/README.md#reproduction) and
  [repeated case](write/resume/repeated.md#reproduce-both-directions). The
  [resume plan](write/resume/plan.md) specifies the pending test and blind
  fidelity comparison.
- [Verification commands](checks/reproduce.md) cover rekeying, origins, margins,
  overlap, replay and rescoring. Six [development tables](checks/results/) are
  present. The strict ending screen retained 3,408 development requests after
  six supplied positions, with three exact Strong endings.
  [Verification report](checks/README.md). The test verification remains
  pending.
- The [fresh corpus instructions](../../corpus/editions/fresh/README.md) record
  29,516 retained addresses, independent extraction checks and all 24 prepared
  digests. Preparation diagnostics are under `fresh/diagnostics/`. Keep text and
  scoring keys separate. The
  [main test commands](reproduce.md#run-the-two-new-editions-and-their-comparisons)
  cover five independent searches and ten writing directions. Issue and seal
  forecasts before opening scoring inputs. Test manifests and results remain to
  be recorded.
