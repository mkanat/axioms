import ReasonProblem.Effective
import ReasonComputation.Universal

/-! Separate implementation corollary for the finite membership
operations. Use the compilation theorem of Computation on a Line here,
after proving the numerical comparison in Effective. -/
namespace ReasonProblem.HF
open ReasonComputation
noncomputable section

def answer (i a : ℕ) : ℕ := by
  classical
  exact if Mem i a then 1 else 0

theorem bit_answer (i a : ℕ) : answer i a = 1 ↔ Mem i a := by
  classical
  simp [answer]

theorem effective_answer : Primrec₂ answer := by
  classical
  exact Primrec.ite (membership.comp Primrec.fst Primrec.snd) (.const 1) (.const 0)

/-- Inputs and outputs use the word interface of ReasonComputation.
Program selection occurs before all numerical inputs. -/
def Runs (c : Program) (f : ℕ → ℕ) :=
  ∃ p, ∀ n w, Result (compile c) (input c p n) w ↔ output c (f n) = w

theorem on_line : ∃ c : Program, Runs c (Nat.unpaired answer) ∧
    Runs c (Nat.unpaired pair) ∧ Runs c join ∧ Runs c power ∧
    ∀ f : ℕ → ℕ, Primrec f → Runs c f := by
  obtain ⟨c,h⟩ := universal
  have run (f : ℕ → ℕ) (pr : Primrec f) : Runs c f := by
    obtain ⟨p,hp⟩ := h (f : ℕ →. ℕ) pr.to_comp
    refine ⟨p, fun n w => ?_⟩
    rw [hp]
    change (∃ m ∈ Part.some (f n), output c m = w) ↔ _
    simp
  exact ⟨c,run _ (Primrec₂.unpaired.mpr effective_answer),
    run _ (Primrec₂.unpaired.mpr pairing),run _ effective_union,run _ effective_power,run⟩

end
end ReasonProblem.HF
