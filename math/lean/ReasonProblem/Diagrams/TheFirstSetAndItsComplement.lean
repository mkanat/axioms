import ReasonProblem.Diagrams.ACompetitionOnEveryPair

/-! Either supposed answer at the pair of names defeats itself.
Use the comparison with ordinary batches just in the direction where an
arbitrary internal witness appears. -/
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

variable {i j : Sign}

theorem Ready.disagree (h : Ready f R) (c : SelfNames.Covers f)
    (p : f i ≈ᵛ R.firstSet) (q : f j ≈ᵛ R.otherSet) :
    node (K.literal (fork i j)) ∈ᵛ R.firstSet ↔ ¬node (K.literal (fork i j)) ∈ᵛ R.firstSet := by
  let u := fork i j
  constructor
  · intro k _
    obtain ⟨d,v,t,w⟩ := (R.firstAt i j).mp k
    have e := h.found c (k.right p.symm)
    have s := (e.test d v).resolve_left w
    have b := h.member (i := u) (j := j) ⟨v,s⟩ t
    exact (R.otherAt u).mp (b.right q) k
  intro k
  have b := ((R.otherAt u).mpr k).right q.symm
  obtain ⟨d,v,t⟩ := (h.found c b).actual
  exact (R.firstAt i j).mpr ⟨d,v.batch,t,fun w =>
    k ((h.member (i := u) (j := i) v w).right p)⟩

theorem Ready.impossible (h : Ready f R) (c : SelfNames.Covers f) : False := by
  obtain ⟨i,p⟩ := c R.firstSet
  obtain ⟨j,q⟩ := c R.otherSet
  exact SelfNames.opposite _ (h.disagree c p q)

theorem noCertificates (K : Carrier U) (c : SelfNames.Covers f) (V : Verifier K) :
    ¬V.Lists f := by
  intro h
  obtain ⟨_,k⟩ := provide h c
  exact k.impossible c

end Search

end Target.Evidence

end ReasonProblem.Diagrams.Reflection
