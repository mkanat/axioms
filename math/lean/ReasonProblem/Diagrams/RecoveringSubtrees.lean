import ReasonProblem.Diagrams.AddressesForLeaves

/-! Empty paths distinguish a leaf. Prefixing either mark recovers all
entries in that subtree, including labels equal to the empty set. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target.Generation
open Sign Carrier SelfNames

variable {U : Universe} [Fragment U] {K : Carrier U}

variable {G a b p q x y : Obj U} {s t : Sign}

theorem branchAt : Edge (branch K G p q) a b ↔
    (a ∈ᵛ K.signs ∧ b ∈ᵛ G) ∧ sides K p q a b :=
  drawn (h := sidesRelation K p q)

theorem noLeaf (K : Carrier U) (G p q a : Obj U) : ¬leaf a ≈ᵛ branch K G p q := by
  intro h
  have d : Edge (branch K G p q) empty a := (pairLeft _ _).right h
  rcases (branchAt.mp d).2 with ⟨i,_,e,_⟩ | ⟨i,_,e,_⟩
  · exact K.apart _ _ e.symm
  exact K.apart _ _ e.symm

theorem removePrefix (h : a ∈ᵛ K.signs) (k : prefixed K t p (K.tag s a) b) :
    s = t ∧ Edge p a b := by
  obtain ⟨i,e,d,w⟩ := k
  obtain ⟨m,n⟩ := tagParts h e d
  exact ⟨m,(edgeEq (.refl _) n (.refl _)).mpr w⟩

theorem leftPath (h : a ∈ᵛ K.signs) (k : b ∈ᵛ G) :
    Edge (branch K G p q) (K.tag tip a) b ↔ Edge p a b := by
  apply branchAt.trans
  refine ⟨fun v => ?_,fun d => ⟨⟨tagged _ h,k⟩,.inl ⟨a,h,.refl _,d⟩⟩⟩
  rcases v.2 with u|u
  · exact (removePrefix h u).2
  exact (Raw.apart _ _ (removePrefix h u).1).elim

theorem rightPath (h : a ∈ᵛ K.signs) (k : b ∈ᵛ G) :
    Edge (branch K G p q) (K.tag (fork tip tip) a) b ↔ Edge q a b := by
  apply branchAt.trans
  refine ⟨fun v => ?_,fun d => ⟨⟨tagged _ h,k⟩,.inr ⟨a,h,.refl _,d⟩⟩⟩
  rcases v.2 with u|u
  · exact (Raw.apart _ _ (removePrefix h u).1.symm).elim
  exact (removePrefix h u).2

theorem codeSub (l : p ∈ᵛ codes K G)
    (f : ∀ a b, a ∈ᵛ K.signs → b ∈ᵛ G → Edge p a b → Edge q a b) : p ⊆ᵛ q := by
  intro d t
  obtain ⟨a,b,h,k,e⟩ := productAt.mp (powerAt.mp l _ t)
  exact (f a b h k (t.left e)).left e.symm

theorem codeEq (l : p ∈ᵛ codes K G) (r : q ∈ᵛ codes K G)
    (f : ∀ a b, a ∈ᵛ K.signs → b ∈ᵛ G → (Edge p a b ↔ Edge q a b)) : p ≈ᵛ q :=
  ext fun _ => ⟨codeSub l (fun a b h k => (f a b h k).mp) _,
    codeSub r (fun a b h k => (f a b h k).mpr) _⟩

theorem branchInj (l : p ∈ᵛ codes K G) (r : q ∈ᵛ codes K G)
    (i : x ∈ᵛ codes K G) (j : y ∈ᵛ codes K G)
    (e : branch K G p q ≈ᵛ branch K G x y) : p ≈ᵛ x ∧ q ≈ᵛ y :=
  ⟨codeEq l i fun _ _ h k => (leftPath h k).symm.trans
      ((edgeEq e (.refl _) (.refl _)).trans (leftPath h k)),
    codeEq r j fun _ _ h k => (rightPath h k).symm.trans
      ((edgeEq e (.refl _) (.refl _)).trans (rightPath h k))⟩

end Target.Generation

end ReasonProblem.Diagrams.Reflection
