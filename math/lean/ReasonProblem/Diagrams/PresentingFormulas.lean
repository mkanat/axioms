import ReasonProblem.Diagrams.SetPresentation

/-! Every first-order formula on the proposed sets gives a formula on their
names in the term model. This uses existence of a name at each quantified
value, never a naming function. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Henkin
open Sign

open Target

namespace Presentation
variable {U : Universe} {P : Presentation U}

variable {V : Type} {C : Scope} {x : C.X → V → Obj U}

theorem more (h : ∀ i, P.Given C (fun u => x u i)) :
    ∀ i, P.Given C.moreP (fun u => place (x u.1) (P.read u.2) i) := by
  rintro (_|i)
  · exact P.atLetter (.latest _)
  exact (h i).more

theorem universal (P : Presentation U) (p : Formula (Option V)) (ρ : V → Obj U) :
    (∀ i, Holds Equal Mem p (place ρ (P.read i))) ↔
      ∀ z, Holds Equal Mem p (place ρ z) := by
  refine ⟨?_,fun h _ => h _⟩
  intro h z
  obtain ⟨i,e⟩ := P.onto z
  apply (equivalent (ρ := place ρ (P.read i)) p _).mp (h i)
  rintro (_|j)
  · exact e
  exact .refl _

theorem existential (P : Presentation U) (p : Formula (Option V)) (ρ : V → Obj U) :
    (∃ i, Holds Equal Mem p (place ρ (P.read i))) ↔
      ∃ z, Holds Equal Mem p (place ρ z) := by
  refine ⟨fun ⟨_,h⟩ => ⟨_,h⟩,?_⟩
  rintro ⟨z,h⟩
  obtain ⟨i,e⟩ := P.onto z
  refine ⟨i,(equivalent (δ := place ρ z) p ?_).mpr h⟩
  rintro (_|j)
  · exact e
  exact .refl _

theorem definable (em : Space.ClassicalCases) (p : Formula V)
    (h : ∀ i, P.Given C (fun u => x u i)) :
    Definable C (fun u => Holds Equal Mem p (x u)) := by
  induction p generalizing C with
  | equal i j => exact (h i).eq (h j)
  | member i j => exact (h i).mem (h j)
  | bot => exact .bottom _
  | and _ _ l r => exact (l h).and (r h)
  | or _ _ l r => exact (l h).or em (r h)
  | imp _ _ l r => exact (l h).imp (r h)
  | all p ih =>
    have k : Definable C (fun u => ∀ i, Holds Equal Mem p (place (x u) (P.read i))) :=
      Definable.allP (ih (C := C.moreP) (x := fun u => place (x u.1) (P.read u.2)) (more h))
    exact k.change (fun u => P.universal p (x u))
  | ex p ih =>
    have k : Definable C (fun u => ∃ i, Holds Equal Mem p (place (x u) (P.read i))) :=
      Definable.someP em (ih (C := C.moreP) (x := fun u => place (x u.1) (P.read u.2)) (more h))
    exact k.change (fun u => P.existential p (x u))

theorem expressed (em : Space.ClassicalCases) {D : Context U} {p : D.X → Prop}
    (f : C.X → D.X) (k : Target.Says D p)
    (h : ∀ i, P.Given C (fun u => D.env (f u) i)) :
    Definable C (fun u => p (f u)) := by
  obtain ⟨a,t⟩ := k
  exact (definable em a (x := fun u => D.env (f u)) h).change (fun u => t (f u))

end Presentation

end Henkin

end ReasonProblem.Diagrams.Reflection
