import ReasonProblem.Diagrams.SetCheckerSoundness

/-! A finite certificate on each side gives a finite certificate of a
contradiction, using the conjunction of the two premise lists. The equivalence
with no contradiction certificate does not assert consistency. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.Check
open Sign Henkin

open FiniteProof
variable {F : Statement → Prop} {p q : Statement}

theorem join (h : proofFrom F (.imp p q)) (g : proofFrom F p) : proofFrom F q := by
  obtain ⟨a,k,⟨d⟩⟩ := h
  obtain ⟨b,l,⟨e⟩⟩ := g
  exact ⟨.and a b,.together k l,⟨.applyTo (d.extra b) (.pass (.right .given) e)⟩⟩

theorem entails (h : proofFrom F p) (d : Deduction p q) : proofFrom F q := by
  obtain ⟨a,k,⟨e⟩⟩ := h
  exact ⟨a,k,⟨.pass e d⟩⟩

def Confirms (p : Statement) := ∃ w, check classical (closed p) w = true

theorem contrary (h : Confirms p) (k : Confirms (SetLanguage.deny p)) : Confirms .bot :=
  (verifiesZFC _).mpr (join ((verifiesZFC _).mp k) ((verifiesZFC _).mp h))

theorem anything (h : Confirms .bot) (p : Statement) : Confirms p :=
  (verifiesZFC _).mpr (entails ((verifiesZFC _).mp h) (.absurd .given))

theorem noConflict : Consistent ↔ ∀ p, Confirms p → ¬Confirms (SetLanguage.deny p) := by
  constructor
  · intro s p g k
    obtain ⟨w,h⟩ := contrary g k
    exact Bool.false_ne_true ((s w).symm.trans h)
  intro g w
  cases e : check classical (closed .bot) w with
  | false => rfl
  | true =>
    have k : Confirms .bot := ⟨w,e⟩
    exact (g .bot k (anything k _)).elim

theorem finiteCheck : Consistent ↔ ¬proofFrom assumptions .bot := by
  apply Iff.trans _ (not_congr (verifiesZFC .bot))
  refine ⟨fun k ⟨w,e⟩ => Bool.false_ne_true ((k w).symm.trans e),?_⟩
  intro k w
  cases h : check classical (closed .bot) w with
  | true => exact (k ⟨w,h⟩).elim
  | false => rfl

end SetProof.Check

end ReasonProblem.Diagrams.Reflection
