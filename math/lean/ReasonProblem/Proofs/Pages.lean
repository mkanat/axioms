import ReasonProblem.Proofs.Formation

/-! The arithmetic content of the remaining pages. These lemmas
only project entries out of the closure condition. -/
namespace ReasonProblem.Numbering
open Current Arithmetic Quantity CollectionOrderSyntax Written Script Selection
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Complete
variable {R : Count → Prop} (h : ∀ r, Table.book.closed r R) {n x y z : Count}

include h

theorem unary (u : F R n x) : P R n (give start x) ∧ P R n (give (deny (deny x)) x) :=
  let d := (h (Table.row n x zero zero)).2.2.1 u
  ⟨d.1,d.2.1⟩

theorem pair (u : F R n x) (v : F R n y) :
    P R n (give x (give y x)) ∧ P R n (give x (give y (both x y))) ∧
    P R n (give (both x y) x) ∧ P R n (give (both x y) y) ∧
    P R n (give x (either x y)) ∧ P R n (give y (either x y)) :=
  let d := ((h (Table.row n x y zero)).2.2.1 u).2.2 v
  ⟨d.1,d.2.1,d.2.2.1,d.2.2.2.1,d.2.2.2.2.1,d.2.2.2.2.2.1⟩

theorem three (u : F R n x) (v : F R n y) (w : F R n z) :
    P R n (give (give x (give y z)) (give (give x y) (give x z))) ∧
    P R n (give (give x z) (give (give y z) (give (either x y) z))) :=
  (((h (Table.row n x y z)).2.2.1 u).2.2 v).2.2.2.2.2.2 w

theorem base (u : E R n x) :
    P R n (equal x x) ∧ P R n (deny (equal (step x) start)) ∧
    P R n (equal (sum start x) x) ∧ P R n (equal (product start x) start) :=
  let d := (h (Table.row n x zero zero)).2.2.2.1 u
  ⟨d.1,d.2.1,d.2.2.1,d.2.2.2.1⟩

theorem equations (u : E R n x) (v : E R n y) :
    P R n (give (equal (step x) (step y)) (equal x y)) ∧
    P R n (equal (sum (step x) y) (step (sum x y))) ∧
    P R n (equal (product (step x) y) (sum y (product x y))) :=
  ((h (Table.row n x y zero)).2.2.2.1 u).2.2.2.2 v

set_option maxHeartbeats 1200000 in
theorem quantified (n x y z : Count) (u : F R (next n) x) :
    P R n (give (both (replace x start) (all (give x (following x)))) (all x)) ∧
    (F R n y → P R n (give (all (give (weaken y) x)) (give y (all x))) ∧
      P R n (give (all (give x (weaken y))) (give (witness x) y))) ∧
    (E R n y → P R n (give (all x) (replace x y)) ∧
      P R n (give (replace x y) (witness x)) ∧
      (E R n z → P R n (give (equal y z) (give (replace x y) (replace x z))))) :=
  (h (Table.row n x y z)).2.2.2.2.1 u

theorem close (n x : Count) (u : P R (next n) x) : P R n (all x) :=
  (h (Table.row n x zero zero)).2.2.2.2.2.1 u

theorem applyAt (u : F R n x) (v : F R n y) (a : P R n (give x y)) (d : P R n x) : P R n y :=
  (h (Table.row n x y zero)).2.2.2.2.2.2 u v a d

end Complete
end ReasonProblem.Numbering
