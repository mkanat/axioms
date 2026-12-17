import Knowing.RowPriority
import Mathlib.Logic.Relation

/-! # Transitive closure of a relation given by an existential universal test -/

noncomputable section
namespace Knowing.MarkedOracle
open Finset
open scoped Classical

namespace Cuts

open Relation

abbrev Test := ℕ → ℕ → ℕ → ℕ → Prop

/-- Vertex 0 is a least element in every graph. -/
def edge (P : Test) (i j : ℕ) := i = 0 ∨ ∃ w, ∀ t, P i j w t

def approx (P : Test) (r s i j : ℕ) :=
  i ≤ r ∧ j ≤ r ∧ (i = 0 ∨ ∃ w ≤ r, ∀ t ≤ s, P i j w t)

abbrev Reach (P : Test) := ReflTransGen (edge P)
abbrev At (P : Test) (r s : ℕ) := ReflTransGen (approx P r s)

variable {P : Test} {i j r s : ℕ}

/-- At a fixed level every false witness has a finite refutation. -/
theorem settled (P : Test) (r : ℕ) : ∃ s, ∀ u ≥ s, ∀ i j, approx P r u i j → edge P i j := by
  let F := Fin (r+1)
  have bound (z : F × F × F) :
      ∃ b : ℕ, ∀ a ≥ b, (∀ t ≤ a, P z.1 z.2.1 z.2.2 t) → ∀ t, P z.1 z.2.1 z.2.2 t := by
    by_cases h : ∀ t, P z.1 z.2.1 z.2.2 t
    · exact ⟨0,fun _ _ _ => h⟩
    push Not at h
    obtain ⟨t,ht⟩ := h
    exact ⟨t,fun _ le pr => (ht (pr t le)).elim⟩
  choose b hb using bound
  refine ⟨univ.sup b,?_⟩
  rintro u hu a c ⟨ha,hc,h | ⟨w,hw,ok⟩⟩
  · exact Or.inl h
  let z : F × F × F := (⟨a,Nat.lt_succ_of_le ha⟩,⟨c,Nat.lt_succ_of_le hc⟩,
    ⟨w,Nat.lt_succ_of_le hw⟩)
  exact Or.inr ⟨w,hb z u ((le_sup (f:=b) (mem_univ z)).trans hu) ok⟩

theorem persists (h : Reach P i j) :
    ∃ k, ∀ r ≥ k, ∀ s, At P r s i j := by
  induction h with
  | refl => exact ⟨0,fun _ _ _ => .refl⟩
  | @tail a c _ e ih =>
    obtain ⟨k,hk⟩ := ih
    have one : ∃ b, ∀ r ≥ b, ∀ s, approx P r s a c := by
      rcases e with z | ⟨w,hw⟩
      · exact ⟨a+c,fun _ _ _ => ⟨by omega,by omega,Or.inl z⟩⟩
      exact ⟨a+c+w,fun _ _ _ => ⟨by omega,by omega,Or.inr ⟨w,by omega,fun t _ => hw t⟩⟩⟩
    obtain ⟨b,hb⟩ := one
    exact ⟨k+b,fun r hr s => (hk r (by omega) s).tail (hb r (by omega) s)⟩

theorem eventually_missed (P : Test) (r : ℕ) (no : ¬Reach P i j) :
    ∃ s, ¬At P r s i j := by
  obtain ⟨s,h⟩ := settled P r
  refine ⟨s,fun path => no ?_⟩
  clear no
  induction path with
  | refl => exact .refl
  | tail _ e ih => exact ih.tail (h s le_rfl _ _ e)

end Cuts

end Knowing.MarkedOracle
