import ReasonProblem.Diagrams.ObtainingTheNameOfANode

/-! Test the two names against the node of their own bracket.
Look for a single batch supporting the second claim but lacking evidence
for the first one. The absence here is confined to that one batch. -/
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

variable (R) {C : Context U} {d t v : C.X → Obj U}

def Found (d t v : Obj U) := ∃ x, R.Run d t x ∧ R.V.Seen d x v

theorem foundFormula (i : Term C d) (j : Term C t) (k : Term C v) :
    Says C (fun w => R.Found (d w) (t w) (v w)) := by
  unfold Found
  apply Says.existsOne
  exact (R.runFormula i.old j.old (.here _)).and (R.V.seenFormula i.old (.here _) k.old)

def Wins (a b : Obj U) :=
  ∃ d, Batch K d ∧ R.Found d (K.bracket a b) b ∧ ¬R.Found d (K.bracket a b) a

theorem winsFormula : Relation R.Wins := by
  intro C x y i j
  unfold Wins
  apply Says.existsOne
  have d := Term.here C
  have t := (K.bracketTerm i j).old
  exact (batchFormula K d).and
    ((R.foundFormula d t j.old).and (R.foundFormula d t i.old).not)

variable {R} {i j : Sign} {D : Obj U}

theorem Ready.found (h : Ready f R) (c : SelfNames.Covers f) (v : node (K.literal i) ∈ᵛ f j) :
    Enough K (fun d => R.Found d (K.literal i) (K.literal j)) := by
  obtain ⟨x,u,k⟩ := h.runs c i
  exact (k.and (h.lists.complete u (Names.literal K f j) v)).map
    (fun _ t => ⟨x,t.1,t.2⟩)

theorem Ready.member (h : Ready f R) (d : OrdinaryBatch K D)
    (v : R.Found D (K.literal i) (K.literal j)) : node (K.literal i) ∈ᵛ f j := by
  obtain ⟨x,u,k⟩ := v
  exact h.lists.sound d.spelled (h.sound d i u) (Names.literal K f j) k

end Search

end Target.Evidence

end ReasonProblem.Diagrams.Reflection
