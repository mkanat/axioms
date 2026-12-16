import ReasonProblem.Derivation.Typing

namespace ReasonProblem.Derivation.Typing
open Current Script Simulate Ruleset
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

def fields (A B C D : Kind) (x y z : Count) : Row :=
  ⟨code A,code B,code C,code D,x,y,z⟩

variable (A B C D : Kind) (x y z : Count)

theorem basic_ok : basic.closed (fields A B C D x y z) valid :=
  ⟨genuine (Code.use (s := .both A B)),genuine (Code.use (s := .choice A B)),
    genuine (Code.use (s := .give A B)),genuine (Code.skip (s := A)),
    genuine (Code.base (s := A)),genuine (Code.left (s := A) (t := B)),
    genuine (Code.right (s := A) (t := B))⟩

theorem single_ok : single.closed (fields A B C D x y z) valid := by
  refine ⟨?_,?_,?_,?_⟩
  · intro h
    obtain ⟨u,rfl⟩ := recover (s := A) (t := .num) (p := x) h
    exact genuine (.step u)
  · intro h
    obtain ⟨u,rfl⟩ := recover (s := A) (t := B) (p := x) h
    exact genuine (Code.first (u := C) u)
  · intro h
    obtain ⟨u,rfl⟩ := recover (s := A) (t := C) (p := x) h
    exact genuine (Code.second (t := B) u)
  intro h
  obtain ⟨u,rfl⟩ := recover (s := .both A B) (t := C) (p := x) h
  exact genuine (.keep u)

theorem double_ok : double.closed (fields A B C D x y z) valid := by
  refine ⟨?_,?_,?_⟩
  · intro h k
    obtain ⟨u,rfl⟩ := recover (s := A) (t := B) (p := x) h
    obtain ⟨v,rfl⟩ := recover (s := B) (t := C) (p := y) k
    exact genuine (.thenDo u v)
  · intro h k
    obtain ⟨u,rfl⟩ := recover (s := A) (t := B) (p := x) h
    obtain ⟨v,rfl⟩ := recover (s := A) (t := C) (p := y) k
    exact genuine (.pair u v)
  intro h k
  obtain ⟨u,rfl⟩ := recover (s := A) (t := .give B C) (p := x) h
  obtain ⟨v,rfl⟩ := recover (s := A) (t := B) (p := y) k
  exact genuine (.fill u v)

theorem triple_ok : tripleUse.closed (fields A B C D x y z) valid := by
  constructor
  · intro h k l
    obtain ⟨u,rfl⟩ := recover (s := A) (t := .choice B C) (p := x) h
    obtain ⟨v,rfl⟩ := recover (s := .both A B) (t := D) (p := y) k
    obtain ⟨w,rfl⟩ := recover (s := .both A C) (t := D) (p := z) l
    exact genuine (.branch u v w)
  intro h k l
  obtain ⟨u,rfl⟩ := recover (s := A) (t := .num) (p := x) h
  obtain ⟨v,rfl⟩ := recover (s := A) (t := B) (p := y) k
  obtain ⟨w,rfl⟩ := recover (s := .both A (.both .num B)) (t := B) (p := z) l
  exact genuine (.repeatOn u v w)

theorem ok (u : Row) : Ruleset.all.closed u valid := by
  obtain ⟨i,j,k,l,x,y,z⟩ := u
  refine ⟨genuine (Code.use (s := .unit)),genuine (Code.use (s := .num)),?_⟩
  intro h g f e
  obtain ⟨A,rfl⟩ := kind_at (x := i) h
  obtain ⟨B,rfl⟩ := kind_at (x := j) g
  obtain ⟨C,rfl⟩ := kind_at (x := k) f
  obtain ⟨D,rfl⟩ := kind_at (x := l) e
  exact ⟨basic_ok A B C D x y z,single_ok A B C D x y z,
    double_ok A B C D x y z,triple_ok A B C D x y z⟩

theorem sound : ∀ x, Ruleset.all.Derived x → valid x := Ruleset.all.least ok

end ReasonProblem.Derivation.Typing
