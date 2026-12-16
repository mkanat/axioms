import ReasonProblem.Approximation.Products

/-! Remainders of Collection numerals. All comparisons use only
equations with additional summands. -/
namespace ReasonProblem.Digits
open Current Arithmetic Quantity CollectionOrderSyntax
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false
variable {a b c d x y z m k i j n : Count}

def Matches (m x y : Count) := ∃ a b, a *ₙ m +ₙ x = b *ₙ m +ₙ y

namespace Matches

theorem same (m x : Count) : Matches m x x := ⟨zero,zero,rfl⟩

theorem reverse (e : Matches m x y) : Matches m y x := by
  obtain ⟨a,b,h⟩ := e
  exact ⟨b,a,h.symm⟩

theorem chain (e : Matches m x y) (f : Matches m y z) : Matches m x z := by
  obtain ⟨a,b,h⟩ := e
  obtain ⟨c,d,k⟩ := f
  refine ⟨c +ₙ a,b +ₙ d,?_⟩
  rw [distribute,regroup,h,exchange,distribute,regroup,k]

theorem plus_right (e : Matches m x y) (z : Count) : Matches m (x +ₙ z) (y +ₙ z) := by
  obtain ⟨a,b,h⟩ := e
  exact ⟨a,b,(regroup _ _ _).symm.trans ((congrArg (fun s => s +ₙ z) h).trans (regroup _ _ _))⟩

theorem add (e : Matches m x y) (f : Matches m a b) : Matches m (x +ₙ a) (y +ₙ b) := by
  apply (e.plus_right a).chain
  rw [commute y a,commute y b]
  exact f.plus_right _

theorem scale (e : Matches m x y) (z : Count) : Matches m (x *ₙ z) (y *ₙ z) := by
  obtain ⟨a,b,h⟩ := e
  refine ⟨a *ₙ z,b *ₙ z,?_⟩
  have w := congrArg (fun t => t *ₙ z) h
  rw [distribute,distribute,regroup_times,regroup_times,commute_times m z] at w
  rw [regroup_times,regroup_times]
  exact w

theorem mul (e : Matches m x y) (f : Matches m a b) : Matches m (x *ₙ a) (y *ₙ b) := by
  apply (e.scale a).chain
  rw [commute_times y a,commute_times y b]
  exact f.scale _

theorem cancel_right (e : Matches m (x +ₙ z) (y +ₙ z)) : Matches m x y := by
  obtain ⟨a,b,h⟩ := e
  rw [← regroup,← regroup,commute _ z,commute _ z] at h
  exact ⟨a,b,plus_cancel z h⟩

theorem full (m : Count) : Matches m m zero := by
  refine ⟨zero,next zero,?_⟩
  rw [one_times,end_plus]
  rfl

theorem least (e : Matches m x y) (h : x <ₙ m) (k : y <ₙ m) : x = y := by
  obtain ⟨a,b,w⟩ := e
  have step {a b x y : Count} (h : x <ₙ m) (p : a *ₙ m +ₙ x = b *ₙ m +ₙ y) :
      b ≤ₙ a := by
    apply Le.of_not_lt
    intro l
    have t := Le.times_right l m
    rw [step_times,commute] at t
    exact ((le_self _).add_lt h).not_le
      (t.chain ((le_sum _ y).chain (p.symm ▸ le_self _)))
  obtain rfl := (step h w).same (step k w.symm)
  exact plus_cancel _ w

theorem opposite (e : Matches m (x +ₙ y) zero) : Matches m (x *ₙ x) (y *ₙ y) := by
  apply cancel_right (z := y *ₙ x)
  have r := e.scale x
  have t := e.scale y
  rw [distribute] at r t
  rw [commute_times x y,commute (y *ₙ x)] at t
  exact r.chain t.reverse

theorem square (x : Count) : Matches (next x) (x *ₙ x) (next zero) := by
  have e : Matches (next x) (next zero +ₙ x) zero := full _
  have h := e.opposite.reverse
  rw [times_one] at h
  exact h

end Matches
end ReasonProblem.Digits
