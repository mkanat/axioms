import ReasonProblem.Diagrams.RewritingAllThePremises

/-! Prefix the old proof with a deduction of its old assumptions from the new
ones. The Boolean result is preserved for every target and every input,
including invalid proof writings. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.PartialImages
open Check Completion Coding FiniteProof SetLanguage

open Henkin Sign
variable {V : Type} {s : Block V}

variable {l r : Format}

def prefixTree (d : Ready r) (t : Sign) : Sign :=
  node .pass (closed d.before) (write d.tree (notationAt .nil)) t tip

theorem prefixResult (d : Ready r) (p : Statement) (t : Sign) :
    accepts .nil d.after p (prefixTree d t) = accepts .nil d.before p t := by
  obtain ⟨_,e⟩ := returns (written .nil d.tree)
  unfold accepts prefixTree closed
  rw [atNode]
  dsimp only [step]
  rw [parsed]
  dsimp only [Option.bind]
  rw [e]
  cases run t Empty .nil d.before p <;> rfl

namespace Rewrite
variable (c : Rewrite l r)

def translate : Sign → Sign
  | tip => tip
  | fork u t =>
    match c.process u with
    | none => tip
    | some d => fork d.marks (prefixTree d t)

theorem acceptsSame (p : Statement) (w : Sign) :
    acceptsFrom (source r) p (c.translate w) = acceptsFrom (source l) p w := by
  cases w with
  | tip => rfl
  | fork u t =>
    rw [translate,acceptsFrom,← c.before]
    cases c.process u with
    | none => rfl
    | some d =>
      change acceptsFrom (source r) p (fork d.marks (prefixTree d t)) = accepts .nil d.before p t
      rw [acceptsFrom,d.valid]
      exact prefixResult d p t

theorem preserves (u w : Sign) :
    check (source r) u (c.translate w) = check (source l) u w := by
  unfold check
  cases parse .nil u with
  | none => rfl
  | some p => exact c.acceptsSame p w

end Rewrite

end SetProof.PartialImages

end ReasonProblem.Diagrams.Reflection
