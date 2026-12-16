import ReasonProblem.Approximation.Sum

/-! Error budgets depend on proved bounds, themselves obtained by a
request to each operand. -/
namespace ReasonProblem.Ratio
open Current Quantity CollectionOrderSyntax CollectionRatioSyntax

theorem product_error {a b c d : Ratio} (n r : Count) (size : b +ᵣ c ≤ᵣ whole (next r))
    (h : a ≤ᵣ b +ᵣ eps (scale n r)) (k : c ≤ᵣ d +ᵣ eps (scale n r)) :
    a *ᵣ c ≤ᵣ b *ᵣ d +ᵣ eps n := by
  let e := eps (scale n r)
  have t : a *ᵣ c ≤ᵣ b *ᵣ d +ᵣ b *ᵣ e +ᵣ c *ᵣ e :=
    (h.mul (refl c)).chain ((left_mul _ _ _).1.chain
      ((((refl b).mul k).chain (right_mul _ _ _).1).add (flip_mul _ _).1))
  exact t.chain ((assoc_add _ _ _).1.chain
    ((refl _).add ((left_mul _ _ _).2.chain (scale_safe n r size))))

end ReasonProblem.Ratio

namespace ReasonProblem.Measure.Name
open Current Script Instructions CollectionOrderSyntax CollectionRatioSyntax MeasureNotation

def askFor (x y : Name) (n : Count) := Ratio.scale n (x.bound +ₙ y.bound)

def boundCode (x : Name) : Makes .num (fun _ => x.bound) :=
  more (num (x.upper.after (value .num zero)))

def productBand (x y : Name) (n : Count) : Band :=
  let i := askFor x y n
  ⟨x.lo i *ᵣ y.lo i,x.hi i *ᵣ y.hi i⟩

theorem size (x y : Name) (i : Count) :
    x.lo i +ᵣ y.hi i ≤ᵣ Ratio.whole (next (x.bound +ₙ y.bound)) :=
  (((x.overlap i i).chain (x.bounded i)).add (y.bounded i)).chain
    ((Ratio.plus_whole _ _).1.chain ((Ratio.whole_le _ _).mpr (Quantity.le_next _)))

def product (x y : Name) : Name :=
  let i := scale (use .num) (add (boundCode x) (boundCode y))
  ⟨productBand x y,both (times (x.lower.after i) (y.lower.after i))
    (times (x.upper.after i) (y.upper.after i)),
    fun _ _ => (x.overlap _ _).mul (y.overlap _ _),
    fun n => Ratio.product_error n _ (size x y _) (x.narrow _) (y.narrow _)⟩

end ReasonProblem.Measure.Name

namespace MeasureNotation
scoped infixl:70 " *ₘ " => ReasonProblem.Measure.Name.product
end MeasureNotation

namespace ReasonProblem.Measure.Name
open Current CollectionRatioSyntax MeasureNotation
variable {x y u v : Name}

theorem lo_mul (x y : Name) (n : Count) :
    (x *ₘ y).lo n = x.lo (askFor x y n) *ᵣ y.lo (askFor x y n) := rfl
theorem hi_mul (x y : Name) (n : Count) :
    (x *ₘ y).hi n = x.hi (askFor x y n) *ᵣ y.hi (askFor x y n) := rfl

theorem Le.mul (h : x ≤ₘ y) (k : u ≤ₘ v) : x *ₘ u ≤ₘ y *ₘ v :=
  fun _ _ => (h _ _).mul (k _ _)

theorem Same.mul (h : x ≃ₘ y) (k : u ≃ₘ v) : x *ₘ u ≃ₘ y *ₘ v :=
  ⟨h.1.mul k.1,h.2.mul k.2⟩

theorem flip_mul (x y : Name) : x *ₘ y ≃ₘ y *ₘ x :=
  ⟨fun _ _ => (Ratio.flip_mul _ _).1.chain ((y.overlap _ _).mul (x.overlap _ _)),
   fun _ _ => (Ratio.flip_mul _ _).1.chain ((x.overlap _ _).mul (y.overlap _ _))⟩

theorem assoc_mul (x y z : Name) : x *ₘ y *ₘ z ≃ₘ x *ₘ (y *ₘ z) :=
  ⟨fun _ _ => (Ratio.assoc_mul _ _ _).1.chain
    ((x.overlap _ _).mul ((y.overlap _ _).mul (z.overlap _ _))),
   fun _ _ => (Ratio.assoc_mul _ _ _).2.chain
    (((x.overlap _ _).mul (y.overlap _ _)).mul (z.overlap _ _))⟩

theorem right_mul (x y z : Name) : x *ₘ (y +ₘ z) ≃ₘ x *ₘ y +ₘ x *ₘ z :=
  ⟨fun _ _ => (Ratio.right_mul _ _ _).1.chain
    (((x.overlap _ _).mul (y.overlap _ _)).add ((x.overlap _ _).mul (z.overlap _ _))),
   fun _ _ => (((x.overlap _ _).mul (y.overlap _ _)).add
     ((x.overlap _ _).mul (z.overlap _ _))).chain (Ratio.right_mul _ _ _).2⟩

theorem left_mul (x y z : Name) : (x +ₘ y) *ₘ z ≃ₘ x *ₘ z +ₘ y *ₘ z :=
  (flip_mul _ _).link ((right_mul _ _ _).link ((flip_mul _ _).add (flip_mul _ _)))

theorem mul_zero (x : Name) : x *ₘ zeroName ≃ₘ zeroName :=
  ⟨fun _ _ => (Ratio.mul_none _).1,bottom _⟩

theorem mul_one (x : Name) : x *ₘ unitName ≃ₘ x :=
  ⟨fun _ _ => (Ratio.mul_one _).1.chain (x.overlap _ _),
    fun _ _ => (x.overlap _ _).chain (Ratio.mul_one _).2⟩

theorem exact_mul (a b : Ratio) :
    exactRatio a *ₘ exactRatio b ≃ₘ exactRatio (a *ᵣ b) :=
  ⟨fun _ _ => Ratio.refl _,fun _ _ => Ratio.refl _⟩

theorem multi (a b c d : Name) :
    a *ₘ b *ₘ (c *ₘ d) ≃ₘ a *ₘ c *ₘ (b *ₘ d) :=
  (assoc_mul _ _ _).flip.link ((((assoc_mul _ _ _).link
    (((same _).mul (flip_mul _ _)).link (assoc_mul _ _ _).flip)).mul (same d)).link
      (assoc_mul _ _ _))

end ReasonProblem.Measure.Name
