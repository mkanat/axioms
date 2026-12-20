import ReasonProof
import Lean.Util.CollectAxioms
import Lean.Elab.Command

/-!
Audit both the logical core and its applications. Enumerate the source files
to catch a new proof which the library root accidentally fails to import.
At the end, compare the executable search against brute force on small tables.
-/
open Lean

private partial def visit (env : Environment) (n : Name) : StateM NameSet Unit := do
  if (← get).contains n then return
  modify (·.insert n)
  if let some info := env.checked.get.find? n then
    for dep in info.getUsedConstantsAsSet do visit env dep

private def core :=
  [`ReasonProof.Reuse, `ReasonProof.Records, `ReasonProof.Selection, `ReasonProof.Finitary,
   `ReasonProof.Search, `ReasonProof.Tables, `ReasonProof.Check]

private def applications :=
  [`Proof, `Reduction, `ReasonProof.Line, `ReasonProof.Switch, `ReasonProof.Timing,
   `ReasonProof.Trials, `ReasonProof.LocalCases, `ReasonProof.Alternation,
   `ReasonProof.ReplayCheck, `ReasonProof.LimitBook,
   `ReasonProof.StabilityRule, `ReasonProof.Answers, `ReasonProof.FiniteLeaves,
   `ReasonProof.Branches, `ReasonProof.TieExample, `ReasonProof.Depth, `ReasonProof.Spelling]

private def allProofs := core ++ [`ReasonProof, `ReasonProof.Solver] ++ applications

