import Bisect

/-! Count native Euclidean divisions on the same inverse families,
including the final division with remainder zero. -/
namespace GCDDivision

def divisions (a b : ℕ) : ℕ :=
  if h : 0 < b then 1 + divisions b (a % b) else 0
termination_by b
decreasing_by exact Nat.mod_lt _ h

inductive Built (p q : ℕ) : ℕ → ℕ → ℕ → Prop where
  | seed : Built p q 0 p q
  | step {k x y : ℕ} (i : ℕ) : Built p q k x y →
      Built p q (k+1) (x+y) (2^i*(x+y)+x)

theorem phase {x y : ℕ} (xp : 0<x) (yp : 0<y) (i : ℕ) :
    divisions (2^i*(x+y)+x) (x+y) = 1 + divisions y x := by
  have p : 0 < x+y := by omega
  rw [divisions, dite_eq_left p,add_comm (_*_) x,Nat.add_mul_mod_self_right,
      Nat.mod_eq_of_lt (show x < x+y by omega)]
  conv_lhs => rw [divisions,dite_eq_left xp,Nat.add_mod_left]
  conv_rhs => rw [divisions,dite_eq_left xp]

theorem count {p q x y k : ℕ} (pp : 0<p) (pq : p≤q) (path : Built p q k x y) :
    0<x ∧ x≤y ∧ divisions y x = k + divisions q p := by
  induction path with
  | seed => exact ⟨pp,pq,by simp⟩
  | @step k x y i _ ih =>
    obtain ⟨xp,xy,id⟩ := ih
    have le : x+y ≤ 2^i*(x+y) := Nat.le_mul_of_pos_left _ (by positivity)
    rw [phase xp (by omega) i,id]
    omega

theorem equality_seed {x y k : ℕ} (path : Built 1 1 k x y) :
    divisions y x = k+1 := by
  rw [(count (by decide) le_rfl path).2.2]
  have eq : divisions 1 1 = 1 := by
    rw [divisions, dite_eq_left (by decide), Nat.mod_self,divisions]
    simp
  rw [eq]

theorem reversed {x y : ℕ} (lt : x<y) : divisions x y = 1+divisions y x := by
  rw [divisions, dite_eq_left (by omega), Nat.mod_eq_of_lt lt]

end GCDDivision
