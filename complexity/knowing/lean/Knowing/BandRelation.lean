import Knowing.ParityPruning

/-! # Cancelling the common columns of the surviving rows -/

noncomputable section
namespace Knowing.SparseParity
open Finset
open scoped Classical

open Blocks Batch Hash Fast XorRows

variable {m : ℕ} (v : Board m) (r : Bits m) (c : Finset Word)

def entry (v : Board m) (a : Word) (i : Fin m) := decide (a ∈ v i)

def select (ok : c.card < r.card) (j : Fin (c.card+1)) :=
  (numbering r rfl (Fin.castLE ok j)).val

def matrix (ok : c.card < r.card) : Data c.card :=
  fun j a => entry v (numbering c rfl a).val (select r c ok j)

def cancel : Bits m :=
  if ok : c.card < r.card then (relation (matrix v r c ok)).image (select r c ok) else ∅

theorem cancellation (ok : c.card < r.card) :
    (cancel v r c).Nonempty ∧ cancel v r c ⊆ r ∧ (cancel v r c).card ≤ c.card+1 ∧
    ∀ a ∈ c, parity (cancel v r c) (entry v a) = false := by
  rw [cancel,dite_eq_left ok]
  let V := matrix v r c ok
  refine ⟨(dependent V).1.image _,image_subset_iff.mpr (fun j _ => Subtype.property _),
    card_image_le.trans ((card_le_univ _).trans_eq (Fintype.card_fin _)),?_⟩
  intro a ha
  obtain ⟨u,h⟩ := (numbering c rfl).surjective ⟨a,ha⟩
  have inj : Function.Injective (select r c ok) := by
    intro i j eq
    have same := (numbering r rfl).injective (Subtype.ext eq)
    exact Fin.ext (congrArg (@Fin.val r.card) same)
  rw [parity,sum_image inj.injOn]
  have hu := congrFun (dependent V).2 u
  rw [value,Finset.sum_apply] at hu
  simp only [Pi.zero_apply,V,matrix,h] at hu
  exact hu

def initial (l : Loads) (b h j : ℕ) : Pool m :=
  let g := band (sites v) l b j
  (light v r g h,g)

def reduced (l : Loads) (b h j : ℕ) : Pool m :=
  let t := scale b j
  let p := thin v (initial v r l b h j) t
  (p.1,top (sites v) l t ∪ p.2)

def solve (p : Pool m) := cancel v p.1 p.2

def check (l : Loads) (b h : ℕ) : Bits m :=
  let w := winners v r l b h
  if ne : w.Nonempty then solve v (reduced v r l b h (first _ ne)) else ∅

variable {b h k : ℕ}

def Budget (b h k : ℕ) := 0 < h ∧ 256*(k+1)*(h^2+1) ≤ 2^b

theorem reduce_spec {v : Board m} {r : Bits m} {l : Loads} {j : ℕ}
    (pay : Budget b h k) (win : j ∈ winners v r l b h) :
    let p := reduced v r l b h j
    p.1 ⊆ r ∧ 4 * scale b j ≤ p.1.card ∧ p.2.card ≤ 3 * scale b j ∧
      ∀ i ∈ p.1, v i ∩ top (sites v) l (scale b (j+1)) ⊆ p.2 := by
  let t := scale b j
  let g := band (sites v) l b j
  let s := initial v r l b h j
  obtain ⟨hj,num⟩ := mem_filter.mp win
  have small : h ≤ t := by
    have start : h ≤ 2^b := by nlinarith [pay.2, Nat.zero_le (k*(h^2+1))]
    exact start.trans (Nat.pow_le_pow_right (by decide) (Nat.le_mul_of_pos_right _ (by omega)))
  have size : g.card ≤ t*2^b :=
    (card_le_card sdiff_subset).trans ((small_top ..).trans_eq (scale_next ..))
  have exp : (2^b)^h ≤ scale b h := by
    rw [← pow_mul]
    exact Nat.pow_le_pow_right (by decide) (Nat.mul_le_mul_left _ (Nat.le_succ _))
  obtain ⟨⟨rows,_,keepsAll⟩,cols,enough⟩ := thin_bound v s (scale_pos b j) small
    (scale_mono b (mem_range.mp hj).le) exp size num (fun _ hi => (mem_filter.mp hi).2)
  refine ⟨rows.trans (filter_subset ..),enough,?_,?_⟩
  · exact (card_union_le ..).trans ((Nat.add_le_add (small_top ..) cols).trans (by omega))
  intro i hi a ha
  by_cases htop : a ∈ top (sites v) l t
  · exact mem_union_left _ htop
  exact mem_union_right _ (keepsAll i hi
    (mem_inter.mpr ⟨(mem_inter.mp ha).1,mem_sdiff.mpr ⟨(mem_inter.mp ha).2,htop⟩⟩))

end Knowing.SparseParity
