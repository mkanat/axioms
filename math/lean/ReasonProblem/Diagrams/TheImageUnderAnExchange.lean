import ReasonProblem.Diagrams.SwitchingMemberLists

/-! Put the exchanged values of all members of a given old set in one
old set. With an involution we have two equivalent membership tests. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target.Rearrangement
open FiniteProof Henkin SetProof

variable {U : Universe} [Fragment U]

namespace Exchange
variable (J : Exchange U)

variable (h : Full U) {a x : Obj U}

omit [Fragment U] in
theorem collect (a : Obj U) (h : Full U) : Realized (fun x => J.turn x ∈ᵛ a) := by
  have u : TotalSingle Equal Mem J.Graph a := fun _ _ =>
    ⟨⟨_,.refl _⟩,fun _ _ l r => Equal.trans l (Equal.symm r)⟩
  obtain ⟨b,k⟩ := h.replaces J.graph a u
  refine ⟨b,fun x => (k x).trans ?_⟩
  constructor
  · rintro ⟨y,t,e⟩
    exact t.left ((J.congr e).trans (J.again y)).symm
  intro t
  exact ⟨_,t,(J.again x).symm⟩

def image (a : Obj U) := make _ (J.collect a h)

omit [Fragment U] in
theorem imageAt : x ∈ᵛ J.image h a ↔ J.turn x ∈ᵛ a := made

omit [Fragment U] in
theorem turnIn : J.turn x ∈ᵛ J.image h a ↔ x ∈ᵛ a :=
  (J.imageAt h).trans (memEq (J.again _) (.refl _))

def join (a : Obj U) := J.turn (union (J.image h (J.turn a)))

theorem joinAt : J.inside x (J.join h a) ↔ ∃ y, J.inside y a ∧ J.inside x y := by
  apply J.back.trans
  apply unionAt.trans
  constructor
  · rintro ⟨y,t,k⟩
    exact ⟨_,(J.imageAt h).mp t,J.back.mpr k⟩
  rintro ⟨y,t,k⟩
  exact ⟨_,(J.turnIn h).mpr t,k⟩

def subsets (a : Obj U) := J.turn (J.image h (power (J.turn a)))

theorem subsetsAt : J.inside x (J.subsets h a) ↔ ∀ t, J.inside t x → J.inside t a :=
  J.back.trans ((J.imageAt h).trans powerAt)

end Exchange

end Target.Rearrangement

end ReasonProblem.Diagrams.Reflection
