import ReasonProblem.Continuum.Request

/-! One finite step. Inspect zero to choose a direction, then move by
one numerator mark until the answer changes. -/
namespace ReasonProblem.Continuum.Scan
open Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

def here (d : Bool) (n k : Count) : Request :=
  if d then ⟨k,zero,n⟩ else ⟨zero,k,n⟩

def start (read : Count → Bool) (n : Count) := read (here true n zero).address
def stop (read : Count → Bool) (d : Bool) (n k : Count) :=
  !(read (here d n (next k)).address == d)

def left (d : Bool) (n k : Count) := here d n (if d then k else next k)
def right (d : Bool) (n k : Count) := here d n (if d then next k else k)

theorem crossed {read : Count → Bool} {n k : Count} {d : Bool}
    (prev : read (here d n k).address = d) (h : stop read d n k = true) :
    read (left d n k).address = true ∧ read (right d n k).address = false := by
  cases d with
  | false =>
    refine ⟨?_,prev⟩
    change read (here false n (next k)).address = true
    unfold stop at h
    cases e : read (here false n (next k)).address <;> rw [e] at h
    exact (Bool.false_ne_true h).elim
  | true =>
    refine ⟨prev,?_⟩
    change read (here true n (next k)).address = false
    unfold stop at h
    cases e : read (here true n (next k)).address <;> rw [e] at h
    exact (Bool.false_ne_true h).elim

end ReasonProblem.Continuum.Scan
