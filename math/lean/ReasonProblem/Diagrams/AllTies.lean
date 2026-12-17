import ReasonProblem.Diagrams.ForcedMatches

/-! Changing the places assigned to the same three individuals makes every one
of the direct comparisons at the fixed subject a tie. The law of Balance still
makes the matches necessary in every arrangement. -/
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

def collapsed := stops F.b.val F.c.val F.a.val

theorem flat (p : Path) : atSign F.collapsed (F.inner p) ≃ᵣ middleMark := by
  have d : Different F.b.val F.c.val F.a.val :=
    ⟨F.distinct.2.2,F.distinct.1.symm,F.distinct.2.1.symm⟩
  have h := atStops d
  have a : atSign F.collapsed F.A = middleMark := h.2.2
  have v : atSign F.collapsed F.V = middleMark := congrArg₂ mean h.1 h.2.1
  unfold inner
  rw [location,a,v]
  induction p with
  | center => exact unchanged _
  | left _ k | right _ k => exact (Formation.combine (Ratio.same _) k).link (unchanged _)

theorem allTies :
    ∃ r, Lawful s r ∧ ∀ p q, answers r F.fixed (F.firstAt p) (F.secondAt q) .tie := by
  have k : Placement s F.collapsed := (reserved _ _ _).1.placed s
  refine ⟨_,lawful k,?_⟩
  intro p q
  have h : atSign F.collapsed (F.firstAt p) ≃ᵣ atSign F.collapsed (F.secondAt q) :=
    (F.flat _).link (F.flat _).flip
  exact ⟨⟨F.permitted p q,fun w => w.distinct h.flip⟩,
    ⟨(F.permitted p q).reverse,fun w => w.distinct h⟩⟩

theorem classified (p q : Path) (t : Response) :
    (∀ r, Lawful s r → answers r F.fixed (F.firstAt p) (F.secondAt q) t) ↔
    p = q ∧ t = .tie := by
  refine ⟨fun k => ?_,?_⟩
  · obtain ⟨r,l,w⟩ := F.allTies
    have e := singleAnswer (k r l) (w p q)
    exact ⟨(F.forcedExactly p q).mp (e ▸ k),e⟩
  rintro ⟨rfl,rfl⟩ r l
  exact F.forced p l

end Axis

end Interval

end ReasonProblem.Diagrams.Reflection
