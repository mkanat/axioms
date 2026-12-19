import ReasonSpace
import Audit.Assumptions
import Audit.Conclusions
import Audit.Examples
import Lean.Util.CollectAxioms
import Lean.Util.FoldConsts
import Lean.Util.Path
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

-- The omitted clause is arbitrary, and the other seven must hold together.
open Paper.Independence in
example (j : Rule) :
    ∃ r : Paper.Weak (Fin 3), (∀ k, Holds r k ↔ k ≠ j) ∧
      ∀ {V : Type} [NormedAddCommGroup V] [InnerProductSpace ℝ V] (p : Fin 3 → V),
        Function.Injective p → r ≠ Paper.read p :=
  independent j

-- The finite test and continuation also start in the paper's language.
example {I : Type} [Fintype I] (l : List (Paper.Entry I)) :
    (∃ s : Paper.Laws I, Paper.Fits s.r l) ↔
    ∃ G : Matrix I I ℝ, Paper.Certifies G l := Paper.certificate l

example {I : Type} [Fintype I] (s : Paper.Laws I) (n : ℕ) :
    Paper.Continues n s := s.continues n

-- The Observer supplies only midpoint and tie decisions for the cross.
-- In particular the statement below cannot take a drawing or an angle.
section
open Paper
variable {I : Type} [Fintype I] (s : Laws I) {a b c d r : I}

example (line : s.M (atom a) (atom b) (atom c))
    (radius : s.tie (atom b) (atom d) (atom a))
    (bisector : s.tie (atom d) (atom a) (atom c))
    (br : b ≠ r) (cr : c ≠ r) (dr : d ≠ r) :
    s.M (atom c) (two b r) (atom d) ↔
      s.tie (atom c) (atom r) (atom b) ∧ s.tie (atom d) (atom r) (atom b) ∧
      s.tie (two b c) (two r c) (two b d) :=
  Cross.square ⟨line,radius,bisector⟩ br cr dr

example (ab : a ≠ b) :
    (∃! t, s.M (atom a) (atom t) (two t b)) ∨
    ∃ next : Laws (Option I), Extends s next ∧
      next.M (atom (some a)) (atom none) (two none (some b)) :=
  s.third_possible ab

-- Unpack the frame as well, so that an extra geometric assumption in
-- the structure would fail the audit even if the theorem type stayed fixed.
example {D : Type} [Fintype D] (lo hi : D → I) (ab : a ≠ b)
    (ends : ∀ i, s.M (atom (lo i)) (atom a) (atom (hi i)))
    (radius : ∀ i, hi i = b ∨ s.tie (atom a) (atom (hi i)) (atom b))
    (cross : ∀ i j, i ≠ j →
      s.tie (atom (hi i)) (atom (lo j)) (atom (hi j)) ∨
      s.tie (atom (hi j)) (atom (lo i)) (atom (hi i))) (n : ℕ) :
    Frame.Ladder n (Fintype.card D + n) s a b lo hi :=
  Frame.ladder ⟨ab,ends,radius,cross⟩ n

end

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

-- Check imports even when no declaration from the imported file is used.
private def proofLayer (m : Name) : Lean.Elab.Command.CommandElabM Nat := do
  if (`ReasonSpace.Foundations).isPrefixOf m then return 0
  if (`ReasonSpace.Representation).isPrefixOf m then return 1
  if (`ReasonSpace.Consequences).isPrefixOf m then return 2
  if (`ReasonSpace.Independence).isPrefixOf m then return 3
  throwError "Unknown ReasonSpace directory for {m}"

run_cmd do
  let env ← getEnv
  for mod in env.header.moduleNames do
    unless (`ReasonSpace).isPrefixOf mod && mod != `ReasonSpace do continue
    let layer ← proofLayer mod
    let some idx := env.getModuleIdx? mod | throwError "Missing module {mod}"
    for dep in env.header.moduleData[idx.toNat]!.imports do
      if dep.module.getRoot == `Init || dep.module.getRoot == `Mathlib then continue
      unless dep.module.getRoot == `ReasonSpace do
        throwError "Unexpected external import {dep.module} in {mod}"
      if (← proofLayer dep.module) > layer then
        throwError "{mod} cannot import {dep.module}"

-- Resolve the paper's links against Lean's source locations. Follow constants
-- in both statements and proof terms, including private helper declarations.
run_cmd do
  let env ← getEnv
  let dir := (System.FilePath.mk (← getFileName)).parent.getD "."
  let paper ← IO.FS.readFile (dir / ".." / ".." / "formalized.md")
  let mut todo := #[]
  let index ← IO.FS.readFile (dir / "proof-index.tsv")
  let mut labels : Std.HashSet String := {}
  for row in index.trimAscii.toString.splitOn "\n" do
    let [label, decl] := row.splitOn "\t" | throwError "Invalid proof index row {row}"
    if labels.contains label then throwError "Duplicate proof label {label}"
    labels := labels.insert label
    let name := decl.toName
    let some idx := env.getModuleIdxFor? name | throwError "Unknown declaration {name}"
    let mod := env.header.moduleNames[idx.toNat]!
    unless (`ReasonSpace).isPrefixOf mod do throwError "Unexpected proof module {mod}"
    let some ranges ← findDeclarationRangesCore? name | throwError "Missing source for {name}"
    let file := mod.toString.replace "." "/"
    let line := ranges.selectionRange.pos.line
    let link := s!"[{label}](lean/ReasonSpace/{file}.lean#L{line})"
    unless paper.contains link do throwError "Expected link to {name}: {link}"
    todo := todo.push name
  unless (paper.splitOn "](lean/ReasonSpace/ReasonSpace/").length == labels.size + 1 do
    throwError "Unregistered or repeated proof link in formalized.md"
  logInfo m!"Verified {labels.size} named proof links against Lean source locations."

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

  for file in ← (dir / "ReasonSpace").walkDir do
    unless file.extension == some "lean" do continue
    let mod ← moduleNameOfFileName file (some dir)
    unless used.contains mod do throwError "No proof indexed in formalized.md uses {mod}"
  logInfo m!"Verified use of {used.size} proof modules by the paper."
