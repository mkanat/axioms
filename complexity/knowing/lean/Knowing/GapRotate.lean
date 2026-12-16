import Knowing.GapTest
import Mathlib.Algebra.Group.Fin.Basic
import Mathlib.Algebra.Group.Units.Equiv

/-! # A fixed pair of possible wires per bit for every rotation -/

noncomputable section
namespace Knowing.Routing
open Finset
open scoped Classical

variable {r n q m : ℕ} [NeZero r] [NeZero n]

def residue (r : ℕ) [NeZero r] (j : ℕ) : Fin r :=
  ⟨j % r, Nat.mod_lt _ (NeZero.pos r)⟩

def repeatTo (n : ℕ) (u : Fin r → Bool) (j : Fin n) := u (residue r j.val)

/-- Only the table that selects the wire changes. Neither address depends on s. -/
def pick (s : Fin n) (v : Fin r → Bool) (j : Fin n) :=
  if j.val < s.val then v (residue r (j.val+n)) else v (residue r j.val)

def rot (s : Fin n) : Equiv.Perm (Fin n) := Equiv.addRight s

theorem wire_pair (s : Fin n) (v : Fin r → Bool) :
    move (rot s) (repeatTo n (move (rot (residue r s.val)).symm v)) = pick s v := by
  funext j
  obtain ⟨i,rfl⟩ := (rot s).surjective j
  unfold move
  rw [Equiv.symm_apply_apply,Equiv.symm_symm]
  have idx : rot (residue r s.val) (residue r i.val) = residue r (i.val+s.val) := by
    apply Fin.ext
    exact (Nat.add_mod _ _ _).symm
  rw [repeatTo,idx]
  change _ = pick s v (i + s)
  unfold pick
  rw [Fin.val_add_eq_ite]
  split_ifs with h e f
  · rw [Nat.sub_add_cancel h]
  · omega
  · omega
  · rfl

def off (m : ℕ) (r : ℕ) [NeZero r] (t : Fin q) : Equiv.Perm (Fin r) :=
  rot (residue r (m*t.val))

theorem no_repeat (hm : 0 < m) (h : m*q ≤ r) :
    Distinct (fun (t : Fin q) (i : Fin r) => off m r t i) := by
  intro i t u eq
  change i + residue r (m*t.val) = i + residue r (m*u.val) at eq
  have v := congrArg Fin.val (add_left_cancel eq)
  have small (a : Fin q) := lt_of_lt_of_le (Nat.mul_lt_mul_of_pos_left a.isLt hm) h
  simp only [residue,Nat.mod_eq_of_lt (small _)] at v
  exact Fin.ext (Nat.eq_of_mul_eq_mul_left hm v)


private def within (r n : ℕ) [NeZero r] (p : Fin (n/r) × Fin r) : Fin n :=
  ⟨p.2.val + r*p.1.val,by
    have sz := Nat.mul_le_mul_left r p.1.isLt
    rw [Nat.mul_succ] at sz
    have := Nat.mul_div_le n r
    omega⟩

omit [NeZero n] in
private theorem index (p : Fin (n/r) × Fin r) :
    residue r (within r n p).val = p.2 := by
  apply Fin.ext
  simp only [within,residue,Nat.add_mul_mod_self_left,Nat.mod_eq_of_lt p.2.isLt]

omit [NeZero n] in
private theorem block (p : Fin (n/r) × Fin r) :
    (within r n p).val / r = p.1.val := by
  simp [within,Nat.add_mul_div_left _ _ (NeZero.pos r),Nat.div_eq_of_lt p.2.isLt]

omit [NeZero n] in
theorem repeats (x y : Fin r → Bool) :
    n/r * mismatch x y ≤ mismatch (repeatTo n x) (repeatTo n y) := by
  let pairs := (univ : Finset (Fin (n/r))) ×ˢ (univ.filter fun i => x i ≠ y i)
  have size : pairs.card = n/r * mismatch x y := by simp [pairs,mismatch]
  rw [← size]
  apply card_le_card_of_injOn (within r n)
  · intro p hp
    have diff := (mem_filter.mp (mem_product.mp hp).2).2
    exact mem_filter.mpr ⟨mem_univ _, by simpa only [repeatTo,index] using diff⟩
  · intro p _ a _ e
    apply Prod.ext
    · exact Fin.ext (by rw [← block p,e,block])
    · rw [← index p,e,index]

end Knowing.Routing
