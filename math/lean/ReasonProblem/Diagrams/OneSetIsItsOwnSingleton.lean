import ReasonProblem.Diagrams.AnExpressibleTransposition

/-! Exchange an old set with its old singleton. Foundation in
the starting model makes both objects external to that set. The exchange
preserves every member list in it and introduces exactly one self-member. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target.Rearrangement
open FiniteProof Henkin SetProof

variable {U : Universe} [Fragment U] {a b x : Obj U}

theorem Full.acyclic (h : Full U) (m : a ∈ᵛ b) (k : b ∈ᵛ a) : False := by
  obtain ⟨z,t,d⟩ := h _ .foundation (pair a b) ⟨a,pairLeft _ _⟩
  rcases pairAt.mp t with e|e
  · exact d b (k.right e.symm) (pairRight _ _)
  exact d a (m.right e.symm) (pairLeft _ _)

theorem Full.notSelf (h : Full U) (a : Obj U) : ¬a ∈ᵛ a := fun k => h.acyclic k k

theorem Full.notSingle (h : Full U) (a : Obj U) : ¬single a ∈ᵛ a :=
  h.acyclic (singleAt.mpr (.refl _))

def atSet (h : Full U) (b : Obj U) : Switch U :=
  ⟨b,single b,fun e => h.notSelf b ((singleAt.mpr (.refl _)).right e.symm),h⟩

def altered (h : Full U) (b : Obj U) := (atSet h b).exchange

theorem protects (h : Full U) (b : Obj U) : (altered h b).Fixed b :=
  fun _ m => (atSet h b).fixed (fun e => h.notSelf b (m.left e))
    (fun e => h.notSingle b (m.left e))

theorem ownSingleton (h : Full U) : (altered h b).inside x b ↔ x ≈ᵛ b :=
  (memEq (.refl x) ((atSet h b).left (.refl _))).trans singleAt

theorem ownMember (h : Full U) : (altered h b).inside x x ↔ x ≈ᵛ b := by
  let S := atSet h b
  refine ⟨fun t => ?_,fun e => ((altered h b).agree e (.refl x)).mpr ?_⟩
  · rcases h.eqCases x b with k|k
    · exact k
    rcases h.eqCases x (single b) with u|u
    · exact (h.notSingle b (Mem.change t u (S.right u))).elim
    exact (h.notSelf x (Mem.right t (S.fixed k u))).elim
  exact ((altered h b).agree (.refl b) e).mpr ((ownSingleton h).mpr (.refl _))

theorem fails (h : Full U) (b : Obj U) : ¬(altered h b).Valid SetLanguage.foundation := by
  intro q
  have t : (altered h b).inside b b := (ownSingleton h).mpr (.refl _)
  obtain ⟨z,m,g⟩ := q b ⟨_,t⟩
  exact g b (((altered h b).agree (.refl b) ((ownSingleton h).mp m)).mpr t) t

end Target.Rearrangement

end ReasonProblem.Diagrams.Reflection
