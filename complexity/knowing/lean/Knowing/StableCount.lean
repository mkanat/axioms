import Knowing.Discount
import Knowing.Sharp

/-! # Count permutations with a common invariant set -/

noncomputable section
namespace Knowing.Split
open Finset
variable {V : Type} [Fintype V] [DecidableEq V]

private theorem pooled {X I : Type} (s : Finset X) (J : Finset I) (w : X → ℝ)
    (pos : ∀ x, 0 ≤ w x) (P : I → X → Prop) (B : ℝ)
    (cover : ∀ x ∈ s, ∃ i ∈ J, P i x)
    (bound : ∀ i ∈ J, ∀ t : Finset X, (∀ x ∈ t, P i x) → ∑ x ∈ t, w x ≤ B) :
    ∑ x ∈ s, w x ≤ J.card * B := by
  classical
  calc
    _ ≤ ∑ i ∈ J, ∑ x ∈ s with P i x, w x := by
      simp_rw [sum_filter]
      rw [sum_comm]
      apply sum_le_sum
      intro x hx
      obtain ⟨i,hi,p⟩ := cover x hx
      have le := single_le_sum (f := fun j => if P j x then w x else 0)
        (fun j _ => by split; exact pos x; exact le_rfl) hi
      simpa only [ite_eq_left p] using le
    _ ≤ _ := by
      rw [← nsmul_eq_mul,← sum_const]
      exact sum_le_sum (fun i hi => bound i hi _ (fun _ h => (mem_filter.mp h).2))

theorem selected (z : ℝ) (hz : 0 ≤ z) (σ : Equiv.Perm V) (U : Finset V)
    (s : Finset (Equiv.Perm V)) (h : ∀ τ ∈ s, stable σ τ U) :
    (∑ τ ∈ s, (1+z)^common σ τ) ≤
      U.card.factorial * ((Fintype.card V-U.card).factorial : ℝ) * Real.exp (3*z) := by
  have matchAll (τ) (hτ : τ ∈ s) : word σ (two U) τ = two U := by
    funext i
    simp only [word,two,h τ hτ i]
  obtain ⟨a,b,c⟩ := two_sizes U
  have le := blocks z hz σ (two U) (two U) s matchAll
  rw [Fin.prod_univ_three,a,b,c,Nat.factorial_zero,mul_one,Nat.cast_mul] at le
  exact le

def layer (σ : Equiv.Perm V) (A R : Finset V) (b r : ℕ) (τ : Equiv.Perm V) :=
  ∃ x ∈ powersetCard b A ×ˢ powersetCard r R, stable σ τ (x.1 ∪ x.2)

theorem layer_sum (z : ℝ) (hz : 0 ≤ z) (σ : Equiv.Perm V) (A R : Finset V)
    {b r d : ℕ} (dis : Disjoint A R) (hn : 0 < Fintype.card V)
    (hd : 2*d ≤ Fintype.card V) (ha : A.card ≤ (Fintype.card V+1)/2) (hs : R.card ≤ d)
    (hb : minimum (Fintype.card V) d ≤ b)
    (s : Finset (Equiv.Perm V)) (h : ∀ τ ∈ s, layer σ A R b r τ) :
    (∑ τ ∈ s, (1+z)^common σ τ) ≤
      (Fintype.card V).factorial * shrink (Fintype.card V) d * Real.exp (3*z) := by
  let L := powersetCard b A ×ˢ powersetCard r R
  let B := (b+r).factorial * ((Fintype.card V-(b+r)).factorial : ℝ) * Real.exp (3*z)
  let P (x : Finset V × Finset V) (τ) := stable σ τ (x.1 ∪ x.2)
  calc
    _ ≤ L.card * B := by
      refine pooled s L _ (fun τ => by positivity) P B h ?_
      rintro ⟨C,D⟩ hm t ht
      obtain ⟨hc,he⟩ := mem_powersetCard.mp (mem_product.mp hm).1
      obtain ⟨hd',hf⟩ := mem_powersetCard.mp (mem_product.mp hm).2
      have bound := selected z hz σ (C ∪ D) t ht
      rw [card_union_of_disjoint (Disjoint.mono hc hd' dis), he,hf] at bound
      exact bound
    _ ≤ _ := by
      unfold L B
      rw [card_product,card_powersetCard,card_powersetCard,Nat.cast_mul,
        ← mul_assoc, ← mul_assoc]
      exact mul_le_mul_of_nonneg_right (layer_cost hn hd ha hs hb) (Real.exp_pos _).le

def large_cost (n d : ℕ) := 3 * (n+1:ℝ)^2 * ((n.factorial : ℝ) * shrink n d)

theorem stable_bound {z : ℝ} (hz : 0 ≤ z) (hn : 0 < Fintype.card V) {d w : ℕ}
    (hd : 2*d ≤ Fintype.card V) :
    RowBound V d w z (large_cost (Fintype.card V) d * Real.exp (3*z)) := by
  intro f hf σ a hσ s hs
  let n := Fintype.card V
  let J := (univ : Finset (Fin 3)) ×ˢ
    (range (n+1)).filter (fun b => minimum n d ≤ b) ×ˢ range (n+1)
  let P (x : Fin 3 × ℕ × ℕ) := layer σ (exclusive a x.1) a.repeated x.2.1 x.2.2
  let B := n.factorial * shrink n d * Real.exp (3*z)
  have cover (τ) (hτ : τ ∈ s) : ∃ x ∈ J, P x τ := by
    obtain ⟨_,_,hu,ss,su⟩ := hs τ hτ
    obtain ⟨t,C,D,hc,he,lo,st⟩ := invariant hf hσ hu ss su
    refine ⟨(t,C.card,D.card),mem_product.mpr ⟨mem_univ _,mem_product.mpr
      ⟨mem_filter.mpr ⟨mem_range.mpr (Nat.lt_succ_of_le (card_le_univ _)),lo⟩,
      mem_range.mpr (Nat.lt_succ_of_le (card_le_univ _))⟩⟩,
      (C,D),mem_product.mpr ⟨mem_powersetCard.mpr ⟨hc,rfl⟩,
        mem_powersetCard.mpr ⟨he,rfl⟩⟩, st⟩
  have bound : (∑ τ ∈ s, (1+z)^common σ τ) ≤ J.card * B := by
    refine pooled s J _ (fun _ => by positivity) P B cover ?_
    rintro ⟨t,b,r⟩ hm u hu
    have hb : minimum n d ≤ b :=
      (mem_filter.mp (mem_product.mp (mem_product.mp hm).2).1).2
    exact layer_sum z hz σ _ _ (r := r) (exclusive_disjoint a t) hn hd
      (exclusive_small hσ t) hσ.copies hb u hu
  have size : J.card ≤ 3*(n+1)^2 := by
    unfold J
    rw [card_product,card_product,card_univ,Fintype.card_fin,card_range,sq]
    exact Nat.mul_le_mul_left _ (Nat.mul_le_mul_right _ (by
      exact le_trans (card_filter_le _ _) (by rw [card_range])))
  refine le_trans bound (le_trans
    (mul_le_mul_of_nonneg_right (Nat.cast_le.mpr size)
      (by unfold B shrink; positivity)) (le_of_eq ?_))
  unfold B large_cost n
  push_cast
  ring

end Knowing.Split
