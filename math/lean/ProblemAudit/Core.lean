import Lean.Util.CollectAxioms
import Lean.Elab.Command

open Lean

namespace ProblemAudit

/- The strict core of mathematics also supplies the allowed inputs
from this project when auditing other libraries. -/
private def arithmeticCore : List Name :=
  [`ReasonProblem.Attach, `ReasonProblem.Arithmetic, `ReasonProblem.Spelling]

def mathNamespaces : List Name := arithmeticCore ++
  [`ReasonProblem.Structural,
   `ReasonProblem.Script,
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
   `ReasonProblem.Numbering,
   `ReasonProblem.Formation,
   `ReasonProblem.Current.Count,
   `ReasonProblem.Current.zero,
   `ReasonProblem.Current.next,
   `ReasonProblem.Current.plus,
   `ReasonProblem.Current.times,
   `ReasonProblem.Current.useAt,
   `ReasonProblem.Numerals.wrap,
   `ReasonProblem.Numerals.Numeral,
   `ReasonProblem.Numerals.fold,
   `ReasonProblem.Numerals.add,
   `ReasonProblem.Numerals.mul,
   `ReasonProblem.Numerals.addition,
   `ReasonProblem.Numerals.multiplication,
   `ReasonProblem.Realize.legal,
   `ReasonProblem.Realize.can_use,
   `ReasonProblem.Realize.faithful,
   `ReasonProblem.Inscription.spell,
   `ReasonProblem.Inscription.legal,
   `ReasonProblem.Inscription.distinct,
   `ReasonProblem.Inscription.store,
   `ReasonProblem.Inscription.writing,
   `ReasonProblem.InputOutput.calculate,
   `ReasonProblem.InputOutput.computes,
   `ReasonProblem.InputOutput.task,
   `ReasonProblem.InputOutput.proved,
   `ReasonProblem.InputOutput.legal_output,
   `ReasonProblem.Answers,
   `ReasonProblem.Consequence.Forces,
   `ReasonProblem.Consequence.implication,
   `ReasonProblem.Consequence.universal,
   `ReasonProblem.Consequence.conservative,
   `ReasonProblem.Consequence.undecided,
   `ReasonProblem.Consequence.Formula,
   `ReasonProblem.Consequence.eval,
   `ReasonProblem.Consequence.support,
   `ReasonProblem.Consequence.Proof,
   `ReasonProblem.Consequence.Agrees,
   `ReasonProblem.Consequence.caseOf,
   `ReasonProblem.Consequence.occurrence,
   `ReasonProblem.Consequence.sound,
   `ReasonProblem.Consequence.leaf,
   `ReasonProblem.Consequence.split_readable,
   `ReasonProblem.Consequence.readable,
   `ReasonProblem.Questions,
   `ReasonProblem.Rewriting,
   `ReasonProblem.Prediction,
   `ReasonProblem.Possibility.Window,
   `ReasonProblem.Possibility.Reader,
   `ReasonProblem.Possibility.Representation,
   `ReasonProblem.Possibility.Writing,
   `ReasonProblem.Freedom.Read,
   `ReasonProblem.Continuum.Request,
   `ReasonProblem.Continuum.Order,
   `ReasonProblem.Continuum.Scan,
   `ReasonProblem.Higher.Loop,
   `ReasonProblem.Quantifiers.Row,
   `ReasonProblem.Higher.Diagonal,
   `ReasonProblem.Ground]

partial def visitDependencies (env : Environment) (n : Name) :
    StateM NameSet Unit := do
  if (← get).contains n then return
  modify (·.insert n)
  if let some info := env.checked.get.find? n then
    for dep in info.getUsedConstantsAsSet do visitDependencies env dep

structure Rules where
  library : Name
  extraSourceDirs : List System.FilePath := []
  strictNamespaces : List Name
  notationNamespaces : List Name
  ambientFiles : List Name := []
  historyModules : List Name := []

def Rules.isNotation (rules : Rules) (info : ConstantInfo) : Bool :=
  if let .defnInfo _ := info then
    rules.notationNamespaces.any (·.isPrefixOf info.name) &&
    [``Lean.Macro, ``Lean.ParserDescr, ``Lean.TrailingParserDescr,
      ``Lean.PrettyPrinter.Unexpander].any info.type.isConstOf
  else false

private def originAllowed (rules : Rules) (moduleName n : Name) : Bool :=
  if (`Init).isPrefixOf moduleName then true
  else if rules.library.isPrefixOf moduleName then
    rules.strictNamespaces.any (·.isPrefixOf (privateToUserName n))
  else if (`ReasonProblem).isPrefixOf moduleName then
    mathNamespaces.any (·.isPrefixOf (privateToUserName n))
  else if moduleName == `ReasonSpace.Language.Descriptions then
    [`ReasonSpace.Term, `ReasonSpace.Paper.Legal, `ReasonSpace.Paper.Regroup].any (·.isPrefixOf n)
  else if moduleName == `ReasonSpace.Language.Comparisons then
    [`ReasonSpace.Paper.occurs, `ReasonSpace.Paper.Permitted, `ReasonSpace.Paper.Answers].any
      (·.isPrefixOf n)
  else if moduleName == `Mathlib.Basic.ExistsUnique then
    (`ExistsUnique).isPrefixOf (privateToUserName n)
  else moduleName == `Batteries.Logic && n == `congrArg₂

/- Audit by source module, including private and generated declarations.
Check the directory too so an unimported paper cannot silently pass. -/
def auditLibrary (rules : Rules) : Elab.Command.CommandElabM Unit := do
  let env ← getEnv
  let base := (System.FilePath.mk (← getFileName)).parent.getD "."
  let mut sources : Nat := 0
  for dir in base :: rules.extraSourceDirs.map (base / ·) do
    let root := dir / rules.library.toString
    let before := sources
    for p in ← root.walkDir do
      unless p.extension == some "lean" do continue
      let parts := (p.withExtension "").components.drop root.components.length
      let target := parts.foldl Name.str rules.library
      unless env.header.moduleNames.contains target do
        throwError "Unexamined {rules.library} file {p}"
      sources := sources + 1
    if sources == before then throwError "No {rules.library} source files found at {root}"
  let mut coreDeps : NameSet := {}
  let mut ordinary : NameSet := {}
  let mut count : Nat := 0
  let mut strict : Nat := 0
  let mut ambient : NameSet := {}
  let mut checked : NameSet := {}
  for m in env.header.moduleNames do
    unless rules.library.isPrefixOf m do continue
    let some i := env.getModuleIdx? m | throwError "Missing module {m}"
    for info in env.header.moduleData[i]!.constants do
      let name := info.name
      if info.isUnsafe then
        -- Lean's code generator also supplies implementations of constructor tags.
        unless name.getPrefix.getString! == "ctorIdx" && name.getString! == "_impl" do
          throwError "Unexpected unsafe declaration {name}"
        continue
      if let .axiomInfo _ := info then throwError "Unexpected axiom {name}"
      unless rules.historyModules.contains m do
        ordinary := ((visitDependencies env name).run ordinary).2
      let pureCore := rules.strictNamespaces.filter (·.isPrefixOf (privateToUserName name))
      if pureCore.isEmpty && !rules.isNotation info then
        unless rules.ambientFiles.contains m do
          throwError "Outside the strict core in {m}: {name}"
        ambient := ambient.insert m
      unless pureCore.isEmpty do
        coreDeps := ((visitDependencies env name).run coreDeps).2
        strict := strict + 1
        for n in pureCore do checked := checked.insert n
      for dep in ← Lean.collectAxioms name do
        unless pureCore.isEmpty do
          throwError "{name} depends on {dep} in the axiom-free core"
        unless [``propext, ``Classical.choice, ``Quot.sound].contains dep do
          throwError "{name} depends on unexpected axiom {dep}"
      count := count + 1
  for m in rules.ambientFiles do
    unless ambient.contains m do throwError "Unused ambient file exception {m}"
  for n in rules.strictNamespaces do
    unless checked.contains n do throwError "Missing core namespace {n}"
  for n in coreDeps do
    let some i := env.getModuleIdxFor? n | throwError "Unknown origin for {n}"
    let m := env.header.moduleNames[i]!
    unless originAllowed rules m n do throwError "Unexpected dependency {n} from {m} in the core"
    if [`Nat, `Int, `Rat, `Real, `Set, `Quot].contains n then
      throwError "The strictly checked proofs refer to {n}"
  for n in [`ReasonProblem.Counting.History, `ReasonSpace.Paper.Display.History,
      `ReasonComputation.Stored, `ReasonComputation.Pop, `ReasonComputation.Push,
      `ReasonComputation.Ready] do
    if ordinary.contains n then throwError "History or board dependency {n}"
  logInfo m!"Checked {sources} files and {count} safe declarations, {strict} in the strict core."

end ProblemAudit
