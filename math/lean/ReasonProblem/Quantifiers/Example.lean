import ReasonProblem.Quantifiers.Marked

/-! The concrete problem on three individuals is complete for the
first level under transformations with finite dependence. -/
namespace ReasonProblem.Quantifiers
open Possibility StabilitySearch Completions
noncomputable section

theorem reading : Continuous (fun p => Higher.all (system p)) := by
  intro p n
  obtain ⟨l,k⟩ := Higher.forward (Higher.catalogue (Question I)) answer n
  obtain ⟨m,u⟩ := finite_record l
  exact ⟨m,fun q e => k _ _ (u p q e)⟩

theorem transformation {X S : Type} {d : S → Replies} (a : Valid d)
    (c : X → Replies) (P : X → Prop) :
    At d 1 c P ↔ ∃ f : X → World, Reads c (fun x => Higher.all (f x)) ∧
      ∀ x, P x ↔ Works decode (f x) := by
  rw [across a]
  constructor
  · rintro ⟨Q,h,k⟩
    obtain ⟨g,b,t⟩ := (reduces Q).mp h
    refine ⟨fun x => system (g (c x)),?_,fun x => ?_⟩
    · intro x n
      obtain ⟨j,e⟩ := (reading.comp b) (c x) n
      exact ⟨j,fun y u => e _ u⟩
    rw [works realizes,recovered,k,t]
  rintro ⟨f,b,k⟩
  obtain ⟨g,m,t⟩ := b.extend
  obtain ⟨Q,h,e⟩ := (across full _ _ _).mp concrete.1
  exact ⟨_,h.pull m,fun x => by rw [t,k,e]⟩

def Demand : ℕ → Replies → Prop
  | 0,y => ∃ i, y i = true
  | i+1,y => y i = false

theorem open_demand (i : ℕ) : Open (Demand i) := by
  cases i with
  | zero => exact Open.any fun i => Open.bit i true
  | succ i => exact Open.bit i false

theorem finite_only {S : Type} {r : S → Replies} (surj : Function.Surjective r) :
    ∃ s : S, (∀ n, ∃ t : S, ∀ i < n, Meets (r s) i (r t)) ∧ ¬Works r s := by
  obtain ⟨u,k⟩ := listable open_demand
  obtain ⟨s,rfl⟩ := surj u
  refine ⟨s,fun n => ?_,?_⟩
  · obtain ⟨t,e⟩ := surj (tag n)
    refine ⟨t,fun i h => (k _ _).mpr ?_⟩
    rw [e]
    cases i with
    | zero => exact ⟨n,by simp [tag]⟩
    | succ i => simp [Demand,tag,show i ≠ n by omega]
  rintro ⟨t,h⟩
  obtain ⟨i,e⟩ := (k _ _).mp (h 0)
  have g : r t i = false := (k _ _).mp (h (i+1))
  exact Bool.false_ne_true (g.symm.trans e)

end
end ReasonProblem.Quantifiers
