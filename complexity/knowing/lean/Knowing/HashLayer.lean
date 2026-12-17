import Knowing.RepeatedBins

/-! # A short list of maps that detects every small set -/

noncomputable section
namespace Knowing.SparseParity
open Finset
open scoped Classical

open Hash

variable {N B g d : ℕ}

theorem one_miss (s : Bits N) (pos : 0 < B) (base : 0 < g) (size : 16*g*s.card ≤ B) :
    g^s.card * Advice.count (missed (B:=B) s)^4 ≤ (B^N)^4 := by
  let r := (s.card+3)/4
  let bad := Advice.count (missed (B:=B) s)
  have sub : r ≤ N := by
    have : s.card ≤ N := by simpa using card_le_univ s
    unfold r
    omega
  have count : (16*g)^r * bad ≤ 2^s.card * B^N := by
    calc
      _ ≤ (16*g)^r * (2^s.card * (B^(N-r)*s.card^r)) :=
        Nat.mul_le_mul_left _ (count_missed s pos)
      _ = 2^s.card * (B^(N-r)*(16*g*s.card)^r) := by rw [mul_pow]; ring
      _ ≤ 2^s.card * (B^(N-r)*B^r) :=
        Nat.mul_le_mul_left _ (Nat.mul_le_mul_left _ (Nat.pow_le_pow_left size _))
      _ = _ := by rw [← pow_add,Nat.sub_add_cancel sub]
  apply Nat.le_of_mul_le_mul_left _ (by positivity : 0 < (2^s.card)^4)
  rw [← mul_assoc,← pow_mul,mul_comm s.card 4,pow_mul,← mul_pow]
  refine (Nat.mul_le_mul_right _ (Nat.pow_le_pow_right (by positivity)
    (show s.card ≤ r*4 by unfold r; omega))).trans ?_
  rw [pow_mul,← mul_pow]
  exact (Nat.pow_le_pow_left count 4).trans_eq (by rw [mul_pow,← pow_mul 2,← pow_mul 2,mul_comm s.card])

def lost (s : Bits N) (f : Fin (12*d) → Draw N B) := ∀ i, missed s (f i)

theorem miss_all (s : Bits N) (pos : 0 < B) (base : 0 < g) (size : 16*g*s.card ≤ B)
    (bound : N ≤ g^d) :
    (N^s.card)^3 * Advice.count (lost (d:=d) (B:=B) s) ≤
      Fintype.card (Fin (12*d) → Draw N B) := by
  let bad := Advice.count (missed (B:=B) s)
  have eq : Advice.count (lost (d:=d) (B:=B) s) = bad^(12*d) := by
    unfold lost
    rw [Advice.count_pi (fun (_ : Fin (12*d)) => missed (B:=B) s)]
    simp [bad]
  rw [eq,Fintype.card_fun,Fintype.card_fin,show Fintype.card (Draw N B) = B^N by
    simp [Draw]]
  calc
    _ ≤ ((g^d)^s.card)^3 * bad^(12*d) :=
      Nat.mul_le_mul_right _ (Nat.pow_le_pow_left (Nat.pow_le_pow_left bound _) _)
    _ = (g^s.card * bad^4)^(3*d) := by
      rw [mul_pow,← pow_mul,← pow_mul,← pow_mul,← pow_mul]
      ring
    _ ≤ ((B^N)^4)^(3*d) := Nat.pow_le_pow_left (one_miss s pos base size) _
    _ = _ := by rw [← pow_mul _ 4]; ring

abbrev Maps (N B d : ℕ) := Fin (12*d) → Draw N B

