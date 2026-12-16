import Mathlib.Data.Fintype.Powerset
import Mathlib.Data.Fintype.Prod
import Mathlib.Data.Fintype.Option
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Tactic.Ring

/-! # Charging the short labels in a determinant expansion -/

noncomputable section
namespace Knowing.Deform
open Finset
open scoped Classical

variable {V K : Type} [Fintype V] [DecidableEq V]

private def short (V : Type) [Fintype V] (j : ℕ) : Finset (Finset V) :=
  univ.filter fun s => s.card ≤ j

private theorem small (j : ℕ) : (short V j).card ≤ (Fintype.card V + 1)^j := by
  induction j with
  | zero =>
    have h : short V 0 = {∅} := by ext; simp [short]
    simp [h]
  | succ j ih =>
    let extend : Option V × Finset V → Finset V
      | (none, s) => s
      | (some x, s) => insert x s
    let t := (univ : Finset (Option V)) ×ˢ short V j
    have sub : short V (j+1) ⊆ t.image extend := by
      intro s hs
      have bound := (mem_filter.mp hs).2
      rcases eq_empty_or_nonempty s with e | ⟨x,hx⟩
      · subst s
        exact mem_image.mpr ⟨(none,∅),by simp [t,short],rfl⟩
      · refine mem_image.mpr ⟨(some x,s.erase x),?_,insert_erase hx⟩
        simp [t,short,card_erase_of_mem hx]
        omega
    refine (card_le_card sub).trans (card_image_le.trans ?_)
    rw [pow_succ', card_product, card_univ, Fintype.card_option]
    exact Nat.mul_le_mul_left _ ih

/-- The second component of an injective label is a subset. On average,
its intersection with U costs at least one position per two log(n+1)
bits of deficit in the first component. -/
theorem charge [DecidableEq K] (U : Finset V) (a : Finset V → K) (s : Finset V → Finset V)
    (inj : Function.Injective fun x => (a x, s x))
    {b L D : ℕ} (labels : (univ.image a).card ≤ 2^b)
    (width : Fintype.card V + 1 ≤ 2^L) (paid : ∑ x, (s x ∩ U).card ≤ D) :
    2^Fintype.card V * U.card ≤ 2^Fintype.card V * b + 2*L*D := by
  let n := Fintype.card V
  let N := 2^n
  let j := 2*D / N
  have pos : 0 < N := Nat.pow_pos (by decide)
  let p (x : Finset V) := (s x ∩ U).card ≤ j
  let low := univ.filter p
  let high := univ.filter (fun x => ¬ p x)
  have sizes : low.card + high.card = N := by
    rw [card_filter_add_card_filter_not, card_univ, Fintype.card_finset]
  have large : N < 2 * low.card := by
    have h : high.card * (j+1) ≤ D := calc
      _ = ∑ _x ∈ high, (j+1) := by simp
      _ ≤ ∑ x ∈ high, (s x ∩ U).card := sum_le_sum fun x hx =>
        Nat.lt_of_not_ge (mem_filter.mp hx).2
      _ ≤ D := (sum_le_sum_of_subset (subset_univ _)).trans paid
    have q : 2*D < N * (j+1) := (Nat.div_lt_iff_lt_mul pos).mp (Nat.lt_succ_self j) |>.trans_eq
      (Nat.mul_comm _ _)
    by_contra! e
    have z : N ≤ 2*high.card := by omega
    exact (Nat.not_le_of_lt q) <| (Nat.mul_le_mul_right (j+1) z).trans (by
      rw [mul_assoc]
      exact Nat.mul_le_mul_left 2 h)
  let code (x : Finset V) := (a x, s x \ U, s x ∩ U)
  have enc : low.card ≤ ((univ.image a) ×ˢ Uᶜ.powerset ×ˢ short V j).card := by
    apply card_le_card_of_injOn code
    · intro x hx
      exact mem_product.mpr ⟨mem_image_of_mem _ (mem_univ _), mem_product.mpr
        ⟨mem_powerset.mpr (fun i hi => mem_compl.mpr (mem_sdiff.mp hi).2),
          mem_filter.mpr ⟨mem_univ _, (mem_filter.mp hx).2⟩⟩⟩
    · intro x _ y _ e
      simp only [code, Prod.mk.injEq] at e
      apply inj
      exact Prod.ext e.1 (by
        change s x = s y
        calc
          s x = s x \ U ∪ (s x ∩ U) := (sdiff_union_inter _ _).symm
          _ = s y := by rw [e.2.1, e.2.2, sdiff_union_inter])
  have lower : 2^n < 2^(1 + (b + (Uᶜ.card + L*j))) := by
    rw [pow_add, pow_one, pow_add, pow_add, pow_mul]
    rw [card_product,card_product,card_powerset] at enc
    exact large.trans_le <| Nat.mul_le_mul_left 2 (enc.trans
      (Nat.mul_le_mul labels (Nat.mul_le_mul_left _ ((small _).trans (Nat.pow_le_pow_left width j)))))
  have e := (Nat.pow_lt_pow_iff_right (by decide : 1 < 2)).mp lower
  have c : Uᶜ.card + U.card = n := card_compl_add_card U
  have base : U.card ≤ b + L*j := by omega
  refine (Nat.mul_le_mul_left N base).trans ?_
  rw [mul_add]
  apply Nat.add_le_add_left
  rw [show N * (L*j) = L*(j*N) by ring, show 2*L*D = L*(2*D) by ring]
  exact Nat.mul_le_mul_left L (Nat.div_mul_le_self (2*D) N)

end Knowing.Deform
