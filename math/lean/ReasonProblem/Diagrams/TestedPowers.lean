import ReasonProblem.Diagrams.TwoDecoders

/-! One formula recognizes exactly the available subrules of each given rule.
It allows removal of the empty pattern and arbitrary further restrictions by
written conditions that respect all answers. -/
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

def included (t u : Expr V) : Claim V :=
  .any (.imp (answer (up t) head) (answer (up u) head))

theorem subsetAt (t u : Expr V) :
    Eval grammar ρ (included t u) ↔ Power.Sub (Rule.fromText (read ρ t)) (Rule.fromText (read ρ u)) := by
  apply forall_congr'
  intro x
  have h (v : Expr V) :
      Eval grammar (place ρ x) (answer (up v) head) ↔ (Rule.fromText (read ρ v)).Yes x := by
    apply (atAnswer _ _ _).trans
    rw [read_up]
    exact Iff.rfl
  exact imp_congr (h _) (h _)

def power (r : Rule) : Comparison.Unary V := included head (.lit r.text)

theorem powerAt (r : Rule) (s : Sign) :
    test grammar ρ (power r) s ↔ Power.subsets r (Rule.fromText s) := by
  apply (subsetAt _ _ _).trans
  change Power.Sub (Rule.fromText s) (Rule.fromText (signs.read r.text)) ↔ _
  rw [self_read,Rule.retrieve]
  exact Iff.rfl

theorem fullPower (r : Rule) : Extensional ρ (power r) ∧ Together (For ρ (power r)) (Power.subsets r) := by
  constructor
  · intro a b k h
    exact (powerAt _ _ _).mpr fun x g => (powerAt _ _ _).mp h x ((k x).mpr g)
  intro t
  apply (powerAt ρ _ _).trans
  rw [Rule.retrieve]

def inhabited : Comparison.Unary V := .ex (answer (up head) head)

theorem inhabitedAt (t : Sign) : test grammar ρ inhabited t ↔ AtLeastOne (Rule.fromText t) :=
  exists_congr fun _ => atAnswer _ _ _

theorem nonempty : Extensional ρ inhabited ∧ Together (For ρ inhabited) AtLeastOne := by
  constructor
  · intro a b h k
    exact (inhabitedAt _ _).mpr (someRespects _ _ h ((inhabitedAt _ _).mp k))
  intro r
  apply (inhabitedAt ρ r.text).trans
  rw [Rule.retrieve]

theorem separate {p q : Comparison.Unary V} (h : Extensional ρ p) (g : Extensional ρ q) :
    Extensional ρ (.both p q) ∧ Together (For ρ (.both p q)) (fun t => For ρ p t ∧ For ρ q t) :=
  ⟨fun _ _ k m => ⟨h _ _ k m.1,g _ _ k m.2⟩,fun _ => Iff.rfl⟩

theorem remaining (r : Rule) :
    ∃ p, Extensional ρ p ∧ Together (For ρ p) (fun t => Power.subsets r t ∧ ¬t.Same Rule.never) := by
  obtain ⟨k,v⟩ := fullPower ρ r
  obtain ⟨g,h⟩ := nonempty ρ
  exact ⟨_,(separate ρ k g).1,
    fun t => and_congr (v t) ((h t).trans (Power.positive _))⟩

end Patterns.Formulas

end ReasonProblem.Diagrams.Reflection
