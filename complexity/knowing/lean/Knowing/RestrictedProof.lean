import Knowing.PairedRestriction

/-! # Restricting a resolution proof to one of several disjoint components -/

noncomputable section
namespace Knowing.ProofCode
open Finset
open scoped Classical

open PrefixProof (ByTwo TrueAt)
variable {V I : Type} [DecidableEq V]

abbrev Line (V : Type) := PrefixProof.Clause V

def cut (x : V) (A B : Line V) : Line V :=
  A.erase (x,true) ∪ B.erase (x,false)

/-- The pool counts the derived clauses. Reusing a clause is free.
Allow an absent pivot on either side, giving a weakening. -/
inductive Resolution (F pool : Finset (Line V)) : Line V → Prop
  | input {A} : A ∈ F → Resolution F pool A
  | step {A B} (x : V) : Resolution F pool A → Resolution F pool B →
      cut x A B ∈ pool → Resolution F pool (cut x A B)

variable (σ : V → Option Bool) (owner : V → I)

def sat (A : Line V) : Prop := ∃ l ∈ A, σ l.1 = some l.2
def part (i : I) (A : Line V) : Line V :=
  A.filter fun l => σ l.1 = none ∧ owner l.1 = i

variable {σ owner} {i : I} {x : V} {A B C : Line V} {b : Bool}

theorem unsat_parent (res : ¬sat σ C) (sub : A.erase (x,b) ⊆ C)
    (miss : σ x ≠ some b) : ¬sat σ A := by
  rintro ⟨l,mem,eq⟩
  by_cases h : l = (x,b)
  · subst l
    exact miss eq
  · exact res ⟨l,sub (mem_erase.mpr ⟨h,mem⟩),eq⟩

theorem pass (v : V → Bool) (sub : A.erase (x,b) ⊆ C)
    (holds : TrueAt v (part σ owner i A)) :
    TrueAt v (part σ owner i C) ∨ (σ x = none ∧ owner x = i ∧ v x = b) := by
  obtain ⟨l,mem,hit⟩ := holds
  obtain ⟨orig,free,which⟩ := mem_filter.mp mem
  by_cases h : l = (x,b)
  · subst l
    exact .inr ⟨free,which,hit⟩
  · exact .inl ⟨l,mem_filter.mpr ⟨sub (mem_erase.mpr ⟨h,orig⟩),free,which⟩,hit⟩

variable {F pool : Finset (Line V)} {G : I → Finset (Line V)}

abbrev projects (σ : V → Option Bool) (owner : V → I)
    (G : I → Finset (Line V)) (pool : Finset (Line V)) (C : Line V) :=
  ∃ i, ByTwo (G i) (pool.image (part σ owner i)) (part σ owner i C)

theorem carry (mem : C ∈ pool) (sub : A.erase (x,b) ⊆ C)
    (skip : ¬(σ x = none ∧ owner x = i))
    (p : ByTwo (G i) (pool.image (part σ owner i)) (part σ owner i A)) :
    projects σ owner G pool C := by
  refine ⟨i, .step p p (mem_image_of_mem _ mem) ?_⟩
  intro v ok _
  exact (pass v sub ok).resolve_right fun h => skip ⟨h.1,h.2.1⟩

theorem reduce_proof (inputs : ∀ D ∈ F, ¬sat σ D → ∃ i, part σ owner i D ∈ G i)
    (pi : Resolution F pool C) (keep : ¬sat σ C) : projects σ owner G pool C := by
  induction pi with
  | input h =>
    obtain ⟨i,mem⟩ := inputs _ h keep
    exact ⟨i,.input mem⟩
  | @step A B x _ _ mem left right =>
    have ha : A.erase (x,true) ⊆ cut x A B := subset_union_left
    have hb : B.erase (x,false) ⊆ cut x A B := subset_union_right
    by_cases y : σ x = some true
    · obtain ⟨i,g⟩ := right (unsat_parent keep hb (by simp [y]))
      exact carry mem hb (by simp [y]) g
    obtain ⟨i,f⟩ := left (unsat_parent keep ha y)
    by_cases active : σ x = none ∧ owner x = i
    · obtain ⟨j,g⟩ := right (unsat_parent keep hb (by simp [active.1]))
      by_cases same : i = j
      · subst j
        refine ⟨i,.step f g (mem_image_of_mem _ mem) ?_⟩
        intro v a b
        by_contra fail
        have one := ((pass v ha a).resolve_left fail).2.2
        have zero := ((pass v hb b).resolve_left fail).2.2
        simp [one] at zero
      · exact carry mem hb (fun h => same (active.2.symm.trans h.2)) g
    · exact carry mem ha active f

/-- Restriction and component selection increase neither the number of
distinct derived clauses nor their maximum width. -/
theorem one_component (inputs : ∀ D ∈ F, ¬sat σ D → ∃ i, part σ owner i D ∈ G i)
    (pi : Resolution F pool ∅) :
    ∃ i P, ByTwo (G i) P ∅ ∧ P.card ≤ pool.card ∧
      ∀ D ∈ P, ∃ C ∈ pool, D ⊆ C := by
  obtain ⟨i,h⟩ := reduce_proof inputs pi (by simp [sat])
  refine ⟨i,pool.image (part σ owner i),?_,card_image_le,?_⟩
  · simpa [part] using h
  · intro D mem
    obtain ⟨C,hC,rfl⟩ := mem_image.mp mem
    exact ⟨C,hC,filter_subset _ _⟩

end Knowing.ProofCode
