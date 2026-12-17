import ReasonProblem.Continuum.Approach
import Mathlib.Algebra.Field.TransferInstance

/-! Transfer the field identities for the algebra of rational sequences.
The order is the inclusion order of the original responses. -/
namespace ReasonProblem.Continuum
open Continuum.Order CauSeq.Completion
noncomputable section

abbrev Classes := Cauchy (abs : ℚ → ℚ)

def arithmetic : Number ≃ Classes where
  toFun x := mk (sample x)
  invFun := Quotient.lift ofSeq (fun _ _ h => same_seq.mpr h)
  left_inv := sample_spec
  right_inv := by
    intro z
    refine Quotient.inductionOn z (fun u => ?_)
    exact mk_eq.mpr (show sample (ofSeq u) ≈ u from same_seq.mp (sample_spec _))

theorem as_class (u : Seq) : arithmetic (ofSeq u) = mk u :=
  arithmetic.apply_symm_apply (mk u)

instance field : Field Number := arithmetic.field

theorem add (u v : Seq) : ofSeq u + ofSeq v = ofSeq (u+v) := by
  change arithmetic.symm (arithmetic (ofSeq u) + arithmetic (ofSeq v)) = _
  rw [as_class,as_class]
  rfl

theorem neg (u : Seq) : -ofSeq u = ofSeq (-u) := by
  change arithmetic.symm (-arithmetic (ofSeq u)) = _
  rw [as_class]
  rfl

theorem mul (u v : Seq) : ofSeq u * ofSeq v = ofSeq (u*v) := by
  change arithmetic.symm (arithmetic (ofSeq u) * arithmetic (ofSeq v)) = _
  rw [as_class,as_class]
  rfl

theorem inv (u : Seq) (h : ¬u.LimZero) : (ofSeq u)⁻¹ = ofSeq (CauSeq.inv u h) := by
  change arithmetic.symm ((arithmetic (ofSeq u))⁻¹) = _
  rw [as_class,inv_mk h]
  rfl

theorem nought : ofSeq (0 : Seq) = 0 := rfl
theorem unit : ofSeq (1 : Seq) = 1 := rfl
theorem cast (q : ℚ) : (q : Number) = rat q := fixed q

instance linear : LinearOrder Number where
  le := incl
  le_refl _ _ h := h
  le_trans _ _ _ h k p a := k p (h p a)
  le_antisymm _ _ h k := same fun p => ⟨h p,k p⟩
  le_total x y := by
    obtain ⟨u,rfl⟩ := all_values x
    obtain ⟨v,rfl⟩ := all_values y
    exact (CauSeq.le_total u v).imp seq_order.mpr seq_order.mpr
  toDecidableLE := Classical.decRel _

theorem ordered {u v : Seq} : ofSeq u ≤ ofSeq v ↔ u ≤ v := seq_order

theorem strict {u v : Seq} : ofSeq u < ofSeq v ↔ u < v := by
  rw [lt_iff_le_not_ge,lt_iff_le_not_ge,ordered,ordered]

theorem positive_iff {u : Seq} : 0 < ofSeq u ↔ u.Pos := by
  rw [← nought,strict]
  change (u-0).Pos ↔ _
  rw [sub_zero]

instance order_add : IsOrderedAddMonoid Number where
  add_le_add_left x y h z := by
    obtain ⟨u,rfl⟩ := all_values x
    obtain ⟨v,rfl⟩ := all_values y
    obtain ⟨w,rfl⟩ := all_values z
    rw [add,add,ordered]
    rcases ordered.mp h with t|t
    · left
      change ((v+w)-(u+w)).Pos
      rw [add_sub_add_right_eq_sub]
      exact t
    exact Or.inr (CauSeq.add_equiv_add t (Setoid.refl w))

instance zero_one : ZeroLEOneClass Number where
  zero_le_one := by
    rw [← nought,← unit,ordered]
    exact CauSeq.const_le.mpr zero_le_one

instance ordered_field : IsStrictOrderedRing Number := by
  apply IsStrictOrderedRing.of_mul_pos
  intro x y h k
  obtain ⟨u,rfl⟩ := all_values x
  obtain ⟨v,rfl⟩ := all_values y
  rw [mul,positive_iff]
  exact CauSeq.mul_pos (positive_iff.mp h) (positive_iff.mp k)

end
end ReasonProblem.Continuum
