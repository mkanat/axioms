import ReasonProblem.Diagrams.PresentingFormulas

/-! The signs of a proposed set interpretation have an alphabet in the term
model. Its names are the predicate letters which read as signs. A set of marks
is tested by membership. -/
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

variable [Fragment U] {K : Carrier U} {z : Obj U} {i j k : Sign}

def atlas (P : Presentation U) (K : Carrier U) (z : Obj U) :
    Atlas K.alphabet (K.member z) where
  eq x y := x.val ≈ᵛ y.val
  refl _ := .refl _
  symm := Equal.symm
  trans := Equal.trans
  join := K.bracketEq
  hit := fun h => memEq h (.refl _)
  names i x := P.read i ≈ᵛ x.val
  onto x := P.onto x.val
  respects e h := (P.respects e).symm.trans h
  only u v := u.symm.trans v
  equivalent e u := u.trans e

theorem valid : (P.atlas K z).valid i ↔ P.read i ∈ᵛ K.signs := by
  refine ⟨?_,fun h => ⟨⟨P.read i,h⟩,Equal.refl _⟩⟩
  rintro ⟨x,h⟩
  exact x.property.left (Equal.symm h)

theorem same : (P.atlas K z).matchName i j ↔
    P.read i ∈ᵛ K.signs ∧ P.read i ≈ᵛ P.read j := by
  refine ⟨?_,fun ⟨h,e⟩ => ⟨⟨_,h⟩,Equal.refl _,e.symm⟩⟩
  rintro ⟨x,u,v⟩
  exact ⟨x.property.left (Equal.symm u),Equal.trans u (Equal.symm v)⟩

theorem marked : (P.atlas K z).marked i ↔ P.read i ∈ᵛ K.signs ∧ P.read i ∈ᵛ z := by
  refine ⟨?_,fun ⟨h,t⟩ => ⟨⟨_,h⟩,Equal.refl _,t⟩⟩
  rintro ⟨x,e,u⟩
  exact ⟨x.property.left (Equal.symm e),Mem.left u (Equal.symm e)⟩

theorem join : (P.atlas K z).joined i j k ↔
    P.read i ∈ᵛ K.signs ∧ P.read j ∈ᵛ K.signs ∧
      P.read k ≈ᵛ K.bracket (P.read i) (P.read j) := by
  refine ⟨?_,fun ⟨l,r,e⟩ => ⟨⟨_,l⟩,⟨_,r⟩,Equal.refl _,Equal.refl _,e⟩⟩
  rintro ⟨x,y,l,r,e⟩
  exact ⟨x.property.left (Equal.symm l),y.property.left (Equal.symm r),
    Equal.trans e (K.bracketEq (Equal.symm l) (Equal.symm r))⟩

theorem bracket (P : Presentation U) (K : Carrier U) (em : Space.ClassicalCases) :
    Express3 (fun i j k => P.read k ≈ᵛ K.bracket (P.read i) (P.read j)) := by
  intro C i j k l r v
  have f := K.bracketTerm (Term.here (base U)).old (Term.here (base U).more)
  let e := fun u : C.X => ((((),P.read (i u)),P.read (j u)),P.read (k u))
  apply expressed (P := P) em e f
  rintro (_|_|_|x)
  · exact P.atLetter v
  · exact P.atLetter r
  · exact P.atLetter l
  exact P.given x

theorem visible (P : Presentation U) (K : Carrier U) (z : Obj U)
    (em : Space.ClassicalCases) : (P.atlas K z).Visible := by
  constructor
  · intro C i h
    exact ((P.atLetter h).mem (P.given K.signs)).change (fun _ => valid.symm)
  · intro C i j l r
    have f := (P.atLetter l).mem (P.given K.signs)
    exact (f.and (P.equal l r)).change (fun _ => same.symm)
  · intro C i h
    exact (P.atLetter h).eq (P.given Target.empty)
  · intro C i j k l r h
    have f := (P.atLetter l).mem (P.given K.signs)
    have g := (P.atLetter r).mem (P.given K.signs)
    exact (f.and (g.and (P.bracket K em l r h))).change (fun _ => join.symm)
  intro C i h
  have f := P.atLetter h
  exact ((f.mem (P.given K.signs)).and (f.mem (P.given z))).change (fun _ => marked.symm)

theorem contradiction (P : Presentation U) (em : Space.ClassicalCases) : False := by
  obtain ⟨K,z,_,c,h⟩ := internalOmission (U := U) em
  exact noOmission em ⟨_,_,_,P.atlas K z,P.visible K z em,c,h⟩

end Presentation

end Henkin

end ReasonProblem.Diagrams.Reflection
