import ReasonProblem.Translation.Forecast
import ReasonProblem.Prediction.Search
import ReasonProblem.Rewriting.Link
import ReasonProblem.Decision

/-! Supply the observations from the laws of the space paper.
Compare the actual finite run condition to the earlier theorem
about every permissible question on a fixed triple. -/
namespace ReasonProblem.Forecast
open Current Prediction Rewriting ReasonSpace ReasonSpace.Paper
open StabilitySearch (I World)
open LineTests (Form)
open FiniteRule (nonpos coeff)
open CollectionOrderSyntax CollectionRatioSyntax
noncomputable section

theorem spellable (w : Term I) : ∃ v, copied v = w := by
  induction w with
  | point i =>
    fin_cases i
    · exact ⟨Rewriting.A,rfl⟩
    · exact ⟨Rewriting.B,rfl⟩
    exact ⟨Rewriting.C,rfl⟩
  | joint x y a b =>
    obtain ⟨u,rfl⟩ := a
    obtain ⟨v,rfl⟩ := b
    exact ⟨.joint u v,rfl⟩

def actual (r : Answers I) : Prediction.Query := fun p x y =>
  r (copied p) (copied x) (copied y)

theorem permitted (p x y : Word) :
    Rewriting.Permitted p x y ↔ Legal (copied p) ∧ Legal (copied x) ∧ Legal (copied y) ∧
      Paper.Permitted (copied p) (copied x) (copied y) :=
  (allowed_iff _ _ _).symm.trans (Rewriting.question (a := (0:I)) (b := 1) (c := 2)
    (by decide) (by decide) (by decide) p x y)

theorem reply {r : Answers I} (rules : Rules r) : Prediction.Answers (actual r) := by
  intro p x y h
  rcases rules.total ((permitted p x y).mp h).2.2.2 with u|u
  · exact ⟨true,fun _ => u,fun _ => rfl⟩
  by_cases e : actual r p x y
  · exact ⟨true,fun _ => e,fun _ => rfl⟩
  exact ⟨false,iff_of_false Bool.false_ne_true e⟩

theorem describes {r : Answers I} (rules : Rules r) :
    Found (actual r) ↔ FiniteRule.disagrees r := by
  apply (finds (reply rules)).trans
  constructor
  · rintro ⟨p,x,y,h,u⟩
    obtain ⟨a,b,c,d⟩ := (permitted p x y).mp h
    rw [agree] at u
    exact ⟨_,_,_,a,b,c,d,u⟩
  rintro ⟨p,x,y,a,b,c,d,u⟩
  obtain ⟨e,rfl⟩ := spellable p
  obtain ⟨f,rfl⟩ := spellable x
  obtain ⟨g,rfl⟩ := spellable y
  rw [← agree] at u
  exact ⟨e,f,g,(permitted _ _ _).mpr ⟨a,b,c,d⟩,u⟩

/-- The index suffices as a certificate. To check it one does not
run the search up to that index. -/
theorem certificate {r : Answers I} (rules : Rules r) :
    (∃ n, Check (actual r) n true) ↔ FiniteRule.disagrees r := by
  apply Iff.trans _ (describes rules)
  constructor
  · rintro ⟨n,g⟩
    exact (finds (reply rules)).mpr ⟨_,_,_,(hit g).mp rfl⟩
  rintro ⟨n,_,g⟩
  exact ⟨n,g⟩

theorem stops (s : World) : Found (actual s.answers) ↔ s ≠ StabilitySearch.world FiniteRule.target :=
  (describes s.rules).trans (FiniteRule.meaning s)

theorem endless (s : World) :
    (∀ n, Reaches (actual s.answers) n) ↔ s = StabilitySearch.world FiniteRule.target :=
  (continues (reply s.rules)).trans ((not_congr (stops s)).trans not_not)

/-- The search actually stops in some worlds after every prescribed
finite record of the one world in which it continues. -/
theorem both_behaviors :
    (∀ n, Reaches (actual (StabilitySearch.world FiniteRule.target).answers) n) ∧
    ∀ qs, ∃ s, Evidence.Agree Completions.answer qs
      (StabilitySearch.world FiniteRule.target) s ∧ Found (actual s.answers) := by
  refine ⟨(endless _).mpr rfl,fun qs => ?_⟩
  obtain ⟨k,h⟩ := (FiniteRule.keep_all qs).exists
  refine ⟨_,h,(stops _).mpr fun e => ?_⟩
  have lt : (FiniteRule.nearby k).val < FiniteRule.target.val :=
    mul_lt_of_lt_one_right FiniteRule.target.property.1 (FirstSuccess.param k).property.2
  exact lt.ne (congrArg Subtype.val (StabilitySearch.different e))

theorem no_decision {S : Type} (rule : Decision.Strategy S FiniteRule.Q (Prop × Prop)) (start : S)
    (total : ∀ s : World, ∃ b, Decision.Returns Completions.answer rule s start b) :
    ¬∀ s b, Decision.Returns Completions.answer rule s start b → (b = true ↔ Found (actual s.answers)) :=
  fun k => Decision.impossible rule start total (fun s b r => (k s b r).trans (describes s.rules))

end
end ReasonProblem.Forecast
