import ReasonProblem.Diagrams.TheFirstSetAndItsComplement

/-! Each input and the certificate may have its own spelling
convention. Only correctness of bracketing on actual inputs is required
of each convention. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target.Evidence
open Sign Carrier SelfNames

variable {U : Universe} [Fragment U] {K : Carrier U}

variable (P Q T : Spelling U) {r : Obj U → Obj U → Obj U → Prop}

def convert (K : Carrier U) (r : Obj U → Obj U → Obj U → Prop) (s t : Obj U) :=
  ∃ a b, a ∈ᵛ K.signs ∧ b ∈ᵛ K.signs ∧ s ≈ᵛ K.bracket a b ∧
    ∃ x y z, P.Encodes K a x ∧ Q.Encodes K b y ∧ T.Encodes K t z ∧ r x y z

theorem converts (K : Carrier U) (h : Ternary r) : Relation (convert P Q T K r) := by
  intro C s t i j
  unfold convert
  apply Says.existsOne
  apply Says.existsOne
  have a := (Term.here C).old
  have b := Term.here C.more
  apply Says.and (a.mem (.param _))
  apply Says.and (b.mem (.param _))
  apply Says.and (i.old.old.eq (K.bracketTerm a b))
  apply Says.existsOne
  apply Says.existsOne
  apply Says.existsOne
  have x := (Term.here C.more.more).old.old
  have y := (Term.here C.more.more.more).old
  have z := Term.here C.more.more.more.more
  exact (P.formulaOn K a.old.old.old x).and ((Q.formulaOn K b.old.old.old y).and
    ((T.formulaOn K j.old.old.old.old.old z).and (h x y z)))

theorem converted (K : Carrier U) (h : Ternary r) (i j w : Sign) :
    convert P Q T K r (K.literal (fork i j)) (K.literal w) ↔
      r (P.code i) (Q.code j) (T.code w) := by
  refine ⟨?_,fun t => ⟨_,_,K.lit i,K.lit j,.refl _,_,_,_,
    P.literal K i,Q.literal K j,T.literal K w,t⟩⟩
  rintro ⟨a,b,k,l,e,x,y,z,u,v,t,m⟩
  obtain ⟨p,q⟩ := parts (K.lit i) (K.lit j) k l e
  have g := Spelling.sound i ((Relation.respects (P.formulaOn K) p (.refl x)).mpr u)
  have f := Spelling.sound j ((Relation.respects (Q.formulaOn K) q (.refl y)).mpr v)
  exact (Ternary.change h g f (Spelling.sound w t)).mp m

theorem noVerification {f : Sign → Obj U} (c : SelfNames.Covers f) (h : Ternary r) :
    ¬∀ i j, f i ∈ᵛ f j ↔ ∃ w, r (P.code i) (Q.code j) (T.code w) := by
  obtain ⟨K⟩ := carrier (U := U)
  exact fun t => Search.noCertificates K c ⟨_,converts P Q T K h⟩
    (fun i j => (t i j).trans (exists_congr fun w => (converted P Q T K h i j w).symm))

end Target.Evidence

end ReasonProblem.Diagrams.Reflection
