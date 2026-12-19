import ReasonProblem.Translation.Occurrence
import ReasonProblem.Derivation.Separate

/-! The three ranges are strictly different. -/
namespace ReasonProblem.Interpret.Recursive
open Current Script Simulate Derivation.Index Thirds

theorem extra_function : ∃ f : ℕ → ℕ, Computable f ∧ ∀ p : Code .num .num, numbers p ≠ f := by
  obtain ⟨f,c,e⟩ := select_report each (fun x =>
    let ⟨y,h,_⟩ := total x
    ⟨y,h⟩)
  refine ⟨f,c,?_⟩
  rintro p rfl
  apply no_single p
  intro x
  have h := e x
  unfold numbers at h
  rw [standard.symm_apply_apply] at h
  exact (standard.symm_apply_apply (eval p x)) ▸ h

theorem extra_value :
    Effective (supremum asksZero) ∧ ¬∃ x, value x = supremum asksZero := by
  refine ⟨(answers_iff _).mpr ⟨checkedReplies⟩,?_⟩
  exact fun h => outside ((search_iff _).mp ((coverage _).mp h))

theorem strict :
    (∀ x, Effective (value x)) ∧
    (∃ r : ℝ, Effective r ∧ ¬∃ x, value x = r) ∧
    (∃ r : ℝ, r ∈ Set.Icc (0 : ℝ) 1 ∧ ¬Effective r) :=
  ⟨fun x => direct ⟨x,rfl⟩,⟨_,extra_value⟩,⟨_,in_unit full,impossible⟩⟩

theorem two_sequences :
    (∃ f, Computable f ∧ Rate asksZero f) ∧
    (¬∃ r, asksZero.sequence.CauchyAt r) ∧
    (¬∃ f, Computable f ∧ Rate full f) :=
  ⟨(rate_iff _).mpr extra_value.1,
   fun ⟨_,h⟩ => Derivation.Index.no_name (asksZero.no_missing_if_rate h),
   Recursive.no_rate⟩

end ReasonProblem.Interpret.Recursive
