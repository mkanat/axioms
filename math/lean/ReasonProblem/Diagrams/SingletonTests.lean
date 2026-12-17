import ReasonProblem.Diagrams.ReadingExceptions

/-! A formula with one free writing can be read as a condition on the text of a
rule. An extensional condition respects all changes of the text that leave the
answers fixed. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Patterns.Formulas
open Sign FiniteProof FiniteProof.Comparison
open Space hiding up read

variable {V : Type} (ρ : Env V)

def agrees (t u : Expr V) : Claim V := .any (iffOf (answer (up t) head) (answer (up u) head))

theorem atAgrees (t u : Expr V) :
    Eval grammar ρ (agrees t u) ↔
    (Rule.fromText (read ρ t)).Same (Rule.fromText (read ρ u)) := by
  apply forall_congr'
  intro x
  have g (v : Expr V) : Eval grammar (place ρ x) (answer (up v) head) ↔
      (Rule.fromText (read ρ v)).Yes x := by
    apply (atAnswer _ _ _).trans
    rw [read_up]
    exact Iff.rfl
  exact ⟨fun h => (g _).symm.trans (Iff.trans ⟨h.1,h.2⟩ (g _)),
    fun h => let k := (g _).trans (h.trans (g _).symm)
             ⟨k.mp,k.mpr⟩⟩

def justAt (x : Expr V) : Expr V := .pair (.pair blank blank) (.pair x blank)

theorem justRead (x : Expr V) : Rule.fromText (read ρ (justAt x)) = Rule.just (read ρ x) := rfl

def pick (x t : Expr V) := agrees (justAt x) t

theorem pickIff (x t : Expr V) : Eval grammar ρ (pick x t) ↔
    One (Rule.just (read ρ x)) (Rule.fromText (read ρ t)) :=
  atAgrees _ _ _

def For (p : Comparison.Unary V) : Family := fun r => test grammar ρ p r.text

def Extensional (p : Comparison.Unary V) :=
  ∀ a b, (Rule.fromText a).Same (Rule.fromText b) → test grammar ρ p a → test grammar ρ p b

theorem respects {p : Comparison.Unary V} (h : Extensional ρ p) : Respects (For ρ p) := by
  intro r t k
  apply h
  rw [Rule.retrieve,Rule.retrieve]
  exact k

def singleton (x : Sign) : Comparison.Unary V := pick (.lit x) head

theorem oneTest (x s : Sign) :
    test grammar ρ (singleton x) s ↔ One (Rule.just x) (Rule.fromText s) := by
  apply (pickIff _ _ _).trans
  change One (Rule.just (signs.read x)) (Rule.fromText s) ↔ _
  rw [self_read]

theorem singletonAt (x : Sign) : Together (For ρ (singleton x)) (One (Rule.just x)) := by
  intro r
  apply (oneTest _ _ _).trans
  rw [Rule.retrieve]

theorem singletonRespects (x : Sign) : Extensional ρ (singleton x) := by
  intro a b m k
  exact (oneTest _ _ _).mpr (Rule.Same.link ((oneTest _ _ _).mp k) m)

end Patterns.Formulas

end ReasonProblem.Diagrams.Reflection
