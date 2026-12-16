import Knowing.Shared

/-!
# One advice bound, with a different query allowance per program

The bijection separates out the choices on other lengths and the
previous layers. For each value of that side information there is a
new table. Its decoding condition suffices for the same upper bound.
-/

noncomputable section
namespace Knowing.Layers
open Finset Real
open scoped Classical

variable {A I X W Z J : Type} [Fintype A] [Fintype I] [Fintype W] [Fintype Z] [Fintype J]
  {S : I → Type} [∀ i, Fintype (S i)]

theorem sections {V : Type} [Fintype V] (e : Z × V ≃ W) (bad : W → Prop) (t : ℝ)
    (small : ∀ z, ((univ.filter fun v => bad (e (z,v))).card : ℝ) ≤ t * Fintype.card V) :
    ((univ.filter bad).card:ℝ) ≤ t * Fintype.card W := by
  rw [natCast_card_filter,← e.sum_comp (fun w => if bad w then (1:ℝ) else 0),
    Fintype.sum_prod_type,← Fintype.card_congr e,Fintype.card_prod,Nat.cast_mul]
  have h := sum_le_sum (s:=univ) (fun z _ => small z)
  simp only [natCast_card_filter,sum_const,nsmul_eq_mul,card_univ] at h
  exact h.trans_eq (by ring)

theorem one_length [Nonempty A] (e : Z × World (A → Bool) S ≃ W) (T : Z → Table (A → Bool) I X S)
    (bad : W → Prop) (f : J → W → A → Bool) {q : J → ℕ} {ε : J → ℝ} {δ m : ℝ}
    (few : Fintype.card J ≤ exp m)
    (cost : ∀ z j, Computes (T z) (1+δ) (q j) (fun v => f j (e (z,v))))
    (d : 0 ≤ δ) (a : ∀ j, 0 ≤ ε j)
    (rates : ∀ j, (q j:ℝ)*δ+2*m ≤ (ε j)^2*Fintype.card A/2)
    (hit : ∀ z v, bad (e (z,v)) → ∃ j, v.1 ∈ near (ε j) (f j (e (z,v)))) :
    ((univ.filter bad).card:ℝ) ≤ exp (-m) * Fintype.card W := by
  apply sections e
  intro z
  let M := Fintype.card (World (A → Bool) S)
  let g := fun j v => f j (e (z,v))
  have per (j) : ((Bad (ε j) (g j)).card:ℝ) ≤ M * exp (-(2*m)) := by
    by_cases b : ε j ≤ 1
    · exact (bad_count (cost z j) d (a j) b).trans
        (mul_le_mul_of_nonneg_left (exp_le_exp.mpr (by linarith [rates j])) (by positivity))
    have empty : Bad (ε j) (g j) = ∅ := by
      apply eq_empty_of_forall_notMem
      intro w hw
      have h := (near_iff ..).mp ((mem_successes ..).mp hw).2
      have t := h.trans ((Nat.cast_le (α:=ℝ)).mpr (card_filter_le _ _))
      rw [card_univ] at t
      have pos := (Nat.cast_pos (α:=ℝ)).mpr (Fintype.card_pos_iff.mpr
        (show Nonempty A from by assumption))
      nlinarith
    rw [empty,card_empty,Nat.cast_zero]
    positivity
  have sub : (univ.filter fun v => bad (e (z,v))) ⊆ univ.biUnion (fun j => Bad (ε j) (g j)) := by
    intro v hv
    obtain ⟨j,u⟩ := hit z v (mem_filter.mp hv).2
    exact mem_biUnion.mpr ⟨j,mem_univ _,(mem_successes ..).mpr ⟨mem_univ _,u⟩⟩
  have h := (Nat.cast_le.mpr (card_le_card sub)).trans (combine _ _ (fun j _ => per j))
  rw [card_univ] at h
  refine h.trans ((mul_le_mul_of_nonneg_right few (by positivity)).trans_eq ?_)
  rw [mul_left_comm,← exp_add,show m + -(2*m) = -m by ring,mul_comm]

end Knowing.Layers
