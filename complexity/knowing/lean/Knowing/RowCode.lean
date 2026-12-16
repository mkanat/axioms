import Knowing.OrderDet
import Mathlib.LinearAlgebra.Matrix.Nondegenerate

/-! # When all subset sums of a block of rows can be communicated cheaply -/

noncomputable section
namespace Knowing.Deform
open Finset Polynomial
open scoped Classical Matrix

variable {F I K : Type} [Field F] [Fintype I] [DecidableEq I] [Fintype K]

private theorem uniqueRows {B : Matrix I I F[X]} (nz : B.det ≠ 0) (x y : Finset I)
    (eq : ∀ j, ∑ i ∈ x, B i j = ∑ i ∈ y, B i j) : x = y := by
  let bit (s : Finset I) (i : I) : F[X] := if i ∈ s then 1 else 0
  have item (s : Finset I) (j : I) : (bit s ᵥ* B) j = ∑ i ∈ s, B i j := by
    simp [Matrix.vecMul,dotProduct,bit,ite_mul]
  have zero : (bit x - bit y) ᵥ* B = 0 := by
    rw [Matrix.sub_vecMul]
    exact sub_eq_zero.mpr (funext fun j => (item x j).trans ((eq j).trans (item y j).symm))
  have e := sub_eq_zero.mp (Matrix.eq_zero_of_vecMul_eq_zero nz zero)
  ext i
  have h := congrFun e i
  by_cases a : i ∈ x <;> by_cases b : i ∈ y <;> simp_all [bit]

/-- Any block of rows at any sample loses at most ord(t) independent
bits. Thus the length of a message recovering every subset sum of that
block certifies a lower bound on the order of vanishing. -/
theorem rowCode (A : Matrix I I F[X]) (nz : A.det ≠ 0) (t : F) (U : Finset I)
    (send : Finset I → K) {b : ℕ} (size : Fintype.card K ≤ 2^b)
    (eq : ∀ x ⊆ U, ∀ y ⊆ U, send x = send y →
      ∀ j, ∑ i ∈ x, (A i j).eval t = ∑ i ∈ y, (A i j).eval t) :
    U.card ≤ b + rootMultiplicity t A.det := by
  have dvd (i j : I) : ∃ d : F[X], A i j - C ((A i j).eval t) = (X-C t)*d :=
    X_sub_C_dvd_sub_C_eval ..
  choose d hd using dvd
  let v (i : I) (s : Bool) (j : I) := if s then d i j else C ((A i j).eval t)
  let c (_ : I) (s : Bool) : F[X] := if s then X-C t else 1
  let w (_ : I) (s : Bool) := if s then 1 else 0
  have row (i j : I) : A i j = ∑ s, c i s * v i s j := by
    simp [c,v,← hd]
  have cost (i s) : (X-C t)^w i s ∣ c i s := by cases s <;> simp [w,c]
  obtain ⟨f,h,paid⟩ := cheap t A nz c w v row cost
  let B : Matrix I I F[X] := Matrix.of fun i => v i (f i)
  let s := U.filter fun i => ¬ f i
  have eval (x : Finset I) (hx : x ⊆ s) (j : I) :
      ∑ i ∈ x, B i j = C (∑ i ∈ x, (A i j).eval t) := by
    rw [map_sum]
    apply sum_congr rfl
    intro i hi
    simp [B,v,(mem_filter.mp (hx hi)).2]
  have inj : Set.InjOn send s.powerset := by
    intro x hx y hy e
    have a := mem_powerset.mp hx
    have z := mem_powerset.mp hy
    apply uniqueRows (B:=B) h
    intro j
    rw [eval _ a,eval _ z,eq x (a.trans (filter_subset _ _)) y (z.trans (filter_subset _ _)) e j]
  have bound := (card_le_card_of_injOn send (fun _ _ => mem_univ _) inj).trans
    ((card_univ (α:=K)).le.trans size)
  rw [card_powerset] at bound
  have rem := (Nat.pow_le_pow_iff_right (by decide : 1 < 2)).mp bound
  simp only [w,sum_boole,Nat.cast_id] at paid
  have less := (card_le_card (filter_subset_filter (fun i => f i = true) (subset_univ U))).trans paid
  have both : (U.filter fun i => f i).card + s.card = U.card := card_filter_add_card_filter_not _
  omega

end Knowing.Deform
