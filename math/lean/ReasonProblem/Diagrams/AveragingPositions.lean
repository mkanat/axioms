import ReasonProblem.Diagrams.OneMovingPosition

/-! The values of every finite description, and sums of such values,
respect taking the mean of two assignments. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Interval.Possibility
open Sign Space Line Formation CollectionRatioSyntax

abbrev Trace := Ratio → Ratio

def Linear (f : Trace) := ∀ a b, f (mean a b) ≃ᵣ mean (f a) (f b)

variable {s : Sign} {f g : Trace} {a b c d : Ratio}

theorem constant (x : Ratio) : Linear (fun _ => x) := fun _ _ => (unchanged _).flip

theorem Linear.mid (l : Linear f) (r : Linear g) : Linear (fun u => mean (f u) (g u)) :=
  fun a b => (Formation.combine (l a b) (r a b)).link (Formation.exchange _ _ _ _)

theorem meanSum (a b c d : Ratio) :
    mean (a +ᵣ b) (c +ᵣ d) ≃ᵣ mean a c +ᵣ mean b d := by
  have l := (doubled (a +ᵣ b) (c +ᵣ d)).link (Ratio.four _ _ _ _)
  have r := ((doubled a c).add (doubled b d)).flip.link (Ratio.four _ _ _ _)
  have k := l.link r
  exact ⟨Formation.smaller k.1,Formation.smaller k.2⟩

theorem Linear.add (l : Linear f) (r : Linear g) : Linear (fun u => f u +ᵣ g u) :=
  fun a b => ((l a b).add (r a b)).link (meanSum _ _ _ _).flip

theorem linear (F : Axis s) : ∀ x, Linear (position F x)
  | .tip => constant _
  | .fork .tip i => mixPoint F i
  | .fork (.fork _ _) .tip => constant _
  | .fork (.fork _ _) (.fork x y) => (linear F x).mid (linear F y)

theorem rise (h : a <ᵣ b) (k : c ≤ᵣ d) : mean a c <ᵣ mean b d :=
  no_smaller ((doubled _ _).1.then_lt ((h.add k).then_le (doubled _ _).2))

theorem rises (h : a ≤ᵣ b) (k : c <ᵣ d) : mean a c <ᵣ mean b d :=
  no_smaller ((doubled _ _).1.then_lt ((h.add_lt k).then_le (doubled _ _).2))

theorem averageLe (h : a ≤ᵣ b) (k : c ≤ᵣ d) : mean a c ≤ᵣ mean b d :=
  Formation.smaller ((doubled _ _).1.chain ((h.add k).chain (doubled _ _).2))

theorem Linear.lower (l : Linear f) (r : Linear g) (h : f a <ᵣ g a) (k : f b ≤ᵣ g b) :
    f (mean a b) <ᵣ g (mean a b) :=
  (l a b).1.then_lt ((rise h k).then_le (r a b).2)

theorem Linear.upper (l : Linear f) (r : Linear g) (h : f a ≤ᵣ g a) (k : f b <ᵣ g b) :
    f (mean a b) <ᵣ g (mean a b) :=
  (l a b).1.then_lt ((rises h k).then_le (r a b).2)

theorem Linear.weak (l : Linear f) (r : Linear g) (h : f a ≤ᵣ g a) (k : f b ≤ᵣ g b) :
    f (mean a b) ≤ᵣ g (mean a b) :=
  (l a b).1.chain ((averageLe h k).chain (r a b).2)

end Interval.Possibility

end ReasonProblem.Diagrams.Reflection
