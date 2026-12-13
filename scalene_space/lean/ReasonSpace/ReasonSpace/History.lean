import ReasonSpace.Converse

namespace ReasonSpace.Stage
variable {P E D : Type*} [LinearOrder D] [OrderBot D] [Fintype P]
variable (s : Stage P E D)

/-- Repeated promotion preserves the *entire* old system, and every
intermediate stage is again complete. Each new label names a previously
unoccupied joint effect. -/
theorem continue_any [Nontrivial P] (n : ℕ) :
    ∃ (q : Stage (System.Marks P n) E D) (i : P → System.Marks P n),
      Function.Injective i ∧ q.toSystem = s.toSystem ∧
      ∀ t, q.val (Term.rename i t) = s.val t := by
  have inst (k : ℕ) : Finite (System.Marks P k) ∧ Nontrivial (System.Marks P k) := by
    induction k with
    | zero => exact ⟨inferInstanceAs (Finite P),inferInstanceAs (Nontrivial P)⟩
    | succ k ih =>
      obtain ⟨f,g⟩ := ih
      rw [System.Marks]; exact ⟨inferInstance,inferInstance⟩
  induction n with
  | zero => exact ⟨s,id,Function.injective_id,rfl,fun t => t.eval_rename id _ _⟩
  | succ n ih =>
    rw [System.Marks]
    obtain ⟨fin,nt⟩ := inst n
    let _ := Fintype.ofFinite (System.Marks P n)
    obtain ⟨q,i,hi,sys,old⟩ := ih
    obtain ⟨r,eq,_,hr⟩ := q.continue_stage
    refine ⟨r,some ∘ i,fun _ _ h => hi (Option.some.inj h),eq.trans sys,fun t => ?_⟩
    rw [← old t,← hr]
    unfold val
    rw [Term.eval_rename,Term.eval_rename,Term.eval_rename]
    rfl

/-- Includes empty and singleton stages. The ambient real line witnesses
consistency, while each stage contains only the generated terms. -/
theorem initial (n : ℕ) : ∃ (E : Type), Nonempty (Stage (Fin n) E NNReal) :=
  ⟨_,⟨ofPoints (fun i : Fin n => (i.val:ℝ)) (by
    intro a b h;exact Fin.ext (Nat.cast_injective (R := ℝ) h))⟩⟩

end ReasonSpace.Stage
