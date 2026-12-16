import ReasonProblem.Logic.Arithmetic

/-! Comparing and bounding the Collection numerals directly. Less and
less-than-or-equal abbreviate equations for an explicit remaining part. -/
namespace ReasonProblem.Quantity
open Current Arithmetic

def Le (a b : Count) := ∃ r, plus a r = b
def Lt (a b : Count) := Le (next a) b

end ReasonProblem.Quantity

namespace CollectionOrderSyntax
scoped infix:50 " ≤ₙ " => ReasonProblem.Quantity.Le
scoped infix:50 " <ₙ " => ReasonProblem.Quantity.Lt

end CollectionOrderSyntax

namespace ReasonProblem.Quantity
open Current Arithmetic CollectionOrderSyntax
variable {x y z w : Count}

theorem le_self (x : Count) : x ≤ₙ x := ⟨zero,end_plus x⟩
theorem first (x : Count) : zero ≤ₙ x := ⟨x,rfl⟩
theorem le_sum (x y : Count) : x ≤ₙ plus x y := ⟨y,rfl⟩
theorem le_sum_right (x y : Count) : y ≤ₙ plus x y := ⟨x,commute y x⟩
theorem le_next (x : Count) : x ≤ₙ next x := ⟨next zero,
  (move zero x).trans (congrArg next (end_plus x))⟩

theorem Le.chain (h : x ≤ₙ y) (k : y ≤ₙ z) : x ≤ₙ z := by
  obtain ⟨r,rfl⟩ := h
  obtain ⟨s,rfl⟩ := k
  exact ⟨_,(regroup x r s).symm⟩

theorem Le.raise (h : x ≤ₙ y) : next x ≤ₙ next y := by
  obtain ⟨r,rfl⟩ := h
  exact ⟨r,rfl⟩

theorem Le.lower (h : next x ≤ₙ next y) : x ≤ₙ y := by
  obtain ⟨r,f⟩ := h
  exact ⟨r,cancel f⟩

theorem Le.add (h : x ≤ₙ y) (k : z ≤ₙ w) : plus x z ≤ₙ plus y w := by
  obtain ⟨a,rfl⟩ := h
  obtain ⟨b,rfl⟩ := k
  refine ⟨plus a b,?_⟩
  rw [regroup x z,exchange z a,regroup x a]

theorem not_lt_zero (x : Count) : ¬ x <ₙ zero := fun ⟨r,h⟩ => no_zero (plus x r) h
theorem before (x : Count) : x <ₙ next x := le_self _
theorem lt_next : x <ₙ next y ↔ x ≤ₙ y := ⟨Le.lower,Le.raise⟩

theorem Lt.le (h : x <ₙ y) : x ≤ₙ y := (le_next x).chain h
theorem Lt.then_le (h : x <ₙ y) (k : y ≤ₙ z) : x <ₙ z := Le.chain h k
theorem Le.then_lt (h : x ≤ₙ y) (k : y <ₙ z) : x <ₙ z := h.raise.chain k

theorem Le.cases (h : x ≤ₙ y) : x = y ∨ x <ₙ y := by
  obtain ⟨r,rfl⟩ := h
  rcases split r with rfl|⟨d,rfl⟩
  · exact .inl (end_plus x).symm
  exact .inr ⟨d,(move d x).symm⟩

theorem no_loop (x : Count) : ¬ x <ₙ x := by
  rintro ⟨d,h⟩
  exact not_later x d ((move d x).trans h)

theorem Le.not_lt (h : x ≤ₙ y) (k : y <ₙ x) : False := no_loop x (h.then_lt k)
theorem Lt.not_le (h : x <ₙ y) (k : y ≤ₙ x) : False := k.not_lt h
theorem Lt.ne (h : x <ₙ y) (e : x = y) : False := no_loop y (e ▸ h)

theorem Le.same (h : x ≤ₙ y) (k : y ≤ₙ x) : x = y :=
  h.cases.elim id (fun t => (k.not_lt t).elim)

theorem zero_iff (h : x ≤ₙ zero) : x = zero := h.same (first _)

theorem split_order (x y : Count) : x <ₙ y ∨ y ≤ₙ x := by
  cases Arithmetic.compare x y with
  | same e => exact .inr (e ▸ le_self _)
  | before z h => exact .inl ⟨z,(move z x).symm.trans h⟩
  | after z h => exact .inr ⟨_,h⟩

theorem Lt.keep (h : x <ₙ y) : next x <ₙ next y := Le.raise h

theorem Lt.drop (h : next x <ₙ next y) : x <ₙ y := Le.lower h

theorem descend (P : Count → Prop) (step : ∀ n, (∀ i, i <ₙ n → P i) → P n) :
    ∀ n, P n := by
  have all : ∀ n, ∀ i, i <ₙ n → P i :=
    Attach.every (fun n => ∀ i, i <ₙ n → P i) (fun i h => (not_lt_zero i h).elim)
      fun n ih i h => ((lt_next.mp h).cases).elim
        (fun e => e.symm ▸ step n ih) (ih i)
  exact fun n => step n (all n)

end ReasonProblem.Quantity
