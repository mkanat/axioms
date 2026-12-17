import ReasonProblem.Diagrams.ACertificateOnTwoNames

/-! Replace every required negative marker test by positive
membership in a fixed set of entries. The hypothetical verifier can now
certify the entire record using positive evidence alone. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target.Evidence
open Sign Carrier SelfNames

variable {U : Universe} [Fragment U] {K : Carrier U}

def lefts (K : Carrier U) := cut (bound K) (fun x => ¬empty ∈ᵛ x ∧ ¬mark ∈ᵛ x)
  (((Term.param empty).mem (.here (base U))).not.and ((Term.param mark).mem (.here (base U))).not)

def rights (K : Carrier U) := cut (bound K) (fun x => ¬empty ∈ᵛ x ∧ mark ∈ᵛ x)
  (((Term.param empty).mem (.here (base U))).not.and ((Term.param mark).mem (.here (base U))))

theorem inLeft {a : Obj U} (h : a ∈ᵛ K.signs) : left a ∈ᵛ lefts K :=
  cutAt.mpr ⟨grouped (nodeIn h) (nodeIn h),leftOut _,SelfNames.missing _⟩

theorem inRight {a : Obj U} (h : a ∈ᵛ K.signs) : right a ∈ᵛ rights K :=
  cutAt.mpr ⟨grouped (widen (grouped K.blank K.blank)) (nodeIn h),rightOut _,pairLeft _ _⟩

structure Search (K : Carrier U) where
  V : Verifier K
  start : Sign
  zero : Sign
  records : Sign
  leftsName : Sign
  rightsName : Sign

namespace Search

variable {f : Sign → Obj U} {R : Search K}

structure Ready (f : Sign → Obj U) (R : Search K) : Prop where
  lists : R.V.Lists f
  start : f R.start ≈ᵛ node empty
  zero : f R.zero ≈ᵛ empty
  table : f R.records ≈ᵛ SelfNames.table K
  lefts : f R.leftsName ≈ᵛ Evidence.lefts K
  rights : f R.rightsName ≈ᵛ Evidence.rights K

theorem provide {V : Verifier K} (h : V.Lists f) (c : SelfNames.Covers f) :
    ∃ R : Search K, Ready f R := by
  obtain ⟨a,i⟩ := c (node empty)
  obtain ⟨b,j⟩ := c empty
  obtain ⟨t,u⟩ := c (SelfNames.table K)
  obtain ⟨l,v⟩ := c (lefts K)
  obtain ⟨r,w⟩ := c (rights K)
  exact ⟨⟨V,a,b,t,l,r⟩,h,i,j,u,v,w⟩

end Search

end Target.Evidence

end ReasonProblem.Diagrams.Reflection