set_option maxHeartbeats 8000000 in
open ReasonProof in
run_cmd do
  let env ← getEnv
  let root := ((System.FilePath.mk (← getFileName)).parent.getD ".") / "ReasonProof"
  for p in ← root.walkDir do
    unless p.extension == some "lean" do continue
    let parts := (p.withExtension "").components.drop root.components.length
    let name := parts.foldl Name.str `ReasonProof
    unless allProofs.contains name do throwError "Unexamined source {p}"
  let mut nodes : NameSet := {}
  let mut checked : Nat := 0
  let mut strict : Nat := 0
  for m in allProofs do
    let some i := env.getModuleIdx? m | throwError "Missing module {m}"
    for info in env.header.moduleData[i]!.constants do
      if info.isUnsafe then
        -- The compiler can supply implementations of constructor tags.
        unless info.name.getPrefix.getString! == "ctorIdx" && info.name.getString! == "_impl" do
          throwError "Unexpected unsafe declaration {info.name}"
        continue
      if let .axiomInfo _ := info then throwError "Unexpected axiom {info.name}"
      for ax in ← collectAxioms info.name do
        unless applications.contains m && [``propext, ``Classical.choice, ``Quot.sound].contains ax do
          throwError "Unexpected axiom {ax} for {info.name}"
      if core.contains m then
        nodes := ((visit env info.name).run nodes).2
        strict := strict + 1
      checked := checked + 1
  for n in nodes do
    let some i := env.getModuleIdxFor? n | throwError "Unknown origin for {n}"
    let m := env.header.moduleNames[i]!
    unless (`Init).isPrefixOf m || m == `ReasonProblem.Logic.Structural || core.contains m do
      throwError "Unexpected dependency {n} from {m} in the logical core"
    if let some (.recInfo _) := env.checked.get.find? n then
      unless [``Eq.rec, ``Exists.rec, ``Or.rec, ``False.rec, ``And.rec, ``Iff.rec, ``Prod.rec].contains n do
        throwError "Unexpected recursor {n}"
  for n in [``Nat, ``List, ``Set, ``Real, ``Int, ``Quot, ``Classical.choice] do
    if nodes.contains n then throwError "Unexpected dependency on {n}"
  for n in [``ReasonProblem.Structural.invariant, ``ReasonProblem.Structural.forced_fits,
      ``Reuse.reuse, ``Reuse.descend, ``Reuse.table_result, ``Check.result_iff,
      ``Records.proof_iff, ``Records.enough_iff, ``Records.future_iff,
      ``Finitary.sound_iff, ``Finitary.finite_iff] do
    unless nodes.contains n do throwError "Logical audit omitted {n}"
  for n in [``Path.runs, ``Path.unique_result, ``Table.decides] do
    unless (← collectAxioms n).isEmpty do throwError "Axiom in {n}"
  logInfo m!"Checked {checked} declarations in {allProofs.length} modules, {strict} in the logical core."

/-- A proof must use each of these results, and must avoid the listed shortcuts. -/
private def traceProof (goal : Name) (uses : List Name) (avoids : List Name := []) :
    Elab.Command.CommandElabM Unit := do
  let env ← getEnv
  let deps := ((visit env goal).run {}).2
  for n in uses do
    unless deps.contains n do throwError "{goal} is missing {n}"
  for n in avoids do
    if deps.contains n then throwError "{goal} depends on {n}"

set_option maxHeartbeats 8000000 in
open ReasonProof in
run_cmd do
  traceProof ``ReasonProof.answer [``ReasonSpace.Paper.Rules.representation, ``ReasonProof.replay_sound]
  traceProof ``Path.answer
    [``ReasonSpace.Paper.Rules.representation, ``ReasonProof.replay, ``Check.verify, ``Check.total, ``Check.agrees]
    [``Path.as_list, ``ReasonProof.replay_sound, ``ReasonProof.answer]
  traceProof ``Line.available [``Reuse.reuse, ``ReasonSpace.Paper.Laws.place]
    [`ReasonSpace.Paper.Display.History]
  traceProof ``Switch.audit [``Table.decides, ``Switch.exact_table, ``Switch.exact_one]
  traceProof ``LocalCases.transfer [``LocalCases.selection, ``LocalCases.exact_table,
    ``LocalCases.mem_rows, ``ReasonSpace.Paper.certificate, ``Table.decides, ``Reuse.reuse]
    [``StabilityRule.complete, ``ReasonProblem.Possibility.consistent_iff]
  traceProof ``Alternation.results [``Alternation.exact_cases, ``LocalCases.mem_rows,
    ``Switch.exact_table, ``Switch.exact_one, ``Switch.result, ``Table.decides]
  traceProof ``LimitBook.no_derivation [``Finitary.finite, ``LimitBook.all_three,
    ``LimitBook.forced, ``LimitBook.consistent, ``LimitBook.either_way]
  traceProof ``StabilityRule.criterion [``ReasonProblem.Possibility.consistent_iff,
    ``StabilityRule.sound, ``StabilityRule.complete, ``ReasonProblem.Structural.invariant,
    ``StabilityRule.branch_iff, ``StabilityRule.forces_iff, ``StabilityRule.leaf_iff,
    ``ReasonSpace.Paper.certificate]
  traceProof ``StabilityRule.sound [``ReasonProblem.Structural.invariant, ``ReasonSpace.Paper.Laws.stable,
    ``ReasonSpace.Paper.Rules.stable, ``ReasonSpace.Paper.RepeatedPair.count]
    [``ReasonProblem.Possibility.consistent_iff, ``ReasonProblem.Possibility.has_bound,
     ``StabilityRule.complete]
  traceProof ``LimitBook.verdict [``LimitBook.for_forward, ``LimitBook.for_backward,
    ``StabilityRule.split, ``StabilityRule.leaf, ``LimitBook.no_leaf, ``LimitBook.one_each,
    ``LimitBook.none_at_zero, ``LimitBook.exact_left, ``LimitBook.exact_right]
  traceProof ``LimitBook.forces_tie_iff [``LimitBook.blocks, ``LimitBook.sharp_examples,
    ``LimitBook.first_possible, ``LimitBook.second_possible]
  traceProof ``Spelling.Writing.regrouping [``ReasonProblem.Structural.Descriptions.written_induction,
    ``Spelling.Writing.minimum_share, ``ReasonSpace.Paper.Regroup.iff_weights]
  logInfo "Checked replay, invariant search, the Stability rule and the sharp example."

namespace ReasonProof.Regression
open Table Switch

private def rows : Array (Row Bool) :=
  #[row false false, row true false, row false true, row true true]

private def generate (starts edges : Nat) : Input Bool := Id.run do
  let mut bases := []
  let mut steps := []
  for i in [0:4] do
    let r := rows[i]!
    if starts.testBit i then bases := r :: bases
    let digit := edges / (5 ^ i) % 5
    if digit != 4 then steps := (r,rows[digit]!) :: steps
  return ⟨bases, steps⟩

/-- Evaluate a whole conjunction on each side, independently of filtering. -/
private def valid (t : Input Bool) (ks : List Bool) : Bool :=
  t.bases.all (fun r => ks.all r) &&
    t.edges.all (fun p => !(ks.all p.1) || ks.all p.2)

private def expected (t : Input Bool) : List Bool :=
  let candidates : List (List Bool) := [[], [false], [true], [false,true]]
  let good := candidates.filter (valid t)
  [false,true].filter fun c => good.any fun ks => ks.contains c

set_option maxHeartbeats 3000000 in
run_cmd do
  for starts in [0:16] do
    for edges in [0:625] do
      let t := generate starts edges
      let actual := solve t [false,true]
      unless actual == expected t && valid t actual do
        throwError "Failed on start mask {starts}, partial transition code {edges}"
  logInfo "Passed all 10,000 two-column tables with at most one next row per row."

end ReasonProof.Regression
