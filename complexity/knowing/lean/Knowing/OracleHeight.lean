import Knowing.NoiseScale

/-! # Depth of a balanced conjunction and the error budget in powers of the common base -/

noncomputable section
namespace Knowing.Packing.Smaller
open Finset
open scoped Classical

open Cslib.Circuits.Monotone.RealWPluck
variable {x j a w n : ℕ}

def depth (j a : ℕ) := (3*a+1)*j
def reserve (t : ℕ) := 32*2^t

namespace Window
variable (g : Window x j a)
include g

theorem shallow : depth j a ≤ x := by
  have h := g.spare
  unfold depth
  linarith only [h,Nat.zero_le j,Nat.zero_le (a*j)]

theorem levels (w : ℕ) : rate (g.mainNoise w).p (depth j a + 1) ≤ 1/4 := by
  apply (rate_le (g.mainNoise w).pos.le (g.mainNoise w).one _).2.2.trans
  change ((depth j a + 1 : ℕ) : ℝ) * (1/(↑(8*x):ℝ)) ≤ _
  rw [← mul_div_assoc,mul_one]
  have pos := g.pos
  rw [div_le_div_iff₀ (by positivity) (by norm_num),one_mul]
  exact_mod_cast (by have := g.shallow; omega : (depth j a+1)*4 ≤ 8*x)

theorem enough_levels (le : n^2 ≤ x^(3*a)) : n^2 < 2^(depth j a) := by
  have high := g.high
  apply le.trans_lt
  rw [depth,mul_comm (3*a+1),pow_mul 2 j,← g.eq]
  exact pow_lt_pow_right₀ (by omega : 1 < x) (Nat.lt_succ_self _)

theorem branching : 3^(depth j a) ≤ x^(6*a+2) := by
  apply (Nat.pow_le_pow_left (by decide : 3 ≤ 2^2) _).trans
  rw [← pow_mul,g.eq,← pow_mul,depth]
  exact le_of_eq (by congr 1; ring)

theorem allowance {t : ℕ} : reserve t ≤ x^(t+1) := by
  have h := g.high
  rw [reserve,pow_succ']
  exact Nat.mul_le_mul (by omega) (Nat.pow_le_pow_left (by omega) t)

theorem small_cost (hw : 1 ≤ w) :
    reserve (x^w) * (2*bins (Vector (x^a))) ≤ x^(2*x^w) := by
  apply (Nat.mul_le_mul g.allowance g.multiplicities).trans
  rw [← pow_add]
  exact Nat.pow_le_pow_right g.pos (by have := g.far; have := g.power hw; omega)

theorem finish_cost (hw : 1 ≤ w) (le : w+5 ≤ a) :
    reserve (x^w) * (2*bins (Vector (x^a))) ≤ (x^(a-w-3))^(x^w) := by
  rw [← pow_mul]
  exact (g.small_cost hw).trans
    (Nat.pow_le_pow_right g.pos (Nat.mul_le_mul_right _ (by omega)))

theorem scale (le : w+3 ≤ a) :
    x^(a-w-3) * (g.mainNoise w).R ≤ hrQ 2 (x^a) := by
  change x^(a-w-3) * x^(w+3) ≤ _
  rw [← pow_add,show a-w-3+(w+3) = a by omega]
  exact g.alphabet.1

end Window

end Knowing.Packing.Smaller
