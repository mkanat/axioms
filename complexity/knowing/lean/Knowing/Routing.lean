import Knowing.MaskMoments

/-! # Randomly replacing transmissions by the original bits -/

noncomputable section
namespace Knowing.Deform
open Finset
open scoped Classical symmDiff

variable {V G : Type} [Fintype V] [DecidableEq V] [DecidableEq G]

def moving (s d : V → G) := univ.filter fun i => d i ≠ s i

def fiber (s : V → G) (g : G) := univ.filter fun i => s i = g

def target (s d : V → G) (x : Finset V) (i : V) := if i ∈ x then d i else s i

def net (s d : V → G) (g : G) : ℤ := (fiber d g).card - (fiber s g).card

def leaves (s d : V → G) (g : G) := (moving s d).filter fun i => s i = g

/-- Flipping every outgoing switch of one group changes its load by a sum of
independent signs, even if this group has many more arrivals than departures. -/
private theorem changeLoad (s d : V → G) (g : G) (x : Finset V) :
    net s (target s d (flip (leaves s d g) x)) g - net s (target s d x) g =
      walk (leaves s d g) x := by
  have count (p : V → G) : ((fiber p g).card:ℤ) =
      ∑ i, (if p i = g then 1 else 0) := by
    rw [← sum_filter]
    simp [fiber]
  rw [net,net,sub_sub_sub_cancel_right, count,count,← sum_sub_distrib,
    walk,leaves,moving,filter_filter,sum_filter]
  apply sum_congr rfl
  intro i _
  simp only [target,flip,Equiv.coe_fn_mk,mem_symmDiff,mem_filter,mem_univ,true_and]
  by_cases h : s i = g
  · by_cases j : d i = g <;> by_cases q : i ∈ x <;> simp [h,j,q]
  · by_cases q : i ∈ x <;> simp [h,q]

private theorem localCharge (s d : V → G) (g : G) (A : ℤ) (pos : 0 < A)
    (cap : 2*((fiber s g).card:ℤ) ≤ A^2) :
    volume V * (leaves s d g).card ≤ 4*A*∑ x, |net s (target s d x) g| := by
  have sub : leaves s d g ⊆ fiber s g :=
    fun _ hi => mem_filter.mpr ⟨mem_univ _,(mem_filter.mp hi).2⟩
  have h := fluctuation (leaves s d g) A pos (by
    exact le_trans (by exact_mod_cast Nat.mul_le_mul_left 2 (card_le_card sub)) cap)
  let z (x : Finset V) := |net s (target s d x) g|
  have pt (x : Finset V) : |walk (leaves s d g) x| ≤ z (flip (leaves s d g) x) + z x := by
    rw [← changeLoad]
    exact abs_sub _ _
  have b := sum_le_sum (s:=univ) fun x _ => pt x
  rw [sum_add_distrib, Equiv.sum_comp (flip (leaves s d g)) z] at b
  refine h.trans ((mul_le_mul_of_nonneg_left b (by positivity : 0 ≤ 2*A)).trans ?_)
  unfold z
  exact le_of_eq (by ring)

variable [Fintype G]

def over (s d : V → G) := univ.filter fun g => 0 < net s d g

def inGroups (s : V → G) (H : Finset G) := univ.filter fun i => s i ∈ H

def extra (s d : V → G) : ℤ :=
  (inGroups d (over s d)).card - (inGroups s (over s d)).card

omit [DecidableEq V] [Fintype G] in
private theorem netSum (s d : V → G) (H : Finset G) :
    (∑ g ∈ H, net s d g) = ((inGroups d H).card:ℤ) - (inGroups s H).card := by
  simp only [net, fiber, sum_sub_distrib, ← Nat.cast_sum, sum_card_fiberwise_eq_card_filter, inGroups]

omit [DecidableEq V] in
private theorem absolute (s d : V → G) : ∑ g, |net s d g| = 2 * extra s d := by
  have h : ∑ g, net s d g = 0 := by rw [netSum]; simp [inGroups]
  have a (g) : |net s d g| = 2*(if 0 < net s d g then net s d g else 0) - net s d g := by
    split
    next p => rw [abs_of_pos p]; ring
    next p => rw [abs_of_nonpos (le_of_not_gt p)]; ring
  simp_rw [a]
  rw [sum_sub_distrib,h,sub_zero,← mul_sum,← sum_filter,netSum]
  rfl

/-- Count every moved output, with no restriction on the destination sizes. -/
theorem switches (s d : V → G) (A : ℤ) (pos : 0 < A)
    (cap : ∀ g, 2*((fiber s g).card:ℤ) ≤ A^2) :
    volume V * (moving s d).card ≤ 8*A*∑ x, extra s (target s d x) := by
  have h := sum_le_sum (s:=univ) fun g _ => localCharge s d g A pos (cap g)
  have dep : ∑ g, (leaves s d g).card = (moving s d).card :=
    (card_eq_sum_card_fiberwise (f:=s) (t:=univ) fun _ _ => mem_univ _).symm
  rw [← mul_sum, ← Nat.cast_sum,dep,← mul_sum,sum_comm] at h
  simp_rw [absolute,← mul_sum] at h
  exact h.trans_eq (by ring)

end Knowing.Deform
