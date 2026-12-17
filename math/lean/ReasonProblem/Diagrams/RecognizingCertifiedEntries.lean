import ReasonProblem.Diagrams.FindingARecordWithCertificates

/-! In a batch all of whose entries have external spellings,
soundness of the certificates suffices to reconstruct a genuine bracket.
In particular, neither of the new column tests can be faked. -/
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

namespace Ready

variable (h : Ready f R) {x y z a b d : Obj U}
include h

theorem blankName : Names K f (K.literal R.zero) empty := ⟨_,.refl _,h.zero⟩
theorem tableName : Names K f (K.literal R.records) (SelfNames.table K) := ⟨_,.refl _,h.table⟩
theorem leftName : Names K f (K.literal R.leftsName) (Evidence.lefts K) := ⟨_,.refl _,h.lefts⟩
theorem rightName : Names K f (K.literal R.rightsName) (Evidence.rights K) := ⟨_,.refl _,h.rights⟩

theorem output (s : Spelled K d) (p : Names K f x (node a)) (q : Names K f y (node b))
    (g : R.Step d x y z) : Names K f z (node (K.bracket a b)) := by
  obtain ⟨u,k,l,r,i,j,v,m,⟨g,t⟩,⟨l₁,l₂,l₃⟩,r₁,r₂,r₃⟩ := g
  obtain ⟨_,e⟩ := s.names u f
  obtain ⟨_,w⟩ := s.names i f
  obtain ⟨_,a⟩ := s.names j f
  obtain ⟨_,b⟩ := s.names v f
  have left := (cutAt.mp (h.lists.sound s a h.leftName l₂)).2
  have right := (cutAt.mp (h.lists.sound s b h.rightName r₂)).2
  apply e.change (.refl _)
  apply recover (K := K)
  exact ⟨h.lists.sound s w h.tableName m,
    ⟨h.lists.sound s e w g,h.lists.sound s h.blankName e t⟩,
    ⟨h.lists.sound s a w l₁,left.1,left.2,h.lists.sound s p a l₃⟩,
    h.lists.sound s b w r₁,right.1,right.2,h.lists.sound s q b r₃⟩

end Ready

end Search

end Target.Evidence

end ReasonProblem.Diagrams.Reflection
