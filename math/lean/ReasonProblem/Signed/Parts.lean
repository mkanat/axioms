import ReasonProblem.Signed.Reciprocal

/-! Separating two signed quantities into nonnegative parts does
not require a decision about their order. -/
namespace ReasonProblem.Measure.Name
open MeasureNotation

theorem largest {a b c : Name} (h : a ≤ₘ c) (k : b ≤ₘ c) :
    a +ₘ (b -ₘ a) ≤ₘ c :=
  ((refl a).add (k.sub (refl a))).chain (restore_eq h).1

theorem either_order (a b : Name) : a +ₘ (b -ₘ a) ≃ₘ b +ₘ (a -ₘ b) :=
  ⟨largest (restore _ _) (grow _ _),largest (restore _ _) (grow _ _)⟩

end ReasonProblem.Measure.Name

namespace ReasonProblem.Measure.Balance
open Current CollectionRatioSyntax MeasureNotation BalanceNotation
variable {x y z u v : Balance} {a b : Name}

def part (x : Balance) := x.credit -ₘ x.debit

theorem part_le (x : Balance) (a : Name) : x.part ≤ₘ a ↔ x ≤ₛ embed a := by
  apply (Name.diff_iff _ _ _).trans
  exact ⟨fun h => (Name.zero_right _).1.chain (h.chain (Name.flip_add _ _).1),
    fun h => (Name.zero_right _).2.chain (Name.Le.chain h (Name.flip_add _ _).1)⟩

theorem bound_self (x : Balance) : x ≤ₛ embed x.part :=
  (part_le _ _).mp (Name.refl _)

theorem Le.part (h : x ≤ₛ y) : x.part ≤ₘ y.part :=
  (part_le _ _).mpr (h.chain (bound_self _))

theorem Same.part (h : x ≃ₛ y) : x.part ≃ₘ y.part := ⟨h.1.part,h.2.part⟩

theorem split_parts (x : Balance) : x ≃ₛ embed x.part -ₛ embed x.neg.part :=
  let t : Balance := ⟨x.part,x.neg.part⟩
  let h : x ≃ₛ t := (Name.either_order x.credit x.debit).link (Name.flip_add _ _)
  h.link (embed_difference t).flip

theorem by_parts (h : x.part ≃ₘ y.part) (k : x.neg.part ≃ₘ y.neg.part) : x ≃ₛ y :=
  (split_parts _).link ((((embed_same _ _).mpr h).add
    ((embed_same _ _).mpr k).neg).link (split_parts _).flip)

theorem four (x y z t : Balance) : x +ₛ y +ₛ (z +ₛ t) ≃ₛ x +ₛ z +ₛ (y +ₛ t) :=
  component (Name.four _ _ _ _) (Name.four _ _ _ _)

theorem flip_last (x y z : Balance) : x +ₛ y +ₛ z ≃ₛ x +ₛ z +ₛ y :=
  (assoc_add _ _ _).link (((same _).add (flip_add _ _)).link (assoc_add _ _ _).flip)

theorem cancel (x y : Balance) : x +ₛ y +ₛ y.neg ≃ₛ x :=
  (assoc_add _ _ _).link (((same _).add (add_neg _)).link (add_nil _))

theorem transfer (h : x ≤ₛ y +ₛ z) : y.neg ≤ₛ x.neg +ₛ z :=
  Le.remove (u := z.neg)
    (h.neg.chain (cancel x.neg z).2)

theorem move_right (h : x +ₛ y ≤ₛ z) : x ≤ₛ z -ₛ y :=
  (cancel _ _).2.chain (h.add (refl _))

theorem move_back (h : x ≤ₛ z -ₛ y) : x +ₛ y ≤ₛ z :=
  (h.add (refl _)).chain (cancel z y.neg).1

theorem move_left (h : x ≤ₛ y +ₛ z) : x -ₛ y ≤ₛ z :=
  move_back (h.chain (flip_add _ _).1)

theorem move_again (h : x -ₛ y ≤ₛ z) : x ≤ₛ y +ₛ z :=
  (move_right h).chain (flip_add _ _).1

end ReasonProblem.Measure.Balance
