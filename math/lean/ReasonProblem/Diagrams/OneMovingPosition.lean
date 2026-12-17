import ReasonProblem.Diagrams.DecidingWhichRuleToUse

/-! Use finite ratios to vary the assigned position of one of three
individuals. Every allowed value gives a lawful system on the whole stock. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Interval.Possibility
open Sign Space Line Formation CollectionRatioSyntax

variable {s : Sign} (F : Axis s) {a b c : Ratio}

def base (F : Axis s) :=
  assign (assign (Line.below lowMark) F.a.val Ratio.none) F.b.val Ratio.one

def put (F : Axis s) (v : Ratio) := assign (base F) F.c.val v

def position (F : Axis s) (x : Sign) (v : Ratio) := atSign (put F v) x

def Allowed (v : Ratio) := lowMark ≤ᵣ v ∧ v ≤ᵣ highMark

theorem place (u : Allowed c) : Supplies (put F c) := by
  have l := (belowSupplies lowMark).after (zeroFree _) Ratio.one_pos.le F.a.val
  have d {z : Ratio} (t : lowMark ≤ᵣ z) :=
    (aboveFree lowAbove t).after (fun k => (lowAbove.then_le t).not_le k.2) F.a.val
  have r := l.after (d (lowBelow.le.chain midBelow.le)) (Ratio.refl _) F.b.val
  have hc := u.2.then_lt highBelow
  exact r.after ((d u.1).after (fun t => hc.not_le t.1) F.b.val) hc.le F.c.val

theorem lawfulAt (u : Allowed c) : Lawful s (reading s (put F c)) :=
  lawful ((place F u).placed s)

theorem atA (v : Ratio) : position F F.A v = Ratio.none := by
  change put F v F.a.val = _
  unfold put base
  rw [atOther _ _ F.distinct.2.1,atOther _ _ F.distinct.1,atAssigned]

theorem atB (v : Ratio) : position F F.B v = Ratio.one := by
  change put F v F.b.val = _
  unfold put base
  rw [atOther _ _ F.distinct.2.2,atAssigned]

theorem atC (v : Ratio) : position F F.C v = v := atAssigned _ _ _

theorem atBase (x : Sign) : position F x middleMark = atSign F.positions x := rfl

theorem mixPoint (i : Sign) (a b : Ratio) :
    put F (mean a b) i ≃ᵣ mean (put F a i) (put F b i) := by
  rcases signs_generated.decide i F.c.val with rfl|e
  · unfold put
    rw [atAssigned,atAssigned,atAssigned]
    exact Ratio.same _
  unfold put
  rw [atOther _ _ e,atOther _ _ e,atOther _ _ e]
  exact (unchanged _).flip

end Interval.Possibility

end ReasonProblem.Diagrams.Reflection
