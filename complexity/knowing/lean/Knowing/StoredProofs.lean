import Knowing.TrimLines

/-! # Local certificates work after every continuation and restriction -/

noncomputable section
namespace Knowing.ProofCode
open Finset
open scoped Classical

variable {V : Type} [DecidableEq V] {F G H : Formula V} {C : Line V}
    {w v n d : ℕ} {σ : V → Option Bool}

/-- The assigned literals set to false all belong to the target. -/
def Inside (σ : V → Option Bool) (C : Line V) :=
  ∀ x b, σ x = some b → (x,!b) ∈ C

theorem lift_proof (assigned : Inside σ C) (p : Proves (residual σ G) ∅ w n) :
    LocalProof G (w+C.card) n C := by
  have inputs (D) (h : D ∈ residual σ G) (small : D.card ≤ w) :
      LocalProof G (w+C.card) 1 (D ∪ C) := by
    obtain ⟨A,a,miss,rfl⟩ := mem_residual.mp h
    have sub : A ⊆ trim σ A ∪ C := by
      rintro ⟨x,t⟩ mem
      cases eq : σ x with
      | none => exact mem_union_left _ (mem_filter.mpr ⟨mem,eq⟩)
      | some b =>
        have ne : b ≠ t := by
          rintro rfl
          exact miss ⟨_,mem,eq⟩
        have e : t = !b := by cases b <;> cases t <;> simp_all
        exact mem_union_right _ (e.symm ▸ assigned x b eq)
    have wide := (card_le_card sub).trans
      ((card_union_le _ _).trans (Nat.add_le_add_right small C.card))
    exact ⟨A,sub,1,_,le_rfl,Run.start.get a wide,mem_insert_self _ _⟩
  simpa using p.transfer (le_refl 1) (le_refl (w+C.card)) inputs

/-- A certificate for every omitted clause. Each uses only kept clauses. -/
def Stores (G F : Formula V) (v d : ℕ) :=
  G ⊆ F ∧ ∀ C ∈ F, C ∉ G → ∃ σ w, Inside σ C ∧ w+C.card ≤ v ∧ Proves (residual σ G) ∅ w d

theorem residual_mono (h : G ⊆ F) : residual σ G ⊆ residual σ F := by
  intro D hd
  obtain ⟨A,a,miss,e⟩ := mem_residual.mp hd
  exact mem_residual.mpr ⟨A,h a,miss,e⟩

/-- One code serves every partial assignment and every set of extra clauses.
Both bounds concern the same proof. -/
theorem continued (stored : Stores G F v d) (one : 1 ≤ d)
    (pi : Proves (residual σ (F ∪ H)) ∅ w n) :
    Proves (residual σ (G ∪ H)) ∅ (max w v) (d*n) := by
  let J := residual σ (G ∪ H)
  have use (D) (h : D ∈ residual σ (F ∪ H)) (r : D.card ≤ w) :
      LocalProof J (max w v) d (D ∪ ∅) := by
    rw [union_empty]
    obtain ⟨A,a,miss,rfl⟩ := mem_residual.mp h
    by_cases old : A ∈ G ∪ H
    · exact LocalProof.input (mem_residual.mpr ⟨_,old,miss,rfl⟩) (le_max_of_le_left r) one
    have missing : A ∉ G := fun m => old (mem_union_left _ m)
    have orig := (mem_union.mp a).resolve_right (fun m => old (mem_union_right _ m))
    obtain ⟨δ,t,inside,leq,localPi⟩ := stored.2 A orig missing
    exact ((lift_proof inside localPi).restrict miss).grow (residual_mono subset_union_left)
      (le_max_of_le_right leq)
  have q := pi.transfer one (show w+(∅ : Line V).card ≤ max w v by simp) use
  rw [union_empty] at q
  exact q.empty

theorem original (stored : Stores G F v d) (pi : Proves (residual σ (G ∪ H)) C w n) :
    Proves (residual σ (F ∪ H)) C w n := by
  obtain ⟨m,S,few,run,mem⟩ := pi
  exact ⟨m,S,few,run.expand (residual_mono (union_subset_union stored.1 Subset.rfl)) le_rfl,mem⟩

end Knowing.ProofCode
