import ReasonProblem.Diagrams.CheckInference

/-! Induction is descent through the two subwritings. For comprehension the
required row records what the formula says at each input, with all its
parameters unchanged. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Raw
open Sign

theorem generated (i : Sign) : valid (inductiveTest i) := by
  intro ρ δ base join x
  change (δ i).val x
  induction x with
  | tip => exact base
  | fork a b l r => exact join a b l r

theorem comprehensionRule (p q : Sign) (h : moves keep skip p q) :
    valid (comprehension q) := by
  intro ρ δ deny
  let U : Row := ⟨fun x => holds p (add ρ x) δ,fun x => (truth p (add ρ x) δ).property⟩
  apply deny U
  intro x
  have g := h (add ρ x) (add ρ x) (add δ U) δ rfl ⟨U,rfl⟩
  exact ⟨g.mp,g.mpr⟩

theorem laws : Closed signs principles verifies := by
  refine ⟨generated,comprehensionRule,?_⟩
  intro x p
  change valid (arrow (eqn (letter tip) (quote x)) p) → ∀ ρ δ, holds p (add ρ x) δ
  exact fun h ρ δ => h (add ρ x) δ rfl

theorem closed : Closed signs calculus verifies :=
  ⟨rewriting,reasoning,binding,calculation,laws⟩

theorem correct {t : Sign} (d : Written calculus (proved t)) : valid t :=
  (actual _).mp d verifies trivial closed

theorem consistent : ¬Written calculus (proved tip) := by
  intro h
  exact correct h (fun _ => tip) (fun _ => noneAt)

end Raw

end ReasonProblem.Diagrams.Reflection
