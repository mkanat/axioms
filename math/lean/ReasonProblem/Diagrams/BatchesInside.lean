import ReasonProblem.Diagrams.CasesInAStructure

/-! Make new batches of available sign labels inside an arbitrary proposed
interpretation. The set carries all old labels plus the blank and every bracket
of old labels. Use only Separation with a formula. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target.SelfNames
open Sign Carrier

variable {U : Universe} [Fragment U] {K : Carrier U}

variable {d e t x y : Obj U} {C : Context U} {a b : C.X → Obj U}

def adjoin (K : Carrier U) (d t : Obj U) :=
  t ≈ᵛ empty ∨ t ∈ᵛ d ∨ ∃ x y, x ∈ᵛ d ∧ y ∈ᵛ d ∧ t ≈ᵛ K.bracket x y

theorem adjoinFormula (K : Carrier U) : Relation (adjoin K) := by
  intro C d t h k
  unfold adjoin
  apply Says.or (k.eq (Term.param _))
  apply Says.or (k.mem h)
  apply Says.existsOne
  apply Says.existsOne
  have x := (Term.here C).old
  have y := Term.here C.more
  exact (x.mem h.old.old).and ((y.mem h.old.old).and (k.old.old.eq (K.bracketTerm x y)))

def enlarge (K : Carrier U) (d : Obj U) :=
  cut K.signs (adjoin K d) ((adjoinFormula K) (.param _) (.here _))

theorem enlargeTerm (K : Carrier U) (h : Term C a) :
    Term C (fun u => enlarge K (a u)) :=
  Term.cut (p := fun u => adjoin K (a u)) (Term.param _)
    (adjoinFormula K h.old (.here _))

theorem batchSub (K : Carrier U) (d : Obj U) : enlarge K d ⊆ᵛ K.signs :=
  fun _ h => (cutAt.mp h).1

theorem retains (h : d ⊆ᵛ K.signs) (t : x ∈ᵛ d) : x ∈ᵛ enlarge K d :=
  cutAt.mpr ⟨h _ t,.inr (.inl t)⟩

theorem hasBlank (K : Carrier U) (d : Obj U) : empty ∈ᵛ enlarge K d :=
  cutAt.mpr ⟨K.blank,.inl (.refl _)⟩

theorem hasBoth (h : d ⊆ᵛ K.signs) (l : x ∈ᵛ d) (r : y ∈ᵛ d) :
    K.bracket x y ∈ᵛ enlarge K d :=
  cutAt.mpr ⟨joined (h _ l) (h _ r),.inr (.inr ⟨_,_,l,r,.refl _⟩)⟩

end Target.SelfNames

end ReasonProblem.Diagrams.Reflection
