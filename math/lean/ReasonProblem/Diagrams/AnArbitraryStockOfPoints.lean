import ReasonProblem.Diagrams.MoreStartingObjects

/-! Apply the theorem directly to the space paper's legal expressions.
Allow an arbitrary reading of each point, the Observer as an extra object,
and a choice of rule at each legal bracket. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target.Generation
open Sign Carrier SelfNames

variable {U : Universe} [Fragment U] {K : Carrier U}

open Raw.Build Space

def points (f : Sign → Obj U) : Sign → Obj U
  | .tip => empty
  | .fork i s => combine (single (f (point i))) (points f s)

theorem listedValue (f : Sign → Obj U) {s i : Sign} (h : Listed s i) :
    f (point i) ∈ᵛ points f s := by
  induction h with
  | here => exact combineAt.mpr (.inl (pairLeft _ _))
  | more _ _ k => exact combineAt.mpr (.inr k)

namespace System

variable (P : System U) (s : Sign) (f : Sign → Obj U) (O : Obj U)

def withPoints := P.enlarge (combine (single O) (points f s))

def Applies := ∀ x y, Built s x → Built s y → ¬Space.Same s x y →
  ∃ t, t ∈ᵛ P.labels ∧ ∀ v, P.run t (f x) (f y) v ↔ v ≈ᵛ f (bracket x y)

theorem readsLegal (h : P.Applies s f) {x : Sign} (a : Built s x) :
    (P.withPoints s f O).Forced (f x) := by
  induction a with
  | single k =>
    exact extra P (combineAt.mpr (.inr (listedValue f (listed_iff.mp k))))
  | @group x y l r n i j =>
    obtain ⟨t,b,k⟩ := h x y l r (fun e => n (same_iff.mpr e))
    exact .step b i j ((k _).mpr (.refl _)) (fun _ => (k _).mp)

theorem omitted (h : P.Applies s f) (a : Obj U) :
    ∃ x, ¬x ∈ᵛ a ∧ ¬x ≈ᵛ O ∧ ∀ u, Built s u → ¬x ≈ᵛ f u := by
  obtain ⟨x,b,c,_⟩ := (P.withPoints s f O).beyond a
  have d : (P.withPoints s f O).Forced O :=
    extra P (combineAt.mpr (.inl (pairLeft _ _)))
  exact ⟨x,b,fun e => c (.same d e.symm),
    fun u k e => c (.same (P.readsLegal s f O h k) e.symm)⟩

end System

end Target.Generation

end ReasonProblem.Diagrams.Reflection
