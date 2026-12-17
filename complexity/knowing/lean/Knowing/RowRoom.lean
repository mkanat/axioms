import Knowing.ReadBatch

/-! # The remaining pool and the cost of the next step -/

noncomputable section
namespace Knowing.SparseQueries
open Finset
open scoped Classical

variable {R C : Type} [Fintype R] [DecidableEq R] [Fintype C] [DecidableEq C]
    {a a' : Weights R C} {P : Box R C} {t : ℕ} {H : ℝ}

omit [Fintype R] [DecidableEq R] [DecidableEq C] in
theorem seen_same (eq : ∀ s < t, a s = a' s) : seen a t = seen a' t := by
  have e : total a t = total a' t := by
    funext i j
    exact sum_congr rfl fun s h => by rw [eq s (mem_range.mp h)]
  funext i
  have h : primary a t i = primary a' t i := by
    ext j
    simp [primary,e]
  unfold seen
  rw [h]

omit [Fintype R] [DecidableEq R] in
theorem book_same (eq : ∀ s < t, a s = a' s) : book a t = book a' t := by
  funext i j
  refine sum_congr rfl fun s h => ?_
  have sub : ∀ u < s+1, a u = a' u := fun u hu =>
    eq u (lt_of_lt_of_le hu (mem_range.mp h))
  simp only [chargeAt,seen_same sub,eq s (mem_range.mp h)]

omit [Fintype R] [DecidableEq R] [DecidableEq C] in
theorem no_initial_reads [Nonempty C] (a : Weights R C) (i : R) : seen a 0 i = ∅ := by
  have card := Fintype.card_pos (α:=C)
  simp [seen,primary,total,not_lt.mpr (zero_le_one (α:=ℝ)),card.ne']

omit [Fintype R] [DecidableEq R] in
theorem room (free : Free (seen a (t+1)) P) (i : R) (u : Option C)
    (hd : chargeAt a t i u ≠ 0) (possible : u ∈ P i) :
    1 ≤ 2 / (Fintype.card C:ℝ) * (P i).card := by
  cases u with
  | none => simp [chargeAt] at hd
  | some c =>
    have out : c ∉ seen a (t+1) i := by
      intro yes
      exact hd (by simp [chargeAt,yes])
    have few : 2*(seen a (t+1) i).card < Fintype.card C := by
      unfold seen at out ⊢
      split <;> first | omega | simp_all
    have sub : (univ \ seen a (t+1) i).image some ⊆ P i := by
      intro j hj
      obtain ⟨d,h,rfl⟩ := mem_image.mp hj
      exact free i c out possible d (mem_sdiff.mp h).2
    have size := card_le_card sub
    rw [card_image_of_injective _ (Option.some_injective C),
      card_sdiff_of_subset (subset_univ _),card_univ] at size
    have strict : (0:ℝ) < Fintype.card C := by exact_mod_cast (show 0 < Fintype.card C by omega)
    rw [div_mul_eq_mul_div,le_div_iff₀ strict,one_mul]
    exact_mod_cast (show Fintype.card C ≤ 2*(P i).card by omega)

/-- All loads at a step are determined before any of its reads. -/
theorem book_step {k : ℕ} {B : Finset (Word R C)} {D : ℝ}
    (pos : ∀ i j, 0 ≤ a t i j) (cost : ∑ i, ∑ j, a t i j ≤ H)
    (free : Free (seen a (t+1)) P)
    (plan : Plan (2/(Fintype.card C:ℝ)) k P (book a (t+1)) D B) :
    Plan (2/(Fintype.card C:ℝ)) k P (book a t) (D+H) B := by
  have eq : book a (t+1) = fun i j => book a t i j + chargeAt a t i j :=
    funext fun i => funext fun j => sum_range_succ _ _
  rw [eq] at plan
  refine Plan.batch (fun i j => (charge_range pos i j).1) (room free) ?_ plan
  refine add_le_add le_rfl (le_trans ?_ cost)
  refine sum_le_sum fun i _ => ?_
  rw [Fintype.sum_option,show chargeAt a t i none = 0 from rfl,zero_add]
  exact sum_le_sum fun j _ => (charge_range pos i (some j)).2

end Knowing.SparseQueries
