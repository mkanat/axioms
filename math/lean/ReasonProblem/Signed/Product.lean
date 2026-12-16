import ReasonProblem.Signed.Order

/-! Ring laws and the order on differences, proved without choosing
a sign or comparing the names with ordinary numbers. -/
namespace ReasonProblem.Measure.Balance
open Current MeasureNotation BalanceNotation
variable {x y u v : Balance}

theorem nil_equiv (x : Balance) : x ≃ₛ nil ↔ x.credit ≃ₘ x.debit :=
  let z : nil.credit +ₘ x.debit ≃ₘ x.debit := (Name.flip_add _ _).link (Name.zero_right _)
  ⟨fun h => (Name.zero_right _).flip.link ((cross h).link z),
   fun h => (Name.zero_right _).link (h.link z.flip)⟩

theorem sub_nil (x y : Balance) : x -ₛ y ≃ₛ nil ↔ x ≃ₛ y :=
  (nil_equiv _).trans
    ⟨fun h => h.link (Name.flip_add _ _),fun h => (cross h).link (Name.flip_add _ _)⟩

theorem flip_mul (x y : Balance) : x *ₛ y ≃ₛ y *ₛ x :=
  component ((Name.flip_mul _ _).add (Name.flip_mul _ _))
    (((Name.flip_mul _ _).add (Name.flip_mul _ _)).link (Name.flip_add _ _))

theorem neg_right (x y : Balance) : x *ₛ y.neg ≃ₛ (x *ₛ y).neg := same _

theorem neg_left (x y : Balance) : x.neg *ₛ y ≃ₛ (x *ₛ y).neg :=
  component (Name.flip_add _ _) (Name.flip_add _ _)

theorem neg_both (x y : Balance) : x.neg *ₛ y.neg ≃ₛ x *ₛ y := neg_left x y.neg

theorem mul_unit (x : Balance) : x *ₛ unit ≃ₛ x :=
  component (((Name.mul_one _).add (Name.mul_zero _)).link (Name.zero_right _))
    (((Name.flip_add _ _).link ((Name.mul_one _).add (Name.mul_zero _))).link
      (Name.zero_right _))

theorem mul_nil (x : Balance) : x *ₛ nil ≃ₛ nil := (nil_equiv _).mpr (Name.same _)

theorem embed_mul (a b : Name) : embed a *ₛ embed b ≃ₛ embed (a *ₘ b) :=
  component (((Name.same _).add (Name.mul_zero _)).link (Name.zero_right _))
    (((Name.mul_zero _).add ((Name.flip_mul _ _).link (Name.mul_zero _))).link (Name.zero_right _))

theorem right_mul (x y z : Balance) : x *ₛ (y +ₛ z) ≃ₛ x *ₛ y +ₛ x *ₛ z :=
  component (((Name.right_mul _ _ _).add (Name.right_mul _ _ _)).link (Name.four _ _ _ _))
    (((Name.right_mul _ _ _).add (Name.right_mul _ _ _)).link (Name.four _ _ _ _))

theorem left_mul (x y z : Balance) : (x +ₛ y) *ₛ z ≃ₛ x *ₛ z +ₛ y *ₛ z :=
  (flip_mul _ _).link ((right_mul _ _ _).link ((flip_mul _ _).add (flip_mul _ _)))

theorem neutral (h : x ≃ₛ nil) (z : Balance) : z *ₛ x ≃ₛ nil :=
  let e := (nil_equiv x).mp h
  (nil_equiv (z *ₛ x)).mpr (((Name.same z.credit).mul e).add ((Name.same z.debit).mul e.flip))

theorem Same.scale (h : x ≃ₛ y) (z : Balance) : z *ₛ x ≃ₛ z *ₛ y := by
  have t := neutral ((sub_nil x y).mpr h) z
  have g := (right_mul z x y.neg).flip.link t
  exact (sub_nil (z *ₛ x) (z *ₛ y)).mp g

theorem Same.mul (h : x ≃ₛ y) (k : u ≃ₛ v) : x *ₛ u ≃ₛ y *ₛ v :=
  (k.scale x).link ((flip_mul _ _).link ((h.scale _).link (flip_mul _ _)))

theorem distribute_products (a b c d e f : Name) :
    (a *ₘ c +ₘ b *ₘ d) *ₘ e +ₘ (a *ₘ d +ₘ b *ₘ c) *ₘ f ≃ₘ
      a *ₘ (c *ₘ e +ₘ d *ₘ f) +ₘ b *ₘ (c *ₘ f +ₘ d *ₘ e) :=
  ((Name.left_mul _ _ _).add (Name.left_mul _ _ _)).link
    ((Name.four _ _ _ _).link
      ((((Name.assoc_mul _ _ _).add (Name.assoc_mul _ _ _)).link (Name.right_mul _ _ _).flip).add
        ((Name.flip_add _ _).link (((Name.assoc_mul _ _ _).add (Name.assoc_mul _ _ _)).link
          (Name.right_mul _ _ _).flip))))

theorem assoc_mul (x y z : Balance) : x *ₛ y *ₛ z ≃ₛ x *ₛ (y *ₛ z) :=
  component (distribute_products _ _ _ _ _ _) (distribute_products _ _ _ _ _ _)

theorem mul_nonnegative (a : nil ≤ₛ x) (b : nil ≤ₛ y) : nil ≤ₛ x *ₛ y :=
  ((embed_le _ _).mpr (Name.bottom _)).chain
    ((((to_positive a).mul (to_positive b)).link (embed_mul _ _)).2)

theorem mul_positive (a : nil <ₛ x) (b : nil <ₛ y) : nil <ₛ x *ₛ y :=
  ((embed_apart _ _).mpr ((positive_part a).mul (positive_part b))).then_le
    ((((to_positive a.le).mul (to_positive b.le)).link (embed_mul _ _)).2)

theorem Le.scale (h : x ≤ₛ y) (a : nil ≤ₛ u) : u *ₛ x ≤ₛ u *ₛ y :=
  (difference_nonnegative _ _).mp
    ((mul_nonnegative a ((difference_nonnegative _ _).mpr h)).chain (right_mul _ _ _).1)

theorem Apart.scale (h : x <ₛ y) (a : nil <ₛ u) : u *ₛ x <ₛ u *ₛ y :=
  (difference_positive _ _).mp
    ((mul_positive a ((difference_positive _ _).mpr h)).then_le (right_mul _ _ _).1)

end ReasonProblem.Measure.Balance
