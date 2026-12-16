import Knowing.Tolerance

/-! # Sharpness of the mass threshold, even with only negative pins -/

noncomputable section
namespace Knowing.Mass
open Finset Matching
open scoped Classical

variable {V : Type} [Fintype V] [DecidableEq V]

theorem balanced_area (n : ℕ) : (n+1)/2 * ((n+2)/2) = threshold n := by
  unfold threshold
  rcases Nat.even_or_odd n with ⟨k,rfl⟩|⟨k,rfl⟩
  · rw [show (k+k+1)/2 = k by omega, show (k+k+2)/2 = k+1 by omega]
    have : (k+k+1)^2 = 4*(k*(k+1))+1 := by ring
    omega
  · rw [show (2*k+1+1)/2 = k+1 by omega, show (2*k+1+2)/2 = k+1 by omega]
    have : (2*k+1+1)^2 = 4*((k+1)*(k+1)) := by ring
    omega

def avoid (A B : Finset V) : Graph V := fun i j => ¬(i ∈ A ∧ j ∈ B)

theorem impossible {A B : Finset V} (size : A.card + B.card = Fintype.card V + 1) :
    ¬perfect (avoid A B) := by
  rintro ⟨σ,h⟩
  have sub : A.image σ ⊆ Bᶜ := by
    intro j hj
    obtain ⟨i,hi,rfl⟩ := mem_image.mp hj
    exact mem_compl.mpr fun hb => h i ⟨hi,hb⟩
  have le := card_le_card sub
  rw [card_image_of_injective _ σ.injective] at le
  have := card_add_card_compl B
  omega

private def base (A B : Finset V) (i j : V) : ℝ :=
  if i ∈ A then (if j ∈ B then 1 else B.card)
  else (if j ∈ B then A.card else 0)

private theorem row {A B : Finset V} (size : A.card + B.card = Fintype.card V + 1) (i : V) :
    ∑ j, base A B i j = (A.card:ℝ)*B.card := by
  have eq : (A.card:ℝ) = Bᶜ.card + (1:ℝ) := by
    have := card_add_card_compl B
    exact_mod_cast (show A.card = Bᶜ.card + 1 by omega)
  by_cases hi : i ∈ A
  · rw [← sum_add_sum_compl B]
    have h₁ : ∑ j ∈ B, base A B i j = (B.card:ℝ) := by
      rw [show (B.card:ℝ) = ∑ _j ∈ B, (1:ℝ) by simp]
      exact sum_congr rfl fun j hj => by simp [base,hi,hj]
    have h₂ : ∑ j ∈ Bᶜ, base A B i j = (Bᶜ.card:ℝ) * B.card := by
      rw [← nsmul_eq_mul, ← sum_const]
      exact sum_congr rfl fun j hj => by simp [base,hi,mem_compl.mp hj]
    rw [h₁,h₂,eq]
    ring
  simp [base,hi,mul_comm]

theorem false_positive {A B : Finset V} (size : A.card + B.card = Fintype.card V + 1)
    {D : ℝ} (hd : 0 ≤ D) (lt : D < (A.card:ℝ)*B.card) : Feasible (avoid A B) D := by
  let M := (A.card:ℝ)*B.card
  have diff : 0 < M-D := sub_pos.mpr lt
  let L := (D+1)/(M-D)
  have pos : 0 < L := div_pos (by linarith) diff
  let x := fun i j => L * base A B i j + 1
  have hm : 0 < M := lt_of_le_of_lt hd lt
  refine ⟨x,L*M + Fintype.card V,⟨by positivity,?_,?_,?_⟩,?_⟩
  · intro i j
    unfold x base
    split_ifs <;> positivity
  · intro i
    simp [x,sum_add_distrib,← mul_sum,row size,M]
  · intro j
    have eq (i : V) : base A B i j = base B A j i := by
      unfold base
      split_ifs <;> rfl
    simp [x,sum_add_distrib,eq,← mul_sum,row ((Nat.add_comm ..).trans size),M,
      mul_comm (B.card:ℝ)]
  intro i j h
  obtain ⟨ia,jb⟩ := not_not.mp h
  have he : L*(M-D) = D+1 := div_mul_cancel₀ _ diff.ne'
  simp only [x, base, ite_eq_left ia, ite_eq_left jb]
  linarith [Nat.cast_nonneg (α:=ℝ) (Fintype.card V)]

theorem sharp [Nonempty V] {D : ℝ} (hd : 0 ≤ D) :
    (∀ g : Graph V, Feasible g D → perfect g) ↔ (threshold (Fintype.card V):ℝ) ≤ D := by
  refine ⟨fun h => ?_, fun le _ => necessary le⟩
  by_contra! lt
  let n := Fintype.card V
  have hn : 0 < n := Fintype.card_pos
  obtain ⟨A,_,ha⟩ := exists_subset_card_eq
    (show (n+1)/2 ≤ (univ : Finset V).card by rw [card_univ]; change (n+1)/2 ≤ n; omega)
  obtain ⟨B,_,hb⟩ := exists_subset_card_eq
    (show (n+2)/2 ≤ (univ : Finset V).card by rw [card_univ]; change (n+2)/2 ≤ n; omega)
  have he : A.card + B.card = n+1 := by omega
  have area : (A.card:ℝ)*B.card = threshold n := by
    exact_mod_cast (show A.card * B.card = threshold n by rw [ha,hb,balanced_area])
  exact impossible he (h _ (false_positive he hd (by rw [area]; exact lt)))

end Knowing.Mass
