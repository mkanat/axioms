import ReasonProblem.Diagrams.ExtendComparison

/-! Every prescribed finite list of unary formulas fits into a single
comparison. The starting formula can be any earlier comparison. A finite list
of written families can therefore be handled by one formula with a writing
input. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace FiniteProof
open Sign

namespace Comparison

variable {V : Type}

inductive Menu (V : Type) where
  | empty
  | add (p : Unary V) (m : Menu V)

namespace Menu

def Has (p : Unary V) : Menu V → Prop
  | .empty => False
  | .add q m => p = q ∨ Has p m

def putIn (base : Binary V) : Menu V → Binary V
  | .empty => base
  | .add p m => insert (putIn base m) p

variable (b : Book) (ρ : Env V) (base : Binary V)

theorem kept (m : Menu V) : Includes b ρ base (putIn base m) := by
  induction m with
  | empty => exact fun c => ⟨c,fun _ => Iff.rfl⟩
  | add p m h =>
    intro c
    obtain ⟨i,k⟩ := h c
    exact ⟨older i,fun x => (k x).trans (preserved b ρ _ _ _ x).symm⟩

theorem coversAll {p : Unary V} {m : Menu V} (h : Has p m) :
    ∃ c, ∀ x, run b ρ (putIn base m) c x ↔ test b ρ p x := by
  induction m with
  | empty => exact False.elim h
  | add q m k =>
    rcases h with rfl|h
    · exact ⟨tip,here _ _ _ _⟩
    obtain ⟨c,j⟩ := k h
    exact ⟨older c,fun x => (preserved b ρ _ _ _ x).trans (j x)⟩

def questions : Menu V → Menu V
  | .empty => .empty
  | .add p m => .add (Patterns.Formulas.probes p) m.questions

theorem asked {p : Unary V} {m : Menu V} (h : Has p m) :
    Has (Patterns.Formulas.probes p) m.questions := by
  induction m with
  | empty => exact False.elim h
  | add _ _ k => exact Or.imp (congrArg Patterns.Formulas.probes) k h

open Patterns Patterns.Formulas

theorem finiteFamilies (m : Menu V) :
    Includes Space.grammar ρ base (putIn base m.questions) ∧
    ∀ p, Has p m → Extensional ρ p →
      ∃ c, ∀ x, run Space.grammar ρ (putIn base m.questions) c x ↔
        Meets (For ρ p) (For ρ (Patterns.Formulas.singleton x)) := by
  refine ⟨kept _ _ _ _,?_⟩
  intro p h e
  obtain ⟨c,k⟩ := coversAll Space.grammar ρ base (asked h)
  exact ⟨c,fun x => (k x).trans (probesAt ρ e x)⟩

end Menu

end Comparison

end FiniteProof

end ReasonProblem.Diagrams.Reflection
