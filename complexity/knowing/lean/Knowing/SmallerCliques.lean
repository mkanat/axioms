import Knowing.SampleBounds

/-! # An explicit exponential lower bound even for nested calls to smaller CLIQUE -/

noncomputable section
namespace Knowing.Packing.Smaller
open Finset
open scoped Classical

open Knowing.Packing.Split
variable {x j a m b n k N s : ℕ} {p q : ℝ}

theorem Window.fit_target (g : Window x j a) {e : ℕ} (le : 3*a+5 ≤ 2*e) :
    space (x^a) 1 ≤ x^e := by
  have high := g.high
  have cap : 2*8194^2*1^2 ≤ x^2 :=
    (by decide : 2*8194^2*1^2 ≤ (2^20)^2).trans (Nat.pow_le_pow_left high _)
  have h : (space (x^a) 1)^2 ≤ (x^e)^2 := by
    apply (area_sq (x^a) 1 (by decide)).trans
    apply (Nat.mul_le_mul cap (Nat.pow_le_pow_left g.alphabet.2 _)).trans
    rw [← pow_mul x (a+1),← pow_add,← pow_mul x e]
    exact Nat.pow_le_pow_right g.pos (by omega)
  exact le_of_not_gt fun gt => h.not_gt (Nat.pow_lt_pow_left gt (by decide))

theorem band (m b : ℕ) (start : 6 ≤ m) (lo : 32*m+1 ≤ b) (hi : b ≤ 8*m^2) :
    Band m b (16*m^2) (16*m^2-8*m) (24*m^2-b) (2*b-64*m) :=
  ⟨start,lo,hi,rfl,by omega,by omega,by omega⟩

theorem smaller (start : 6 ≤ m) (lo : 32*m+1 ≤ b) (hi : b ≤ 8*m^2)
    (g : Window x j (16*m^2)) (size : n ≤ x^(24*m^2-b))
    (enough : x^(24*m^2+3) ≤ min k (N-k))
    (gap : 1/4 < p-q) (solve : solvesWith N k n s p q) : 2^(x^(2*b-64*m)) < s := by
  obtain ⟨c⟩ := (band m b start lo hi).budget g size
  obtain ⟨f⟩ := g.finish
  have ok := (g.fit_target (by omega : 3*(16*m^2)+5 ≤ 2*(24*m^2+3))).trans enough
  obtain ⟨r,v⟩ := le_min_iff.mp ok
  have nx := pow_pos g.pos (24*m^2+3)
  have nk := (le_min_iff.mp enough).2
  have h := hierarchy c f g.big (pow_pos g.pos _) (by unfold reserve; positivity)
    ((area _ 1 (by decide)).1.trans r) v (by omega) gap solve
  exact Nat.lt_of_mul_lt_mul_left h

theorem smaller_half (start : 6 ≤ m) (lo : 32*m+1 ≤ b) (hi : b ≤ 8*m^2)
    (g : Window x j (16*m^2)) (size : n ≤ x^(24*m^2-b)) (enough : x^(24*m^2+4) ≤ N)
    (gap : 1/4 < p-q) (solve : solvesWith N ((N+1)/2) n s p q) :
    2^(x^(2*b-64*m)) < s := by
  have h := Nat.mul_le_mul_left (x^(24*m^2+3)) (by have := g.high; omega : 2 ≤ x)
  rw [pow_succ x (24*m^2+3)] at enough
  exact smaller start lo hi g size (by omega) gap solve

theorem exact_half (start : 6 ≤ m) (lo : 32*m+1 ≤ b) (hi : b ≤ 8*m^2)
    (g : Window x j (16*m^2)) (size : n ≤ x^(24*m^2-b)) (enough : x^(24*m^2+4) ≤ N)
    (solve : exactWith N ((N+1)/2) n s) : 2^(x^(2*b-64*m)) < s :=
  smaller_half start lo hi g size enough (by norm_num) solve.random

end Knowing.Packing.Smaller
