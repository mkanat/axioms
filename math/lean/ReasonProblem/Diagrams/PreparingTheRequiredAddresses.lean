import ReasonProblem.Diagrams.TabulatingProvisionalBits

/-! List the addresses needed for any record up to a given
bound. Agreement of two trial files at the indicated questions suffices
for agreement of the two bit patterns up to that bound. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Interval.Possibility.Approximate
open Sign Space Line Formation CollectionRatioSyntax
open Quantity CollectionOrderSyntax SetProof Completion Revision

variable {s : Sign} {F : Axis s} {n : Count} {b c d : Sign} {a : Record}

def stage (z : Count × Sign) := (next z.1,fork (Calculated.writing z.1) z.2)
def prefixAt := Attach.iterate (zero,tip) stage
def requests (n : Count) := (prefixAt n).2

theorem addresses : ∀ n, (prefixAt n).1 = n ∧ ∀ u, Listed (requests n) u ↔ u.label <ₙ n := by
  apply Attach.every
  · exact ⟨rfl,fun u => ⟨fun k => (initially u k).elim,fun t => (not_lt_zero _ t).elim⟩⟩
  rintro n ⟨e,k⟩
  refine ⟨congrArg next e,fun u => ?_⟩
  change Listed (fork (Calculated.writing (prefixAt n).1) (requests n)) u ↔ _
  rw [e]
  apply Patterns.listed.trans
  constructor
  · rintro (rfl|t)
    · rw [Calculated.atWriting]
      exact before _
    exact lt_next.mpr ((k u).mp t).le
  intro t
  exact (lt_next.mp t).cases.imp
    (fun g => Sign.exact_label _ _ (g.trans (Calculated.atWriting n).symm)) (k u).mpr

def prepare (n : Count) (H : Sign → Sign) (b : Sign) := protect plan H (requests n) b

theorem prepared (n : Count) {H : Sign → Sign} (g : ∀ b, Grows b (H b)) (b : Sign) :
    let d := prepare n H b
    Grows b d ∧ ∀ u, Grows d u → Grows u (H d) → Before (provisional d) (provisional u) n := by
  obtain ⟨l,k⟩ := protectAll plan g (requests n) b
  refine ⟨l,fun u m r i t => ?_⟩
  have w := k u m r i (((addresses n).2 i).mpr t)
  exact ⟨fun a => w.symm.trans a,fun a => w.trans a⟩

end Interval.Possibility.Approximate

end ReasonProblem.Diagrams.Reflection
