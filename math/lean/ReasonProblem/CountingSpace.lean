import ReasonProblem.Counting
import ReasonSpace.Consequences.Constructions.Creation

/-! Realizability of the creation histories in Counting. The space paper
names old individuals by `some` and the new one by `none`. The equivalence
tracks the corresponding names from the history at every stage. -/

namespace ReasonProblem.Counting
open ReasonSpace.Paper

inductive Realized : {A : Type} → History A →
    {I : Type} → [Fintype I] → Laws I → (A ≃ I) → Prop where
  | start (s : Laws Empty) : Realized .start s (Equiv.refl _)
  | add {A B I : Type} [Fintype I] {h : History A} (a : B ≃ Option A)
      {s : Laws I} {t : Laws (Option I)} {e : A ≃ I}
      (past : Realized h s e) (preserves : Extends s t) :
      Realized (.add h a) t (a.trans (Equiv.optionCongr e))

/-- Every creation history is possible with complete lawful answers.
The witness for each step preserves all old answers, including those
concerning Collections. No particular Similarity decision is prescribed. -/
theorem realizable {A : Type} (h : History A) :
    ∃ (I : Type) (_ : Fintype I) (s : Laws I) (e : A ≃ I), Realized h s e := by
  induction h with
  | start =>
    let s : Laws Empty := ofDrawing (fun _ => (0 : ℝ)) (fun x => nomatch x)
    exact ⟨Empty, inferInstance, s, Equiv.refl _, .start s⟩
  | add h a ih =>
    obtain ⟨I, inst, s, e, r⟩ := ih
    obtain ⟨t, preserves, _⟩ := s.continues 1
    exact ⟨Option I, inferInstance, t, _, .add a r preserves⟩

end ReasonProblem.Counting
