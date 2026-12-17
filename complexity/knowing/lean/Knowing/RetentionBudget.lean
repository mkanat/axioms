import Knowing.TwoFailures
import Knowing.DropWords

/-! # Exact inequalities for the sampling and capacity recurrences -/

noncomputable section
namespace Knowing.RetainedClique
open Finset Knowing.CliqueBits Knowing.CircuitBanks
open scoped Classical

variable {d m r K : ℕ}

/-- At retention (d-1)/(4d), losing 2d of m positions still gives at
least (d-2)/(4(d-1)) retention to the preceding layer. -/
theorem retain (start : 64 ≤ d) (large : 2*d^3 ≤ m) :
    d*m*(d-2) ≤ (d-1)*(d-1)*(m-2*d) := by
  have enough : 2*d ≤ m := by
    have h := Nat.pow_le_pow_right (show 0 < d by omega) (show 1 ≤ 3 by decide)
    simp only [pow_one] at h
    omega
  obtain ⟨a,rfl⟩ := Nat.exists_eq_add_of_le (show 2 ≤ d by omega)
  obtain ⟨b,rfl⟩ := Nat.exists_eq_add_of_le large
  rw [show 2+a-1 = a+1 by omega,show 2+a-2 = a by omega]
  apply (add_le_add_iff_right ((a+1)*(a+1)*(2*(2+a)))).mp
  rw [← mul_add,Nat.sub_add_cancel enough]
  ring_nf
  omega

/-- There are 2^(2d) children. One half of the error budget pays
for the event that at least two of them fail. -/
theorem failure_exponent (start : 64 ≤ d) :
    d^3+1+8*d ≤ 2*(d-1)^3 := by
  obtain ⟨j,rfl⟩ := Nat.exists_eq_add_of_le start
  rw [show 64+j-1 = 63+j by omega]
  ring_nf
  omega

theorem moves (start : 64 ≤ d) : 2*(d+1)^9 ≤ 3*d^9 := by
  obtain ⟨j,rfl⟩ := Nat.exists_eq_add_of_le start
  ring_nf
  omega

theorem slots_bound (size : m ≤ 4*d^3) (prime : r ≤ 2*m) (start : 64 ≤ d) :
    (m+1)*2^d*r*(16*d^3) ≤ 640*d^9*2^d := by
  have one : 1 ≤ d^3 := Nat.one_le_pow _ _ (by omega)
  calc
    _ ≤ (5*d^3)*2^d*(8*d^3)*(16*d^3) := by gcongr <;> omega
    _ = _ := by ring


def factor : ℕ := 16*64^3+2

/-- A reserve for all future overhead is charged in the current layer. -/
def compact (d N K : ℕ) :=
  2^(d+1)*N + 2560*(d+1)^9*K ≤ 2^(d+1)*factor*K

theorem first : compact 64 (16*64^3) 1 := by unfold compact factor; decide

theorem advance {N c : ℕ} (start : 64 ≤ d) (ok : compact (d-1) N K)
    (slots : c ≤ 640*d^9*2^d) (m : ℕ) :
    compact d (2^(2*d)*N+c*K) ((2^(2*d)+m)*K) := by
  unfold compact at *
  rw [Nat.sub_add_cancel (by omega : 1 ≤ d)] at ok
  have mv := moves start
  have budget : 2560*(d+1)^9*K ≤ 2^(d+1)*factor*K := by
    rw [pow_succ 2 d]
    nlinarith only [ok,Nat.zero_le (2^d*N),Nat.mul_le_mul_right K mv,Nat.zero_le (d^9*K)]
  rw [pow_succ,show 2*d = d+d by omega,pow_add]
  rw [pow_succ 2 d] at budget
  nlinarith only [Nat.mul_le_mul_left (2*2^d*2^d) ok,
    Nat.mul_le_mul_left (2*2^d*K) slots,Nat.mul_le_mul_left (1280*2^d*2^d*K) mv,
    Nat.mul_le_mul_left m budget]

theorem compact.size {N : ℕ} (ok : compact d N K) : N ≤ factor*K := by
  unfold compact at ok
  apply Nat.le_of_mul_le_mul_left _ (show 0 < 2^(d+1) by positivity)
  rw [← mul_assoc]
  exact (Nat.le_add_right _ _).trans ok

end Knowing.RetainedClique
