import ReasonProblem.Possibility.Cover
import ReasonProblem.Possibility.Records
import ReasonProblem.Possibility.Representation
import ReasonProblem.Transfer

/-! Infinite reasoning. The predicate quantifier can range over the
complete systems, or just the coding family. Its application uses the
finite reader above. No predicate is added as a new participant. -/
namespace ReasonProblem.Possibility
open ReasonSpace.Paper StabilitySearch Completions Current Transfer
noncomputable section

/-- Supply a yes-or-no pattern directly. Only the numbering of positions
changes between the reader on Collections and the decoding theorem. -/
theorem realizes_patterns : Representation.Patterns look premise := by
  intro p
  let q : Replies := fun i => p (standard.symm i)
  exact ⟨system q,initial_preference q,fun n =>
    (retrieve q n).trans (congrArg p (standard.symm_apply_apply n))⟩

theorem representation_iff :
    (∀ P : Count → Prop, ∃ s, premise s ∧ ∀ n, look s n = true ↔ P n) ↔
      (∀ Q : Prop, Q ∨ ¬Q) ∧ Representation.Selects Count := by
  have h := Representation.all_iff (read := look) (allowed := premise) zero
  exact ⟨fun a => (h.mp a).2,fun k => h.mpr ⟨realizes_patterns,k⟩⟩

open Classical

def pattern (P : Count → Prop) : Replies := fun i => decide (P (standard.symm i))

theorem answers (P : Count → Prop) (n : Count) :
    look (system (pattern P)) n = true ↔ P n := by
  simp only [retrieve,pattern,Equiv.symm_apply_apply,decide_eq_true_eq]

theorem realizes_all (P : Count → Prop) :
    ∃ s, premise s ∧ coded s ∧ ∀ n, look s n = true ↔ P n :=
  ⟨_,initial_preference _,⟨_,rfl⟩,answers P⟩

/-- Apply the forward implication to Theorem 1 itself. This instance
inherits the classical dependencies of that theorem. -/
theorem logical_consequences : (∀ Q : Prop, Q ∨ ¬Q) ∧ Representation.Selects Count := by
  apply representation_iff.mp
  intro P
  obtain ⟨s,h,_,e⟩ := realizes_all P
  exact ⟨s,h,e⟩

/-- Any finite record taken from this family still leaves a complete
range of predicates after a fixed finite shift of the reader. -/
theorem continuation (l : List (Entry I)) (p : Replies) (ok : Matches l (system p)) :
    ∃ z : Count, ∀ P : Count → Prop, ∃ s, Matches l s ∧ coded s ∧
      ∀ n, look s (Current.plus z n) = true ↔ P n := by
  obtain ⟨i,h⟩ := many p (questions l)
  refine ⟨standard.symm i,fun P => ?_⟩
  obtain ⟨e,v⟩ := h (pattern P)
  refine ⟨_,(matches_iff e).mp ok,⟨_,rfl⟩,fun n => ?_⟩
  have y := v (standard n)
  rw [recovered] at y
  rw [retrieve,standard_plus,Equiv.apply_symm_apply,y]
  simp [pattern]

theorem least {J : Type} [Fintype J] (small : Fintype.card J < 3) :
    ¬∃ read : Laws J → Count → Bool,
      ∀ P : Count → Prop, ∃ s, ∀ n, read s n = true ↔ P n := by
  rintro ⟨read,h⟩
  obtain ⟨s,u⟩ := h fun _ => True
  obtain ⟨t,v⟩ := h fun _ => False
  have e : s = t := separate fun q => False.elim (small.not_ge q.ok.three)
  subst t
  exact (v zero).mp ((u zero).mpr trivial)

def sets (C : World → Prop) : Model Count {s // C s} :=
  ⟨zero,next,Current.plus,Current.times,fun n s => look s.val n = true⟩

def denotes {C : World → Prop} (s : {s // C s}) : Set ℕ := {i | decode s.val i = true}

theorem all_sets {C : World → Prop} (includes : ∀ p, C (system p)) :
    Function.Surjective (denotes (C := C)) := by
  intro S
  let p : Replies := fun n => decide (n ∈ S)
  refine ⟨⟨system p,includes p⟩,?_⟩
  ext n
  simp only [denotes,Set.mem_ofPred_eq,recovered,p,decide_eq_true_eq]

theorem eval_number (C : World → Prop) (t : Transfer.Term) (x : ℕ → Count) :
    standard (val (sets C) x t) = val ordinary (standard ∘ x) t := by
  induction t with
  | var | nil => rfl
  | succ t e => exact (standard_next _).trans (congrArg Nat.succ e)
  | plus p q h k => exact (standard_plus _ _).trans (congrArg₂ Nat.add h k)
  | times p q h k => exact (standard_times _ _).trans (congrArg₂ Nat.mul h k)

theorem change_range {C : World → Prop} (includes : ∀ p, C (system p))
    (a : Statement) (x : ℕ → Count) (s : ℕ → {t // C t}) :
    holds (sets C) x s a ↔ holds ordinary (standard ∘ x) (denotes ∘ s) a := by
  induction a generalizing x s with
  | eq p q => simp only [holds,← eval_number C,standard.injective.eq_iff]
  | member p i =>
    simp only [holds,← eval_number C]
    change _ ↔ look (s i).val (standard.symm (standard _)) = true
    rw [Equiv.symm_apply_apply]
    rfl
  | neg _ h => exact not_congr (h x s)
  | conj _ _ h k => exact and_congr (h x s) (k x s)
  | allN _ h =>
    simp only [holds,h,bind_map]
    rw [standard.surjective.forall]
  | allS _ h =>
    simp only [holds,h,bind_map]
    rw [(all_sets includes).forall]

theorem all_completions (a : Statement) (x : ℕ → Count) (s : ℕ → {t // premise t}) :
    holds (sets premise) x s a ↔ holds ordinary (standard ∘ x) (denotes ∘ s) a :=
  change_range initial_preference a x s

theorem in_family (a : Statement) (x : ℕ → Count) (s : ℕ → {t // coded t}) :
    holds (sets coded) x s a ↔ holds ordinary (standard ∘ x) (denotes ∘ s) a :=
  change_range (fun p => ⟨p,rfl⟩) a x s

end
end ReasonProblem.Possibility
