import ReasonProblem.Finite.Key

/-! One supplied system, one finite trial. An input location never
doubles as a table location. A no continues with the next input bit. -/
namespace ReasonProblem.Higher.Loop
open Current Selection
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

structure State where
  position : Count
  seen : Count

def initial : State := ⟨zero,zero⟩
def data (n : Count) := front false n
def table (a : Count) := front true a

def slot (row : Count) (s : State) := key row (key s.position s.seen)
def consult (read : Count → Bool) (row : Count) (s : State) := read (table (slot row s))

def advance (read : Count → Bool) (s : State) : State :=
  ⟨next s.position,front (read (data s.position)) s.seen⟩

theorem different (n a : Count) : data n ≠ table a :=
  fun e => Bool.false_ne_true (front_eq (a := false) (b := true) e).1

theorem unique {i j : Count} {s t : State} (h : slot i s = slot j t) : i = j ∧ s = t := by
  obtain ⟨p,x⟩ := s
  obtain ⟨q,y⟩ := t
  obtain ⟨r,e⟩ := key_unique i _ j _ h
  have a := key_unique p x q y e
  cases a.1
  cases a.2
  exact ⟨r,rfl⟩

open Instructions Script

def address {s : Kind} {a b c : Value s → Count}
    (i : Makes s a) (n : Makes s b) (w : Makes s c) :
    Makes s (fun x => table (slot (a x) ⟨b x,c x⟩)) :=
  push (givenAnswer _ true) (couple i (couple n w))

end ReasonProblem.Higher.Loop
