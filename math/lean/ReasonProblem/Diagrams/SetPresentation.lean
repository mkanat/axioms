import ReasonProblem.Diagrams.InternalOmission

/-! A presentation by predicate letters. It is sufficient to specify a name for
every value up to interpreted equality and give a formula for incidence.
Constants and quantified arguments are treated separately. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Henkin
open Sign

open Target

structure Presentation (U : Universe) where
  read : Sign → Obj U
  onto : ∀ x, ∃ i, read i ≈ᵛ x
  respects : ∀ {i j}, Agree i j → read i ≈ᵛ read j
  incident : Express2 (fun i j => read i ∈ᵛ read j)

namespace Presentation
variable {U : Universe} {P : Presentation U} {C : Scope}
  {x y : C.X → Obj U} {i j : C.X → Sign}

def Given (P : Presentation U) (C : Scope) (x : C.X → Obj U) :=
  ∃ i, Letter C i ∧ ∀ a, P.read (i a) ≈ᵛ x a

theorem atLetter (P : Presentation U) (h : Letter C i) :
    P.Given C (fun u => P.read (i u)) := ⟨i,h,fun _ => .refl _⟩

theorem given (P : Presentation U) (x : Obj U) : P.Given C (fun _ => x) :=
  let ⟨i,h⟩ := P.onto x
  ⟨_,.given i,fun _ => h⟩

theorem Given.more (h : P.Given C x) : P.Given C.moreP (fun u => x u.1) :=
  let ⟨_,k,e⟩ := h
  ⟨_,k.moreP,fun u => e u.1⟩

theorem Given.mem (a : P.Given C x) (b : P.Given C y) :
    Definable C (fun u => x u ∈ᵛ y u) :=
  let ⟨_,l,m⟩ := a
  let ⟨_,r,n⟩ := b
  (P.incident l r).change (fun u => memEq (m u) (n u))

theorem Given.eq (a : P.Given C x) (b : P.Given C y) :
    Definable C (fun u => x u ≈ᵛ y u) := by
  have f : Definable C (fun u => ∀ k, P.read k ∈ᵛ x u ↔ P.read k ∈ᵛ y u) := by
    apply Definable.allP
    have k := P.atLetter (Letter.latest C)
    exact (k.mem a.more).iff (k.mem b.more)
  apply f.change
  intro u
  refine ⟨?_,fun e k => memEq (.refl _) e⟩
  intro h
  apply ext
  intro z
  obtain ⟨k,p⟩ := P.onto z
  exact (memEq p (.refl _)).symm.trans ((h k).trans (memEq p (.refl _)))

theorem equal (P : Presentation U) : Express2 (fun i j => P.read i ≈ᵛ P.read j) :=
  fun a b => (P.atLetter a).eq (P.atLetter b)

end Presentation

end Henkin

end ReasonProblem.Diagrams.Reflection
