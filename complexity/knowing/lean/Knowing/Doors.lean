import Knowing.Positions

/-! # Classifying every departure from the cut

All departures at a given level have the same head. Their tails are
the current address or the preceding integer. Every departure is spent.
-/

namespace Knowing.Inversions.Layers

def door (k v a i : ℕ) :=
  if i < k then pos k v a (i+1) - 1 else pos k v a (i+1)

def Allowed (k v a i x y : ℕ) :=
  y = door k v a i ∧ (x = pos k v a i ∨ x = pos k v a i - 1)

def Done (k v a i x y : ℕ) :=
  ∀ u c, c < 2^k → x = pos k u c i → y = pos k u c (i+1) → Before u c v a

variable {k v a w b i : ℕ}

private theorem entering (early : Before w b v a) (lt : i < k)
    (h : cross k v a i (pos k w b i) (pos k w b (i+1))) :
    Allowed k v a i (pos k w b i) (pos k w b (i+1)) ∧
    Done k v a i (pos k w b i) (pos k w b (i+1)) := by
  have same := (left_keep lt.le).mp h.1
  rw [left_pos lt.le] at same
  have less : part w (k-(i+1)) < part v (k-(i+1)) := by
    apply lt_of_le_of_ne (ordered early.1 _)
    intro e
    exact h.2 ((left_keep lt).mpr ((left_pos lt).trans e))
  constructor
  · unfold Allowed door
    rw [ite_eq_left lt,left_pos lt.le,left_pos lt.le,left_pos lt,left_pos lt]
    refine ⟨?_,Or.inl same⟩
    rw [show k-i = k-(i+1)+1 by omega] at same
    exact Nat.eq_sub_of_add_eq (sibling same less)
  intro u c _ _ eq
  rw [left_pos lt,left_pos lt] at eq
  have e := prior (eq ▸ less : part u (k-(i+1)) < part v (k-(i+1)))
  exact ⟨e.le,fun k => (e.ne k).elim⟩

private theorem leaving (p : 0 < k) (word : a < 2^k) (old : b < 2^k)
    (early : Before w b v a) (lt : 2*k+1 ≤ i)
    (h : cross k v a i (pos k w b i) (pos k w b (i+1))) :
    Allowed k v a i (pos k w b i) (pos k w b (i+1)) ∧
    Done k v a i (pos k w b i) (pos k w b (i+1)) := by
  have more : 2*k+1 ≤ i+1 := by omega
  unfold cross at h
  rw [right_pos old lt,right_pos old more,right_keep p word lt,right_keep p word more,
    show i+1-(2*k+1)=i-(2*k+1)+1 by omega] at h
  have same := le_antisymm (ordered early.1 _) (not_lt.mp h.2)
  constructor
  · unfold Allowed door
    rw [ite_eq_right (show ¬i < k by omega),right_pos old lt,right_pos old more,
      right_pos word lt,right_pos word more,show i+1-(2*k+1)=i-(2*k+1)+1 by omega]
    refine ⟨same,Or.inr ?_⟩
    have := sibling same h.1
    omega
  intro u c hc e _
  rw [right_pos old lt,right_pos hc lt] at e
  have l := prior (e ▸ h.1 : part u (i-(2*k+1)) < part v (i-(2*k+1)))
  exact ⟨l.le,fun k => (l.ne k).elim⟩

private theorem jump (early : Before w b v a)
    (h : cross k v a k (pos k w b k) (pos k w b (k+1))) : False := by
  obtain ⟨yes,no⟩ := h
  rw [left_keep le_rfl,left_pos le_rfl,Nat.sub_self,first,first] at yes
  have le : shift b ≤ shift a := grows (early.2 yes)
  have hi : k+1 ≤ 2*k+1 := by omega
  rw [erase_pos (by omega) hi,erase_keep (by omega) hi,Nat.sub_self] at no
  exact no ⟨by simp [edge,yes,le],fun _ => rfl⟩

theorem crossed (p : 0 < k) (word : a < 2^k) (old : b < 2^k)
    (early : Before w b v a)
    (h : cross k v a i (pos k w b i) (pos k w b (i+1))) :
    Allowed k v a i (pos k w b i) (pos k w b (i+1)) ∧
    Done k v a i (pos k w b i) (pos k w b (i+1)) := by
  rcases lt_trichotomy i k with lt|rfl|lo
  · exact entering early lt h
  · exact (jump early h).elim
  by_cases right : 2*k+1 ≤ i
  · exact leaving p word old early right h
  have hi : i+1 ≤ 2*k+1 := by omega
  have hi' : i ≤ 2*k+1 := by omega
  have lo' : k < i+1 := by omega
  have e : i+1-(k+1) = i-(k+1)+1 := by omega
  unfold cross at h
  rw [erase_pos lo hi',erase_pos lo' hi,erase_keep lo hi',erase_keep lo' hi,e] at h
  constructor
  · unfold Allowed door
    rw [ite_eq_right (not_lt.mpr lo.le),erase_pos lo hi',erase_pos lo hi',
      erase_pos lo' hi,erase_pos lo' hi,e]
    exact narrow early h.1 h.2
  intro u c _ s t
  rw [erase_pos lo hi',erase_pos lo hi'] at s
  rw [erase_pos lo' hi,erase_pos lo' hi,e] at t
  exact retired early h.1 h.2 s t

end Knowing.Inversions.Layers
