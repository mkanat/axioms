import ReasonProblem.Coding.Execution

/-! The arithmetic simulation can also be applied to arbitrary
numbers. A reported output must agree with the earlier interpreter,
even if the number was never supplied as a typed program. -/
namespace ReasonProblem.Describe.Execution
open Current Arithmetic Quantity CollectionOrderSyntax Written Script
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

open Selection Simulate Derivation

def correctAt (t : Count) :=
  ∃ p x y, t = triple p x y ∧ Evaluates p x y

theorem records {p x y : Count} (h : Evaluates p x y) : correctAt (triple p x y) :=
  ⟨p,x,y,rfl,h⟩

theorem fromLine {p x y : Count} (h : correctAt (triple p x y)) : Evaluates p x y := by
  obtain ⟨_,_,_,e,g⟩ := h
  obtain ⟨rfl,rfl,rfl⟩ := Typing.triple_eq e
  exact g

theorem immediate_ok (r : Typing.Row) : immediate.rules.closed r correctAt :=
  ⟨records (Evaluates.take _),records (Evaluates.base _),records (Evaluates.skip _),
   records (Evaluates.left _ _),records (Evaluates.right _ _),records (Evaluates.keep _ _)⟩

theorem unary_ok (r : Typing.Row) : unary.rules.closed r correctAt := by
  intro h
  have k := fromLine h
  exact ⟨records k.step,records k.first,records k.second⟩

theorem compose_ok (r : Typing.Row) : compose.rules.closed r correctAt :=
  ⟨fun h k => records (Evaluates.thenDo (fromLine h) (fromLine k)),
   fun h k => records (Evaluates.pair (fromLine h) (fromLine k)),
   fun h k t => records (Evaluates.fill (fromLine h) (fromLine k) (fromLine t))⟩

theorem choose_ok (r : Typing.Row) : choose.rules.closed r correctAt :=
  ⟨fun h k => records (Evaluates.branch r.q r.r false (fromLine h) (fromLine k)),
   fun h k => records (Evaluates.branch r.q r.r true (fromLine h) (fromLine k))⟩

set_option maxHeartbeats 1200000 in
theorem repeat_ok (r : Typing.Row) : repeatAt.rules.closed r correctAt :=
  ⟨fun h k => records (Evaluates.start (p := r.p) (x := r.a) (y := r.b) (q := r.q)
     r.r (fromLine h) (fromLine k)),
   fun h k t => records (Evaluates.next_step (p := r.p) (x := r.a) (y := r.b)
     (q := r.q) (f := r.r) (z := r.c) (i := r.d) (fromLine h) (fromLine k) (fromLine t))⟩

theorem closed (r : Typing.Row) : book.rules.closed r correctAt :=
  ⟨immediate_ok r,unary_ok r,compose_ok r,choose_ok r,repeat_ok r⟩

theorem sound {p x y : Count} (h : Appears p x y) : Evaluates p x y :=
  fromLine (book.rules.least closed _ h.stored)

theorem unique {p x y z : Count} (h : Appears p x y) (k : Appears p x z) : y = z :=
  Returns.unique (sound h) (sound k)

end ReasonProblem.Describe.Execution
