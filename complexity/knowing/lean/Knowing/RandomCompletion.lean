import Knowing.RowReserve
import Mathlib.Data.Fintype.Pi

/-! # Finite averages after fixing an arbitrary set of coordinates -/

noncomputable section
namespace Knowing.MarkedOracle
open Finset
open scoped Classical

namespace Completion

variable {I : Type} [Fintype I] [DecidableEq I] {D : I → Type} [∀ i, Fintype (D i)]
    [∀ i, Nonempty (D i)]

abbrev Table (D : I → Type) := ∀ i, D i

def fill (S : Finset I) (a w : Table D) : Table D := fun i =>
  if i ∈ S then a i else w i

omit [Fintype I] [∀ i, Fintype (D i)] [∀ i, Nonempty (D i)] in
theorem nest {S T : Finset I} (le : S ⊆ T) (a w z : Table D) :
    fill T (fill S a w) z = fill S a (fill T w z) := by
  funext i
  by_cases h : i ∈ S
  · simp [fill,h,le h]
  simp [fill,h]

def swapOutside (S : Finset I) (D : I → Type) : Equiv.Perm (Table D × Table D) :=
  let p (t : Table D × Table D) := (fill S t.1 t.2,fill S t.2 t.1)
  have inv : Function.Involutive p := by
    rintro ⟨x,y⟩
    apply Prod.ext <;> funext i <;> by_cases h : i ∈ S <;> simp [p,fill,h]
  ⟨p,p,inv,inv⟩

def chance (S : Finset I) (a : Table D) (f : Table D → ℝ) :=
  (∑ w : Table D, f (fill S a w)) / (Fintype.card (Table D) : ℝ)

/-- Sampling two successive extensions gives the original average. -/
theorem tower {S T : Finset I} (le : S ⊆ T) (a : Table D) (f : Table D → ℝ) :
    chance S a (fun w => chance T w f) = chance S a f := by
  have h : ∑ w : Table D, ∑ z : Table D, f (fill T (fill S a w) z) =
      ∑ w : Table D, ∑ _z : Table D, f (fill S a w) := by
    rw [← Fintype.sum_prod_type',← Fintype.sum_prod_type']
    apply Fintype.sum_equiv (swapOutside T D)
    exact fun p => congrArg f (nest le a p.1 p.2)
  have pos : 0 < (Fintype.card (Table D):ℝ) := Nat.cast_pos.mpr Fintype.card_pos
  unfold chance
  rw [← sum_div,h]
  simp only [sum_const,card_univ,nsmul_eq_mul,← mul_sum]
  field_simp

def swapOne (i : I) (D : I → Type) : Equiv.Perm (Table D × D i) :=
  let p (t : Table D × D i) := (Function.update t.1 i t.2,t.1 i)
  have inv : Function.Involutive p := by rintro ⟨x,y⟩; simp [p]
  ⟨p,p,inv,inv⟩

omit [Fintype I] [∀ i, Fintype (D i)] [∀ i, Nonempty (D i)] in
theorem change {i : I} {S : Finset I} (free : i ∉ S) (a w : Table D) (z : D i) :
    Function.update (fill S a w) i z = fill S a (Function.update w i z) := by
  funext j
  by_cases h : j = i
  · subst j
    simp [fill,free]
  simp [fill,Function.update_of_ne h]

/-- An estimate obtained even after revealing every other coordinate
continues to hold after any prefix not yet containing the target. -/
theorem reveal {i : I} {S : Finset I} (free : i ∉ S) (a : Table D)
    (f : Table D → ℝ) {b : ℝ}
    (bound : ∀ w : Table D, ∑ z : D i, f (Function.update w i z) ≤ b * Fintype.card (D i)) :
    chance S a f ≤ b := by
  have h : ∑ w : Table D, ∑ z : D i, f (Function.update (fill S a w) i z) =
      ∑ w : Table D, ∑ _z : D i, f (fill S a w) := by
    rw [← Fintype.sum_prod_type',← Fintype.sum_prod_type']
    apply Fintype.sum_equiv (swapOne i D)
    exact fun p => congrArg f (change free a p.1 p.2)
  have all := sum_le_sum (s:=univ) fun w _ => bound (fill S a w)
  rw [h] at all
  simp only [sum_const,card_univ,nsmul_eq_mul,← mul_sum] at all
  have pos : 0 < (Fintype.card (Table D):ℝ) := Nat.cast_pos.mpr Fintype.card_pos
  have strict : 0 < (Fintype.card (D i):ℝ) := Nat.cast_pos.mpr Fintype.card_pos
  apply (div_le_iff₀ pos).mpr
  apply le_of_mul_le_mul_left _ strict
  exact all.trans_eq (by ring)

end Completion

end Knowing.MarkedOracle
