import ReasonProblem.Finite.Key

/-! Read a pair by stripping initial no answers and one yes.
The input itself bounds the number of strips. At a malformed input
the default result is still a pair of numeral descriptions. -/
namespace ReasonProblem.Higher.Loop
open Current Selection Quantity Arithmetic CollectionOrderSyntax
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

def strip (f : Count → Count × Count) (x : Count) : Count × Count :=
  if head x then (zero,rest x)
  else
    let a := f (rest x)
    (next a.1,a.2)

def parse (n : Count) := Attach.iterate (fun _ => (zero,zero)) strip n
def parts (x : Count) := parse x x

theorem extract (y : Count) : ∀ x n, x <ₙ n → parse n (key x y) = (x,y) := by
  apply Attach.every
  · intro n h
    rcases split n with rfl|⟨u,rfl⟩
    · exact (not_lt_zero _ h).elim
    change strip (parse u) (front true y) = _
    rw [strip,head_front,rest_front]
    rfl
  intro x ih n h
  rcases split n with rfl|⟨u,rfl⟩
  · exact (not_lt_zero _ h).elim
  change strip (parse u) (front false (key x y)) = _
  rw [strip,head_front,rest_front,ih u h.drop]
  rfl

theorem parts_key (x y : Count) : parts (key x y) = (x,y) :=
  extract y x _ (key_left y x)

end ReasonProblem.Higher.Loop
