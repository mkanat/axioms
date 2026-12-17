import ReasonProblem.Recognition.Calculate
import ReasonProblem.Recognition.Control

/-! Run the table for the next instruction. At a comparison, form
its three descriptions and obtain the actual answer in this system.
No completed trace is required as input. -/
namespace ReasonProblem.Recognition.Control
open ReasonSpace.Paper Completions Possibility Decision Description Current Simulate Implementation
noncomputable section
variable {n : ℕ} {J X : Type} [Fintype J] [Primcodable X]

inductive Runs (e : J ≃ Fin n) (m : Device) (s : Laws J) (a b c : J) (d : Certificate) :
    ℕ → Bool → Prop where
  | out {i} {z : Instruction n} :
      Gives m s a b c d i (Encodable.encode z) → z.1 = true → Runs e m s a b c d i z.2.1
  | ask {i} {z : Instruction n} {q : Question J} {v} :
      Gives m s a b c d i (Encodable.encode z) → z.1 = false → describes e a z.2.2.1 q →
      Runs e m s a b c d (branch z.2.2.2 (answer s q)) v → Runs e m s a b c d i v

variable {e : J ≃ Fin n} {m : Device} {s : Laws J} {a b c : J} {d : Certificate}
  {r : Rule J X} {f : X → Instruction n} {x : X} {v : Bool}
  (k : Calculates m s a b c d f) (h : ∀ x, Correct e a r x (f x))

include k h

theorem forward (u : Decision.Returns answer r s x v) :
    Runs e m s a b c d (Encodable.encode x) v := by
  induction u with
  | @done x v t =>
    have g := h x
    rw [Correct,t] at g
    rw [← g.2]
    exact .out ((k x _).mpr rfl) g.1
  | @query x q j v t _ ih =>
    have g := h x
    rw [Correct,t] at g
    exact .ask ((k x _).mpr rfl) g.1 g.2.1 (by rw [g.2.2]; exact ih)

theorem backward {i : ℕ} (u : Runs e m s a b c d i v) (a₀ : i = Encodable.encode x) :
    Decision.Returns answer r s x v := by
  induction u generalizing x with
  | @out i z t stop =>
    subst i
    have eq := Encodable.encode_injective ((k x _).mp t)
    subst z
    have g := h x
    unfold Correct at g
    cases u : r x with
    | inl l =>
      rw [u] at g
      exact .done (by rw [g.2,u])
    | inr p =>
      obtain ⟨q,j⟩ := p
      rw [u] at g
      exact (Bool.false_ne_true (g.1.symm.trans stop)).elim
  | @ask i z q v t go ask _ ih =>
    subst i
    have eq := Encodable.encode_injective ((k x _).mp t)
    subst z
    have g := h x
    unfold Correct at g
    cases u : r x with
    | inl l =>
      rw [u] at g
      exact (Bool.false_ne_true (go.symm.trans g.1)).elim
    | inr p =>
      obtain ⟨w,j⟩ := p
      rw [u] at g
      have eq := unique e a ask g.2.1
      subst w
      exact .query u (ih (g.2.2 s))

end
end ReasonProblem.Recognition.Control
