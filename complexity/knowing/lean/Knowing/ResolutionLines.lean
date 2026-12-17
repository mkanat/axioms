import Knowing.HardPieces

/-! # A line budget for unrestricted reuse in resolution -/

noncomputable section
namespace Knowing.ProofCode
open Finset
open scoped Classical

open PrefixProof (TrueAt)
variable {V : Type} [DecidableEq V]

abbrev Formula (V : Type) := Finset (Line V)

/-- A straight-line resolution proof. A download counts once. A resolution
inference must actually have both indicated literals. A line stays available. -/
inductive Run (F : Formula V) (w : ℕ) : ℕ → Formula V → Prop
  | start : Run F w 0 ∅
  | get {n S A} : Run F w n S → A ∈ F → A.card ≤ w → Run F w (n+1) (insert A S)
  | join {n S A B} (x : V) : Run F w n S → A ∈ S → B ∈ S →
      (x,true) ∈ A → (x,false) ∈ B → (cut x A B).card ≤ w →
      Run F w (n+1) (insert (cut x A B) S)

variable {F G S T : Formula V} {A B : Line V} {x : V} {w v n m : ℕ}

def Proves (F : Formula V) (C : Line V) (w n : ℕ) :=
  ∃ m S, m ≤ n ∧ Run F w m S ∧ C ∈ S

theorem Run.expand (h : Run F w n S) (sub : F ⊆ G) (more : w ≤ v) : Run G v n S := by
  induction h with
  | start => exact .start
  | get _ c q ih => exact ih.get (sub c) (q.trans more)
  | join x _ a b p q s ih => exact ih.join x a b p q (s.trans more)

theorem Run.append (first : Run F w n S) (second : Run F w m T) :
    Run F w (n+m) (T ∪ S) := by
  induction second with
  | start => simpa using first
  | get _ c q ih =>
    rw [← add_assoc,insert_union]
    exact ih.get c q
  | join x _ a b p q s ih =>
    rw [← add_assoc,insert_union]
    exact ih.join x (mem_union_left _ a) (mem_union_left _ b) p q s

theorem cut_valid {f : V → Bool} (a : TrueAt f A) (b : TrueAt f B) :
    TrueAt f (cut x A B) := by
  obtain ⟨l,hl,eq⟩ := a
  obtain ⟨j,hj,e⟩ := b
  by_cases i : l = (x,true)
  · by_cases k : j = (x,false)
    · subst l; subst j
      have both : true = false := eq.symm.trans e
      contradiction
    · exact ⟨j,mem_union_right _ (mem_erase.mpr ⟨k,hj⟩),e⟩
  · exact ⟨l,mem_union_left _ (mem_erase.mpr ⟨i,hl⟩),eq⟩

def Force (H T : Formula V) :=
  ∀ f, (∀ C ∈ H, TrueAt f C) → ∀ C ∈ T, TrueAt f C

/-- Backward accounting from an arbitrary collection of requested lines.
Using an inference replaces one request by at most two earlier requests. -/
theorem Run.sources (p : Run F w n S) (need : T ⊆ S) :
    ∃ H ⊆ F, 2*H.card ≤ n+T.card ∧ Force H T := by
  induction p generalizing T with
  | start =>
    exact ⟨∅,empty_subset _,by simp,fun _ _ _ h => (notMem_empty _ (need h)).elim⟩
  | @get n S A _ h _ ih =>
    by_cases a : A ∈ T
    · have sub : T.erase A ⊆ S := by
        intro x hx
        obtain ⟨ne,mem⟩ := mem_erase.mp hx
        exact (mem_insert.mp (need mem)).resolve_left ne
      obtain ⟨H,s,few,works⟩ := ih sub
      refine ⟨insert A H,insert_subset h s,?_,?_⟩
      · have := card_insert_le A H
        have ct := card_erase_add_one a
        omega
      intro f val C hc
      by_cases e : C = A
      · exact val C (mem_insert.mpr (.inl e))
      exact works f (fun _ u => val _ (mem_insert_of_mem u)) C (mem_erase.mpr ⟨e,hc⟩)
    · have sub : T ⊆ S := fun C hC =>
        (mem_insert.mp (need hC)).resolve_left (fun e => a (e ▸ hC))
      obtain ⟨H,s,few,works⟩ := ih sub
      exact ⟨H,s,by omega,works⟩
  | @join n S A B x _ ha hb _ _ _ ih =>
    let C := cut x A B
    by_cases c : C ∈ T
    · have sub : T.erase C ⊆ S := by
        intro y hy
        obtain ⟨ne,mem⟩ := mem_erase.mp hy
        exact (mem_insert.mp (need mem)).resolve_left ne
      obtain ⟨H,s,few,works⟩ := ih (insert_subset ha (insert_subset hb sub))
      refine ⟨H,s,?_,?_⟩
      · have := card_insert_le A (insert B (T.erase C))
        have other := card_insert_le B (T.erase C)
        have ct := card_erase_add_one c
        omega
      intro f val D hd
      by_cases eq : D = C
      · subst D
        exact cut_valid (works f val A (by simp)) (works f val B (by simp))
      exact works f val D (mem_insert_of_mem (mem_insert_of_mem (mem_erase.mpr ⟨eq,hd⟩)))
    · have sub : T ⊆ S := fun D hD =>
        (mem_insert.mp (need hD)).resolve_left (fun e => c ((show D = C from e) ▸ hD))
      obtain ⟨H,s,few,works⟩ := ih sub
      exact ⟨H,s,by omega,works⟩

theorem Proves.core (p : Proves F ∅ w n) :
    ∃ H ⊆ F, 2*H.card ≤ n+1 ∧ Unsat H := by
  obtain ⟨m,S,le,h,mem⟩ := p
  obtain ⟨H,sub,few,ok⟩ := h.sources (singleton_subset_iff.mpr mem)
  rw [card_singleton] at few
  refine ⟨H,sub,by omega,?_⟩
  rintro ⟨f,v⟩
  simpa [TrueAt] using ok f v ∅ (mem_singleton_self _)

end Knowing.ProofCode
