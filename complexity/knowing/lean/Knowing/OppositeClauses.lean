import Knowing.ResolutionLines

/-! # Two independent sign choices per support below factor 2k+1 -/

noncomputable section
namespace Knowing.ProofCode
open Finset
open scoped Classical

open PrefixProof (TrueAt)
variable {V : Type} [DecidableEq V] {k n w : ℕ} {b : Bool} {F H : Formula V}

def shortSide (b : Bool) (C : Line V) := ∃ x, (x,b) ∈ C

def longSide (b : Bool) (k : ℕ) (C : Line V) :=
  k ≤ C.card ∧ ∀ l ∈ C, l.2 ≠ b

/-- A small collection of residual clauses can be satisfied by choosing
one witness per positive clause. If a negative clause is present, fewer
than k of the variables will be chosen. Interchanging signs is allowed. -/
theorem few_satisfiable (few : H.card ≤ k)
    (shape : ∀ C ∈ H, shortSide b C ∨ longSide b k C) :
    ¬Unsat H := by
  let P := H.filter (shortSide b)
  have ok (C : ↥P) : ∃ x, (x,b) ∈ C.val := (mem_filter.mp C.property).2
  choose pick good using ok
  let S := P.attach.image pick
  let f := fun x => if x ∈ S then b else !b
  intro bad
  apply bad
  refine ⟨f,?_⟩
  intro C hc
  rcases shape C hc with s|⟨big,neg⟩
  · let j : ↥P := ⟨C,mem_filter.mpr ⟨hc,s⟩⟩
    have z : pick j ∈ S := mem_image_of_mem _ (mem_attach _ _)
    exact ⟨(pick j,b),good j,ite_eq_left z⟩
  · have smaller : P ⊂ H := by
      refine ⟨filter_subset _ _,?_⟩
      intro sub
      obtain ⟨x,hx⟩ := (mem_filter.mp (sub hc)).2
      exact neg _ hx rfl
    have card : S.card < C.card := calc
      _ ≤ P.attach.card := card_image_le
      _ = P.card := card_attach
      _ < H.card := card_lt_card smaller
      _ ≤ C.card := few.trans big
    have notAll : ¬ C ⊆ S.image (fun x => (x,!b)) := by
      intro sub
      exact card.not_ge ((card_le_card sub).trans card_image_le)
    obtain ⟨⟨x,t⟩,hc,no⟩ := not_subset.mp notAll
    have eq : t = !b := by
      have h : t ≠ b := neg _ hc
      cases t <;> cases b <;> simp_all only [ne_eq,not_true_eq_false,Bool.not_false,
        Bool.not_true]
    subst t
    have miss : x ∉ S := fun u => no (mem_image_of_mem _ u)
    exact ⟨(x,!b),hc,ite_eq_right miss⟩

theorem missing_clause (shape : ∀ C ∈ F, shortSide b C ∨ longSide b k C)
    (proof : Proves F ∅ w n) : 2*k+1 ≤ n := by
  obtain ⟨H,sub,few,unsat⟩ := proof.core
  by_contra! h
  exact few_satisfiable (show H.card ≤ k by omega) (fun _ e => shape _ (sub e)) unsat

end Knowing.ProofCode
