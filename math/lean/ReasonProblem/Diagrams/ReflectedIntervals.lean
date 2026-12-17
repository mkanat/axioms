import ReasonProblem.Diagrams.PathPositions

/-! Two intervals on opposite sides of an individual, with equal endpoint sums.
The individual can directly compare any position from either interval to any
position from the other. -/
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

variable {x y a b c d m u v : Ratio}

theorem meanSum (x y u v : Ratio) : mean x y +ᵣ mean u v ≃ᵣ mean (x +ᵣ u) (y +ᵣ v) :=
  (Ratio.right_mul _ _ _).flip.link ((Ratio.same _).mul (Ratio.four x y u v))

theorem together (h : x +ᵣ a ≃ᵣ u) (k : y +ᵣ b ≃ᵣ u) :
    mean x y +ᵣ mean a b ≃ᵣ u :=
  (meanSum _ _ _ _).link ((Formation.combine h k).link (unchanged u))

theorem mirrored (l : a +ᵣ c ≃ᵣ u) (r : b +ᵣ d ≃ᵣ u) (p : Path) :
    position a b p +ᵣ position c d p ≃ᵣ u := by
  induction p with
  | center => exact together l r
  | left _ k => exact together l k
  | right _ k => exact together r k

theorem displays (h : x +ᵣ v ≃ᵣ m +ᵣ m) (k : m <ᵣ v) (j : m <ᵣ y) {t : Response}
    (d : Ordered v y t) :
    match t with
    | .left => Favors m x y
    | .right => Favors m y x
    | .tie => Prefers m x y ∧ Prefers m y x := by
  have u : x <ᵣ m := Ratio.Lt.of_not_le fun e => (e.add_lt k).not_le h.1
  have g := u.then_le j.le
  cases t with
  | left => exact .inl ⟨g,h.2.then_lt ((Ratio.refl _).add_lt d)⟩
  | right => exact .inr ⟨g,(Ratio.flip_add _ _).1.then_lt
      (((Ratio.refl _).add_lt d).then_le h.1)⟩
  | tie =>
    have e := ((Ratio.same x).add (show v ≃ᵣ y from d)).flip.link h
    exact ⟨prefer (fun _ => e.2) (fun _ => e.1),
      prefer (fun _ => e.2.chain (Ratio.flip_add _ _).1)
        (fun _ => (Ratio.flip_add _ _).1.chain e.1)⟩

end Line

end Interval

end ReasonProblem.Diagrams.Reflection
