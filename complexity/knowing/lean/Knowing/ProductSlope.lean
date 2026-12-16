import Knowing.ProductBoxes

/-! # Choosing four multipliers for a dense portion of the first operands -/

noncomputable section
namespace Knowing.Routing
open Finset
open scoped Classical

variable {X : Type} [Fintype X] {M h T B F : ℕ} {A : X → Finset ℕ}

def commonInputs (A : X → Finset ℕ) (h : ℕ) (v : ℕ × ℕ × ℕ) :=
  univ.filter fun x => slope h (A x) v

theorem fourth_sum (n : X → ℕ) :
    (∑ x, n x)^4 ≤ Fintype.card X^3 * ∑ x, n x^4 := by
  have sq (m : X → ℕ) :
      (∑ x, m x)^2 ≤ Fintype.card X * ∑ x, m x^2 := by
    simpa using sum_mul_sq_le_sq_mul_sq univ (fun _ : X => (1:ℕ)) m
  calc
    _ = ((∑ x, n x)^2)^2 := by ring
    _ ≤ _ := Nat.pow_le_pow_left (sq n) 2
    _ = Fintype.card X^2 * (∑ x, n x ^ 2)^2 := by ring
    _ ≤ _ := Nat.mul_le_mul_left _ (sq (fun x => n x^2))
    _ = _ := by simp only [← pow_mul]; ring_nf

private theorem by_base (h M T : ℕ) (A : X → Finset ℕ) :
    ∑ x, (atSlope M h (range T) (A x)).card =
      ∑ v ∈ axes M (range T), (commonInputs A h v).card := by
  simp only [atSlope,commonInputs,card_filter]
  rw [sum_comm]

def excluded (B F : ℕ) := range F ∪ (range F).image (B * ·)

theorem small_exclusion (B F : ℕ) : (excluded B F).card ≤ 2*F := by
  refine (card_union_le _ _).trans ((Nat.add_le_add_left card_image_le _).trans ?_)
  rw [card_range,two_mul]

theorem valid_slope {t : ℕ} (size : T = B*F) (ht : t < T) (allowed : t ∉ excluded B F) :
    F ≤ t ∧ ¬B ∣ t := by
  refine ⟨le_of_not_gt (fun lt => allowed (mem_union_left _ (mem_range.mpr lt))),?_⟩
  rintro ⟨a,rfl⟩
  rw [size] at ht
  have lt : a < F := lt_of_not_ge fun g => ht.not_ge (Nat.mul_le_mul_left _ g)
  exact allowed (mem_union_right _ (mem_image.mpr ⟨a,mem_range.mpr lt,rfl⟩))

private theorem count_slopes {L : ℕ}
    (none : ∀ v ∈ axes M (range T), v.1 ∉ excluded B F →
      (commonInputs A h v).card ≤ L) :
    ∑ x, (atSlope M h (range T) (A x)).card ≤
      T*M^2*L + 2*F*M^2*Fintype.card X := by
  rw [by_base]
  let bad := axes M (excluded B F)
  let all := axes M (range T)
  have each v (hv : v ∈ all) : (commonInputs A h v).card ≤
      L + (if v ∈ bad then Fintype.card X else 0) := by
    split
    · exact (card_le_univ _).trans (by omega)
    · rename_i no
      exact (none v hv fun t => no (mem_product.mpr ⟨t,(mem_product.mp hv).2⟩)).trans (by omega)
  have inc := sum_le_sum each
  rw [sum_add_distrib,sum_const,smul_eq_mul,← sum_filter,sum_const,smul_eq_mul] at inc
  have sub : (all.filter fun v => v ∈ bad) ⊆ bad := fun _ hv => (mem_filter.mp hv).2
  refine inc.trans (Nat.add_le_add (Nat.mul_le_mul_right _ ?_) (Nat.mul_le_mul_right _
    ((card_le_card sub).trans ?_)))
  · simp [all,axes,sq]
  · simpa only [bad,axes,card_product,card_range,sq] using Nat.mul_le_mul_right (M*M)
      (small_exclusion B F)

/-- With M ≤ hT and T = BF, these integer inequalities suffice
to find a slope of the desired magnitude and 2-adic valuation. -/
def collision_room (R M h T F L hits : ℕ) :=
  R^3 * (2*M*h*(R*M^2 + 2*(T*M^2*L+2*F*M^2*R))) < hits^4

theorem common_slope {L : ℕ} (small : ∀ x, A x ⊆ range M)
    (pos : 0 < h) (width : M ≤ h*T) (size : T = B*F)
    (enough : collision_room (Fintype.card X) M h T F L (∑ x, (A x).card)) :
    ∃ t c d : ℕ, t < T ∧ F ≤ t ∧ ¬B ∣ t ∧
      L < (commonInputs A h (t,c,d)).card := by
  by_contra! no
  have low (v) (hv : v ∈ axes M (range T)) (e : v.1 ∉ excluded B F) :
      (commonInputs A h v).card ≤ L := by
    have lt := mem_range.mp (mem_product.mp hv).1
    obtain ⟨hF,nodiv⟩ := valid_slope size lt e
    exact no v.1 v.2.1 v.2.2 lt hF nodiv
  have upper := count_slopes low
  have per x : (A x).card^4 ≤
      2*M*h*(M^2 + 2*(atSlope M h (range T) (A x)).card) :=
    (fourth_power (small x) pos).trans
      (Nat.mul_le_mul_left _ (Nat.add_le_add_left (difference_bound (small x) width) _))
  refine enough.not_ge ((fourth_sum _).trans (Nat.mul_le_mul_left _
    ((sum_le_sum (fun x _ => per x)).trans ?_)))
  rw [← mul_sum,sum_add_distrib,sum_const,card_univ,smul_eq_mul,← mul_sum]
  exact Nat.mul_le_mul_left _ (Nat.add_le_add_left (Nat.mul_le_mul_left _ upper) _)

end Knowing.Routing
