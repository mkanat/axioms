import ReasonProblem.Approximation.Product

/-! One positive lower reply suffices for every reciprocal request.
The value is independent of that choice. -/
namespace ReasonProblem.Measure.Name
open Current Script Instructions CollectionOrderSyntax CollectionRatioSyntax MeasureNotation
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

structure Positive (x : Name) where
  index : Count
  proved : Ratio.none <ᵣ x.lo index

theorem positive_iff (x : Name) : Nonempty (Positive x) ↔ zeroName <ₘ x :=
  ⟨fun ⟨p⟩ => ⟨zero,p.index,p.proved⟩,fun ⟨_,n,h⟩ => ⟨⟨n,h⟩⟩⟩

variable {x : Name}
namespace Positive
variable (p : Positive x)

def q := x.lo p.index
def precision (n : Count) := Ratio.scale n (p.q.den *ₙ p.q.den)
def bottomAt (k : Count) := Ratio.max p.q (x.lo k)

theorem bottom_le (i j : Count) : p.bottomAt i ≤ᵣ x.hi j :=
  Ratio.max_le (x.overlap _ _) (x.overlap _ _)

include p in
theorem high_pos (j : Count) : Ratio.none <ᵣ x.hi j :=
  p.proved.then_le (x.overlap _ _)

def interval (n : Count) : Band :=
  let k := p.precision n
  ⟨Ratio.swap (x.hi k),Ratio.swap (p.bottomAt k)⟩

theorem correct : Valid p.interval := by
  constructor
  · exact fun _ _ => Ratio.swap_reverses (p.proved.then_le (Ratio.max_lo _ _))
      (p.bottom_le _ _)
  intro n
  exact Ratio.swap_gap n p.proved (Ratio.max_lo _ _) (p.bottom_le _ _)
    ((x.narrow _).chain ((Ratio.max_hi _ _).add (Ratio.refl _)))

def reciprocal : Name :=
  let q := x.lower.after (value .num p.index)
  let i := scale (use .num) (multiply (den q) (den q))
  ⟨p.interval,both (swap (x.upper.after i)) (swap (larger q (x.lower.after i))),p.correct⟩

theorem identity : x *ₘ p.reciprocal ≃ₘ unitName := by
  constructor
  · intro i _
    let u := askFor x p.reciprocal i
    let k := p.precision u
    exact ((x.overlap u k).mul (Ratio.refl _)).chain (Ratio.inverse (p.high_pos k)).1
  intro _ i
  let u := askFor x p.reciprocal i
  let k := p.precision u
  have pos : Ratio.none <ᵣ p.bottomAt k := p.proved.then_le (Ratio.max_lo _ _)
  exact (Ratio.inverse pos).2.chain ((p.bottom_le k u).mul (Ratio.refl _))

end Positive

theorem inverse_unique {y u v : Name} (h : x ≃ₘ y)
    (k : x *ₘ u ≃ₘ unitName) (l : y *ₘ v ≃ₘ unitName) : u ≃ₘ v :=
  (mul_one _).flip.link (((same u).mul l.flip).link
    ((assoc_mul _ _ _).flip.link ((((flip_mul u y).link
      ((h.flip.mul (same u)).link k)).mul (same v)).link
        ((flip_mul _ _).link (mul_one _)))))

theorem Positive.independent {y : Name} (p : Positive x) (q : Positive y) (e : x ≃ₘ y) :
    p.reciprocal ≃ₘ q.reciprocal :=
  inverse_unique e p.identity q.identity

theorem divide (p : Positive x) (y : Name) : (y *ₘ p.reciprocal) *ₘ x ≃ₘ y :=
  (assoc_mul _ _ _).link (((same y).mul ((flip_mul _ _).link p.identity)).link (mul_one y))

end ReasonProblem.Measure.Name
