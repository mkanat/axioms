import Knowing.RecoverCatalog
import Mathlib.Tactic.Positivity

/-! # Checking the slack for every inspection and closure -/

noncomputable section
namespace Knowing.CoreGap
open Finset
open scoped Classical

/-- q = 32 B a, a bounds the degree of each tested monomial.
M is the number of roles and w is the width budget. -/
structure Budget (M B a q D e K w : ℕ) : Prop where
  roles : 0 < M
  many : 64*M ≤ B
  degree : 0 < a
  field : q = 32*B*a
  row : D = M*q^2
  loss : D = 8*B*e
  large : 2^20 * B^4 * w ≤ K
  useful : 0 < w

variable {M B a q D e K w : ℕ}

theorem Budget.positive (g : Budget M B a q D e K w) :
    0 < B ∧ 0 < q ∧ 0 < D ∧ 0 < e := by
  have m := g.roles
  have b : 0 < B := by have := g.many; omega
  have c := g.degree
  have s : 0 < q := by rw [g.field]; positivity
  have d : 0 < D := by rw [g.row]; positivity
  have z : 0 < e := by
    by_contra! h
    rw [g.loss,show e=0 by omega,mul_zero] at d
    omega
  exact ⟨b,s,d,z⟩

theorem Budget.unit (g : Budget M B a q D e K w) : e = 4*M*a*q := by
  have b := g.positive.1
  apply Nat.eq_of_mul_eq_mul_left (show 0 < 8*B by positivity)
  rw [← g.loss,g.row,g.field]
  ring

theorem Budget.degree_checks (g : Budget M B a q D e K w) {t : ℕ} (small : t ≤ a) :
    q-a+t ≤ q ∧ D ≤ M*(q-a)^2 + e ∧ M * (2*(a+t)*q) < 2*e := by
  obtain ⟨b,s,_,z⟩ := g.positive
  have aq : a ≤ q := by
    rw [g.field]
    exact Nat.le_mul_of_pos_left _ (by positivity)
  refine ⟨by omega,?_,?_⟩
  · have eq := Nat.sub_add_cancel aq
    rw [g.row,g.unit]
    have bound : M*q^2 = M*(q-a)^2 + 2*M*(q-a)*a + M*a^2 := by
      conv_lhs => rw [← eq]
      ring
    rw [bound]
    have low : (q-a) ≤ q := Nat.sub_le _ _
    nlinarith [Nat.mul_le_mul_left (M*a) low,Nat.mul_le_mul_left (M*a) aq]
  · calc
      _ ≤ M * (2*(a+a)*q) := by gcongr
      _ = e := by rw [g.unit]; ring
      _ < 2*e := by omega

theorem Budget.reserve (g : Budget M B a q D e K w) :
    (D-8*e)+3*e ≤ D ∧ 2*(D-(D-8*e)) < q^2 := by
  obtain ⟨b,s,_,z⟩ := g.positive
  have large := g.many
  have enough : 8*e ≤ D := g.loss.symm ▸ Nat.mul_le_mul_right e (show 8 ≤ 8*B by omega)
  have small : 16*e < q^2 := by
    apply Nat.lt_of_mul_lt_mul_left (a := M)
    rw [← g.row,g.loss,← mul_assoc]
    exact Nat.mul_lt_mul_of_pos_right (by omega) z
  omega

/-- Even when two premises and the conclusion are all present, the
blocked positions and all neighbors of the closure fit the list bound. -/
theorem Budget.capacity (g : Budget M B a q D e K w)
    {Z T : ℕ} (blocked : Z ≤ (1+3*(3*w))*D+3*w) (near : e*T ≤ Z+D) :
    Z+D < e*K ∧ Z+D+T*D < a*(a*K) := by
  obtain ⟨b,s,d,z⟩ := g.positive
  have useful := g.useful
  have many := g.many
  have pos := g.degree
  have price : Z+D ≤ 16*w*D := by
    have h := Nat.le_mul_of_pos_right w d
    have v := Nat.le_mul_of_pos_left D useful
    nlinarith
  have total : Z+D ≤ e*(128*B*w) :=
    price.trans_eq (by rw [g.loss]; ring)
  have room : 128*B*w < K := by
    apply lt_of_lt_of_le _ g.large
    have power := Nat.pow_le_pow_right b (show 1 ≤ 4 by decide)
    rw [pow_one] at power
    apply Nat.mul_lt_mul_of_pos_right _ useful
    norm_num
    omega
  refine ⟨total.trans_lt (Nat.mul_lt_mul_of_pos_left room z),?_⟩
  have size := Nat.le_of_mul_le_mul_left (near.trans total) z
  have bw := Nat.le_mul_of_pos_left w b
  calc
    _ ≤ 16*w*D+(128*B*w)*D := Nat.add_le_add price (Nat.mul_le_mul_right _ size)
    _ ≤ 144*B*w*D := by nlinarith [Nat.mul_le_mul_right D bw]
    _ = a*(a*(147456*B^3*M*w)) := by rw [g.row,g.field]; ring
    _ < _ := by
      apply Nat.mul_lt_mul_of_pos_left _ pos
      apply Nat.mul_lt_mul_of_pos_left _ pos
      apply lt_of_lt_of_le _ g.large
      apply Nat.mul_lt_mul_of_pos_right _ useful
      calc
        _ ≤ 147456*B^3*B := Nat.mul_le_mul_left _ (by omega)
        _ = 147456*B^4 := by ring
        _ < _ := Nat.mul_lt_mul_of_pos_right (by decide) (by positivity)

end Knowing.CoreGap
