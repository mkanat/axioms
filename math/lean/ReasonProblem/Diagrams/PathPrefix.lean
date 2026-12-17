import ReasonProblem.Diagrams.AllTies

/-! Common prefixes preserve comparisons. For either side of the direct
comparison one more instruction suffices to avoid a designated description for
every continuation. The decision uses only the order of finite ratios. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Interval
open Sign Space

namespace Path

def append : Path → Path → Path
  | .center, q => q
  | .left p, q => .left (append p q)
  | .right p, q => .right (append p q)

theorem appendTwice (p q v : Path) :
    (p.append q).append v = p.append (q.append v) := by
  induction p with
  | center => rfl
  | left _ k => exact congrArg left k
  | right _ k => exact congrArg right k

theorem ofCenter (p : Path) : p.append .center = p := by
  induction p with
  | center => rfl
  | left _ k => exact congrArg left k
  | right _ k => exact congrArg right k

theorem mirrorAppend (p q : Path) :
    (p.append q).mirror = p.mirror.append q.mirror := by
  induction p with
  | center => rfl
  | left _ k => exact congrArg right k
  | right _ k => exact congrArg left k

theorem common (p q v : Path) : Axis.compare (p.append q) (p.append v) = Axis.compare q v := by
  induction p with
  | center => rfl
  | left _ k | right _ k => exact k

theorem leftFirst (p q : Path) : Axis.compare (p.append (.left q)) p = .left := by
  induction p with
  | center => rfl
  | left _ k | right _ k => exact k

theorem rightFirst (p q : Path) : Axis.compare p (p.append (.right q)) = .left := by
  induction p with
  | center => rfl
  | left _ k | right _ k => exact k

end Path

namespace Axis
open Line CollectionRatioSyntax
variable {s : Sign} (F : Axis s)

theorem stepSecond {p q : Path} (e : compare p q = .left) :
    atSign F.positions (F.secondAt p) <ᵣ atSign F.positions (F.secondAt q) := by
  have k := F.orderedSecond p q
  rw [e] at k
  exact k

theorem stepFirst {p q : Path} (e : compare p q = .left) :
    atSign F.positions (F.firstAt q) <ᵣ atSign F.positions (F.firstAt p) :=
  Ratio.Lt.of_not_le fun h => (h.add_lt (F.stepSecond e)).not_le
    ((F.pairSum q).1.chain (F.pairSum p).2)

def Skips (s : Sign) (t : Sign) (u : Path → Sign) (p : Path) :=
  ∀ q, ¬Space.Same s t (u (p.append q))

theorem skipFirst (t : Sign) (p : Path) :
    ∃ w, Skips s t F.firstAt (p.append w) := by
  rcases Ratio.trichotomy (atSign F.positions t) (atSign F.positions (F.firstAt p)) with h|h
  · refine ⟨.left .center,fun q => ?_⟩
    rw [Path.appendTwice]
    exact notSame F.positions fun e => (h.then_le (F.stepFirst (p.leftFirst q)).le).not_le e.2
  refine ⟨.right .center,fun q => ?_⟩
  rw [Path.appendTwice]
  exact notSame F.positions fun e => ((F.stepFirst (p.rightFirst q)).then_le h).not_le e.1

theorem skipSecond (t : Sign) (p : Path) :
    ∃ w, Skips s t F.secondAt (p.append w) := by
  rcases Ratio.trichotomy (atSign F.positions t) (atSign F.positions (F.secondAt p)) with h|h
  · refine ⟨.right .center,fun q => ?_⟩
    rw [Path.appendTwice]
    exact notSame F.positions fun e => (h.then_le (F.stepSecond (p.rightFirst q)).le).not_le e.2
  refine ⟨.left .center,fun q => ?_⟩
  rw [Path.appendTwice]
  exact notSame F.positions fun e => ((F.stepSecond (p.leftFirst q)).then_le h).not_le e.1

end Axis

end Interval

end ReasonProblem.Diagrams.Reflection
