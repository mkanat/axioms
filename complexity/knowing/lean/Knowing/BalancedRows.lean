import Knowing.LinearSample

/-! # Sparse generators for balanced codes and the limit of the parity test -/

noncomputable section
namespace Knowing.SparseParity
open Finset
open scoped Classical

open Batch Hash Pairs
open Feedback (BiasedAtMost)

variable {I : Type} [Fintype I] {m : ℕ}

def side (x : I → Bool) (b : Bool) := Advice.count fun i => x i = b

theorem sides (x : I → Bool) :
    side x false + side x true = Fintype.card I ∧
    (∑ i, sign (x i)) = (side x false:ℤ) - (side x true:ℤ) := by
  have eq : side x false + side x true = Fintype.card I := by
    unfold side
    rw [Advice.count_card,Advice.count_card]
    simpa using card_filter_add_card_filter_not (s:=univ) (fun i => x i = false)
  refine ⟨eq,?_⟩
  have e (i : I) : sign (x i) = (if x i = false then (1:ℤ) else 0) -
      (if x i = true then 1 else 0) := by
    cases x i <;> norm_num [sign]
  simp_rw [e]
  rw [sum_sub_distrib]
  simp [side,Advice.count_card]

theorem small_sample [Nonempty I] {X : I → Masks m} (balanced : BiasedAtMost 4 X) :
    ∃ f : Fin (32*(m+1)) → I, BiasedAtMost 2 (fun i => X (f i)) := by
  let A := (univ.filter (fun s : Bits m => s.Nonempty)) ×ˢ (univ : Finset Bool)
  let P := fun u : Bits m × Bool => fun i => parity u.1 (X i) = u.2
  have size : A.card ≤ 2^(m+1) := by
    rw [card_product,card_univ,Fintype.card_bool,pow_succ]
    exact Nat.mul_le_mul_right _
      ((card_filter_le ..).trans (by simp [Bits,Fintype.card_finset]))
  have rare (u) (hu : u ∈ A) : 8*Advice.count (P u) ≤ 5*Fintype.card I := by
    have ok := balanced u.1 (mem_filter.mp (mem_product.mp hu).1).2
    obtain ⟨both,eq⟩ := sides (fun i => parity u.1 (X i))
    rw [eq] at ok
    have upper := le_abs_self ((side (fun i => parity u.1 (X i)) false:ℤ) -
      (side (fun i => parity u.1 (X i)) true:ℤ))
    have lower := neg_le_abs ((side (fun i => parity u.1 (X i)) false:ℤ) -
      (side (fun i => parity u.1 (X i)) true:ℤ))
    change 8*side (fun i => parity u.1 (X i)) u.2 ≤ _
    cases u.2 <;> omega
  obtain ⟨f,good⟩ := sample_few A P size (Nat.succ_pos _) rare
  refine ⟨f,fun s ne => ?_⟩
  let x := fun j => parity s (X (f j))
  have le (b : Bool) : side x b < 24*(m+1) :=
    good (s,b) (mem_product.mpr ⟨mem_filter.mpr ⟨mem_univ _,ne⟩,mem_univ _⟩)
  obtain ⟨both,eq⟩ := sides x
  rw [Fintype.card_fin] at both
  change (2:ℤ)*|∑ j, sign (x j)| ≤ (Fintype.card (Fin (32*(m+1))):ℤ)
  rw [eq,Fintype.card_fin]
  have l := le false
  have r := le true
  rcases le_total (side x true) (side x false) with h|h
  · rw [abs_of_nonneg (by omega)]
    omega
  rw [abs_of_nonpos (by omega)]
  omega

theorem linear_obstruction {g d : ℕ} (base : 2 ≤ g) (pos : 0 < d) :
    ∃ (v : Board (g^d)) (X : Fin (32*(g^d+1)) → Masks (g^d)),
      (∀ i, (v i).card ≤ width d) ∧ BiasedAtMost 2 X ∧
      ∀ j, FitsOn v univ (toll g d*2) (X j) := by
  obtain ⟨v,few,family⟩ := obstruction base pos
  obtain ⟨I,inst,ne,X,bias,feasible⟩ := family 2
  obtain ⟨f,small⟩ := small_sample (X:=X) bias
  exact ⟨v,_,few,small,fun j => feasible (f j)⟩

theorem upper_bound {v : Board m} {X : I → Masks m} {b h k : ℕ}
    (pos : 0 < Fintype.card I) (pay : Budget b h k) (few : ∀ i, (v i).card ≤ h^2)
    (bias : BiasedAtMost 2 X) (possible : ∀ j, FitsOn v univ k (X j)) :
    m < count b h := by
  by_contra! many
  have ok : Valid v univ b h k := ⟨pay,by simpa,fun i _ => few i⟩
  obtain ⟨j,no⟩ := reject pos bias ok 0
  rw [add_zero,fits ok (possible j)] at no
  contradiction

end Knowing.SparseParity
