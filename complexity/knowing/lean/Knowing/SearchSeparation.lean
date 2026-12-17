import Knowing.RowSearchCircuit

/-! # One classical output cannot be close to both quantum outputs -/

noncomputable section
namespace Knowing.SparseQueries
open Finset
open scoped Classical

open MarkedOracle MarkedOracle.Hybrid
namespace Lower

variable {R C : Type} [Fintype R] [Nonempty R] [DecidableEq C] [DecidableEq R]
variable {m k j : ℕ} {b ε : ℝ}

omit [DecidableEq C] in
theorem density_new (x : R → C) (S : Finset R) (sc : S.card = k)
    (size : Fintype.card R = 2*m*k) :
    density (moved x S) = 1/(2*(m:ℝ)) := by
  have hp := Fintype.card_pos (α:=R)
  have pos : 0 < k := Nat.pos_of_ne_zero (by intro e; simp [e] at size)
  have pos' : 0 < m := Nat.pos_of_ne_zero (by intro e; simp [e] at size)
  rw [density,hits_moved,sc,size]
  push_cast
  field_simp

omit [DecidableEq R] in
theorem score_old (x : R → C) (j : ℕ) :
    mass (final j (old x)) (success R) = 0 := by
  rw [verified_score]
  simp [density,hits_old,zero]

theorem separated (x : R → C) (S : Finset R) (j : ℕ) :
    mass (final j (moved x S)) (success R) ≤ gap (final j (old x)) (final j (moved x S))^2 := by
  rw [gap_sq]
  unfold mass
  let f := final j (old x)
  let g := final j (moved x S)
  apply le_trans _ (sum_le_sum_of_subset_of_nonneg (subset_univ (success R))
    (f:=fun p => (f p - g p)^2) fun _ _ _ => sq_nonneg _)
  refine sum_le_sum fun p hp => ?_
  obtain ⟨i,b⟩ := p
  cases b with
  | true => simp [success,Circuit.yes] at hp
  | false =>
    have e : f (i,false) = 0 := by simp [f,verify,old]
    rw [e,zero_sub,neg_sq]

theorem at_least (x : R → C) (S : Finset R) (sc : S.card = k)
    (size : Fintype.card R = 2*m*k) (hb : 0 < b) (small : b ≤ 1/128)
    (lo : (↑(j+1:ℕ):ℝ)^2 / b ≤ 16*m) (hi : 8*m ≤ (↑(j+1:ℕ):ℝ)^2 / b) :
    4*b ≤ mass (final j (moved x S)) (success R) := by
  have hm : 1 ≤ m := by
    have hp := Fintype.card_pos (α:=R)
    rw [size] at hp
    by_contra! h
    simp [show m=0 by omega] at hp
  rw [verified_score,density_new x S sc size]
  exact high (by omega) hb small hm lo hi

omit [Nonempty R] [DecidableEq R] in
theorem gap_sym (u v : Vec R) : gap u v = gap v u := by
  unfold gap
  congr 1
  exact sum_congr rfl fun _ _ => sub_sq_comm _ _

theorem fail_state (x : R → C) (S : Finset R) (v : Vec R)
    (bound : 4*ε^2 ≤ mass (final j (moved x S)) (success R))
    (acc : gap (final j (old x)) v < ε) :
    ¬gap (final j (moved x S)) v < ε := by
  intro h
  have between := triangle (final j (old x)) v (final j (moved x S))
  rw [gap_sym v] at between
  have sm : gap (final j (old x)) (final j (moved x S)) < 2*ε := by linarith
  have le := pow_lt_pow_left₀ sm (nonneg _ _) (by decide : 2 ≠ 0)
  linarith only [le,bound,separated x S j]

theorem fail_probability (x : R → C) (S : Finset R) (y : ℝ)
    (bound : 4*ε ≤ mass (final j (moved x S)) (success R))
    (acc : |mass (final j (old x)) (success R) - y| < ε) :
    ¬|mass (final j (moved x S)) (success R) - y| < ε := by
  intro h
  rw [score_old,abs_lt] at acc
  rw [abs_lt] at h
  linarith

end Lower

end Knowing.SparseQueries
