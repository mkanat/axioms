import ReasonProblem.Diagrams.ThreeToFive

/-! Two reflected paths on the interval from the first individual to the
Collection of the other two. Every position contains all three individuals. An
auxiliary line separates the descriptions even in an arrangement where all of
their answers agree. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Interval
open Sign Space

namespace Axis

open Line CollectionRatioSyntax Formation
variable {s : Sign} (F : Axis s)

def inner (p : Path) := Path.placeAt F.A F.V p
def fixed := F.inner .center
def firstAt (p : Path) := F.inner (.left p.mirror)
def secondAt (p : Path) := F.inner (.right p)

theorem innerForm (p : Path) : Form s (F.inner p) := Path.formed F.formA F.formV p

theorem containsAll (p : Path) :
    Uses (F.inner p) F.a.val ∧ Uses (F.inner p) F.b.val ∧ Uses (F.inner p) F.c.val :=
  ⟨Path.both _ _ (.inl (.one _)),Path.both _ _ (.inr (.left _ (.one _))),
    Path.both _ _ (.inr (.right _ (.one _)))⟩

theorem endA (p : Path) : ¬Space.Same s F.A (F.inner p) :=
  fun e => F.distinct.1 (at_point.mp ((e.preserves _).mpr (F.containsAll p).2.1)).symm

theorem endV (p : Path) : ¬Space.Same s F.V (F.inner p) := by
  intro e
  have h : Uses F.V F.a.val := (e.preserves _).mpr (F.containsAll p).1
  exact (at_bracket.mp h).elim (fun k => F.distinct.1 (at_point.mp k))
    (fun k => F.distinct.2.1 (at_point.mp k))

theorem innerBuilt (p : Path) : Built s (F.inner p) := by
  have a : Built s F.A := .single (listed_iff.mpr F.a.property)
  induction p with
  | center =>
    exact joinBuilt a F.builtV fun e =>
      F.distinct.1 (at_point.mp ((e.preserves _).mpr (.left _ (.one _)))).symm
  | left p k => exact joinBuilt a k (F.endA p)
  | right p k => exact joinBuilt F.builtV k (F.endV p)

theorem oriented : atSign F.positions F.A <ᵣ atSign F.positions F.V := by
  obtain ⟨a,b,c⟩ := atStops F.distinct
  change stops _ _ _ _ <ᵣ mean (stops _ _ _ _) (stops _ _ _ _)
  rw [a,b,c]
  exact midAbove.then_le highAbove.le

theorem beforeFixed (p : Path) : atSign F.positions (F.firstAt p) <ᵣ atSign F.positions F.fixed := by
  unfold firstAt fixed inner
  rw [location,location]
  exact lower F.oriented _

theorem afterFixed (p : Path) : atSign F.positions F.fixed <ᵣ atSign F.positions (F.secondAt p) := by
  unfold secondAt fixed inner
  rw [location,location]
  exact higher F.oriented _

theorem permitted (p q : Path) : Ask s F.fixed (F.firstAt p) (F.secondAt q) :=
  ⟨F.innerForm _,F.innerForm _,F.innerForm _,
    notSame F.positions (fun t => (F.beforeFixed p).not_le t.1),
    notSame F.positions (fun t => (F.afterFixed q).not_le t.2),
    notSame F.positions (fun t => ((F.beforeFixed p).then_le (F.afterFixed q).le).not_le t.2),
    F.a.val,F.b.val,F.c.val,(F.containsAll _).1,(F.containsAll _).2.1,
      (F.containsAll _).2.2,F.distinct⟩

end Axis

end Interval

end ReasonProblem.Diagrams.Reflection
