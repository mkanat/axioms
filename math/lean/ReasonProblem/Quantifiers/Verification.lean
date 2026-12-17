import ReasonProblem.Quantifiers.Systems
import ReasonProblem.Quantifiers.Beyond
import ReasonProblem.Quantifiers.Converse
import ReasonProblem.Quantifiers.Run

/-! The interpretation, including both sides of the initial class,
can use the very same positive search program for every row. -/
namespace ReasonProblem.Quantifiers
open StabilitySearch Completions Possibility
noncomputable section

variable {S X : Type} {d r : S → Replies}

def Verifies (r : S → Replies) (c : X → Replies) (P : X → Prop) :=
  ∃ t : S, ∀ x, P x ↔ ∃ s : S, ∀ i : Current.Count,
    Decision.Returns answer Execution.program (Higher.bundle (r t) (Higher.join (c x) (r s)))
      (Execution.start i) true

theorem verification (a : Valid d) (surj : Function.Surjective r) (c : X → Replies)
    (P : X → Prop) : At d 1 c P ↔ Verifies r c P := by
  rw [describes a surj 0]
  apply exists_congr
  intro t
  apply forall_congr'
  intro x
  apply iff_congr Iff.rfl
  rw [test]
  apply exists_congr
  intro s
  constructor
  · intro h i
    have z := (Execution.execution _ _ (Current.standard i) true).mpr ⟨rfl,h (Current.standard i)⟩
    simpa only [Equiv.symm_apply_apply] using z
  exact fun k i => ((Execution.execution _ _ i true).mp (k _)).2

theorem both_runs (a : Valid d) (surj : Function.Surjective r) (P : S → Prop) :
    Generated d P ↔ Verifies r d P ∧ Verifies r d (fun s => ¬P s) :=
  (two_sides a P).trans (and_congr (verification a surj _ _) (verification a surj _ _))

theorem ordinary (P : World → Prop) :
    Generated Higher.all P ↔ Verifies decode Higher.all P ∧
      Verifies decode Higher.all (fun s => ¬P s) :=
  both_runs full realizes P

theorem three (n : ℕ) :
    Increases (Higher.all (J := I)) n ∧
    ∀ P : World → Prop, At (Higher.all (J := I)) (n+1) Higher.all P ↔
      ∃ t, ∀ x, P x ↔ test decode n t (Higher.all x) :=
  ⟨increases full n,describes full realizes n Higher.all⟩

end
end ReasonProblem.Quantifiers
