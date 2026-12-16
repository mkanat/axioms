import ReasonProblem.Signed.Strict

/-! Apply the credit and debit convention of the infinity paper to
nonnegative names. Two roles may be filled by the very same writing. -/
namespace ReasonProblem.Measure
open Current MeasureNotation
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

structure Balance where
  credit : Name
  debit : Name

namespace Balance

def embed (x : Name) : Balance := ⟨x,Name.zeroName⟩
def nil := embed Name.zeroName
def unit := embed Name.unitName
def neg (x : Balance) : Balance := ⟨x.debit,x.credit⟩
def sum (x y : Balance) : Balance := ⟨x.credit +ₘ y.credit,x.debit +ₘ y.debit⟩
def product (x y : Balance) : Balance :=
  ⟨x.credit *ₘ y.credit +ₘ x.debit *ₘ y.debit,
   x.credit *ₘ y.debit +ₘ x.debit *ₘ y.credit⟩

def Le (x y : Balance) := x.credit +ₘ y.debit ≤ₘ y.credit +ₘ x.debit
def Apart (x y : Balance) := x.credit +ₘ y.debit <ₘ y.credit +ₘ x.debit
def Same (x y : Balance) := Le x y ∧ Le y x

end Balance
end ReasonProblem.Measure

namespace BalanceNotation
scoped infix:50 " ≤ₛ " => ReasonProblem.Measure.Balance.Le
scoped infix:50 " <ₛ " => ReasonProblem.Measure.Balance.Apart
scoped infix:50 " ≃ₛ " => ReasonProblem.Measure.Balance.Same
scoped infixl:65 " +ₛ " => ReasonProblem.Measure.Balance.sum
scoped infixl:65 " -ₛ " => fun a b => ReasonProblem.Measure.Balance.sum a (ReasonProblem.Measure.Balance.neg b)
scoped infixl:70 " *ₛ " => ReasonProblem.Measure.Balance.product
end BalanceNotation

namespace ReasonProblem.Measure.Balance
open Current CollectionRatioSyntax MeasureNotation BalanceNotation
variable {x y z u v : Balance} {a b : Name}

theorem refl (x : Balance) : x ≤ₛ x := Name.refl _
theorem same (x : Balance) : x ≃ₛ x := ⟨refl _,refl _⟩
theorem cross (h : x ≃ₛ y) : x.credit +ₘ y.debit ≃ₘ y.credit +ₘ x.debit := h

theorem Le.chain (h : x ≤ₛ y) (k : y ≤ₛ z) : x ≤ₛ z := by
  unfold Le at h k ⊢
  exact ((Name.flip_last _ z.debit y.debit).1.chain
    ((h.add (Name.refl z.debit)).chain ((Name.flip_last _ _ _).1.chain
      ((k.add (Name.refl x.debit)).chain (Name.flip_last _ _ _).1)))).remove

theorem Same.flip (h : x ≃ₛ y) : y ≃ₛ x := ⟨h.2,h.1⟩
theorem Same.link (h : x ≃ₛ y) (k : y ≃ₛ z) : x ≃ₛ z :=
  ⟨h.1.chain k.1,k.2.chain h.2⟩

theorem Apart.le (h : x <ₛ y) : x ≤ₛ y := Name.Apart.le h
theorem Apart.not_le (h : x <ₛ y) (k : y ≤ₛ x) : False := Name.Apart.not_le h k
theorem no_apart (h : ¬x <ₛ y) : y ≤ₛ x := Name.no_apart h

theorem component (h : x.credit ≃ₘ y.credit) (k : x.debit ≃ₘ y.debit) : x ≃ₛ y :=
  h.add k.flip

theorem Le.neg (h : x ≤ₛ y) : y.neg ≤ₛ x.neg :=
  (Name.flip_add _ _).1.chain (Name.Le.chain h (Name.flip_add _ _).1)

theorem Same.neg (h : x ≃ₛ y) : x.neg ≃ₛ y.neg := ⟨h.2.neg,h.1.neg⟩

theorem Le.add (h : x ≤ₛ y) (k : u ≤ₛ v) : x +ₛ u ≤ₛ y +ₛ v :=
  (Name.four _ _ _ _).1.chain ((Name.Le.add h k).chain (Name.four _ _ _ _).2)

theorem Same.add (h : x ≃ₛ y) (k : u ≃ₛ v) : x +ₛ u ≃ₛ y +ₛ v :=
  ⟨h.1.add k.1,h.2.add k.2⟩

theorem embed_le (a b : Name) : embed a ≤ₛ embed b ↔ a ≤ₘ b :=
  ⟨fun h => Name.Le.remove h,fun h => h.add (Name.refl _)⟩

theorem embed_same (a b : Name) : embed a ≃ₛ embed b ↔ a ≃ₘ b :=
  and_congr (embed_le _ _) (embed_le _ _)

theorem nonnegative (x : Balance) : nil ≤ₛ x ↔ x.debit ≤ₘ x.credit := by
  have e : nil.credit +ₘ x.debit ≃ₘ x.debit := (Name.flip_add _ _).link (Name.zero_right _)
  exact ⟨fun h => e.2.chain (Name.Le.chain h (Name.zero_right _).1),
    fun h => e.1.chain (h.chain (Name.zero_right _).2)⟩

