import ReasonProblem.Diagrams.LineSeparation

/-! The explicit row of weak preferences satisfies every comparison law on the
full language for any stock with distinct assigned ratios in the unit interval.
-/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Interval
open Sign Space

namespace Line
open CollectionRatioSyntax Formation

variable {s x y : Sign} {f : Sign → Ratio}

theorem differentValues (d : Distinguish s (reading s f) x y) :
    ¬(atSign f x ≃ᵣ atSign f y) := by
  obtain ⟨p,q,a,b,k⟩ := d
  intro h
  have e := congruent h (Ratio.same (atSign f p)) (Ratio.same (atSign f q))
  exact k ⟨fun t => ⟨b,e.mp t.2⟩,fun t => ⟨a,e.mpr t.2⟩⟩

theorem lawful (g : Placement s f) : Lawful s (reading s f) := by
  refine ⟨fun _ _ _ k => k.1,?_,?_,?_,?_,distinguish g,?_,stable g⟩
  · intro p x y h
    exact (total (atSign f p) (atSign f x) (atSign f y)).imp
      (fun t => ⟨h,t⟩) (fun t => ⟨h.reverse,t⟩)
  · intro p x y q a b l m n
    have k := congruent (invariant f l) (invariant f m) (invariant f n)
    exact ⟨fun h => ⟨h.1.transfer l m n,k.mp h.2⟩,fun h => ⟨h.1.transfer l.rev m.rev n.rev,k.mpr h.2⟩⟩
  · intro p x y z a b h
    exact ⟨h,a.2.chain b.2⟩
  · intro p q x y _ a b h
    refine ⟨⟨h,average a.2 b.2⟩,?_⟩
    intro u
    exact ((strict f).mpr ⟨h,((strict f).mp ⟨a,u⟩).2.average b.2⟩).2
  intro x y
  exact ⟨fun h => ⟨h,center _ _⟩,fun h d => ((strict f).mpr
    ⟨h,towards (differentValues d)⟩).2⟩

end Line

end Interval

end ReasonProblem.Diagrams.Reflection
