import ReasonProblem.Diagrams.SettlingAnOrder

/-! The state of the reader consists of two finite descriptions. A
positive answer retains the left side. All updates are explicit brackets. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Interval.Possibility
open Sign Space Line Formation CollectionRatioSyntax

variable {s : Sign}

structure Window where
  lo : Sign
  hi : Sign

namespace Window

def start (F : Axis s) : Window := ⟨bracket F.A F.M,bracket F.B F.M⟩

def mid (d : Window) := bracket d.lo d.hi

def half (d : Window) : Bool → Window
  | true => ⟨d.lo,d.mid⟩
  | false => ⟨d.mid,d.hi⟩

def inner (d : Window) : Window := ⟨(d.half true).mid,(d.half false).mid⟩

def outer (d : Window) (k : Bool) := (d.half k).half k

def select (d : Window) (b : Bool) := (d.half b).inner

def advance (d : Window) (b k : Bool) := (d.select b).outer k

def In (d : Window) (F : Axis s) (v : Ratio) :=
  Span (atSign F.positions d.lo) (atSign F.positions d.hi) v

def Part (F : Axis s) (d e : Window) := ∀ v, e.In F v → d.In F v

variable {F : Axis s} {d e a : Window} {v : Ratio}

theorem Part.refl (F : Axis s) (d : Window) : Part F d d := fun _ => id
theorem Part.trans (h : Part F d e) (k : Part F e a) : Part F d a :=
  fun v t => h v (k v t)

theorem midIn (d : Window) (F : Axis s) : d.In F (atSign F.positions d.mid) :=
  .mix .first .last

theorem halfPart (F : Axis s) (d : Window) (b : Bool) : Part F d (d.half b) := by
  cases b
  · exact fun _ => Span.nested (d.midIn F) .last
  exact fun _ => Span.nested .first (d.midIn F)

theorem innerPart (F : Axis s) (d : Window) : Part F d d.inner :=
  fun _ => Span.nested ((halfPart F d true) _ ((d.half true).midIn F))
    ((halfPart F d false) _ ((d.half false).midIn F))

theorem outerPart (F : Axis s) (d : Window) (k : Bool) : Part F d (d.outer k) :=
  (halfPart F d k).trans (halfPart F _ k)

theorem advancePart (F : Axis s) (d : Window) (b k : Bool) : Part F d (d.advance b k) :=
  (halfPart F d b).trans ((innerPart F _).trans (outerPart F _ k))

end Window

end Interval.Possibility

end ReasonProblem.Diagrams.Reflection