theorem positive (x : Balance) : nil <ₛ x ↔ x.debit <ₘ x.credit := by
  have e : nil.credit +ₘ x.debit ≃ₘ x.debit := (Name.flip_add _ _).link (Name.zero_right _)
  exact ⟨fun h => e.2.then_apart (Name.Apart.then_le h (Name.zero_right _).1),
    fun h => e.1.then_apart (h.then_le (Name.zero_right _).2)⟩

theorem neg_pos (x : Balance) : nil <ₛ x.neg ↔ x <ₛ nil :=
  (positive _).trans ⟨fun h => (Name.zero_right _).1.then_apart
    (h.then_le ((Name.zero_right _).2.chain (Name.flip_add _ _).1)),
    fun h => (Name.zero_right _).2.then_apart
      (Name.Apart.then_le h ((Name.flip_add _ _).1.chain (Name.zero_right _).1))⟩

theorem to_positive (h : nil ≤ₛ x) : x ≃ₛ embed (x.credit -ₘ x.debit) :=
  (Name.zero_right _).link ((Name.restore_eq ((nonnegative _).mp h)).flip.link (Name.flip_add _ _))

theorem positive_part (h : nil <ₛ x) : Name.zeroName <ₘ x.credit -ₘ x.debit :=
  ((Name.zero_right _).1.then_apart (((positive _).mp h).then_le
    (Name.restore _ x.debit))).remove_left

end ReasonProblem.Measure.Balance

namespace ReasonProblem.Measure.Balance
open Current MeasureNotation BalanceNotation
variable {x y z u v : Balance}

theorem Apart.then_le (h : x <ₛ y) (k : y ≤ₛ z) : x <ₛ z := by
  unfold Apart Le at *
  exact ((Name.flip_last _ z.debit y.debit).1.then_apart
    ((h.increase z.debit).then_le ((Name.flip_last _ _ _).1.chain
      ((k.add (Name.refl x.debit)).chain (Name.flip_last _ _ _).1)))).remove

theorem Le.then_apart (h : x ≤ₛ y) (k : y <ₛ z) : x <ₛ z := by
  unfold Apart Le at *
  exact ((Name.flip_last _ z.debit y.debit).1.then_apart
    ((h.add (Name.refl z.debit)).then_apart ((Name.flip_last _ _ _).1.then_apart
      ((k.increase x.debit).then_le (Name.flip_last _ _ _).1)))).remove

theorem Apart.add (h : x <ₛ y) (k : u ≤ₛ v) : x +ₛ u <ₛ y +ₛ v :=
  (Name.four _ _ _ _).1.then_apart ((Name.Apart.add h k).then_le (Name.four _ _ _ _).2)

theorem Apart.remove (h : x +ₛ u <ₛ y +ₛ u) : x <ₛ y :=
  ((Name.four _ _ _ _).2.then_apart (Name.Apart.then_le h (Name.four _ _ _ _).1)).remove

theorem Le.remove (h : x +ₛ u ≤ₛ y +ₛ u) : x ≤ₛ y :=
  ((Name.four _ _ _ _).2.chain (Name.Le.chain h (Name.four _ _ _ _).1)).remove

theorem embed_apart (a b : Name) : embed a <ₛ embed b ↔ a <ₘ b :=
  ⟨fun h => Name.Apart.remove h,fun h => h.increase _⟩

theorem unit_pos : nil <ₛ unit :=
  (embed_apart _ _).mpr ((Name.exact_apart _ _).mpr Ratio.one_pos)

theorem flip_add (x y : Balance) : x +ₛ y ≃ₛ y +ₛ x :=
  component (Name.flip_add _ _) (Name.flip_add _ _)

theorem assoc_add (x y z : Balance) : x +ₛ y +ₛ z ≃ₛ x +ₛ (y +ₛ z) :=
  component (Name.assoc_add _ _ _) (Name.assoc_add _ _ _)

theorem add_nil (x : Balance) : x +ₛ nil ≃ₛ x :=
  component (Name.zero_right _) (Name.zero_right _)

theorem add_neg (x : Balance) : x +ₛ x.neg ≃ₛ nil :=
  (Name.zero_right _).link ((Name.flip_add _ _).link
    ((Name.zero_right _).flip.link (Name.flip_add _ _)))

theorem neg_add (x y : Balance) : (x +ₛ y).neg ≃ₛ x.neg +ₛ y.neg := same _

theorem embed_add (a b : Name) : embed a +ₛ embed b ≃ₛ embed (a +ₘ b) :=
  component (Name.same _) (Name.zero_right _)

theorem embed_difference (x : Balance) : embed x.credit -ₛ embed x.debit ≃ₛ x :=
  component (Name.zero_right _) ((Name.flip_add _ _).link (Name.zero_right _))

theorem difference_positive (x y : Balance) : nil <ₛ x -ₛ y ↔ y <ₛ x := by
  apply (positive _).trans
  exact ⟨fun h => (Name.flip_add _ _).1.then_apart h,
    fun h => (Name.flip_add _ _).1.then_apart h⟩

theorem difference_nonnegative (x y : Balance) : nil ≤ₛ x -ₛ y ↔ y ≤ₛ x := by
  apply (nonnegative _).trans
  exact ⟨fun h => (Name.flip_add _ _).1.chain h,fun h => (Name.flip_add _ _).1.chain h⟩

end ReasonProblem.Measure.Balance
