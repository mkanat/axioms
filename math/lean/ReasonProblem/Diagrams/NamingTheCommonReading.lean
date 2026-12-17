import ReasonProblem.Diagrams.ProofCasesOnly

/-! Finite sign names in the outer argument need not be usable names inside the
model of the tested space calculus. Even with a total naming convention
supplied, membership cannot be tested there if the checker is consistent. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.Naming
open Henkin Check Completion

variable (B : Candidate) (f : Sign → B.D)

def Covers := ∀ x, ∃ i, B.eq (f i) x
def Respects := ∀ {i j}, Agree i j → B.eq (f i) (f j)

def presentation (e : Deduction.Equality B) (onto : Covers B f) (r : Respects B f)
    (h : Express2 (fun i j => B.mem (f i) (f j))) : B.Names where
  describes i x := B.eq (f i) x
  onto := onto
  respects := fun t g => e.trans (e.symm (r t)) g
  only := fun t g => e.trans (e.symm t) g
  valid := fun k => (k.agrees k).change (fun _ =>
    ⟨fun _ => ⟨_,e.refl _⟩,fun _ => Agree.self _⟩)
  incidence := fun k l => (h k l).change (fun _ => by
    constructor
    · exact fun t => ⟨_,_,e.refl _,e.refl _,t⟩
    rintro ⟨x,y,t,g,m⟩
    exact (e.subst _ _ t _).1.mpr ((e.subst _ _ g _).2.mpr m))

theorem inaccessible (em : Space.ClassicalCases) (k : Consistent) :
    ¬Nonempty singleModel.Names := by
  rintro ⟨a⟩
  exact Candidate.Names.excluded em _ a Completion.equality.subst
    (fun p g => (common em).mp k p (.tested g))

theorem noTest (em : Space.ClassicalCases) (k : Consistent)
    (f : Sign → singleModel.D) (onto : Covers singleModel f) (r : Respects singleModel f) :
    ¬Express2 (fun i j => singleModel.mem (f i) (f j)) :=
  fun h => inaccessible em k ⟨presentation singleModel f Completion.equality onto r h⟩

end SetProof.Naming

end ReasonProblem.Diagrams.Reflection
