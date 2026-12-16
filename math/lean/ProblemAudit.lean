import ReasonProblem
import ReasonProblem.Line
import ReasonProblem.Storage.LineComparison
import ReasonProblem.Translation.Controller
import Lean.Util.CollectAxioms
import Lean.Elab.Command

open Lean

/- The programs and arithmetic proofs below have a stricter check.
The ambient geometric interpretations use the space project's audit. -/
private def arithmeticCore : List Name :=
  [`ReasonProblem.Attach, `ReasonProblem.Arithmetic, `ReasonProblem.Spelling]

private def strictNamespaces : List Name := arithmeticCore ++
  [`ReasonProblem.Script,
   `ReasonProblem.Written,
   `ReasonProblem.Reading,
   `ReasonProblem.Quantity,
   `ReasonProblem.Selection,
   `ReasonProblem.Instructions,
   `ReasonProblem.BoundedQuestion,
   `ReasonProblem.Observe,
   `ReasonProblem.Majorant,
   `ReasonProblem.BinaryRule,
   `ReasonProblem.Quantify,
   `ReasonProblem.Arity,
   `ReasonProblem.Ratio,
   `ReasonProblem.Measure,
   `ReasonProblem.Simulate,
   `ReasonProblem.Thirds,
   `ReasonProblem.Derivation,
   `ReasonProblem.Digits,
   `ReasonProblem.Describe,
   `ReasonProblem.Numbering]

private def programs : List Name :=
  [``ReasonProblem.Roles.fill, ``ReasonProblem.Roles.same, ``ReasonProblem.Roles.legal,
   ``ReasonProblem.Roles.allowed, ``ReasonProblem.Recognize.read, ``ReasonProblem.Realize.accept]

private partial def visitDependencies (env : Environment) (n : Name) :
    StateM NameSet Unit := do
  if (← get).contains n then return
  modify (·.insert n)
  if let some info := env.checked.get.find? n then
    for dep in info.getUsedConstantsAsSet do visitDependencies env dep

run_cmd do
  let env ← getEnv
  for name in programs do
    unless (← Lean.collectAxioms name).isEmpty do throwError "Axiom in program {name}"
  let mut coreDeps : NameSet := {}
  let mut count : Nat := 0
  let mut strict : Nat := 0
  let mut checked := ([] : List Name)
  for (name, info) in env.constants do
    unless (`ReasonProblem).isPrefixOf name do continue
    if info.isUnsafe then continue
    match info with
    | .axiomInfo _ => throwError "Unexpected axiom {name}"
    | .thmInfo _ | .defnInfo _ | .opaqueInfo _ =>
      if strictNamespaces.any (fun n => n.isPrefixOf name) then
        coreDeps := ((visitDependencies env name).run coreDeps).2
      let pureCore := strictNamespaces.filter fun n => n.isPrefixOf name
      if !pureCore.isEmpty then
        strict := strict + 1
        checked := pureCore ++ checked
      for dep in ← Lean.collectAxioms name do
        unless pureCore.isEmpty do
          throwError "{name} depends on {dep} in the axiom-free core"
        unless [``propext, ``Classical.choice, ``Quot.sound].contains dep do
          throwError "{name} depends on unexpected axiom {dep}"
      count := count + 1
    | _ => pure ()
  if coreDeps.contains ``Nat then
    throwError "The strictly checked proofs refer to Lean natural numbers"
  if count == 0 then throwError "No ReasonProblem declarations found"
  for n in strictNamespaces do
    unless checked.contains n do throwError "Missing core namespace {n}"
  logInfo m!"Checked {count} declarations in ReasonProblem, {strict} with no axiom dependencies."

