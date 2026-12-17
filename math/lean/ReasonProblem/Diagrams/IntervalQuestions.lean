import ReasonProblem.Diagrams.IntervalPatterns

/-! Every description on the two endpoints is permitted as a subject against
these two alternatives. At most one additional individual is required. Each
position used to encode a path is a legal formation. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Interval
open Sign Space

namespace Axis

variable {s x y : Sign} {F : Axis s}

structure On (F : Axis s) (t : Sign) : Prop where
  form : Form s t
  endUse : Uses t F.a.val ∨ Uses t F.b.val
  noC : ¬Uses t F.c.val

theorem On.group (p : F.On x) (q : F.On y) : F.On (bracket x y) :=
  ⟨.joint p.form q.form,p.endUse.imp (Uses.left _) (Uses.left _),
    fun t => (at_bracket.mp t).elim p.noC q.noC⟩

theorem On.ask (h : F.On x) : Ask s x F.U F.V := by
  obtain ⟨ab,ac,bc⟩ := F.distinct
  refine ⟨h.form,F.formU,F.formV,?_,?_,?_,?_⟩
  · exact fun e => h.noC ((e.preserves _).mpr (.right _ (.one _)))
  · exact fun e => h.noC ((e.preserves _).mpr (.right _ (.one _)))
  · intro e
    have g : Uses F.V F.a.val := (e.preserves _).mp (.left _ (.one _))
    exact (at_bracket.mp g).elim (fun z => ab (at_point.mp z)) (fun z => ac (at_point.mp z))
  rcases h.endUse with k|k
  · exact ⟨_,_,_,k,.right _ (.one _),.left _ (.one _),ac,ab,bc.symm⟩
  exact ⟨_,_,_,k,.left _ (.one _),.right _ (.one _),ab.symm,bc,ac⟩

theorem joinBuilt (a : Built s x) (b : Built s y) (h : ¬Space.Same s x y) :
    Built s (bracket x y) := .group a b fun k => h (same_iff.mp k)

theorem pairBuilt {a b : Label s} (h : a.val ≠ b.val) :
    Built s (bracket (point a.val) (point b.val)) :=
  joinBuilt (.single (listed_iff.mpr a.property)) (.single (listed_iff.mpr b.property))
    (fun k => h k.individuals)

variable (F)

theorem onA : F.On F.A :=
  ⟨F.formA,.inl (.one _),fun h => F.distinct.2.1 (at_point.mp h).symm⟩
theorem onB : F.On F.B :=
  ⟨F.formB,.inr (.one _),fun h => F.distinct.2.2 (at_point.mp h).symm⟩
theorem onM : F.On F.M := F.onA.group F.onB

theorem onMark (p : Path) : F.On (F.mark p) := by
  induction p with
  | center => exact F.onM
  | left _ k => exact F.onA.group k
  | right _ k => exact F.onB.group k

theorem builtU : Built s F.U := pairBuilt F.distinct.2.1
theorem builtV : Built s F.V := pairBuilt F.distinct.2.2
theorem builtM : Built s F.M := pairBuilt F.distinct.1

theorem builtMark (p : Path) : Built s (F.mark p) := by
  induction p with
  | center => exact F.builtM
  | left p k =>
    apply joinBuilt (.single (listed_iff.mpr F.a.property)) k
    have h : Uses (F.mark p) F.b.val := Path.both _ _ (.inr (.one _))
    exact fun e => F.distinct.1 (at_point.mp ((e.preserves _).mpr h)).symm
  | right p k =>
    apply joinBuilt (.single (listed_iff.mpr F.b.property)) k
    have h : Uses (F.mark p) F.a.val := Path.both _ _ (.inl (.one _))
    exact fun e => F.distinct.1 (at_point.mp ((e.preserves _).mpr h))

end Axis

end Interval

end ReasonProblem.Diagrams.Reflection
