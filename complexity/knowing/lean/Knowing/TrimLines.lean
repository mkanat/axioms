import Knowing.SimulateLines

/-! # Restrict a local proof without increasing its length -/

noncomputable section
namespace Knowing.ProofCode
open Finset
open scoped Classical

variable {V : Type} [DecidableEq V] {F G S T : Formula V} {A B C : Line V}
    {w n d m : ℕ} {σ : V → Option Bool}

omit [DecidableEq V] in
theorem trim_sub (σ : V → Option Bool) {A B : Line V} (h : A ⊆ B) :
    trim σ A ⊆ trim σ B :=
  filter_subset_filter _ h

omit [DecidableEq V] in
theorem trim_width (σ : V → Option Bool) (r : C.card ≤ w) : (trim σ C).card ≤ w :=
  (card_le_card (filter_subset _ C)).trans r

theorem trim_cut {x : V} :
    cut x (trim σ A) (trim σ B) ⊆ trim σ (cut x A B) := by
  intro l hl
  simp only [cut,trim,mem_filter,mem_union,mem_erase] at hl ⊢
  tauto

theorem skip_fixed {x : V} {b : Bool} (fixed : σ x ≠ none) (sub : A.erase (x,b) ⊆ C)
    (a : Has T (trim σ A)) : Has T (trim σ C) := by
  obtain ⟨D,mem,le⟩ := a
  refine ⟨D,mem,?_⟩
  intro l h
  obtain ⟨la,none⟩ := mem_filter.mp (le h)
  have ne : l ≠ (x,b) := by
    intro e
    subst l
    exact fixed none
  exact mem_filter.mpr ⟨sub (mem_erase.mpr ⟨ne,la⟩),none⟩

theorem Run.trimmed (p : Run F w n S) (σ : V → Option Bool) :
    ∃ m T, m ≤ n ∧ Run (residual σ F) w m T ∧ ∀ C ∈ S, ¬sat σ C → Has T (trim σ C) := by
  induction p with
  | start => exact ⟨0,∅,le_rfl,.start,by simp⟩
  | @get n S A _ h r ih =>
    obtain ⟨m,T,few,p,covers⟩ := ih
    by_cases yes : sat σ A
    · refine ⟨m,T,by omega,p,?_⟩
      intro C mem live
      rcases mem_insert.mp mem with rfl|old
      · exact (live yes).elim
      exact covers _ old live
    have u : trim σ A ∈ residual σ F := mem_residual.mpr ⟨A,h,yes,rfl⟩
    refine ⟨m+1,_,by omega,p.get u (trim_width σ r),?_⟩
    intro C mem live
    rcases mem_insert.mp mem with rfl|old
    · exact ⟨_,mem_insert_self _ _,Subset.rfl⟩
    exact (covers _ old live).grow (subset_insert _ _)
  | @join n S A B x _ ha hb _ _ r ih =>
    obtain ⟨m,T,few,p,covers⟩ := ih
    by_cases yes : sat σ (cut x A B)
    · refine ⟨m,T,by omega,p,?_⟩
      intro C mem live
      rcases mem_insert.mp mem with rfl|old
      · exact (live yes).elim
      exact covers _ old live
    have left : A.erase (x,true) ⊆ cut x A B := subset_union_left
    have right : B.erase (x,false) ⊆ cut x A B := subset_union_right
    have next : ∃ i U, i ≤ m+1 ∧ Run (residual σ F) w i U ∧ T ⊆ U ∧
        Has U (trim σ (cut x A B)) := by
      cases e : σ x with
      | none =>
        exact combine p (covers _ ha (unsat_parent yes left (by simp [e])))
          (covers _ hb (unsat_parent yes right (by simp [e]))) trim_cut (trim_width σ r)
      | some b =>
        refine ⟨m,T,by omega,p,Subset.rfl,?_⟩
        cases b
        · exact skip_fixed (by simp [e]) left (covers _ ha (unsat_parent yes left (by simp [e])))
        · exact skip_fixed (by simp [e]) right (covers _ hb (unsat_parent yes right (by simp [e])))
    obtain ⟨i,U,small,q,keep,a⟩ := next
    refine ⟨i,U,by omega,q,?_⟩
    intro D hd live
    rcases mem_insert.mp hd with rfl|orig
    · exact a
    exact (covers _ orig live).grow keep

theorem LocalProof.restrict (p : LocalProof G w d C) (live : ¬sat σ C) :
    LocalProof (residual σ G) w d (trim σ C) := by
  obtain ⟨D,sub,n,S,few,pi,mem⟩ := p
  obtain ⟨m,T,small,q,done⟩ := pi.trimmed σ
  have miss : ¬sat σ D := by
    rintro ⟨l,hl,eq⟩
    exact live ⟨l,sub hl,eq⟩
  obtain ⟨E,hE,e⟩ := done D mem miss
  exact ⟨_,e.trans (trim_sub σ sub),m,T,small.trans few,q,hE⟩

end Knowing.ProofCode
