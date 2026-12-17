import ReasonProblem.Higher.Return
import ReasonProblem.Higher.Values
import ReasonProblem.Higher.Separation

/-! The condition on finite records is at once necessary for an
arbitrary rule and sufficient for a fixed finite search. -/
namespace ReasonProblem.Higher
open Current StabilitySearch Completions Possibility Evidence Continuum Continuum.Order
noncomputable section

variable {W Q : Type} (c : Catalogue Q) (read : W → Q → Prop × Prop)

def Solves (f : W → Number) (t : Replies) {S : Type} (r : Reporting S) (z : Count → S) :=
  ∀ x n, (∃ q, Returns r (stored c read t x) (z n) q) ∧
    ∀ q, Returns r (stored c read t x) (z n) q → near (f x) n q

theorem provides {f : W → Number} {t : Replies} (h : answersNear c read f t) :
    Solves c read f t Trial.rule Trial.begin := by
  intro x n
  obtain ⟨a,b⟩ := Trial.returns_output (h x n).1
  exact ⟨a,fun q k => (h x n).2 _ (b q k)⟩

theorem realized (f : W → Number) :
    Responds read f ↔ ∃ s : World, premise s ∧ coded s ∧
      Solves c read f (decode s) Trial.rule Trial.begin := by
  constructor
  · intro g
    obtain ⟨t,h⟩ := (approximation c read f).mpr g
    refine ⟨_,initial_preference t,⟨_,rfl⟩,?_⟩
    rw [recovered]
    exact provides _ _ h
  rintro ⟨s,_,_,h⟩
  exact unavoidable c read (decode s) Trial.rule Trial.begin
    (fun x n => (h x n).1) fun x n => (h x n).2

theorem any_strategy (f : W → Number) :
    (∃ (s : World) (S : Type) (r : Reporting S) (z : Count → S),
      Solves c read f (decode s) r z) ↔ Responds read f := by
  constructor
  · rintro ⟨s,S,r,z,h⟩
    exact unavoidable c read (decode s) r z (fun x n => (h x n).1) fun x n => (h x n).2
  intro h
  obtain ⟨s,_,_,t⟩ := (realized c read f).mp h
  exact ⟨s,_,_,_,t⟩

theorem continuous_functions {f : Number → Number} (h : ContinuousValue f) :
    ∃ s : World, premise s ∧ coded s ∧
      Solves (catalogue _) inspectAll (f ∘ number) (decode s) Trial.rule Trial.begin :=
  (realized _ _ _).mp (responds h)

theorem function_names : Fits {f // ContinuousValue f} := by
  have exists_ (f : {f // ContinuousValue f}) :
      ∃ t, answersNear (catalogue _) inspectAll (f.val ∘ number) t :=
    (approximation _ _ _).mpr (responds f.property)
  choose name h using exists_
  refine ⟨name,fun f g e => ?_⟩
  have y := h f
  rw [e] at y
  have k := determined _ _ y (h g)
  apply Subtype.ext
  funext x
  simpa only [Function.comp_apply,recovers] using congrFun k (give x)

theorem exact_change {a b : Number} (h : a ≠ 0) :
    Possible (catalogue _) inspectAll (fun i d s =>
      d = true ↔ Above a b (val (Loop.unpack i)) (number s)) ↔
      ∃ r t : ℚ, 0 < r ∧ (r : Number) = a ∧ (t : Number) = b := by
  rw [← exact_affine h,classification]
  constructor
  · intro k q
    rw [classification]
    have prop (d : Bool) := k.1 (ask q).address d
    simp only [Loop.unpacked,read_back] at prop
    exact ⟨fun _ d => prop d,fun i d x => (by
      simpa only [Loop.unpacked,read_back,both,Function.comp_apply] using k.2 (ask q).address d x)⟩
  intro k
  have r (i : Count) := (classification (catalogue _) inspectAll _).mp (k (val (Loop.unpack i)))
  exact ⟨fun i d => (r i).1 i d,fun i d x => (r i).2 i d x⟩

end
end ReasonProblem.Higher
