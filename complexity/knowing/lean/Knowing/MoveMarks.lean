import Knowing.SimulateState

/-! # Many undetectable changes and few ways to undo them -/

noncomputable section
namespace Knowing.SparseQueries
open Finset
open scoped Classical

namespace Lower

variable {R C : Type} [Fintype R] [DecidableEq R] [Fintype C] [DecidableEq C]
    {m k : ℕ}

/-- Here every row has one mark. None names the distinguished
column and some c any of the remaining columns. -/
def hits (y : R → Option C) := univ.filter fun i => y i = none
def old (x : R → C) := some ∘ x
def moved (x : R → C) (S : Finset R) (i : R) := if i ∈ S then none else some (x i)

omit [DecidableEq R] [DecidableEq C] [Fintype C] in
theorem hits_old (x : R → C) : hits (old x) = ∅ := by
  simp [hits,old]

omit [DecidableEq C] [Fintype C] in
theorem hits_moved (x : R → C) (S : Finset R) : hits (moved x S) = S := by
  ext i
  by_cases h : i ∈ S <;> simp [hits,moved,h]

omit [DecidableEq C] [Fintype C] in
theorem moved_recover (x : R → C) (S : Finset R) :
    moved x (hits (moved x S)) = moved x S := by rw [hits_moved]

omit [Fintype C] in
/-- One untouched row from each of k groups of m rows. -/
theorem many (x : R → C) (U : Finset R) (space : k*m ≤ U.card)
    (A : Finset (R → Option C))
    (covers : ∀ S ⊆ U, S.card = k → moved x S ∈ A) :
    m^k ≤ A.card := by
  obtain ⟨f⟩ := Function.Embedding.nonempty_of_card_le
    (show Fintype.card (Fin k × Fin m) ≤ Fintype.card ↥U by simpa using space)
  let row (a : Fin k → Fin m) (i : Fin k) := (f (i,a i)).val
  let group (a : Fin k → Fin m) := univ.image (row a)
  have eq {a b : Fin k → Fin m} {i j : Fin k} (h : row a i = row b j) :
      (i,a i) = (j,b j) := f.injective (Subtype.ext h)
  have inj : Function.Injective group := by
    intro a b same
    funext i
    have mem : row a i ∈ group b := same ▸ mem_image_of_mem _ (mem_univ i)
    obtain ⟨j,_,h⟩ := mem_image.mp mem
    obtain ⟨e,e'⟩ := Prod.mk.inj (eq h)
    subst j
    exact e'.symm
  have sub : univ.image (fun a => moved x (group a)) ⊆ A := by
    intro y hy
    obtain ⟨a,_,rfl⟩ := mem_image.mp hy
    refine covers _ (image_subset_iff.mpr fun i _ => (f (i,a i)).property) ?_
    have j : Function.Injective (row a) := fun _ _ h => (Prod.mk.inj (eq h)).1
    simp [group,card_image_of_injective _ j]
  have uniq : Function.Injective (fun a => moved x (group a)) := by
    intro a b h
    apply inj
    simpa only [hits_moved] using congrArg hits h
  have result := card_le_card sub
  rw [card_image_of_injective _ uniq,card_univ,Fintype.card_fun] at result
  simpa using result

/-- Once the new table is known, all the freedom lies on its hit set. -/
theorem ways (y : R → Option C) (A : Finset (R → C))
    (answers : ∀ x ∈ A, moved x (hits y) = y) :
    A.card ≤ Fintype.card C ^ (hits y).card := by
  let code (x : R → C) (i : ↥(hits y)) := x i
  have inj : Set.InjOn code (A : Set (R → C)) := by
    intro x hx z hz eq
    funext i
    by_cases h : i ∈ hits y
    · exact congrFun eq ⟨i,h⟩
    have e := congrFun ((answers x hx).trans (answers z hz).symm) i
    simpa [moved,h] using e
  rw [← card_image_of_injOn inj]
  simpa using card_le_univ (A.image code)

end Lower

end Knowing.SparseQueries
