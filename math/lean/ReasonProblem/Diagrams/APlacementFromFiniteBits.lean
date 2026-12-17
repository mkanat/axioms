import ReasonProblem.Diagrams.ARecordOfPatternBits

/-! Compute a lawful rational placement from a finite record of bits.
Every question whose bound has been met already has its final answer. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Interval.Possibility
open Sign Space Line Formation CollectionRatioSyntax

namespace Calculated
open Quantity CollectionOrderSyntax

open Selection
variable {s p x y : Sign} (F : Axis s) {r : Row} {n k : Count}

def run (k n : Count) :=
  Attach.iterate (zero,Window.start F) (fun z => (next z.1,update F z.1 z.2 (member z.1 k))) n

theorem atStage (k : Count) : ∀ n, Follows r n k →
    (run F k n).1 = n ∧ Stage F r n (run F k n).2 := by
  apply Attach.every
  · exact fun _ => ⟨rfl,.base⟩
  intro i t h
  obtain ⟨a,b⟩ := t (h.earlier (le_next _))
  refine ⟨congrArg next a,?_⟩
  change Stage F r (next i)
    (update F (run F k i).1 (run F k i).2 (member (run F k i).1 k))
  rw [a]
  exact b.step (moves _ _ _ _ (h i (before i)))

def assigned (n k : Count) := atSign F.positions (run F k n).2.lo

theorem placement (a : Follows r n k) : Allowed (assigned F n k) :=
  (atStage F k n a).2.ready.low.allowed

theorem agrees (h : Follows r n k) (m : byThen p x y ≤ₙ n) :
    Lawful s (reading s (put F (assigned F n k))) ∧
    (Weak (answers F r) p x y ↔ Weak (reading s (put F (assigned F n k))) p x y) ∧
    (Weak (answers F r) p y x ↔ Weak (reading s (put F (assigned F n k))) p y x) :=
  ⟨lawfulAt F (placement F h),onTime (atStage F _ _ h).2 m .first⟩

def firstWins (a b c : Ratio) :=
  (smaller b c && smaller (a +ᵣ a) (b +ᵣ c)) ||
  (smaller c b && smaller (b +ᵣ c) (a +ᵣ a))

theorem firstWinsAt (a b c : Ratio) : firstWins a b c = true ↔ Favors a b c :=
  (one_iff _ _).trans (or_congr ((both_iff _ _).trans (and_congr (strict _ _) (strict _ _)))
    ((both_iff _ _).trans (and_congr (strict _ _) (strict _ _))))

def decide (n k : Count) (p x y : Sign) :=
  let v := assigned F n k
  !(firstWins (position F p v) (position F y v) (position F x v))

theorem decides (h : Follows r n k) (m : byThen p x y ≤ₙ n) (a : Ask s p x y) :
    decide F n k p x y = true ↔ Weak (answers F r) p x y := by
  apply Iff.trans _ (agrees F h m).2.1.symm
  apply (negate_iff _).trans
  apply (not_congr (firstWinsAt _ _ _)).trans
  exact ⟨fun t => ⟨a,t⟩,And.right⟩

end Calculated

end Interval.Possibility

end ReasonProblem.Diagrams.Reflection
