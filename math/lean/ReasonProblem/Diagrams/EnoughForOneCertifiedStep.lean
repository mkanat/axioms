import ReasonProblem.Diagrams.RecognizingCertifiedEntries

/-! Find the nine certificates for a genuine record together
with four names. Join the finite demands on the batch, taking no simultaneous
choice of names or certificates for infinitely many inputs. -/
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

variable {x y a b : Obj U}

theorem Ready.find (h : Ready f R) (c : SelfNames.Covers f)
    (l : a ∈ᵛ K.signs) (r : b ∈ᵛ K.signs) (p : Names K f x (node a)) (q : Names K f y (node b)) :
    ∃ z, Names K f z (node (K.bracket a b)) ∧ Enough K (fun d => R.Step d x y z) := by
  obtain ⟨i,t⟩ := c (node (K.bracket a b))
  obtain ⟨j,g⟩ := c (triple a b (K.bracket a b))
  obtain ⟨u,v⟩ := c (left a)
  obtain ⟨w,m⟩ := c (right b)
  have z := (Names.literal K f i).change (.refl _) t
  have k := (Names.literal K f j).change (.refl _) g
  have L := (Names.literal K f u).change (.refl _) v
  have H := (Names.literal K f w).change (.refl _) m
  obtain ⟨e,⟨s,o⟩,⟨l₁,_,_,l₂⟩,r₁,_,_,r₂⟩ := exhibit l r
  have a₀ := h.lists.complete k h.tableName e
  have a₁ := (h.lists.complete z k s).and (h.lists.complete h.blankName z o)
  have a₂ := (h.lists.complete L k l₁).and
    ((h.lists.complete L h.leftName (inLeft l)).and (h.lists.complete p L l₂))
  have a₃ := (h.lists.complete H k r₁).and
    ((h.lists.complete H h.rightName (inRight r)).and (h.lists.complete q H r₂))
  have d := Enough.literal K
  refine ⟨_,z,?_⟩
  apply (((d i).and ((d j).and ((d u).and (d w)))).and
    (a₀.and (a₁.and (a₂.and a₃)))).map
  exact fun _ s => ⟨s.1.1,_,_,_,s.1.2.1,s.1.2.2.1,s.1.2.2.2,s.2⟩

end Search

end Target.Evidence

end ReasonProblem.Diagrams.Reflection
