import Knowing.OrderDet
import Knowing.SparseLabels

/-! # A bound on information lost along a univariate deformation -/

noncomputable section
namespace Knowing.Deform
open Finset Polynomial
open scoped Classical

variable {V F : Type} [Field F] [Fintype V] [DecidableEq V]

/-- A row for each Boolean assignment. Only dependence on T is polynomial. -/
abbrev Path (V F : Type) [Field F] := Finset V → V → F[X]

def Starts (P : Path V F) : Prop :=
  ∀ x i, (P x i).eval 0 = if i ∈ x then 1 else 0

def Seen (P : Path V F) (t : F) (U : Finset V) (x : Finset V) (i : V) : F :=
  if i ∈ U then (P x i).eval t else 0

private def delta (y : Finset V) (i : V) (z : F[X]) : F[X] :=
  if i ∈ y then z else 1-z

private def cube (P : Path V F) : Matrix (Finset V) (Finset V) F[X] :=
  Matrix.of fun x y => ∏ i, delta y i (P x i)

private theorem start {P : Path V F} (initial : Starts P) : (cube P).det ≠ 0 := by
  have id : (evalRingHom 0).mapMatrix (cube P) = 1 := by
    apply Matrix.ext
    intro x y
    rw [Matrix.one_apply]
    change (evalRingHom 0) (∏ i, delta y i (P x i)) = _
    rw [map_prod]
    split
    next e =>
      subst y
      apply prod_eq_one
      intro i _
      by_cases hi : i ∈ x <;> simp [delta,hi,initial x i]
    next e =>
      obtain ⟨i,hi⟩ : ∃ i, ¬(i ∈ x ↔ i ∈ y) :=
        not_forall.mp fun h => e (Finset.ext h)
      apply prod_eq_zero (mem_univ i)
      by_cases a : i ∈ x <;> by_cases b : i ∈ y <;> simp_all [delta,initial x i]
  intro e
  have one := (evalRingHom 0).map_det (cube P)
  rw [id,e,map_zero,Matrix.det_one] at one
  exact zero_ne_one one

private theorem degree {P : Path V F} {R : ℕ} (d : ∀ x i, (P x i).natDegree ≤ R) :
    (cube P).det.natDegree ≤ 2^Fintype.card V * (Fintype.card V * R) := by
  rw [← Fintype.card_finset]
  apply degree_det
  intro x y
  refine (natDegree_prod_le _ _).trans ?_
  have h (i : V) : (delta y i (P x i)).natDegree ≤ R := by
    unfold delta
    split
    · exact d x i
    · refine (natDegree_sub_le _ _).trans (max_le ?_ (d x i))
      simp
  simpa using sum_le_sum (s := univ) (fun i _ => h i)

private def coeffAt (P : Path V F) (a : Finset V → V → F) (x J : Finset V) :=
  ∏ i ∈ J, (P x i - C (a x i))

private def direction (u : (V → F) × Finset V) (y : Finset V) : F[X] :=
  (∏ i ∈ u.2, if i ∈ y then 1 else -1) * ∏ i ∈ u.2ᶜ, delta y i (C (u.1 i))

private theorem expand (P : Path V F) (a : Finset V → V → F) (x y : Finset V) :
    cube P x y = ∑ J, coeffAt P a x J * direction (a x,J) y := by
  let f (i : V) := (P x i - C (a x i)) * if i ∈ y then 1 else -1
  let g (i : V) := delta y i (C (a x i))
  have h (i : V) : delta y i (P x i) = f i + g i := by
    by_cases hi : i ∈ y <;> simp [delta,f,g,hi]
  change (∏ i, delta y i (P x i)) = _
  simp_rw [h]
  rw [Fintype.prod_add]
  simp only [f,g,coeffAt,direction,prod_mul_distrib,mul_assoc]

omit [Fintype V] in
private theorem order (P : Path V F) (t : F) (U x J : Finset V) :
    (X - C t) ^ (J ∩ U).card ∣ coeffAt P (Seen P t U) x J := by
  refine dvd_trans ?_ (prod_dvd_prod_of_subset (J ∩ U) J
    (fun i => P x i - C (Seen P t U x i)) inter_subset_left)
  rw [← prod_const]
  apply prod_dvd_prod_of_dvd
  intro i hi
  rw [Seen,ite_eq_left (mem_inter.mp hi).2]
  exact X_sub_C_dvd_sub_C_eval ..

/-- At each sample we may measure any subset, chosen afresh. The loss in
bits summed over samples is bounded by twice the rounded log times nR. -/
theorem deficit (P : Path V F) (initial : Starts P) {R L : ℕ}
    (d : ∀ x i, (P x i).natDegree ≤ R) (width : Fintype.card V + 1 ≤ 2^L)
    (T : Finset F) (U : F → Finset V) (b : F → ℕ)
    (small : ∀ t ∈ T, (univ.image (Seen P t (U t))).card ≤ 2^(b t)) :
    ∑ t ∈ T, (U t).card ≤ ∑ t ∈ T, b t + 2*L*(Fintype.card V*R) := by
  let N := 2^Fintype.card V
  have step (t : F) (ht : t ∈ T) :
      N * (U t).card ≤ N * b t + 2*L*rootMultiplicity t (cube P).det := by
    let a := Seen P t (U t)
    obtain ⟨s,inj,paid⟩ := light t (cube P) (start initial) (coeffAt P a)
      (fun x J => (a x,J)) (fun _ J => (J ∩ U t).card) direction
      (expand P a) (order P t (U t))
    exact charge (U t) a s inj (small t ht) width paid
  have r := (totalOrder (cube P).det T).trans (degree d)
  have bound := sum_le_sum step
  rw [sum_add_distrib, ← mul_sum, ← mul_sum, ← mul_sum] at bound
  apply Nat.le_of_mul_le_mul_left _ (show 0 < N from Nat.pow_pos (by decide))
  rw [mul_add]
  refine bound.trans (Nat.add_le_add_left ?_ _)
  rw [show N * (2*L*(Fintype.card V*R)) = 2*L*(N*(Fintype.card V*R)) by ring]
  exact Nat.mul_le_mul_left (2*L) r

end Knowing.Deform
