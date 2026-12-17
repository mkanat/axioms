import Knowing.OracleClock

/-! # Prescribing every recurrent cell of a finite Boolean algebra -/

noncomputable section
namespace Knowing.MarkedOracle
open Finset
open scoped Classical

namespace Cells

abbrev Test := ℕ → ℕ → Prop
def trueTest (P : Test) := ∀ q, ∃ t, P q t
def pass (P : Test) (r : ℕ) := ∀ q ≤ r, ∃ t, P q t

theorem passes {P : Test} (h : trueTest P) (r : ℕ) : pass P r := fun q _ => h q

theorem fails {P : Test} (h : ¬trueTest P) : ∃ b, ∀ r ≥ b, ¬pass P r := by
  unfold trueTest at h
  push Not at h
  obtain ⟨b,hb⟩ := h
  refine ⟨b,fun r hr ok => ?_⟩
  obtain ⟨t,ht⟩ := ok b hr
  exact hb t ht

variable (G : ℕ → Test) (X : Word → Test)

def eligible (w : Word) :=
  ∀ k ≤ w.1, pass (X ⟨k,cut k (extend w.2)⟩) w.1 ∨ ∃ s < k, pass (G s) w.1

/-- A true gate at m stops the restrictions past m. All smaller gates fail.
This uses only finitely many switch values. -/
structure Select {m : ℕ} (B : Block m → Prop) : Prop where
  inhabited : ∃ u, B u
  earlier : ∀ k < m, ∀ u : Block k, trueTest (X ⟨k,u⟩)
  chosen : ∀ u : Block m, trueTest (X ⟨m,u⟩) ↔ B u
  shut : ∀ s < m, ¬trueTest (G s)
  stop : trueTest (G m)

variable {G X} {m : ℕ} {B : Block m → Prop} (sel : Select G X B)

include sel

theorem extensions {u : Block m} (h : B u) {r : ℕ} :
    eligible G X ⟨r,cut r (extend u)⟩ := by
  intro k le
  change k ≤ r at le
  dsimp only
  rw [cut_extend le]
  rcases lt_trichotomy k m with lt | eq | gt
  · exact Or.inl (passes (sel.earlier _ lt _) r)
  · subst k
    rw [cut_self]
    exact Or.inl (passes ((sel.chosen u).mpr h) r)
  exact Or.inr ⟨m,gt,passes sel.stop r⟩

theorem busy (b : ℕ) : ∃ w : Word, b ≤ w.1 ∧ eligible G X w := by
  obtain ⟨u,h⟩ := sel.inhabited
  exact ⟨⟨m+b,cut (m+b) (extend u)⟩,Nat.le_add_left _ _,
    extensions sel h⟩

theorem often (c : Clock) {u : Block m} (h : B u) (k : ℕ) :
    ∃ n ≥ k, cut m (row c (eligible G X) n) = u := by
  let w : Word := ⟨m+k,cut (m+k) (extend u)⟩
  have ok : eligible G X w := extensions sel h
  refine ⟨c.slot w,(Nat.le_add_left k m).trans (c.late w),?_⟩
  rw [row_at c _ w ok]
  exact (cut_extend (Nat.le_add_right m k) (extend u)).trans (cut_self u)

theorem final_choices (c : Clock) :
    ∃ k, ∀ n ≥ k, B (cut m (row c (eligible G X) n)) := by
  have shut (i : Fin m) : ∃ b, ∀ r ≥ b, ¬pass (G i) r :=
    fails (sel.shut i i.isLt)
  choose a ha using shut
  have check (u : Block m) : ∃ b, ∀ r ≥ b, pass (X ⟨m,u⟩) r → B u := by
    by_cases h : B u
    · exact ⟨0,fun _ _ _ => h⟩
    obtain ⟨b,hb⟩ := fails (mt (sel.chosen u).mp h)
    exact ⟨b,fun r hr ok => (hb r hr ok).elim⟩
  choose d hd using check
  refine eventual c _ (busy sel) (fun x => B (cut m x)) (m+univ.sup a+univ.sup d) ?_
  intro w hw ok
  rcases ok m (by omega) with x | ⟨s,lt,g⟩
  · apply hd _ w.1 _ x
    exact (le_sup (f:=d) (mem_univ _)).trans (by omega)
  exact (ha ⟨s,lt⟩ w.1 ((le_sup (f:=a) (mem_univ _)).trans (by omega)) g).elim

theorem recurrent (c : Clock) (D : Block m → Prop) :
    (∀ k, ∃ n ≥ k, D (cut m (row c (eligible G X) n))) ↔ ∃ u, B u ∧ D u := by
  constructor
  · intro h
    obtain ⟨k,hk⟩ := final_choices sel c
    obtain ⟨n,hn,d⟩ := h k
    exact ⟨_,hk n hn,d⟩
  rintro ⟨u,h,d⟩ k
  obtain ⟨n,hn,e⟩ := often sel c h k
  exact ⟨n,hn,e.symm ▸ d⟩

end Cells

end Knowing.MarkedOracle
