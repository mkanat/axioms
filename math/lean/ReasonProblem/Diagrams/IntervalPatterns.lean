import ReasonProblem.Diagrams.TwoPositions

/-! A path of finitely many binary instructions starts at the middle. It can
have further left or right instructions on the outside. Reflecting a path
interchanges the two instructions everywhere. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Interval
open Sign Space

inductive Path where
  | center
  | left (p : Path)
  | right (p : Path)

namespace Path

def mirror : Path → Path
  | center => center
  | left p => right p.mirror
  | right p => left p.mirror

theorem twice (p : Path) : p.mirror.mirror = p := by
  induction p with
  | center => rfl
  | left _ k => exact congrArg left k
  | right _ k => exact congrArg right k

def placeAt (x y : Sign) : Path → Sign
  | center => bracket x y
  | left p => bracket x (placeAt x y p)
  | right p => bracket y (placeAt x y p)

variable {s x y : Sign} (hx : Form s x) (hy : Form s y)

theorem both (i : Sign) (p : Path) (h : Uses x i ∨ Uses y i) :
    Uses (placeAt x y p) i := by
  induction p with
  | center => exact at_bracket.mpr h
  | left _ k | right _ k => exact .right _ k

include hx hy

theorem formed (p : Path) : Form s (placeAt x y p) := by
  induction p with
  | center => exact .joint hx hy
  | left _ k => exact .joint hx k
  | right _ k => exact .joint hy k

theorem reflected (p : Path) :
    Space.Same s (bracket (placeAt x y p) (placeAt x y p.mirror)) (bracket x y) := by
  induction p with
  | center => exact .repeatAt (.joint hx hy)
  | left p h =>
    exact (.chain (.exchange hx (formed hx hy p) hy (formed hx hy p.mirror))
      (.chain (.joint (.self (.joint hx hy)) h) (.repeatAt (.joint hx hy))))
  | right p h =>
    exact (.chain (.exchange hy (formed hx hy p) hx (formed hx hy p.mirror))
      (.chain (.joint (.swap hy hx) h) (.repeatAt (.joint hx hy))))

end Path

structure Axis (s : Sign) where
  a : Label s
  b : Label s
  c : Label s
  distinct : Different a.val b.val c.val

namespace Axis

variable {s : Sign} (F : Axis s)

def A := point F.a.val
def B := point F.b.val
def C := point F.c.val
def M := bracket F.A F.B
def U := bracket F.A F.C
def V := bracket F.B F.C
def mark (p : Path) := Path.placeAt F.A F.B p

theorem formA : Form s F.A := .single F.a.property
theorem formB : Form s F.B := .single F.b.property
theorem formC : Form s F.C := .single F.c.property
theorem formU : Form s F.U := .joint F.formA F.formC
theorem formV : Form s F.V := .joint F.formB F.formC
theorem formM : Form s F.M := .joint F.formA F.formB
theorem formMark (p : Path) : Form s (F.mark p) := Path.formed F.formA F.formB p

end Axis

end Interval

end ReasonProblem.Diagrams.Reflection
