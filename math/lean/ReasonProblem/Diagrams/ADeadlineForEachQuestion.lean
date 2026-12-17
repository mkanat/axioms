import ReasonProblem.Diagrams.WhenAnOrderIsSettled

/-! An explicit finite amount of the pattern suffices to give both
answers to any ordered comparison. The bound only depends on the three
written descriptions. -/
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

variable {s p x y : Sign} {F : Axis s} {r : Row} {n : Count} {d : Window} {c v : Ratio}

def due (p x y : Sign) :=
  plus (plus (deadline x y) (deadline (bracket p p) (bracket x y)))
    (plus (deadline y x) (deadline (bracket x y) (bracket p p)))

def byThen (p x y : Sign) := plus (due p x y) (due p y x)

theorem samePreference (h : Stage F r n d) (m : due p x y ≤ₙ n)
    (a : d.In F c) (b : d.In F v) : Pref F p x y c ↔ Pref F p x y v := by
  have l := (le_sum _ _).chain m
  have k := (le_sum_right _ _).chain m
  have o := orderAt h ((le_sum _ _).chain l) a b
  have t := sumAt h ((le_sum_right _ _).chain l) a b
  have q := orderAt h ((le_sum _ _).chain k) a b
  have u := sumAt h ((le_sum_right _ _).chain k) a b
  exact or_congr (and_congr o t) (and_congr q u)

theorem known (h : Stage F r n d) (m : due p y x ≤ₙ n) (a : d.In F c) :
    Weak (answers F r) p x y ↔ Weak (reading s (put F c)) p x y := by
  apply atQuestion.trans
  have k : ∀ v, d.In F v →
      (Weak (reading s (put F c)) p x y ↔ Weak (reading s (put F v)) p x y) :=
    fun _ b => and_congr Iff.rfl (not_congr (samePreference h m a b))
  constructor
  · intro z
    obtain ⟨_,_,g,t⟩ := (z.both (h.lasts k)).exampleAt
    exact t.mpr g
  exact fun u => h.lasts fun _ t => (k _ t).mp u

theorem onTime (h : Stage F r n d) (m : byThen p x y ≤ₙ n) (a : d.In F c) :
    (Weak (answers F r) p x y ↔ Weak (reading s (put F c)) p x y) ∧
    (Weak (answers F r) p y x ↔ Weak (reading s (put F c)) p y x) :=
  ⟨known h ((le_sum_right _ _).chain m) a,known h ((le_sum _ _).chain m) a⟩

end Calculated

end Interval.Possibility

end ReasonProblem.Diagrams.Reflection
