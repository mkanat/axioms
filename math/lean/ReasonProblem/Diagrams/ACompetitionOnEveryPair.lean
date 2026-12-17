import ReasonProblem.Diagrams.TwoCompetingCertificates

/-! Separate a set of nodes using the competition on the two
components of each bracket. The associated complement is relative to the
same bound, which contains all the nodes used in this proof. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target.Evidence
open Sign Carrier SelfNames

variable {U : Universe} [Fragment U] {K : Carrier U}

namespace Search
variable {f : Sign → Obj U} {R : Search K}

variable (R)

def Selected (t : Obj U) :=
  ∃ a b, a ∈ᵛ K.signs ∧ b ∈ᵛ K.signs ∧ t ≈ᵛ node (K.bracket a b) ∧ R.Wins a b

theorem selected : Property R.Selected := by
  intro C x h
  unfold Selected
  apply Says.existsOne
  apply Says.existsOne
  have a := (Term.here C).old
  have b := Term.here C.more
  exact (a.mem (.param _)).and ((b.mem (.param _)).and
    ((h.old.old.eq (nodeTerm (K.bracketTerm a b))).and (R.winsFormula a b)))

def firstSet := cut (wider (wider K.signs)) R.Selected (Property.form R.selected)
def otherSet := cut (wider (wider K.signs)) (fun t => ¬t ∈ᵛ R.firstSet)
  (((Term.here (base U)).mem (.param R.firstSet)).not)

theorem firstAt (i j : Sign) : node (K.literal (fork i j)) ∈ᵛ R.firstSet ↔
    R.Wins (K.literal i) (K.literal j) := by
  apply cutAt.trans
  refine ⟨?_,fun w => ⟨nodeIn (K.lit _),_,_,K.lit i,K.lit j,.refl _,w⟩⟩
  rintro ⟨_,a,b,k,l,e,w⟩
  obtain ⟨p,q⟩ := parts (K.lit i) (K.lit j) k l (nodeInj e)
  exact (Relation.respects R.winsFormula p q).mpr w

theorem otherAt (i : Sign) : node (K.literal i) ∈ᵛ R.otherSet ↔
    ¬node (K.literal i) ∈ᵛ R.firstSet :=
  cutAt.trans ⟨And.right,fun t => ⟨nodeIn (K.lit i),t⟩⟩

end Search

end Target.Evidence

end ReasonProblem.Diagrams.Reflection
