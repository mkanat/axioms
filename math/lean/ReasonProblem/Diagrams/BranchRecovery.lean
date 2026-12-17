import ReasonProblem.Diagrams.BranchTags

/-! Every bracketing operation is single-valued on sets. Both inputs can be
read back by Separation within the same bound. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target

namespace Carrier
variable {U : Universe} [Fragment U] {K : Carrier U}

variable {x y a b t : Obj U}

theorem bracketEq (K : Carrier U) (h : x ≈ᵛ a) (k : y ≈ᵛ b) :
    K.bracket x y ≈ᵛ K.bracket a b := by
  apply ext
  intro z
  apply cutAt.trans
  apply Iff.trans _ cutAt.symm
  refine and_congr Iff.rfl (or_congr Iff.rfl (or_congr ?_ ?_))
  · exact exists_congr fun _ => and_congr (memEq (.refl _) h) Iff.rfl
  exact exists_congr fun _ => and_congr (memEq (.refl _) k) Iff.rfl

theorem takeLeft (K : Carrier U) (u : t ∈ᵛ x) (y : Obj U) :
    K.leftTag t ∈ᵛ K.bracket x y :=
  cutAt.mpr ⟨K.highHere _,.inr (.inl ⟨_,u,.refl _⟩)⟩

theorem takeRight (K : Carrier U) (x : Obj U) (u : t ∈ᵛ y) :
    K.rightTag t ∈ᵛ K.bracket x y :=
  cutAt.mpr ⟨K.highHere _,.inr (.inr ⟨_,u,.refl _⟩)⟩

theorem fromLeft (i : t ∈ᵛ K.labels) (h : x ∈ᵛ K.bounds)
    (k : K.leftTag t ∈ᵛ K.bracket x y) : t ∈ᵛ x := by
  rcases (cutAt.mp k).2 with e|⟨z,p,e⟩|⟨z,_,e⟩
  · exact (K.nonzero _ e).elim
  · exact p.left (leftInj i (powerAt.mp h _ p) e).symm
  exact (K.distinct _ _ e).elim

theorem fromRight (i : t ∈ᵛ K.labels) (h : y ∈ᵛ K.bounds)
    (k : K.rightTag t ∈ᵛ K.bracket x y) : t ∈ᵛ y := by
  rcases (cutAt.mp k).2 with e|⟨z,_,e⟩|⟨z,p,e⟩
  · exact (K.nonzero _ e).elim
  · exact (K.distinct _ _ e.symm).elim
  exact p.left (rightInj i (powerAt.mp h _ p) e).symm

theorem leftPart (u : x ∈ᵛ K.bounds) (v : a ∈ᵛ K.bounds)
    (h : K.bracket x y ≈ᵛ K.bracket a b) : x ≈ᵛ a :=
  ext fun _ => ⟨fun k => fromLeft (powerAt.mp u _ k) v ((K.takeLeft k _).right h),
    fun k => fromLeft (powerAt.mp v _ k) u ((K.takeLeft k _).right h.symm)⟩

theorem rightPart (u : y ∈ᵛ K.bounds) (v : b ∈ᵛ K.bounds)
    (h : K.bracket x y ≈ᵛ K.bracket a b) : y ≈ᵛ b :=
  ext fun _ => ⟨fun k => fromRight (powerAt.mp u _ k) v ((K.takeRight _ k).right h),
    fun k => fromRight (powerAt.mp v _ k) u ((K.takeRight _ k).right h.symm)⟩

end Carrier

end Target

end ReasonProblem.Diagrams.Reflection
