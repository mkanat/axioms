import Knowing.ProofArms
import Knowing.PairedRestriction

/-! # An ordered resolution tree of width four, recording the order of its leaves -/

noncomputable section
namespace Knowing.ProofCut
open Finset
open scoped Classical

open PrefixProof (TrueAt)
abbrev Line (V : Type) := PrefixProof.Clause V
abbrev Lit (V : Type) := V × Bool
def flip {V : Type} (x : Lit V) : Lit V := (x.1,!x.2)

variable {V I : Type} [DecidableEq V] {ρ : V → ℕ} {F : I → Line V}

def Earlier (ρ : V → ℕ) (x : Lit V) (S : Line V) :=
  ∀ y ∈ S, ρ x.1 < ρ y.1

/-- Every input leaf is named. Repetition in the tree is repetition
in this list. Both parents must actually contain the chosen pivot. -/
inductive Tree (ρ : V → ℕ) (F : I → Line V) : List I → Line V → Prop where
  | leaf (i : I) (bound : (F i).card ≤ 4) : Tree ρ F [i] (F i)
  | step {s t : List I} {A B : Line V} (x : Lit V)
      (l : Tree ρ F s (insert x A)) (r : Tree ρ F t (insert (flip x) B))
      (a : Earlier ρ x A) (b : Earlier ρ x B) (bound : (A ∪ B).card ≤ 4) :
      Tree ρ F (s ++ t) (A ∪ B)

theorem Tree.sound {l : List I} {C : Line V} (p : Tree ρ F l C) (v : V → Bool)
    (ok : ∀ i ∈ l, TrueAt v (F i)) : TrueAt v C := by
  induction p with
  | leaf i _ => exact ok i (by simp)
  | step x _ _ _ _ _ left right =>
    obtain ⟨y,h,k⟩ := left (fun i hi => ok i (List.mem_append_left _ hi))
    obtain ⟨z,g,f⟩ := right (fun i hi => ok i (List.mem_append_right _ hi))
    rcases mem_insert.mp h with rfl|h
    · rcases mem_insert.mp g with rfl|g
      · simp [flip,k] at f
      exact ⟨z,mem_union_right _ g,f⟩
    exact ⟨y,mem_union_left _ h,k⟩

theorem use_row {C : Line V} {i : I} (h : F i = C) (b : C.card ≤ 4) :
    Tree ρ F [i] C := h ▸ Tree.leaf i (h.symm ▸ b)

theorem three (a b c : Lit V) : ({a,b,c} : Line V).card ≤ 4 :=
  (card_insert_le ..).trans (by have := card_insert_le b ({c} : Line V); rw [card_singleton] at this; omega)

theorem block {a b c : Lit V} {E : Line V} {i j k l : I}
    (sz : E.card ≤ 2) (ab : ρ a.1 < ρ b.1) (bc : ρ b.1 < ρ c.1)
    (last : Earlier ρ c E)
    (d : F i = {a,b,c}) (u : F j = insert (flip a) E)
    (v : F k = insert (flip b) E) (w : F l = insert (flip c) E) :
    Tree ρ F [i,j,k,l] E := by
  have guard (y) : (insert y E).card ≤ 4 := (card_insert_le ..).trans (by omega)
  have aE : Earlier ρ a E := fun x hx => lt_trans ab (lt_trans bc (last x hx))
  have bE : Earlier ρ b E := fun x hx => lt_trans bc (last x hx)
  have L : Earlier ρ a {b,c} := by
    simpa [Earlier] using And.intro ab (lt_trans ab bc)
  have s : ({b,c} ∪ E : Line V).card ≤ 4 := by
    have bnd := card_union_le ({b,c} : Line V) E
    have h := card_insert_le b ({c} : Line V)
    rw [card_singleton] at h
    omega
  have p : Tree ρ F [i,j] (insert b (insert c E)) := by
    simpa [insert_union] using Tree.step a (use_row d (three ..))
      (use_row u (guard _)) L aE s
  have m : Earlier ρ b (insert c E) := by
    intro x hx
    rcases mem_insert.mp hx with rfl|h
    · exact bc
    exact bE _ h
  have sub : insert c E ∪ E = insert c E := union_eq_left.mpr (subset_insert ..)
  have q : Tree ρ F [i,j,k] (insert c E) := by
    simpa only [sub,List.cons_append,List.nil_append] using
      Tree.step b p (use_row v (guard _)) m bE (by rw [sub]; exact guard _)
  simpa only [union_self,List.cons_append,List.nil_append] using
    Tree.step c q (use_row w (guard _)) last last (by rw [union_self]; omega)

end Knowing.ProofCut
