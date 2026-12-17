import Knowing.OmitSelector
import Knowing.PowerSeparation

/-! # Two small labels specify a word with few coordinate agreements -/

noncomputable section
namespace Knowing.RetainedClique
open Finset Knowing.CliqueBits Knowing.CircuitBanks
open scoped Classical

open Polynomial Knowing.Feedback Knowing.Hash
variable {F I : Type} [Field F] {d : ℕ}

def concat (F : Type) [Field F] (t : Index (Bits d)) : F[X] :=
  poly F t.1 + X ^ d * poly F t.2

theorem concat_degree (t : Index (Bits d)) : (concat F t).natDegree ≤ 2*d := by
  refine (natDegree_add_le _ _).trans (max_le ?_ ?_)
  · exact (degree_le _).trans (by omega)
  refine (natDegree_mul_le ..).trans ?_
  rw [natDegree_X_pow,two_mul]
  exact Nat.add_le_add_left (degree_le _) _

theorem concat_inj (F : Type) [Field F] : Function.Injective (concat (d:=d) F) := by
  rintro ⟨a,b⟩ ⟨u,v⟩ eq
  change poly F a + X ^ d * poly F b = poly F u + X ^ d * poly F v at eq
  have e : a = u := by
    ext i
    have h := congrArg (fun p : F[X] => p.coeff i.val) eq
    simp only [coeff_add,Feedback.coeff,coeff_X_pow_mul',not_le.mpr i.isLt,
      ite_false,add_zero] at h
    by_cases ha : i ∈ a <;> by_cases hu : i ∈ u <;> simp_all
  subst u
  have tails := mul_left_cancel₀ (pow_ne_zero d (X_ne_zero (R:=F))) (add_left_cancel eq)
  exact Prod.ext rfl (Feedback.distinct F tails)

def right (α : I → F) (i : I) (b : Bits d) := (poly F b).eval (α i)
def left (α : I → F) (i : I) (a : Bits d) (c : F) :=
  (poly F a).eval (α i) + (α i)^d*c

theorem code_value (α : I → F) (t : Index (Bits d)) (i : I) :
    part (left α) (right α) i t = (concat F t).eval (α i) := by
  simp [part,left,right,concat]

theorem agreements [Fintype I] {α : I → F} (inj : Function.Injective α)
    {t u : Index (Bits d)} (ne : t ≠ u) :
    #(univ.filter fun i => part (left α) (right α) i t = part (left α) (right α) i u) ≤
      2*d := by
  have nz := sub_ne_zero.mpr ((concat_inj F).ne ne)
  refine (card_le_natDegree_of_injOn_eval_eq_zero nz inj.injOn ?_).trans
    ((natDegree_sub_le _ _).trans (max_le (concat_degree _) (concat_degree _)))
  exact fun i h => by rw [eval_sub,← code_value,← code_value,(mem_filter.mp h).2,sub_self]

end Knowing.RetainedClique
