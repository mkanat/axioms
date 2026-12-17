import ReasonProblem.Diagrams.AConditionalSystemForZFC

/-! Reserve addresses which are never formula codes for a second
question. Does any finite certificate prove this sentence? The resulting
answers need precisely the explicit case condition on proof existence. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Interval.Possibility
open Sign Space Line Formation CollectionRatioSyntax

open Henkin SetProof SetProof.Completion

open Check

def proofAddress (p : Statement) := fork (fork (fork tip tip) tip) (closed p)

def ticket : Sign → Option Sign
  | fork (fork (fork _ _) _) u => some u
  | _ => none

theorem disjoint (p : Formula Sign) : ticket (Approximation.code p id) = none := by
  cases p <;> rfl

def proofBit (u : Sign) : Prop :=
  match parse .nil u with
  | none => False
  | some p => Confirms p

def together (r : Row) (u : Sign) : Prop :=
  match ticket u with
  | none => r u
  | some t => proofBit t

theorem atProof (r : Row) (p : Statement) : together r (proofAddress p) ↔ Confirms p := by
  change proofBit (Check.text .nil p) ↔ _
  unfold proofBit
  rw [parsed]

theorem atFormula (r : Row) (p : Formula Sign) :
    together r (Approximation.code p id) ↔ r (Approximation.code p id) := by
  unfold together
  rw [disjoint]

theorem bothKinds {r : Row} (g : ProofCases) (h : Splits r) : Splits (together r) := by
  intro u
  unfold together
  cases ticket u with
  | none => exact h _
  | some t =>
    change proofBit t ∨ ¬proofBit t
    unfold proofBit
    cases parse .nil t with
    | none => exact .inr id
    | some p => exact g p

variable {s : Sign} {F : Axis s} {a : Row}

def KnowsProofs (F : Axis s) (a : Row) :=
  ∀ p, Consult F a (proofAddress p) ↔ Confirms p

theorem KnowsProofs.cases (h : KnowsProofs F a) (m : Complete F a) : ProofCases :=
  fun p => (m.each _).imp (h p).mp (not_congr (h p)).mp

theorem askProof {r : Row} (F : Axis s) (h : Splits (together r)) :
    KnowsProofs F (answers F (together r)) :=
  fun p => (reads F h _).trans (atProof _ p)

theorem proofOnly (F : Axis s) :
    ProofCases ↔ ∃ a, Lawful s a ∧ Complete F a ∧ KnowsProofs F a := by
  refine ⟨fun g => ?_,fun ⟨_,_,l,h⟩ => KnowsProofs.cases h l⟩
  have k := bothKinds (r := fun _ => False) g (fun _ => .inr id)
  exact ⟨_,allLaws F k,generates F k,askProof F k⟩

end Interval.Possibility

end ReasonProblem.Diagrams.Reflection
