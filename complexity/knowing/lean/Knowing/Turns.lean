import Knowing.Leading

/-! # No arc from an earlier phase can escape

An erasing arc that leaves the cut must end at the current shortened
prefix. Its tail is the current leaf or the previous sibling.
-/

namespace Knowing.Inversions.Layers

def Before (u b v a : ℕ) := u ≤ v ∧ (u = v → b ≤ a)

def keepWord (v a r x : ℕ) :=
  x ≤ edge v a r ∧ (x = edge v a r → r = 0)

variable {a b c r v w u : ℕ}

theorem retreat (early : Before w b v a)
    (yes : keepWord v a r (edge w b r))
    (no : ¬keepWord v a (r+1) (edge w b (r+1))) :
    w = v ∧ part b (r+1) = part a (r+1) ∧
      (part b r < part a r ∨ (r = 0 ∧ b = a)) := by
  have out : edge v a (r+1) ≤ edge w b (r+1) := by
    by_contra! lt
    exact no ⟨lt.le,fun h => (lt.ne h).elim⟩
  have fine := yes.1
  rw [diff w b r,diff v a r] at fine
  have le : part b r ≤ part a r := by omega
  have ge : part b (r+1) ≤ part a (r+1) := by rw [next,next]; omega
  have eq : w = v := by
    have := grows ge
    have := early.1
    unfold edge at out
    omega
  subst w
  have same : part b (r+1) = part a (r+1) := by
    have u : shift (part a (r+1)) ≤ shift (part b (r+1)) := Nat.le_of_add_le_add_left out
    by_contra! ne
    have lt := lt_of_le_of_ne ge ne
    have := grows (show part b (r+1)/2 ≤ part a (r+1)/2 by omega)
    rw [shift_eq (part a (r+1)),shift_eq (part b (r+1))] at u
    omega
  refine ⟨rfl,same,?_⟩
  rcases lt_or_eq_of_le le with l|e
  · exact Or.inl l
  have zero := yes.2 (by rw [edge,edge,e])
  exact Or.inr ⟨zero,by simpa [zero] using e⟩

theorem retired (early : Before w b v a)
    (yes : keepWord v a r (edge w b r))
    (no : ¬keepWord v a (r+1) (edge w b (r+1)))
    (s : edge w b r = edge u c r)
    (t : edge w b (r+1) = edge u c (r+1)) : Before u c v a := by
  obtain ⟨rfl,agree⟩ := unique s t
  obtain ⟨rfl,_,lt|⟨zero,eq⟩⟩ := retreat early yes no
  · exact ⟨le_rfl,fun _ => (prior (agree ▸ lt)).le⟩
  exact ⟨le_rfl,fun _ => by simp [zero,eq] at agree; exact agree.ge⟩

theorem narrow (early : Before w b v a)
    (yes : keepWord v a r (edge w b r))
    (no : ¬keepWord v a (r+1) (edge w b (r+1))) :
    edge w b (r+1) = edge v a (r+1) ∧
    (edge w b r = edge v a r ∨ edge w b r = edge v a r - 1) := by
  obtain ⟨rfl,e,l⟩ := retreat early yes no
  have h : edge w b (r+1) = edge w a (r+1) := by rw [edge,edge,e]
  refine ⟨h,?_⟩
  rcases l with l|⟨_,rfl⟩
  · right
    have := sibling e l
    rw [diff w b r,diff w a r,h]
    omega
  exact Or.inl rfl

end Knowing.Inversions.Layers