theorem layer_lost {a j : ℕ} (pos : 0 < B) (base : 0 < g) (size : 16*g*a ≤ B)
    (bound : N ≤ g^d) (hj : 0 < j) :
    N^2 * Advice.count (fun f : Maps N B d =>
      ∃ s ∈ (univ : Bits N).powersetCard j, s.card ≤ a ∧ lost s f) ≤
      Fintype.card (Maps N B d) := by
  let U := (univ : Bits N).powersetCard j
  let P := fun (s : Bits N) (f : Maps N B d) => s.card ≤ a ∧ lost s f
  by_cases allowed : j ≤ a
  · let M := Fintype.card (Maps N B d)
    have one (s : Bits N) (hs : s ∈ U) : (N^j)^3 * Advice.count (P s) ≤ M := by
      have len := (mem_powersetCard.mp hs).2
      rw [← len]
      exact (Nat.mul_le_mul_left _ (Advice.count_mono (Q:=lost s) fun _ h => h.2)).trans
        (miss_all s pos base ((Nat.mul_le_mul_left _ (len.trans_le allowed)).trans size) bound)
    have enough : U.card ≤ N^j := by
      simp only [U,card_powersetCard,card_univ,Fintype.card_fin]
      exact Nat.choose_le_pow _ _
    by_cases hn : N = 0
    · simp [hn]
    apply Nat.le_of_mul_le_mul_left _ (by positivity : 0 < N^j)
    rw [← mul_assoc]
    have many : N^j * N^2 ≤ (N^j)^3 := by
      rw [← pow_add,← pow_mul]
      exact Nat.pow_le_pow_right (by omega) (by omega)
    refine (Nat.mul_le_mul many (Advice.count_sum U P)).trans ?_
    rw [mul_sum]
    exact (sum_le_sum one).trans (by rw [sum_const,smul_eq_mul]; exact Nat.mul_le_mul_right _ enough)
  have no : ∀ f : Maps N B d, ¬∃ s ∈ U, P s f := by
    rintro f ⟨s,hs,ha,_⟩
    exact allowed ((mem_powersetCard.mp hs).2.symm.trans_le ha)
  change N^2 * Advice.count (fun f => ∃ s ∈ U, P s f) ≤ _
  simp [Advice.count,no]


theorem layer {a : ℕ} (pos : 0 < B) (base : 0 < g) (size : 16*g*a ≤ B)
    (bound : N ≤ g^d) (large : 2 ≤ N) :
    ∃ f : Maps N B d, ∀ s : Bits N, s.Nonempty → s.card ≤ a →
      ∃ i, s.card ≤ 2*(oddBins (f i) s).card := by
  let P := fun j (f : Maps N B d) =>
    ∃ s ∈ (univ : Bits N).powersetCard (j+1), s.card ≤ a ∧ lost s f
  have ok (j) (_ : j ∈ range N) :
      N^2 * Advice.count (P j) ≤ Fintype.card (Maps N B d) :=
    layer_lost pos base size bound (Nat.succ_pos _)
  let M := Fintype.card (Maps N B d)
  have ub : N^2 * Advice.count (fun f => ∃ j ∈ range N, P j f) ≤ N*M := by
    refine (Nat.mul_le_mul_left _ (Advice.count_sum _ P)).trans ?_
    rw [mul_sum]
    exact (sum_le_sum ok).trans_eq (by rw [sum_const,card_range,smul_eq_mul])
  have full : 0 < M := by
    let : Nonempty (Fin B) := ⟨⟨0,pos⟩⟩
    exact Fintype.card_pos
  have few : Advice.count (fun f => ∃ j ∈ range N, P j f) < M :=
    Nat.lt_of_mul_lt_mul_left (ub.trans_lt (Nat.mul_lt_mul_of_pos_right (by nlinarith) full))
  rw [Advice.count_card,show M = (univ : Finset (Maps N B d)).card by rw [card_univ]] at few
  obtain ⟨f,mem,no⟩ := exists_mem_notMem_of_card_lt_card few
  refine ⟨f,fun s ne fit => ?_⟩
  by_contra! fail
  apply no
  have h := card_pos.mpr ne
  have le : s.card ≤ N := by simpa using card_le_univ s
  exact mem_filter.mpr ⟨mem,s.card-1,mem_range.mpr (by omega),s,
    mem_powersetCard.mpr ⟨subset_univ _,by omega⟩,fit,fail⟩

end Knowing.SparseParity
