import ReasonProblem.Proofs.Spelling

/-! For a given scope, equality of the numerical writings forces
identity of the corresponding syntax, including the result kind. -/
namespace ReasonProblem.Numbering
open Current Arithmetic Quantity CollectionOrderSyntax Written Script Selection
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

variable {V : Type} {s t : Kind}
private theorem fields {i x j y : Count} (h : key i x = key j y) : i = j ∧ x = y :=
  key_unique _ _ _ _ h

theorem expression (a : Scope V) {x y : Expr V} (h : term a x = term a y) : x = y := by
  induction x generalizing y <;> cases y <;> simp only [term,-eq_self] at h
  all_goals try
    have d := (fields h).1
    repeat apply Arithmetic.cancel at d
    first | exact (no_zero _ d).elim | exact (no_zero _ d.symm).elim
  · exact congrArg Expr.var (a.unique _ _ (fields h).2)
  · rfl
  · rename_i _ ih _
    exact congrArg Expr.step (ih (fields h).2)
  · rename_i _ _ ih ik _ _
    have e := fields (fields h).2
    exact congrArg₂ Expr.add (ih e.1) (ik e.2)
  rename_i _ _ ih ik _ _
  have e := fields (fields h).2
  exact congrArg₂ Expr.mul (ih e.1) (ik e.2)

abbrev wrap (p : Claim Closed V s) : Reading.Formula V := ⟨_,p⟩

set_option maxHeartbeats 900000 in
theorem unique (a : Scope V) {p : Claim Closed V s} {q : Claim Closed V t}
    (h : claim a p = claim a q) : wrap p = wrap q := by
  induction p generalizing t <;> cases q
  all_goals try exact Empty.elim (by assumption)
  all_goals simp only [claim,-eq_self] at h
  all_goals try
    have d := (fields h).1
    repeat apply Arithmetic.cancel at d
    first | exact (no_zero _ d).elim | exact (no_zero _ d.symm).elim
  · rfl
  · have e := fields (fields h).2
    exact congrArg wrap (congrArg₂ Claim.eq (expression a e.1) (expression a e.2))
  · rename_i _ _ ih ik _ _ _ _
    have e := fields (fields h).2
    exact congrArg₂ (fun x y : Reading.Formula _ => wrap (.both x.2 y.2))
      (ih a e.1) (ik a e.2)
  · rename_i _ _ ih ik _ _ _ _
    have e := fields (fields h).2
    exact congrArg₂ (fun x y : Reading.Formula _ => wrap (.either x.2 y.2))
      (ih a e.1) (ik a e.2)
  · rename_i _ _ ih ik _ _ _ _
    have e := fields (fields h).2
    exact congrArg₂ (fun x y : Reading.Formula _ => wrap (.give x.2 y.2))
      (ih a e.1) (ik a e.2)
  · rename_i _ ih _ _
    exact congrArg (fun x : Reading.Formula _ => wrap (.all x.2)) (ih a.more (fields h).2)
  rename_i _ ih _ _
  exact congrArg (fun x : Reading.Formula _ => wrap (.witness x.2)) (ih a.more (fields h).2)

end ReasonProblem.Numbering
