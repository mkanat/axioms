import ReasonProblem.Finite.Question

/-! Order laws for the existing description arithmetic. -/
namespace CollectionOrderSyntax
scoped infixl:65 " +ₙ " => ReasonProblem.Current.plus
scoped infixl:70 " *ₙ " => ReasonProblem.Current.times
end CollectionOrderSyntax

namespace ReasonProblem.Quantity
open Current Arithmetic CollectionOrderSyntax
variable {x y z u v w : Count}

theorem Le.drop_left (h : x +ₙ y ≤ₙ x +ₙ z) : y ≤ₙ z := by
  obtain ⟨a,e⟩ := h
  exact ⟨a,plus_cancel x ((regroup x y a).symm.trans e)⟩

theorem Le.drop_right (h : x +ₙ z ≤ₙ y +ₙ z) : x ≤ₙ y := by
  rw [commute x z,commute y z] at h
  exact h.drop_left

theorem Lt.add (h : x <ₙ y) (k : z ≤ₙ w) : x +ₙ z <ₙ y +ₙ w := Le.add h k

theorem Le.add_lt (h : x ≤ₙ y) (k : z <ₙ w) : x +ₙ z <ₙ y +ₙ w := by
  rw [commute x z,commute y w]
  exact k.add h

theorem Le.of_not_lt (h : ¬x <ₙ y) : y ≤ₙ x :=
  (split_order x y).resolve_left h

theorem Lt.of_not_le (h : ¬x ≤ₙ y) : y <ₙ x :=
  (split_order y x).resolve_right h

theorem cut_le (x y : Count) : cut x y ≤ₙ x := by
  rcases split_order x y with l|⟨r,e⟩
  · rw [(cut_zero _ _).mpr l.le]
    exact first _
  rw [← e,cut_sum]
  exact le_sum_right _ _

theorem cut_iff (x y z : Count) : cut x y ≤ₙ z ↔ x ≤ₙ y +ₙ z := by
  rcases split_order x y with h|⟨r,rfl⟩
  · rw [(cut_zero _ _).mpr h.le]
    exact ⟨fun _ => h.le.chain (le_sum _ _),fun _ => first _⟩
  rw [cut_sum]
  exact ⟨fun g => (le_self y).add g,Le.drop_left⟩

theorem one_times (x : Count) : next zero *ₙ x = x := end_plus _
theorem times_one (x : Count) : x *ₙ next zero = x :=
  (commute_times _ _).trans (one_times x)

theorem right_distribute (x y z : Count) : x *ₙ (y +ₙ z) = x *ₙ y +ₙ x *ₙ z := by
  rw [commute_times x,distribute,commute_times y x,commute_times z x]

theorem rotate (x y z : Count) : x *ₙ (y *ₙ z) = y *ₙ (x *ₙ z) :=
  (regroup_times _ _ _).symm.trans ((congrArg (fun a => a *ₙ z)
    (commute_times x y)).trans (regroup_times _ _ _))

theorem shuffle (x y z w : Count) :
    x *ₙ y *ₙ (z *ₙ w) = x *ₙ z *ₙ (y *ₙ w) := by
  rw [regroup_times,rotate y z,regroup_times x z]

theorem Le.times_right (h : x ≤ₙ y) (z : Count) : x *ₙ z ≤ₙ y *ₙ z := by
  obtain ⟨r,rfl⟩ := h
  exact ⟨_,(distribute x r z).symm⟩

theorem Le.times_left (h : x ≤ₙ y) (z : Count) : z *ₙ x ≤ₙ z *ₙ y := by
  rw [commute_times z x,commute_times z y]
  exact h.times_right _

theorem Le.multiply (h : x ≤ₙ y) (k : z ≤ₙ w) : x *ₙ z ≤ₙ y *ₙ w :=
  (h.times_right _).chain (k.times_left _)

theorem Lt.times_right (h : x <ₙ y) (z : Count) : x *ₙ next z <ₙ y *ₙ next z := by
  have e := (Le.times_right h (next z))
  rw [step_times] at e
  exact (((first z).raise).add (le_self _)).chain e

theorem Lt.times_left (h : x <ₙ y) (z : Count) : next z *ₙ x <ₙ next z *ₙ y := by
  rw [commute_times _ x,commute_times _ y]
  exact h.times_right _

theorem Le.cancel_right (h : x *ₙ next z ≤ₙ y *ₙ next z) : x ≤ₙ y :=
  Le.of_not_lt fun k => h.not_lt (k.times_right _)

theorem Le.cancel_left (h : next z *ₙ x ≤ₙ next z *ₙ y) : x ≤ₙ y :=
  Le.of_not_lt fun k => h.not_lt (k.times_left _)

theorem Lt.cancel_right (h : x *ₙ next z <ₙ y *ₙ next z) : x <ₙ y :=
  Lt.of_not_le fun k => h.not_le (k.times_right _)

theorem Le.grow (x y : Count) : x ≤ₙ x *ₙ next y := by
  rw [move_times]
  exact le_sum _ _

theorem Le.grow_left (x y : Count) : x ≤ₙ next y *ₙ x := le_sum x (y *ₙ x)

theorem scale_positive (x y : Count) : next x *ₙ next y = next (y +ₙ x *ₙ next y) := rfl

end ReasonProblem.Quantity
