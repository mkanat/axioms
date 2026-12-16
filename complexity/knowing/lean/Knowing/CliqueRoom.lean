import Knowing.CliqueCost

/-! # A size–negation tradeoff expressed in terms of graph slack -/

noncomputable section
namespace Knowing.Packing
open Finset Inversions
open scoped Classical

open Cslib.Circuits.Monotone.RealWPluck
variable {u P A B v q J n k b s l : ℕ}

def extra (v B : ℕ) := 8*v^2 + 2*B*v + 3*v + 4

theorem divide_space (P u : ℕ) (pos : 0 < P) (fits : 8*P ≤ u) :
    ∃ A, 4*A*P ≤ u ∧ u ≤ 8*(A*P) := by
  let A := u/(4*P)
  have first : A*(4*P) ≤ u := Nat.div_mul_le_self _ _
  have last : u < A*(4*P) + 4*P := by
    have h := Nat.mod_lt u (show 0 < 4*P by positivity)
    have eq := Nat.div_add_mod u (4*P)
    unfold A
    linarith
  exact ⟨A,by linarith,by linarith⟩

theorem grid_size (B q : ℕ) (pos : 0 < B) (le : B ≤ q) :
    ∃ J, q ≤ J*B ∧ 2*B*J ≤ 4*q := by
  refine ⟨q/B+1,?_,?_⟩
  · have h := Nat.mod_lt q pos
    have eq := Nat.div_add_mod q B
    linarith
  linarith [Nat.div_mul_le_self q B]

theorem spare (v B : ℕ) :
    8 * span (v+v) ≤ 2 ^ extra v B := by
  unfold span
  rw [← pow_mul,show (8:ℕ) = 2^3 by decide,← pow_add]
  apply Nat.pow_le_pow_right (by decide)
  unfold extra
  nlinarith

theorem extra_room (v B J : ℕ) (le : 2*B*J ≤ 4*2^v) :
    2 * (2^v * (span (v+v))^2 * 2^v + 2*B*J*((2^v)^B*(2^v)^B)) ≤ 2^extra v B := by
  have left : 4 * (2^v * (span (v+v))^2 * 2^v) ≤ 2^extra v B := by
    unfold span
    rw [show (4:ℕ) = 2^2 by decide,← pow_mul,← pow_mul,← pow_add,← pow_add,← pow_add]
    apply Nat.pow_le_pow_right (by decide)
    unfold extra
    nlinarith
  have right : 4 * (2*B*J*((2^v)^B*(2^v)^B)) ≤ 2^extra v B := by
    refine (Nat.mul_le_mul_left _ (Nat.mul_le_mul_right _ le)).trans ?_
    rw [show (4:ℕ) = 2^2 by decide,← pow_mul,← pow_add,← pow_add,← pow_add,← pow_add]
    apply Nat.pow_le_pow_right (by decide)
    unfold extra
    nlinarith
  omega


def sideLength (l : ℕ) := l.sqrt+1

theorem enough_blocks (big : 10 ≤ l)
    (roles : 7 * hrQ 2 l ≤ k)
    (room : 2^extra (hrBits 2 l) (sideLength l) ≤ n-k) :
    ∃ I : Type, ∃ inst : Fintype I, fitsCopies n k l I ∧
      (n-k)^2 ≤ 256 * (hrQ 2 l)^2 * @Fintype.card I inst := by
  let v := hrBits 2 l
  let B := sideLength l
  let P := span (v+v)
  have fit : k ≤ n := by
    have u : 0 < n-k := lt_of_lt_of_le (by positivity) room
    omega
  have pp : 0 < P := by unfold P span; positivity
  obtain ⟨A,first,last⟩ := divide_space P (n-k) pp ((spare v B).trans room)
  have small : hrCol 2 l < 2^v := hrCol_lt_hrQ (by decide) big
  have pos : 0 < B := Nat.succ_pos _
  have low : B ≤ 2^v := by
    change 2 * l * v < _ at small
    have one : 1 ≤ v := by unfold v hrBits; omega
    have sq := Nat.sqrt_le' l
    unfold B sideLength
    nlinarith [Nat.mul_le_mul_left (2*l) one]
  obtain ⟨J,batch,bound⟩ := grid_size _ _ pos low
  have cost : 2 * overhead l v (2*B) J B ≤ n-k := (extra_room v B J bound).trans room
  have coef : hrD 2 l ≤ 2*B*B := by
    rw [mul_assoc,← sq]
    exact Nat.mul_le_mul_left _ (Nat.lt_succ_sqrt' l).le
  have posA : 0 < A := by
    by_contra! h
    have u : 0 < n-k := lt_of_lt_of_le (by positivity) room
    rw [Nat.eq_zero_of_le_zero h] at last
    simp [u.ne'] at last
  change 7 * 2^v ≤ _ at roles
  have space : 2*A*P + overhead l v (2*B) J B ≤ n-k := by linarith
  refine ⟨_,inferInstance,pack posA big fit small.le coef batch (by omega) space,?_⟩
  have a : (A*P)^2 ≤ 4 * 2^(v+v) * Fintype.card (Blocks (v+v) (Fin A)) := capacity _ _
  rw [pow_add] at a
  change (n-k)^2 ≤ 256 * (2^v)^2 * Fintype.card (Blocks (v+v) (Fin A))
  linarith only [a,Nat.pow_le_pow_left last 2]

theorem trade (solve : solves n k s b) (big : 10 ≤ l)
    (roles : 7 * hrQ 2 l ≤ k)
    (room : 2^extra (hrBits 2 l) (sideLength l) ≤ n-k) :
    4^l ≤ 2*s ∨ (n-k)^2 < 256 * (hrQ 2 l)^2 * 2^b := by
  obtain ⟨I,inst,h,lower⟩ := enough_blocks big roles room
  rcases le_or_gt (2^b) (Fintype.card I) with e|e
  · exact .inl (cost_copies big e (embeds.run h solve))
  exact .inr (lower.trans_lt (Nat.mul_lt_mul_of_pos_left e (by
    have := hrQ_pos 2 l
    positivity)))

end Knowing.Packing
