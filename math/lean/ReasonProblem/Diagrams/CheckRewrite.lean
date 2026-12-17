import ReasonProblem.Diagrams.CheckLetters

/-! Verify the translation rules at atoms, connectives and binders, including
extension of either assignment through a binder of the other kind. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Raw
open Sign

theorem atomRules : Closed signs writeAtom verifies := by
  refine ⟨?_,?_,?_⟩
  · intro s z
    change moves s z tip tip
    exact fun _ _ _ _ _ _ => Iff.rfl
  · intro s z a b x y
    change maps s a x → maps s b y → moves s z (eqn a b) (eqn x y)
    intro f g ρ σ δ ε u _
    change val σ a = val σ b ↔ val ρ x = val ρ y
    rw [f _ _ u,g _ _ u]
  intro s z i j a b
  change lookupP z i j → maps s a b → moves s z (bit i a) (bit j b)
  intro f g ρ σ δ ε u v
  change (ε i).val (val σ a) ↔ (δ j).val (val ρ b)
  rw [f _ _ v,g _ _ u]

theorem formulaRules : Closed signs writeFormula verifies := by
  refine ⟨?_,?_,?_,?_⟩
  · intro s z a b p q
    change moves s z a p → moves s z b q → moves s z (both a b) (both p q)
    exact fun h k ρ σ δ ε u v => and_congr (h ρ σ δ ε u v) (k ρ σ δ ε u v)
  · intro s z a b p q
    change moves s z a p → moves s z b q → moves s z (arrow a b) (arrow p q)
    exact fun h k ρ σ δ ε u v => imp_congr (h ρ σ δ ε u v) (k ρ σ δ ε u v)
  · intro s z p q
    change moves (lift s) z p q → moves s z (allN p) (allN q)
    intro h ρ σ δ ε u v
    exact forall_congr' fun x => h (add ρ x) (add σ x) δ ε ⟨ρ,σ,x,rfl,rfl,u⟩ v
  intro s z p q
  change moves s (lift z) p q → moves s z (allP p) (allP q)
  intro h ρ σ δ ε u v
  exact forall_congr' fun U => h ρ σ (add δ U) (add ε U) u ⟨δ,ε,U,rfl,rfl,v⟩

theorem rewriting : Closed signs rewriteBook verifies :=
  ⟨signRules,predicateRules,termRules,atomRules,formulaRules⟩

end Raw

end ReasonProblem.Diagrams.Reflection
