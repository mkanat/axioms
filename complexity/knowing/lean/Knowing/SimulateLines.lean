import Knowing.QueryClause

/-! # Replacing inputs by local derivations of subclauses -/

noncomputable section
namespace Knowing.ProofCode
open Finset
open scoped Classical

variable {V : Type} [DecidableEq V] {F G S T : Formula V} {A B C Z : Line V}
    {w v n d m : ℕ}

def Has (T : Formula V) (C : Line V) := ∃ D ∈ T, D ⊆ C

omit [DecidableEq V] in
theorem Has.grow (h : Has T C) (more : T ⊆ S) : Has S C := by
  obtain ⟨D,g,u⟩ := h
  exact ⟨_,more g,u⟩

def LocalProof (G : Formula V) (v d : ℕ) (C : Line V) :=
  ∃ D ⊆ C, Proves G D v d

theorem LocalProof.input (h : C ∈ F) (width : C.card ≤ w) (one : 1 ≤ n) :
    LocalProof F w n C :=
  ⟨C,Subset.rfl,1,_,one,Run.start.get h width,mem_insert_self _ _⟩

theorem LocalProof.grow (h : LocalProof F w n C) (more : F ⊆ G) (size : w ≤ v) :
    LocalProof G v n C := by
  obtain ⟨D,sub,m,S,few,r,mem⟩ := h
  exact ⟨D,sub,m,S,few,r.expand more size,mem⟩

theorem LocalProof.empty (h : LocalProof G v d ∅) : Proves G ∅ v d := by
  obtain ⟨D,sub,pi⟩ := h
  rwa [subset_empty.mp sub] at pi

theorem install (p : Run G v m T) (q : LocalProof G v d C) :
    ∃ i U, i ≤ m+d ∧ Run G v i U ∧ T ⊆ U ∧ Has U C := by
  obtain ⟨D,sub,n,S,few,h,mem⟩ := q
  exact ⟨m+n,S ∪ T,by omega,p.append h,subset_union_right,_,mem_union_left _ mem,sub⟩

/-- Missing pivots are skipped. The simulator never inserts weakenings. -/
theorem combine {x : V} (p : Run G v m T) (a : Has T A) (b : Has T B)
    (sub : cut x A B ⊆ C) (width : C.card ≤ v) :
    ∃ i U, i ≤ m+1 ∧ Run G v i U ∧ T ⊆ U ∧ Has U C := by
  obtain ⟨D,hD,da⟩ := a
  obtain ⟨E,hE,eb⟩ := b
  by_cases s : (x,true) ∈ D
  · by_cases t : (x,false) ∈ E
    · have le : cut x D E ⊆ C :=
        Subset.trans (union_subset_union (erase_subset_erase _ da) (erase_subset_erase _ eb)) sub
      exact ⟨_,_,le_rfl,p.join x hD hE s t ((card_le_card le).trans width),subset_insert _ _,
        _,mem_insert_self _ _,le⟩
    refine ⟨m,T,by omega,p,Subset.rfl,E,hE,?_⟩
    intro l hl
    exact sub (mem_union_right _ (mem_erase.mpr ⟨fun e => t (e ▸ hl),eb hl⟩))
  refine ⟨m,T,by omega,p,Subset.rfl,D,hD,?_⟩
  intro l hl
  exact sub (mem_union_left _ (mem_erase.mpr ⟨fun e => s (e ▸ hl),da hl⟩))

/-- Carry the same side clause Z on every simulated line. -/
theorem Run.lift (p : Run F w n S) (one : 1 ≤ d) (size : w+Z.card ≤ v)
    (localStep : ∀ C ∈ F, C.card ≤ w → LocalProof G v d (C ∪ Z)) :
    ∃ m T, m ≤ d*n ∧ Run G v m T ∧ ∀ C ∈ S, Has T (C ∪ Z) := by
  induction p with
  | start => exact ⟨0,∅,by simp,.start,by simp⟩
  | @get n S A _ h r ih =>
    obtain ⟨m,T,few,p,covers⟩ := ih
    obtain ⟨i,U,small,q,keep,a⟩ := install p (localStep A h r)
    refine ⟨i,U,by rw [Nat.mul_succ]; omega,q,?_⟩
    intro D hd
    rcases mem_insert.mp hd with rfl|orig
    · exact a
    exact (covers _ orig).grow keep
  | @join n S A B x _ ha hb _ _ r ih =>
    obtain ⟨m,T,few,p,covers⟩ := ih
    have sub : cut x (A ∪ Z) (B ∪ Z) ⊆ cut x A B ∪ Z := by
      intro l hl
      simp only [cut,mem_union,mem_erase] at hl ⊢
      tauto
    have width := (card_union_le (cut x A B) Z).trans
      ((Nat.add_le_add_right r Z.card).trans size)
    obtain ⟨i,U,small,q,keep,a⟩ := combine p (covers _ ha) (covers _ hb) sub width
    refine ⟨i,U,by rw [Nat.mul_succ]; omega,q,?_⟩
    intro D hd
    rcases mem_insert.mp hd with rfl|orig
    · exact a
    exact (covers _ orig).grow keep

theorem Proves.transfer (p : Proves F C w n) (one : 1 ≤ d) (size : w+Z.card ≤ v)
    (localStep : ∀ D ∈ F, D.card ≤ w → LocalProof G v d (D ∪ Z)) :
    LocalProof G v (d*n) (C ∪ Z) := by
  obtain ⟨m,S,few,h,mem⟩ := p
  obtain ⟨i,U,small,q,done⟩ := h.lift one size localStep
  obtain ⟨E,e,sub⟩ := done C mem
  exact ⟨E,sub,i,U,small.trans (Nat.mul_le_mul_left _ few),q,e⟩

end Knowing.ProofCode