/- The comparison with the existing computation paper must go through
its literal controller, never through the implementation on a board. -/
set_option maxHeartbeats 3000000 in
run_cmd do
  let env ← getEnv
  let deps := ((visitDependencies env ``ReasonProblem.Machine.on_three).run {}).2
  for name in [``ReasonSpace.Paper.Display.History, ``ReasonComputation.Stored,
      ``ReasonComputation.Pop, ``ReasonComputation.Push, ``ReasonComputation.Ready] do
    if deps.contains name then throwError "The three-individual comparison imports {name}"
  unless deps.contains ``ReasonComputation.universal &&
      deps.contains ``ReasonProblem.Inscription.Stack.top do
    throwError "The comparison must use both the existing controller and the new read rule"
  let both := ((visitDependencies env ``ReasonProblem.Implementation.exact).run {}).2
  for name in [``ReasonSpace.Paper.Display.History, ``ReasonComputation.Stored,
      ``ReasonComputation.Pop, ``ReasonComputation.Push, ``ReasonComputation.Ready] do
    if both.contains name then throwError "The certificate comparison imports {name}"
  for name in [``ReasonComputation.fixed_table, ``ReasonProblem.Inscription.Stack.top,
      ``ReasonProblem.Interpret.Recursive.writes, ``ReasonProblem.Interpret.Recursive.can_run,
      ``ReasonProblem.FirstSuccess.exampleAt] do
    unless both.contains name do throwError "The certificate comparison omits {name}"

/- These comparisons are tests outside the proofs. The operative inputs
and outputs of every tested program are Collection descriptions. -/
open ReasonProblem ReasonProblem.Script ReasonProblem.Written.ClassicalProof in
run_cmd do
  let some c := Parse.compile sample baseMarks
    | throwError "Rejected the classical proof of the two replies"
  for n in [0:9] do
    let actual := Numerals.number (content (run c (.num (Current.encode n))).1).val
    unless actual == (if n == 0 then 1 else 0) do
      throwError "Incorrect extracted classical reply at {n}"
  logInfo m!"Checked {baseMarks.length} classical proof marks and ran the extracted test."

open ReasonProblem ReasonProblem.Script ReasonProblem.Written ReasonProblem.Written.Examples in
run_cmd do
  for i in [0:101] do
    let read (p : Code .num .num) :=
      Numerals.number (content (run p (.num (Current.encode i))).1).val
    unless read halve == i / 2 && read evenOrOdd == i % 2 &&
        read (decideFor isBaseProof) == (if i == 0 then 1 else 0) do
      throwError "Wrong answer from the extracted program at {i}"
  logInfo "Compared three extracted programs with 101 conventional inputs each."

open ReasonProblem ReasonProblem.Script ReasonProblem.Reading ReasonProblem.Written
  ReasonProblem.Written.Examples in
run_cmd do
  let w := pack (record closed halfProof.discharge)
  unless test (write closed (.all (.witness half))) w do
    throwError "The written halving proof was rejected"
  let some c := extract half w | throwError "No program for the written halving proof"
  for n in [0,1,2,3,5,8,13] do
    let got := Numerals.number (content (run c (.num (Current.encode n))).1).val
    unless got == n / 2 do throwError "Wrong result after reading the written proof at {n}"
  logInfo m!"Read the halving proof from {w.length} marks, extracted and ran it."

/- Small execution tests. The general theorems do not use this comparison. -/
open ReasonProblem ReasonProblem.Script ReasonProblem.Instructions
  ReasonProblem.Written ReasonProblem.BoundedQuestion in
run_cmd do
  let even : Form (Option Empty) := .existsLt (.step (.var none))
    (.equal (.var (some none)) (.add (.var none) (.var none)))
  let read (p : Code .num .num) (n : Nat) :=
    Numerals.number (content (run p (.num (Current.encode n))).1).val
  let power := (allSelections (use .num)).code
  let halves := (Selection.byWitness Examples.halfProof).code
  let keepZero := (Selection.byDecision Examples.isBaseProof).code
  for n in [0:16] do
    unless read (filterBy even).code n == (n &&& 5) && read keepZero n == n % 2 do
      throwError "Incorrect finite selection on {n}"
  for (n,b) in [(0,1),(1,3),(2,5),(3,15),(4,17),(5,51)] do
    unless read power n == b do throwError "Incorrect power operation at {n}"
  for (n,b) in [(0,0),(1,2),(2,4),(3,6),(4,4096)] do
    unless read halves n == b do throwError "Incorrect graph of halving for {n}"
  logInfo "Ran bounded formulas, proof-directed selection, power and graphs."

