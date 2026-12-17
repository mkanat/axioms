import ReasonProblem.Higher.Characterization

/-! The search for a difference illustrates both directions using
actual legal systems and the single universal rule. -/
namespace ReasonProblem.Higher
open Current StabilitySearch Completions Possibility Evidence

theorem all_observable {Q W : Type} [Countable Q] (read : W → Q → Prop × Prop) :
    Fits {P // Observable read P} := by
  let code (P : {P // Observable read P}) := guide (catalogue _) read (fun _ => P.val)
  have e (P : {P // Observable read P}) (x) :
      Accepts (stored (catalogue _) read (code P) x) zero ↔ P.val x :=
    (recognizes _ _ _ _ _).trans ⟨here,P.property x⟩
  refine ⟨code,fun P T h => ?_⟩
  apply Subtype.ext
  funext x
  apply propext
  rw [← e P,← e T,h]

theorem unequal (p : Replies) :
    (∃ s : World, premise s ∧ coded s ∧ Performs (catalogue _) answer
      (yesOnly (fun t => t ≠ system p)) (decode s) program start) ∧
      ¬Possible (catalogue _) answer (both (fun t => t ≠ system p)) := by
  constructor
  · exact fixed _ _ _ ((recognition _ _ _).mpr (different_open _))
  intro h
  obtain ⟨l,r⟩ := ((decision _ _ _).mp h).2 (system p) (fun e => e rfl)
  obtain ⟨q,k,n⟩ := never_alone p l
  exact r (system q) k n.symm

end ReasonProblem.Higher
