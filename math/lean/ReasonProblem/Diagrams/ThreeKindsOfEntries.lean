import ReasonProblem.Diagrams.OutsiderOrEntry

/-! Make three types of objects distinguishable by two membership questions.
The output contains the empty set. Of the other two, just the right entry
contains the singleton of the empty set. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target.SelfNames
open Sign Carrier

variable {U : Universe} [Fragment U] {K : Carrier U}

variable {x y z t : Obj U} {C : Context U} {a b c : C.X → Obj U}

def mark : Obj U := single empty
def node (x : Obj U) := pair empty (single x)
def left (x : Obj U) := single (node x)
def right (x : Obj U) := pair mark (node x)
def triple (x y z : Obj U) := combine (pair (left x) (right y)) (single (node z))

theorem nodeTerm (h : Term C a) : Term C (fun u => node (a u)) :=
  (Term.param _).pair h.single

theorem tripleTerm (h : Term C a) (k : Term C b) (l : Term C c) :
    Term C (fun u => triple (a u) (b u) (c u)) :=
  ((nodeTerm h).single.pair ((Term.param _).pair (nodeTerm k))).combine (nodeTerm l).single

theorem inTriple : t ∈ᵛ triple x y z ↔ t ≈ᵛ left x ∨ t ≈ᵛ right y ∨ t ≈ᵛ node z :=
  combineAt.trans ((or_congr pairAt singleAt).trans or_assoc)

theorem singleNonempty (x : Obj U) : ¬single x ≈ᵛ empty :=
  fun h => nothing ((pairLeft x x).right h)

theorem nodeNonempty (x : Obj U) : ¬node x ≈ᵛ empty :=
  fun h => nothing ((pairLeft empty (single x)).right h)

theorem nodeNotMark (x : Obj U) : ¬node x ≈ᵛ mark :=
  fun h => singleNonempty x (singleAt.mp ((pairRight _ _).right h))

theorem nodeInj (h : node x ≈ᵛ node y) : x ≈ᵛ y := by
  have k : single x ≈ᵛ single y :=
    (pairAt.mp ((pairRight _ _).right h)).resolve_left (singleNonempty _)
  exact singleAt.mp ((pairLeft _ _).right k)

theorem leftOut (x : Obj U) : ¬empty ∈ᵛ left x :=
  fun h => nodeNonempty x (singleAt.mp h).symm

theorem rightOut (x : Obj U) : ¬empty ∈ᵛ right x :=
  fun h => (pairAt.mp h).elim (fun k => singleNonempty _ k.symm) (fun k => nodeNonempty _ k.symm)

theorem missing (x : Obj U) : ¬mark ∈ᵛ left x :=
  fun h => nodeNotMark x (singleAt.mp h).symm

theorem output (h : t ∈ᵛ triple x y z) (a : empty ∈ᵛ t) : t ≈ᵛ node z := by
  rcases inTriple.mp h with k|k|k
  · exact (leftOut _ (a.right k)).elim
  · exact (rightOut _ (a.right k)).elim
  exact k

theorem firstEntry (h : t ∈ᵛ triple x y z) (a : ¬empty ∈ᵛ t) (b : ¬mark ∈ᵛ t) :
    t ≈ᵛ left x := by
  rcases inTriple.mp h with k|k|k
  · exact k
  · exact (b ((pairLeft _ _).right k.symm)).elim
  exact (a ((pairLeft _ _).right k.symm)).elim

theorem secondEntry (h : t ∈ᵛ triple x y z) (a : ¬empty ∈ᵛ t) (b : mark ∈ᵛ t) :
    t ≈ᵛ right y := by
  rcases inTriple.mp h with k|k|k
  · exact (missing _ (b.right k)).elim
  · exact k
  exact (a ((pairLeft _ _).right k.symm)).elim

end Target.SelfNames

end ReasonProblem.Diagrams.Reflection
