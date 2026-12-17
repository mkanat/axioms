import Knowing.BandRelation
import Knowing.Auxiliary

/-! # Finding a nonempty parity that has low weighted cost -/

noncomputable section
namespace Knowing.SparseParity
open Finset
open scoped Classical

open Blocks Batch Hash Fast

variable {m b h k : ℕ} (v : Board m) (s : Bits m)

def hits := (sites v).filter fun a => parity s (entry v a) = true

theorem in_hits (a : Word) : a ∈ hits v s ↔ parity s (entry v a) = true := by
  refine ⟨fun ha => (mem_filter.mp ha).2,fun yes => mem_filter.mpr ⟨?_,yes⟩⟩
  by_contra no
  have none (i : Fin m) (_ : i ∈ s) : entry v a i = 0 := by
    have : a ∉ v i := fun e => no (mem_biUnion.mpr ⟨i,mem_univ _,e⟩)
    simp [entry,this,show (0:Bool) = false from rfl]
  have empty : parity s (entry v a) = false := sum_eq_zero none
  simp [empty] at yes

theorem supported : hits v s ⊆ s.biUnion v := by
  intro a ha
  by_contra no
  have zero : parity s (entry v a) = false := by
    apply sum_eq_zero
    intro i hi
    have : a ∉ v i := fun e => no (mem_biUnion.mpr ⟨i,hi,e⟩)
    simp [entry,this,show (0:Bool) = false from rfl]
  exact Bool.false_ne_true (zero.symm.trans ((in_hits v s a).mp ha))

theorem light_column {v : Board m} {l : Loads} {r : Bits m} {j : ℕ}
    (pay : Budget b h k) (win : j ∈ winners v r l b h)
    (width : ∀ i ∈ r, (v i).card ≤ h^2) :
    let s := solve v (reduced v r l b h j)
    s.Nonempty ∧ s ⊆ r ∧
      64 * (k+1) * mass (hits v s) l ≤ mass (sites v) l := by
  let p := reduced v r l b h j
  let t := scale b j
  let s := solve v p
  have pos : 0 < t := scale_pos ..
  obtain ⟨sub,many,few,cover⟩ := reduce_spec pay win
  change 4*t ≤ p.1.card at many
  change p.2.card ≤ 3*t at few
  obtain ⟨ne,kept,num,zero⟩ := cancellation v p.1 p.2 (by omega)
  have inc : s ⊆ r := kept.trans sub
  refine ⟨ne,inc,?_⟩
  have low (a) (ha : a ∈ hits v s) : scale b (j+1) * 2^l a ≤ mass (sites v) l := by
    apply cheap (mem_filter.mp ha).1
    intro high
    obtain ⟨i,hi,mem⟩ := mem_biUnion.mp (supported v s ha)
    exact Bool.false_ne_true ((zero a (cover i (kept hi) (mem_inter.mpr ⟨mem,high⟩))).symm.trans
      ((in_hits v s _).mp ha))
  have total : scale b (j+1) * mass (hits v s) l ≤ (hits v s).card * mass (sites v) l := by
    rw [mass,mul_sum]
    exact (sum_le_sum low).trans_eq (by rw [sum_const,smul_eq_mul])
  have fewHits : (hits v s).card ≤ 4*t*h^2 :=
    (card_le_card (supported v s)).trans
      ((card_biUnion_le_card_mul s v (h^2) fun i hi => width i (inc hi)).trans
        (Nat.mul_le_mul_right _ (num.trans (by omega))))
  have cut : 64 * (k+1) * (hits v s).card ≤ scale b (j+1) := by
    calc
      _ ≤ 64 * (k+1) * (4*t*(h^2+1)) := Nat.mul_le_mul_left _
        (fewHits.trans (Nat.mul_le_mul_left _ (Nat.le_succ _)))
      _ = t * (256*(k+1)*(h^2+1)) := by ring
      _ ≤ _ := (Nat.mul_le_mul_left t pay.2).trans_eq (scale_next ..).symm
  apply Nat.le_of_mul_le_mul_left _ (scale_pos b (j+1))
  rw [mul_left_comm]
  exact (Nat.mul_le_mul_left _ total).trans (by rw [← mul_assoc]; exact Nat.mul_le_mul_right _ cut)

def Valid (v : Board m) (r : Bits m) (b h k : ℕ) : Prop :=
  Budget b h k ∧ count b h ≤ r.card ∧ ∀ i ∈ r, (v i).card ≤ h^2

theorem rare {v : Board m} {r : Bits m} (ok : Valid v r b h k) (l : Loads) :
    let s := check v r l b h
    s.Nonempty ∧ s ⊆ r ∧
      64 * (k+1) * mass (hits v s) l ≤ mass (sites v) l := by
  have ne := winner l ok.1.1 ok.2.1 ok.2.2
  simp only [check,dite_eq_left ne]
  exact light_column ok.1 (picked _ ne) ok.2.2

end Knowing.SparseParity
