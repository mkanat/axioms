import ReasonProblem.Diagrams.SimultaneousAnswers

/-! Use one scheme of finite computations to report both
proof existence and truth in the proposed model. Every address has
a provisional Boolean output on every finite file. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.Completion.Revision
open Sign Check Coding Space Approximation
open Henkin (Block)
open FiniteProof hiding no

open Interval.Possibility

def proofAt (t : Sign) : Plan Bool :=
  match parse .nil t with
  | none => .leaf false
  | some p => bit p

def plan (u : Sign) : Plan Bool :=
  match ticket u with
  | none => question (uncode id u)
  | some t => proofAt t

def guess (b u : Sign) : Bool := (plan u).run b
def provisional (b : Sign) : Row := fun u => guess b u = true
def answerKey (u : Sign) := (plan u).Settles true

theorem proofPlan (p : Statement) : plan (proofAddress p) = bit p := by
  change (match parse .nil (Check.text .nil p) with
    | none => Plan.leaf false
    | some t => bit t) = _
  rw [parsed]

theorem formulaPlan (p : Line) : plan (code p id) = question p := by
  unfold plan
  rw [disjoint,recovers _ id id (fun _ => rfl)]

theorem definite (b : Sign) : Interval.Possibility.Splits (provisional b) := by
  intro u
  unfold provisional
  cases guess b u
  · exact .inr Bool.false_ne_true
  exact .inl rfl

theorem proofIff : ProofCases ↔ ∀ u, ∃ b, (plan u).Settles b := by
  constructor
  · intro d u
    unfold plan
    cases ticket u with
    | none =>
      obtain ⟨b,t,_⟩ := (valid (uncode id u)).eventually d
      exact ⟨b,t⟩
    | some t =>
      change ∃ b, (proofAt t).Settles b
      unfold proofAt
      cases parse .nil t with
      | none => exact ⟨false,tip,fun _ _ => rfl⟩
      | some p => exact settleProofs.mp d p
  intro h
  apply settleProofs.mpr
  intro p
  have k := h (proofAddress p)
  rw [proofPlan] at k
  exact k

theorem atEveryBit (d : ProofCases) (g : Consistent) (u : Sign) :
    answerKey u ↔ together fixedModel.bits u := by
  unfold answerKey plan together
  cases ticket u with
  | none =>
    obtain ⟨b,s,e⟩ := fixedAt d g (uncode id u)
    exact ⟨fun k => e.mp (s.unique k),fun t => (e.mpr t) ▸ s⟩
  | some t =>
    change (proofAt t).Settles true ↔ proofBit t
    unfold proofBit proofAt
    cases parse .nil t with
    | some p => exact affirmative
    | none =>
      have k : (Plan.leaf false).Settles false := ⟨tip,fun _ _ => rfl⟩
      exact ⟨fun h => Bool.false_ne_true (k.unique h),False.elim⟩

end SetProof.Completion.Revision

end ReasonProblem.Diagrams.Reflection
