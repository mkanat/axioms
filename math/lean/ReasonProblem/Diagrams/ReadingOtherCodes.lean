import ReasonProblem.Diagrams.SpellingTables

/-! Alternatives to the internal alphabet can be handled by recovering the
alternate codes on literal inputs. The proposed encoding and naming convention
need not be injective, definable, or related to one another. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target.SelfNames
open Sign Carrier

variable {U : Universe} [Fragment U] {K : Carrier U}

namespace Spelling

variable {P : Spelling U} {r : Obj U → Obj U → Prop}

theorem sound (s : Sign) {z : Obj U} (t : P.Encodes K (K.literal s) z) :
    z ≈ᵛ P.code s := by
  induction s generalizing z with
  | tip =>
    obtain ⟨_,v,w⟩ := t
    rcases v _ _ w with ⟨_,e⟩|⟨a,b,_,_,_,_,g,_⟩
    · exact e
    exact (K.apart a b g.symm).elim
  | fork a b l k =>
    obtain ⟨g,v,w⟩ := t
    rcases v _ _ w with ⟨e,_⟩|⟨x,y,u,t,m,n,e,i,j,h⟩
    · exact (K.apart _ _ e).elim
    obtain ⟨s,r⟩ := parts (K.lit a) (K.lit b) m n e
    have p := l (z := u) ⟨g,v,(edgeEq (.refl _) s (.refl _)).mpr i⟩
    have q := k (z := t) ⟨g,v,(edgeEq (.refl _) r (.refl _)).mpr j⟩
    exact (P.correct a b z).mp ((Ternary.change P.formula p q (.refl _)).mp h)

def viaCodes (P : Spelling U) (K : Carrier U) (r : Obj U → Obj U → Prop) (s t : Obj U) :=
  ∃ x y, P.Encodes K s x ∧ P.Encodes K t y ∧ r x y

theorem viaFormula (P : Spelling U) (K : Carrier U) (h : Relation r) :
    Relation (P.viaCodes K r) := by
  intro C a b l k
  unfold viaCodes
  apply Says.existsOne
  apply Says.existsOne
  have x := (Term.here C).old
  have y := Term.here C.more
  exact (P.formulaOn K l.old.old x).and ((P.formulaOn K k.old.old y).and (h x y))

theorem viaAt (P : Spelling U) (K : Carrier U) (h : Relation r) (s t : Sign) :
    P.viaCodes K r (K.literal s) (K.literal t) ↔ r (P.code s) (P.code t) := by
  refine ⟨?_,fun k => ⟨_,_,P.literal K s,P.literal K t,k⟩⟩
  rintro ⟨_,_,p,q,k⟩
  exact (Relation.respects h (sound s p) (sound t q)).mp k

theorem noTest (P : Spelling U) (f : Sign → Obj U) (c : Covers f) (h : Relation r) :
    ¬∀ i j, r (P.code i) (P.code j) ↔ f i ∈ᵛ f j := by
  obtain ⟨K⟩ := carrier (U := U)
  exact fun t => noReader K f c _ (P.viaFormula K h)
    (fun i j => (P.viaAt K h i j).trans (t i j))

end Spelling

end Target.SelfNames

end ReasonProblem.Diagrams.Reflection
