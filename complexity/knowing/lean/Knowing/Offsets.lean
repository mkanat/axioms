import Knowing.Activate

/-! # Small integral witnesses for the strict circuit inequalities -/

noncomputable section
namespace Knowing.Activate
open Finset
open scoped Classical

variable {I V : Type} [Fintype I] [DecidableEq I] (w : I → ℕ)

def scale := ∑ i, (w i:ℝ)
def allowance (k : ℕ) := (scale w + 1) * 3^k

omit [DecidableEq I] in
theorem spend (k : ℕ) : scale w < allowance w k := by
  have h : 0 ≤ scale w := sum_nonneg (fun _ _ => Nat.cast_nonneg _)
  exact lt_of_lt_of_le (by linarith : scale w < scale w + 1)
    (le_mul_of_one_le_right (by linarith) (one_le_pow₀ (by norm_num)))

omit [DecidableEq I] in
theorem extra (k : ℕ) : 0 < allowance w k :=
  lt_of_le_of_lt (sum_nonneg (fun _ _ => Nat.cast_nonneg _)) (spend w k)

omit [DecidableEq I] in
theorem grow {i j : ℕ} (lt : i < j) : 2*allowance w i < allowance w j := by
  have pos := extra w i
  calc
    2*allowance w i < allowance w (i+1) := by
      unfold allowance at *
      rw [pow_succ]
      linarith
    _ ≤ allowance w j := mul_le_mul_of_nonneg_left
      (pow_le_pow_right₀ (by norm_num : (1:ℝ) ≤ 3) lt)
      (add_nonneg (sum_nonneg fun _ _ => Nat.cast_nonneg _) zero_le_one)

def setInputs (s : ℝ) (A : Finset I) (i : I) := (if i ∈ A then s else 0) + 1

variable {w} {n : ℕ} {C : Circuit I V} {A : Finset I} {f : V → Prop}

theorem setTotal (total : ∑ i ∈ A, w i = n) (s : ℝ) :
    sumScore w (setInputs s A) = (n:ℝ)*s + scale w := by
  rw [← total]
  simp [sumScore,setInputs,scale,mul_add,sum_add_distrib,mul_ite,sum_mul]

def level (w : I → ℕ) (C : Circuit I V) (s : ℝ) (f : V → Prop) (j : V) :=
  allowance w (C.depth j) - if f j then 0 else s

theorem achieve (total : ∑ i ∈ A, w i = n) (hw : ∀ i, 0 < w i)
    (ok : ∀ j, f j ↔ semantics A f (C.op j)) {s : ℝ} (pos : 0 < s) (j : V) :
    rule w n s (setInputs s A) (level w C s f) (level w C s f j) (C.op j) := by
  have eq := ok j
  have h := C.order j
  have budget := extra w (C.depth j)
  cases e : C.op j with
  | const b =>
    cases b <;> simp [e,semantics] at eq <;> simp [rule,level,eq] <;> linarith
  | pos i =>
    have le : (w i:ℝ) ≤ scale w := single_le_sum (f:=fun i => (w i:ℝ))
      (fun _ _ => Nat.cast_nonneg _) (mem_univ _)
    have hi : (1:ℝ) ≤ w i := by exact_mod_cast hw i
    have top := spend w (C.depth j)
    simp [e,semantics] at eq
    by_cases hit : i ∈ A <;> simp [rule,level,eq,hit,setInputs] <;> linarith
  | neg i =>
    have top := spend w (C.depth j)
    have hi : (1:ℝ) ≤ w i := by exact_mod_cast hw i
    have big := le_mul_of_one_le_left pos.le hi
    simp [e,semantics] at eq
    rw [rule,setTotal total]
    by_cases hit : i ∈ A <;> simp [level,eq,hit,setInputs] <;> linarith
  | both a b =>
    simp only [e,semantics,below] at h eq
    have h₁ := grow w h.1
    have h₂ := grow w h.2
    by_cases ha : f a <;> by_cases hb : f b <;> simp [rule,level,eq,ha,hb] <;> linarith
  | either a b =>
    simp only [e,semantics,below] at h eq
    have h₁ := grow w h.1
    have h₂ := grow w h.2
    by_cases ha : f a <;> by_cases hb : f b <;> simp [rule,level,eq,ha,hb] <;>
      constructor <;> linarith

theorem exact (total : ∑ i ∈ A, w i = n) (hw : ∀ i, 0 < w i)
    (ok : ∀ j, f j ↔ semantics A f (C.op j)) (v : V) :
    feasible w n C v A ↔ ¬f v := by
  refine ⟨sound total ok, fun no => ?_⟩
  let s := allowance w (C.depth v) + 1
  have pos : 0 < s := add_pos (extra w _) zero_lt_one
  refine ⟨s,setInputs s A,level w C s f,pos,?_,?_,achieve total hw ok pos,?_⟩
  · intro i
    unfold setInputs
    split <;> linarith
  · intro i hi
    simp [setInputs,hi]
  simp [level,no,s]

end Knowing.Activate
