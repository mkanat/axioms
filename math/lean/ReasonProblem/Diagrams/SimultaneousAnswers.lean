import ReasonProblem.Diagrams.AnsweringTheChallenge

/-! Protect a finite list of adaptive plans, using the union
of their possible proof questions. This works for a challenge that
depends on the file, with no requirement of a bound on that dependence. -/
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

universe u
variable {X : Type u}

def allQuestions (f : Sign → Plan X) : Sign → Sign
  | tip => tip
  | fork i t => Patterns.join (f i).questions (allQuestions f t)

theorem includes (f : Sign → Plan X) {s i : Sign} (k : Listed s i) :
    Grows (f i).questions (allQuestions f s) := by
  induction k with
  | here => exact (Grows.both _ _).1
  | more _ _ ih => exact ih.trans (Grows.both _ _).2

def protect (f : Sign → Plan X) (H : Sign → Sign) (s b : Sign) :=
  answer H (allQuestions f s) b

theorem protectAll (f : Sign → Plan X) {H : Sign → Sign} (g : ∀ b, Grows b (H b)) (s b : Sign) :
    let d := protect f H s b
    Grows b d ∧ ∀ u, Grows d u → Grows u (H d) →
      ∀ i, Listed s i → (f i).run d = (f i).run u :=
  let ⟨k,h⟩ := quiet g (allQuestions f s) b
  ⟨k,fun _ l r _ t => holds h (includes f t) l r⟩

def bit (p : Statement) : Plan Bool := .ask p .leaf

theorem affirmative {p : Statement} : (bit p).Settles true ↔ Confirms p := by
  refine ⟨?_,fun h => Plan.positive h ⟨tip,fun _ _ => rfl⟩⟩
  rintro ⟨b,k⟩
  exact foundProof (k b (.refl _))

theorem negative {p : Statement} : (bit p).Settles false ↔ ¬Confirms p :=
  ⟨fun s h => Bool.false_ne_true (s.unique (affirmative.mpr h)),
    fun h => Plan.negative h ⟨tip,fun _ _ => rfl⟩⟩

theorem settleProofs : ProofCases ↔ ∀ p, ∃ b, (bit p).Settles b := by
  constructor
  · intro g p
    exact (g p).elim (fun h => ⟨true,affirmative.mpr h⟩) (fun h => ⟨false,negative.mpr h⟩)
  intro h p
  obtain ⟨b,k⟩ := h p
  cases b
  · exact .inr (negative.mp k)
  exact .inl (affirmative.mp k)

end SetProof.Completion.Revision

end ReasonProblem.Diagrams.Reflection
