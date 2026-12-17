import ReasonProblem.Diagrams.ReadingAxioms

/-! Read a list of premises with arbitrary finite bracketing, using the given
reader for each leaf. The output is exactly a finite conjunction from that
source. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.Check
open Sign Henkin

def premises (r : Source) : Source
  | fork tip i => r i
  | fork (fork x y) b => two Formula.and (premises r (fork x y)) (premises r b)
  | _ => none

variable {r : Source} {F : Statement → Prop} {p : Statement}

theorem bothRead {a b : Option Statement} (h : two Formula.and a b = some p) :
    ∃ x y, a = some x ∧ b = some y ∧ p = .and x y := by
  cases a with
  | none => exact (noValue h).elim
  | some x =>
    obtain ⟨y,k,e⟩ := mapped (show b.map (Formula.and x) = some p from h)
    exact ⟨x,y,rfl,k,e⟩

theorem permitted (g : Supplies r F) (i : Sign) (k : premises r i = some p) : Part F p := by
  induction i generalizing p with
  | tip => exact (noValue k).elim
  | fork a b l m =>
    cases a with
    | tip => exact .one ((g p).mp ⟨b,k⟩)
    | fork x y =>
      obtain ⟨p,q,e,f,rfl⟩ := bothRead
        (show two Formula.and (premises r (fork x y)) (premises r b) = some _ from k)
      exact .together (l e) (m f)

theorem premisesExact (g : Supplies r F) : Supplies (premises r) (Part F) := by
  intro p
  refine ⟨fun ⟨i,h⟩ => permitted g i h,?_⟩
  intro h
  induction h with
  | one k =>
    obtain ⟨i,e⟩ := (g _).mpr k
    exact ⟨fork tip i,e⟩
  | together _ _ l m =>
    obtain ⟨a,e⟩ := l
    obtain ⟨b,f⟩ := m
    cases a with
    | tip => exact (noValue e).elim
    | fork x y => exact ⟨fork (fork x y) b,congrArg₂ (two Formula.and) e f⟩

end SetProof.Check

end ReasonProblem.Diagrams.Reflection
