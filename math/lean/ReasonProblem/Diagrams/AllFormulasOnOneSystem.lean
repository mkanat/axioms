import ReasonProblem.Diagrams.StructuresOnWritings

/-! Use the very same finite reader for equality, membership and every
formula built from them. Even quantified formulas with parameters have
addresses. The formula describing the test can have any type of free letters. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Interval.Possibility
open Sign Space Line Formation CollectionRatioSyntax

open Henkin SetProof SetProof.Completion

variable {s : Sign} {F : Axis s} {A : OnSigns} {V : Type}

def address (p : Formula V) (f : V → Sign) := Approximation.code (Coding.rename p f) id

def decoded (F : Axis s) (a : Row) : OnSigns where
  eq i j := Consult F a (Approximation.code (.equal i j) id)
  mem i j := Consult F a (Approximation.code (.member i j) id)

def Tells (F : Axis s) (a : Row) (A : OnSigns) :=
  ∀ {V : Type} (p : Formula V) (f : V → Sign),
    Consult F a (address p f) ↔ Holds A.eq A.mem p f

theorem reports (F : Axis s) (h : Splits A.bits) : Tells F (answers F A.bits) A :=
  fun p f => (reads F h _).trans ((A.atCode (Coding.rename p f)).trans
    (Coding.renamed A.eq A.mem p f id f (fun _ => rfl)))

theorem Tells.atAtoms {a : Row} (t : Tells F a A) : (decoded F a).Agrees A :=
  ⟨fun i j => t (.equal i j) id,fun i j => t (.member i j) id⟩

theorem Tells.self {a : Row} (t : Tells F a A) : Tells F a (decoded F a) :=
  fun p f => (t p f).trans ((Tells.atAtoms t).atFormula p f).symm

def Realizes (F : Axis s) (a : Row) :=
  Lawful s a ∧ Complete F a ∧ (decoded F a).Model ∧ Tells F a (decoded F a)

theorem realizes (F : Axis s) (h : Splits A.bits) (m : A.Model) :
    Realizes F (answers F A.bits) :=
  ⟨allLaws F h,generates F h,(Tells.atAtoms (reports F h)).model m,Tells.self (reports F h)⟩

theorem sameRequirement (F : Axis s) :
    (∃ A : OnSigns, A.Model) ↔ ∃ a, Realizes F a := by
  constructor
  · rintro ⟨A,h⟩
    exact ⟨_,realizes F h.cases h⟩
  rintro ⟨a,_,_,m,_⟩
  exact ⟨_,m⟩

end Interval.Possibility

end ReasonProblem.Diagrams.Reflection
