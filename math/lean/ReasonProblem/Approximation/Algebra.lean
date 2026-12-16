import ReasonProblem.Approximation.Ratio

/-! Expand a ratio identity into identities of the previously derived
addition and multiplication. The simplifier below only rearranges terms. -/
namespace CollectionRatioSyntax
open ReasonProblem ReasonProblem.Current ReasonProblem.Arithmetic ReasonProblem.Quantity
  ReasonProblem.Ratio

macro "products" : tactic => `(tactic|
  simp only [ReasonProblem.Arithmetic.regroup_times, ReasonProblem.Arithmetic.commute_times,
    ReasonProblem.Quantity.rotate, ReasonProblem.Arithmetic.regroup,
    ReasonProblem.Arithmetic.commute, ReasonProblem.Arithmetic.exchange, -eq_self])

macro "ratio_identity" : tactic => `(tactic|
  (apply ReasonProblem.Ratio.same_of_cross
   simp only [ReasonProblem.Ratio.one,ReasonProblem.Ratio.none,
     ReasonProblem.Ratio.n_add,ReasonProblem.Ratio.d_add,ReasonProblem.Ratio.n_mul,
     ReasonProblem.Ratio.d_mul,ReasonProblem.Ratio.n_eps,ReasonProblem.Ratio.d_eps,
     ReasonProblem.Ratio.n_whole,ReasonProblem.Ratio.d_whole,
     ReasonProblem.Quantity.one_times,ReasonProblem.Quantity.times_one,
     ReasonProblem.Arithmetic.begin_times,ReasonProblem.Arithmetic.end_times,
     ReasonProblem.Arithmetic.end_plus,ReasonProblem.Arithmetic.begin_plus,
     ReasonProblem.Quantity.right_distribute,ReasonProblem.Arithmetic.distribute,-eq_self]
   try products
   try rfl))

end CollectionRatioSyntax

namespace ReasonProblem.Ratio
open Current Arithmetic Quantity CollectionOrderSyntax CollectionRatioSyntax
variable {a b c d : Ratio}

theorem flip_add (a b : Ratio) : a +ᵣ b ≃ᵣ b +ᵣ a := by ratio_identity
theorem flip_mul (a b : Ratio) : a *ᵣ b ≃ᵣ b *ᵣ a := by ratio_identity
theorem assoc_add (a b c : Ratio) : a +ᵣ b +ᵣ c ≃ᵣ a +ᵣ (b +ᵣ c) := by ratio_identity
theorem assoc_mul (a b c : Ratio) : a *ᵣ b *ᵣ c ≃ᵣ a *ᵣ (b *ᵣ c) := by ratio_identity
theorem right_mul (a b c : Ratio) : a *ᵣ (b +ᵣ c) ≃ᵣ a *ᵣ b +ᵣ a *ᵣ c := by ratio_identity
theorem left_mul (a b c : Ratio) : (a +ᵣ b) *ᵣ c ≃ᵣ a *ᵣ c +ᵣ b *ᵣ c := by ratio_identity
theorem add_none (a : Ratio) : a +ᵣ none ≃ᵣ a := by ratio_identity
theorem none_add (a : Ratio) : none +ᵣ a ≃ᵣ a := by ratio_identity
theorem mul_none (a : Ratio) : a *ᵣ none ≃ᵣ none := by ratio_identity
theorem none_mul (a : Ratio) : none *ᵣ a ≃ᵣ none := by ratio_identity
theorem one_mul (a : Ratio) : one *ᵣ a ≃ᵣ a := by ratio_identity
theorem mul_one (a : Ratio) : a *ᵣ one ≃ᵣ a := by ratio_identity

theorem plus_whole (x y : Count) : whole x +ᵣ whole y ≃ᵣ whole (x +ₙ y) := by ratio_identity
theorem times_whole (x y : Count) : whole x *ᵣ whole y ≃ᵣ whole (x *ₙ y) := by ratio_identity

theorem multi (a b c d : Ratio) :
    a *ᵣ b *ᵣ (c *ᵣ d) ≃ᵣ a *ᵣ c *ᵣ (b *ᵣ d) := by ratio_identity

theorem four (a b c d : Ratio) :
    a +ᵣ b +ᵣ (c +ᵣ d) ≃ᵣ a +ᵣ c +ᵣ (b +ᵣ d) := by ratio_identity

end ReasonProblem.Ratio
