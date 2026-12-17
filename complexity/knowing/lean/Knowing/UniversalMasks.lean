import Knowing.RosserComparison

/-! # Uniform tests for switched edges and the complete finite inclusion diagram -/

noncomputable section
namespace Knowing.MarkedOracle
open Finset
open scoped Classical

namespace Cuts
open Rosser

def enabled (R : Check) := ∃ p, valid R p

def trial (R : Check) (w t : ℕ) := ∃ p ≤ w, ∀ v ≤ t, R p v

theorem trial_enables {R : Check} {w : ℕ} (pass : ∀ t, trial R w t) :
    enabled R := by
  by_contra bad
  obtain ⟨u,hu⟩ := finite_refutations R (w+1) fun p _ h => bad ⟨p,h⟩
  obtain ⟨p,hp,ok⟩ := pass u
  obtain ⟨v,hv,no⟩ := hu p (Nat.lt_succ_of_le hp)
  exact no (ok v hv)

variable (G : ℕ → Check) (X : ℕ → ℕ → Check)

/-- Only bounded quantifiers after the current witness and stage. -/
def matrix : Test := fun i j w t =>
  trial (X i j) w t ∧ ∀ s < max i j, trial (G s) w t

def gateOn (s : ℕ) := enabled (G s)
def arcOn (i j : ℕ) := enabled (X i j)

theorem gate_matrix :
    edge (matrix G X) = gated (gateOn G) (arcOn X) := by
  funext i j
  apply propext
  constructor
  · rintro (z | ⟨w,h⟩)
    · exact Or.inl z
    exact Or.inr ⟨trial_enables (w:=w) (fun t => (h t).1),
      fun s hs => trial_enables (w:=w) (fun t => (h t).2 s hs)⟩
  rintro (z | ⟨⟨x,hx⟩,g⟩)
  · exact Or.inl z
  have all (s : Fin (max i j)) : ∃ a, valid (G s) a := g _ s.isLt
  choose a ha using all
  refine Or.inr ⟨x + univ.sup a,fun _ => ⟨⟨x,Nat.le_add_right _ _,fun v _ => hx v⟩,?_⟩⟩
  intro s hs
  let k : Fin (max i j) := ⟨s,hs⟩
  exact ⟨a k,(le_sup (f:=a) (mem_univ k)).trans (Nat.le_add_left _ _),fun v _ => ha k v⟩

def mask := label (matrix G X)

theorem diagram (c : Stamp) {D : ℕ → ℕ → Prop} {m : ℕ} (ord : Prefix D m)
    (on : ∀ s < m, gateOn G s) (off : ¬gateOn G m)
    (switches : ∀ i j, i ≤ m → j ≤ m → (arcOn X i j ↔ D i j)) (i j : ℕ)
    (hi : i ≤ m) (hj : j ≤ m) :
    Almost (mask G X c i) (mask G X c j) ↔ D i j := by
  unfold mask
  rw [← reach_iff_almost,Reach,gate_matrix]
  exact prescribe on off switches ord hi hj

theorem actual (c : Stamp) (off : ∀ i j, ¬arcOn X i j) (i j : ℕ) :
    Almost (mask G X c i) (mask G X c j) ↔ i = 0 ∨ i = j := by
  unfold mask
  rw [← reach_iff_almost,Reach,gate_matrix]
  exact standard_world off _ _ _

end Cuts

end Knowing.MarkedOracle
