import Knowing.Mixing

/-!
# A local obstruction on two permutations related by a swap

Suppose rows i,j have different owners at σ, and let τ interchange
their images. If τ's tests allow both old edges, σ's tests must
forbid both new ones. The reason is that the mixing argument can
tolerate one missing edge of τ.
-/

namespace Knowing.Split
open Finset
variable {V : Type} [Fintype V] [DecidableEq V]

def switch (σ : Equiv.Perm V) (i j : V) : Equiv.Perm V := (Equiv.swap i j).trans σ

omit [Fintype V] in
theorem switch_twice (σ : Equiv.Perm V) (i j : V) : switch (switch σ i j) i j = σ := by
  ext k
  simp [switch]

omit [Fintype V] in
theorem switch_comm (σ : Equiv.Perm V) (i j : V) : switch σ i j = switch σ j i := by
  rw [switch,switch,Equiv.swap_comm]

variable {σ : Equiv.Perm V} {f : Triple V} {s u : Tests V} {w : ℕ}

omit [DecidableEq V] in
private theorem no_dup (ok : Explains f 0 w σ s) (i : V) : i ∉ s.repeated := by
  have h := card_eq_zero.mp (Nat.eq_zero_of_le_zero ok.copies)
  simp [h]

theorem one_crossing (hf : Sound f) (i j : V) (hs : Explains f 0 w σ s)
    (hu : Explains f 0 w (switch σ i j) u) (sp : s.owner i ≠ s.owner j)
    (li : (i,σ i) ∉ u.zeros) (lj : (j,σ j) ∉ u.zeros) : (j,σ i) ∈ s.zeros := by
  by_contra hj
  let G (e : V × V) := decide (e ∉ s.zeros ∧ e ∉ u.zeros)
  have pass : survives s σ G := by
    constructor
    · intro k
      apply decide_eq_true
      refine ⟨hs.legal k,?_⟩
      by_cases hi : k = i
      · exact hi.symm ▸ li
      by_cases he : k = j
      · exact he.symm ▸ lj
      simpa [switch,Equiv.swap_apply_of_ne_of_ne hi he] using hu.legal k
    · exact fun e h => by simp [G,h]
  have rest (k) (hk : k ≠ i) : G (k,switch σ i j k) = true := by
    apply decide_eq_true
    refine ⟨?_,hu.legal k⟩
    by_cases he : k = j
    · subst k
      simpa [switch] using hj
    simpa [switch,Equiv.swap_apply_of_ne_of_ne hk he] using hs.legal k
  obtain ⟨a,b⟩ := endpoints hf hs.works hu.works pass i (no_dup hu i) rest
    (fun e h => by simp [G,h])
  have bj : s.asks (u.owner i) j := by simpa [switch] using b
  exact sp ((a.resolve_right (no_dup hs _)).trans (bj.resolve_right (no_dup hs _)).symm)

def cross (s : Tests V) (i j : V) : ℕ := if s.owner i ≠ s.owner j then 1 else 0

def bill (s : Tests V) (σ : Equiv.Perm V) (i j : V) : ℕ :=
  if (i,σ j) ∈ s.zeros then 1 else 0

private theorem pay (hf : Sound f) (i j : V) (hs : Explains f 0 w σ s)
    (hu : Explains f 0 w (switch σ i j) u) (sp : s.owner i ≠ s.owner j) :
    1 ≤ bill u (switch σ i j) i j + bill u (switch σ i j) j i ∨
      2 ≤ bill s σ i j + bill s σ j i := by
  by_cases li : (i,σ i) ∈ u.zeros
  · left
    simp [bill,switch,li]
  by_cases lj : (j,σ j) ∈ u.zeros
  · left
    simp [bill,switch,lj]
  have ji := one_crossing hf i j hs hu sp li lj
  rw [switch_comm] at hu
  have ij := one_crossing hf j i hs hu sp.symm lj li
  right
  simp [bill,ij,ji]

theorem swap_cost (hf : Sound f) (i j : V) (hs : Explains f 0 w σ s)
    (hu : Explains f 0 w (switch σ i j) u) :
    cross s i j + cross u i j ≤
      (bill s σ i j + bill s σ j i) +
      (bill u (switch σ i j) i j + bill u (switch σ i j) j i) := by
  have hi := pay hf i j hs hu
  have hj := pay hf i j hu (s := u) (u := s) (by rw [switch_twice]; exact hs)
  rw [switch_twice] at hj
  unfold cross
  by_cases h : s.owner i ≠ s.owner j
  · rw [ite_eq_left h]
    have := hi h
    by_cases k : u.owner i ≠ u.owner j
    · rw [ite_eq_left k]
      have := hj k
      omega
    · rw [ite_eq_right k]
      omega
  · rw [ite_eq_right h]
    by_cases k : u.owner i ≠ u.owner j
    · rw [ite_eq_left k]
      have := hj k
      omega
    · rw [ite_eq_right k]
      exact Nat.zero_le _

end Knowing.Split
