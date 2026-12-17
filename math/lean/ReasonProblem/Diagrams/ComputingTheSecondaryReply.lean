import ReasonProblem.Diagrams.WritingAtAnAddress

/-! The criterion for retaining the left quarter has a Boolean test on
finite ratios. The answer can be computed by the reader. -/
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

def smaller (a b : Ratio) := less (times a.num b.den) (times b.num a.den)
def equal (a b : Ratio) := Quantity.agrees (times a.num b.den) (times b.num a.den)

theorem strict (a b : Ratio) : smaller a b = true ↔ a <ᵣ b := less_iff _ _

theorem same (a b : Ratio) : equal a b = true ↔ a ≃ᵣ b :=
  (both_iff _ _).trans (and_congr (below_iff _ _) (below_iff _ _))

def check (f g : Trace) (a b : Ratio) :=
  (smaller (f a) (g a) && smaller (f b) (g b)) ||
    ((smaller (g a) (f a) && smaller (g b) (f b)) ||
    (equal (f a) (g a) && equal (f b) (g b)))

theorem works (f g : Trace) (a b : Ratio) : Signals (Uniform f g a b) (check f g a b) :=
  (one_iff _ _).trans
    (or_congr ((both_iff _ _).trans (and_congr (strict _ _) (strict _ _)))
      ((one_iff _ _).trans
        (or_congr ((both_iff _ _).trans (and_congr (strict _ _) (strict _ _)))
          ((both_iff _ _).trans (and_congr (same _ _) (same _ _))))))

variable {s : Sign} (F : Axis s) (n : Count) (d : Window) (b : Bool)

def secondary :=
  let u := writing n
  let e := d.advance b true
  check (position F (leftOf u)) (position F (rightOf u)) (atSign F.positions e.lo)
    (atSign F.positions e.hi)

def update := d.advance b (secondary F n d b)

theorem computed : Signals (Settles F (writing n) (d.advance b true)) (secondary F n d b) :=
  works _ _ _ _

theorem moves {r : Row} (h : Signals (r (writing n)) b) :
    Move F r n d (update F n d b) :=
  ⟨_,b,_,atWriting n,h,computed F n d b,rfl⟩

end Calculated

end Interval.Possibility

end ReasonProblem.Diagrams.Reflection
