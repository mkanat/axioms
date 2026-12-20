import ReasonProblem.Translation.Single
import ReasonProblem.Translation.Survey

/-! The two finite numerical tasks on the same literal controller.
For the survey the controller makes each prediction. A separate
Similarity question, permitted exactly at the nonzero outputs,
obtains the actual answer. -/
namespace ReasonProblem.Implementation
open ReasonSpace Paper Current Simulate Script Inscription Prediction

variable {I : Type} [Fintype I] {s : Laws I} {a b c : I} {m : Device}

def Result (m : Device) (s : Laws I) (a b c : I) (i y : Count) :=
  (∃ d, m.Stops s a b c i d) ∧
    ∀ d, m.Stops s a b c i d → ∀ k, Stack.Reads s a b c (d .third) k ↔ k = y

theorem result (h : m.Accurate) (ab : a ≠ b) (ac : a ≠ c) (bc : b ≠ c)
    {i y : Count} (ok : dispatcher.Reports i y) : Result m s a b c i y := by
  obtain ⟨domain,final⟩ := h s a b c ab ac bc i
  refine ⟨domain.mpr ⟨_,ok⟩,fun d k => ?_⟩
  obtain ⟨z,t,e⟩ := final d k
  exact (Certificate.unique_first choices i z y t ok) ▸ e

def Predicts (m : Device) (s : Laws I) (a b c : I) :=
  (∀ p x y, Result m s a b c (task Prediction.predict.code (Prediction.input p x y))
    (resultOf p x y)) ∧
  (∀ n, Result m s a b c (task Prediction.trial.code (.num n)) (Prediction.output n)) ∧
  (∀ n z, m.Returns s a b c (task Prediction.trial.code (.num n)) z ↔ Produced n z)

theorem predicts (h : m.Accurate) (ab : a ≠ b) (ac : a ≠ c) (bc : b ≠ c) :
    Predicts m s a b c := by
  refine ⟨fun p x y => result h ab ac bc ((computed _ _ _).mpr ?_),
    fun n => result h ab ac bc ((Simulate.direct _ _).mpr ((numerical _ _ _).mpr
      (indexed n).symm)),fun n z => ?_⟩
  · exact congrArg Simulate.data (finished p x y).symm
  exact (Device.decides h s ab ac bc _ _ _).trans
    ((iff_of_eq (congrArg (fun k => z = k) (indexed n))).trans (produced n z).symm)

theorem one_predictor : ∃ m : Device, m.Accurate ∧
    (∀ {I : Type} [Fintype I] (s : Laws I) (a b c : I),
      a ≠ b → a ≠ c → b ≠ c → Predicts m s a b c) ∧
    ∀ s : StabilitySearch.World, Predicts m s 0 1 2 ∧
      (Found (Forecast.actual s.answers) ↔ FiniteRule.discrepancy s) := by
  obtain ⟨m,h⟩ := single
  refine ⟨m,h,?_,
    fun s => ⟨predicts h (by decide) (by decide) (by decide),Forecast.describes s.rules⟩⟩
  intro I inst s a b c ab ac bc
  exact predicts h ab ac bc

end ReasonProblem.Implementation
