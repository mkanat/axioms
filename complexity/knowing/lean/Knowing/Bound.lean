import Knowing.Survival

/-!
# A finite bound for one triple and for a family of triples

The theorem places no computational restriction on a part of a triple.
An explanation must work on *every* graph agreeing with its tests.
We count explanations on permutation matrices only.
-/

noncomputable section
open scoped Classical
namespace Knowing.Split
open Finset
variable {V : Type} [Fintype V] [DecidableEq V]

def penalty (z : ℝ) (w : ℕ) := (1 - (1+z)⁻¹)^(2*w)

theorem cost_nonneg (n d : ℕ) (z : ℝ) : 0 ≤ cost n d z := by unfold cost; positivity

theorem one_triple {d w : ℕ} {f : Triple V} (hf : Sound f)
    (s : Finset (Equiv.Perm V)) (a : Equiv.Perm V → Tests V)
    (ha : ∀ σ ∈ s, Explains f d w σ (a σ)) {z : ℝ} (hz : 0 ≤ z)
    {B : ℝ} (hB : 0 ≤ B) (bound : RowBound V d w z B) :
    s.card * penalty z w ≤ B := by
  by_cases he : s.Nonempty
  case neg =>
    rw [not_nonempty_iff_eq_empty.mp he, card_empty, Nat.cast_zero, zero_mul]
    exact hB
  let n := Fintype.card V
  let p := (1+z)⁻¹
  have hp : 0 < p := by unfold p; positivity
  have hp' : p ≤ 1 := inv_le_one_of_one_le₀ (by linarith)
  have eq : p⁻¹ = 1+z := inv_inv _
  let A (σ : Equiv.Perm V) := survives (a σ) σ
  have lower : (s.card : ℝ) * (p^n * (1-p)^w) ≤ ∑ σ ∈ s, prob p (A σ) := by
    rw [← nsmul_eq_mul, ← sum_const]
    exact sum_le_sum (fun σ hσ => pass_one hp hp' (ha σ hσ))
  have pos : 0 < (s.card : ℝ) * (p^n)^2 :=
    mul_pos (Nat.cast_pos.mpr (card_pos.mpr he)) (by positivity)
  have one : 0 ≤ 1-p := sub_nonneg.mpr hp'
  refine (mul_le_mul_iff_right₀ pos).mp ?_
  calc
    _ = ((s.card : ℝ) * (p^n * (1-p)^w))^2 := by
      change _ * (_ * (1-p)^(2*w)) = _
      rw [Nat.mul_comm 2, pow_mul]
      ring
    _ ≤ (∑ σ ∈ s, prob p (A σ))^2 := pow_le_pow_left₀ (by positivity) lower _
    _ ≤ _ := by
      refine le_trans (second_moment hp.le hp' s A) ?_
      refine le_trans (sum_le_sum (fun σ hσ => pass_row hp hp' eq hf bound s a ha σ hσ)) ?_
      rw [sum_const, nsmul_eq_mul, mul_assoc]

def covered {I : Type} [Fintype I] (F : I → Triple V) (d w : ℕ) :=
  univ.filter (fun σ : Equiv.Perm V => ∃ i s, Explains (F i) d w σ s)

theorem counted {I : Type} [Fintype I] {F : I → Triple V} (hf : ∀ i, Sound (F i))
    (d w : ℕ) {z : ℝ} (hz : 0 ≤ z)
    {B : ℝ} (hB : 0 ≤ B) (rows : RowBound V d w z B) :
    (covered F d w).card * penalty z w ≤ Fintype.card I * B := by
  let t (i : I) := univ.filter (fun σ : Equiv.Perm V => ∃ s, Explains (F i) d w σ s)
  have cover : covered F d w ⊆ univ.biUnion t := by
    intro σ hσ
    obtain ⟨i,s,h⟩ := (mem_filter.mp hσ).2
    exact mem_biUnion.mpr ⟨i,mem_univ _,mem_filter.mpr ⟨mem_univ _,s,h⟩⟩
  have bound (i : I) : (t i).card * penalty z w ≤ B := by
    have pick (σ) : ∃ s, σ ∈ t i → Explains (F i) d w σ s := by
      by_cases hσ : σ ∈ t i
      · obtain ⟨s,hs⟩ := (mem_filter.mp hσ).2
        exact ⟨s,fun _ => hs⟩
      · exact ⟨⟨fun _ => 0,∅,∅⟩,fun h => (hσ h).elim⟩
    choose a ha using pick
    exact one_triple (hf i) _ a ha hz hB rows
  have pos : 0 ≤ penalty z w := by
    have h : (1+z)⁻¹ ≤ 1 := inv_le_one_of_one_le₀ (by linarith)
    exact pow_nonneg (sub_nonneg.mpr h) _
  refine le_trans (mul_le_mul_of_nonneg_right
    (Nat.cast_le.mpr (le_trans (card_le_card cover) card_biUnion_le)) pos) ?_
  rw [Nat.cast_sum, sum_mul]
  refine le_trans (sum_le_sum (fun i _ => bound i)) ?_
  rw [sum_const, card_univ, nsmul_eq_mul]

theorem dictionary {I : Type} [Fintype I] {F : I → Triple V} (hf : ∀ i, Sound (F i))
    (d w : ℕ) {z : ℝ} (hz : 0 ≤ z) :
    (covered F d w).card * penalty z w ≤ Fintype.card I * cost (Fintype.card V) d z := by
  exact counted hf d w hz (cost_nonneg _ _ _) (hamming_bound hz)

end Knowing.Split
