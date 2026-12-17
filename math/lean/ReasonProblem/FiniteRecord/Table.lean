import ReasonProblem.FiniteRecord.Limits
import ReasonProblem.Translation.Single

/-! Realizing the reverse calculation on the already verified table.
The same table works for all records and all predicates. Only the
certificate description and the input vary. -/
namespace ReasonProblem.FiniteRecord
open ReasonSpace.Paper Classical Current Simulate Implementation
open Interpret.Recursive
noncomputable section

def value (P : ℕ → Prop) (i : ℕ) : ℕ := if P i then 1 else 0

theorem table :
    ∃ m : Device, m.Accurate ∧ ∀ P : ℕ → Prop, ComputablePred P →
      ∃ d : Certificate, ∀ {I : Type} [Fintype I] (s : Laws I) (a b c : I),
        a ≠ b → a ≠ c → b ≠ c → ∀ x, (∃ f, m.Stops s a b c (searchFor d x) f) ∧
          ∀ y, m.Returns s a b c (searchFor d x) y ↔ standard y = value P (standard x) := by
  obtain ⟨m,h⟩ := Implementation.single
  refine ⟨m,h,fun P p => ?_⟩
  have t : Computable (value P) := choose p (Computable.const _) (Computable.const _)
  obtain ⟨d,e⟩ := (total_graph _).mp t
  have u : d.Single := by
    intro x y z v w
    exact standard.injective (((e _ _).mp v).trans ((e _ _).mp w).symm)
  refine ⟨d,?_⟩
  intro I _ s a b c ab ac bc x
  obtain ⟨y,k⟩ := standard.surjective (value P (standard x))
  exact ⟨(Device.finds h s ab ac bc d x).1.mpr ⟨y,(e _ _).mpr k⟩,fun y =>
    (Device.exactly h s ab ac bc d u x y).trans (e _ _)⟩

end
end ReasonProblem.FiniteRecord
