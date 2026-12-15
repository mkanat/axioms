import ReasonCost
import Lean.Util.CollectAxioms
import Lean.Elab.Command

open Lean ReasonCost ReasonComputation

example :
    ∃ c : Program, ∀ f : ℕ →. ℕ, Partrec f → ∃ p : ℕ, ∀ n : ℕ, ∀ w : Row,
      Finishes (compile c) (input c p n) w ↔ ∃ m ∈ f n, output c m = w :=
  reader_universal

example (a : Counts) (hit : Bool) :
    7*a.program ≤ a.creations ∧ a.creations ≤ 14*a.program ∧
    34*a.program ≤ a.charge hit ∧ a.charge hit ≤ 39 + 68*a.program :=
  a.limits hit

example : (Counts.mk 1 1 1 0 (by decide)).charge true = 835 ∧
    (Counts.mk 1 1 1 0 (by decide)).charge false = 820 ∧
    (Counts.mk 1 1 1 0 (by decide)).creations = 161 := by decide

private def single (a : Letter) : Row
  | .first => [a]
  | _ => []

private def book : Book := [(single .A,single .B)]

example : Run book (single .A) (single .B) 1 1655 322 := by
  let c : Counts := ⟨1,1,1,0,by decide⟩
  have first : measured book (single .A) = (some (single .B),c) := by
    apply Prod.ext
    · rw [measured_eq,scan_eq]
      have h : Fits (single .A,single .B) (single .A) := fun _ => List.prefix_refl _
      simp only [book,next,ite_eq_left h]
      congr 1
      funext k; cases k <;> rfl
    · rw [book,measured]
      split
      · rfl
      · rfl
  have last : measured book (single .B) = (none,c) := by
    apply Prod.ext
    · rw [measured_eq,scan_eq]
      have h : ¬ Fits (single .A,single .B) (single .B) := fun g => by
        have := g .first
        simp [single] at this
      simp [book,next,h]
    · rw [book,measured]
      split <;> rfl
  have charge : c.charge true + c.charge false = 1655 := by unfold c; decide
  have size : c.creations + c.creations = 322 := by unfold c; decide
  rw [← charge,← size]
  exact Run.step first (Run.stop last)

example (b : Bool) (k : ℕ) :
    Reuse.ReadLast (val (List.replicate k false ++ [b])) 2 b (Reuse.steps b k) := Reuse.four b k

run_cmd do
  let env ← getEnv
  let mut count : Nat := 0
  for (name, info) in env.constants do
    unless (`ReasonCost).isPrefixOf name do continue
    if info.isUnsafe then continue
    match info with
    | .axiomInfo _ => throwError "Unexpected axiom {name}"
    | .thmInfo _ | .defnInfo _ | .opaqueInfo _ =>
      for dep in ← Lean.collectAxioms name do
        unless [``propext, ``Classical.choice, ``Quot.sound].contains dep do
          throwError "{name} depends on unexpected axiom {dep}"
      count := count + 1
    | _ => pure ()
  logInfo m!"Checked {count} declarations in ReasonCost."
