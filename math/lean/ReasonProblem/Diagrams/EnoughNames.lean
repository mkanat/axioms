import ReasonProblem.Diagrams.SearchWithinABatch

/-! Any finite requirement for spelled names fits after an extension and holds
in every batch containing an unspellable entry. Combine such requirements using
finite conjunction, with no choice of a sequence. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target.SelfNames
open Sign Carrier

variable {U : Universe} [Fragment U] {K : Carrier U}

structure Enough (K : Carrier U) (P : Obj U → Prop) : Prop where
  extend : ∀ d, OrdinaryBatch K d →
    ∃ e, OrdinaryBatch K e ∧ d ⊆ᵛ e ∧ ∀ t, e ⊆ᵛ t → P t
  test : ∀ d, Batch K d → P d ∨ Spelled K d

namespace Enough

variable {P Q : Obj U → Prop}

theorem literal (K : Carrier U) (i : Sign) : Enough K (fun d => K.literal i ∈ᵛ d) := by
  constructor
  · intro d h
    obtain ⟨e,k,m,t⟩ := h.extend i
    exact ⟨e,k,m,fun _ g => g _ t⟩
  exact fun _ h => h.atSign i

theorem always (K : Carrier U) (h : ∀ d, P d) : Enough K P :=
  ⟨fun d k => ⟨d,k,.refl _,fun _ _ => h _⟩,fun _ _ => .inl (h _)⟩

theorem and (a : Enough K P) (b : Enough K Q) : Enough K (fun d => P d ∧ Q d) := by
  constructor
  · intro d h
    obtain ⟨e,k,u,p⟩ := a.extend d h
    obtain ⟨t,m,v,q⟩ := b.extend e k
    exact ⟨t,m,u.trans v,fun i l => ⟨p i (v.trans l),q i l⟩⟩
  intro d h
  rcases a.test d h with l|l
  · rcases b.test d h with r|r
    · exact .inl ⟨l,r⟩
    exact .inr r
  exact .inr l

theorem map (a : Enough K P) (f : ∀ d, P d → Q d) : Enough K Q := by
  constructor
  · intro d h
    obtain ⟨e,k,u,p⟩ := a.extend d h
    exact ⟨e,k,u,fun i l => f _ (p i l)⟩
  exact fun d h => (a.test d h).imp_left (f d)

theorem actual (a : Enough K P) : ∃ d, OrdinaryBatch K d ∧ P d :=
  let ⟨d,k,_,u⟩ := a.extend _ (initial K)
  ⟨d,k,u _ (.refl _)⟩

end Enough

variable {x y a b : Obj U} {R : Reader K} {f : Sign → Obj U}

theorem Faithful.find (h : Faithful f R) (c : Covers f)
    (l : a ∈ᵛ K.signs) (r : b ∈ᵛ K.signs) (p : Names K f x (node a)) (q : Names K f y (node b)) :
    ∃ z, Names K f z (node (K.bracket a b)) ∧ Enough K (fun d => R.Step d x y z) := by
  obtain ⟨i,t⟩ := c (node (K.bracket a b))
  obtain ⟨j,g⟩ := c (triple a b (K.bracket a b))
  obtain ⟨u,v⟩ := c (left a)
  obtain ⟨w,m⟩ := c (right b)
  have e := (Names.literal K f i).change (.refl _) t
  have test := (h.transfer p q e ((Names.literal K f j).change (.refl _) g)
    ((Names.literal K f u).change (.refl _) v)
    ((Names.literal K f w).change (.refl _) m)).mpr (exhibit l r)
  have d := Enough.literal K
  refine ⟨_,e,?_⟩
  apply ((d i).and ((d j).and ((d u).and (d w)))).map
  exact fun _ s => ⟨s.1,_,_,_,s.2.1,s.2.2.1,s.2.2.2,test⟩

end Target.SelfNames

end ReasonProblem.Diagrams.Reflection
