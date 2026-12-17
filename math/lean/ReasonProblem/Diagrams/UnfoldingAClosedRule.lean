import ReasonProblem.Diagrams.MonotoneGraphRules

/-! The smallest closed graph satisfies the defining equivalence
in both directions. In particular, any result has an immediate justification.
No assumption of well-foundedness inside the model is used. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target.Evidence
open Sign Carrier SelfNames

variable {U : Universe} [Fragment U] {K : Carrier U}

namespace Rule

variable {P : Rule U} {s d g x y : Obj U}

theorem onGraph : P.result s d x y ↔ (x ∈ᵛ s ∧ y ∈ᵛ s) ∧ P.Need s d x y :=
  drawn (h := fun i j => P.need s (.param d) i j)

theorem least (k : P.Closed s d g) (x y) (v : P.result s d x y) : Edge g x y :=
  (onGraph.mp v).2 _ k

theorem stable (P : Rule U) (s d : Obj U) : P.Closed s d (P.graph s d) :=
  fun _ _ u v k => onGraph.mpr ⟨⟨u,v⟩,fun _ h => h _ _ u v (P.monotone (least h) k)⟩

def last (P : Rule U) (s d : Obj U) :=
  draw s s (P.step d (P.graph s d)) (fun u v => P.formula (.param _) (.param _) u v)

theorem onLast : Edge (P.last s d) x y ↔ (x ∈ᵛ s ∧ y ∈ᵛ s) ∧ P.step d (P.graph s d) x y :=
  drawn (h := fun i j => P.formula (.param d) (.param (P.graph s d)) i j)

theorem sub (x y) (t : Edge (P.last s d) x y) : Edge (P.graph s d) x y :=
  let ⟨⟨u,v⟩,k⟩ := onLast.mp t
  P.stable s d x y u v k

theorem lastClosed (P : Rule U) (s d : Obj U) : P.Closed s d (P.last s d) :=
  fun _ _ u v k => onLast.mpr ⟨⟨u,v⟩,P.monotone sub k⟩

theorem unfoldAt : P.result s d x y ↔ (x ∈ᵛ s ∧ y ∈ᵛ s) ∧ P.step d (P.graph s d) x y :=
  ⟨fun t => onLast.mp (least (P.lastClosed s d) _ _ t),
    fun t => P.stable s d x y t.1.1 t.1.2 t.2⟩

end Rule

end Target.Evidence

end ReasonProblem.Diagrams.Reflection
