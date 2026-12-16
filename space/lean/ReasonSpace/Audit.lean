import ReasonSpace
import Lean.Util.CollectAxioms
import Lean.Util.FoldConsts
import Lean.Elab.Command

open Lean ReasonSpace

-- Regression check on the statement of the representation theorem.
example {I : Type} [Fintype I] (s : Paper.Laws I) :
    ∃ (V : Type) (_ : NormedAddCommGroup V) (_ : InnerProductSpace ℝ V),
      FiniteDimensional ℝ V ∧ Module.finrank ℝ V ≤ Fintype.card I - 1 ∧
      ∃ p : I → V, Function.Injective p ∧ s.r = Paper.read p :=
  s.representation

example {I V : Type} [Fintype I] [NormedAddCommGroup V] [InnerProductSpace ℝ V]
    (p : I → V) (inj : Function.Injective p) :
    ∃ s : Paper.Laws I, s.r = Paper.read p := ⟨Paper.ofDrawing p inj,rfl⟩

-- The finite test and continuation also start in the paper's language.
example {I : Type} [Fintype I] (l : List (Paper.Entry I)) :
    (∃ s : Paper.Laws I, Paper.Fits s.r l) ↔
    ∃ G : Matrix I I ℝ, Paper.Certifies G l := Paper.certificate l

example {I : Type} [Fintype I] (s : Paper.Laws I) (n : ℕ) :
    Paper.Continues n s := s.continues n

-- Check transitive dependencies of all public mathematical results.
run_cmd do
  let env ← getEnv
  let mut count : Nat := 0
  for (name, info) in env.constants do
    unless (`ReasonSpace).isPrefixOf name do continue
    if info.isUnsafe then continue
    match info with
    | .axiomInfo _ => throwError "Unexpected axiom {name}"
    | .thmInfo _ | .defnInfo _ | .opaqueInfo _ =>
      for dep in ← Lean.collectAxioms name do
        unless [``propext, ``Classical.choice, ``Quot.sound].contains dep do
          throwError "{name} depends on unexpected axiom {dep}"
      count := count + 1
    | _ => pure ()
  unless count > 100 do throwError "ReasonSpace declarations missing from audit"
  logInfo m!"Checked {count} ReasonSpace declarations against the standard Lean foundations."

-- Resolve the paper's links against Lean's source locations. Follow constants
-- in both statements and proof terms, including private helper declarations.
run_cmd do
  let env ← getEnv
  let dir := (System.FilePath.mk (← getFileName)).parent.getD "."
  let paper ← IO.FS.readFile (dir / ".." / ".." / "formalized.md")
  let mut todo := #[]
  for link in (paper.splitOn "(lean/ReasonSpace/ReasonSpace/").drop 1 do
    let target := (link.splitOn ")").head!
    let [file, line] := target.splitOn ".lean#L" | throwError "Malformed Lean link {target}"
    let mod := Name.str `ReasonSpace file
    let some idx := env.getModuleIdx? mod | throwError "{mod} is missing from ReasonSpace"
    let mut found := false
    for name in env.header.moduleData[idx.toNat]!.constNames do
      let some ranges ← findDeclarationRangesCore? name | continue
      if line == toString ranges.selectionRange.pos.line then
        todo := todo.push name
        found := true
    unless found do throwError "No declaration at {target}"

  let mut seen : NameSet := {}
  let mut used : NameSet := {}
  while let some name := todo.back? do
    todo := todo.pop
    if seen.contains name then continue
    seen := seen.insert name
    let some idx := env.getModuleIdxFor? name | continue
    let mod := env.header.moduleNames[idx.toNat]!
    unless (`ReasonSpace).isPrefixOf mod do continue
    used := used.insert mod
    let some info := env.find? name | throwError "Missing declaration {name}"
    for dep in info.getUsedConstantsAsSet do
      todo := todo.push dep

  for entry in ← (dir / "ReasonSpace").readDir do
    unless entry.path.extension == some "lean" do continue
    let mod := Name.str `ReasonSpace entry.path.fileStem.get!
    unless used.contains mod do throwError "No proof indexed in formalized.md uses {mod}"
  logInfo m!"Verified use of {used.size} proof modules by the paper."
