import ReasonProblem.Diagrams.TwoQuestionsPerStage

/-! Each endpoint is a legal Collection made from the two stationary
individuals. The moving position is never used to construct it. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Interval.Possibility
open Sign Space Line Formation CollectionRatioSyntax

variable {s x y : Sign} {F : Axis s}

structure Fixed (F : Axis s) (x : Sign) : Prop where
  legal : Built s x
  formed : Form s x
  constant : ∀ v, position F x v = atSign F.positions x

structure Mark (F : Axis s) (x : Sign) : Prop extends Fixed F x where
  uses : Uses x F.b.val
  allowed : Allowed (atSign F.positions x)

theorem Fixed.join (l : Fixed F x) (r : Fixed F y)
    (e : ¬(atSign F.positions x ≃ᵣ atSign F.positions y)) : Fixed F (bracket x y) :=
  ⟨.group l.legal r.legal (fun k => e (invariant _ (same_iff.mp k))),
    .joint l.formed r.formed,fun v => congrArg₂ mean (l.constant v) (r.constant v)⟩

theorem Mark.join (l : Mark F x) (r : Mark F y)
    (e : atSign F.positions x <ᵣ atSign F.positions y) : Mark F (bracket x y) :=
  ⟨l.toFixed.join r.toFixed (fun k => e.not_le k.2),.right _ r.uses,
    Span.allowed l.allowed r.allowed (.mix .first .last)⟩

theorem fixedA (F : Axis s) : Fixed F F.A :=
  ⟨.single (listed_iff.mpr F.a.property),F.formA,
    fun v => (atA F v).trans (atA F middleMark).symm⟩

theorem fixedB (F : Axis s) : Fixed F F.B :=
  ⟨.single (listed_iff.mpr F.b.property),F.formB,
    fun v => (atB F v).trans (atB F middleMark).symm⟩

theorem fixedM (F : Axis s) : Fixed F F.M :=
  (fixedA F).join (fixedB F) (fun h => Ratio.one_pos.not_le (by
    have k : atSign F.positions F.B ≤ᵣ atSign F.positions F.A := h.2
    have i : atSign F.positions F.A = Ratio.none := atA F middleMark
    have j : atSign F.positions F.B = Ratio.one := atB F middleMark
    rw [i,j] at k
    exact k))

theorem starts (F : Axis s) : Mark F (Window.start F).lo ∧ Mark F (Window.start F).hi ∧
    atSign F.positions (Window.start F).lo <ᵣ atSign F.positions (Window.start F).hi := by
  have a : atSign F.positions F.A = Ratio.none := atA F middleMark
  have b : atSign F.positions F.B = Ratio.one := atB F middleMark
  have c : atSign F.positions F.M = middleMark := congrArg₂ mean a b
  have l : atSign F.positions (Window.start F).lo = lowMark := congrArg₂ mean a c
  have r : atSign F.positions (Window.start F).hi = highMark := congrArg₂ mean b c
  have g := lowBelow.then_le highAbove.le
  have i : atSign F.positions F.A <ᵣ atSign F.positions F.M := by rw [a,c]; exact midAbove
  have j : atSign F.positions F.M <ᵣ atSign F.positions F.B := by rw [b,c]; exact midBelow
  have t : Uses F.M F.b.val := .right _ (.one _)
  refine ⟨⟨(fixedA F).join (fixedM F) (fun e => i.not_le e.2),.right _ t,?_⟩,
    ⟨(fixedB F).join (fixedM F) (fun e => j.not_le e.1),.right _ t,?_⟩,?_⟩
  · rw [l]
    exact ⟨Ratio.refl _,g.le⟩
  · rw [r]
    exact ⟨g.le,Ratio.refl _⟩
  rw [l,r]
  exact g

end Interval.Possibility

end ReasonProblem.Diagrams.Reflection
