import ReasonProblem.Diagrams.ThreeKindsOfEntries

/-! A single set of records describes the internal bracket on all signs. A
small power set bound and formula Separation suffice. No images along the
proposed external numbering are taken. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target.SelfNames
open Sign Carrier

variable {U : Universe} [Fragment U] {K : Carrier U}

variable {s t x y z : Obj U}

def wider (s : Obj U) := combine s (power s)

theorem widen (h : x ∈ᵛ s) : x ∈ᵛ wider s := combineAt.mpr (.inl h)
theorem grouped (h : x ∈ᵛ s) (k : y ∈ᵛ s) : pair x y ∈ᵛ wider s :=
  combineAt.mpr (.inr (pairIn h k))

theorem nodeIn (h : x ∈ᵛ K.signs) : node x ∈ᵛ wider (wider K.signs) :=
  grouped (widen K.blank) (grouped h h)

def bound (K : Carrier U) := wider (wider (wider K.signs))

theorem tripleIn (l : x ∈ᵛ K.signs) (r : y ∈ᵛ K.signs) (t : z ∈ᵛ K.signs) :
    triple x y z ∈ᵛ power (bound K) := by
  have a : left x ∈ᵛ bound K := grouped (nodeIn l) (nodeIn l)
  have b : right y ∈ᵛ bound K := grouped (widen (grouped K.blank K.blank)) (nodeIn r)
  have c : node z ∈ᵛ bound K := widen (nodeIn t)
  apply powerAt.mpr
  intro u h
  rcases inTriple.mp h with k|k|k
  · exact a.left k.symm
  · exact b.left k.symm
  exact c.left k.symm

def Entry (K : Carrier U) (t : Obj U) :=
  ∃ x y, x ∈ᵛ K.signs ∧ y ∈ᵛ K.signs ∧ t ≈ᵛ triple x y (K.bracket x y)

theorem entryFormula (K : Carrier U) : Property (Entry K) := by
  intro C t k
  unfold Entry
  apply Says.existsOne
  apply Says.existsOne
  have x := (Term.here C).old
  have y := Term.here C.more
  exact (x.mem (.param _)).and ((y.mem (.param _)).and
    (k.old.old.eq (tripleTerm x y (K.bracketTerm x y))))

def table (K : Carrier U) := cut (power (bound K)) (Entry K) (Property.form (entryFormula K))

theorem tableAt : t ∈ᵛ table K ↔ Entry K t := by
  apply cutAt.trans
  refine ⟨And.right,fun k => ⟨?_,k⟩⟩
  obtain ⟨x,y,l,r,e⟩ := k
  exact (tripleIn l r (joined l r)).left e.symm

theorem record (l : x ∈ᵛ K.signs) (r : y ∈ᵛ K.signs) :
    triple x y (K.bracket x y) ∈ᵛ table K :=
  tableAt.mpr ⟨_,_,l,r,.refl _⟩

end Target.SelfNames

end ReasonProblem.Diagrams.Reflection
