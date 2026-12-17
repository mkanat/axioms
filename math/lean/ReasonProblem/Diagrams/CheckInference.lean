import ReasonProblem.Diagrams.CheckRewrite

/-! The primitive implications, double-negation rule, modus ponens, universal
rules and equations. The justification for removing a double negation comes
from the evaluation of this particular formula. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Raw
open Sign

theorem reasoning : Closed signs logic verifies := by
  refine ⟨?_,?_,?_,?_,?_,?_,?_⟩
  · exact fun _ _ _ _ h _ => h
  · exact fun _ _ _ _ _ f g h => f h (g h)
  · exact fun _ _ _ _ h k => ⟨h,k⟩
  · exact fun _ _ _ _ h => h.1
  · exact fun _ _ _ _ h => h.2
  · exact fun p ρ δ => (truth p ρ δ).property
  exact fun _ _ f h ρ δ => f ρ δ (h ρ δ)

theorem binding : Closed signs quantifiers verifies := by
  refine ⟨?_,?_,?_,?_,?_,?_⟩
  · exact fun _ h ρ δ x => h (add ρ x) δ
  · exact fun _ h ρ δ U => h ρ (add δ U)
  · intro p t q
    change moves (give t) keep p q → valid (arrow (allN p) q)
    intro h ρ δ g
    exact (h ρ (add ρ (val ρ t)) δ δ rfl rfl).mp (g _)
  · intro p i q
    change moves keep (give i) p q → valid (arrow (allP p) q)
    intro h ρ δ g
    exact (h ρ ρ δ (add δ (δ i)) rfl rfl).mp (g _)
  · intro p s q
    change moves skip keep p s → valid (arrow (allN (arrow s q)) (arrow p (allN q)))
    intro h ρ δ g k x
    exact g x ((h (add ρ x) ρ δ δ ⟨x,rfl⟩ rfl).mp k)
  intro p s q
  change moves keep skip p s → valid (arrow (allP (arrow s q)) (arrow p (allP q)))
  intro h ρ δ g k U
  exact g U ((h ρ ρ (add δ U) δ rfl ⟨U,rfl⟩).mp k)

theorem calculation : Closed signs equations verifies := by
  refine ⟨?_,?_,?_,?_,?_⟩
  · exact fun _ _ _ => rfl
  · intro p t u q r
    change moves (give t) keep p q → moves (give u) keep p r →
      valid (arrow (eqn t u) (arrow q r))
    intro h k ρ δ e g
    have v := (h ρ (add ρ (val ρ t)) δ δ rfl rfl).mpr g
    change val ρ t = val ρ u at e
    rw [e] at v
    exact (k ρ (add ρ (val ρ u)) δ δ rfl rfl).mp v
  · exact fun _ _ _ _ => rfl
  · exact fun _ _ _ _ e => apart _ _ (Eq.symm e)
  exact fun _ _ _ _ _ _ e => parts e

end Raw

end ReasonProblem.Diagrams.Reflection
