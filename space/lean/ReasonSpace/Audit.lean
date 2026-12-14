import ReasonSpace
import Lean.Util.CollectAxioms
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
