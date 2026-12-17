import ReasonProblem.Recognition.Uniform

/-! On the indicated systems even arbitrary additional comparisons
can be simulated effectively, uniformly in the first success. -/
namespace ReasonProblem.Recognition
open ReasonSpace.Paper FirstSuccess StabilitySearch Completions FiniteRecord
noncomputable section

theorem simulate {p : Book I} (w : Written p) {a : ℕ → ℕ} (h : Computable a) :
    ComputablePred (fun z : ℕ × ℕ => Pass p (exampleAt z.1).val (a z.1,z.2)) := by
  let u (z : ℕ × ℕ) : Row := (a z.1,z.2)
  have c : Computable u := (h.comp Computable.fst).pair Computable.snd
  have k : Computable (fun z : Cell => (u z.1,z.2)) := (c.comp Computable.fst).pair Computable.snd
  let f := fun z : Cell => reply (answer (exampleAt z.1.1).val (p.query (u z.1,z.2)))
  have step : Computable f :=
    readings (n := fun z : Cell => z.1.1) (Computable.fst.comp Computable.fst)
      (w.query.pullback k)
  have each : ComputablePred (fun z : Cell =>
      Accept p (exampleAt z.1.1).val (u z.1,z.2)) := pull w.keep (k.pair step)
  exact both (pull w.enabled c) (all_below (w.width.comp c) each)

theorem along {P : ℕ → World → Prop} (g : Recognized premise P)
    {a : ℕ → ℕ} (h : Computable a) :
    REPred (fun i => P (a i) (exampleAt i).val) := by
  obtain ⟨p,k,e⟩ := (recognition (ask 0)).mp g
  have m := occurs (P := fun i j => Pass p (exampleAt i).val (a i,j)) (simulate k h)
  exact m.of_eq fun i => (e _ _ (exampleAt i).property).symm

def countTask (P : ℕ → Prop) (_ : ℕ) (s : World) :=
  ∃ h : premise s, P (index ⟨s,h⟩)

theorem at_input (P : ℕ → Prop) (n : ℕ) (s : Input) :
    countTask P n s.val ↔ P (index s) := ⟨fun ⟨_,h⟩ => h,fun k => ⟨s.property,k⟩⟩

theorem necessary {P : ℕ → Prop} (g : Recognized premise (countTask P)) :
    REPred P := by
  apply (along g (Computable.const 0)).of_eq
  intro n
  rw [at_input,exact_index]

end
end ReasonProblem.Recognition