open ReasonProblem ReasonProblem.Script ReasonProblem.Current
  ReasonProblem.BinaryRule ReasonProblem.Quantify in
run_cmd do
  let inspect (c : Code .num .num) :=
    Numerals.number (content (run c (.num zero)).1).val
  let p := ordinary indirect
  let answer : Question := .ask (.fill .right (.step .base))
  unless inspect (modulus p) == 3 && inspect (leastProgram p).code == 2 do
    throwError "Expected upper bound 3 and least prefix length 2"
  unless inspect (values p).code == 3 &&
      Numerals.number (atInput p zero (row (content (run (maximize p).code (.num zero)).1))).val == 1 do
    throwError "Expected exactly 0 and 1, with an input attaining 1"
  unless Numerals.number (execute (.someRule answer) zero blank).val == 1 &&
      Numerals.number (execute (.eachRule answer) zero blank).val == 0 do
    throwError "Expected some, but not all, binary rules to say yes at zero"
  logInfo "Verified a strict improvement in the prefix bound, range, maximizer and two quantifiers."

open ReasonProblem ReasonProblem.Current ReasonProblem.Script
  ReasonProblem.Measure ReasonProblem.Measure.Name in
run_cmd do
  let read (x : Count) := Numerals.number x.val
  for n in [0:2] do
    let b := rootTwo.output (encode n)
    let p := read b.low.num
    let q := read b.low.den
    let r := read b.high.num
    let t := read b.high.den
    unless p*p < 2*q*q && 2*t*t < r*r && (r*q - p*t)*(n+1) ≤ q*t do
      throwError "Expected a bracket for the square root of two at {n}"
  logInfo "Ran the square root program and checked both brackets by squaring."

open ReasonProblem ReasonProblem.Current ReasonProblem.Script
  ReasonProblem.Measure ReasonProblem.Measure.Optimize in
run_cmd do
  let trial : Trial := ⟨.fill .right .base,.base⟩
  let a := content (run trial.maximize.code (.num zero)).1
  let q := ratio (content (run trial.maximum.code (.num zero)).1)
  unless Selection.member zero a && Numerals.number q.num.val == 1 &&
      Numerals.number q.den.val == 1 do
    throwError "Expected a row saying yes at zero, scoring one"
  logInfo "Ran the maximizer for a ratio and checked the winning row."

open ReasonProblem ReasonProblem.Current ReasonProblem.Script
  ReasonProblem.Instructions ReasonProblem.Simulate in
run_cmd do
  let p : Code .num .num := .step .use
  let c := write p
  let x := encode 3
  let prog := (evaluate (use .num) (value .num c) (value .num x)).code
  for (depth,expected) in [(0,0),(1,0),(2,5),(3,5)] do
    let got := content (run prog (.num (encode depth))).1
    unless Numerals.number got.val == expected do
      throwError "The bounded interpreter disagrees at depth {depth}"
  logInfo "Simulated successor on 3 at four depths, with pending and completed results."

/- Measure the expanded syntax in the external test runner. No test
counter is available to the descriptions or their correctness proofs. -/
namespace FormulaSize
open ReasonProblem ReasonProblem.Written ReasonProblem.Describe ReasonProblem.Script
private def lengthE {V : Type} : Expr V → Nat
 | .var _ => 1
 | .base => 1
 | .step a => lengthE a + 1
 | .add a b | .mul a b => 1 + lengthE a + lengthE b

private def lengthP : {V : Type} → {s : Kind} → Claim Closed V s → Nat
 | _,_,.empty => 1
 | _,_,.test i _ => Empty.elim i
 | _,_,.eq a b => 1 + lengthE a + lengthE b
 | _,_,.both p q | _,_,.either p q | _,_,.give p q => 1 + lengthP p + lengthP q
 | _,_,.all p | _,_,.witness p => lengthP p + 1

run_cmd do
  let execution := lengthP Execution.universal.text
  let question := lengthP Question.formula.text
  logInfo m!"Expanded the arithmetic formulas. Execution has {execution} nodes, occurrence {question}."

end FormulaSize
