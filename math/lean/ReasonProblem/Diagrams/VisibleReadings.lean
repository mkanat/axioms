import ReasonProblem.Diagrams.BracketReadings

/-! In a universe presented in the term model, any such reading with a
first-order bracket graph is visible. It cannot omit the self-application mark
while remaining closed under the rules. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Approximation
open Henkin SetProof Target Coding Sign

namespace Reading
variable {U : Universe}
variable {K : Reading U} {P : Presentation U} {i j k : Sign}

def atlas (K : Reading U) (P : Presentation U) :
    Atlas K.alphabet K.marked where
  eq x y := x.val ≈ᵛ y.val
  refl _ := .refl _
  symm := Equal.symm
  trans := Equal.trans
  join := K.respects
  hit := fun h => memEq h (.refl _)
  names i x := P.read i ≈ᵛ x.val
  onto x := P.onto x.val
  respects e h := (P.respects e).symm.trans h
  only u v := u.symm.trans v
  equivalent e u := u.trans e

theorem valid : (K.atlas P).valid i ↔ P.read i ∈ᵛ K.pool := by
  refine ⟨?_,fun h => ⟨⟨P.read i,h⟩,Equal.refl _⟩⟩
  rintro ⟨x,h⟩
  exact x.property.left (Equal.symm h)

theorem same : (K.atlas P).matchName i j ↔
    P.read i ∈ᵛ K.pool ∧ P.read i ≈ᵛ P.read j := by
  refine ⟨?_,fun ⟨h,e⟩ => ⟨⟨_,h⟩,Equal.refl _,e.symm⟩⟩
  rintro ⟨x,u,v⟩
  exact ⟨x.property.left (Equal.symm u),Equal.trans u (Equal.symm v)⟩

theorem hits : (K.atlas P).marked i ↔ P.read i ∈ᵛ K.pool ∧ P.read i ∈ᵛ K.marks := by
  refine ⟨?_,fun ⟨h,t⟩ => ⟨⟨_,h⟩,Equal.refl _,t⟩⟩
  rintro ⟨x,e,u⟩
  exact ⟨x.property.left (Equal.symm e),Mem.left u (Equal.symm e)⟩

theorem joined : (K.atlas P).joined i j k ↔
    P.read i ∈ᵛ K.pool ∧ P.read j ∈ᵛ K.pool ∧
      P.read k ≈ᵛ K.join (P.read i) (P.read j) := by
  refine ⟨?_,fun ⟨l,r,e⟩ => ⟨⟨_,l⟩,⟨_,r⟩,Equal.refl _,Equal.refl _,e⟩⟩
  rintro ⟨x,y,l,r,e⟩
  exact ⟨x.property.left (Equal.symm l),y.property.left (Equal.symm r),
    Equal.trans e (K.respects (Equal.symm l) (Equal.symm r))⟩

theorem expressJoin (P : Presentation U) {q : Graph} {ρ : Sign → Obj U}
    (a : K.graph q ρ) (em : Space.ClassicalCases) :
    Express3 (fun i j k => P.read k ≈ᵛ K.join (P.read i) (P.read j)) := by
  intro C i j k l r v
  let f := fun u : C.X => put3 ρ (P.read (k u)) (P.read (j u)) (P.read (i u))
  have m : ∀ h, P.Given C (fun u => f u h) := by
    rintro (_|_|_|x)
    · exact P.atLetter v
    · exact P.atLetter r
    · exact P.atLetter l
    exact P.given _
  exact (Presentation.definable em q m).change fun _ => a _ _ _

theorem visible (P : Presentation U) {q : Graph} {ρ : Sign → Obj U}
    (a : K.graph q ρ)
    (em : Space.ClassicalCases) : (K.atlas P).Visible := by
  constructor
  · intro C i h
    exact ((P.atLetter h).mem (P.given K.pool)).change (fun _ => valid.symm)
  · intro C i j l r
    have f := (P.atLetter l).mem (P.given K.pool)
    exact (f.and (P.equal l r)).change (fun _ => same.symm)
  · intro C i h
    exact (P.atLetter h).eq (P.given K.blank)
  · intro C i j k l r h
    have f := (P.atLetter l).mem (P.given K.pool)
    have g := (P.atLetter r).mem (P.given K.pool)
    exact (f.and (g.and (expressJoin P a em l r h))).change (fun _ => joined.symm)
  intro C i h
  have f := P.atLetter h
  exact ((f.mem (P.given K.pool)).and (f.mem (P.given K.marks))).change (fun _ => hits.symm)

theorem forbidden (P : Presentation U) {q : Graph} {ρ : Sign → Obj U}
    (a : K.graph q ρ) (em : Space.ClassicalCases) :
    ¬K.omits Raw.calculus (atSelf Raw.calculus) :=
  fun h => noOmission em ⟨_,_,_,K.atlas P,visible P a em,h.1,h.2⟩

end Reading

end Approximation

end ReasonProblem.Diagrams.Reflection
