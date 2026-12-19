import ReasonProblem.Derivation.Sound

namespace ReasonProblem.Derivation.Typing
open Current Script Simulate Ruleset
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

abbrev Has := Ruleset.all.Derived
theorem identities (A : Kind) : Has (label (Code.use (s := A))) := by
  have base := Ruleset.all.closure all_rows (fields .unit .unit .unit .unit zero zero zero)
  induction A with
  | unit => exact base.1
  | num => exact base.2.1
  | both A B i j => exact
    ((Ruleset.all.closure all_rows (fields A B .unit .unit zero zero zero)).2.2
      i j base.1 base.1).1.1
  | choice A B i j => exact
    ((Ruleset.all.closure all_rows (fields A B .unit .unit zero zero zero)).2.2
      i j base.1 base.1).1.2.1
  | give A B i j => exact
    ((Ruleset.all.closure all_rows (fields A B .unit .unit zero zero zero)).2.2
      i j base.1 base.1).1.2.2.1

theorem apply_rules (A B C D : Kind) (x y z : Count) :
    basic.closed (fields A B C D x y z) Has ∧ single.closed (fields A B C D x y z) Has ∧
    double.closed (fields A B C D x y z) Has ∧ tripleUse.closed (fields A B C D x y z) Has :=
  (Ruleset.all.closure all_rows (fields A B C D x y z)).2.2
    (identities A) (identities B) (identities C) (identities D)

theorem complete {s t : Kind} (u : Code s t) : Has (label u) := by
  induction u with
  | use => exact identities _
  | @skip A => exact (apply_rules A .unit .unit .unit zero zero zero).1.2.2.2.1
  | @base A => exact (apply_rules A .unit .unit .unit zero zero zero).1.2.2.2.2.1
  | @left A B => exact (apply_rules A B .unit .unit zero zero zero).1.2.2.2.2.2.1
  | @right A B => exact (apply_rules A B .unit .unit zero zero zero).1.2.2.2.2.2.2
  | @step A f h => exact (apply_rules A .unit .unit .unit (write f) zero zero).2.1.1 h
  | @first A B C f h => exact (apply_rules A B C .unit (write f) zero zero).2.1.2.1 h
  | @second A C B f h => exact (apply_rules A B C .unit (write f) zero zero).2.1.2.2.1 h
  | @keep A B C f h => exact (apply_rules A B C .unit (write f) zero zero).2.1.2.2.2 h
  | @thenDo A B C f g h k =>
    exact (apply_rules A B C .unit (write f) (write g) zero).2.2.1.1 h k
  | @pair A B C f g h k =>
    exact (apply_rules A B C .unit (write f) (write g) zero).2.2.1.2.1 h k
  | @fill A B C f g h k =>
    exact (apply_rules A B C .unit (write f) (write g) zero).2.2.1.2.2 h k
  | @branch A B C D f g l h k m =>
    exact (apply_rules A B C D (write f) (write g) (write l)).2.2.2.1 h k m
  | @repeatOn A B f g l h k m =>
    exact (apply_rules A B .unit .unit (write f) (write g) (write l)).2.2.2.2 h k m

theorem iff_code (s t : Kind) (i : Count) :
    Has (triple (code s) (code t) i) ↔ ∃ u : Code s t, i = write u :=
  ⟨fun h => recover (sound _ h),fun ⟨u,e⟩ => e.symm ▸ complete u⟩

end ReasonProblem.Derivation.Typing
