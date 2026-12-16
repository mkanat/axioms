import Knowing.Turns

/-! # Three segments and a single jump

The tree on each end tests the phase. The middle segment erases one
bit at a time, using an address range that shrinks geometrically.
-/

namespace Knowing.Inversions.Layers

def pos (k v a i : ℕ) :=
  if i ≤ k then part v (k-i)
  else if i ≤ 2*k+1 then edge v a (i-(k+1))
  else part v (i-(2*k+1))

def keep (k v a i x : ℕ) :=
  if i ≤ k then x = part v (k-i)
  else if i ≤ 2*k+1 then keepWord v a (i-(k+1)) x
  else x < part v (i-(2*k+1))

def cross (k v a i x y : ℕ) := keep k v a i x ∧ ¬keep k v a (i+1) y

def width (k d i : ℕ) := d+1 + if i ≤ k then 0 else 2 * (2^k / 2^(i-(k+1)))

variable {k d v a i x : ℕ}

theorem left_pos (lt : i ≤ k) : pos k v a i = part v (k-i) := by simp [pos,lt]

theorem left_keep (lt : i ≤ k) : keep k v a i x ↔ x = part v (k-i) := by simp [keep,lt]

theorem erase_pos (lo : k < i) (hi : i ≤ 2*k+1) :
    pos k v a i = edge v a (i-(k+1)) := by simp [pos,not_le.mpr lo,hi]

theorem erase_keep (lo : k < i) (hi : i ≤ 2*k+1) :
    keep k v a i x ↔ keepWord v a (i-(k+1)) x := by simp [keep,not_le.mpr lo,hi]

theorem right_pos (word : a < 2^k) (le : 2*k+1 ≤ i) :
    pos k v a i = part v (i-(2*k+1)) := by
  rcases eq_or_lt_of_le le with rfl|lt
  · rw [erase_pos (by omega) le_rfl,show 2*k+1-(k+1)=k by omega]
    simp [edge,small word]
  simp [pos,show ¬ i ≤ k by omega,not_le.mpr lt]

theorem right_keep (p : 0 < k) (word : a < 2^k) (le : 2*k+1 ≤ i) :
    keep k v a i x ↔ x < part v (i-(2*k+1)) := by
  rcases eq_or_lt_of_le le with rfl|lt
  · rw [erase_keep (by omega) le_rfl,show 2*k+1-(k+1)=k by omega]
    simp [keepWord,edge,small word]
    omega
  simp [keep,show ¬ i ≤ k by omega,not_le.mpr lt]

theorem bound (phase : v < d) (word : a < 2^k) (i : ℕ) :
    pos k v a i < width k d i := by
  have low (r) : part v r ≤ v := Nat.div_le_self _ _
  unfold pos width
  split_ifs
  · have := low (k-i)
    omega
  · have h : part a (i-(k+1)) ≤ 2^k / 2^(i-(k+1)) := Nat.div_le_div_right word.le
    have := short (part a (i-(k+1)))
    unfold edge
    omega
  have := low (i-(2*k+1))
  omega

end Knowing.Inversions.Layers
