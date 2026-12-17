import ReasonProblem.Diagrams.FiniteTolerance

/-! Calculate a ratio from a description by averaging at every bracket. The
values at malformed writings are immaterial. Equivalent descriptions always
receive equal values. -/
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

def atSign (f : Sign → Ratio) : Sign → Ratio
  | tip => Ratio.none
  | fork tip i => f i
  | fork (fork _ _) tip => Ratio.none
  | fork (fork _ _) (fork x y) => mean (atSign f x) (atSign f y)

variable {s x y z p : Sign} (f : Sign → Ratio)

theorem placed (i : Sign) : atSign f (point i) = f i := rfl
theorem midway (a b : Sign) :
    atSign f (bracket a b) = mean (atSign f a) (atSign f b) := rfl

theorem invariant (e : Space.Same s x y) : atSign f x ≃ᵣ atSign f y := by
  induction e with
  | self => exact Ratio.same _
  | rev _ k => exact k.flip
  | chain _ _ a b => exact a.link b
  | joint _ _ a b => exact Formation.combine a b
  | swap => exact Formation.swap _ _
  | exchange => exact Formation.exchange _ _ _ _
  | repeatAt => exact Formation.unchanged _

def reading (s : Sign) (f : Sign → Ratio) : Row
  | fork p (fork x y) => Ask s p x y ∧ Prefers (atSign f p) (atSign f x) (atSign f y)
  | _ => False

theorem reads : Weak (reading s f) p x y ↔
    Ask s p x y ∧ Prefers (atSign f p) (atSign f x) (atSign f y) := Iff.rfl

theorem strict : Strict (reading s f) p x y ↔
    Ask s p x y ∧ Favors (atSign f p) (atSign f x) (atSign f y) := by
  constructor
  · rintro ⟨⟨h,_⟩,n⟩
    exact ⟨h,(decided _ _ _).resolve_right fun k => n ⟨h.reverse,k⟩⟩
  rintro ⟨h,m⟩
  exact ⟨⟨h,m.weak⟩,fun k => k.2 m⟩

theorem belowUnit (bound : ∀ i, Listed s i → f i ≤ᵣ Ratio.one) (h : Form s x) :
    atSign f x ≤ᵣ Ratio.one := by
  induction h with
  | single g => exact bound _ g
  | joint _ _ l r => exact aboveMean (l.add r)

end Line

end Interval

end ReasonProblem.Diagrams.Reflection
