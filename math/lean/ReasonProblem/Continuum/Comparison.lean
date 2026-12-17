import ReasonProblem.Continuum.Suprema

/-! External comparison only. The ordered field laws, suprema and
convergence do not depend on this identification. -/
namespace ReasonProblem.Continuum
open Continuum.Order
noncomputable section

def ordinary : Number ≃+*o ℝ where
  toRingEquiv := arithmetic.ringEquiv.trans Real.ringEquivCauchy.symm
  map_le_map_iff' := by
    intro x y
    change Real.mk (sample x) ≤ Real.mk (sample y) ↔ x ≤ y
    rw [Real.mk_le,← ordered,sample_spec,sample_spec]

theorem answers_real (s : Line) (p : Request) :
    inspect s.val p ↔ (val p : ℝ) < ordinary (number s) := by
  change (number s).yes p ↔ _
  rw [← spellings,reads_lt,← map_lt_map_iff ordinary, map_ratCast]

theorem whole_line (r : ℝ) :
    ∃ s : Line, ∀ p, inspect s.val p ↔ (val p : ℝ) < r := by
  refine ⟨give (ordinary.symm r),fun p => ?_⟩
  rw [answers_real,recovers,ordinary.apply_symm_apply]

end
end ReasonProblem.Continuum
