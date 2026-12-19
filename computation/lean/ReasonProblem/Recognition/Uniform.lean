import ReasonProblem.Recognition.Exact
import ReasonProblem.FirstSuccess

/-! All the example systems in FirstSuccess can be answered by
one calculation with a numerical parameter. These are drawings
used to test a program in the proof only. -/
namespace ReasonProblem.Recognition
open ReasonSpace.Paper FirstSuccess StabilitySearch Completions FiniteRecord
noncomputable section

theorem twice_ok : Computable (fun n : ℕ => 2^n : ℕ → ℕ) := by
  have d : Computable (fun y : ℕ => y * 2) := times Computable.id (Computable.const 2)
  apply (repeated d (Computable.const 1) Computable.id).of_eq
  intro n
  change (fun y : ℕ => y * 2)^[n] 1 = 2^n
  induction n with
  | zero => rfl
  | succ n ih => rw [Function.iterate_succ_apply',ih,pow_succ]

theorem share_ok : Calc share := by
  apply (Calc.one.div_nat twice_ok (fun _ => by positivity)).change
  intro n
  simp [share]

theorem parameter_ok : Calc (fun n => (param n).val) := by
  apply (Calc.one.sub ((Calc.rat (3/4)).mul share_ok)).change
  simp [param]

theorem asks_ok : ListedQuestion ask := by
  refine ⟨Computed.fixed initial.subject,Computed.fixed initial.first,fun i => ?_⟩
  have a : Calc fun _ : ℕ => A i := Computed.fixed initial.subject i
  have b : Calc fun _ : ℕ => B i := Computed.fixed initial.second i
  exact (b.add ((share_ok.comp Primrec.succ.to_comp).mul (a.sub b))).change
    fun _ => by simp [ask,candidate,ReasonSpace.Paper.mix]

variable {Z : Type} [Primcodable Z] {n : Z → ℕ} {v : Z → W I}

theorem location_ok (c : Computable n) (a : Computed v) :
    Calc (fun z => mark (draw (param (n z))) (v z)) := by
  apply ((a 1).sub ((a 2).mul (parameter_ok.comp c))).change
  intro z
  simp [mark,StabilitySearch.draw,Fin.sum_univ_succ,sub_eq_add_neg]

theorem readings {f : Z → Question I} (c : Computable n) (h : ListedQuestion f) :
    Computable (fun z => reply (answer (exampleAt (n z)).val (f z))) := by
  have p := location_ok c h.1
  have x := (p.sub (location_ok c h.2.1)).absolute
  have y := (p.sub (location_ok c h.2.2)).absolute
  have u : ComputablePred (fun z => (answer (exampleAt (n z)).val (f z)).1) := by
    apply (x.le y).of_eq
    intro z
    simp only [exampleAt,answer,(represents _).weak (f z).ok,Real.dist_eq]
  have t : ComputablePred (fun z => (answer (exampleAt (n z)).val (f z)).2) := by
    apply (y.le x).of_eq
    intro z
    simp only [exampleAt,answer,(represents _).weak (f z).ok.rev,Real.dist_eq]
  classical
  exact u.decide.pair t.decide

end
end ReasonProblem.Recognition
