import Mathlib.Analysis.SpecialFunctions.Exp
import Mathlib.Data.Fintype.BigOperators

/-!
# A finite second moment estimate

All sums are finite. We need only the mass of a partial Boolean
assignment and the nonnegativity of variance.
-/

noncomputable section
open scoped Classical
namespace Knowing.Split
open Finset
variable {E : Type} [Fintype E] [DecidableEq E]

def coin (p : ℝ) (b : Bool) := if b then p else 1-p

def mass (p : ℝ) (G : E → Bool) := ∏ e, coin p (G e)

def prob (p : ℝ) (A : (E → Bool) → Prop) :=
  ∑ G, if A G then mass p G else 0

omit [DecidableEq E] in
theorem mass_nonneg {p : ℝ} (h : 0 ≤ p) (h' : p ≤ 1) (G : E → Bool) : 0 ≤ mass p G := by
  apply prod_nonneg
  intro e _
  unfold coin
  split
  · exact h
  · exact sub_nonneg.mpr h'

theorem mass_sum (p : ℝ) : ∑ G : E → Bool, mass p G = 1 := by
  rw [show (∑ G : E → Bool, mass p G) = ∏ _ : E, ∑ b, coin p b from
    (Fintype.prod_sum (fun _ : E => coin p)).symm]
  simp [coin]

theorem prob_mono {p : ℝ} (h : 0 ≤ p) (h' : p ≤ 1) {A B : (E → Bool) → Prop}
    (sub : ∀ G, A G → B G) : prob p A ≤ prob p B := by
  apply sum_le_sum
  intro G _
  by_cases ha : A G
  · simp [ha, sub G ha]
  · simp only [ite_eq_right ha]
    split
    · exact mass_nonneg h h' _
    · exact le_rfl

def requires (S T : Finset E) (G : E → Bool) :=
  (∀ e ∈ S, G e = true) ∧ (∀ e ∈ T, G e = false)

theorem cylinder (p : ℝ) (S T : Finset E) (dis : Disjoint S T) :
    prob p (requires S T) = p^S.card * (1-p)^T.card := by
  let f (e : E) (b : Bool) :=
    (if e ∈ S → b = true then (1:ℝ) else 0) *
    (if e ∈ T → b = false then (1:ℝ) else 0) * coin p b
  have single (e : E) :
      ∑ b, f e b = (if e ∈ S then p else 1) * (if e ∈ T then 1-p else 1) := by
    by_cases hs : e ∈ S
    · have ht := Finset.disjoint_left.mp dis hs
      simp [f, hs, ht, coin]
    · by_cases ht : e ∈ T <;> simp [f, hs, ht, coin]
  calc
    _ = ∑ G : E → Bool, ∏ e, f e (G e) := by
      apply sum_congr rfl
      intro G _
      simp only [f, prod_mul_distrib, prod_boole, mem_univ, forall_const, mass]
      by_cases h : requires S T G
      · rw [ite_eq_left h]
        apply Eq.symm
        have ha : ∀ e ∈ S, G e = true := h.1
        have hb : ∀ e ∈ T, G e = false := h.2
        simp [show (∀ e ∈ S, G e = true) = True from eq_true ha,
          show (∀ e ∈ T, G e = false) = True from eq_true hb]
      · rw [ite_eq_right h]
        unfold requires at h
        by_cases hs : ∀ e ∈ S, G e = true
        · have ht : ¬∀ e ∈ T, G e = false := fun ht => h ⟨hs,ht⟩
          simp [ht]
        · simp [hs]
    _ = ∏ e, ∑ b, f e b := (Fintype.prod_sum f).symm
    _ = _ := by
      simp_rw [single]
      rw [prod_mul_distrib, ← prod_filter, ← prod_filter]
      simp

private theorem variance {p : ℝ} (h : 0 ≤ p) (h' : p ≤ 1) (X : (E → Bool) → ℝ) :
    (∑ G, mass p G * X G)^2 ≤ ∑ G, mass p G * (X G)^2 := by
  let a := ∑ G, mass p G * X G
  have diff : 0 ≤ ∑ G, mass p G * (X G - a)^2 :=
    sum_nonneg (fun G _ => mul_nonneg (mass_nonneg h h' _) (sq_nonneg _))
  have eq (G : E → Bool) : mass p G * (X G - a)^2 =
      mass p G * X G ^2 - 2*a*(mass p G * X G) + a^2 * mass p G := by ring
  simp_rw [eq] at diff
  rw [sum_add_distrib, sum_sub_distrib, ← mul_sum, ← mul_sum, mass_sum] at diff
  unfold a at diff
  linarith

theorem second_moment {I : Type} {p : ℝ} (h : 0 ≤ p) (h' : p ≤ 1)
    (s : Finset I) (A : I → (E → Bool) → Prop) :
    (∑ i ∈ s, prob p (A i))^2 ≤ ∑ i ∈ s, ∑ j ∈ s, prob p (fun G => A i G ∧ A j G) := by
  let ok (i : I) (G : E → Bool) : ℝ := if A i G then 1 else 0
  let X (G : E → Bool) := ∑ i ∈ s, ok i G
  have first : ∑ i ∈ s, prob p (A i) = ∑ G, mass p G * X G := by
    unfold prob
    rw [sum_comm]
    apply sum_congr rfl
    intro G _
    unfold X
    rw [mul_sum]
    apply sum_congr rfl
    intro i _
    by_cases hi : A i G <;> simp [ok,hi]
  rw [first]
  refine le_trans (variance h h' X) (le_of_eq ?_)
  unfold prob
  simp_rw [sum_comm (s := s) (t := univ)]
  apply sum_congr rfl
  intro G _
  unfold X
  rw [sq, sum_mul_sum, mul_sum]
  apply sum_congr rfl
  intro i _
  rw [mul_sum]
  apply sum_congr rfl
  intro j _
  by_cases hi : A i G <;> by_cases hj : A j G <;> simp [ok,hi,hj]

end Knowing.Split
