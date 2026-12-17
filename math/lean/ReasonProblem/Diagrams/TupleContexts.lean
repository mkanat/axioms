import ReasonProblem.Diagrams.TranslatingSets

/-! Definability of instantiation. Each variable needs an expression in the
current scope. The proof uses the expressions at the finitely many positions of
the given formula. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Henkin
open Sign

open FiniteProof
variable {C D H : Scope} {N V : Type}
  {ρ : C.X → N → Word} {δ : C.X → V → Sign}

structure Extend (C D : Scope) (f : D.X → C.X) : Prop where
  terms : ∀ {x}, Named C x → Named D (fun u => x (f u))
  rows : ∀ {i}, Letter C i → Letter D (fun u => i (f u))

theorem Extend.same (C : Scope) : Extend C C id := ⟨fun h => h,fun h => h⟩
theorem Extend.plusN (C : Scope) : Extend C C.moreN (fun u => u.1) :=
  ⟨fun h => h.moreN,fun h => h.moreN⟩
theorem Extend.plusP (C : Scope) : Extend C C.moreP (fun u => u.1) :=
  ⟨fun h => h.moreP,fun h => h.moreP⟩

theorem Extend.thenUse {f : D.X → C.X} {g : H.X → D.X} (a : Extend C D f) (b : Extend D H g) :
    Extend C H (fun u => f (g u)) :=
  ⟨fun h => b.terms (a.terms h),fun h => b.rows (a.rows h)⟩

theorem namePattern (p : Pattern N) (a : ∀ i, Named C (fun u => ρ u i)) :
    Named C (fun u => replace (ρ u) p) := by
  induction p with
  | var i => exact a i
  | lit s => exact .given (.lit s)
  | pair _ _ l r => exact l.pair r

theorem definableMeans (p : Sentence N V) (ρ : C.X → N → Word) (δ : C.X → V → Sign)
    (a : ∀ i, Named C (fun u => ρ u i)) (b : ∀ i, Letter C (fun u => δ u i)) :
    Definable C (fun u => Means p (ρ u) (δ u)) := by
  induction p generalizing C with
  | eq x y => exact (namePattern x a).eq (namePattern y a)
  | bit i x => exact (b i).read (namePattern x a)
  | absurd => exact .bottom _
  | and _ _ l r => exact (l _ _ a b).and (r _ _ a b)
  | imp _ _ l r => exact (l _ _ a b).imp (r _ _ a b)
  | allN _ ih =>
    apply Definable.allN
    apply ih (C := C.moreN) (fun u => place (ρ u.1) u.2) (fun u => δ u.1) _ (fun i => (b i).moreN)
    rintro (_|i)
    · exact .latest _
    exact (a i).moreN
  | allP _ ih =>
    apply Definable.allP
    apply ih (C := C.moreP) (fun u => ρ u.1) (fun u => place (δ u.1) u.2) (fun i => (a i).moreP)
    rintro (_|i)
    · exact .latest _
    exact (b i).moreP

end Henkin

end ReasonProblem.Diagrams.Reflection
